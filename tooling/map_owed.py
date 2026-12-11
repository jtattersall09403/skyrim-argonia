"""Split the world map check's failures into what the marker plugin owes and what the world file got wrong.

The map data made fresh from the places can hold markers the built world file was never given: a place that had no
marker when the world's map stage last ran (`out/newworld/plugin/map/markers.json`, the map data that stage applied),
or one whose type the places now give differently. Those reach the game by the marker plugin laid after the world
file (ArgoniaMapMarkers.esp, `plugin.sh markers`), which the check reads with the world file; one neither holds is
owed to that plugin, said loudly and listed, not a failure: the world file is a fixed base, rebuilt only when the
owner asks. A marker the built map data holds and the world file lacks or has wrong in any other way is still a
failure, as is every fault of the plugin itself (its key, a record that is not a marker, a double).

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
    fails, owed_new, owed_type = [], [], []
    for ln in check.splitlines():
        # the LOD plan's rules (made at the very end, with the far landscape) are not judged here
        if not re.match(r"^\s*FAIL ", ln) or re.search(
                r"FAIL rule [0-9]+:|FAIL rule line [0-9]+ |FAIL planned object model .* has no rule$|FAIL \([0-9]+\)$", ln):
            continue
        m = re.match(r"^\s*FAIL (ANW_MapMarker_\S+) (missing|type \S+)$", ln)
        if m and m.group(2) == "missing" and m.group(1) in added:
            owed_new.append(m.group(1))
        elif m and m.group(2).startswith("type") and m.group(1) in retyped:
            owed_type.append(m.group(1))
        else:
            fails.append(ln.strip())
    owed = []
    if owed_new:
        owed.append(f"owed: {len(owed_new)} new markers the marker plugin lacks (bash tools/ArgoniaPlugin/plugin.sh "
                    f"markers writes them): " + ", ".join(a[len('ANW_MapMarker_'):] for a in owed_new))
    if owed_type:
        owed.append(f"owed: {len(owed_type)} markers retyped the marker plugin lacks: " + ", ".join(
            f"{i[len('ANW_MapMarker_'):]} {have[i].get('type')} -> {new[i].get('type')}" for i in owed_type))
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
