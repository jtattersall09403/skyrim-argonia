"""How often a traveller meets a hostile group in the new world (owner #131 item 41; docs/design/ecology.md,
Encounter spacing).

Reads the patched ecology (out/newworld/plugin/ecology), the world's roads and the places, and gives per danger band:

- hostile groups per square kilometre, on the road corridors (within CORRIDOR_M of a major road or a minor road, the
  minor roads being the world's paths) and on the open land beyond them;
- along real routes (the road between each place and its nearest neighbours by road, and straight cross-country lines
  between neighbouring places), the distance and the minutes at Skyrim's walk and run between one hostile group's
  reach and the next, median and the longest stretch with nothing. A group is met where its reach (foes.reach_m: its
  record's attack radius, or Skyrim's people distance off a road for a record that attacks on sight) covers the way.
  Only wild ground is counted: a stretch inside a place's footprint and its 69 m is skipped, as Skyrim's measure
  stands 250 m clear of its towns.

Speeds are Skyrim.esm's NPC_Default_MT forward walk and run (80.1 and 370.0 units a second, measured from its SPED).

    python -m tools.newworld.ecology.spacing measure [--out FILE]   # the table as JSON (and printed)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
ECO = REPO / "out/newworld/plugin/ecology"
U = 70.0                 # units a metre
CELL = 4096.0
ROW_M = 2 * CELL / U     # the cell table's rows are two game cells a side
CORRIDOR_M = 60.0
STEP_M = 5.0
WALK_MS = 80.1 / U       # Skyrim.esm NPC_Default_MT, forward walk
RUN_MS = 370.0 / U       # forward run
PLACE_CLEAR_M = 69.0     # Skyrim's median nearest hostile to a village edge (docs/design/ecology.md)
GROUP_M = 30.0
ROAD_LINE_M = 25.0       # an added group this near a road's line stands in the traveller's way; beyond it, beside it
NEIGHBOURS = 2           # each place's nearest places a route is drawn to
CROSS_MAX_M = 1500.0     # a cross-country line no longer than this


def polyline_samples(pts: list, step_u: float = STEP_M * U) -> np.ndarray:
    """Points every step along a polyline (units)."""
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L // step_u))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
    return np.asarray(out, float)


def groups_of(foes: list[dict], group_m: float = GROUP_M) -> list[dict]:
    """Hostiles within group_m of one another chained into one group: {x, y, reach_m, n} (reach the largest)."""
    parent = list(range(len(foes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    buckets = defaultdict(list)
    for i, o in enumerate(foes):
        buckets[(math.floor(o["x"] / CELL), math.floor(o["y"] / CELL))].append(i)
    for i, o in enumerate(foes):
        cx, cy = math.floor(o["x"] / CELL), math.floor(o["y"] / CELL)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in buckets.get((cx + dx, cy + dy), ()):
                    if j > i and math.hypot(o["x"] - foes[j]["x"], o["y"] - foes[j]["y"]) < group_m * U:
                        parent[find(j)] = find(i)
    g = defaultdict(list)
    for i in range(len(foes)):
        g[find(i)].append(foes[i])
    return [{"x": float(np.mean([o["x"] for o in m])), "y": float(np.mean([o["y"] for o in m])),
             "reach_m": max(o["reach_m"] for o in m), "n": len(m)} for m in g.values()]


def contacts(samples: np.ndarray, groups: list[dict]) -> list[int]:
    """Indices of the samples where the walker first enters a group's reach (one per group met, in order)."""
    if not groups or len(samples) == 0:
        return []
    gx = np.array([g["x"] for g in groups])
    gy = np.array([g["y"] for g in groups])
    gr = np.array([g["reach_m"] for g in groups]) * U
    first = {}
    for k, (x, y) in enumerate(samples):
        near = np.nonzero(np.hypot(gx - x, gy - y) <= gr)[0]
        for j in near:
            first.setdefault(int(j), k)
    return sorted(first.values())


def gaps(wild: np.ndarray, hits: list[int], step_m: float = STEP_M) -> list[float]:
    """Metres of wild way walked between successive contacts, and from the route's first wild step to the first
    contact and from the last to its end (a stretch with nothing counts whole)."""
    marks = [-1] + sorted(hits) + [len(wild)]
    out = []
    for a, b in zip(marks, marks[1:]):
        m = float(wild[a + 1:b].sum()) * step_m
        if m > 0:
            out.append(m)
    return out


