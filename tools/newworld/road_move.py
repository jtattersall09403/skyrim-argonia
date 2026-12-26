"""One road made, moved or taken away, with all that belongs to it, and no other (the skill world-roads).

The world remembers where each road stands: `out/newworld/built/road_lines.json`, each road's line as it was last laid.
A `road` edit sets the line of the database against it, and two steps here do what no layer's tool can see for itself:

    python3 -m tools.newworld.road_move fields    # where the painter and the placer find a road: the distance, class and
                                                  # surface of the ground beside the old line and the new, all else as it was
    python3 -m tools.newworld.road_move flora     # the plants: the road's own fences, rocks and shrubs taken up from the old
                                                  # line; what stands on the new line cleared; its roadside laid there; and
                                                  # the strip it has left given back to the plants of its country

Both work only in an edit (NW_EDIT) and touch only what stands by the two lines. `fields` writes `roads/read/` (road, roadcls,
flags: the landcover's own arrays with those stretches written anew), which every reader opens through relief_read.lc.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "out/newworld"
LINES = "built/road_lines.json"
READ = "roads/read"
NAMES = ("road", "roadcls", "flags")
NEAR = 33                # samples (60 m): what a road's distance reaches in the paint, the canopy and the placer's rules
OWN = 14.0               # metres from a line: its fences, rocks and verge stand within this
REFILL = "/refill"       # a plant given back to a strip a road left


def lines_of(db: Path) -> dict[str, dict]:
    """{road: {"cls": its class, "v": [[x, y, on water], ...]}} of the road tables."""
    def rows(t):
        return [json.loads(ln) for ln in (db / f"{t}.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    cls, got = {str(r["id"]): r["road_class_id"] for r in rows("road")}, defaultdict(list)
    for v in sorted(rows("road_vertex"), key=lambda v: (str(v["road_id"]), v["seq"])):
        got[str(v["road_id"])].append([v["world_x"], v["world_y"], bool(v["on_water"])])
    return {k: {"cls": cls.get(k, "minor"), "v": v} for k, v in got.items()}


def standing(out: Path) -> dict[str, dict]:
    p = Path(out) / LINES
    return json.loads(p.read_text()) if p.exists() else {}


def moved_lines(out: Path, db: Path, roads) -> dict[str, dict]:
    """{road: {"was": its line as laid or None, "now": its line as the database has it or None}} for the edit's roads."""
    was, now = standing(out), lines_of(db)
    return {r: {"was": was.get(r), "now": now.get(r)} for r in sorted(roads)}


def densify(line: dict | None, step: float) -> np.ndarray:
    """Points along a line's dry stretches, `step` units apart."""
    v, pts = (line or {}).get("v") or [], []
    for a, b in zip(v, v[1:]):
        if a[2] and b[2]:
            continue
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    return np.array(pts, float).reshape(-1, 2)


# ---- where a road is, for every reader --------------------------------------------------------------------------------

