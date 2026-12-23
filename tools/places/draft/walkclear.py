"""Every walk and trodden area of a place bare of grass, read from the ground the game gets: `draft check`'s build check.

    python3 -m tools.places.draft.walkclear [place_id ...]     # one JSON line per place: each walk's grassy vertices

The engine grows a grass-bearing land texture's grass at full density wherever its opacity is above 0 on a land
triangle's vertices, however heavy the layers over it; only an exact 0 leaves the ground bare. So the rule is exact 0
on the zero set (zero_vertices), which the places build (build.py plan_paths) paints from and this check reads:

- a walk: each painted path of the place (paths.jsonl, any style but `trodden`) and each way in from a road
  (approaches.json, kind road: its whole route to its threshold): its land vertices within its half width (a path's
  width / 2; a way's world road class, roadpaint.HALF_M) plus a grass blade's reach (roadpatch.GRASS_REACH_M);
- a doorstep: each outside load door's line from the door to where one steps out of it (doorsteps), so the floor of a
  porch or vestibule the door stands at the back of is bare;
- a quest thing: each outside quest thing of the place (quests.jsonl, a `thing.` ref in the exterior) within
  QUEST_THING_HALF of its spot, so no grass grows over what a player must aim at to take or read (quest_things);
- paving: each land square under a kit city's own ground tiles, its streets and yards (paving, from the tiles' real
  triangles): the ground under them lies a hand below, and its grass would stand up through them;
- a trodden area: each vertex the place's paint (paint.jsonl) gives a grassless texture at half or more (a yard, a
  square, a beaten floor);
- then every vertex sharing a land triangle with one of those (roadpatch.tri_ring: the SE-NW split).

At each the grass-bearing weight is read from the ground the place's plan writes: the place build's own land rows
(`out/places/shards/<place>/plan.json`; that the plugin holds them is `ground_paint.py`'s check, on the plugin itself:
it holds one LAND a cell, so two places' plans of one cell must agree) where the place rewrites a quadrant, else the world file's paint (roadpatch.tex_row, its grassless twins included). A grassy alpha layer above 0
is a fault, and a grassy base showing more than the build writes as nothing (BASE_NOISE, the alpha's rounding);
a texture whose grass is unknown counts as grassy; a vertex over open water (a deck, a ford) is not judged.
Nothing when the build's plan or the world's paint is not on this machine.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from tools.newworld.world import roadpaint as rp
from tools.newworld.world.roadclear import DB, PLUGIN, UPM, _jsonl, _tree
from tools.newworld.world.roadpatch import GRASS_REACH_M

REPO = Path(__file__).resolve().parents[3]
PLACES = REPO / "newworld/places"
OUT = REPO / "out/places"
CELL, QUAD, Q = 4096.0, 128.0, 17
BASE_NOISE = 1 / 512   # the base shows 1 less the alphas, each written to 4 decimals: under this it shows nothing
TRODDEN = 0.5          # a grassless texture's painted cover from which a vertex is a trodden area's
RING = ((0, 1), (0, -1), (1, 0), (-1, 0), (1, -1), (-1, 1))   # a vertex's triangle neighbours (x, y), SE-NW split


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
    return out + doorsteps(pdir) + quest_things(pdir) + paving(pdir)


PAVING = re.compile(r"(?:Lane|Yard)[EW]\d+[NS]\d+")   # the city kit's ground tiles: a street with its pavements, a yard
FINE = 32.0            # the step a tile's triangles are read at


def paving(pdir: Path) -> list[dict]:
    """[{id, points: [], verts [[x, y]]}] one row for each outside ground tile of a city kit: the land vertices (global
    indices) of every land square its real triangles lie over."""
    refs = pdir / "spaces" / "exterior" / "refs.jsonl"
    if not refs.exists():
        return []
    st = refs.stat()
    return [dict(r) for r in _paving(refs, st.st_mtime_ns, st.st_size)]


@lru_cache(maxsize=32)
def _paving(refs: Path, _mtime: int, _size: int) -> tuple[dict, ...]:
    from tools.places.own_bases import KIT_STATICS
    tiles = {k: r["model"].lower() for k, r in KIT_STATICS.items() if PAVING.search(r.get("kit") or "")}
    rows = [r for r in _jsonl(refs) if r.get("base") in tiles and r.get("pos")]
    if not rows:
        return ()
    from tools.places import assets
    from tools.places.assets import cache
    from tools.places.look import outline
    # kept by each tile's model file as it stands and its pose: a re-cut or moved tile is read again
    ident = [[str(assets.resolver().ident(assets.norm(tiles[r["base"]], "meshes"))), r["pos"], r.get("rot"), r.get("scale"), r["id"]] for r in rows]
    kept = cache.root() / "paving" / f"{hashlib.sha256(json.dumps([FINE, ident]).encode()).hexdigest()[:24]}.json"
    if kept.exists():
        return tuple(json.loads(kept.read_text()))
    out = []
    for r in rows:
        T = outline.model_tris(tiles[r["base"]])
        if T is None:
            raise ValueError(f"{r['id']}: its paving {tiles[r['base']]} cannot be read here, so the ground under it cannot be kept bare")
        out.append({"id": f"paving {r['id']}", "points": [], "verts": under(posed(T, r))})
    cache.write(kept, json.dumps(out).encode())
    return tuple(out)


def posed(T: np.ndarray, r: dict) -> np.ndarray:
    """A model's triangles [N, 3, 3] where the row stands them (a ground tile turns about the upright alone)."""
    a = -float((r.get("rot") or [0, 0, 0])[2])
    c, s = np.cos(a), np.sin(a)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) * float(r.get("scale") or 1)
    return np.asarray(T, float) @ R.T + np.asarray(r["pos"][:3], float)


