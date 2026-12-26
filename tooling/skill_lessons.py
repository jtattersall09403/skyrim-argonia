#!/usr/bin/env python3
"""What the skills owe: the tick's one reading of lessons, every 20 minutes.

    python3 tooling/skill_lessons.py report [--hours 3]   the reading; exit 1 while a lesson is lost and unassigned
    python3 tooling/skill_lessons.py gate BASE            the lane check: a Cures of a fault whose class was seen before
                                                          names a changed skill in its Skill line (exit 1 otherwise)
    python3 tooling/skill_lessons.py changed [--mark]     the skills changed on main since the last review at the projection
                                                          tick, with the lines added; --mark: they are reviewed
    python3 tooling/skill_lessons.py classes              the fault classes, their owning skills and verdicts

The fault classes live in docs/fault-classes.jsonl (one row a class: its words, the skill and section that owns its
lesson, the guard that catches it, whether the recipe is proven in the game, and the walk step that proves it, and an
`owner` when a lane is writing its lesson), first made from the audit of every in-game fix since 2026-11-20
(docs/research/skill-lessons-audit-2026-12-09.md). Every walk row carries its class (`faults add --class`).

The reading, for the last hours and anything still open from before:
  - each fix that reached main (a `Cures:` line), with its Skill line, or `none` and its why;
  - each class seen twice or more with a row in the window: its owning skill line, and LESSON LOST where the class
    has no owning skill, or its skill did not change since the class was first seen (the lesson stood and failed,
    or was never written);
  - each recipe section not yet proven in the game, with the walk step that proves it.
  - each lesson owed: from the moment a fault row is open, reopened or cured, until its class names the skill that
    owns its lesson (docs/fault-classes.jsonl) or its cure's `Skill: none` is accepted at a tick (red_lesson.py
    accept); a first-time class counts as much as one seen before.
A lesson lost or owed with no `owner` is unassigned: the tick gives it to the lane that owns the skill that hour.

    python3 tooling/skill_lessons.py one-off fault:<place>:<id> --why "<why>"
                                                          a fault no recipe could have prevented (a mod's own file, a
                                                          walk check, a duplicate): no lesson owed; the why on the row
    python3 tooling/skill_lessons.py proved <class> --evidence "<date, session, what was looked at, still numbers>"
                                                          a class's recipe section proved in the game (flag cleared; the
                                                          evidence, with a still number or file:line, and date on its row)
    python3 tooling/skill_lessons.py unproved <class> --why "<why>"       the reverse
    python3 tooling/skill_lessons.py demand <class> --text "<what remains>"   what is still to be seen: the `proved by`
    python3 tooling/skill_lessons.py rename OLD NEW       a skill renamed or merged: OLD's references in the cure rows
                                                          (docs/red-lessons.jsonl) and the fault classes rewritten to NEW, the pair kept in
                                                          tooling/skill_renames.json so a commit naming OLD resolves
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CLASSES = REPO / "docs" / "fault-classes.jsonl"
PLACES = REPO / "newworld" / "places"


def classes(path: Path | None = None) -> dict[str, dict]:
    p = path or CLASSES
    rows = [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    return {r["class"]: r for r in rows}


def rows(places: Path | None = None) -> list[dict]:
    out = []
    for f in sorted((places or PLACES).glob("*/walk-faults.jsonl")):
        for ln in f.read_text().splitlines():
            if ln.strip():
                r = json.loads(ln)
                r["place"] = f.parent.name
                out.append(r)
    return out


def _ts(s: str | None) -> float:
    try:
        return time.mktime(time.strptime((s or "")[:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
    except ValueError:
        return 0.0


def first_seen(r: dict) -> float:
    return min([_ts(e.get("at")) for e in r.get("log") or [] if e.get("at")] or [0.0])


def _git(*a: str, repo: Path = REPO) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout


def skill_changed_since(skill: str, t: float, repo: Path = REPO) -> bool:
    """Whether a skill's file changed on main after time t (a lesson written since the class was last seen)."""
    f = skill if "/" in skill else f".claude/skills/{skill}/SKILL.md"
    if not (repo / f).exists() and (repo / "docs" / "design" / f"{skill}.md").exists():
        f = f"docs/design/{skill}.md"   # a design page that holds a recipe (blocks, quests-on-a-world)
    out = _git("log", "-1", "--format=%ct", "--", f, repo=repo).strip()
    return bool(out) and float(out) > t


