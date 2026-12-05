"""The sick-Hist rule (owner, 2026-12-05): the tree a line names, in the village it names, is sick in the game at the
main-quest stage the line speaks from.

`story/data/sick-hist-schedule.jsonl`, one row per village whose Hist falls sick:
  {"place": "<place_id>", "sick_from": "start" | {"quest": "quest.main.mn04", "stage": 20}}
Each row needs a state of that place (`newworld/places/<place>/states.jsonl`) with "sick" in its id or name: the default state
for "start", else a state whose `set_by` is that quest and stage.

`story/data/sick-hist-lines.jsonl`, one row per line of talk, hearing, rumour or journal that names a village's sick
Hist: {"id": "...", "place": "<place_id>", "at": {"quest": "quest.main.mn06", "stage": 10}} (`at` is the stage from
which the line is said; "start" for a line said from the game's start). The place must be in the schedule and sick
from that stage or earlier.

  python -m tools.places.sick_hist     exit 1 on a fault; "no rows yet" while the lines file is empty
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEDULE = ROOT / "story" / "data" / "sick-hist-schedule.jsonl"
LINES = ROOT / "story" / "data" / "sick-hist-lines.jsonl"
PLACES = ROOT / "newworld" / "places"


def read(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def order(at) -> tuple[int, int]:
    """Main-quest order of a stage: (quest number, stage); the game's start is (0, 0)."""
    if at in (None, "start"):
        return (0, 0)
    m = re.search(r"mn(\d+)", at["quest"])
    if not m:
        raise ValueError(f"not a main-quest id: {at['quest']}")
    return (int(m.group(1)), int(at["stage"]))


def faults(schedule: list[dict], lines: list[dict], places: Path = PLACES) -> list[str]:
    out, sick = [], {}
    for r in schedule:
        pl, frm = r["place"], r["sick_from"]
        sick[pl] = frm
        states = read(places / pl / "states.jsonl")
        sick_states = [s for s in states if "sick" in (s["id"] + " " + s.get("name", "")).lower()]
        if frm == "start":
            ok = any(s.get("default") for s in sick_states)
        else:
            ok = any((s.get("set_by") or {}).get("quest") == frm["quest"]
                     and frm["stage"] in ([(s["set_by"].get("stage"))] if not isinstance(s["set_by"].get("stage"), list)
                                          else s["set_by"]["stage"]) for s in sick_states)
        if not ok:
            out.append(f"schedule: {pl} has no sick state built for {frm}")
    for ln in lines:
        pl = ln["place"]
        if pl not in sick:
            out.append(f"line {ln['id']}: names {pl}'s sick Hist but {pl} is not in the sick-Hist schedule")
        elif order(ln.get("at")) < order(sick[pl]):
            out.append(f"line {ln['id']}: said from {ln.get('at')} but {pl}'s Hist is not sick until {sick[pl]}")
    return out


def main() -> int:
    sched, lines = read(SCHEDULE), read(LINES)
    bad = faults(sched, lines)
    print("\n".join(bad) if bad else f"sick-Hist: {len(sched)} village(s) scheduled; "
          + (f"{len(lines)} line(s) ok" if lines else "no rows yet in the lines file"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
