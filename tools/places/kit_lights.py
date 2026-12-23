"""The lights a kit built into its rooms, placed as Skyrim lights a room of its kind.

    python -m tools.places.kit_lights <place> [--rooms A,B] [--write]     (the intake runs it for each room it takes in)

A kit room's room.json gives each light it was drawn by: daylight at a window, a lamp, a fire. Each becomes a light of
Skyrim's own Solitude and Whiterun houses, the pair of kinds measured there most often at a window, a candle and a hearth
(134 rooms of the five walled towns: 12 lights a room in the middle, 62 at most). Lights of one kind closer than 2.2 m are
one. Fires and lamps go in first, then windows, brightest first, and none where a spot of the room would be reached by more
than six, or by more than four before a window's: the furnishing brings its own candles. A light the room already has
within 0.8 m stands for the kit's."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from tools.places.kit_intake import ROOT, UNITS, room_dir

# kind -> (Skyrim's light, its radius in units)
BASES = {"fire": ("Skyrim.esm:0CD065", 256), "lamp": ("Skyrim.esm:03611F", 256), "warm": ("Skyrim.esm:057A43", 224),
         "cool": ("Skyrim.esm:0B9522", 200)}
MOST, WINDOWS, APART, SAME = 6, 4, 2.2, .8


def read(rec: dict) -> list[tuple[str, np.ndarray, float]]:
    """(kind, where in metres, strength) of each light of a room.json, the first kit's form or the light kit's."""
    out = []
    for x in rec.get("lights") or []:
        at, colour = x.get("at") or x["position"], x.get("colour") or x["color"]
        day = x["kind"] == "daylight" if "kind" in x else bool(np.any(x.get("direction") or 0)) or colour[2] >= colour[0]
        if day:
            kind = "warm" if colour[0] > colour[2] else "cool"
        else:
            kind = "fire" if x.get("kind") == "fire" or colour[1] < .45 else "lamp"
        out.append((kind, np.array(at, float), float(x.get("strength") or x.get("watts") or 1)))
    return out


def chosen(lights: list, held: list | None = None) -> list[tuple[str, np.ndarray]]:
    """The lights that go in, given those already there [(where in metres, radius in metres)]."""
    held = list(held or [])
    if not lights:
        return []
    P = np.array([p for _, p, _ in lights])
    axes = [np.arange(a, b + .7, .7) for a, b in zip(P.min(0) - 2, P.max(0) + 2)]
    spots = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    reach = np.zeros(len(spots), int)
    for p, r in held:
        reach += np.linalg.norm(spots - p, axis=1) <= r
    out: list = []
    for kind, p, _ in sorted(lights, key=lambda x: (["fire", "lamp", "warm", "cool"].index(x[0]), -x[2], *x[1])):
        day = kind in ("warm", "cool")
        near = [q for k, q in out if (k in ("warm", "cool")) == day and np.linalg.norm(p - q) < APART]
        if near or any(np.linalg.norm(p - q) < SAME for q, _ in held):
            continue
        hit = np.linalg.norm(spots - p, axis=1) <= BASES[kind][1] / UNITS
        if (reach[hit] >= (WINDOWS if day else MOST)).any():
            continue
        reach += hit
        out.append((kind, p))
    return out


def rows(rec: dict, place: str, space: str, there: list[dict], radius=lambda base: None) -> list[dict]:
    from tools.places.draft.io import mint
    held = [(np.array(r["pos"]) / UNITS, (radius(r["base"]) or 256) / UNITS) for r in there
            if r.get("kind") == "light" and not r.get("removed") and not (r.get("kit") or {}).get("light")]
    return [{"id": mint(place, "kit-light", space, str(i)), "edid": None, "base": BASES[kind][0], "kind": "light",
             "pos": [round(float(v) * UNITS, 2) for v in p], "rot": [0, 0, 0], "scale": 1, "layer": "place", "flags": [],
             "seat": {"mode": "free"}, "kit": {"room": rec["shell"], "light": kind}}
            for i, (kind, p) in enumerate(chosen(read(rec), held))]


def main(argv: list[str] | None = None) -> int:
    from tools.places.hands import write_rows
    a = argparse.ArgumentParser(prog="python -m tools.places.kit_lights", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("place")
    a.add_argument("--rooms")
    a.add_argument("--write", action="store_true")
    q = a.parse_args(argv)
    f = ROOT / "out" / "places" / "catalogue" / "lights.jsonl"
    size = {r["key"]: r["light"].get("radius") for r in map(json.loads, f.read_text().splitlines())} if f.exists() else {}
    dark, total = [], 0
    for d in sorted((ROOT / "newworld" / "places" / q.place / "spaces").iterdir()):
        room = room_dir(q.place, d.name) if d.name != "exterior" and (not q.rooms or d.name in q.rooms.split(",")) else None
        if room is None:
            continue
        there = [json.loads(line) for line in (d / "refs.jsonl").read_text().splitlines() if line.strip()]
        rec = json.loads((Path(room) / "room.json").read_text())
        new = rows(rec, q.place, d.name, there, size.get)
        rest = [r for r in there if not (r.get("kit") or {}).get("light")]
        lit = len(new) + sum(r.get("kind") == "light" for r in rest)
        total += len(new)
        print(f"{d.name:28} kit {len(rec.get('lights') or []):3}  placed {len(new):3}  in the room {lit:3}")
        if not lit:
            dark.append(d.name)
        if q.write:
            write_rows(d / "refs.jsonl", rest + new)
    print(f"{total} lights" + ("" if q.write else " (nothing written)") + (f"; no light at all: {', '.join(dark)}" if dark else ""))
    return bool(dark)


if __name__ == "__main__":
    raise SystemExit(main())