REVIEWED = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "skills-reviewed.json"


def changed(mark: bool = False, repo: Path = REPO, seen: Path | None = None) -> tuple[str, list[str]]:
    """(the commit of the last review, each skill file changed on main since with its lines added and taken). Before the
    first review, the last two hours'."""
    seen = seen or REVIEWED
    tip = _git("rev-parse", "origin/main", repo=repo).strip()
    base = json.loads(seen.read_text())["commit"] if seen.exists() else _git("rev-list", "-1", "--before=2 hours ago", "origin/main", repo=repo).strip()
    rows = [r.split("\t") for r in _git("diff", "--numstat", "--no-renames", base, tip, "--", ".claude/skills", repo=repo).splitlines()]
    if mark:
        seen.parent.mkdir(parents=True, exist_ok=True)
        seen.write_text(json.dumps({"commit": tip}))
    return base, [f"{f}: +{a} -{d}" for a, d, f in rows]


NO_FAULT = ("not-a-fault", "accepted")


RENAMES = REPO / "tooling" / "skill_renames.json"


def renames(path: Path | None = None) -> dict[str, str]:
    p = path or RENAMES
    return json.loads(p.read_text()) if p.exists() else {}


def renamed(skill: str, table: dict | None = None) -> str:
    """A Skill line with every renamed or merged skill's file replaced by the one that took its part."""
    for old, new in (renames() if table is None else table).items():
        skill = skill.replace(f".claude/skills/{old}/", f".claude/skills/{new}/")
    return skill


def skill_gone(skill: str, repo: Path = REPO) -> str:
    """The skill file a Skill line names when it no longer exists and no rename says where its part went: its lesson
    must be found in the skill that took its part; '' when the file stands or the line names no file."""
    m = re.match(r"\s*(\.claude/skills/[\w-]+/SKILL\.md)", renamed(skill))
    return m.group(1) if m and not (repo / m.group(1)).exists() else ""


def one_off(card: str, why: str, places: Path | None = None) -> None:
    """A fault row marked as needing no lesson, with the why read on the row."""
    m = re.fullmatch(r"fault:([a-z0-9-]+):(F\d+)", card)
    if not m or not why.strip():
        raise SystemExit("skill_lessons: one-off fault:<place>:<id> --why \"<why>\"")
    f = (places or PLACES) / m.group(1) / "walk-faults.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    hit = [r for r in rows if r.get("id") == m.group(2)]
    if not hit:
        raise SystemExit(f"skill_lessons: no row {card}")
    hit[0]["one_off"] = why.strip()
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def rename(old: str, new: str, lessons: Path | None = None, table: Path | None = None, repo: Path = REPO) -> int:
    """OLD renamed or merged into NEW: the pair kept, and every cure row's and fault class's reference to OLD
    rewritten."""
    if not (repo / ".claude" / "skills" / new / "SKILL.md").exists():
        raise SystemExit(f"skill_lessons: {new} is no skill (.claude/skills/{new}/SKILL.md)")
    t = table or RENAMES
    pairs = renames(t)
    pairs[old] = new
    t.write_text(json.dumps(pairs, indent=1, sort_keys=True) + "\n")
    p = lessons or REPO / "docs" / "red-lessons.jsonl"
    n = 0
    out = []
    for ln in p.read_text().splitlines() if p.exists() else []:
        if f".claude/skills/{old}/" in ln:
            ln, n = ln.replace(f".claude/skills/{old}/", f".claude/skills/{new}/"), n + 1
        out.append(ln)
    if n:
        p.write_text("\n".join(out) + "\n")
    ledger = repo / "docs" / "fault-classes.jsonl"
    if ledger.exists():
        word = re.compile(rf"(?<![\w-]){re.escape(old)}(?![\w-])")
        cls = classes(ledger)
        for r in cls.values():
            for k, v in r.items():
                if isinstance(v, str):
                    r[k] = word.sub(new, v)
            if r.get("skill"):
                r["skill"] = ", ".join(dict.fromkeys(s.strip() for s in r["skill"].split(",")))
        _write_classes(cls, ledger)
    return n


