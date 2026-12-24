"""A carried ship laid over as a wreck: every outside piece carried with her turned with her as one body, so her doors,
fittings and cargo keep their places against her hull (a door is part of its building).

The hull is one piece of the place (`--hull`, its id, source id or their last characters). The pose asked is the
hull's own: `--to x,y,z` her origin, `--head` her turn in degrees (anticlockwise from above, her own +y the bow's
line), `--heel` her lean (her own +x side down), `--pitch` her bow up. It is worked out from her real shell over the
real bed first (skill place-site, A wreck). The one move that takes her from the pose she has to the pose asked is
applied to every carried row with a source (`src`) and to where each room's way out sets one down.

    python -m tools.places draft heel <place_id> --hull <ref> --to x,y,z --head d --heel d --pitch d [--dry]
"""
from __future__ import annotations

import argparse
import math

import numpy as np

from tools.places import xform


def pose(to, head: float, heel: float, pitch: float) -> np.ndarray:
    """The hull's 4x4 matrix at the pose asked."""
    a, b, c = (math.radians(v) for v in (head, heel, pitch))
    rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, math.cos(c), -math.sin(c)], [0, math.sin(c), math.cos(c)]])
    ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    m = np.eye(4)
    m[:3, :3] = rz @ rx @ ry
    m[:3, 3] = to
    return m


def move_of(hull: dict, to, head: float, heel: float, pitch: float) -> np.ndarray:
    """The rigid move from the pose the hull has to the pose asked (her scale taken out: a move turns, never grows)."""
    return pose(to, head, heel, pitch) @ np.linalg.inv(np.array(xform.matrix(hull["pos"], hull["rot"], 1.0)))


def _point(m: np.ndarray, p) -> list[float]:
    return [round(float(v), 2) for v in (m @ np.array([*p[:3], 1.0]))[:3]]


def turn(rows: list[dict], rooms: dict[str, list[dict]], m: np.ndarray) -> int:
    """Move every carried outside row, and every landing outside, by the one rigid move; the rows changed."""
    n = 0
    for r in rows:
        if not r.get("src"):
            continue
        scale = float(r.get("scale", 1.0) or 1.0)
        pos, rot, _ = xform.decompose((m @ np.array(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], scale))).tolist())
        r["pos"] = [round(v, 2) for v in pos]
        r["rot"] = [round(v % (2 * math.pi), 5) for v in rot]
        d = r.get("door") or {}
        if d.get("to_space") in (None, "exterior") and d.get("to_pos"):       # a door from the deck to the deck
            d["to_pos"] = _point(m, d["to_pos"])
        if d.get("arrival"):
            d["arrival"] = _point(m, d["arrival"])
        n += 1
    for refs in rooms.values():
        for r in refs:
            d = r.get("door") or {}
            if d.get("to_space") == "exterior" and d.get("to_pos"):
                d["to_pos"] = _point(m, d["to_pos"])
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places draft heel", description=__doc__.split("\n\n")[0])
    ap.add_argument("place_id")
    ap.add_argument("--hull", required=True)
    ap.add_argument("--to", required=True, help="x,y,z of the hull's origin, game units")
    ap.add_argument("--head", type=float, required=True)
    ap.add_argument("--heel", type=float, required=True)
    ap.add_argument("--pitch", type=float, default=0.0)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    from tools.places import edits
    from tools.places.draft import io
    pdir = io.PLACES / a.place_id
    files = edits.load_place(pdir)
    ext = files["spaces"]["exterior"]["refs"]
    hull = [r for r in ext if str(r.get("src", "")).endswith(a.hull) or r["id"].endswith(a.hull)]
    if len(hull) != 1:
        print(f"draft heel {a.place_id}: --hull {a.hull} is {len(hull)} outside pieces, not one")
        return 1
    to = [float(v) for v in a.to.split(",")]
    m = move_of(hull[0], to, a.head, a.heel, a.pitch)
    n = turn(ext, {k: v["refs"] for k, v in files["spaces"].items() if k != "exterior"}, m)
    files["place"].setdefault("wholesale", {})["heel"] = {"hull": hull[0]["id"], "to": to, "head": a.head,
                                                          "heel": a.heel, "pitch": a.pitch}
    if not a.dry:
        edits.write_place(pdir, files)
    print(f"{n} pieces turned as one with {hull[0]['id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
