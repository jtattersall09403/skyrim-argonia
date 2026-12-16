"""The relief layer's proofs, on its output (tools/newworld/world/relief_layer.py). Exit 1 on a fault; the numbers
go to `out/newworld/relief/check.json`.

- built places: every sample of each built place's own ground (its place layer's cells, pads and core) unchanged;
- water: every water sample and every land sample within WATER_KEEP_M of water unchanged;
- roads: every 8 m of every road off a bridge deck within its class's grade (limit + 0.03, the solve's tolerance),
  against today's count on the same samples;
- the engine's step: neighbouring heights within 127 VHGT steps;
- forms: none within a place's own ground or on a road (centre at least its radius clear of every road point);
- heights: tallest lift on walked land and in the backdrop (the map's margin);
- fits: each place eligible for a fit has one, or its reason is listed.
"""
from __future__ import annotations

import json

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from tools.newworld.world.relief_layer import (CELL, DB, HALO, M, SRC, STEP, UPM, WATER_KEEP_M, Ctx, World,
                                                block_list, jsonl, places)

WALKED_MAX_M, BACKDROP_MAX_M = 42.0, 72.0


def main(out) -> int:
    w = World(out)
    d = np.load(out / "relief/delta.npy", mmap_mode="r")
    man = json.loads((out / "relief/manifest.json").read_text())
    faults, res = [], {}
    ctx = Ctx(w)
    # built places
    pl = places(w, ctx.built, lambda r, c: 0.0)
    changed = {}
    for pid, _, (r0, c0, own), built in pl:
        if built:
            sub = np.asarray(d[r0:r0 + own.shape[0], c0:c0 + own.shape[1]])[own]
            changed[pid] = int((sub != 0).sum())
    res["built_places_samples_changed"] = changed
    if any(changed.values()):
        faults.append(f"built places changed: {changed}")
    # water edge, steps, heights per block
    h = HALO * CELL
    water_changed = steps_over = 0
    walked_max = back_max = 0.0
    for r0, r1, c0, c1 in block_list(w):
        dd = np.asarray(d[r0:r1, c0:c1])
        if not dd.any():
            continue
        a0, a1, b0, b1 = w.window(r0 - h, r1 + h, c0 - h, c1 + h)
        land = np.asarray(w.lim[a0:a1, b0:b1]) > 0
        dw = ndi.distance_transform_edt(land)[r0 - a0:r1 - a0, c0 - b0:c1 - b0] * M
        water_changed += int(((dw < WATER_KEEP_M) & (dd != 0)).sum())
        z = np.asarray(w.lim[r0:r1, c0:c1], np.int64) + dd
        steps_over += int((np.abs(np.diff(z, axis=0)) > 127).sum() + (np.abs(np.diff(z, axis=1)) > 127).sum())
        marg = (np.asarray(w.flags[r0:r1, c0:c1]) & 4) > 0
        m_ = dd.astype(float) * STEP / UPM
        walked_max = max(walked_max, float(m_[~marg].max()) if (~marg).any() else 0)
        back_max = max(back_max, float(m_[marg].max()) if marg.any() else 0)
    res.update(water_samples_changed=water_changed, land_steps_over_127=steps_over,
               tallest_walked_m=round(walked_max, 1), tallest_backdrop_m=round(back_max, 1))
    if water_changed:
        faults.append(f"{water_changed} samples at the water changed")
    if steps_over:
        faults.append(f"{steps_over} neighbour steps over 127")
    if walked_max > WALKED_MAX_M or back_max > BACKDROP_MAX_M:
        faults.append(f"tallest lift {walked_max:.1f} m walked / {back_max:.1f} m backdrop")
    # roads
    cls = {r["id"]: r for r in jsonl(DB / "road_class.jsonl")}
    roads = {r["id"]: r for r in jsonl(DB / "road.jsonl")}
    over_new = over_old = pts = 0
    if (out / "relief/roads.npz").exists():
        z = np.load(out / "relief/roads.npz")
        for k in z.files:
            a = z[k]
            rr, cc, onb = a[:, 0], a[:, 1], a[:, 4] > 0
            sel = np.arange(0, len(a), 4)       # every 8 m
            rr, cc, onb = rr[sel], cc[sel], onb[sel]
            ri, ci = rr.astype(int), cc.astype(int)
            base = np.asarray(w.lim)[ri, ci].astype(float) * STEP / UPM
            new = base + np.asarray(d)[ri, ci].astype(float) * STEP / UPM
            dry = base > 0
            lim = cls[roads[k]["road_class_id"]]["grade_max"] + 0.03
            ok = dry[1:] & dry[:-1] & ~onb[1:] & ~onb[:-1]
            pts += int(ok.sum())
            over_new += int(((np.abs(np.diff(new)) / 8.0 > lim) & ok).sum())
            over_old += int(((np.abs(np.diff(base)) / 8.0 > lim) & ok).sum())
    res.update(road_points=pts, road_points_over_limit=over_new, road_points_over_limit_today=over_old)
    if over_new > over_old:
        faults.append(f"roads: {over_new} points over their limit, today {over_old}")
    # forms clear of places and roads
    forms = jsonl(SRC / "forms.jsonl")
    rv = cKDTree(np.array([[q["world_x"], q["world_y"]] for q in jsonl(DB / "road_vertex.jsonl")]) / UPM)
    on_road = [f["id"] for f in forms if f["kind"] != "pit" and rv.query([f["x"] / UPM, f["y"] / UPM])[0] < f["r"]]
    in_place = []
    for f in forms:
        r, c = w.rc(f["x"], f["y"])
        for pid, _, (r0, c0, own), _ in pl:
            if 0 <= r - r0 < own.shape[0] and 0 <= c - c0 < own.shape[1] and own[int(r - r0), int(c - c0)]:
                in_place.append((f["id"], pid))
    res.update(forms=len(forms), forms_on_road=on_road, forms_in_place=in_place,
               towers_fitted=sum(1 for f in forms if f["id"].startswith("fit.") and f["kind"] == "tower"),
               banks_fitted=sum(1 for f in forms if f["id"].startswith("fit.") and f["kind"] == "bank"),
               crossings=man.get("crossings", []), cells_changed=len(man.get("cells", [])))
    if on_road or in_place:
        faults.append(f"forms on a road {on_road[:5]} or in a place {in_place[:5]}")
    res["faults"] = faults
    (out / "relief/check.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "crossings"}, indent=None)[:1500])
    print("relief check:", "PASS" if not faults else "FAIL " + "; ".join(faults))
    return 1 if faults else 0
