"""Every walk of a place clear of grass, read from the ground the game gets: `draft check`'s build check.

    python3 -m tools.places.draft.walkclear [place_id ...]     # one JSON line per place: each walk's grassy stretch

A walk is each painted path of the place (paths.jsonl, any style but `trodden`) and each way in from a road
(approaches.json, kind road: its whole route to its threshold, the world road's stretch included, since the place's
land rows replace the world's paint where they reach). Its walked corridor is its half width
(a path's width / 2; a way's world road class, roadpaint.HALF_M) plus a grass blade's reach (roadpatch.GRASS_REACH_M):
a blade rooted closer than that stands over the walk. At every land vertex of the corridor the grass-bearing land
textures' weight is read as the engine stacks them (alpha layers added, the base under what is left), as the world's
road check reads its corridor (roadclear.paint), from the land the game loads there: the place build's own
land rows (`out/places/shards/<place>/plan.json`, written one to one into ArgoniaNWPlaces.esp) where the place
rewrites a quadrant, else the world file's paint (roadpatch.tex_row); a vertex over open water is a deck or a
ford, not judged. A vertex over GRASS_MAX is a fault; a texture
whose grass is unknown counts as grassy. Nothing when the build's plan or the world's paint is not on this machine.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from tools.newworld.world import roadpaint as rp
from tools.newworld.world.roadclear import DB, GRASS_MAX, PLUGIN, UPM, _jsonl, _tree
from tools.newworld.world.roadpatch import GRASS_REACH_M

REPO = Path(__file__).resolve().parents[3]
PLACES = REPO / "newworld/places"
OUT = REPO / "out/places"
CELL, QUAD, Q = 4096.0, 128.0, 17


def walks(place_id: str, places: Path = PLACES, db: Path = DB) -> list[dict]:
    """[{id, points [[x, y]], half (units)}] for every painted path and every way in from a road."""
    pdir = places / place_id
    out = [{"id": p["id"], "points": [q[:2] for q in p["points"]], "half": float(p.get("width", 256)) / 2}
           for p in _jsonl(pdir / "paths.jsonl")
           if p.get("points") and len(p["points"]) >= 2 and str(p.get("style") or p.get("kind")) != "trodden"]
    ap = pdir / "approaches.json"
    if ap.exists() and (db / "road_vertex.jsonl").exists():
        _, H, R, P = _tree(db)
        for w in json.loads(ap.read_text()).get("ways", []):
            if w.get("kind") != "road" or not w.get("route") or not w.get("threshold"):
                continue
            route = [q[:2] for q in w["route"]] + [w["threshold"][:2]]
            mine = R == str(w.get("road"))
            half = float(H[mine].max()) if mine.any() else rp.HALF_M["minor"] * UPM
            out.append({"id": f"way {w.get('id')}", "points": route, "half": half, "road": True})
    return out


def corridor(points, half: float, reach: float = GRASS_REACH_M * UPM) -> np.ndarray:
    """[N, 2] the land vertices of a polyline's walked corridor: within half + reach of it."""
    from tools.places.draft.roadway import path_dist
    P = np.asarray(points, float)
    c = half + reach
    lo, hi = np.floor((P.min(0) - c) / QUAD), np.ceil((P.max(0) + c) / QUAD)
    X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) * QUAD, np.arange(lo[1], hi[1] + 1) * QUAD)
    V = np.c_[X.ravel(), Y.ravel()]
    return V[path_dist(V, {"points": P.tolist()}) <= c]


def road_dist(S: np.ndarray, lc: Path) -> np.ndarray:
    """[N] the landcover's distance (m) from each land vertex to the nearest world road spine; inf without it."""
    if not (lc / "road.npy").exists():
        return np.full(len(S), np.inf)
    lg = json.loads((lc / "legend.json").read_text())
    ox, oy = lg["origin_world"]
    rd = np.load(lc / "road.npy", mmap_mode="r")
    r = np.clip(np.rint((oy - S[:, 1]) / QUAD).astype(int), 0, rd.shape[0] - 1)
    c = np.clip(np.rint((S[:, 0] - ox) / QUAD).astype(int), 0, rd.shape[1] - 1)
    return np.asarray(rd[r, c], np.float32) / 10


