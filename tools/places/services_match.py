"""Each drafted place's people give the services the place record promises, word for word, read from the files.

    python -m tools.places.services_match [place_id ...]     # every place with a people file when none is given
    python -m tools.places.services_match --fix [place_id ...]   # every copy re-derived from the record, then judged

A person's service (newworld/places/<place>/people.jsonl, `services`) refers to the record's give by its seq: its kind,
a trainer's level and skill, a stop's destinations, never the give's words (tools/places/draft/people.py, service_row),
and a place's promise list says a give by its seq too (tools/places/promises.py). So a reworded give changes no place
file; a give whose kind, skill or seq moved leaves the rows behind until `--fix` re-derives every one of them (the
people's services and the promise rows' shown words) in seconds, one command for every place. This reads the database's
gives (newworld/story/data/db/place_give.jsonl) and the people files in seconds; the lane check runs it whenever
either changes, so the game files check never meets the fault first.

It also reads each trader's own Services lines (newworld/story/talk/<place>/<person>.tsv) against the hours their
vendor faction will trade, worked out from the people file as the build works them out (the work stops in the room of
their longest work stop, tools/places/people.vendor_hours): the built services check (said_hours_problems) meets the
same fault only once the game files are made, and a change to talk alone never makes them. The lane check runs it
whenever a talk file changes too.

And it fails a travel operator (a boat's, a coach's, a rootworm's) with no line of their own for a player short of the
fare (newworld/sources/travel/fare_short.json), or with one that breaks that file's rules, so a new place's people and
their ride's line join main together.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from tools.places.draft.people import service_problems

ROOT = Path(__file__).resolve().parents[2]
PLACES = Path("newworld/places")
FARE_SHORT = Path("newworld/sources/travel/fare_short.json")
GIVES = Path("newworld/story/data/db/place_give.jsonl")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


TRADES = ("trader", "innkeeper", "fence")


def said_hours_problems(people: list[dict], pid: str, root: Path = ROOT) -> list[str]:
    """A trader whose own Services line states other hours than their vendor faction will trade."""
    from tools.places import service_hours
    from tools.places.people import vendor_hours
    names = {p.get("name") for p in people}
    out = []
    for p in people:
        if not any(str(s.get("kind", "")).startswith(TRADES) for s in p.get("services") or []):
            continue
        work = [s for s in p.get("routine") or [] if s.get("kind") == "work" and s.get("at")]
        if not work:
            continue
        sells = next((s["sells"] for s in p["services"] if s.get("sells")), None)
        room = sells or max(work, key=lambda s: s["hours"])["at"].get("space", "exterior")
        # as the build gives them (people.py): the stops at the counter itself; out of doors, that stall's own point
        long = max(work, key=lambda s: s["hours"])["at"]
        hours = vendor_hours([s for s in work if s["at"].get("space", "exterior") == room
                              and (room != "exterior" or s["at"].get("pos") == long.get("pos")) or sells == "near_self"])
        talk = root / "newworld" / "story" / "talk" / pid / f"{p['id']}.tsv"
        said = service_hours.said_hours(talk, names - {p.get("name")})
        if said and tuple(said) != tuple(hours):
            out.append(f"{p.get('name')}: says they trade {said[0]} to {said[1]} ({talk.relative_to(root)}, "
                       f"talk.services), but their day trades {hours[0]} to {hours[1]} in {room}: the line or the day "
                       f"gives way (docs/design/consistency.md)")
    return out


def fare_short_missing(people: list[dict], root: Path = ROOT) -> list[str]:
    """A travel operator with no fare-short line of their own, or one that breaks the file's rules."""
    ops = [p for p in people if any(str(s.get("kind", "")).endswith("-stop") for s in p.get("services") or [])]
    if not ops:
        return []
    from tools.places.build import fare_short_lines, fare_short_problems
    lines = fare_short_lines(root / FARE_SHORT)
    ids = {p["id"] for p in ops}
    return ([f"{p.get('name') or p['id']} ({p['id']}): a travel operator with no fare-short line; write it in their voice in "
             f"{FARE_SHORT} (place-npcs, A service-giver, step 5)" for p in ops if p["id"] not in lines]
            + [b for b in fare_short_problems(lines) if b.split(":")[0] in ids])


def problems(places: list[str] | None = None, root: Path = ROOT) -> list[str]:
    gives: dict[str, list[dict]] = {}
    for g in _jsonl(root / GIVES):
        gives.setdefault(g["place_id"], []).append(g)
    out = []
    for f in sorted((root / PLACES).glob("*/people.jsonl")):
        pid = f.parent.name
        if "@" in pid or (places and pid not in places):
            continue
        people = _jsonl(f)
        out += [f"{pid}: {b}" for b in service_problems(people, gives.get(pid, []))]
        out += [f"{pid}: {b}" for b in said_hours_problems(people, pid, root)]
        out += [f"{pid}: {b}" for b in fare_short_missing(people, root)]
    return out


def fix(places: list[str] | None = None, root: Path = ROOT) -> list[str]:
    """Every person's services re-derived from the record (draft/people.refresh_services) and every promise row's
    shown words filled from its keys (promises --fill), in each place with a people file; returns the files written."""
    from tools.places import promises
    from tools.places.draft.people import refresh_services, routes_of
    gives: dict[str, list[dict]] = {}
    for g in _jsonl(root / GIVES):
        gives.setdefault(g["place_id"], []).append(g)
    wrote = []
    for f in sorted((root / PLACES).glob("*/people.jsonl")):
        pid = f.parent.name
        if "@" in pid or (places and pid not in places):
            continue
        people = _jsonl(f)
        if refresh_services(people, gives.get(pid, []), routes_of(pid)):
            f.write_text("".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) + "\n" for p in people),
                         encoding="utf-8")
            wrote.append(str(f.relative_to(root)))
        pf = f.parent / "promises.jsonl"
        if pf.exists():
            was = pf.read_bytes()
            promises.main([pid, "--fill", "--places", str(root / PLACES)])
            if pf.read_bytes() != was:
                wrote.append(str(pf.relative_to(root)))
    return wrote


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--fix"]:
        for w in fix(argv[1:] or None):
            print(f"services match: re-derived {w}")
        argv = argv[1:]
    bad = problems(argv or None)
    for b in bad:
        print(b)
    print(f"services match: {len(bad)} problem(s)"
          + ("; cure: python -m tools.places.services_match --fix (re-derives every copy from the record), or put "
               "the record's give back" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
