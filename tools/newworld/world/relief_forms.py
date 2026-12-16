"""The relief layer's explicit forms, written once from landforms.json's `discrete` and `fits` rows into
newworld/sources/relief/forms.jsonl, which is then the source of truth (edited by hand, never written over: `forms`
refuses while the file exists unless --again).

Each form stands clear of every road (its radius plus `road_clear_m`) and of every place (its radius, the place's
footprint and `place_clear_m`), on land at least 90 m from water (`water_clear_m` for a fit). A place's fit (plan
section 4b, extended to every place of a relief region): a ruin, fort or keep gets a tower to head for beside it; a
camp or outpost a bank across its far side, so it sits in a hollow with its road the way out; a mine, quarry, cave or
den a knoll beside it. Each is set on the bearing furthest from any road that keeps its clearances.
"""
from __future__ import annotations

import json
import sys

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from tools.newworld.world.relief_layer import (CELL, DB, FLAT, HALO, M, SRC, World, block_list, jsonl)


def _lobes(rng):
    return [[3, round(float(rng.uniform(0.1, 0.2)), 3), round(float(rng.uniform(0, 6.28)), 3)],
            [5, round(float(rng.uniform(0.04, 0.09)), 3), round(float(rng.uniform(0, 6.28)), 3)],
            [11, round(float(rng.uniform(0.02, 0.05)), 3), round(float(rng.uniform(0, 6.28)), 3)]]


def candidates(w: World, names: list[str]) -> dict[str, np.ndarray]:
    """{region: [[row, col, dw m, margin], ...]} every 4th sample of land 90 m or more from water."""
    out = {n: [] for n in names}
    idx = {w.regions.index(n): n for n in names}
    h = HALO * CELL
    for r0, r1, c0, c1 in block_list(w):
        a0, a1, b0, b1 = w.window(r0 - h, r1 + h, c0 - h, c1 + h)
        reg = np.asarray(w.region[r0:r1:4, c0:c1:4])
        if not np.isin(reg, list(idx)).any():
            continue
        land = np.asarray(w.lim[a0:a1, b0:b1]) > 0
        dw = ndi.distance_transform_edt(land) * M
        dws = dw[r0 - a0:r1 - a0:4, c0 - b0:c1 - b0:4]
        fl = np.asarray(w.flags[r0:r1:4, c0:c1:4])
        for i, n in idx.items():
            rr, cc = np.nonzero((reg == i) & (dws > 90))
            if len(rr):
                out[n].append(np.c_[rr * 4 + r0, cc * 4 + c0, dws[rr, cc], (fl[rr, cc] & 4) > 0])
    return {n: (np.concatenate(v) if v else np.zeros((0, 4))) for n, v in out.items()}


