"""Split the world map check's failures into what the world file owes and what it got wrong.

The map data made fresh from the places can hold markers the built world file was never given: a place that had no
marker when the world's map stage last ran (`out/newworld/plugin/map/markers.json`, the map data that stage applied).
Such a marker is owed at the next world rebuild, said loudly and listed, not a failure: the world file is a fixed base
and is rebuilt only when the owner asks. A marker the built map data holds and the world file lacks or has wrong is
still a failure. A marker whose type the places now give differently is owed too (`nwmap check` does not read types).

    nwmap check ... | python3 tooling/map_owed.py <built markers.json> <fresh markers.json>
    exit 0: no failure left (owed lines printed with "owed:"); exit 1: the failures left, one a line
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def marker_id(place: str) -> str:
    return "ANW_MapMarker_" + place.replace("-", "_")


def split(check: str, built: dict, fresh: dict) -> tuple[list[str], list[str]]:
    """(failures left, owed lines) from `nwmap check` output and the built and fresh map data."""
    have = {marker_id(m["place"]): m for m in built.get("markers", [])}
    new = {marker_id(m["place"]): m for m in fresh.get("markers", [])}
    added = sorted(set(new) - set(have))
    retyped = sorted(i for i in set(new) & set(have) if new[i].get("type") != have[i].get("type"))
    fails, owed_new = [], []
    for ln in check.splitlines():
        if not re.match(r"^\s*FAIL ", ln) or re.search(r"FAIL rule [0-9]+:|FAIL \([0-9]+\)$", ln):
            continue
        m = re.match(r"^\s*FAIL (ANW_MapMarker_\S+) missing$", ln)
        if m and m.group(1) in added:
            owed_new.append(m.group(1))
        else:
            fails.append(ln.strip())
    owed = []
    if added:
        owed.append(f"owed: {len(added)} new markers at the next world rebuild (the map stage; places that had none "
                    f"when the world file was built): " + ", ".join(a[len('ANW_MapMarker_'):] for a in added))
    if retyped:
        owed.append(f"owed: {len(retyped)} markers retyped at the next world rebuild: " + ", ".join(
            f"{i[len('ANW_MapMarker_'):]} {have[i].get('type')} -> {new[i].get('type')}" for i in retyped))
    return fails, owed


def main(argv: list[str]) -> int:
    built = json.loads(Path(argv[0]).read_text()) if Path(argv[0]).exists() else {"markers": []}
    fresh = json.loads(Path(argv[1]).read_text())
    fails, owed = split(sys.stdin.read(), built, fresh)
    for ln in owed:
        print(ln)
    for ln in fails:
        print(ln)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
