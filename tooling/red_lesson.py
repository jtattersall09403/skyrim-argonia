#!/usr/bin/env python3
"""Every red the shared test reports is a lesson owed to a skill, so the next agent never makes that red.

The owner, chat, 2026-12-08: "every time we have a test red and fix it, a skill should be updated to tell future
agents how to prevent that red from happening in the first place so we avoid them in future."

One row a red class in docs/red-lessons.jsonl: its id, its key (the check and the fault's class: the finding with its
places, people, refs and numbers taken out), the commit it was first seen at, the line it was seen as, `owed` until a
lesson closes it. The shared test records every run's reds (`record`) and marks a red that has gone green again; it
does not mark main ready while a red gone green has no lesson (`gate`). A lesson is the skill under
.claude/skills/ that owns the work, read whole and its recipe rewritten so a follower cannot make the fault, a clean recipe; a red that truly has no
skill (a tool's own fault) closes with a test that fails on the fault, in the cure's commit.

  red_lesson.py record --sha SHA [--out out/places] [--log LOG]   the shared test's reds into the ledger
  red_lesson.py owed                                               the lessons owed, one a line
  red_lesson.py count                                              how many are owed
  red_lesson.py gate                                               exit 1 while a red cured has no lesson
  red_lesson.py close ID|KEY --commit SHA (--skill PATH [--section S] | --tool-test PATH)
  red_lesson.py add KEY --line L --first-sha SHA [--green-sha SHA]  a row by hand (a red from before the ledger)
  red_lesson.py branch BASE                                         the lane check: a branch naming a red brings its lesson
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LEDGER = Path(os.environ.get("RED_LESSONS", REPO / "docs" / "red-lessons.jsonl"))
SKILLS = ".claude/skills/"
# the deploy steps' own reds (places_deploy.sh `red`) that only repeat a place's or a quest's finding
REPEATS = ("verify: ", "built: ", "places: ", "quests: plugin.sh quests failed")


def norm(text: str) -> str:
    """The fault's class: a finding with its places, people, refs, quoted names and numbers taken out."""
    t = text.strip()
    t = re.sub(r"\b[a-z][a-z0-9]*(?:-[a-z0-9]+)*\.[A-Z0-9][A-Za-z0-9_]*\b", "<id>", t)    # helstrom.P1, a place's row ids
    t = re.sub(r"\b(?:ANP|ARG|ANW)_[\w-]+", "<ref>", t)
    t = re.sub(r"\b\w*[A-Z0-9]{6,}\w*\b", "<id>", t)
    t = re.sub(r"'[^']*'|\"[^\"]*\"", "'…'", t)
    t = re.sub(r"\([^)]*\)", "", t)   # asides: (2.7 m), (above)
    t = re.sub(r"-?\d+(?:\.\d+)?", "N", t)
    t = re.sub(r"(<id>)(?:[ ,]+<id>)+", r"\1", t)
    return re.sub(r"\s+", " ", t).strip(" :;,")


def rid(key: str) -> str:
    return "red-" + hashlib.sha1(key.encode()).hexdigest()[:6]


def load(path: Path = None) -> list[dict]:
    """The ledger by id: one row a red, its furthest copy where a merge left two (a closed row over an unclosed copy
    of it); the next save writes it single (tooling/ledgers.py)."""
    p = path or LEDGER
    if not p.exists():
        return []
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ledgers
    return [json.loads(ln) for ln in ledgers.single("docs/red-lessons.jsonl", p.read_text().splitlines())]


def save(rows: list[dict], path: Path = None) -> None:
    p = path or LEDGER
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def find(rows: list[dict], what: str) -> dict:
    hit = [r for r in rows if what in (r["id"], r["key"])]
    if not hit:
        raise SystemExit(f"red_lesson: no row {what!r} (red_lesson.py owed lists them)")
    return hit[0]


def _git(*a: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True).stdout.strip()


# ---- what a run found ------------------------------------------------------------------------------------------

def reds_of_places(out: Path) -> dict[str, str]:
    """{key: a line it was seen as} for every red check of every place the plugin holds."""
    got: dict[str, str] = {}
    b = out / "plugin" / "build.json"
    if not b.exists():
        return got
    from tools.places.plugin_places import all_places
    for pid in all_places(json.loads(b.read_text())):
        c = out / "shards" / pid / "check.json"
        if not c.exists():
            continue
        for check, v in sorted(json.loads(c.read_text()).get("results", {}).items()):
            if v.get("ok"):
                continue
            for line in v.get("failures") or [f"{check} red"]:
                got.setdefault(f"{check}: {norm(line.split(': ', 1)[1] if line.startswith(check + ': ') else line)}",
                               f"{pid}: {line}"[:300])
    return got