def main(out) -> int:
    dest = SRC / "forms.jsonl"
    if dest.exists() and "--again" not in sys.argv:
        print(f"{dest} exists: it is the source now; edit it by hand (or --again to write it afresh)")
        return 1
    w = World(out)
    cfg = json.loads((SRC / "landforms.json").read_text())
    P = jsonl(DB / "place.jsonl")
    rvx = np.array([[q["world_x"], q["world_y"]] for q in jsonl(DB / "road_vertex.jsonl")])
    roads = cKDTree(rvx / 70.0)
    places = [(np.array([p["world_x"], p["world_y"]]) / 70.0, p.get("footprint_radius_m") or 40.0, p) for p in P]
    clear_road, clear_place = cfg["fits"]["road_clear_m"], cfg["fits"]["place_clear_m"]
    forms: list[dict] = []

    def clear(xy_m, rad, skip=None):
        if roads.query(xy_m)[0] < rad + clear_road:
            return False
        for pxy, pr, p in places:
            if p["id"] != skip and np.hypot(*(xy_m - pxy)) < rad + pr + clear_place:
                return False
        return all(np.hypot(*(xy_m - np.array([f["x"], f["y"]]) / 70.0)) > rad + f["r"] * f.get("len", 1) + 60 for f in forms)

    names = [n for n in cfg["discrete"] if n in w.regions]
    cand = candidates(w, names)
    for name in names:
        for spec in cfg["discrete"][name]:
            rng = np.random.default_rng(spec["seed"])
            c = cand[name]
            if "margin" in spec:
                c = c[c[:, 3] == (1 if spec["margin"] else 0)]
            if not len(c):
                continue
            placed = []
            tries = spec.get("n_try", spec.get("n", 9) * 40)
            for _ in range(tries):
                r, col = c[rng.integers(len(c))][:2]
                rad = float(rng.uniform(*spec["r"]))
                if any(np.hypot(r - a, col - b) * M < spec["spacing_m"] for a, b in placed):
                    continue
                if spec.get("margin"):   # a backdrop form stands wholly past the walked land
                    k = int(rad / M) + 2
                    win = np.asarray(w.flags[max(int(r) - k, 0):int(r) + k + 1, max(int(col) - k, 0):int(col) + k + 1])
                    if not ((win & 4) > 0).all():
                        continue
                x, y = col * 128 + w.ox, w.oy - r * 128
                if not clear(np.array([x, y]) / 70.0, rad):
                    continue
                f = {"id": f"{name}.{spec['kind']}.{len(placed) + 1:02d}", "region": name, "kind": spec["kind"],
                     "x": round(float(x), 1), "y": round(float(y), 1), "r": round(rad, 1), "why": "region form"}
                if spec["kind"] != "pit":
                    f["h"] = round(float(rng.uniform(*spec["h"])), 1)
                    f["lobes"] = _lobes(rng)
                    f["top"] = 0.5 if spec["kind"] == "tower" else 0.75
                    if spec.get("margin"):
                        f["why"] = "backdrop tower past the map's edge"
                forms.append(f)
                placed.append((r, col))
                if spec["kind"] == "pit" and len(placed) >= spec["n"]:
                    break
    # the forms fitted to places, every place of a relief region
    fits = cfg["fits"]
    relief = set(cfg["regions"]) - set(FLAT)
    for pxy, pr, p in places:
        if p.get("region_id") not in relief or p.get("on_water"):
            continue
        kind = next((k for k in ("tower", "bank", "knoll") if p["place_kind_id"] in fits[k]["kinds"]), None)
        if kind is None:
            continue
        spec = fits[kind]
        best = None
        for dist in [*spec["dist_m"], 140, 300, 380]:
            for bearing in range(0, 360, 15):
                a = np.radians(bearing)
                xy = pxy + dist * np.array([np.sin(a), np.cos(a)])
                rad = spec["r"] * 1.5 if kind == "bank" else spec["r"]
                r, c = w.rc(xy[0] * 70, xy[1] * 70)
                if not (0 <= r < w.H and 0 <= c < w.W) or w.lim[int(r), int(c)] <= 0:
                    continue
                if w.regions[int(w.region[int(r), int(c)])] not in relief:
                    continue
                k = int(spec["r"] / M) + 1
                land = np.asarray(w.lim[max(int(r) - k, 0):int(r) + k + 1, max(int(c) - k, 0):int(c) + k + 1]) > 0
                if not land.all():
                    continue
                if not clear(xy, rad, skip=p["id"]):
                    continue
                d_road = roads.query(xy)[0]
                if best is None or d_road > best[0]:
                    best = (d_road, bearing, dist, xy)
            if best:
                break
        if not best:
            continue
        d_road, bearing, dist, xy = best
        f = {"id": f"fit.{p['id']}", "region": p["region_id"], "kind": kind, "place": p["id"],
             "x": round(float(xy[0] * 70), 1), "y": round(float(xy[1] * 70), 1), "h": spec["h"], "r": spec["r"],
             "why": {"tower": f"a tower to head for beside the {p['place_kind_id']}, {dist} m off",
                     "bank": f"a bank across the far side of the {p['place_kind_id']}, {dist} m off: it sits in a hollow, its road the way out",
                     "knoll": f"a knoll beside the {p['place_kind_id']}, {dist} m off"}[kind]}
        if kind == "bank":
            f["len"], f["axis"] = spec["len"], float(-bearing)
        else:
            f["lobes"] = _lobes(np.random.default_rng(len(forms)))
            f["top"] = 0.5
            if kind == "knoll":
                f.pop("lobes")
        forms.append(f)
    dest.write_text("".join(json.dumps(f) + "\n" for f in forms))
    from collections import Counter
    print(f"relief forms: {len(forms)} rows -> {dest}: {dict(Counter(f['kind'] for f in forms))}, "
          f"{sum(1 for f in forms if f['id'].startswith('fit.'))} fitted to places")
    return 0