def fields(out: Path, edit: dict, base_roads: set) -> int:
    """The landcover's road arrays with the ground beside the old and new lines written anew; the samples changed."""
    from scipy import ndimage as ndi
    from tools.newworld import landcover as L
    from tools.newworld.world import relief_read as RR
    leg = json.loads((out / "landcover/legend.json").read_text())
    ox, oy = leg["origin_world"]
    cur = {n: np.load(RR.lc(out / "landcover", n)) for n in NAMES}
    H, W = cur["road"].shape
    stand, changed = standing(out), 0
    for rid, m in edit["lines"].items():
        # a road laid since the base has its look from its pieces alone; the base's painter never knew it
        if m["was"] == m["now"] or rid not in base_roads:
            continue
        pts = np.concatenate([densify(m["was"], L.SAMPLE / 2), densify(m["now"], L.SAMPLE / 2)])
        if not len(pts):
            continue
        r, c = np.rint((oy - pts[:, 1]) / L.SAMPLE).astype(int), np.rint((pts[:, 0] - ox) / L.SAMPLE).astype(int)
        r0, r1 = max(int(r.min()) - NEAR - 45, 0), min(int(r.max()) + NEAR + 46, H)
        c0, c1 = max(int(c.min()) - NEAR - 45, 0), min(int(c.max()) + NEAR + 46, W)
        segs = []
        now = {**{k: v for k, v in stand.items() if k in base_roads}, **{k: x["now"] for k, x in edit["lines"].items() if x["now"]}}
        for k, x in edit["lines"].items():
            if not x["now"]:
                now.pop(k, None)
        for line in now.values():
            k = 1 if line["cls"] == "major" else 2
            for a, b in zip(line["v"], line["v"][1:]):
                ra, ca, rb, cb = (oy - a[1]) / L.SAMPLE - r0, (a[0] - ox) / L.SAMPLE - c0, (oy - b[1]) / L.SAMPLE - r0, (b[0] - ox) / L.SAMPLE - c0
                if a[2] and b[2] or max(ra, rb) < -L.ROAD_EXACT or min(ra, rb) > r1 - r0 + L.ROAD_EXACT \
                        or max(ca, cb) < -L.ROAD_EXACT or min(ca, cb) > c1 - c0 + L.ROAD_EXACT:
                    continue
                segs.append((ra, ca, rb, cb, k))
        on = np.ones((r1 - r0, c1 - c0), bool)
        on[r - r0, c - c0] = False
        near = ndi.distance_transform_edt(on) <= NEAR
        if segs and any(0 <= s[0] < r1 - r0 and 0 <= s[1] < c1 - c0 or 0 <= s[2] < r1 - r0 and 0 <= s[3] < c1 - c0 for s in segs):
            rd, rc = L.road_field((r1 - r0, c1 - c0), segs)
        else:
            rd, rc = np.full(near.shape, 6000.0, np.float32), np.zeros(near.shape, np.uint8)
        road = np.clip(np.rint(rd * L.M_PER_S * 10), 0, 6000).astype(np.uint16)
        cls = np.where(rd * L.M_PER_S < 100, rc, 0).astype(np.uint8)
        surf = ((road < 35) & (cls == 1)) | ((road < 20) & (cls == 2))
        w = (slice(r0, r1), slice(c0, c1))
        flags = (cur["flags"][w] & ~np.uint8(8)) | surf.astype(np.uint8) * 8
        for n, new in (("road", road), ("roadcls", cls), ("flags", flags)):
            put = np.where(near, new, cur[n][w]).astype(cur[n].dtype)
            changed += int((put != cur[n][w]).sum())
            cur[n][w] = put
    d = out / READ
    d.mkdir(parents=True, exist_ok=True)
    if changed:
        for n, a in cur.items():
            tmp = d / f"{n}.tmp.npy"
            np.save(tmp, a)
            os.replace(tmp, d / f"{n}.npy")
    f = d / "cells.json"
    cells = {tuple(c) for c in (json.loads(f.read_text())["cells"] if f.exists() else [])}
    for m in edit["lines"].values():
        for q in np.concatenate([densify(m["was"], 512.0), densify(m["now"], 512.0)]) if m["was"] != m["now"] else ():
            cells |= {(int((q[0] + i) // 4096), int((q[1] + j) // 4096)) for i in (-1400, 0, 1400) for j in (-1400, 0, 1400)}
    if cells:
        f.write_text(json.dumps({"cells": sorted(map(list, cells))}))
    for rid, m in edit["lines"].items():
        if m["now"]:
            stand[rid] = m["now"]
        else:
            stand.pop(rid, None)
    p = out / LINES
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(stand, sort_keys=True, separators=(",", ":")))
    os.replace(tmp, p)
    return changed


# ---- the plants ---------------------------------------------------------------------------------------------------------

def _roads(P, lines: dict):
    """A placer's Roads over the given lines alone."""
    from scipy.spatial import cKDTree
    edge_m = {r["id"]: r["paint_full_m"] for r in P.jsonl("road_class")}
    R = P.Roads.__new__(P.Roads)
    pts, edge, segs = [np.zeros((0, 2))], [np.zeros(0)], []
    for rid, line in lines.items():
        e = edge_m[line["cls"]]
        for a, b in zip(line["v"], line["v"][1:]):
            if a[2] and b[2]:
                continue
            p0, p1 = np.array(a[:2], float), np.array(b[:2], float)
            n = max(1, int(np.linalg.norm(p1 - p0) / P.UPM))
            pts.append(p0 + (p1 - p0) * np.linspace(0, 1, n + 1)[:, None])
            edge.append(np.full(n + 1, e))
            segs.append((p0, p1, e, rid))
    R.pts, R.edge, R.segs = np.concatenate(pts), np.concatenate(edge), segs
    R.tree = cKDTree(R.pts if len(R.pts) else np.array([[1e12, 1e12]]))
    if not len(R.pts):
        R.pts, R.edge = np.array([[1e12, 1e12]]), np.zeros(1)
    return R


def flora(out: Path, edit: dict, log=print) -> dict:
    """The plant layer's standing files (plugin/patch/flora) changed beside the edit's roads alone."""
    from scipy.spatial import cKDTree
    from tools.newworld.place import patch as FP
    from tools.newworld.place import place as P
    d = out / "plugin/patch/flora"
    lines = {r: m for r, m in edit["lines"].items() if m["was"] != m["now"]}
    if not lines:
        log("road's plants: its line is as it was: nothing by it changes")
        return {}
    P._init()
    W, pal = P._W, P._P
    stand = standing(out)                                            # `fields` has written the new lines into it
    old, new = _roads(P, {r: m["was"] for r, m in lines.items() if m["was"]}), _roads(P, {r: m["now"] for r, m in lines.items() if m["now"]})
    others, every = _roads(P, {r: x for r, x in stand.items() if r not in lines}), _roads(P, stand)
    P._R = every                                                     # the rules keep clear of the roads as they now stand
    reach = {tuple(c) for c in edit["cells"]}
    rows = sorted({y for _, y in reach})
    text = {cy: (d / FP.shard(cy)).read_text(encoding="utf-8").splitlines() if (d / FP.shard(cy)).exists() else [] for cy in rows}
    taken = {int(json.loads(ln)["fid"], 16) for f in d.glob("cy*.jsonl") for ln in f.read_text(encoding="utf-8").splitlines() if ln}
    n = {"taken up with the old line": 0, "cleared from the new line": 0, "laid by the new line": 0, "given back to the strip it left": 0}
    kept: dict[int, list[str]] = {}
    here: dict[tuple, list[dict]] = defaultdict(list)
    had = {"dress": False, "verge": False}
    fresh_road = any(m["was"] is None for m in lines.values())
    for cy, ls in text.items():
        got = []
        for ln in ls:
            if not ln:
                continue
            o = json.loads(ln)
            x, y = o["pos"][:2]
            if tuple(o["cell"]) in reach:
                do, dn = old.tree.query([x, y])[0] / P.UPM, others.tree.query([x, y])[0] / P.UPM
                if o["cls"].startswith("road_"):
                    if do <= OWN and do <= dn:
                        had["verge" if o["id"].endswith("/verge") else "dress"] = True
                        n["taken up with the old line"] += 1
                        continue
                if new.clear(np.array([x]), np.array([y]))[0] < (0.5 if o["cls"].startswith("road_") else 0.0) or \
                        new.tree.query([x, y])[0] < 12 * P.UPM and P.road_shortfall(W, pal, new, {"base": o["key"], "pos": o["pos"], "rot": o["rot"], "scale": o["scale"]}) > 0:
                    n["cleared from the new line"] += 1
                    continue
                here[tuple(o["cell"])].append(o)
            got.append(ln)
        kept[cy] = got
    add: list[dict] = []

    def free_of(q, spots) -> bool:
        return not len(spots) or cKDTree(spots).query(q)[0] >= P.MIN_SPACING_M * P.UPM

    def spots(c) -> np.ndarray:
        return np.array([o["pos"][:2] for o in here[c]] + [r["pos"][:2] for r in add if tuple(r["cell"]) == c], float).reshape(-1, 2)

    def take(refs, end: str, what: str) -> None:
        for r in refs:
            c = tuple(r["cell"])
            if c not in reach or not free_of(r["pos"][:2], spots(c)):
                continue
            r.pop("_r", None)
            r.pop("_h", None)
            r["id"] = P.ident(r["base"], r["pos"][0], r["pos"][1], r["cell"]) + end
            r["fid"] = f"{FP.free_fid(r['id'], taken):06X}"
            add.append(r)
            n[what] += 1
    lay = _roads(P, {})
    lay.pts, lay.edge, lay.tree, lay.segs = every.pts, every.edge, every.tree, new.segs
    if new.segs and (had["dress"] or fresh_road):
        take(P.dressing(W, pal, lay), "/road", "laid by the new line")
    if new.segs and (had["verge"] or fresh_road):
        local: dict = defaultdict(lambda: defaultdict(set))
        for c, os_ in here.items():
            for o in os_:
                if "\\trees\\" not in o.get("model", "").lower():
                    for k in ((c[0] + i, c[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                        local[k][o["cls"]].add(o["db"])
        fences = [("road_fence", *o["pos"][:2]) for os_ in here.values() for o in os_ if o["cls"] == "road_fence"] + \
                 [("road_fence", *r["pos"][:2]) for r in add if r["cls"] == "road_fence"]
        take(FP.seat_verge(P.verge_dressing(W, pal, lay, reach, local, fences)), "/verge", "laid by the new line")
    # the strip the road left: what the country's own rules put there now, only there, clear of all that stands
    factor = {i: x["factor"] for i, x in FP.enumerate_habitats(json.loads((out / "plugin/placed/flora/manifest.json").read_text()))}
    left = {(int(x // P.CELL), int(y // P.CELL)) for x, y in old.pts if x < 1e11} & reach
    for c in sorted(left):
        if not FP.holds(W.grid, W.habitat.shape, *c):
            continue
        pre = [FP.internal(o) for o in here[c] if o["cls"].startswith("road_")]
        got = []
        for r in FP.replace(*c, pre, factor):
            q = np.array(r["pos"][:2])
            was = float(old.clear(q[:1], q[1:])[0])
            tree = r["cls"] in P.TREES
            if was < (P.TREE_VERGE[1] if tree else 0.5) and float(every.clear(q[:1], q[1:])[0]) > (P.TREE_VERGE[0] if tree else 0.5):
                got.append(r)
        take(got, REFILL, "given back to the strip it left")
    bases = json.loads((d / "bases.json").read_text())
    have, db_of = {b["key"] for b in bases["bases"]}, {v: k for k, v in pal.key_of.items()}
    for r in add:
        rec = pal.rec[r["base"]]
        if r["base"] not in have:
            bases["bases"].append(P.base_row(r["base"], rec, pal.tex_audit(rec["model"]), db_of.get(r["base"]), pal.class_of.get(db_of.get(r["base"]))))
            have.add(r["base"])
        kept.setdefault(r["cell"][1], []).append(P.shard_line(r, rec))
    for cy, ls in kept.items():
        if ls != [x for x in text.get(cy, []) if x]:
            tmp = d / (FP.shard(cy) + ".tmp")
            tmp.write_text("\n".join(ls) + ("\n" if ls else ""), encoding="utf-8")
            os.replace(tmp, d / FP.shard(cy))
    (d / "bases.json").write_text(json.dumps(bases, indent=1))
    man = json.loads((d / "manifest.json").read_text())
    FP.seal(d, d, man.get("patched_cells", []))
    log("road's plants: " + ", ".join(f"{v} {k}" for k, v in n.items()))
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("fields", "flora"))
    a = ap.parse_args(argv)
    from tools.newworld import edited
    e = edited.edit()
    if e is None or not e.get("lines"):
        print("refused: a road is moved by its edit alone: tools/newworld/edit.sh road --road <id>", file=sys.stderr)
        return 2
    if a.cmd == "fields":
        base = json.loads((REPO / "newworld/sources/ground_base.json").read_text()).get("roads", {}).get("ids", [])
        print(f"road's place on the ground: {fields(OUT, e, set(map(str, base)))} samples beside its old line and its new one")
        return 0
    flora(OUT, e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