def ledger_skill(cures_line: str, repo: Path = REPO, sha: str = "") -> str:
    """The skill a cure row of the ledger gives a card the commit's `Cures:` line names, where the commit itself had no
    Skill line (the row written after the fact by `red_lesson.py cure`), marked as the ledger's; '' when none does."""
    p = repo / "docs" / "red-lessons.jsonl"
    rows = [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    cards = re.findall(r"[a-z]+:[\w.:-]+", cures_line)
    for r in reversed(rows):
        sk = str(r.get("skill") or "")
        cure = str(r.get("cure") or "")
        ours = r.get("card") in cards or (sha and cure and (cure.startswith(sha) or sha.startswith(cure)))
        if r.get("kind") == "cure" and ours and sk and not sk.lower().startswith("none"):
            return f"{sk} (the ledger's cure row {r.get('id')})"
        if r.get("kind") == "cure" and sha and cure and (cure.startswith(sha) or sha.startswith(cure)) \
                and re.match(r"none\s+[-\u2013\u2014]\s+\S", sk, re.I):
            return f"{sk} (the ledger's cure row {r.get('id')})"   # the cure's own row says why no skill produced it
    return ""


def fixes(hours: float, repo: Path = REPO) -> list[dict]:
    # an epoch, since git reads "3.0.hours" as some three weeks
    out = _git("log", f"--since=@{int(time.time() - hours * 3600)}", "--format=%h%x00%B%x01", "HEAD", repo=repo)
    got = []
    for chunk in out.split("\x01"):
        if "\x00" not in chunk:
            continue
        sha, body = chunk.strip().split("\x00", 1)
        cures = re.findall(r"^Cures:\s*(.+)$", body, re.M)
        if not cures:
            continue
        skill = renamed((re.findall(r"^Skill:\s*(.+)$", body, re.M) or ["(no Skill line)"])[0])
        if skill == "(no Skill line)":   # a cure row written after the fact (red_lesson.py cure) carries it
            skill = ledger_skill(cures[0], repo, sha) or skill
        got.append({"sha": sha, "cures": cures[0].strip(), "skill": skill.strip(), "gone": skill_gone(skill, repo)})
    return got


def reading(hours: float = 3.0, cls: dict | None = None, all_rows: list[dict] | None = None, now: float | None = None,
            changed=skill_changed_since, fx=None) -> dict:
    cls = classes() if cls is None else cls
    all_rows = rows() if all_rows is None else all_rows
    now = now or time.time()
    since = now - hours * 3600
    seen: dict[str, list[dict]] = {}
    for r in all_rows:
        # a row judged no fault (or an accepted finding) is no sighting of its class
        if r.get("class") and r.get("state") not in NO_FAULT:
            seen.setdefault(r["class"], []).append(r)
    lessons = []
    for c, rs in sorted(seen.items()):
        times = max((cls.get(c) or {}).get("times", 0), len(rs))   # the audit's count, or the rows' if more
        recent = [r for r in rs if first_seen(r) >= since or r.get("state") in ("open", "reopened")]
        if times < 2 or not recent:
            continue
        row = cls.get(c) or {}
        skill = row.get("skill") or ""
        last = max(first_seen(r) for r in rs)
        if not skill:
            state = "LESSON LOST: no skill owns this class"
        elif not any(changed(k.strip(), last) for k in skill.split(",") if k.strip()):   # any skill it names, since the newest sighting
            state = f"LESSON LOST: {skill} did not change since the class was last seen (the line failed or is missing; a cure's Skill line counts once it lands)"
        else:
            state = f"lesson written: {skill}, {row.get('section', '')}".rstrip(", ")
        lessons.append({"class": c, "times": times, "rows": [f"{r['place']}:{r.get('id')}" for r in recent],
                        "state": state, "owner": row.get("owner"), "guard": row.get("guard", "none")})
    unproven = [{"class": c, "skill": r.get("skill"), "section": r.get("section"), "walk": r.get("walk_step", ""),
                 "failed": r.get("walk_failed", ""), "newest_seen": newest_seen(c, all_rows)}
                for c, r in sorted(cls.items()) if r.get("unproven")]
    lost = [x for x in lessons if x["state"].startswith("LESSON LOST") and not x["owner"]]
    owed = lessons_owed(cls, all_rows)
    return {"fixes": (fx or fixes)(hours), "lessons": lessons, "unproven": unproven, "lost_unassigned": lost,
            "owed": owed, "owed_unassigned": [o for o in owed if not o["owner"]]}


OWED_STATES = ("open", "reopened", "cured")


def lessons_owed(cls: dict, all_rows: list[dict], cures: list[dict] | None = None, changed=None) -> list[dict]:
    """Each fault row whose lesson has no owning skill yet, from the moment it has a row (no threshold of sightings:
    a first-time class is owed as much as one seen before), until its class names the skill that owns it or its
    cure's `Skill: none` was accepted at a tick."""
    if cures is None:
        p = REPO / "docs" / "red-lessons.jsonl"
        cures = [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    accepted = {c.get("card") for c in cures if c.get("kind") == "cure" and c.get("accepted")}
    changed = changed or skill_changed_since
    out = []
    for r in all_rows:
        if r.get("state") not in OWED_STATES:
            continue
        card = f"fault:{r['place']}:{r.get('id')}"
        row = cls.get(r.get("class") or "") or {}
        if card in accepted or r.get("one_off"):
            continue
        lo = r.get("lesson_owed") or {}
        if lo:   # read and found silent or weak: owed by its lane until that skill changes after it was read
            if not changed(lo["skill"], _ts(lo.get("at"))):
                out.append({"row": card, "class": r.get("class") or "(no class)", "what": (r.get("what") or "")[:90],
                            "owner": lo.get("owner"), "skill": lo["skill"], "rewrite": lo.get("rewrite", "")})
            continue
        if row.get("skill") or (r.get("taught") or {}).get("skill"):
            continue
        out.append({"row": card, "class": r.get("class") or "(no class)", "what": (r.get("what") or "")[:90],
                    "owner": row.get("owner")})
    return out


def text(d: dict) -> str:
    out = [f"fixes on main: {len(d['fixes'])}"]
    out += [f"  {f['sha']} {f['cures'][:60]}: Skill: {f['skill'][:120]}" for f in d["fixes"]]
    owed = [f for f in d["fixes"] if f["skill"] == "(no Skill line)" or f.get("gone")]
    out.append(f"fixes whose lesson cannot be found from their Skill line: {len(owed)}")
    out += [f"  {f['sha']} {f['cures'][:60]}: " + (f"names {f['gone']}, which no longer exists: find the lesson in the "
            "skill that took its part" if f.get("gone") else "no Skill line: name the skill that holds its lesson")
            for f in owed]
    out.append(f"classes seen twice or more, with a row now: {len(d['lessons'])}")
    out += [f"  {x['class']} ({x['times']}x; {', '.join(x['rows'][:4])}): {x['state']}"
            + (f" [owner: {x['owner']}]" if x["owner"] else "") for x in d["lessons"]]
    out.append(f"recipe sections not yet proven in the game: {len(d['unproven'])}")
    out += [f"  {u['class']}: {u['skill']}, {u['section']} (proved by: {u['walk'] or 'the next walk of it'})"
            + (f" FAILED at the walk ({u['failed'][:160]}): the recipe is rewritten" if u.get("failed") else "")
            + (f" [newest seen row: {u['newest_seen']}]" if u.get("newest_seen") else "")
            for u in d["unproven"]]
    out.append(f"lessons owed (a row whose class names no owning skill, or its skill read and found silent or weak): {len(d.get('owed', []))}")
    out += [f"  lesson owed: {o['row']} ({o['class']}: {o['what']}), "
            + (f"{o['skill']} to be rewritten: {o.get('rewrite', '')[:120]}" if o.get("skill") else "owner skill not set")
            + (f" [owner: {o['owner']}]" if o["owner"] else "") for o in d.get("owed", [])]
    out.append(f"lessons lost and unassigned: {len(d['lost_unassigned'])}"
               + (" - give each to the lane that owns its skill this hour" if d["lost_unassigned"] else ""))
    return "\n".join(out)


def gate(base: str, cls: dict | None = None, all_rows: list[dict] | None = None, repo: Path = REPO) -> list[str]:
    """A Cures of a fault row whose class was seen before names a skill this change rewrote in its Skill line."""
    cls = classes() if cls is None else cls
    all_rows = rows() if all_rows is None else all_rows
    by = {f"fault:{r['place']}:{r.get('id')}": r for r in all_rows}
    counts: dict[str, int] = {}
    for r in all_rows:
        if r.get("class"):
            counts[r["class"]] = counts.get(r["class"], 0) + 1
    changed = set(_git("diff", "--name-only", f"{base}...HEAD", repo=repo).split())
    out = _git("log", "--format=%h%x00%B%x01", f"{base}..HEAD", repo=repo)
    bad = []
    for chunk in out.split("\x01"):
        if "\x00" not in chunk:
            continue
        sha, body = chunk.strip().split("\x00", 1)
        for line in re.findall(r"^Cures:\s*(.+)$", body, re.M):
            for card in re.findall(r"fault:[a-z0-9-]+:F\d+", line):
                r = by.get(card) or {}
                c = r.get("class")
                if not c or max(counts.get(c, 0), (cls.get(c) or {}).get("times", 0)) < 2:
                    continue
                skill = (re.findall(r"^Skill:\s*(\S+)", body, re.M) or [""])[0]
                if not skill or skill == "none" or skill not in changed:
                    bad.append(f"{sha}: {card} is of the class '{c}', seen before: its Skill line names the skill this "
                               f"change rewrote so it cannot happen again ({(cls.get(c) or {}).get('skill') or 'the skill that owns it'})")
    return bad


SKILLS = REPO / ".claude" / "skills"
MAPS = ("place-system", "quest-system", "place-npcs", "world-build")   # the routed system's maps, under the index README.md


def routes(skills: Path | None = None) -> list[str]:
    """The skills as one routed system: every skill named by the index (README.md) and, for a place, quest or world skill, by
    its map; every link to a skill's file goes to one that exists; every `<skill>, <Section>` a skill routes to names
    a heading that skill has. Each fault one line."""
    import re
    skills = skills or SKILLS
    names = sorted(p.parent.name for p in skills.glob("*/SKILL.md"))
    texts = {n: (skills / n / "SKILL.md").read_text() for n in names}
    index = (skills / "README.md").read_text() if (skills / "README.md").exists() else ""
    # a section is a heading, or a bold lead a recipe opens a paragraph or a point with (**Traders' lists.**)
    heads = {n: [h.strip().lower() for h in re.findall(r"^#{2,4} (.+)$", t, re.M) + re.findall(r"\*\*([^*]{3,80})\*\*", t)]
             for n, t in texts.items()}
    agents = {p.stem for p in (skills.parent / "agents").glob("*.md")}
    files = subprocess.run(["git", "-C", str(skills.parent.parent), "ls-files"], capture_output=True, text=True).stdout
    bad = []
    for n in names:
        if f"`{n}`" not in index and n not in index:
            bad.append(f"{n}: no entry in the index (.claude/skills/README.md)")
        group = {"place": "place-system", "quest": "quest-system", "world": "world-build"}.get(n.split("-")[0])
        if group and n not in MAPS and group in texts and n not in texts[group] and n not in texts.get("place-npcs", ""):
            bad.append(f"{n}: its map ({group}) does not route to it")
    for n, t in texts.items():
        for link in re.findall(r"\]\(\.\./([\w-]+)/SKILL\.md\)", t):
            if link not in names:
                bad.append(f"{n}: links to a skill that does not exist ({link})")
        for ref in set(re.findall(r"`(place-[a-z-]+|quest-[a-z-]+|world-[a-z-]+)`", t)):
            own = " ".join(f.read_text(errors="replace") for f in (skills / n).iterdir() if f.is_file() and f.name != "SKILL.md")
            if ref not in names and ref not in agents and ref not in files and ref not in own:   # an agent, a file or a data group
                bad.append(f"{n}: names a skill that does not exist (`{ref}`)")
        for ref, sec in re.findall(r"`?((?:place|quest|world|owner)-[a-z-]+)`?, ([A-Z][A-Za-z' ]{3,60}?)(?=[).;:]|,| \()", t):
            if ref in heads and not any(h.lstrip("0123456789. ").startswith(sec.strip().lower()) for h in heads[ref]):
                bad.append(f"{n}: routes to {ref}, '{sec.strip()}', which has no such section")
    ledger = skills.parent.parent / "docs/fault-classes.jsonl"      # a fault class says the page and the part its cure stands in
    for r in (json.loads(x) for x in ledger.read_text().splitlines() if x.strip()) if ledger.exists() else ():
        for page, sec in re.findall(r"(references/[\w-]+\.md), ([A-Z][\w' ,]+)", r.get("section") or ""):
            if not any(sec.strip().lower() in f.read_text().lower() for f in skills.glob(f"*/{page}")):
                bad.append(f"fault class '{r['class']}': {page} has no part '{sec.strip()}'")
    return sorted(set(bad))


def _write_classes(cls: dict, path: Path | None = None) -> None:
    p = path or CLASSES
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in cls.values()))


