#!/usr/bin/env python3
"""What the skills owe: the tick's one reading of lessons, every 20 minutes.

    python3 tooling/skill_lessons.py report [--hours 3]   the reading; exit 1 while a lesson is lost and unassigned
    python3 tooling/skill_lessons.py gate BASE            the lane check: a Cures of a fault whose class was seen before
                                                          names a changed skill in its Skill line (exit 1 otherwise)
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
A lesson lost with no `owner` is unassigned: the tick gives it to the lane that owns the skill that hour.
"""
from __future__ import annotations

import argparse
import json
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


def fixes(hours: float, repo: Path = REPO) -> list[dict]:
    out = _git("log", f"--since={hours}.hours", "--format=%h%x00%B%x01", "HEAD", repo=repo)
    got = []
    for chunk in out.split("\x01"):
        if "\x00" not in chunk:
            continue
        sha, body = chunk.strip().split("\x00", 1)
        cures = re.findall(r"^Cures:\s*(.+)$", body, re.M)
        if not cures:
            continue
        skill = (re.findall(r"^Skill:\s*(.+)$", body, re.M) or ["(no Skill line)"])[0]
        got.append({"sha": sha, "cures": cures[0].strip(), "skill": skill.strip()})
    return got


def reading(hours: float = 3.0, cls: dict | None = None, all_rows: list[dict] | None = None, now: float | None = None,
            changed=skill_changed_since, fx=None) -> dict:
    cls = classes() if cls is None else cls
    all_rows = rows() if all_rows is None else all_rows
    now = now or time.time()
    since = now - hours * 3600
    seen: dict[str, list[dict]] = {}
    for r in all_rows:
        if r.get("class"):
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
        earlier = [first_seen(r) for r in rs if first_seen(r) < last]
        before = max(earlier) if earlier else 0.0
        if not skill:
            state = "LESSON LOST: no skill owns this class"
        elif not changed(skill.split(",")[0].strip(), before or last - 1):
            state = f"LESSON LOST: {skill} did not change after the class was seen before (the line failed or is missing)"
        else:
            state = f"lesson written: {skill}, {row.get('section', '')}".rstrip(", ")
        lessons.append({"class": c, "times": times, "rows": [f"{r['place']}:{r.get('id')}" for r in recent],
                        "state": state, "owner": row.get("owner"), "guard": row.get("guard", "none")})
    unproven = [{"class": c, "skill": r.get("skill"), "section": r.get("section"), "walk": r.get("walk_step", "")}
                for c, r in sorted(cls.items()) if r.get("unproven")]
    lost = [x for x in lessons if x["state"].startswith("LESSON LOST") and not x["owner"]]
    return {"fixes": (fx or fixes)(hours), "lessons": lessons, "unproven": unproven, "lost_unassigned": lost}


def text(d: dict) -> str:
    out = [f"fixes on main: {len(d['fixes'])}"]
    out += [f"  {f['sha']} {f['cures'][:60]}: Skill: {f['skill'][:120]}" for f in d["fixes"]]
    out.append(f"classes seen twice or more, with a row now: {len(d['lessons'])}")
    out += [f"  {x['class']} ({x['times']}x; {', '.join(x['rows'][:4])}): {x['state']}"
            + (f" [owner: {x['owner']}]" if x["owner"] else "") for x in d["lessons"]]
    out.append(f"recipe sections not yet proven in the game: {len(d['unproven'])}")
    out += [f"  {u['class']}: {u['skill']}, {u['section']} (proved by: {u['walk'] or 'the next walk of it'})" for u in d["unproven"]]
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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=("report", "gate", "classes"))
    ap.add_argument("base", nargs="?")
    ap.add_argument("--hours", type=float, default=3.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.verb == "classes":
        for c, r in sorted(classes().items()):
            print(f"{c}: {r.get('skill') or 'none'} ({r.get('verdict', '')[:80]})")
        return 0
    if a.verb == "gate":
        bad = gate(a.base or "origin/main")
        print("\n".join(bad) or "skill lessons: every cure of a class seen before names its rewritten skill")
        return 1 if bad else 0
    d = reading(a.hours)
    print(json.dumps(d, indent=1) if a.json else text(d))
    return 1 if d["lost_unassigned"] else 0


if __name__ == "__main__":
    sys.exit(main())