def stats(xs: list[float]) -> dict:
    if not xs:
        return {"n": 0}
    a = np.asarray(xs)
    med = float(np.median(a))
    return {"n": len(xs), "median_m": round(med), "p90_m": round(float(np.percentile(a, 90))),
            "longest_m": round(float(a.max())),
            "median_walk_min": round(med / WALK_MS / 60, 1), "median_run_min": round(med / RUN_MS / 60, 1),
            "longest_walk_min": round(float(a.max()) / WALK_MS / 60, 1)}


# --- the world's data ---------------------------------------------------------------------------------------------

def load_foes(eco: Path = ECO) -> list[dict]:
    from tools.newworld.ecology import foes as F
    actors = {a["name"]: a for a in json.loads((eco / "actors.json").read_text())["actors"]}
    reach: dict = {}
    out = []
    for f in sorted(eco.glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            a = actors.get(o.get("actor"), {})
            if not a.get("hostile", o.get("hostile")):
                continue
            src = a.get("src", o["actor"].rsplit("@", 1)[0]).split("~")[0].split("+")[0]
            if src not in reach:
                reach[src] = F.reach_m(src)
            if reach[src] is None:
                continue
            out.append({"x": o["x"], "y": o["y"], "reach_m": reach[src], "band": o.get("band"),
                        "added": str(o.get("id", "")).startswith("foes/")})
    return out


def worst_windows(pts: list[tuple[float, float]], band_of, side: int = 5) -> dict:
    """The most actors in any side x side window of game cells, by the band of the window's middle cell:
    {band: {"actors": n, "at": [cx, cy]}} (the window's middle cell)."""
    if not pts:
        return {}
    c = np.array([(math.floor(x / CELL), math.floor(y / CELL)) for x, y in pts])
    x0, y0 = c.min(axis=0) - side
    grid = np.zeros(tuple(c.max(axis=0) - (x0, y0) + side + 1), int)
    np.add.at(grid, (c[:, 0] - x0, c[:, 1] - y0), 1)
    cs = np.pad(grid.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    win = cs[side:, side:] - cs[:-side, side:] - cs[side:, :-side] + cs[:-side, :-side]   # window starting at (i, j)
    best: dict = {}
    h = side // 2
    for i, j in zip(*np.nonzero(win)):
        mx, my = int(i + x0 + h), int(j + y0 + h)
        b = band_of(mx, my)
        if b and win[i, j] > best.get(b, {}).get("actors", -1):
            best[b] = {"actors": int(win[i, j]), "at": [mx, my]}
    return dict(sorted(best.items()))


def world():
    from tools.newworld.ecology import place as P
    from tools.questform import routes as R
    W = R.D.world()
    places, (roads, poly) = W[0], W[6]
    cells = {(c["x"], c["y"]): c for c in P.jsonl("cell") if not c.get("margin")}
    return places, roads, poly, cells, R


def band_at(cells: dict, x: float, y: float) -> str | None:
    c = cells.get((math.floor(x / CELL) // 2, math.floor(y / CELL) // 2))
    return c.get("danger_band_id") if c else None


def measure(eco: Path = ECO) -> dict:
    from scipy.spatial import cKDTree
    places, roads, poly, cells, R = world()
    foes = load_foes(eco)
    groups = groups_of(foes)
    # roads, sampled, by class
    rs, rc = [], []
    for rid, r in roads.items():
        s = polyline_samples(poly[rid])
        rs.append(s)
        rc += [r["road_class_id"]] * len(s)
    road_pts = np.vstack(rs)
    road_cls = np.asarray(rc)
    rtree = cKDTree(road_pts)
    # places' footprints
    pl = [(p["world_x"], p["world_y"], (p.get("footprint_radius_m") or 60.0) + PLACE_CLEAR_M) for p in places.values()]
    ptree = cKDTree([(x, y) for x, y, _ in pl])
    prad = np.array([r for _, _, r in pl]) * U

    def wild_of(s: np.ndarray) -> np.ndarray:
        d, i = ptree.query(s, k=4)
        return ~np.any(d <= prad[i], axis=1)

    def zone(xy: np.ndarray) -> np.ndarray:
        d, i = rtree.query(xy)
        return np.where(d / U <= CORRIDOR_M, road_cls[i], "open")

    # density: area of each band's zones from an 8x8 grid in each row, groups counted by where they stand
    area = defaultdict(float)
    sub = (np.arange(8) + 0.5) / 8 * 2 * CELL
    for (cx, cy), c in cells.items():
        b = c.get("danger_band_id")
        if not b:
            continue
        xx, yy = np.meshgrid(cx * 2 * CELL + sub, cy * 2 * CELL + sub)
        for z in zone(np.c_[xx.ravel(), yy.ravel()]):
            area[(b, z)] += (ROW_M / 1000) ** 2 / 64
    count = defaultdict(int)
    gz = zone(np.array([(g["x"], g["y"]) for g in groups])) if groups else []
    for g, z in zip(groups, gz):
        b = band_at(cells, g["x"], g["y"])
        if b:
            count[(b, z)] += 1
    density = {f"{b}|{z}": {"km2": round(a, 3), "groups": count[(b, z)],
                            "per_km2": round(count[(b, z)] / a, 1) if a > 0.01 else None}
               for (b, z), a in sorted(area.items())}
    # routes
    names = [k for k in places]
    xy = np.array([(places[k]["world_x"], places[k]["world_y"]) for k in names])
    ctree = cKDTree(xy)
    road_routes, cross = [], []
    seen = set()
    for i, a in enumerate(names):
        _, nb = ctree.query(xy[i], k=NEIGHBOURS + 1)
        for j in nb[1:]:
            b = names[int(j)]
            key = frozenset((a, b))
            if key in seen:
                continue
            seen.add(key)
            r = R.D.road(a, b)
            if r:
                pts = R.polyline(a, b, "road")
                if pts and len(pts) > 1:
                    road_routes.append((a, b, pts))
            m = math.hypot(*(xy[i] - xy[int(j)])) / U
            if m <= CROSS_MAX_M:
                cross.append((a, b, [tuple(xy[i]), tuple(xy[int(j)])]))
    by = defaultdict(list)
    for kind, routes in (("road", road_routes), ("cross", cross)):
        for a, b, pts in routes:
            s = polyline_samples(pts)
            wild = wild_of(s)
            if kind == "road":
                z = zone(s)
                kind_s = np.where(z == "major", "road", "path")
            else:
                kind_s = np.array(["open"] * len(s))
            bands = np.array([band_at(cells, x, y) or "" for x, y in s])
            hits = contacts(s, groups)
            marks = [-1] + hits + [len(s)]
            for p, q in zip(marks, marks[1:]):
                seg = slice(p + 1, q)
                w = wild[seg]
                m = float(w.sum()) * STEP_M
                if m <= 0:
                    continue
                bb = bands[seg][w]
                kk = kind_s[seg][w]
                band = max(set(bb), key=list(bb).count)
                k = max(set(kk), key=list(kk).count)
                by[f"{band}|{k}"].append(m)
    spacing = {k: stats(v) for k, v in sorted(by.items())}
    # the most hostiles in any 5x5 window of game cells, by band
    windows = worst_windows([(o["x"], o["y"]) for o in foes],
                            lambda cx, cy: (cells.get((cx // 2, cy // 2)) or {}).get("danger_band_id"))
    # the added groups (foes/ ids) a traveller meets on the road line itself (within ROAD_LINE_M) or can pass by
    added = groups_of([o for o in foes if o["added"]])
    side = defaultdict(lambda: {"on_road": 0, "set_back": 0})
    if added:
        d, _ = rtree.query(np.array([(g["x"], g["y"]) for g in added]))
        for g, dd in zip(added, d / U):
            if dd <= CORRIDOR_M:
                b = band_at(cells, g["x"], g["y"]) or "-"
                side[b]["on_road" if dd <= ROAD_LINE_M else "set_back"] += 1
    roadside = {b: dict(v, on_road_share=round(v["on_road"] / max(1, v["on_road"] + v["set_back"]), 2))
                for b, v in sorted(side.items())}
    return {"how": __doc__.split("\n\n")[1].strip(), "hostiles": len(foes), "groups": len(groups),
            "routes": {"road": len(road_routes), "cross": len(cross)},
            "speeds_ms": {"walk": round(WALK_MS, 2), "run": round(RUN_MS, 2)},
            "density": density, "spacing": spacing, "worst_5x5": windows, "added_by_road": roadside}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="spacing")
    sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("measure")
    m.add_argument("--out", type=Path)
    m.add_argument("--eco", type=Path, default=ECO)
    a = ap.parse_args(argv)
    got = measure(a.eco)
    txt = json.dumps(got, indent=1)
    if a.out:
        a.out.write_text(txt + "\n")
    for k, v in got["density"].items():
        print(f"density {k}: {v}")
    for k, v in got["spacing"].items():
        print(f"spacing {k}: {v}")
    print(f"worst 5x5 windows: {got['worst_5x5']}")
    print(f"added groups by roads (within {CORRIDOR_M:g} m): {got['added_by_road']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