def reds_of_quests(root: Path) -> tuple[dict[str, str], bool]:
    """({key: line} of the quests' red checks, whether the quest step was reached)."""
    vf = root / "out/questform-nw-verdicts.jsonl"
    got, reached = {}, False
    for ln in (vf.read_text().splitlines() if vf.exists() else []):
        if not ln.strip():
            continue
        v = json.loads(ln)
        reached = True
        if not v.get("ok"):
            why = v.get("why") or v.get("detail") or ""
            got.setdefault(f"quest {v['check']}" + (f": {norm(str(why))}" if why else ""),
                           f"{v.get('quest') or 'all quests'}: {v['check']} {why}"[:300])
    return got, reached


def reds_of_log(log: Path) -> dict[str, str]:
    """{key: line} of the game files check's own step reds (places_deploy.sh: `  RED <step>: <what>`)."""
    got = {}
    for ln in (log.read_text(errors="replace").splitlines() if log.exists() else []):
        if ln.startswith("  RED ") and not ln[6:].startswith(REPEATS):
            got.setdefault(norm(ln[6:]), ln[6:][:300])
    return got


def record(sha: str, out: Path, log: Path | None, root: Path = Path(".")) -> list[dict]:
    """Every red of this run in the ledger; a row owed whose check ran and found it no more is marked green."""
    rows = load()
    by = {r["key"]: r for r in rows}
    places = reds_of_places(out)
    quests, q_reached = reds_of_quests(root)
    steps = reds_of_log(log) if log else {}
    now = {**{k: ("place", v) for k, v in places.items()}, **{k: ("quest", v) for k, v in quests.items()},
           **{k: ("step", v) for k, v in steps.items()}}
    reached = {"place": (out / "plugin" / "build.json").exists(), "quest": q_reached, "step": log is not None}
    for k, (fam, line) in now.items():
        r = by.get(k)
        if r is None:
            r = {"id": rid(k), "key": k, "family": fam, "first_sha": sha, "line": line, "state": "owed",
                 "last_red_sha": sha, "green_sha": None, "at": time.strftime("%Y-%m-%d %H:%M")}
            rows.append(r)
            by[k] = r
        elif r["state"] == "closed":   # its lesson did not prevent it: owed again
            r.update(state="owed", last_red_sha=sha, green_sha=None, again=r.get("again", 0) + 1)
        elif r.get("green_sha"):   # green, and red again before its lesson: the ledger moves only when a row does
            r.update(last_red_sha=sha, green_sha=None)
    for r in rows:
        if r["state"] == "owed" and r["key"] not in now and reached.get(r.get("family", "place")) and not r.get("green_sha"):
            r["green_sha"] = sha
    for r in rows:   # a cure that brought its lesson closes here, in this pass's own ledger write
        if r["state"] == "owed" and r.get("green_sha"):
            lesson = lesson_of(r)
            if lesson:
                r["state"] = "closed"
                r["lesson"] = {**lesson, "at": time.strftime("%Y-%m-%d %H:%M"), "by": "the shared test, from the cure's trailers"}
                print(f"red lesson: {r['id']} closed by its cure's own lines ({lesson.get('skill') or lesson.get('tool_test')}, "
                      f"{lesson['commit'][:9]})")
    save(rows)
    return rows


def lesson_of(r: dict) -> dict | None:
    """The lesson a cure brought in its own commit, read from its lines: a commit between the red and its green naming
    `Cures: <the red>` whose `Skill:` names a skill file that commit changed (the lane check already refused it
    without one, linted its lines as recipe and recorded its length): a shared-test red always teaches a skill, never
    a test alone. None when no such commit: the lesson stays owed (and main not ready)."""
    if not r.get("green_sha") or not r.get("last_red_sha"):
        return None
    log = _git("log", "--format=%H%x00%B%x01", f"{r['last_red_sha']}..{r['green_sha']}")
    for chunk in log.split("\x01"):
        if "\x00" not in chunk:
            continue
        sha, body = chunk.strip().split("\x00", 1)
        if not re.search(rf"^\s*Cures:.*\b{re.escape(r['id'])}\b", body, re.M):
            continue
        files = set(_git("show", "--name-only", "--format=", sha).splitlines())
        sk = re.search(r"^\s*Skill:\s*(\S+)", body, re.M)
        if sk and sk.group(1).rstrip(":,") in files and sk.group(1).startswith(SKILLS):
            path = sk.group(1).rstrip(":,")
            return {"commit": sha, "skill": path, "section": section_of(sha, path)}
    return None


