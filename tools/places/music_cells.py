"""Where a city's or town's own music plays: the world cells of its music region (town-approaches rule 10).

Skyrim changes a walled city's music at its gate: the city world plays the town music, the land outside plays the
land's. Ours are open towns in one world, so the place's music region is drawn to its thresholds: every cell that
holds a way's threshold, and every cell whose middle lies inside the outline the thresholds draw round the heart.
Walking in, the music then starts within one cell (58 m) of the threshold, never out on the road. Every cell that
holds one of the place's own buildings or doors is the place's too, whether the outline reaches it or not; a place
with no `approaches.json` yet has those cells alone.

`python -m tools.places music-cells` writes newworld/sources/music/place_cells.json, which the world file's music
stage (tools/ArgoniaPlugin/NewWorldMusic.cs) reads in place of the footprint circle.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "newworld" / "sources" / "music" / "place_cells.json"
PLACES = ROOT / "newworld" / "places"
DB = ROOT / "newworld" / "story" / "data" / "db" / "place.jsonl"
CELL = 4096.0
KINDS = ("city", "town")


def cell_of(x: float, y: float) -> tuple[int, int]:
    return math.floor(x / CELL), math.floor(y / CELL)


def hull(pts: list) -> list:
    """The convex outline of points (x, y), anticlockwise."""
    p = sorted({(float(a), float(b)) for a, b in pts})
    if len(p) < 3:
        return p

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]


def inside(poly: list, x: float, y: float) -> bool:
    if len(poly) < 3:
        return False
    s = None
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        c = (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        if c != 0:
            if s is None:
                s = c > 0
            elif (c > 0) != s:
                return False
    return True


def from_thresholds(approaches: dict) -> list[tuple[int, int]]:
    """The cells of each threshold, and those whose middle lies inside the outline of the thresholds and the heart."""
    thr = [w["threshold"][:2] for w in approaches.get("ways") or [] if w.get("threshold")]
    pts = thr + ([approaches["heart"][:2]] if approaches.get("heart") else [])
    out = {cell_of(*t) for t in thr}
    poly = hull(pts)
    if poly:
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        for cx in range(math.floor(min(xs) / CELL), math.floor(max(xs) / CELL) + 1):
            for cy in range(math.floor(min(ys) / CELL), math.floor(max(ys) / CELL) + 1):
                if inside(poly, (cx + 0.5) * CELL, (cy + 0.5) * CELL):
                    out.add((cx, cy))
    return sorted(out)


OWN = ("building", "door")   # the exterior rows that mark a place's own ground for its music


def from_buildings(refs: list[dict]) -> list[tuple[int, int]]:
    """The cells holding the place's own buildings and doors (its exterior's rows)."""
    return sorted({cell_of(r["pos"][0], r["pos"][1]) for r in refs if r.get("kind") in OWN and r.get("pos")})


def _refs(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text().splitlines() if ln.strip()] if path.exists() else []


def cells_for(pid: str, places: Path = PLACES) -> tuple[list, str]:
    """(cells, what they were drawn from) for one place, or ([], why) when it cannot be drawn: the thresholds'
    outline and every cell of the place's own buildings and doors."""
    a = places / pid / "approaches.json"
    thr = from_thresholds(json.loads(a.read_text())) if a.exists() else []
    own = from_buildings(_refs(places / pid / "spaces/exterior/refs.jsonl"))
    cells = sorted(set(thr) | set(own))
    if not cells:
        return [], "no approaches.json and no building or door"
    return cells, "+".join(n for n, c in (("thresholds", thr), ("buildings", own)) if c)


def built(db: Path = DB, places: Path = PLACES) -> list[str]:
    """The cities and towns that are drafted places."""
    out = []
    for line in db.read_text().splitlines():
        if not line.strip():
            continue
        p = json.loads(line)
        if p.get("place_kind_id") in KINDS and (places / p["id"]).is_dir():
            out.append(p["id"])
    return out


def write(path: Path = OUT) -> dict:
    rows = {}
    for pid in built():
        cells, src = cells_for(pid)
        if cells:
            rows[pid] = {"from": src, "cells": [list(c) for c in cells]}
    doc = {"about": "Each drafted city's and town's music region, by world cell (tools/places/music_cells.py; "
                    "town-approaches rule 10). Read by the world file's music stage in place of the footprint circle.",
           "places": rows}
    path.write_text(json.dumps(doc, indent=1) + "\n")
    return doc


def starts_m(cells: list, route: list, threshold) -> float | None:
    """How far out from the threshold, walking in along route (outside first), the music region is first entered;
    None when the route never enters it."""
    have = {tuple(c) for c in cells}
    pts = [q[:2] for q in route] + [list(threshold[:2])]
    total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    walked = 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        n = max(1, int(L // 200))
        for k in range(n):
            f = k / n
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            if cell_of(x, y) in have:
                return (total - walked - L * f) / 70.0
        walked += L
    return 0.0 if cell_of(*threshold[:2]) in have else None


def main(argv: list[str]) -> int:
    doc = write()
    for pid, r in doc["places"].items():
        print(f"{pid}: {len(r['cells'])} cells from its {r['from']}")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
