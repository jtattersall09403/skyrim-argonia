"""`python -m tools.places site <place_id> [--at x,y] [--radius units]`: a place's site judged before anything is laid.

The faults that move a place after it is drafted, found in a minute from the built world (out/newworld/plugin) and
the database, in game units (70 to the metre):

  margin     a Skyrim cell the footprint touches whose Morrowind cell is in the province's margin band: the world
             builds no walking mesh there, and a place's build cannot ship one (fault)
  navmesh    a dry cell the footprint touches with no world NAVM (fault: the place's mesh has nothing to join)
  places     every other place nearer than both footprints and a gap (fault); the three nearest listed
  road       the world's road nearest the centre, and whether it crosses the footprint (said)
  water      the share of the footprint's ground under the sea level (fault for a place sited inland), and every
             cell with a water body (said)
  slope      the footprint's relief and its share of ground steeper than STEEP_DEG (fault over STEEP_SHARE)
  plants     the world's trees, boulders and other flora rooted on the footprint, by class (said: the clearance
             stage or a hand clears what stands in the way)
  creatures  every hostile creature or person the world's ecology places in the footprint (fault) or within
             CREATURE_REACH of its edge (said), unless the place's clear.jsonl already clears it

`--at x,y` judges another centre for the same place (the record's own by default); `--radius` the footprint in units
(the record's footprint_radius_m by default). Exit 1 on any fault.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DB = REPO / "newworld" / "story" / "data" / "db"
PLUGIN = REPO / "out" / "newworld" / "plugin"
PLACES = REPO / "newworld" / "places"
CELL = 4096.0
UNITS_PER_M = 70.0
PLACE_GAP = 2048.0          # units between two footprints' edges
STEEP_DEG = 25.0
STEEP_SHARE = 0.10
UNDER_WATER_SHARE = 0.05
CREATURE_REACH = 10000.0    # units past the footprint's edge a hostile wanderer still comes in


def cells_of(x: float, y: float, r: float) -> list[tuple[int, int]]:
    """The Skyrim cells a disc of radius r touches."""
    out = []
    for cx in range(math.floor((x - r) / CELL), math.floor((x + r) / CELL) + 1):
        for cy in range(math.floor((y - r) / CELL), math.floor((y + r) / CELL) + 1):
            nx, ny = min(max(x, cx * CELL), (cx + 1) * CELL), min(max(y, cy * CELL), (cy + 1) * CELL)
            if math.hypot(nx - x, ny - y) <= r:
                out.append((cx, cy))
    return out


def seg_dist(px, py, ax, ay, bx, by) -> float:
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def judge(me: dict, x: float, y: float, r: float, *, table: dict, navm: set | None, places: list[dict],
          roads: list[list[tuple]], height, sea: float, water_cells: dict, flora: list[dict], eco: list[dict],
          cleared: list[tuple] = ()) -> tuple[list[str], list[str]]:
    """(faults, notes) of the footprint disc (x, y, r). `height(x, y)` the ground; `navm` the cells holding a world
    NAVM (None: not known); `cleared` the (x, y) of world refs the place's clear.jsonl already clears."""
    faults, notes = [], []
    cells = cells_of(x, y, r)
    for c in cells:
        t = table.get((c[0] // 2, c[1] // 2))
        if t is None or t.get("margin"):
            faults.append(f"margin: cell {c[0]},{c[1]} (map cell {c[0] // 2},{c[1] // 2}) is in the margin band or off "
                          "the map: the world builds no walking mesh there")
        elif navm is not None and c not in navm and height(*((c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL)) > sea:
            faults.append(f"navmesh: dry cell {c[0]},{c[1]} has no world NAVM for the place's mesh to join")
    near = []
    for p in places:
        if p["id"] == me["id"]:
            continue
        d = math.hypot(p["world_x"] - x, p["world_y"] - y)
        near.append((d, p))
        keep = r + float(p.get("footprint_radius_m") or 40) * UNITS_PER_M + PLACE_GAP
        if d < keep:
            faults.append(f"places: {p['id']} is {d:.0f} units ({d / UNITS_PER_M:.0f} m) away; keep {keep:.0f}")
    near.sort(key=lambda q: q[0])
    notes.append("places: nearest " + ", ".join(f"{p['id']} {d:.0f} u ({d / UNITS_PER_M:.0f} m)" for d, p in near[:3]))
    best = min((seg_dist(x, y, a[0], a[1], b[0], b[1]) for line in roads for a, b in zip(line, line[1:])), default=None)
    if best is not None:
        notes.append(f"road: the nearest {best:.0f} units ({best / UNITS_PER_M:.0f} m) from the centre"
                     + (", crossing the footprint" if best <= r else ""))
    # ground samples every 128 units over the disc
    pts = [(x + i * 128.0, y + j * 128.0) for i in range(-int(r // 128), int(r // 128) + 1)
           for j in range(-int(r // 128), int(r // 128) + 1) if math.hypot(i * 128.0, j * 128.0) <= r]
    hs = {p: height(*p) for p in pts}
    under = sum(1 for v in hs.values() if v <= sea) / max(1, len(hs))
    if under > UNDER_WATER_SHARE and not me.get("on_water"):
        faults.append(f"water: {under:.0%} of the footprint's ground is under the sea level, for a place sited inland")
    wet = sorted({water_cells[c] for c in cells if water_cells.get(c)})
    if wet:
        notes.append("water: bodies in the footprint's cells: " + ", ".join(wet))
    steep = 0
    for (px, py), v in hs.items():
        for dx, dy in ((128.0, 0.0), (0.0, 128.0)):
            q = (px + dx, py + dy)
            if q in hs and math.degrees(math.atan2(abs(hs[q] - v), 128.0)) > STEEP_DEG:
                steep += 1
                break
    share = steep / max(1, len(hs))
    rel = max(hs.values()) - min(hs.values()) if hs else 0.0
    notes.append(f"slope: relief {rel:.0f} units, {share:.0%} of the ground steeper than {STEEP_DEG:.0f} degrees")
    if share > STEEP_SHARE:
        faults.append(f"slope: {share:.0%} of the footprint is steeper than {STEEP_DEG:.0f} degrees")
    kinds: dict[str, int] = {}
    for f in flora:
        if math.hypot(f["x"] - x, f["y"] - y) <= r:
            kinds[f.get("cls") or "plant"] = kinds.get(f.get("cls") or "plant", 0) + 1
    if kinds:
        notes.append("plants: on the footprint " + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items())))
    for e in eco:
        d = math.hypot(e["x"] - x, e["y"] - y)
        if not e.get("hostile") or d > r + CREATURE_REACH or any(math.hypot(e["x"] - cx, e["y"] - cy) < 64
                                                                 for cx, cy in cleared):
            continue
        what = f"hostile {e.get('kind') or e.get('actor')} {d:.0f} units from the centre at {e['x']:.0f},{e['y']:.0f}"
        if d <= r + PLACE_GAP:
            faults.append(f"creatures: {what}, in the place (clear it in clear.jsonl, or site the place away)")
        else:
            notes.append(f"creatures: {what}, the wild round the place (clear it only where the record wants none)")
    return faults, notes


# ---- loaders over the built world ----------------------------------------------------------------------------------

def _rows_by_cy(folder: Path, cys: range) -> list[dict]:
    out = []
    for cy in cys:
        f = folder / f"cy-{abs(cy):03d}.jsonl" if cy < 0 else folder / f"cy{cy:03d}.jsonl"
        if f.exists():
            out += [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()]
    return out


def _navm_cells(cys: range) -> set | None:
    d = PLUGIN / "navmesh" / "navm"
    if not d.is_dir():
        return None
    out = set()
    for cy in cys:
        f = d / f"cy-{abs(cy):03d}.jsonl.gz" if cy < 0 else d / f"cy{cy:03d}.jsonl.gz"
        if f.exists():
            for ln in gzip.open(f, "rt"):
                r = json.loads(ln)
                out.add((r["x"], r["y"]))
    return out


def run(place_id: str, at: tuple[float, float] | None = None, radius: float | None = None) -> tuple[list[str], list[str]]:
    from tools.navmesh import world as nw
    from tools.newworld import teleports as tp
    places = [json.loads(ln) for ln in (DB / "place.jsonl").read_text().splitlines() if ln.strip()]
    me = next(p for p in places if p["id"] == place_id)
    x, y = at or (float(me["world_x"]), float(me["world_y"]))
    r = radius or float(me.get("footprint_radius_m") or 40) * UNITS_PER_M
    g = tp.grid(PLUGIN)
    h = tp.ground(PLUGIN, g, None)

    def height(px, py):
        c = round((px - g.origin_x) / 128.0)
        rr = round((g.origin_y - py) / 128.0)
        rr, c = min(max(rr, 0), g.height - 1), min(max(c, 0), g.width - 1)
        return float(h[rr, c])
    reach = r + CREATURE_REACH
    cys = range(math.floor((y - reach) / CELL), math.floor((y + reach) / CELL) + 1)
    cells = json.loads((PLUGIN / "cells.json").read_text())["cells"]
    water_cells = {tuple(int(v) for v in k.split(",")): v.get("water") for k, v in cells.items() if v.get("water")}
    cleared = []
    cf = PLACES / place_id / "clear.jsonl"
    if cf.exists():
        cleared = [tuple(json.loads(ln)["pos"][:2]) for ln in cf.read_text().splitlines() if ln.strip()]
    return judge(me, x, y, r, table=nw.table_cells(), navm=_navm_cells(cys), places=places, roads=nw.road_polylines(),
                 height=height, sea=g.water, water_cells=water_cells,
                 flora=_rows_by_cy(PLUGIN / "refs" / "flora", cys), eco=_rows_by_cy(PLUGIN / "ecology", cys),
                 cleared=cleared)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places site")
    ap.add_argument("place_id")
    ap.add_argument("--at")
    ap.add_argument("--radius", type=float)
    a = ap.parse_args(argv)
    at = tuple(float(v) for v in a.at.split(",")) if a.at else None
    faults, notes = run(a.place_id, at, a.radius)
    for n in notes:
        print("     ", n)
    for f in faults:
        print("FAIL ", f)
    print(f"site {a.place_id}: {'PASS' if not faults else f'{len(faults)} faults'}")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