# ---- the rule ------------------------------------------------------------------------------------------------

def cured_by(r: dict) -> list[str]:
    """The commits between its last red and its green: the lane that cured it."""
    if not r.get("green_sha") or not r.get("last_red_sha"):
        return []
    where = {"place": ["newworld/places", "tools/places"], "quest": ["newworld/story", "tools/questform", "papyrus"]}
    return _git("log", "--format=%h %s", "-5", f"{r['last_red_sha']}..{r['green_sha']}", "--",
                *where.get(r.get("family"), [])).splitlines()


def gate() -> int:
    bad = [r for r in load() if r["state"] == "owed" and r.get("green_sha")]
    for r in bad:
        lane = cured_by(r)
        print(f"cured without its lesson: {r['id']} {r['key']} → {lane[0][:100] if lane else 'the commits ' + str(r['last_red_sha'])[:9] + '..' + str(r['green_sha'])[:9]}")
    if bad:
        print("  the lane that cured it reads the skill it belongs to whole and rewrites its recipe so a follower cannot make "
              "this fault, then closes it: "
              "tooling/red_lesson.py close <id> --skill .claude/skills/<skill>/SKILL.md --commit <sha>")
    return 1 if bad else 0


def section_of(sha: str, path: str) -> str:
    """The heading over the first line the commit added to the skill."""
    m = re.search(r"^@@ -\S+ \+(\d+)", _git("diff", "-U0", f"{sha}^", sha, "--", path), re.M)
    if not m:
        return ""
    lines = _git("show", f"{sha}:{path}").splitlines()[: int(m.group(1))]
    return next((ln.lstrip("# ").strip() for ln in reversed(lines) if ln.startswith("#")), "")


def close(what: str, commit: str, skill: str | None, section: str | None, tool_test: str | None) -> int:
    rows = load()
    r = find(rows, what)
    if r["state"] == "closed":
        print(f"{r['id']}: closed already ({r.get('lesson', {}).get('skill') or r.get('lesson', {}).get('tool_test')})")
        return 0
    if not _git("rev-parse", "--verify", "-q", f"{commit}^{{commit}}"):
        raise SystemExit(f"red_lesson: no commit {commit}")
    files = _git("show", "--name-only", "--format=", commit).splitlines()
    path = skill or tool_test
    if not path or path not in files:
        raise SystemExit(f"red_lesson: {commit[:9]} does not change {path}: the lesson is a change to the skill "
                         "(or, for a tool's own fault, the test that fails on it) in that commit")
    if skill and not skill.startswith(SKILLS):
        raise SystemExit(f"red_lesson: {skill} is not a skill (under {SKILLS})")
    if not r.get("green_sha"):
        raise SystemExit(f"red_lesson: {r['id']} is still reported red (last at {str(r.get('last_red_sha'))[:9]}): "
                         "cure it first; it closes once the shared test finds it green")
    r["state"] = "closed"
    r["lesson"] = {"commit": commit, "at": time.strftime("%Y-%m-%d %H:%M"),
                   **({"skill": skill, "section": section or section_of(commit, skill)} if skill else {"tool_test": tool_test})}
    save(rows)
    print(f"{r['id']}: closed by {path}" + (f" ({r['lesson'].get('section')})" if skill else ""))
    return 0


