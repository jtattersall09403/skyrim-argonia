"""Roads clear of plants and grass: the world's roads (a place's way in from the road: tools/places/draft/roadway.py).

    python3 -m tools.newworld.world.roadclear refs  --plugin out/newworld/plugin     # no placed plant on a world road
    python3 -m tools.newworld.world.roadclear paint --plugin out/newworld/plugin     # no grassy paint on a road's surface

Two rules, each a fault list:

- refs: no placed plant (PLANTS: trees, palms, shrubs, herbs, ferns, reeds, mushrooms, water plants) stands within a
  road's half width (roadpaint.HALF_M by class) of a world road's spine (the database's road vertices; a segment both
  of whose ends lie on water is a bridge and left out, as the landcover leaves it out).
- paint: no land vertex of a triangle a road's walked corridor touches (the landcover's road distance within the
  half width plus a grass blade's reach, roadpatch.GRASS_REACH_M, then every vertex sharing a triangle with it:
  roadpatch.zero_set) keeps any grassy weight at all, every layer and a grassy base counted to the byte, read from
  the paint the world file writes (a road paint patch's row over the base's: roadpatch.tex_row). The engine grows a
  grassy layer's grass at full density at any opacity above 0, so the rule is exact 0.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from tools.newworld.world import roadpaint as rp
from tools.newworld.world import texture as tx

REPO = Path(__file__).resolve().parents[3]
DB = REPO / "newworld/story/data/db"
PLUGIN = REPO / "out/newworld/plugin"
UPM = 1 / rp.M_PER_UNIT
PLANTS = {"understorey", "canopy_tree", "herb", "reed", "fern", "mushroom", "palm", "water_plant"}


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []


@lru_cache(maxsize=1)
def world_roads(db: Path = DB):
    """(points [N, 2], half width in units [N], road id [N]) densified every 16 units along each road's land segments."""
    cls = {r["id"]: r["road_class_id"] for r in _jsonl(db / "road.jsonl")}
    verts: dict[str, list] = {}
    for v in _jsonl(db / "road_vertex.jsonl"):
        verts.setdefault(v["road_id"], []).append(v)
    pts, half, rid = [], [], []
    for r, vs in verts.items():
        vs.sort(key=lambda v: v["seq"])
        h = rp.HALF_M.get(cls.get(r), rp.HALF_M["minor"]) * UPM
        for a, b in zip(vs, vs[1:]):
            if a["on_water"] and b["on_water"]:
                continue
            p0 = np.array([a["world_x"], a["world_y"]]); p1 = np.array([b["world_x"], b["world_y"]])
            n = max(1, int(np.linalg.norm(p1 - p0) / 16))
            t = np.linspace(0, 1, n + 1)[:, None]
            pts.append(p0 + (p1 - p0) * t)
            half += [h] * (n + 1)
            rid += [r] * (n + 1)
    return np.concatenate(pts), np.array(half), np.array(rid)


@lru_cache(maxsize=1)
def _tree(db: Path = DB):
    from scipy.spatial import cKDTree
    P, H, R = world_roads(db)
    return cKDTree(P), H, R, P


def on_world_road(xy: np.ndarray, slack: float = 0.0, db: Path = DB) -> np.ndarray:
    """[N] the road id whose surface (half width + slack) holds each point, else ''."""
    T, H, R, _ = _tree(db)
    d, i = T.query(np.asarray(xy, float).reshape(-1, 2), k=8, distance_upper_bound=H.max() + slack + 1)
    out = np.full(len(d), "", dtype=object)
    for j in range(len(d)):
        for dd, ii in zip(d[j], i[j]):
            if np.isfinite(dd) and dd <= H[ii] + slack:
                out[j] = R[ii]
                break
    return out


def ref_faults(refs: list[dict], db: Path = DB, laid: list[dict] | None = None) -> list[str]:
    """A world flora ref (refs/flora rows: x, y, cls) of a plant class on a world road's walked surface: where the
    road is laid in pieces (refs/roads), under a piece's own top triangles in plan (roadpieces.plants_on, the rule
    the road-pieces stage clears by); where it is only painted, within its painted half width of its spine."""
    from tools.newworld import roadpieces as rpc
    laid = laid or []
    pieced = {r["road"].split(".")[0] for r in laid if r["cls"] in rpc.FLOOR_CLS}
    on = rpc.plants_on_refs([r for r in refs if "id" in r], laid)     # on a piece: anything of the plant layer
    pl = [r for r in refs if r.get("cls") in PLANTS or r.get("id") in on]
    if not pl:
        return []
    hit = on_world_road(np.array([[r["x"], r["y"]] for r in pl]), db=db)
    out = []
    for r, h in zip(pl, hit):
        if r.get("id") in on:
            out.append(f"plant {r.get('id')} ({r['cls']}, {r['base']}) at {round(r['x'])},{round(r['y'])} on road {on[r['id']]}'s pieces")
        elif h and str(h) not in pieced:
            out.append(f"plant {r.get('id')} ({r['cls']}, {r['base']}) at {round(r['x'])},{round(r['y'])} on road {h}'s surface")
    return out


