"""The rooms and outsides of kit places taken in before their pictures passed their reading, so that nothing waits.

    python -m tools.places.kit_provisional [<place>...]            each provisional room, its kit commit and its reading
    python -m tools.places.kit_provisional --update [--at REF] [<place>...]   what an update of the play machine reads:
                                                                   exit 1 where a fault strands or drops a player
    python -m tools.places.kit_provisional <place> --strands "<what drops or shuts a player in, and where>" [--room <Room>]
                                                                   the place's agent says so of the outside, or of a room;
                                                                   `--strands no` once it is cured

`kit_intake rooms` takes a room whose files, cost, collision and doors pass (`unsound`), whatever its picture's reading.
Where the reading is not yet passed, the room's `space.json` says so in `kit.provisional`: {commit, reading, says}. Such
a room is furnished like any other and does not count as at 90. The cured room taken again alone loses the mark.
An update takes a provisional place and says its open pictures; only a mark's `strands` (a fall through a floor, a way shut)
stops it. Without that field a fault is one of look. A new reading never takes `strands` away: `--strands no` does.
A place's outside is taken in so by the lead's dated order alone (`kit_intake data --owed "lead, <date>: <why>"`); its mark, in
`place.json`, says each picture still owed, and `kit_intake refs` renews it or takes it away.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UNITS = 70.0
PIECE = 6000                    # triangles, `kit_intake.PIECE`
GREAT = 40000                   # triangles: a place's few great things (a cave's walls, a house), as the kit's docs/cost.md has it
UNDER, OVER = 25.0, 10.0        # units: how far under a standing point its floor may lie, and how far over it


def floor_near(tris, x: float, y: float, z: float) -> bool:
    """Whether a solid face lies under a standing point, by the triangles themselves."""
    import numpy as np
    if not len(tris):
        return False
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    flat = np.abs(d) > 1e-6
    a, b, c, d = a[flat], b[flat], c[flat], d[flat]
    u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d
    v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d
    hit = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
    h = u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2]
    return bool((hit & (h >= z - UNDER) & (h <= z + OVER)).any())


def solids(placed: list[dict], meshes: Path, kept: dict):
    """Every solid triangle of a room in the room's frame (yaw turns clockwise, as the game's)."""
    import numpy as np

    from tools.navmesh.nif import collision
    out = [np.zeros((0, 3, 3))]
    for p in placed:
        f = meshes / f"{p['mesh']}.nif"
        if p["type"] == "DOOR" or not f.exists():
            continue
        if p["mesh"] not in kept:
            kept[p["mesh"]] = collision(f.read_bytes(), whole=True).tris
        s, c = math.sin(float(p["yaw"])), math.cos(float(p["yaw"]))
        out.append(kept[p["mesh"]] * float(p["scale"]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) + np.asarray(p["position"], "f8"))
    return np.concatenate(out)


def great(draft: Path | None) -> set[str]:
    """The models a kit's own cost record marks `big`: they may take GREAT triangles, any other PIECE."""
    f = None if draft is None else draft / "cost.json"
    return {k for k, r in json.loads(f.read_text()).items() if r.get("big")} if f and f.exists() else set()


def unsound(rooms: dict[str, list], meshes: Path, slots: set[str] | None, measure, big=frozenset()) -> list[str]:
    """What stops a room whatever its reading: a piece with no model (files), a piece over the most triangles (cost), a
    standing point with nothing solid under it (collision), no door or one the outside does not have (doors).
    `rooms`: {name: [record, placements]}; `slots`: the outside's door slots, None before it is taken in; `measure`:
    {model: triangles} of a list of model files; `big`: `great` of the hand-over."""
    out, kept = [], {}
    tris = measure(sorted({meshes / f"{p['mesh']}.nif" for _, ps in rooms.values() for p in ps if (meshes / f"{p['mesh']}.nif").exists()}))
    for name, (rec, placed) in rooms.items():
        here = {p["mesh"] for p in placed if p["type"] != "DOOR"}
        if gone := sorted(m for m in here if not (meshes / f"{m}.nif").exists()):
            out.append(f"room {name}: files: no model for {', '.join(gone[:6])}")
        if dear := sorted(m for m in here if tris.get(m, 0) > (GREAT if m in big else PIECE)):
            out.append(f"room {name}: cost: over {PIECE:,} triangles ({GREAT:,} for one its cost.json marks big): {', '.join(dear[:6])}")
        if not rec["doors"]:
            out.append(f"room {name}: doors: none")
        if slots is not None and (lost := sorted(d["slot"] for d in rec["doors"] if d["slot"] not in slots)):
            out.append(f"room {name}: doors: the outside has no leaf for {', '.join(lost)}")
        floor = solids(placed, meshes, kept)
        points = {**{f"arrival {d['slot']}": d["arrival"] for d in rec["doors"]}, **(rec.get("checks") or {})}
        if bare := [k for k, p in points.items() if not floor_near(floor, *(float(v) * UNITS for v in p[:3]))]:
            out.append(f"room {name}: collision: nothing solid under {', '.join(bare[:6])}")
    return out


def reading(row: dict | None) -> tuple[str, str]:
    """(the reading of a room's picture, its words): unread, broken, basic, or passed by the kit's own rule
    (`left`: a small mark that the lead ruled stays)."""
    if row is None or not row.get("read"):
        return "unread", ""
    if row["read"] == "good" or row.get("left") or row["read"] == "basic" and any(row.get(k) for k in ("cured", "was", "meant")):
        return "passed", ""
    return row["read"], row.get("says", "")


def worst(rows: list[dict]) -> dict | None:
    """The row that speaks for a room with several pictures: a broken one first, then an unread one, then a basic one."""
    return min(rows, key=lambda r: ("broken", "unread", "basic", "passed").index(reading(r)[0]), default=None)