def branch(base: str) -> int:
    """A lane whose branch or commits name a red brings a skill change (or a test) in the same branch."""
    rows = load()
    said = _git("rev-parse", "--abbrev-ref", "HEAD") + "\n" + _git("log", "--format=%B", f"{base}..HEAD")
    named = [r for r in rows if r["id"] in said or r["key"] in said]
    if not named:
        return 0
    files = _git("diff", "--name-only", f"{base}...HEAD").splitlines()
    if any(f.startswith(SKILLS) for f in files) or any("/tests/" in f and f.endswith(".py") for f in files):
        return 0
    for r in named:
        print(f"red lesson: this branch cures {r['id']} ({r['key']}) and brings no lesson: read the skill it belongs to "
              f"under {SKILLS} whole and rewrite its recipe so a follower cannot make this fault, in this branch (a tool's own fault: the "
              "test that fails on it)")
    return 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("record")
    p.add_argument("--sha", required=True)
    p.add_argument("--out", default="out/places")
    p.add_argument("--log")
    sub.add_parser("owed")
    sub.add_parser("count")
    sub.add_parser("gate")
    p = sub.add_parser("close")
    p.add_argument("what")
    p.add_argument("--commit", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--skill")
    g.add_argument("--tool-test")
    p.add_argument("--section")
    p = sub.add_parser("add")
    p.add_argument("key")
    p.add_argument("--line", required=True)
    p.add_argument("--first-sha", required=True)
    p.add_argument("--green-sha")
    p.add_argument("--family", default="place")
    p = sub.add_parser("accept", help="the lead's word on a cure row's `none` (the tick's repeats duty)")
    p.add_argument("what")
    p.add_argument("--why", required=True)
    p = sub.add_parser("cure", help="a cure that landed before cures were written down: its row, after the fact")
    p.add_argument("card")
    p.add_argument("--cure", required=True, help="the commit that cured it, on origin/main")
    p.add_argument("--guard", required=True, help="what in a tool now stops or catches a repeat, naming its test file")
    p.add_argument("--skill", required=True, help="the skill file that holds the recipe, and the commit that wrote it")
    p = sub.add_parser("amend", help="correct a cure row (a wrong commit, a guard found later), with its why")
    p.add_argument("what")
    p.add_argument("--why", required=True)
    p.add_argument("--cure")
    p.add_argument("--guard")
    p.add_argument("--skill")
    p.add_argument("--caused-by", help="the skill step that produced the fault, or: no skill step - <why>")
    p = sub.add_parser("check", help="each cure row's fields against the ledger's rules")
    p.add_argument("what", nargs="*")
    p = sub.add_parser("branch")
    p.add_argument("base")
    a = ap.parse_args(argv)
    if a.cmd == "record":
        sys.path.insert(0, str(Path.cwd()))
        rows = record(a.sha, Path(a.out), Path(a.log) if a.log else None)
        owed = [r for r in rows if r["state"] == "owed"]
        print(f"red lessons: {len(owed)} owed ({sum(1 for r in owed if r.get('green_sha'))} cured without their lesson)")
        return 0
    if a.cmd in ("owed", "count"):
        owed = [r for r in load() if r["state"] == "owed"]
        if a.cmd == "count":
            print(len(owed))
            return 0
        for r in owed:
            print(f"{r['id']}  {'cured, lesson owed' if r.get('green_sha') else 'red':<18}  {r['key'][:110]}  (first {str(r['first_sha'])[:9]})")
        return 0
    if a.cmd == "gate":
        return gate()
    if a.cmd == "close":
        return close(a.what, a.commit, a.skill, a.section, a.tool_test)
    if a.cmd == "add":
        rows = load()
        if (old := next((r for r in rows if r["key"] == a.key), None)):
            if a.green_sha and not old.get("green_sha"):    # cured and run green by hand, while no shared test runs
                old["green_sha"] = a.green_sha
                save(rows)
            print(f"{rid(a.key)}: there already" + (f", green at {old['green_sha']}" if old.get("green_sha") else ""))
            return 0
        rows.append({"id": rid(a.key), "key": a.key, "family": a.family, "first_sha": a.first_sha, "line": a.line,
                     "state": "owed", "last_red_sha": a.first_sha, "green_sha": a.green_sha,
                     "at": time.strftime("%Y-%m-%d %H:%M")})
        save(rows)
        print(rid(a.key))
        return 0
    if a.cmd == "accept":
        rows = load()
        r = find(rows, a.what)
        r["accepted"] = a.why.strip()
        save(rows)
        print(f"{r['id']}: accepted ({a.why.strip()})")
        return 0
    if a.cmd == "cure":
        return cure_after(a.card, a.cure, a.guard, a.skill)
    if a.cmd == "amend":
        return amend(a.what, a.why, a.cure, a.guard, a.skill, caused_by=a.caused_by)
    if a.cmd == "check":
        rows = [r for r in load() if r.get("kind") == "cure" and (not a.what or r["id"] in a.what)]
        n = 0
        for r in rows:
            if r.get("accepted") and not r.get("cure"):
                continue   # an acceptance row (an item with no single cure commit), accepted by the lead with its why
            bad = cure_problems(str(r.get("cure") or ""), str(r.get("guard") or ""), str(r.get("skill") or ""))
            if bad:
                n += 1
                print(f"{r['id']}: " + "; ".join(bad))
        print(f"cure rows checked: {len(rows)}, failing: {n}")
        return 1 if n else 0
    return branch(a.base)


def cure_problems(sha: str, guard: str, skill: str, cwd: Path | None = None, on_main: bool = True) -> list[str]:
    """What a cure row's fields fail of the ledger's rules: the cure on origin/main, the guard naming the test file that
    proves it (or `none - <why>`), the skill a file that exists (or `none - <why>`). The lane check (tooling/card_marks.py)
    asks the same with on_main=False, since a commit not yet landed cannot be on origin/main."""
    cwd = cwd or Path.cwd()
    git = lambda *x: subprocess.run(["git", "-C", str(cwd), *x], capture_output=True, text=True)
    bad = []
    if on_main and git("merge-base", "--is-ancestor", sha, "origin/main").returncode:
        bad.append(f"{sha} is not on origin/main")
    if not re.match(r"none\s+[-\u2013\u2014]\s+\S", guard.strip(), re.I):
        # a test file, or a check script that runs compiled tests (skse/check.sh, tooling/check_my_quests.sh)
        tests = re.findall(r"[\w./-]*tests?/test_[\w]+\.py|[\w./-]+/check[\w]*\.sh", guard)
        if not tests or not all((cwd / t).exists() for t in tests):
            bad.append("the guard names the test that proves it, by its file (tools/tests/test_x.py, or a check script "
                       "such as skse/check.sh), and that file exists (or `none - <why>`)")
    if not re.match(r"none\s+[-\u2013\u2014]\s+\S", skill.strip(), re.I):
        sk = skill.split()[0].rstrip(":,") if skill.strip() else ""
        if not sk or not (cwd / sk).exists():
            bad.append(f"{sk or 'the skill'} is no file: name the skill that holds the recipe (or `none - <why>`)")
    return bad


def amend(row_id: str, why: str, cure: str | None = None, guard: str | None = None, skill: str | None = None,
          cwd: Path | None = None, caused_by: str | None = None) -> int:
    """A cure row corrected by the tool (a wrong commit, a guard found later), never by hand: the new fields pass the
    same rules as a new row, and the row keeps each change with its why and what stood before."""
    if not why.strip() or not (cure or guard or skill or caused_by):
        raise SystemExit("red_lesson: amend <row id> --why \"<why>\" and at least one of --cure, --guard, --skill, --caused-by")
    rows = load()
    r = find(rows, row_id)
    if r.get("kind") != "cure":
        raise SystemExit(f"red_lesson: {r['id']} is no cure row")
    new = {"cure": cure or r.get("cure", ""), "guard": guard or r.get("guard", ""), "skill": skill or r.get("skill", "")}
    bad = cure_problems(new["cure"], new["guard"], new["skill"], cwd)
    if bad:
        raise SystemExit("red_lesson: " + "; ".join(bad))
    before = {k: r.get(k) for k in ("cure", "guard", "skill") if (k == "cure" and cure) or (k == "guard" and guard)
              or (k == "skill" and skill)}
    r.update({k: v for k, v in new.items() if k in before})
    if caused_by:
        before["caused_by"], r["caused_by"] = r.get("caused_by"), caused_by.strip()
    r.setdefault("amended", []).append({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "why": why.strip(),
                                        "before": before})
    save(rows)
    print(f"{r['id']}: amended ({', '.join(before)})")
    return 0


def cure_after(card: str, sha: str, guard: str, skill: str, cwd: Path | None = None) -> int:
    """A cure row for a card cured before the cure's lines were written: the same row the landing writes from a
    commit's `Cures:` lines, made only when the cure is on origin/main, its guard names a test file that exists and
    its skill file exists (an item is told fixed only on its cure's row: tooling/owner_inbox.py --confirm)."""
    cwd = cwd or Path.cwd()
    git = lambda *x: subprocess.run(["git", "-C", str(cwd), *x], capture_output=True, text=True)
    if git("merge-base", "--is-ancestor", sha, "origin/main").returncode:
        raise SystemExit(f"red_lesson: {sha} is not on origin/main")
    tests = re.findall(r"[\w./-]*tests?/test_[\w]+\.py", guard)
    if not tests or not all((cwd / t).exists() for t in tests):
        raise SystemExit("red_lesson: the guard names the test that proves it, by its file (tools/tests/test_x.py), "
                         "and that file exists")
    sk = skill.split()[0].rstrip(":,")
    if not re.match(r"none\s+[-\u2013\u2014]\s+\S", skill.strip(), re.I) and not (cwd / sk).exists():
        raise SystemExit(f"red_lesson: {sk} is no file: name the skill that holds the recipe")
    rows = load()
    full = git("rev-parse", "--short=9", sha).stdout.strip() or sha[:9]
    key = f"cure: {card} {full}"
    if any(r.get("key") == key for r in rows):
        print(f"{rid(key)}: there already")
        return 0
    rows.append({"id": f"cure-{card}-{full}", "kind": "cure", "state": "cure", "key": key, "card": card, "cure": full,
                 "guard": guard.strip(), "skill": skill.strip(), "after_the_fact": True,
                 "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    save(rows)
    print(f"cure-{card}-{full}: written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