def world_refs(plugin: Path = PLUGIN, box=None) -> list[dict]:
    """The world's placed flora (refs/flora), in a world box (x0, y0, x1, y1) when given (cell rows outside it unread)."""
    out = []
    for f in sorted((plugin / "refs/flora").glob("cy*.jsonl")):
        if box is not None:
            cy = int(f.stem[2:])
            if not (box[1] // 4096 - 1 <= cy <= box[3] // 4096 + 1):
                continue
        for r in _jsonl(f):
            if box is None or (box[0] <= r["x"] <= box[2] and box[1] <= r["y"] <= box[3]):
                out.append(r)
    return out


def grassy_at(plugin: Path, xy: np.ndarray) -> np.ndarray:
    """[N] the grassy materials' summed opacity at the vertex nearest each point, read from the paint the world file
    writes (the road paint patch's row over the base's); NaN off the painted grid."""
    from tools.newworld.world import roadpatch
    man = json.loads((plugin / "tex/manifest.json").read_text())
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    grassy = np.array([bool(m["grass"]) for m in roadpatch.materials(plugin)])
    maxl, qb, Q = int(man["max_layers"]), int(man["quad_bytes"]), tx.Q
    rows: dict[int, np.ndarray | None] = {}
    out = np.full(len(xy), np.nan)
    for j, (x, y) in enumerate(np.asarray(xy, float).reshape(-1, 2)):
        cx, cy = math.floor(x / 4096), math.floor(y / 4096)
        i = cx - g["cx0"]
        if not 0 <= i < g["cells_x"]:
            continue
        if cy not in rows:
            name = f"cy{cy:+04d}.bin"
            rows[cy] = (np.frombuffer(roadpatch.tex_row(plugin, name), np.uint8).reshape(-1, qb)
                        if (plugin / "tex" / name).exists() else None)
        a = rows[cy]
        if a is None:
            continue
        lx, ly = x - cx * 4096, y - cy * 4096
        qx, qy = min(int(lx // 2048), 1), min(int(ly // 2048), 1)
        vx, vy = int(round((lx - qx * 2048) / 128)), int(round((ly - qy * 2048) / 128))
        row = a[i * 4 + qy * 2 + qx]
        n = int(row[0])
        m = row[1:1 + maxl].astype(int)
        al = row[1 + maxl:].reshape(maxl - 1, Q * Q)[:, vy * Q + vx] / 255.0
        w = [max(0.0, 1 - al[:n - 1].sum())] + list(al[:n - 1])
        out[j] = sum(wi for wi, mi in zip(w, m[:n]) if grassy[mi])
    return out


def grass_bytes(row: np.ndarray, maxl: int, grassy: np.ndarray) -> np.ndarray:
    """[289] one written quadrant's grassy weight in bytes (0..255) at each vertex: its grassy alpha layers', and its
    base's (255 less the alphas) when the base is grassy. Any byte above 0 grows the layer's grass at full density."""
    Q = tx.Q
    n = int(row[0])
    m = row[1:1 + maxl].astype(int)
    al = row[1 + maxl:].reshape(maxl - 1, Q * Q).astype(np.int32)[:n - 1]
    g = (al * grassy[m[1:n]][:, None]).sum(0) if n > 1 else np.zeros(Q * Q, np.int32)
    if grassy[m[0]]:
        g = g + np.clip(255 - al.sum(0), 0, None)
    return g


def paint_faults(plugin: Path = PLUGIN, lc: Path = tx.LC, near_water: bool = False) -> list[str]:
    """Land vertices of the triangles a road's walked corridor touches (roadpatch.zero_set) that keep any grassy
    weight at all (near_water: only the road's surface inside the base's fade toward water)."""
    from tools.newworld.world import roadpatch as rpt
    man = json.loads((plugin / "tex/manifest.json").read_text())
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    grassy = np.array([bool(m["grass"]) for m in rpt.materials(plugin)])
    maxl, qb, Q = int(man["max_layers"]), int(man["quad_bytes"]), tx.Q
    F = rpt.Fields(lc, g)
    bad, n_surf, worst = 0, 0, []
    for name in man["shards"]:
        cy = int(name[2:-4])
        S = rpt.targets(*F.row(cy)) if near_water else F.zero_row(cy)
        if not S.any():
            continue
        a = np.frombuffer(rpt.tex_row(plugin, name), np.uint8).reshape(-1, qb)
        for i, q in zip(*np.nonzero(S.any((2, 3)))):
            gw = grass_bytes(a[i * 4 + q], maxl, grassy).reshape(Q, Q)
            s = S[i, q]
            n_surf += int(s.sum())
            over = s & (gw > 0)
            if over.any():
                bad += int(over.sum())
                vy, vx = np.argwhere(over)[np.argmax(gw[over])]
                qy, qx = divmod(int(q), 2)
                worst.append((float(gw[over].max()) / 255, (g["cx0"] + int(i)) * 4096 + qx * 2048 + int(vx) * 128,
                              cy * 4096 + qy * 2048 + int(vy) * 128))
    worst.sort(reverse=True)
    print(f"road paint: {n_surf} vertices of the roads' walked triangles on land{' near water' if near_water else ''}, "
          f"{bad} with any grassy weight" + (f"; worst {worst[0][0]:.2f} at {worst[0][1]},{worst[0][2]}" if worst else ""))
    return [f"road corridor at {x},{y} keeps grassy paint {w:.3f}" for w, x, y in worst[:50]] + (
        [f"... {bad - 50} more road-corridor vertices with grassy paint"] if bad > 50 else [])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("refs", "paint"))
    ap.add_argument("--plugin", type=Path, default=PLUGIN)
    ap.add_argument("--landcover", type=Path, default=tx.LC)
    a = ap.parse_args(argv)
    if a.cmd == "refs":
        from tools.newworld import roadpieces as rpc
        bad = ref_faults(world_refs(a.plugin), laid=rpc.read_refs(a.plugin) if (a.plugin / "refs/roads").exists() else [])
        print(f"road refs: {len(bad)} plants on a world road's surface" + (f"; first {bad[0]}" if bad else ": PASS"))
    else:
        bad = paint_faults(a.plugin, a.landcover)
    for f in bad[:30]:
        print(f"  FAIL {f}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
