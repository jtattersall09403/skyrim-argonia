"""A kit road's open end met by the land (skill place-kit-ground, Edges and ends).

    python -m tools.places.kit_ends gideon,giovesse --land <ProjectDraft>/LAND.npz [--write]

A kit lays its paving on its own ground, and our land falls away from that ground at the edge of the kit's patch. Between
road walls the gap is shut in; where a road has no wall, its end above all, the paving hangs in the air and a walker meets
a step he cannot climb. This finds each stretch of paving on the rim of the kit's patch that stands more than GAP over ours
and has a side no kit model closes, and with `--write` adds to `land.jsonl` the rows that raise the land to just under
the paving there and let it fall away at PITCH in every direction no wall stops, down to our ground or to the water's
edge: paving over water is a landing or a bridge, and no water is raised dry. Each cell goes to the
place that writes it already, else to the first place named. Exit 1 while a stretch is left."""
from __future__ import annotations

import argparse
import heapq
import re
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K
from tools.places import kit_land as L
from tools.places.kit_intake import UNITS, load

STEP, GAP, UNDER, NEAR, PITCH, LEAST = L.STEP, 40., 8., 56., .28, 3
WHY = "the land raised to meet the open end of a kit road (python -m tools.places.kit_ends)"
PROPS = re.compile(r"Pier|Wing|Post")       # a road's named parts that stand under or beside it
ROUND = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


def beds(P: np.ndarray, kit, weight) -> dict[tuple[int, int], float]:
    """{vertex: the height just under the lowest paving of its four squares}, for paving that lies on the kit's ground
    (`kit(points)`, their heights) where that ground gives way to ours (`weight(points)` under 1): farther in, what stands
    over our land is a bridge or a quay, and meant to."""
    P = P[(np.abs(P[:, 2] - kit(P)) < NEAR) & (weight(P) < .98)]
    c = np.floor(P[:, :2] / STEP).astype(int)
    V = np.concatenate([c + d for d in ((0, 0), (1, 0), (0, 1), (1, 1))])
    u, at = np.unique(V, axis=0, return_inverse=True)
    z = np.full(len(u), np.inf)
    np.minimum.at(z, at.ravel(), np.tile(P[:, 2], 4))
    return {tuple(map(int, v)): float(h) - UNDER for v, h in zip(u, z)}


def ends(bed: dict, ground, shut, wet=lambda *v: False) -> list[dict]:
    """The open stretches: [{vertex: height}] with the fall of the land from each. `shut(a, b, z)`: whether a wall stands
    between two vertices at the height z. `wet(x, y)`: whether water stands there, which is left as it is."""
    low = {v: h for v, h in bed.items() if h - ground(*v) > GAP and not wet(*v)}
    seen, out = set(), []
    for v in low:
        if v in seen:
            continue
        mine, todo, opens = set(), [v], False
        seen.add(v)
        while todo:
            a = todo.pop()
            mine.add(a)
            for d in ROUND:
                b = (a[0] + d[0], a[1] + d[1])
                if b in mine or (b in bed and b not in low) or shut(a, b, low[a] - 16):
                    continue
                if b in low:
                    if b not in seen:
                        seen.add(b)
                        todo.append(b)
                elif low[a] - ground(*b) > GAP:
                    opens = True
        if not opens or len(mine) < LEAST:
            continue
        top = {a: low[a] for a in mine}
        heap = [(-h, a) for a, h in top.items()]
        heapq.heapify(heap)
        while heap:                                       # the land falls away from the bed, round no wall
            h, a = heapq.heappop(heap)
            if -h < top[a]:
                continue
            for d in ROUND:
                b = (a[0] + d[0], a[1] + d[1])
                t = -h - PITCH * STEP * np.hypot(*d)
                if b in bed:
                    t = min(t, bed[b])
                if t > max(top.get(b, -np.inf), ground(*b) + 4) and not wet(*b) and not shut(a, b, -h - 16):
                    top[b] = t
                    heapq.heappush(heap, (-t, b))
        out.append(top)
    return out


def walls(places: list[str]):
    """`shut` over every kit piece that is not itself paving."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    table, geo, T = load(), {}, []
    for r in (r for p in places for r in K.rows_of(p)):
        name = table.get(r["base"], {}).get("kit", "")
        if L.GROUND.search(name) and not PROPS.search(name):
            continue
        f = K.model_file(r, table)
        if f not in geo:
            t, leaf = K.faces(K.once(f)[1])
            geo[f] = t[~leaf]
        T.append(geo[f] @ (K.turn(*r["rot"]) * r["scale"]).T * UNITS + r["pos"])
    T = np.concatenate(T)
    mid, s = T.reshape(-1, 3).mean(0), EmbreeScene()
    TriangleMesh(s, np.ascontiguousarray(T - mid, "f4"))
    memo = {}

    def shut(a, b, z) -> bool:
        k = (a, b, round(z / 8))
        if k not in memo:
            o, e = (np.array([v[0] * STEP, v[1] * STEP, z]) - mid for v in (a, b))
            n = float(np.linalg.norm(e - o))
            memo[k] = bool(K.struck(s, o[None], ((e - o) / n)[None], np.array([n]))[0])
        return memo[k]
    return shut


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("kit_ends")
def main(argv: list[str] | None = None) -> int:
    from scipy.interpolate import RegularGridInterpolator
    ap = argparse.ArgumentParser(prog="python -m tools.places.kit_ends", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places")
    ap.add_argument("--land", type=Path, required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    places = a.places.split(",")
    z = np.load(a.land)
    o = np.argsort(z["y"])
    f, w = (RegularGridInterpolator((z["y"][o].astype(float), z["x"].astype(float)), z[k][o].astype(float), bounds_error=False,
                                    fill_value=v) for k, v in (("z", np.nan), ("weight", 1.)))
    total, held = L.patched(places)
    at, sea = L.ground(total, places), L.water()
    # the water as the province and the kit lay it: what an earlier run raised dry is no reason to raise more
    laid = L.ground(L.patched(places, by="kit")[0], places)
    got = ends(beds(L.paving(places), lambda P: f(P[:, 1::-1]), lambda P: w(P[:, 1::-1])), at, walls(places), lambda x, y: laid(x, y) < sea)
    change: dict = {}
    for top in got:
        d = {v: np.floor((h - at(*v)) / 8) * 8 for v, h in top.items()}
        v = max(d, key=d.get)
        print(f"an open road at {v[0] * STEP}, {v[1] * STEP}: {d[v] / UNITS:.1f} m over the land; {len(d)} vertices to raise")
        for k, x in d.items():
            change[k] = max(change.get(k, 0), float(x))
    if a.write and change:
        L.record(places, change, total, held, WHY)
    return bool(got)


if __name__ == "__main__":
    raise SystemExit(main())