EVIDENCE = re.compile(r"(?<!\d)\d{4,6}(?!\d)(?!-\d\d-\d\d)|\S+\.\w+:\d+")


def proved(cls_name: str, evidence: str, path: Path | None = None, today: str | None = None) -> dict:
    """A class's recipe section proved in the game: the flag cleared, the evidence and date written on its row. The
    evidence must name a still number or a file:line."""
    cls = classes(path)
    if cls_name not in cls:
        raise SystemExit(f"skill_lessons: no class '{cls_name}'")
    if not EVIDENCE.search(evidence or ""):
        raise SystemExit("skill_lessons: proved needs --evidence naming the date, session, what was looked at and at least "
                         "one still number or file:line")
    r = cls[cls_name]
    r["unproven"] = False
    r["proved_at"] = today or time.strftime("%Y-%m-%d")
    r["proved_evidence"] = evidence.strip()
    _write_classes(cls, path)
    return r


def unproved(cls_name: str, why: str, path: Path | None = None) -> dict:
    cls = classes(path)
    if cls_name not in cls or not why.strip():
        raise SystemExit("skill_lessons: unproved <class> --why \"<why>\"")
    r = cls[cls_name]
    r["unproven"] = True
    r["unproved_why"] = why.strip()
    r.pop("proved_at", None)
    _write_classes(cls, path)
    return r