class Ground:
    """The grass-bearing weight of the land the game loads, per land vertex: the place's land rows over the world's."""

    def __init__(self, place_id: str, out: Path = OUT, plugin: Path = PLUGIN):
        self.plugin = plugin
        plan = out / "shards" / place_id / "plan.json"
        terrain = next((o / "bundles" / f"ground.{place_id}" / "spaces" / "exterior" / "terrain.json" for o in (out, OUT)
                        if (o / "bundles" / f"ground.{place_id}" / "spaces" / "exterior" / "terrain.json").exists()), Path("-"))
        self.ready = plan.exists() and (plugin / "tex/manifest.json").exists()
        if not self.ready:
            return
        lt = json.loads(terrain.read_text()).get("ltex", {}) if terrain.exists() else {}
        self.grassy = {k: bool(v.get("grasses")) for k, v in lt.items()}
        self.names = {k: str(v.get("edid") or k) for k, v in lt.items()}
        self.place: dict[tuple[int, int, int], tuple[np.ndarray, list[str]]] = {}
        for row in json.loads(plan.read_text()).get("land", []):
            for qd in row.get("quads", []):
                keys = [qd["base"]] + [a["texture"] for a in qd["layers"]]
                W = np.zeros((len(keys), Q * Q))
                for i, a in enumerate(qd["layers"], 1):
                    for pos, op in a["alpha"]:
                        if pos < Q * Q:
                            W[i, int(pos)] = op
                W[0] = np.clip(1 - W[1:].sum(0), 0, 1)
                self.place[(row["x"], row["y"], qd["quadrant"])] = (W, keys)
        self.man = json.loads((plugin / "tex/manifest.json").read_text())
        self.grid = json.loads((plugin / "land/manifest.json").read_text())["grid"]
        mats = json.loads((plugin / "tex/materials.json").read_text())
        self.mat_grassy = np.array([bool(m["grass"]) for m in mats])
        self.mat_names = ["ANW_Ground_" + m["id"] for m in mats]
        self.rows: dict[int, np.ndarray | None] = {}

    def _world(self, cx: int, cy: int, q: int) -> tuple[np.ndarray, list[str], np.ndarray] | None:
        from tools.newworld.world import roadpatch
        i = cx - self.grid["cx0"]
        if not 0 <= i < self.grid["cells_x"]:
            return None
        if cy not in self.rows:
            name = f"cy{cy:+04d}.bin"
            qb = int(self.man["quad_bytes"])
            self.rows[cy] = (np.frombuffer(roadpatch.tex_row(self.plugin, name), np.uint8).reshape(-1, qb)
                             if (self.plugin / "tex" / name).exists() else None)
        a = self.rows[cy]
        if a is None:
            return None
        maxl = int(self.man["max_layers"])
        row = a[i * 4 + q]
        n = int(row[0])
        m = row[1:1 + maxl].astype(int)[:n]
        W = np.zeros((n, Q * Q))
        W[1:n] = row[1 + maxl:].reshape(maxl - 1, Q * Q)[:n - 1] / 255.0
        W[0] = np.clip(1 - W[1:n].sum(0), 0, 1)
        return W, [self.mat_names[k] for k in m], self.mat_grassy[m]

    def quad(self, cx: int, cy: int, q: int):
        """-> (grass weight [Q, Q], the heaviest grassy texture's name [Q, Q]) or None off the land."""
        if (cx, cy, q) in self.place:
            W, keys = self.place[(cx, cy, q)]
            g = np.array([self.grassy.get(k, True) for k in keys])
            names = [self.names.get(k, k) for k in keys]
        else:
            got = self._world(cx, cy, q)
            if got is None:
                return None
            W, names, g = got
        G = (W * g[:, None]).sum(0).reshape(Q, Q)
        Wg = np.where(g[:, None], W, -1)
        top = np.array(names, dtype=object)[Wg.argmax(0)].reshape(Q, Q)
        return G, top

    def at(self, S: np.ndarray) -> tuple[np.ndarray, list[str]]:
        """[N] grass weight at each sample, interpolated over its land triangle (the quad split SE-NW), and the
        heaviest grassy texture at its nearest vertex; NaN off the land."""
        out, why = np.full(len(S), np.nan), [""] * len(S)
        cache: dict = {}
        for j, (x, y) in enumerate(S):
            cx, cy = math.floor(x / CELL), math.floor(y / CELL)
            lx, ly = x - cx * CELL, y - cy * CELL
            qx, qy = min(int(lx // 2048), 1), min(int(ly // 2048), 1)
            key = (cx, cy, qy * 2 + qx)
            if key not in cache:
                cache[key] = self.quad(*key)
            got = cache[key]
            if got is None:
                continue
            G, top = got
            fx, fy = (lx - qx * 2048) / QUAD, (ly - qy * 2048) / QUAD
            ix, iy = min(int(fx), Q - 2), min(int(fy), Q - 2)
            u, v = fx - ix, fy - iy
            g00, g10, g01, g11 = G[iy, ix], G[iy, ix + 1], G[iy + 1, ix], G[iy + 1, ix + 1]
            # the SE-NW diagonal: (ix + 1, iy) to (ix, iy + 1)
            out[j] = (g00 + (g10 - g00) * u + (g01 - g00) * v) if u + v <= 1 else \
                (g11 + (g01 - g11) * (1 - u) + (g10 - g11) * (1 - v))
            why[j] = str(top[min(iy + round(v), Q - 1), min(ix + round(u), Q - 1)])
        return out, why


def place_report(place_id: str, places: Path = PLACES, out: Path = OUT, plugin: Path = PLUGIN, db: Path = DB) -> dict:
    """{place, ready, walks: [{id, samples, grassy, at, grown_by}]} for every walk with a grassy sample."""
    g = Ground(place_id, out, plugin)
    if not g.ready:
        return {"place": place_id, "ready": False, "walks": []}
    rows, total = [], 0
    for w in walks(place_id, places, db):
        S = corridor(w["points"], w["half"])
        if not len(S):
            continue
        from tools.places.draft.roadway import water_at
        lc = plugin.parent / "landcover"
        S = S[~water_at(S, lc)]   # over open water a walk is a deck or a ford: no land grass
        if w.get("road") and len(S):
            # beside the world's road its corridor is the world's own (the landcover's road distance, as the road
            # paint patch reads it); a leg off the road is the route's
            rd = road_dist(S, lc)
            c = (w["half"] + GRASS_REACH_M * UPM) / UPM
            S = S[(rd < c) | (rd >= c + QUAD / UPM)]
        if not len(S):
            continue
        G, why = g.at(S)
        total += len(S)
        bad = np.flatnonzero(G > GRASS_MAX)
        if bad.size:
            j = int(bad[np.argmax(G[bad])])
            rows.append({"id": w["id"], "samples": len(S), "grassy": int(bad.size), "at": [round(S[j][0]), round(S[j][1])],
                         "worst": round(float(G[j]), 2), "grown_by": why[j]})
    return {"place": place_id, "ready": True, "samples": total, "walks": rows}


def place_faults(place_id: str, places: Path = PLACES, out: Path = OUT, plugin: Path = PLUGIN, db: Path = DB) -> list[str]:
    """The draft check's rows: a walk whose corridor grows grass on the land the game loads."""
    r = place_report(place_id, places, out, plugin, db)
    return [f"walk {w['id']}: {w['grassy']} of its {w['samples']} corridor samples grow grass (worst {w['worst']} at "
            f"{w['at']}, {w['grown_by']}): its corridor, half width plus {GRASS_REACH_M} m, must be grassless"
            for w in r["walks"]]


def main(argv=None) -> int:
    ids = (argv if argv is not None else sys.argv[1:]) or sorted(
        p.name for p in PLACES.iterdir() if (p / "place.json").exists() and "@" not in p.name)
    bad = 0
    for pid in ids:
        r = place_report(pid)
        bad += len(r["walks"])
        print(json.dumps({**r, "walks": r["walks"][:20], "faulty_walks": len(r["walks"])}))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