OUTSIDE = "exterior"
PICTURE = r"\S+\.(jpg|png): (broken|basic|no stranger has read it)|in no picture: "     # what the lead's order can take in as owed


STOPS = PICTURE + r"|room in no picture: |no pictures: |material: |bare: |cost: |no \S+ cost\.json"     # every line of the kit's check that stops it


def without_the_walk(lines: list[str]) -> tuple[list[str], list[str]]:
    """(what stops a hand-over, the walk's own lines) of the kit's `handover.py check`, which prints its walk first, to
    look at and never a gate (the kit's `handover.walk`), and then what stops it, a line each."""
    import re
    if not lines or not lines[0].startswith("the walk"):
        return lines, []
    n = next((i for i, x in enumerate(lines) if re.match(STOPS, x)), len(lines))
    return lines[n:], lines[:n]


def owed(bad: list[str], order: str) -> tuple[list[str], list[str]]:
    """(the pictures an outside may be taken in with, owed; what stops it still) under the lead's dated order. Its cost,
    collision, doors, sheets and spaces are never owed: a picture alone is."""
    import re
    if not re.match(r"lead, \d{4}-\d\d-\d\d.*?: \S", order):
        raise SystemExit('--owed "lead, <date>: <why>": an outside goes in with pictures owed by the lead\'s dated order alone')
    return [b for b in bad if re.match(PICTURE, b)], [b for b in bad if not re.match(PICTURE, b)]


def mark(place: str, name: str, commit: str, row: dict | None, root: Path = ROOT) -> str:
    """Writes a room's mark into its space.json (the outside's into place.json), or takes it away once its reading has passed."""
    d = root / "newworld" / "places" / place
    f = d / "place.json" if name == OUTSIDE else d / "spaces" / name / "space.json"
    space, (read, says) = json.loads(f.read_text()), reading(row)
    strands = (space["kit"].pop("provisional", None) or {}).get("strands")
    if read != "passed" or strands:
        space["kit"]["provisional"] = {"commit": commit, "reading": read, **({"says": says} if says else {}), **({"strands": strands} if strands else {})}
    f.write_text(json.dumps(space, indent=1, ensure_ascii=False) + "\n")
    return read


def strand(place: str, name: str, why: str, root: Path = ROOT) -> None:
    """Says of a room or the outside what drops or shuts in a player (`no`: nothing does now), in its mark."""
    d = root / "newworld" / "places" / place
    f = d / "place.json" if name == OUTSIDE else d / "spaces" / name / "space.json"
    space = json.loads(f.read_text())
    kit = space["kit"]
    m = kit.pop("provisional", None) or {"commit": kit.get("commit", ""), "reading": "passed"}
    m.pop("strands", None)
    if why != "no":
        m["strands"] = why
    if why != "no" or m["reading"] != "passed":
        kit["provisional"] = m
    f.write_text(json.dumps(space, indent=1, ensure_ascii=False) + "\n")


def marked(places: list[str] = (), at: str | None = None, root: Path = ROOT) -> list[tuple[str, str, dict]]:
    """Every provisional room and outside: (place, room, its mark), in the files as they stand or in a commit."""
    if at:
        got = subprocess.run(["git", "-C", str(root), "grep", "-l", '"provisional"', at, "--", "newworld/places/*/space.json", "newworld/places/*/place.json"], capture_output=True, text=True)
        if got.returncode > 1:
            raise SystemExit(f"the provisional rooms could not be read: {got.stderr.strip()}")
        files = [ln.split(":", 1)[1] for ln in got.stdout.splitlines()]
    else:
        files = [f.relative_to(root).as_posix() for g in ("spaces/*/space.json", "place.json") for f in root.glob("newworld/places/*/" + g)]
    out = []
    for path in files:
        place, room = Path(path).parts[2], OUTSIDE if path.endswith("/place.json") else Path(path).parts[4]
        if places and place not in places:
            continue
        text = subprocess.run(["git", "-C", str(root), "show", f"{at}:{path}"], capture_output=True, text=True, check=True).stdout if at else (root / path).read_text()
        if m := (json.loads(text).get("kit") or {}).get("provisional"):
            out.append((place, room, m))
    return sorted(out, key=lambda r: r[:2])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places", nargs="*")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--at")
    ap.add_argument("--strands")
    ap.add_argument("--room", default=OUTSIDE)
    a = ap.parse_args(argv)
    if a.strands is not None:
        if len(a.places) != 1 or not a.strands.strip():
            ap.error('--strands "<what, where>" or `--strands no`, of one place')
        strand(a.places[0], a.room, a.strands.strip())
        a.update = False
    rows = marked(a.places, a.at)
    if not a.update:
        for p, n, m in rows:
            print(f"{p} {n}: {m['reading']} at kit {m['commit'][:8]}" + (f": {m['says'][:160]}" if m.get("says") else "") + (f"; STRANDS A PLAYER: {m['strands']}" if m.get("strands") else ""))
        return 0
    stops = [r for r in rows if r[2].get("strands")]
    for p, n, m in stops:
        print(f"STOPS THE UPDATE: {p}, {n}: a player is stranded or dropped: {m['strands']}")
    for p in sorted({r[0] for r in rows} - {r[0] for r in stops}):
        for n, m in ((n, m) for q, n, m in rows if q == p and m["reading"] == "broken"):
            print(f"TAKEN WITH A FAULT OF LOOK: {p}, {n}: {m.get('says') or 'its picture was read as broken'}")
        if left := [n for q, n, m in rows if q == p and m["reading"] != "broken"]:
            print(f"TAKEN, NOT YET READ OR CURED: {p}: {', '.join(left)}")
    return int(bool(stops))


if __name__ == "__main__":
    raise SystemExit(main())