def demand(cls_name: str, text: str, path: Path | None = None) -> dict:
    """What is still to be seen before the class is proved: written on its row as the `proved by` demand."""
    cls = classes(path)
    if cls_name not in cls or not text.strip():
        raise SystemExit("skill_lessons: demand <class> --text \"<what remains to be seen>\"")
    cls[cls_name]["walk_step"] = text.strip()
    _write_classes(cls, path)
    return cls[cls_name]


def newest_seen(cls_name: str, all_rows: list[dict] | None = None) -> str:
    """The newest `seen` row of a class: place:id and the date of its seen event ('' when none)."""
    best = ("", 0.0)
    for r in rows() if all_rows is None else all_rows:
        if r.get("class") != cls_name:
            continue
        for e in r.get("log") or []:
            if e.get("state") == "seen" and not e.get("void") and _ts(e.get("at")) >= best[1]:
                best = (f"{r['place']}:{r.get('id')} on {(e.get('at') or '')[:10]}" + (f", still {e['still']}" if e.get("still") else ""), _ts(e.get("at")))
    return best[0]


def unproven_note(cls_name: str, cls: dict | None = None) -> str:
    """What `faults state ... seen` says of a row whose class is still unproven ('' when proven or no class)."""
    r = (classes() if cls is None else cls).get(cls_name or "")
    if not r or not r.get("unproven"):
        return ""
    return (f"class '{cls_name}' is still unproven in its recipe ({r.get('skill')}). Proved by: {r.get('walk_step') or 'the next walk of it'}. "
            f"If this still meets that, run: python3 tooling/skill_lessons.py proved \"{cls_name}\" --evidence "
            "\"<date, session, what was looked at, still numbers>\"")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=("report", "gate", "classes", "routes", "changed", "rename", "one-off", "proved", "unproved", "demand"))
    ap.add_argument("--why", default="")
    ap.add_argument("--evidence", default="")
    ap.add_argument("--text", default="")
    ap.add_argument("base", nargs="?")
    ap.add_argument("new", nargs="?")
    ap.add_argument("--hours", type=float, default=3.0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--mark", action="store_true")
    a = ap.parse_args(argv)
    if a.verb == "classes":
        for c, r in sorted(classes().items()):
            print(f"{c}: {r.get('skill') or 'none'} ({r.get('verdict', '')[:80]})")
        return 0
    if a.verb == "one-off":
        one_off(a.base or "", a.why)
        print(f"{a.base}: no lesson owed ({a.why})")
        return 0
    if a.verb == "proved":
        proved(a.base or "", a.evidence)
        print(f"{a.base}: proved ({a.evidence[:100]})")
        return 0
    if a.verb == "unproved":
        unproved(a.base or "", a.why)
        print(f"{a.base}: unproven again ({a.why})")
        return 0
    if a.verb == "demand":
        demand(a.base or "", a.text)
        print(f"{a.base}: proved by: {a.text}")
        return 0
    if a.verb == "rename":
        if not a.base or not a.new:
            raise SystemExit("skill_lessons: rename OLD NEW")
        print(f"{a.base} -> {a.new}: {rename(a.base, a.new)} cure rows rewritten")
        return 0
    if a.verb == "changed":
        base, got = changed(a.mark)
        print("\n".join([f"skills changed on main since {base[:12]}: {len(got)}{' (marked reviewed)' * a.mark}", *got, *(f"not routed: {b}" for b in routes())]))
        return 0
    if a.verb == "routes":
        bad = routes()
        print("\n".join(bad) or "skills: every skill routed, every link and routed section there")
        return 1 if bad else 0
    if a.verb == "gate":
        bad = gate(a.base or "origin/main")
        print("\n".join(bad) or "skill lessons: every cure of a class seen before names its rewritten skill")
        return 1 if bad else 0
    d = reading(a.hours)
    d["routes"] = routes()
    print(json.dumps(d, indent=1) if a.json else text(d) + f"\nskills not routed as one system: {len(d['routes'])}"
          + "".join(f"\n  {b}" for b in d["routes"]))
    return 1 if d["lost_unassigned"] or d["owed_unassigned"] or d["routes"] else 0


if __name__ == "__main__":
    sys.exit(main())
