"""Can a player reach and use each outer door of a place from where he lands outside it? Read from the place files.

An outer door (a door on the ground of the world) is used from its outside arrival: the player lands there, faces
the door and presses E. That works only when the arrival stands at the door's own foot (a step in front of it, on the
level it stands on) and the door is a load door paired to a room. A door's origin is not its foot: a carried door
model may have its origin at mid-height (King of the Murkmire's thatch hut door spans -75..73), so the foot is read
from the base's bounds, never assumed. A door set sunk in its arch (its leaf's foot below the ground there) is used
from the ground: its foot is the ground under the leaf where the place's ground is known. Its distance in plan is
from the leaf's middle (the bounds' centre, turned), not the origin, which a door model may hold well off its leaf.
Skyrim's own load doors land the player on the door's level, 0 to 30 units from the foot, about 60 to 130 units in
front of it.

    python3 -m tools.places.door_reach [place ...]     # every place of newworld/places when none is named
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from tools.places.variant import game_places
from tools.game_units import say

REPO = Path(__file__).resolve().parents[2]
PLACES = REPO / "newworld" / "places"
CATALOGUE = next((r / "out" / "places" / "catalogue" / "bases.jsonl" for r in (REPO, Path.home() / "skyrim-argonia")
                  if (r / "out" / "places" / "catalogue" / "bases.jsonl").exists()), REPO / "out" / "places" / "catalogue" / "bases.jsonl")
RISE = 40.0       # the most the arrival may stand above or below the door's foot (a step, not a storey)
NEAR = 200.0      # the farthest in plan the arrival may stand from the door (a step or two in front of it)


def bases(path: Path = CATALOGUE) -> dict[str, dict]:
    out = {}
    if path.exists():
        for line in path.open():
            r = json.loads(line)
            out[r["key"]] = r
    return out


def foot(ref: dict, base: dict | None) -> float:
    """The door's foot: its origin plus its model's lowest point, scaled (the slight tilt of a hut door is ignored)."""
    lo = ((base or {}).get("bounds") or [[0, 0, 0]])[0][2]
    return ref["pos"][2] + lo * float(ref.get("scale") or 1.0)


def plan_middle(ref: dict, base: dict | None) -> tuple[float, float]:
    """The leaf's middle in plan: the bounds' centre turned by the door's z angle and scaled (the origin if unknown)."""
    b = (base or {}).get("bounds")
    if not b:
        return ref["pos"][0], ref["pos"][1]
    s = float(ref.get("scale") or 1.0)
    a = float((ref.get("rot") or [0, 0, 0])[2])
    cx, cy = (b[0][0] + b[1][0]) / 2 * s, (b[0][1] + b[1][1]) / 2 * s
    return ref["pos"][0] + cx * math.cos(a) + cy * math.sin(a), ref["pos"][1] - cx * math.sin(a) + cy * math.cos(a)


def middle(ref: dict, base: dict | None) -> float:
    """The door's middle height, where a player's crosshair finds it."""
    b = (base or {}).get("bounds")
    if not b:
        return ref["pos"][2] + 90.0
    return ref["pos"][2] + (b[0][2] + b[1][2]) / 2 * float(ref.get("scale") or 1.0)


def problems(refs: list[dict], known: dict[str, dict], rooms: set[str], ground=None) -> list[str]:
    """The faults of every outer door among `refs` (a place's exterior rows); `rooms` are the place's room spaces;
    `ground(x, y)`, where given, the height of the place's ground (a door sunk below it is used from it)."""
    bad = []
    for r in refs:
        if r.get("removed") or r.get("kind") != "door" and not r.get("door"):
            continue
        base = known.get(r.get("base"))
        if base is not None and base.get("type") not in (None, "DOOR"):
            continue
        tail = r["id"].split(".")[-1][-10:]
        d = r.get("door")
        if not d:
            bad.append(f"door {tail}: a door on a building that leads nowhere (it only opens and shuts)")
            continue
        if d.get("to_space") == "exterior":
            continue   # a travel door between two spots outside
        if d.get("to_space") not in rooms:
            bad.append(f"door {tail}: leads to {d.get('to_space')}, no room of this place")
        a = d.get("arrival")
        if not a:
            bad.append(f"door {tail}: no outside arrival")
            continue
        mx, my = plan_middle(r, base)
        ft = foot(r, base)
        if ground is not None:
            under = ground(mx, my)
            if under is not None and under > ft:
                ft = under
        rise = a[2] - ft
        if abs(rise) > RISE:
            bad.append(f"door {tail}: its arrival stands {say(rise, signed=True)} from the door's foot (more than {say(RISE)})")
        far = math.dist(a[:2], (mx, my))
        if far > NEAR:
            bad.append(f"door {tail}: its arrival stands {say(far)} from the door in plan (more than {say(NEAR)})")
    return bad


def place_problems(place: Path, known: dict[str, dict]) -> list[str]:
    spaces = place / "spaces"
    ext = spaces / "exterior" / "refs.jsonl"
    if not ext.exists():
        return []
    rows = [json.loads(line) for line in ext.open() if line.strip()]
    rooms = {p.name for p in spaces.iterdir() if p.is_dir() and p.name != "exterior"}
    return problems(rows, known, rooms, place_ground(place))


def place_ground(place: Path):
    """The place's true ground (its bundle's with land.jsonl applied) as height(x, y), or None where not built."""
    try:
        from tools.places import placemap, seat
        g = seat.Ground.load(placemap.BUNDLES / f"ground.{place.name}")
        land = place / "land.jsonl"
        if land.exists():
            g.apply_patches([json.loads(x) for x in land.open() if x.strip()])
        return g.height
    except Exception:   # no ground bundle here: the model's foot alone
        return None


def main(argv: list[str]) -> int:
    known = bases()
    names = argv or game_places(PLACES)
    total = 0
    for n in names:
        bad = place_problems(PLACES / n, known)
        total += len(bad)
        print(f"{n}: {len(bad)}")
        for b in bad:
            print("  " + b)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