def under(T: np.ndarray) -> list[list[int]]:
    """The land vertices of every land square triangles [N, 3, 3] lie over: read at their corners and at each point of
    a FINE grid inside them."""
    P = T[:, :, :2]
    lo, hi = np.ceil(P.min(1) / FINE).astype(int), np.floor(P.max(1) / FINE).astype(int)
    n = np.clip(hi - lo + 1, 0, None)
    m = n[:, 0] * n[:, 1]
    k = np.repeat(np.arange(len(P)), m)
    i = np.arange(len(k)) - np.repeat(np.cumsum(m) - m, m)
    G = (lo[k] + np.c_[i % np.maximum(n[k, 0], 1), i // np.maximum(n[k, 0], 1)]) * FINE
    a, b, c = P[k, 0], P[k, 1], P[k, 2]

    def side(p, q):
        return (q[:, 0] - p[:, 0]) * (G[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (G[:, 0] - p[:, 0])
    s = np.stack([side(a, b), side(b, c), side(c, a)])
    pts = np.concatenate([P.reshape(-1, 2), G[(s >= 0).all(0) | (s <= 0).all(0)]])
    sq = set(map(tuple, np.floor(pts / QUAD).astype(int).tolist()))
    return [list(v) for v in sorted({(x + i, y + j) for x, y in sq for i in (0, 1) for j in (0, 1)})]


QUEST_THING_HALF = 64.0   # a quest thing's bare ground: the thing and what it rests on (a crate, a jar), each side


def quest_things(pdir: Path) -> list[dict]:
    """[{id, points, half}] one walk for each outside quest thing (quests.jsonl, ref `thing.*`, space exterior): its
    spot, so the ground under and around it grows no grass over the thing a player must take or read."""
    return [{"id": f"quest thing {r['ref']}", "points": [r["pos"][:2], r["pos"][:2]], "half": QUEST_THING_HALF}
            for r in _jsonl(pdir / "quests.jsonl")
            if str(r.get("ref", "")).startswith("thing.") and r.get("space", "exterior") == "exterior" and r.get("pos")]


QUEST_THINGS_LATER = "quest-things-under-grass.later.json"   # newworld/places/: the later list's F015 rows, report-only


def quest_things_later(places: Path = PLACES) -> set[str]:
    """`<place>|quest thing <ref>` findings standing when the quest-thing check came (the later list's
    outpost-m6-m66 F015): reported by place_report, never failed by place_faults; a new one fails."""
    p = places / QUEST_THINGS_LATER
    return set(json.loads(p.read_text()).get("rows", [])) if p.exists() else set()


DOORSTEP_HALF = 64.0   # a doorstep's half width: a person passing through a door


def doorsteps(pdir: Path) -> list[dict]:
    """[{id, points, half}] one walk for each outside load door: from the door to where one steps out of it (the
    door's own `arrival`, else the `to_pos` its room's door gives into the world). A door set at the back of a porch or
    vestibule has the porch's floor on this line, so that floor is bare as a street is."""
    rooms = [r for f in sorted((pdir / "spaces").glob("*/refs.jsonl")) if f.parent.name != "exterior"
             for r in _jsonl(f)]
    out_to = {(r.get("door") or {}).get("to_ref"): (r.get("door") or {}).get("to_pos") for r in rooms
              if (r.get("door") or {}).get("to_space") == "exterior"}
    out = []
    for r in _jsonl(pdir / "spaces" / "exterior" / "refs.jsonl"):
        d = r.get("door") or {}
        if r.get("kind") != "door" or not d.get("to_space") or d["to_space"] == "exterior" or not r.get("pos"):
            continue
        step = d.get("arrival") or out_to.get(r["id"])
        if step and ((step[0] - r["pos"][0]) ** 2 + (step[1] - r["pos"][1]) ** 2) ** 0.5 > 1:
            out.append({"id": f"doorstep {r['id']}", "points": [r["pos"][:2], list(step[:2])], "half": DOORSTEP_HALF})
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


def zero_vertices(walk_rows: list[dict], paint_rows: list[dict] | None = None,
                  grassless=lambda key: False) -> set[tuple[int, int]]:
    """The zero set as global land vertex indices (x / 128, y / 128): every walk's corridor vertices and every trodden
    area's (paint of a texture `grassless(key)` says grows none, at TRODDEN or more), and every vertex sharing a land
    triangle with one of them. walk_rows: [{points, half}] as walks() gives them."""
    core: set[tuple[int, int]] = set()
    whole: set[tuple[int, int]] = set()     # paving's: whole land squares already
    for w in walk_rows:
        if "verts" in w:
            whole |= {(int(x), int(y)) for x, y in w["verts"]}
            continue
        for x, y in corridor(w["points"], w["half"]):
            core.add((int(round(x / QUAD)), int(round(y / QUAD))))
    if paint_rows:
        from tools.places import paint as pt
        for (cx, cy), (_, Wc) in pt.plan(paint_rows).items():
            tw = sum((v for k, v in Wc.items() if grassless(k)), np.zeros((pt.VERTS, pt.VERTS)))
            for r, c in zip(*np.nonzero(tw >= TRODDEN)):
                core.add((cx * 32 + int(c), cy * 32 + int(r)))
    return whole | core | {(x + dx, y + dy) for x, y in core for dx, dy in RING}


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
        doc = json.loads(plan.read_text())
        # the world file's own land textures as the build read them win: a bundle may predate the world file
        for k, v in (doc.get("ltex") or {}).items():
            self.grassy[k] = bool(v["grass"])
            self.names[k] = str(v.get("edid") or k)
        self.place: dict[tuple[int, int, int], tuple[np.ndarray, list[str]]] = {}
        for row in doc.get("land", []):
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
        from tools.newworld.world.roadpatch import materials
        mats = materials(plugin)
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
        """-> (the grassy alpha weight [Q, Q], the grassy base's showing weight [Q, Q], the heaviest grassy
        texture's name [Q, Q]) or None off the land."""
        if (cx, cy, q) in self.place:
            W, keys = self.place[(cx, cy, q)]
            g = np.array([self.grassy.get(k, True) for k in keys])
            names = [self.names.get(k, k) for k in keys]
        else:
            got = self._world(cx, cy, q)
            if got is None:
                return None
            W, names, g = got
        A = (W[1:] * g[1:, None]).sum(0).reshape(Q, Q)
        B = (W[0] if g[0] else np.zeros(Q * Q)).reshape(Q, Q)
        Wg = np.where(g[:, None], W, -1)
        top = np.array(names, dtype=object)[Wg.argmax(0)].reshape(Q, Q)
        return A, B, top

    def grass_at(self, V: list[tuple[int, int]]) -> tuple[np.ndarray, list[str]]:
        """[N] the grassy weight at each global land vertex (alphas above 0, a base above BASE_NOISE; 0 when
        neither), and the texture that grows it; NaN off the land. A vertex on a quadrant's edge is read from each
        quadrant that holds it (the engine draws each quadrant from its own layers)."""
        out, why = np.full(len(V), np.nan), [""] * len(V)
        cache: dict = {}
        for j, (vx, vy) in enumerate(V):
            gx, gy = vx // 16, vy // 16
            for ox in ((0, 1) if vx % 16 == 0 else (0,)):
                for oy in ((0, 1) if vy % 16 == 0 else (0,)):
                    qx, qy = gx - ox, gy - oy
                    key = (qx // 2, qy // 2, (qy % 2) * 2 + qx % 2)
                    if key not in cache:
                        cache[key] = self.quad(*key)
                    got = cache[key]
                    if got is None:
                        continue
                    A, B, top = got
                    lx, ly = vx - qx * 16, vy - qy * 16
                    a, b = float(A[ly, lx]), float(B[ly, lx])
                    gw = (a if a > 0 else 0.0) + (b if b > BASE_NOISE else 0.0)
                    if np.isnan(out[j]) or gw > out[j]:
                        out[j], why[j] = gw, str(top[ly, lx])
        return out, why


def place_report(place_id: str, places: Path = PLACES, out: Path = OUT, plugin: Path = PLUGIN, db: Path = DB) -> dict:
    """{place, ready, vertices, walks: [{id, vertices, grassy, at, worst, grown_by}]} for every walk or trodden area
    with a grassy vertex in its zero set."""
    g = Ground(place_id, out, plugin)
    if not g.ready:
        return {"place": place_id, "ready": False, "walks": []}
    from tools.places.draft.roadway import water_at
    lc = plugin.parent / "landcover"
    paint_rows = _jsonl(places / place_id / "paint.jsonl")
    groups = [(w["id"], zero_vertices([w])) for w in walks(place_id, places, db)]
    if paint_rows:
        groups.append(("trodden paint", zero_vertices([], paint_rows, lambda k: g.grassy.get(k) is False)))
    rows, total = [], 0
    for wid, Z in groups:
        V = sorted(Z)
        if not V:
            continue
        S = np.array(V, float) * QUAD
        dry = ~water_at(S, lc)   # over open water a walk is a deck or a ford: no land grass
        V, S = [v for v, d in zip(V, dry) if d], S[dry]
        if not V:
            continue
        G, why = g.grass_at(V)
        total += len(V)
        bad = np.flatnonzero(G > 0)
        if bad.size:
            j = int(bad[np.argmax(G[bad])])
            rows.append({"id": wid, "vertices": len(V), "grassy": int(bad.size), "at": [round(S[j][0]), round(S[j][1])],
                         "worst": round(float(G[j]), 4), "grown_by": why[j]})
    return {"place": place_id, "ready": True, "vertices": total, "walks": rows}


def place_faults(place_id: str, places: Path = PLACES, out: Path = OUT, plugin: Path = PLUGIN, db: Path = DB) -> list[str]:
    """The draft check's rows: a walk or a trodden area whose triangles grow grass on the land the game loads."""
    r = place_report(place_id, places, out, plugin, db)
    later = quest_things_later(places)
    r["walks"] = [w for w in r["walks"] if f"{place_id}|{w['id']}" not in later]
    return [f"walk {w['id']}: {w['grassy']} of the {w['vertices']} land vertices of its triangles keep grassy weight "
            f"(worst {w['worst']} at {w['at']}, {w['grown_by']}): any weight above 0 grows grass at full density; "
            f"every grass-bearing texture must be exactly 0 there" for w in r["walks"]]


def main(argv=None) -> int:
    from tools.places import variant   # the one lister of the game's places
    ids = (argv if argv is not None else sys.argv[1:]) or variant.game_places(PLACES)
    bad = 0
    for pid in ids:
        r = place_report(pid)
        bad += len(r["walks"])
        print(json.dumps({**r, "walks": r["walks"][:20], "faulty_walks": len(r["walks"])}))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
