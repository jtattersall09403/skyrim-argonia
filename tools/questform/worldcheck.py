"""The quests' checks against the places they stand in, from the place and quest files alone (no game).

    python3 -m tools.questform.worldcheck      every place a quest switches a hostile on at: FAIL lines, exit 1 on any

A hostile a quest stage switches on fights whoever is near it when it comes: it stands as far from every friendly
stop of its place (beds, work spots, routine stops, doors, the map marker) as the place's spacing rule asks of any
hostile (tools/places/spacing.py), unless the place is hostile-held.
"""
from __future__ import annotations

import sys
from pathlib import Path

from tools.places import spacing
from tools.places.spacing import PLACES


def staged(places: Path = PLACES, records: list[dict] | None = None) -> dict[str, list[str]]:
    """place id -> the quests.jsonl row ids of the hostiles a quest stage switches on there."""
    from tools.places import quest_spots
    pl = spacing.placements(quest_spots.records() if records is None else records)
    out: dict[str, list[str]] = {}
    for f in sorted(places.glob("*/quests.jsonl")):
        for q in spacing.jsonl(f):
            p = pl.get((q.get("quest"), q.get("ref"))) or {}
            if p.get("hostile") and p.get("enabled") is False and (q.get("space") or "exterior") == "exterior":
                out.setdefault(f.parent.name, []).append(q["id"])
    return out


def findings(places: Path = PLACES, check=spacing.check_place) -> list[str]:
    out = []
    for pid, ids in staged(places).items():
        r = check(pid, sight=False, ecology=False, staged=True)
        out += [f"FAIL {pid}: {f['say']} when its stage switches it on" for f in r["findings"]
                if f.get("check") == "hostile" and f.get("id") in ids]
    return out


def main(argv: list[str]) -> int:
    bad = findings()
    for b in bad:
        print(b)
    print(f"hostiles at switch-on: {len(bad)} too near friendly people")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
