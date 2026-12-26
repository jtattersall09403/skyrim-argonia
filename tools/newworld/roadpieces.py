"""The road-pieces stage: every road of the province laid in pieces by its builder and class, as Skyrim and King of
the Murkmire lay theirs (docs/design/roads-by-builder.md; the measured rules in docs/research/skyrim/roads.md
sections 2, 10 and 12).

    python3 -m tools.newworld.roadpieces plan               the pieces each kind would lay (no write)
    python3 -m tools.newworld.roadpieces run [--out DIR]    the pieces seated on the ground -> DIR/refs/roads/
    python3 -m tools.newworld.roadpieces check [--out DIR]  every piece measured against the land's own triangles
    python3 -m tools.newworld.roadpieces count              the roads a run would lay again (one JSON line)

A run lays again only the roads whose own key moved (`road_key`: the common key of the ground, the tables, the
laid models and this code, with the road's spine, its builder row and the junction cut at its ends) and takes every
other road's pieces from the store of the run before (STORE, one file a road, outside the shards the world reads):
the same bytes a whole run writes, in the same order.

Who built a road and its class is `newworld/sources/roads/builders.jsonl`; each builder's pieces and skins are
`newworld/sources/roads/pieces.json`. A main road's dry run is a chain of road bodies centre to centre at their
length, each pitched and rolled to the land under it with its surface just over the land, chunks along its sides,
and a three-way piece where a branch leaves. A wet run (water, or the marsh's wet ground) is a boardwalk of dock
modules one module apart at one deck height, end modules on the banks; a short gap with dry land at both banks is
one plank bridge resting on both. A trail stays painted but crosses water on the same boardwalks and bridges.
Nothing is laid on a built place's ground (its own streets carry it). Deterministic: the same network, ground and
tables write the same bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
DB = REPO / "newworld/story/data/db"
BUILDERS = REPO / "newworld/sources/roads/builders.jsonl"
ENDS = REPO / "newworld/sources/roads/ends.jsonl"   # where a place's own road takes over a world road
END_NEAR_M = 6.0     # the place's road begins on the world road's line
PIECES = REPO / "newworld/sources/roads/pieces.json"
PLACES = REPO / "newworld/places"
OUT = REPO / "out/newworld/plugin"
STORE = REPO / "out/newworld/roadpieces-roads"   # each road's pieces from the last run, under its key (road_key)
NW = REPO / "out/newworld"
GROUND_FILES = (NW / "plugin/land/manifest.json", NW / "plugin/patch/land/manifest.json", NW / "relief/read/done.json",
                NW / "landcover/key.txt", NW / "landcover/legend.json")   # what the Ground stands on, by its records
STACK_FILES = (Path.home() / ".argonia/stack/installed-NewWorld.json",
               Path.home() / ".argonia/stack/MO2/profiles/NewWorld/modlist.txt")
UPM = 70.0
CELL = 4096.0
STEP = 0.5 * UPM                  # the spine resampled every half metre
LIFT = 0.20 * UPM                 # a body's surface over the land at its middle (Skyrim 0.10-0.36 m)
HOVER = 1.00 * UPM                # no point of a piece's surface further over the land than this (a step's height)
RIM_GAP = {"body": 0.15 * UPM,    # nor a body's skirt rim over the land: the rim goes into the land, as Skyrim's does
           "chunk": 0.35 * UPM}   # a chunk has no skirt: its edge lies on the land or on the road under it
SINK = 0.10 * UPM                 # nor the land further over its surface than this
DEVIATE = 1.2 * UPM               # a body's chord strays no further from the spine than this
WET_OVER = 0.30 * UPM             # ground this little over the water is wet
WET_HABITATS = {"reed_marsh", "drowned_forest", "mangrove_fringe", "open_still_water", "cypress_swamp"}
MARSH_OVER = 0.50 * UPM           # in a wet habitat, ground this little over the water is wet
DECK_OVER = 0.30 * UPM            # a boardwalk's deck over the water (King of the Murkmire's low decks 0.14-0.37 m)
BANK_FOOT = 1.0 * UPM             # a plank bridge rests this far onto each bank
MIN_WET = 2.0 * UPM               # a wet stretch shorter than this is stepped over by the road's own pieces
JUNCTION_CLEAR = 8.0 * UPM        # other bodies start this far from a three-way piece's origin (its arm, 8.0 m)
CHUNKS_PER_100M = (7, 17)         # Skyrim's plain roads
CHUNK_OFF = (0.5 * UPM, 2.2 * UPM)


def jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def rng(*key) -> np.random.Generator:
    """A random stream of its own for each thing laid: a change to one road moves nothing on another."""
    h = hashlib.sha256("|".join(map(str, key)).encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "big"))


# ---------------------------------------------------------------- geometry

def rotation(rx: float, ry: float, rz: float) -> np.ndarray:
    from tools.navmesh.pose import rotation as R
    return R(rx, ry, rz)


def yaw(heading: float) -> float:
    """The rz that turns a piece's +y along `heading` (radians counter-clockwise from +x): Skyrim turns clockwise."""
    return (math.pi / 2 - heading) % (2 * math.pi)


def pose_for(heading: float, normal: np.ndarray) -> tuple[float, float, float]:
    """(rx, ry, rz) turning a piece's +y along `heading` and its +z onto `normal` (tools/navmesh/pose.rotation)."""
    from scipy.optimize import least_squares
    rz = yaw(heading)
    n = normal / np.linalg.norm(normal)
    along = np.array([math.cos(heading), math.sin(heading), 0.0])
    along = along - n * along.dot(n)
    along /= np.linalg.norm(along)

    def f(p):
        m = rotation(p[0], p[1], p[2])
        return np.concatenate([m[:, 2] - n, m[:, 1] - along])
    s = least_squares(f, [0.0, 0.0, rz], bounds=([-0.7, -0.7, rz - 0.7], [0.7, 0.7, rz + 0.7]), xtol=1e-12, ftol=1e-12)
    return float(s.x[0]), float(s.x[1]), float(s.x[2]) % (2 * math.pi)


_RES: dict = {}


def resolver():
    if "r" not in _RES:
        import os
        from tools.navmesh import meshes
        root = os.environ.get("ARGONIA_GAME_ROOT")
        meshes.PROFILE = "NewWorld"
        _RES["r"] = meshes.shared(Path(root) / "Data" if root else Path.home() / "games" / "skyrimse" / "Data")
    return _RES["r"]


@lru_cache(maxsize=None)
def collision(model: str) -> np.ndarray:
    c = resolver().collision(model)
    if c is None or not len(c.tris):
        raise SystemExit(f"roadpieces: {model} has no collision to seat it by")
    return np.asarray(c.tris, float)


def tops(tris: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """The highest point of the triangles over each plan point (nan where none covers it)."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    v0, v1 = (b - a)[:, :2], (c - a)[:, :2]
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    ok = np.abs(den) > 1e-9
    dd = np.where(ok, den, 1.0)
    out = np.full(len(pts), np.nan)
    for k, p in enumerate(pts):
        v2 = p[None, :] - a[:, :2]
        u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / dd
        v = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / dd
        inside = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        if inside.any():
            z = a[inside, 2] + u[inside] * (b[inside, 2] - a[inside, 2]) + v[inside] * (c[inside, 2] - a[inside, 2])
            out[k] = z.max()
    return out


@lru_cache(maxsize=None)
def top_grid(model: str, box: tuple | None = None, nx: int = 7, ny: int = 11) -> np.ndarray:
    """A piece's walked top in its own frame: points over its surface (`box`: x0, y0, x1, y1 in mesh units, else the
    collision's plan bounds) and the highest collision over each, (n, 3)."""
    tris = collision(model)
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    x0, y0, x1, y1 = box if box else (lo[0], lo[1], hi[0], hi[1])
    pts = np.array([(x, y) for x in np.linspace(x0 + 6, x1 - 6, nx) for y in np.linspace(y0 + 6, y1 - 6, ny)])
    z = tops(tris, pts)
    keep = np.isfinite(z)
    return np.column_stack([pts[keep], z[keep]])


def surface_world(piece: dict, origin: np.ndarray, rot, scale: float) -> np.ndarray:
    g = top_grid(piece["model"], tuple(piece["surface"]) if piece.get("surface") else None)
    return (rotation(*rot) @ (g * scale).T).T + origin


# ---------------------------------------------------------------- the tables and the ground

def tables():
    return json.loads(PIECES.read_text(encoding="utf-8")), {r["road_id"]: r for r in jsonl(BUILDERS)}


def taken_over(spine: np.ndarray, end: dict, road: dict, nodes: dict) -> np.ndarray:
    """The road's spine outside the ground of the place that lays its own road (a row of ENDS): cut at the point where
    the place's road begins, the part towards the place's pin dropped."""
    d = np.hypot(*(spine - np.array(end["at"], float)).T)
    i = int(d.argmin())
    if d[i] > END_NEAR_M * UPM:
        raise ValueError(f"ends.jsonl: road {end['road']} passes {d[i] / UPM:.0f} m from {end['at']}, where "
                         f"{end['place']}'s own road begins")
    if nodes[road["from_node_id"]].get("place_id") == end["place"]:
        return spine[i:]
    if nodes[road["to_node_id"]].get("place_id") == end["place"]:
        return spine[:i + 1]
    raise ValueError(f"ends.jsonl: road {end['road']} does not end at {end['place']}")


def spines(db: Path = DB) -> tuple[dict, dict, dict]:
    """road id -> (n, 2) spine every STEP from its from-node, cut where a place's own road takes over (ENDS); the
    roads; the nodes."""
    ends = {r["road"]: r for r in jsonl(ENDS)} if Path(db) == DB else {}
    nodes = {n["id"]: n for n in jsonl(db / "road_node.jsonl")}
    roads = {r["id"]: r for r in jsonl(db / "road.jsonl")}
    line: dict[str, list] = defaultdict(list)
    for v in jsonl(db / "road_vertex.jsonl"):
        line[v["road_id"]].append(v)
    out = {}
    for rid, vs in line.items():
        vs.sort(key=lambda v: v["seq"])
        p = np.array([(v["world_x"], v["world_y"]) for v in vs], float)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        if s[-1] < 2 * STEP:
            continue
        t = np.append(np.arange(0, s[-1], STEP), s[-1])
        out[rid] = np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])
        if rid in ends:
            out[rid] = taken_over(out[rid], ends[rid], roads[rid], nodes)
    return out, roads, nodes


class Ground:
    """The land as the flora and signposts read it (place.World: the relief on), its water and the built places."""

    def __init__(self):
        from tools.newworld.place.place import World
        from tools.places import variant
        self.W = World()
        self.water = float(self.W.grid.get("water", 0.0))
        self.build_id = self.W.build_id
        self.wet_hab = np.array([h in WET_HABITATS for h in self.W.legend["habitats"]])
        self.places = []
        for pid in variant.game_places(PLACES):
            try:
                fit = json.loads((PLACES / pid / "place.json").read_text(encoding="utf-8")).get("fit") or {}
            except (OSError, ValueError):
                continue
            if fit.get("anchor") and fit.get("radius_m"):
                self.places.append((float(fit["anchor"][0]), float(fit["anchor"][1]), float(fit["radius_m"]) * UPM))

    def z(self, x, y) -> np.ndarray:
        return np.asarray(self.W.ground(np.atleast_1d(x), np.atleast_1d(y)), float)

    def tri(self, x, y):
        """The land under both triangulations of each quad (the engine draws one): the higher and the lower."""
        a, b = self.W.tri_grounds(np.atleast_1d(x), np.atleast_1d(y))
        return np.maximum(a, b), np.minimum(a, b)

    def wet(self, x, y) -> np.ndarray:
        x, y = np.atleast_1d(x), np.atleast_1d(y)
        g = self.z(x, y)
        water = (np.asarray(self.W.at("flags", x, y)).astype(int) & 1) > 0
        hab = self.wet_hab[np.asarray(self.W.at("habitat", x, y)).astype(int)]
        return water | (g < self.water + WET_OVER) | (hab & (g < self.water + MARSH_OVER))

    def held(self, x, y) -> np.ndarray:
        """Inside the land grid (the small world's block holds a corner of the province's roads)."""
        r, c = self.W.rc(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)))
        return (r >= 0) & (r <= self.W.H - 1) & (c >= 0) & (c <= self.W.W - 1)

    def built(self, x, y) -> np.ndarray:
        x, y = np.atleast_1d(x), np.atleast_1d(y)
        pad = (np.asarray(self.W.at("flags", x, y)).astype(int) & 2) > 0
        for a, b, r in self.places:
            pad = pad | (np.hypot(x - a, y - b) < r)
        return pad


# ---------------------------------------------------------------- laying

def runs(mask: np.ndarray) -> list[tuple[int, int, bool]]:
    """(first, one past the last, value) of each run of equal values."""
    out, i = [], 0
    while i < len(mask):
        j = i
        while j < len(mask) and mask[j] == mask[i]:
            j += 1
        out.append((i, j, bool(mask[i])))
        i = j
    return out


def ref(base: str, model: str, p, rot, scale: float, cls: str, road: str, **kw) -> dict:
    # a road's bodies and paving chunks are `floor`, walked on as Skyrim's navmesh lies on its roads: cut round, two
    # overlapping chunks' tops left 5 m2 pieces of mesh cut off on the way (routes 331, 332, 335); on the bare land under
    # an unmarked body, a chunk's top (up to 0.5 m over that land, past the 0.46 m climb) was a piece of its own (365)
    return dict(base=base, model=model, x=round(float(p[0]), 1), y=round(float(p[1]), 1), z=round(float(p[2]), 1),
                rx=round(rot[0], 5), ry=round(rot[1], 5), rz=round(rot[2], 5), scale=round(scale, 3), cls=cls, road=road,
                cell=[math.floor(p[0] / CELL), math.floor(p[1] / CELL)], **kw)


def seat(G: Ground, piece: dict, centre, heading: float, scale: float):
    """A piece on the land: turned to the plane of the land under its surface, then lifted so its surface's middle
    stands LIFT over the land, and further where the land would stand more than SINK over any point of it.
    Returns (origin, rot, its highest point over the land, the land's highest point over it)."""
    g = top_grid(piece["model"], tuple(piece["surface"]) if piece.get("surface") else None)
    flat = (rotation(0, 0, yaw(heading)) @ (g * scale).T).T
    px, py = flat[:, 0] + centre[0], flat[:, 1] + centre[1]
    gz = G.z(px, py)
    A = np.column_stack([flat[:, 0], flat[:, 1], np.ones(len(flat))])
    (gx, gy, z0), *_ = np.linalg.lstsq(A, gz, rcond=None)
    rot = pose_for(heading, np.array([-gx, -gy, 1.0]))
    origin = np.array([centre[0], centre[1], z0])
    s = surface_world(piece, origin, rot, scale)
    hi, lo = G.tri(s[:, 0], s[:, 1])
    lift = LIFT - float(np.median(s[:, 2] - (hi + lo) / 2))
    sink = float((hi - (s[:, 2] + lift)).max())
    if sink > SINK:
        lift += sink - SINK
    origin[2] += lift
    s[:, 2] += lift
    return origin, rot, misfit(G, piece, origin, rot, scale, s), float((hi - s[:, 2]).max())


@lru_cache(maxsize=None)
def rim(model: str) -> np.ndarray:
    """The outer ring of a piece's top: where its skirt meets the land, in its own frame."""
    g = top_grid(model, None, 15, 21)
    lo, hi = g[:, :2].min(0), g[:, :2].max(0)
    edge = (np.isclose(g[:, 0], lo[0]) | np.isclose(g[:, 0], hi[0]) | np.isclose(g[:, 1], lo[1]) | np.isclose(g[:, 1], hi[1]))
    return g[edge]


def misfit(G, piece: dict, origin, rot, scale: float, s=None) -> float:
    """How far the piece stands off the land, in units, as the larger of its surface's height over the land against
    HOVER and its rim's against RIM_GAP, both put on HOVER's scale: at most HOVER where it fits."""
    if s is None:
        s = surface_world(piece, origin, rot, scale)
    _, lo = G.tri(s[:, 0], s[:, 1])
    r = (rotation(*rot) @ (rim(piece["model"]) * scale).T).T + origin
    _, rlo = G.tri(r[:, 0], r[:, 1])
    gap = RIM_GAP["chunk" if "Chunk" in piece.get("key", "") else "body"]
    return max(float((s[:, 2] - lo).max()), float((r[:, 2] - rlo).max()) * HOVER / gap)


def chord_ok(spine: np.ndarray, i: int, j: int) -> bool:
    a, b = spine[i], spine[j]
    d = b - a
    L = float(np.hypot(*d))
    if L < 1:
        return True
    pts = spine[i:j + 1] - a
    return float((np.abs(pts[:, 0] * d[1] - pts[:, 1] * d[0]) / L).max()) <= DEVIATE


# ---------------------------------------------------------------- levels first (the kit's order)

LIMIT = 0.125                 # the steepest grade a road is laid at (the kit's roadway limit)
LANDING = 2.8 * UPM           # a crossing's end held at its deck's height this far onto the bank (the kit's LANDING)
FOLLOW = 4.0 * UPM            # a level line's stations at most this far apart
WIDTH_M = 6.9                 # a body's walked surface across (pieces.json bodies' `surface`, 483 mesh units)
SLOT = 7.0 * UPM              # an edge chunk's candidate slot along each side, alternate sides (Skyrim: 7-17 a 100 m)
LEVELS = REPO / "newworld/sources/roads/levels"


def finished(G):
    """The land as it lies once the roads' bed is laid (the stages' ground never holds it; the ground files do): what
    a piece is seated on."""
    from copy import copy
    from tools.newworld import roadkit as rk
    if G is None:
        return None
    F = copy(G)
    F.z = lambda x, y: G.z(x, y) + rk.patch_dz(np.atleast_1d(x), np.atleast_1d(y))
    def tri(x, y):
        hi, lo = G.tri(x, y)
        d = rk.patch_dz(np.atleast_1d(x), np.atleast_1d(y))
        return hi + d, lo + d
    F.tri, F.raw = tri, G
    return F


def grade(t: np.ndarray, want: np.ndarray, held: np.ndarray, limit: float = LIMIT) -> np.ndarray:
    """Levels along chainage t following `want` at most `limit` steep: the middle of the highest and lowest profiles
    the limit allows (cut and fill balanced), the held stations kept (roadkit_kit.settle grades the kit routes so)."""
    d = np.abs(t[:, None] - t[None, :]) * limit
    z = (np.max(want[None, :] - d, axis=1) + np.min(want[None, :] + d, axis=1)) / 2
    if held.any():
        z = np.clip(z, np.max(want[held][None, :] - d[:, held], axis=1), np.min(want[held][None, :] + d[:, held], axis=1))
        z[held] = want[held]
    return z


def wet_runs(G, s: np.ndarray) -> np.ndarray:
    wet = G.wet(s[:, 0], s[:, 1])
    for i0, i1, v in runs(wet):
        # a crossing is laid only over open water: a wet stretch whose ground nowhere lies under the water is walked
        # on the ground (a bridge or a deck there would stand on dry land or be buried in it)
        if v and ((i1 - i0) * STEP < MIN_WET or float(G.z(s[i0:i1, 0], s[i0:i1, 1]).min()) >= G.water):
            wet[i0:i1] = False
    return wet


def crossing(G, W: dict, spine: np.ndarray, i0: int, i1: int) -> dict:
    """How a wet stretch spine[i0:i1] is crossed: a plank bridge resting on both dry banks where a span covers the
    gap ({"kind": "bridge", "span", "ia", "ib", "za", "zb"}: its resting points' land), else a boardwalk at one deck
    height ({"kind": "walk", "deck"})."""
    ia, ib = max(0, i0 - 1), min(len(spine) - 1, i1)
    a, b = spine[ia], spine[ib]
    gap = float(np.hypot(*(b - a)))
    dry = i0 > 0 and i1 < len(spine) and not G.wet(a[0], a[1])[0] and not G.wet(b[0], b[1])[0]
    if dry and chord_ok(spine, ia, ib):
        u = (b - a) / max(gap, 1e-6)
        for br in sorted(W["bridges"], key=lambda r: r["span"]):
            if br["span"] * UPM < gap + 2 * BANK_FOOT:
                continue
            half = br["span"] * UPM / 2 - BANK_FOOT
            c = (a + b) / 2
            ea, eb = c - u * half, c + u * half
            if G.wet(np.array([ea[0], eb[0]]), np.array([ea[1], eb[1]])).any():
                continue
            ka = int(np.argmin(np.hypot(*(spine - ea).T)))
            kb = int(np.argmin(np.hypot(*(spine - eb).T)))
            return {"kind": "bridge", "span": br["span"], "ia": ia, "ib": ib, "ka": min(ka, i0), "kb": max(kb, i1),
                    "za": round(float(G.tri(ea[0], ea[1])[0][0]), 1), "zb": round(float(G.tri(eb[0], eb[1])[0][0]), 1)}
    return {"kind": "walk", "deck": round(raised_deck(G, W, spine, ia, ib, dry) or G.water + DECK_OVER, 1)}


BANK_SAMPLE = (3.0 * UPM, 8.0 * UPM)   # the kit's bank: the firm land this far past each landing (roadkit_kit.settle)


def legs(model: str) -> float:
    """How far a dock module's own legs reach under its model origin (its drawn triangles' lowest point), units."""
    from tools.newworld import roadkit as rk
    return float(rk.visual(model).reshape(-1, 3)[:, 2].min())


def raised_deck(G, W: dict, spine: np.ndarray, ia: int, ib: int, dry: bool) -> float | None:
    """The kit's crossing where no held span reaches (roadway.spans: bays of stock at pitch, a pier to the bed at each
    joint): a boardwalk whose deck stands level at its banks' own height (the firm land BANK_SAMPLE past each landing,
    plus LIFT), each module standing on its own legs, laid only where those legs reach the land under every module of
    the gap. None where the banks stand low enough for the deck at the water, or the legs cannot reach (a deeper gorge
    is left at the water and its unmet raise returned in UNMET_SPAN)."""
    if not dry:
        return None
    a, b = spine[ia], spine[ib]
    u = (b - a) / max(float(np.hypot(*(b - a))), 1e-6)
    banks = [float(G.z(*np.array([p + sg * u * o for o in BANK_SAMPLE]).T).max()) for p, sg in ((a, -1), (b, 1))]
    deck = max(banks) + LIFT
    if deck - (G.water + DECK_OVER) <= HOVER:
        return None
    mid = W["middle"]
    reach = deck - mid["deck"] + legs(mid["model"])          # the legs' feet, a level deck's whole way
    gap = spine[ia:ib + 1]
    bed = float(G.z(gap[:, 0], gap[:, 1]).min())
    if reach > bed and ("pier" not in W or reach - bed + PIER_EMBED > span_z(W["pier"]["model"])[2]):
        UNMET_SPAN.append([round(float(a[0])), round(float(a[1])), round((reach - bed) / UPM, 2)])
        return None
    return deck


PIER_EMBED = 0.6 * UPM          # a pier's foot this far into its bed (roadway.spans: embed)
PIER_LAP = 0.15 * UPM           # a pier's top this far up its leg, so no light shows at the joint


def span_z(model: str) -> tuple[float, float, float]:
    """A model's lowest and highest drawn point and its height, units."""
    from tools.newworld import roadkit as rk
    z = rk.visual(model).reshape(-1, 3)[:, 2]
    return float(z.min()), float(z.max()), float(z.max() - z.min())


def leg_feet(model: str) -> np.ndarray:
    """A dock module's legs: each leg's plan middle at its foot, in the model's frame (units)."""
    from tools.newworld import roadkit as rk
    v = rk.visual(model).reshape(-1, 3)
    low = v[v[:, 2] < v[:, 2].min() + 30.0, :2]
    feet: list = []
    for q in low:
        for f in feet:
            if np.hypot(*(f[0] / f[1] - q)) < 60.0:
                f[0] += q
                f[1] += 1
                break
        else:
            feet.append([q.copy(), 1])
    return np.array([f[0] / f[1] for f in feet])


def piers(G, W: dict, piece: dict, origin, yaw: float, rid: str, out: list) -> None:
    """A pier under each leg of a module whose leg stops over the land: the kit's pier to the bed (roadway.spans: its
    height the depth from the foot to the bed, its foot embedded), here the set's own piling, its top lapping the
    leg and its foot in the bed."""
    if "pier" not in W:
        return
    foot = origin[2] + span_z(piece["model"])[0]
    lo, hi, _ = span_z(W["pier"]["model"])
    G = FIN.setdefault(id(G), finished(G))     # the bed the roads leave, as the check judges a leg's footing
    m = rotation(0.0, 0.0, yaw)
    for lx, ly in leg_feet(piece["model"]):
        x, y, _ = np.asarray(origin, float) + m @ np.array([lx, ly, 0.0])
        bed = float(G.z(np.array([x]), np.array([y]))[0])
        if bed >= foot:
            continue
        top = foot + PIER_LAP
        if top - (hi - lo) > bed - PIER_EMBED:
            UNMET_SPAN.append([round(x), round(y), round((top - (hi - lo) - bed + PIER_EMBED) / UPM, 2)])
            continue
        out.append(ref(W["pier"]["base"], W["pier"]["model"], (x, y, top - hi), (0.0, 0.0, yaw), 1.0, "road_pier", rid))


UNMET_SPAN: list = []   # (x, y, metres) a gorge whose module legs stop short of its bed by this much


def level_line(G, P: dict, b: dict, rid: str, s: np.ndarray, cut: dict) -> dict | None:
    """A main road's level line, set from the land without its own bed: the land's level across the body's width
    plus LIFT, graded at LIMIT, each crossing's deck end held at its height a LANDING onto its bank. Its built
    stretches and crossings are spans (no bed under them). Kit-format stations in metres (roadkit.level_spine)."""
    if b.get("class") != "main" or b["builder"] in P.get("elsewhere", {}) or len(s) < 3:
        return None
    skin = P["skins"].get(b["builder"])
    if skin is None:
        return None
    W = P["wet"][skin["wet"]]
    wet, built = wet_runs(G, s), G.built(s[:, 0], s[:, 1])
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))]
    h = np.gradient(s, axis=0)
    n = np.column_stack([-h[:, 1], h[:, 0]]) / np.maximum(np.hypot(h[:, 0], h[:, 1]), 1e-6)[:, None]
    half = WIDTH_M / 2 * UPM * 0.8
    want = np.mean([G.z(*(s + n * o).T) for o in (-half, 0.0, half)], axis=0) + LIFT
    held = np.zeros(len(s), bool)
    xs: list = []
    for i0, i1, v in runs(wet):
        if not v or built[i0:i1].all():
            continue
        c = crossing(G, W, s, i0, i1)
        if c["kind"] == "bridge":
            za, zb = c["za"], c["zb"]
            i0, i1 = c["ka"], c["kb"]                      # the span reaches from resting point to resting point
            wet[i0:i1] = True
        else:
            za = zb = c["deck"]
        # the crossing is found again when laid at the start of its stretch outside any built ground (the spans below
        # are made of wet & ~built), so that start is a station
        c.update(i0=i0, i1=i1, f0=i0 + int(np.argmax(~built[i0:i1])))
        xs.append(c)
        near = (t >= t[i0] - LANDING) & (t < t[i0])
        far = (t > t[i1 - 1]) & (t <= t[i1 - 1] + LANDING)
        want[near], want[far], want[i0:i1] = za, zb, np.linspace(za, zb, i1 - i0)
        held |= near | far
        held[i0:i1] = True
    z = grade(t, want, held)
    # stations: every FOLLOW, each run's ends, each crossing's landings; a station between two others in line in plan
    # and in level is dropped
    marks = {0, len(s) - 1}
    for i0, i1, _ in runs(wet | built):
        marks |= {i0, max(0, i1 - 1)}
    for mask in (wet & ~built, built):
        for i0, i1, v in runs(mask):
            if v:
                marks |= {i0, max(0, i1 - 1)}
    for i in np.flatnonzero(held):
        if i == 0 or not held[i - 1] or i == len(s) - 1 or not held[i + 1]:
            marks.add(int(i))
    keep = sorted(marks | set(range(0, len(s), int(FOLLOW / STEP))))
    out = [keep[0]]
    for k in range(1, len(keep) - 1):
        a, m, c_ = out[-1], keep[k], keep[k + 1]
        if m in marks:
            out.append(m)
            continue
        f = (t[m] - t[a]) / max(t[c_] - t[a], 1e-6)
        p = s[a] + (s[c_] - s[a]) * f
        if float(np.hypot(*(s[m] - p))) > 0.05 * UPM or abs(z[m] - (z[a] + (z[c_] - z[a]) * f)) > 0.012 * UPM:
            out.append(m)
    out.append(keep[-1])
    st = s[out]
    ch = np.r_[0, np.cumsum(np.hypot(*np.diff(st, axis=0).T))] / UPM
    at = {i: float(ch[k]) for k, i in enumerate(out)}
    spans = [{"from": round(at[i0], 3), "to": round(at[max(i0, i1 - 1)], 3), "kind": "built" if v_b else "wet"}
             for mask, v_b in ((wet & ~built, False), (built, True)) for i0, i1, v in runs(mask) if v
             if i0 in at and max(i0, i1 - 1) in at]
    return {"road_id": f"p{rid}", "line_key": pieces_key(rid, s, b), "origin": [0.0, 0.0], "water_units": G.water,
            "width": WIDTH_M, "stations": [[round(float(p[0]) / UPM, 3), round(float(p[1]) / UPM, 3),
                                             round((float(zz) - G.water) / UPM, 3)] for p, zz in zip(st, z[out])],
            "spans": spans, "crossings": [{k: v for k, v in c.items() if k not in ("i0", "i1", "ia", "ib", "ka", "kb", "f0")} | {
                "from": round(at[c["f0"]], 3)} for c in xs]}


KITDIR = REPO / "out/newworld/roadpieces-kit"   # each road's settle input and the kit's answer (never committed)
KIT_WIDTH = 5.8          # settle samples the land across this (the kit's widest road); the body's own 6.9 m edges are
                         # measured apart (cross_faults)
KIT_GRID = 1.0           # the land grid handed to settle, metres
BEND_CLEAR = 25.0             # metres each side of a bend the kit refused inside a crossing that no plan station keeps
KIT_LIMIT = 0.08              # the kit settle's own steepest grade (roadway.settle limit=.08)
KIT_DRY = 0.3            # a made reach's least height over the water (settle `dry`), the boardwalk's own deck


def stock(W: dict) -> dict:
    """The kit's STOCK rows for one wet set, each fact measured from the dock module's drawn triangles: a bay one
    module long less a tenth (settle stretches a bay 0.9-1.1, so modules overlap, never part), its deck's clearance
    the set's own, its foot the reach of its own legs under the deck, its pier the set's piling."""
    mid = W["middle"]
    lo = legs(mid["model"])
    row = {"piece": "Dock", "pitch": round(W["module"] * 0.9, 4), "widest": 9.0, "clear": DECK_OVER / UPM,
           "foot": round((mid["deck"] - lo) / UPM, 3), "pier": (0.37, 0.37), "post": 1.0, "walk": 1.0}
    return {"arch": row, "deck": dict(row)}


def kit_level(G, P: dict, b: dict, rid: str, s: np.ndarray) -> dict | None:
    """A main road's level line and span schedule set by the kit's own settle over the whole route (roadpieces_kit.py
    in the kit's interpreter), on our land. Same form as before (stations in metres, levels over the water, spans by
    chainage), its crossings the kit's: level chords between two landings, their bays as the kit's spans put them."""
    import subprocess
    from tools.newworld import roadkit as rk
    if b.get("class") != "main" or b["builder"] in P.get("elsewhere", {}) or len(s) < 3:
        return None
    skin = P["skins"].get(b["builder"])
    if skin is None:
        return None
    W = P["wet"][skin["wet"]]
    d = KITDIR / f"p{rid}"
    d.mkdir(parents=True, exist_ok=True)
    m = s / UPM
    lo, hi = m.min(0) - 40.0, m.max(0) + 40.0
    xs, ys = np.arange(lo[0], hi[0] + KIT_GRID, KIT_GRID), np.arange(lo[1], hi[1] + KIT_GRID, KIT_GRID)
    gx, gy = np.meshgrid(xs, ys)
    h = ((G.z(gx.ravel() * UPM, gy.ravel() * UPM) - G.water) / UPM).reshape(gx.shape)
    np.savez(d / "ground.npz", h=h.astype(np.float32), x0=lo[0], y0=lo[1], step=KIT_GRID)
    from tools.newworld.roadkit import simplify
    line = simplify(m, 0.5)
    # a crossing is one straight chord between its dry landings (the kit refuses a bend inside one): no plan station
    # stands on open water or within an approach of it but the road's ends (roadkit.site does the same)
    wet = wet_runs(G, s)
    if wet.any():
        n = int(rk.APPROACH / STEP)
        near = np.convolve(wet, np.ones(2 * n + 1), "same") > 0
        idx = np.array([int(np.argmin(np.hypot(*(m - q).T))) for q in line])
        keep = ~near[idx]
        keep[[0, -1]] = True
        line = line[keep]
    for _ in range(4):
        # a crossing the kit finds spanning a bend is drawn straight: the plan stations within BEND_CLEAR of where it
        # bends are dropped (the road's ends kept), so the chord between its landings runs straight and the bend
        # falls on the land before or after it, inside the road's own corridor
        (d / "route.json").write_text(json.dumps({"road_id": rid, "line": line.round(3).tolist(), "width": KIT_WIDTH,
                                                      "lift": LIFT / UPM, "limit": KIT_LIMIT, "dry": KIT_DRY, "body": skirt(P), "seat": overhang(P),
                                                      "foot": min(b["length"] for b in P["bodies"]) + overhang(P),
                                                      "stock": stock(W)}))
        subprocess.run([str(rk.KITPY), "-B", str(Path(__file__).with_name("roadpieces_kit.py")), str(d),
                        str(rk.KIT / "kits/core")], check=True, cwd=str(d))
        K = json.loads((d / "settled.json").read_text())
        bent = re.match(r"crossing spans a bend at chainage ([0-9.]+)", K.get("refused", ""))
        if not bent or len(line) <= 2:
            break
        c_ = np.r_[0.0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
        keep = np.abs(c_ - float(bent.group(1))) > BEND_CLEAR
        keep[[0, -1]] = True
        if keep.all():
            break
        line = line[keep]
    if "refused" in K:
        KIT_REFUSED.append([rid, K["refused"]])
        return None
    spans = [{"from": round(k["from"], 3), "to": round(k["to"], 3), "kind": "wet"} for k in K["crossings"]]
    xs_ = []
    for j, k in enumerate(K["crossings"]):
        bays = [[round(q["x"], 3), round(q["y"], 3), round(q["z"], 3)] for q in K["puts"]
                if q["key"] == "Dock" and q["label"] in ("W", f"W {j + 1}")]
        xs_.append({"kind": "kit", "from": round(k["from"], 3), "to": round(k["to"], 3), "count": k["count"],
                    "a": [round(v, 3) for v in k["a"]], "b": [round(v, 3) for v in k["b"]], "bays": bays})
    return {"road_id": f"p{rid}", "line_key": pieces_key(rid, s, b), "origin": [0.0, 0.0], "water_units": G.water,
            "width": WIDTH_M, "settled": True, "skirt": skirt(P),
            "stations": [[round(x, 3), round(y, 3), round(z, 3)] for x, y, z in K["stations"]],
            "spans": spans, "crossings": xs_}


def skirt(P: dict) -> float:
    """The widest a body's skirt reaches across, metres (its rim's triangles): a crossing reaches the land all of it
    stands on, so no skirt hangs over the water beside a landing."""
    return round(2 * max(float(np.abs(rim(b["model"])[:, 0]).max()) for b in P["bodies"]) / UPM, 2)


def overhang(P: dict) -> float:
    """How far a body's skirt reaches past its own end along the road, metres (its rim against its length), and at
    least the kit's seat: a crossing's landing stands this far onto the land."""
    return round(max(1.2, max((float(np.abs(rim(b["model"])[:, 1]).max()) - b["length"] * UPM / 2) / UPM
                              for b in P["bodies"])), 2)


KIT_REFUSED: list = []   # (road, the kit's words) a road settle refused: laid as before, listed in the manifest


def kit_crossing(G, W: dict, rid: str, made: dict, out: list) -> None:
    """One crossing as the kit scheduled it: a plank bridge where one held span rests on both landings (the kit's
    slab), else a dock module at each of the kit's bays, its deck on the level chord, an end module at each landing,
    and under each leg that stops over the land a piling, its top lapping the leg and its foot sunk into the bed
    (roadway.spans: a pier from its foot to the sampled bed, embedded)."""
    a, b = np.array(made["a"], float), np.array(made["b"], float)
    deck = G.water + a[2] * UPM
    pa, pb = a[:2] * UPM, b[:2] * UPM
    chord = float(np.hypot(*(pb - pa)))
    heading = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
    for br in sorted(W["bridges"], key=lambda r: r["span"]):
        if chord + 2 * BANK_FOOT <= br["span"] * UPM <= chord + 2 * BANK_FOOT + 2 * W["module"] * UPM:
            c = (pa + pb) / 2
            ax = 0 if br.get("axis") == "x" else 1
            rot = pose_x(heading, np.array([0.0, 0.0, 1.0])) if ax == 0 else pose_for(heading, np.array([0.0, 0.0, 1.0]))
            off = rotation(*rot) @ np.array([br.get("cx", 0.0) if ax == 0 else 0.0, 0.0, 0.0])
            # an arched span (its top falls toward its ends) sits with each end's walked top at its landing's level
            # on the bank, never its crown: the crown then stands over the level line, the ends meet the approaches
            t_ = collision(br["model"]).reshape(-1, 3)
            alls = np.linspace(t_[:, ax].min(), t_[:, ax].max(), 65)
            lps = np.zeros((65, 2)); lps[:, ax] = alls
            tp = tops(collision(br["model"]), lps)
            ok = np.flatnonzero(~np.isnan(tp))
            R_ = rotation(*rot)
            tz, xs, ws = [], [], []
            for e in (ok[0], ok[-1]):
                le = np.zeros(3); le[ax] = alls[e]
                w = R_ @ le + np.array([c[0] - off[0], c[1] - off[1], 0.0])
                land = float(G.z(w[:1], w[1:2])[0])
                tz.append(max(land, deck - LIFT) + LIFT - float(tp[e])); xs.append(float(alls[e])); ws.append(w[:2])
            # tilted by the banks' own difference, each end on its bank (the far end never sheer over its land)
            run_ = float(np.hypot(*(ws[1] - ws[0])))
            pitch = math.atan2(tz[1] - tz[0], run_)
            d_ = (ws[1] - ws[0]) / max(run_, 1e-6)
            rot = pose_x(math.atan2(d_[1], d_[0]) - (0.0 if ax == 0 else 0.0),
                         np.array([-math.sin(pitch) * d_[0], -math.sin(pitch) * d_[1], math.cos(pitch)])) if ax == 0 else rot
            z0 = tz[0] + (tz[1] - tz[0]) * (0.0 - xs[0]) / (xs[1] - xs[0])
            out.append(ref(br["base"], br["model"], (c[0] - off[0], c[1] - off[1], z0), rot, 1.0, "road_bridge",
                           rid, span=br["span"], floor=True))
            return
    bays = made["bays"]
    for k, (x, y, z) in enumerate(bays):
        end = k in (0, len(bays) - 1)
        piece = W["end"] if end else W["middle"]
        hh = heading + math.pi if k == len(bays) - 1 else heading
        rz = (-hh) % (2 * math.pi)
        o = np.array([x * UPM, y * UPM, G.water + z * UPM - piece["deck"]])
        out.append(ref(piece["base"], piece["model"], tuple(o), (0.0, 0.0, rz), 1.0, "road_boardwalk", rid, floor=True))
        piers(G, W, piece, o, rz, rid, out)


def pieces_key(rid: str, s: np.ndarray, b: dict) -> str:
    """A road's spine and what its level line is set by: its builder and class, never its row's names, reason or lore (a
    place renamed on 2026-12-24 left seven roads without their committed line, laid off the bed cut to it)."""
    return hashlib.sha256(np.ascontiguousarray(np.round(s, 1)).tobytes() +
                          json.dumps([rid, b["builder"], b["class"], LIMIT, LIFT, LANDING, WIDTH_M]).encode()).hexdigest()[:12]


def committed_level(rid: str, s: np.ndarray, b: dict) -> dict | None:
    f = LEVELS / f"p{rid}.json"
    if not f.exists():
        return None
    L = json.loads(f.read_text())
    return L if L.get("line_key") == pieces_key(rid, s, b) else None


def level_z(L: dict, pts: np.ndarray) -> np.ndarray:
    """The level line's height (units) at plan points near it."""
    from scipy.spatial import cKDTree
    from tools.newworld import roadkit as rk
    q, z, _ = rk.level_spine(L, step=0.25)
    return z[cKDTree(q).query(pts)[1]]


def levels(out_dir: Path = LEVELS) -> list:
    """Every main road's level line set from the land without its bed and written where none stands for its spine."""
    P, builders = tables()
    G = Ground()
    sp, roads, nodes = spines()
    sp = {rid: s for rid, s in ((rid, held_run(G, s)) for rid, s in sp.items()) if len(s) >= 2}
    _, cut = junction_pass(G, P, builders, sp, roads, nodes)
    wrote = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for rid in sorted(sp):
        b = builders.get(rid)
        if not b or committed_level(rid, sp[rid], b):
            continue
        L = kit_level(G, P, b, rid, sp[rid]) or level_line(G, P, b, rid, sp[rid], cut)
        if L:
            (out_dir / f"p{rid}.json").write_text(json.dumps(L, separators=(",", ":")) + "\n")
            wrote.append(rid)
    return wrote


FIN: dict = {}     # the finished land (base and the roads' bed) a lay judges its bodies on, one per Ground
LANDING_SHIFT = int(3.7 * UPM / STEP)   # a body moves onto the land this far past a landing at most: one dock bay
LAP_MAX, GAP_MAX = 2.0 * UPM, 1.3 * UPM   # how far neighbouring bodies lap or part (Skyrim's 573 pairs, p5 and p75:
                                          # docs/research/skyrim/roads.md A2)
SHARE_STEP = 0.1 * UPM   # the laps tried, one from the next
CHUNK_IN = 1.0 * UPM     # how far inside the run an edge chunk ends: its steep side falls on the last body, not past it
LAP_SINK = 4.0     # units: a body that must lie further over its neighbour than LAP_MAX lies this far under it
OWED: list = []    # (road, x, y, hover, sunk) a body no stock length fits across its width: paved with chunks instead
UNMET: list = []   # (road, x, y, what): a slot the land or a laid piece left no room in, returned, never forced


def body_on(G, b: dict, rid: str, spine: np.ndarray, i: int, j: int, scale: float, L: dict) -> tuple:
    """The body `b` from station i to station j on the level line: (origin, rotation, how far it stands off the
    finished land, how far that land stands over it)."""
    a, c = spine[i], spine[j]
    za, zc = level_z(L, np.array([a, c]))
    run_ = float(np.hypot(*(c - a)))
    heading = math.atan2(c[1] - a[1], c[0] - a[0])
    pitch = math.atan2(float(zc - za), max(run_, 1e-6))
    u = np.array([math.cos(heading), math.sin(heading)])
    rot = pose_for(heading, np.array([-math.sin(pitch) * u[0], -math.sin(pitch) * u[1], math.cos(pitch)]))
    mid = (a + c) / 2
    sfc = surface_world(b, np.array([mid[0], mid[1], 0.0]), rot, scale)
    origin = np.array([mid[0], mid[1], (za + zc) / 2 - float(np.median(sfc[:, 2]))])
    # over a crest the straight body sags under the line between its ends: it is lifted by the sag, so its
    # surface never lies under the line the land is cut to
    f_ = np.linspace(0.0, 1.0, 9)
    zl = level_z(L, a[None, :] + f_[:, None] * (c - a)[None, :])
    origin[2] += max(0.0, float(np.max(zl - (za + (zc - za) * f_))))
    s_ = surface_world(b, origin, rot, scale)
    Fin = FIN.setdefault(id(G), finished(G))       # judged on the land the bed leaves, as the check judges it
    hi_, _ = Fin.tri(s_[:, 0], s_[:, 1])
    return origin, rot, misfit(Fin, b, origin, rot, scale, s_), float((hi_ - s_[:, 2]).max())


def body_run(G, P: dict, skin: dict, rid: str, spine: np.ndarray, i0: int, i1: int, L: dict, share: float, seen: dict) -> tuple:
    """One try at a run's bodies along spine[i0:i1], each starting `share` steps before the end of the one before it (a
    gap where negative; a part step is saved up until it makes a whole one): (refs, owed, the steps the closing body
    lies over the one before it past LAP_MAX, 0 when it does not). A body that must lie further over is set LAP_SINK
    lower, so two like surfaces never share one height. `seen` holds the bodies the tries before measured."""
    bodies = sorted(P["bodies"], key=lambda b: -b["length"])
    got, owed = [], []
    i, end = i0, None        # end: the station the body before ends on
    pull = 0                 # steps the run's last body is pulled back from a landing to find land under its rim
    while i < i1 - 1:
        i_ = i
        for b in bodies:
            i = i_
            last = b is bodies[-1]
            scale = float(rng(rid, i, b["key"]).uniform(*P["scale"]))
            j = i + max(2, int(round(b["length"] * UPM * scale / STEP)))
            if j >= i1:
                if not last:
                    continue
                # the run's last body ends on the run's last station (a landing or the road's end), lapping back
                # over the body before it, so no piece runs past a landing
                j = i1 - 1 - pull
                i = max(i0, j - max(2, int(round(b["length"] * UPM * scale / STEP))))
            if not last and not chord_ok(spine, i, j):
                continue
            k = (b["key"], i, j, scale)
            if k not in seen:
                seen[k] = body_on(G, b, rid, spine, i, j, scale, L)
            origin, rot, off, sunk = seen[k]
            # the whole body against the finished land across its own width (the level line is set across the kit's
            # narrower carriageway): a body an edge of which hangs or is buried past its skirt gives way to a shorter
            # one, and the shortest that still cannot is listed, and its stretch paved with chunks (lay_dry)
            if off > HOVER + 1 or sunk > SINK + 1:
                if not last:
                    continue
                # next to a landing the deck's last bay lies on the bank: the body starts (or ends) further onto the
                # land, up to one bay, until its whole rim has land under it
                if j == i1 - 1 - pull and pull < LANDING_SHIFT:
                    pull += 2
                    i = i_
                    break
                if i - i0 < LANDING_SHIFT and j != i1 - 1 - pull:
                    i += 2
                    break
                owed.append((len(got), i, j, [rid, round(float(origin[0])), round(float(origin[1])), round(off / UPM, 2),
                                              round(sunk / UPM, 2)]))
            over = 0 if end is None else end - i       # the steps this body lies over the one before it
            low = LAP_SINK if over * STEP > LAP_MAX else 0.0
            got.append(ref(skin["bodies"][b["key"]], b["model"], origin - [0.0, 0.0, low], rot, scale, "road_body", rid, floor=True))
            if j == i1 - 1 - pull:                     # the run's end body closes the run
                return got, owed, over if low else 0
            n = len(got)
            i, end = max(i_ + 1, j - (round(n * share) - round((n - 1) * share))), j
            break
    return got, owed, 0


def lay_dry(G, P: dict, skin: dict, rid: str, spine: np.ndarray, i0: int, i1: int, out: list, faults: list, L: dict):
    """Bodies made to the level line, centre to centre at their length along spine[i0:i1]: the longest whose chord
    keeps to the spine, pitched to the line, its surface's middle on the line (the land under it is cut to the line
    by the bed layer); then the edge chunks in candidate slots along each side, each kept only where the finished
    land takes it, an unmet slot returned."""
    # the run's own length is shared out among its bodies as the kit shares a span among whole bays: the lap nearest
    # none, inside what Skyrim's own neighbours show, at which the closing body needs no longer lap than the others
    tries = sorted(np.arange(-GAP_MAX, LAP_MAX + 1, SHARE_STEP) / STEP, key=lambda k: (abs(k), k))
    best, seen = None, {}
    for share in tries:
        t = body_run(G, P, skin, rid, spine, i0, i1, L, float(share), seen)
        if best is None or (len(t[1]), t[2]) < (len(best[1]), best[2]):
            best = t
        if not best[1] and not best[2]:
            break
    # where no body fits (ground a place keeps lies past the road's edge, and its long skirt would hang over it), the
    # stretch is paved with the large chunks, which have no skirt
    piece = {b["model"]: b for b in P["bodies"]}

    def hangs(r: dict) -> bool:        # as the check judges it
        return misfit(G, piece[r["model"]], np.array([r["x"], r["y"], r["z"]]), (r["rx"], r["ry"], r["rz"]), r["scale"]) > HOVER + 1
    loose = {n: (i, j, row) for n, i, j, row in best[1] if hangs(best[0][n])}
    out.extend(r for n, r in enumerate(best[0]) if n not in loose)
    for i, j, row in loose.values():
        OWED.append(row)
        patch(getattr(G, "raw", G), P, skin, rid, spine, i, j, out, faults)
    keys = sorted(skin["chunks"])
    seg = spine[i0:i1]
    sc = np.r_[0, np.cumsum(np.hypot(*np.diff(seg, axis=0).T))]
    for k, t in enumerate(np.arange(SLOT / 2, sc[-1], SLOT)):
        R = rng(rid, i0, k, "slot")
        side = 1 if k % 2 else -1
        t0 = t + float(R.uniform(-0.3, 0.3)) * SLOT
        q = at_len(seg, sc, min(sc[-1], t + 1)) - at_len(seg, sc, max(0.0, t - 1))
        nrm = np.array([-q[1], q[0]]) / max(1e-6, float(np.hypot(*q)))
        key = keys[int(R.integers(0, len(keys)))]
        ch = next(c for c in P["chunks"] if c["key"] == key)
        scale = float(R.uniform(*P["scale"]))
        # a chunk lies wholly between the run's ends: past a road's last body its steep side stood as a bank of earth
        # across the way (route 335), where the body's own long skirt runs out into the land
        half = scale * float(np.abs(rim(ch["model"])[:, :2]).max()) + CHUNK_IN
        if sc[-1] < 2 * half:
            UNMET.append([rid, round(float(seg[0][0])), round(float(seg[0][1])), "the run is shorter than the chunk"])
            continue
        p0 = at_len(seg, sc, min(max(t0, half), sc[-1] - half))
        p = p0 + side * (WIDTH_M / 2 * UPM - float(R.uniform(0.2, 1.0)) * UPM) * nrm
        if G.wet(p[0], p[1])[0] or G.built(p[0], p[1])[0]:
            UNMET.append([rid, round(float(p[0])), round(float(p[1])), "wet or built"])
            continue
        heading = math.atan2(q[1], q[0]) + float(R.uniform(-TURN, TURN)) + math.pi * int(R.integers(0, 2))
        origin, rot, hover, _ = seat(G, ch, p, heading, scale)
        if hover > HOVER:
            UNMET.append([rid, round(float(p[0])), round(float(p[1])), f"land {hover / UPM:.2f} m off"])
            continue
        out.append(ref(skin["chunks"][ch["key"]], ch["model"], origin, rot, scale, "road_chunk", rid, floor=True))


PATCH_STEP = 1.9 * UPM            # the large chunks' spacing where a stretch is paved with them (L01-L03 4.1-5.3 m):
                                  # each overlaps the next, so no land shows between them
TURN = math.radians(15)           # a paving or edge chunk's turn off the road's line
RUN = 4                           # paving chunks of one variant in a row before the next variant takes over
PATCH_ACROSS = (-1.7 * UPM, 0.0, 1.7 * UPM)   # three rows: the middle row covers the seam of the outer two


BARE: list = []   # (road, x, y, metres) where no piece lies on the land: a bank too steep for any; left painted


def patch(G, P, skin, rid, spine, i: int, j: int, out: list, faults: list, bare: list = BARE):
    large = sorted(k for k in skin["chunks"] if k.startswith("ChunkL"))
    seg = spine[i:j + 1]
    sc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(seg, axis=0).T))])
    for k, t in enumerate(np.arange(PATCH_STEP / 2, max(sc[-1], PATCH_STEP / 2 + 1), PATCH_STEP)):
        p = at_len(seg, sc, t)
        q = at_len(seg, sc, min(sc[-1], t + 1)) - at_len(seg, sc, max(0.0, t - 1))
        nrm = np.array([-q[1], q[0]]) / max(1e-6, float(np.hypot(*q)))
        for a, off in enumerate(PATCH_ACROSS):
            R = rng(rid, i, k, a, "patch")
            # one variant for RUN chunks in a row on each side, then the next: the paving changes along the run in
            # stretches, never chunk by chunk
            key = large[(int(rng(rid, i, k // RUN, a, "patchrun").integers(0, len(large))))]
            ch = next(c for c in P["chunks"] if c["key"] == key)
            c = p + nrm * off
            sc_ = float(R.uniform(*P["scale"]))
            h = math.atan2(q[1], q[0]) + float(R.uniform(-TURN, TURN)) + math.pi * int(R.integers(0, 2))
            # seated on the land the bed leaves (a kit road's end is cut under its level): on the raw land the paving
            # stood proud of the finished ground as separate slabs
            origin, rot, hover, _ = seat(FIN.setdefault(id(G), finished(G)), ch, c, h, sc_)
            if hover > HOVER:
                bare.append([rid, round(float(c[0])), round(float(c[1])), round(hover / UPM, 2)])
                continue
            out.append(ref(skin["chunks"][key], ch["model"], origin, rot, sc_, "road_chunk", rid, floor=True))
    # each end of the paving is softened by the verge's ground cover and the mud over its last edge (end_cover); a
    # loose chunk past the end stood proud of the land as a lump the walking mesh cut off, walked or not
    for e, (t0, sgn) in enumerate(((0.0, -1.0), (float(sc[-1]), 1.0))):
        R = rng(rid, i, j, e, "fray")
        p = at_len(seg, sc, t0)
        q = at_len(seg, sc, min(sc[-1], t0 + 1)) - at_len(seg, sc, max(0.0, t0 - 1))
        u = q / max(1e-6, float(np.hypot(*q)))
        nrm = np.array([-u[1], u[0]])
        end_cover(G, rid, p, u * sgn, nrm, R, out)


def end_cover(G, rid: str, p, u, nrm, R, out: list) -> None:
    """Ground cover of the kit roads' verge palette laid over a paving end's last edge, across the road's width just
    past its last row, so no straight chunk edge shows against the mud."""
    from tools.newworld import roadkit as rk
    if "model" not in _COVER:
        f = OUT / "patch/flora/bases.json"      # the plants' patch (flora-patch), never the edits' output after it
        _COVER["model"] = {b["ref"]: b["model"] for b in json.loads(f.read_text())["bases"]} if f.exists() else {}
    model = _COVER["model"]
    for a in np.arange(-COVER_HALF, COVER_HALF + 1, COVER_STEP):
        c = p + u * (PATCH_STEP / 2 + float(R.uniform(-0.3, 0.6)) * UPM) + nrm * (a + float(R.normal(0, 0.2)) * UPM)
        gz = float(G.z(c[:1], c[1:])[0])
        if gz < G.water or G.built(c[0], c[1])[0]:
            continue
        pal = rk.VERGE_WET if G.wet(c[0], c[1])[0] or gz < G.water + rk.VERGE_WET_OVER else rk.VERGE_DRY
        w = np.array([x[1] for x in pal], float)
        base = pal[int(R.choice(len(pal), p=w / w.sum()))][0]
        if base in model:
            out.append(ref(base, model[base], (c[0], c[1], gz), (0.0, 0.0, float(R.uniform(0, 2 * math.pi))),
                           float(R.uniform(0.8, 1.2)), "road_cover", rid))


_COVER: dict = {}
COVER_HALF = 3.0 * UPM     # across the paving's width (three rows 1.7 m apart, each chunk about 4 m)
COVER_STEP = 0.9 * UPM




def at_len(pts: np.ndarray, sc: np.ndarray, t: float) -> np.ndarray:
    return np.array([np.interp(t, sc, pts[:, 0]), np.interp(t, sc, pts[:, 1])])


DECK_SAMPLES = 41
DECK_BURY = 0.05 * UPM   # the most the land may stand over any point of a bridge's deck
DECK_CLEAR = 0.2 * UPM   # a span the bank reaches is lifted so its deck's top stands this far over the land: the planks
                         # lie on the bank whole (their thickness, about 0.2 m), never cut by it


def deck_line(br: dict, origin, rot) -> tuple[np.ndarray, np.ndarray]:
    """World points over the bridge model's whole deck (its collision's extent along and across its long axis, a grid
    of DECK_SAMPLES by three) and the deck's top there."""
    ax = 0 if br.get("axis") == "x" else 1
    c = collision(br["model"]).reshape(-1, 3)
    lo, hi = c.min(0), c.max(0)
    a = np.linspace(lo[ax], hi[ax], DECK_SAMPLES)
    b = np.array([0.8 * lo[1 - ax], 0.0, 0.8 * hi[1 - ax]])
    A, B = np.meshgrid(a, b)
    lp = np.zeros((A.size, 2))
    lp[:, ax], lp[:, 1 - ax] = A.ravel(), B.ravel()
    top = tops(collision(br["model"]), lp)
    m = rotation(*rot)
    w = np.asarray(origin, float) + (m @ np.c_[lp, np.nan_to_num(top)].T).T
    return w, np.where(np.isfinite(top), w[:, 2], np.nan)


DECK_STEP = 0.6 * UPM   # the most a deck's last plank may stand over the land at its end: a step, never a drop


def deck_ends(G, br: dict, origin, rot) -> list:
    """(end, height): how far each end of the deck's walked line (its middle row) stands over the land under it."""
    w, z = deck_line(br, origin, rot)
    n = len(z) // 3
    mid_w, mid_z = w[n:2 * n], z[n:2 * n]
    ok = ~np.isnan(mid_z)
    if ok.sum() < 2:
        return []
    i = np.flatnonzero(ok)
    out = []
    for name, k in (("near", i[0]), ("far", i[-1])):
        land = float(G.z(mid_w[k:k + 1, 0], mid_w[k:k + 1, 1])[0])
        out.append((name, float(mid_z[k]) - land))
    return out


def end_points(br: dict, origin, rot) -> list:
    """(name, world point, deck top, outward unit vector) at each end of the deck's walked line."""
    w, z = deck_line(br, origin, rot)
    n = len(z) // 3
    mw, mz = w[n:2 * n], z[n:2 * n]
    i = np.flatnonzero(~np.isnan(mz))
    if len(i) < 2:
        return []
    a, b = mw[i[0], :2], mw[i[-1], :2]
    u = (b - a) / max(float(np.hypot(*(b - a))), 1e-6)
    return [("near", mw[i[0]], float(mz[i[0]]), -u), ("far", mw[i[-1]], float(mz[i[-1]]), u)]


def bridge_steps(G, W: dict, br: dict, origin, rot, rid: str, out: list) -> None:
    """A deck end standing more than a step over its bank gets the wet kit's short steps, their high edge at the
    deck's end and the rest sunk in the bank; the ground is left as it is (owner, 2026-12-05)."""
    st = W.get("steps")
    if not st:
        return
    c = collision(st["model"])
    high = st.get("high", "-x")                  # the side of the piece its top tread is on
    ax, sgn = (0 if high[1] == "x" else 1), (1.0 if high[0] == "+" else -1.0)
    v = c.reshape(-1, 3)[:, ax]
    lp = np.zeros((96, 2))
    lp[:, ax] = np.linspace(v.max() if sgn > 0 else v.min(), 0.0, 96)
    tz = tops(c, lp)
    k = int(np.flatnonzero(~np.isnan(tz))[0])
    edge, top = float(lp[k, ax]), float(np.nanmax(tz[k:k + 4]))   # the top tread's outer edge and height
    for _, p, zt, u in end_points(br, origin, rot):
        if zt - float(G.z(p[:1], p[1:2])[0]) <= DECK_STEP:
            continue
        plus = -sgn * u                          # the piece's +axis in the world: its treads descend along u
        h = math.atan2(plus[1], plus[0])
        r = pose_x(h, np.array([0.0, 0.0, 1.0])) if ax == 0 else pose_for(h, np.array([0.0, 0.0, 1.0]))
        o = np.array([p[0] - plus[0] * edge, p[1] - plus[1] * edge, zt - top])
        out.append(ref(st["base"], st["model"], o, r, 1.0, "road_steps", rid, floor=True,   # walked on, as its deck is
                       end=[round(float(p[0]), 1), round(float(p[1]), 1)]))


def deck_under(G, br: dict, origin, rot) -> float:
    """How far the land stands over the deck at its worst point along the whole deck (units; negative: clear)."""
    w, z = deck_line(br, origin, rot)
    ok = np.isfinite(z)
    if not ok.any():
        return 0.0
    return float((G.z(w[ok, 0], w[ok, 1]) - z[ok]).max())


def _bridge(G, W: dict, rid: str, spine: np.ndarray, i0: int, i1: int, out: list, made: dict):
    """The level line's bridge: its span over the gap's middle, its deck at the line's held heights on each bank (the
    bed brings the bank up to the line, so the deck meets the road at its width with no step)."""
    ia, ib = max(0, i0 - 1), min(len(spine) - 1, i1)
    a, b = spine[ia], spine[ib]
    heading = math.atan2(b[1] - a[1], b[0] - a[0])
    br = next(r for r in W["bridges"] if r["span"] == made["span"])
    u = np.array([math.cos(heading), math.sin(heading)])
    half = br["span"] * UPM / 2 - BANK_FOOT
    c = (a + b) / 2
    za, zb = made["za"], made["zb"]
    ax = 0 if br.get("axis") == "x" else 1
    lp = np.zeros((2, 2))
    lp[:, ax] = [br.get("cx", 0.0) - half, br.get("cx", 0.0) + half]
    dz = tops(collision(br["model"]), lp)
    own = float(dz[1] - dz[0]) if not np.isnan(dz).any() else 0.0
    rise = math.atan2(zb - za - own, 2 * half)
    n = np.array([-math.sin(rise) * u[0], -math.sin(rise) * u[1], math.cos(rise)])
    rot = pose_x(heading, n) if br.get("axis") == "x" else pose_for(heading, n)
    m = rotation(*rot)
    off = m @ np.array([br.get("cx", 0.0) if ax == 0 else 0.0, br.get("cx", 0.0) if ax == 1 else 0.0, 0.0])
    origin = np.array([c[0] - off[0], c[1] - off[1], (za + zb) / 2 - float(np.nanmean(dz)) - off[2]])
    out.append(ref(br["base"], br["model"], origin, rot, 1.0, "road_bridge", rid, span=br["span"], floor=True))
    bridge_steps(G, W, br, origin, rot, rid, out)


def lay_wet(G, W: dict, rid: str, spine: np.ndarray, i0: int, i1: int, out: list, made: dict | None = None):
    """A wet stretch spine[i0:i1]: one plank bridge resting on both banks where both are dry and a span covers the
    gap; else a boardwalk of dock modules one module apart at one deck height, an end module on each bank. `made`:
    the crossing as the road's level line set it (its kind, span and resting heights), laid as set."""
    if made and made["kind"] == "bridge":
        _bridge(G, W, rid, spine, i0, i1, out, made)
        return
    if made and made["kind"] == "kit":
        kit_crossing(G, W, rid, made, out)
        return
    if made and made["kind"] == "walk":
        _walk(G, W, rid, spine, i0, i1, out, made.get("deck"))
        return
    ia, ib = max(0, i0 - 1), min(len(spine) - 1, i1)
    a, b = spine[ia], spine[ib]
    gap = float(np.hypot(*(b - a)))
    heading = math.atan2(b[1] - a[1], b[0] - a[0])
    dry = i0 > 0 and i1 < len(spine) and not G.wet(a[0], a[1])[0] and not G.wet(b[0], b[1])[0]
    if dry and chord_ok(spine, ia, ib):
        for br in sorted(W["bridges"], key=lambda r: r["span"]):
            if br["span"] * UPM < gap + 2 * BANK_FOOT:
                continue
            u = np.array([math.cos(heading), math.sin(heading)])
            half = br["span"] * UPM / 2 - BANK_FOOT
            c = (a + b) / 2
            ea, eb = c - u * half, c + u * half
            if G.wet(np.array([ea[0], eb[0]]), np.array([ea[1], eb[1]])).any():
                continue
            za, zb = float(G.tri(ea[0], ea[1])[0][0]), float(G.tri(eb[0], eb[1])[0][0])
            # the model's own middle (`cx`, mesh units along its long axis) over the gap's middle; its deck at both
            # resting points on the banks' land: a deck that climbs along its own length (a ramp at one end) is tilted
            # by its own rise as well as the land's, so neither end stands sheer over its bank
            ax = 0 if br.get("axis") == "x" else 1
            lp = np.zeros((2, 2))
            lp[:, ax] = [br.get("cx", 0.0) - half, br.get("cx", 0.0) + half]
            dz = tops(collision(br["model"]), lp)
            own = float(dz[1] - dz[0]) if not np.isnan(dz).any() else 0.0
            rise = math.atan2(zb - za - own, 2 * half)
            n = np.array([-math.sin(rise) * u[0], -math.sin(rise) * u[1], math.cos(rise)])
            rot = pose_x(heading, n) if br.get("axis") == "x" else pose_for(heading, n)   # the span's long axis
            m = rotation(*rot)
            off = m @ np.array([br.get("cx", 0.0) if ax == 0 else 0.0, br.get("cx", 0.0) if ax == 1 else 0.0, 0.0])
            origin = np.array([c[0] - off[0], c[1] - off[1], (za + zb) / 2 - float(np.nanmean(dz)) - off[2]])
            # the deck over its whole length stands on or over the land: a bank rising past a resting point lifts the
            # span, never buries its end planks
            origin[2] += max(0.0, deck_under(G, br, origin, rot) + DECK_CLEAR)
            out.append(ref(br["base"], br["model"], origin, rot, 1.0, "road_bridge", rid, span=br["span"], floor=True))
            bridge_steps(G, W, br, origin, rot, rid, out)
            return
    _walk(G, W, rid, spine, i0, i1, out)


def _walk(G, W: dict, rid: str, spine: np.ndarray, i0: int, i1: int, out: list, deck: float | None = None):
    mod = W["module"] * UPM
    deck = deck or G.water + DECK_OVER
    reach = int(math.ceil(mod / STEP))                   # an end module rests a module onto its bank, meeting the road
    s0, s1 = max(0, i0 - reach), min(len(spine) - 1, i1 + reach - 1)
    pts = spine[s0:s1 + 1]
    sc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    # the deck runs where the land lies under it: from the first to the last point of the stretch (a module's reach
    # onto each bank) whose land is under the deck, so each end module meets its bank at the deck's height and none
    # stands buried in rising land
    low = np.nonzero(G.z(pts[:, 0], pts[:, 1]) < deck)[0]
    t0, t1 = (float(sc[low[0]]), float(sc[low[-1]])) if len(low) else (0.0, float(sc[-1]))
    n = max(2, int(math.ceil((t1 - t0) / mod)))
    for k in range(n):
        t = t0 + (k + 0.5) * (t1 - t0) / n
        p = at_len(pts, sc, t)
        q0, q1 = at_len(pts, sc, max(0.0, t - mod / 2)), at_len(pts, sc, min(sc[-1], t + mod / 2))
        h = math.atan2(q1[1] - q0[1], q1[0] - q0[0])
        end = k in (0, n - 1)
        piece = W["end"] if end else W["middle"]
        # a module's way through is its x; an end module's deck stops short on its -x side, which faces its bank
        hh = h + math.pi if k == n - 1 else h
        out.append(ref(piece["base"], piece["model"], (p[0], p[1], deck - piece["deck"]), (0.0, 0.0, (-hh) % (2 * math.pi)),
                       1.0, "road_boardwalk", rid, floor=True))
        piers(G, W, piece, np.array([p[0], p[1], deck - piece["deck"]]), (-hh) % (2 * math.pi), rid, out)


def pose_x(heading: float, normal: np.ndarray) -> tuple[float, float, float]:
    """(rx, ry, rz) turning a piece's +x along `heading` and its +z onto `normal`."""
    from scipy.optimize import least_squares
    n = normal / np.linalg.norm(normal)
    along = np.array([math.cos(heading), math.sin(heading), 0.0])
    along = along - n * along.dot(n)
    along /= np.linalg.norm(along)
    rz = (-heading) % (2 * math.pi)

    def f(p):
        m = rotation(p[0], p[1], p[2])
        return np.concatenate([m[:, 2] - n, m[:, 0] - along])
    s = least_squares(f, [0.0, 0.0, rz], bounds=([-0.7, -0.7, rz - 0.7], [0.7, 0.7, rz + 0.7]), xtol=1e-12, ftol=1e-12)
    return float(s.x[0]), float(s.x[1]), float(s.x[2]) % (2 * math.pi)


def junctions(sp: dict, roads: dict, nodes: dict, main: set) -> dict:
    """node -> its main roads' ends [(road id, 0 or -1)] where three or more main roads meet at a junction."""
    at = defaultdict(list)
    for rid, r in roads.items():
        if rid in main and rid in sp:
            at[r["from_node_id"]].append((rid, 0))
            at[r["to_node_id"]].append((rid, -1))
    return {n: v for n, v in at.items() if len(v) >= 3 and nodes[n]["kind"] == "junction"}


def end_heading(s: np.ndarray, end: int) -> float:
    a, b = (s[0], s[min(len(s) - 1, 20)]) if end == 0 else (s[-1], s[max(0, len(s) - 21)])
    return math.atan2(b[1] - a[1], b[0] - a[0])


def held_run(G, s: np.ndarray) -> np.ndarray:
    """The longest stretch of a spine inside the land grid; the whole spine on the province."""
    return held_run_mask(s, G.held(s[:, 0], s[:, 1]))


def held_run_mask(s: np.ndarray, k: np.ndarray) -> np.ndarray:
    """The longest stretch of `s` where `k` holds."""
    if k.all():
        return s
    best, i = (0, 0), 0
    while i < len(k):
        if k[i]:
            j = i
            while j < len(k) and k[j]:
                j += 1
            best = max(best, (j - i, i))
            i = j
        else:
            i += 1
    return s[best[1]:best[1] + best[0]]


def common_key(G, P) -> str:
    """What every road's pieces stand on beside the road's own rows: the ground the Ground reads (its build, the
    patched land, the relief's heights, the landcover, the built places' footprints), the pieces tables, the laid
    models the pieces are read from, and the code of this stage."""
    from tools.newworld import codekey
    h = hashlib.sha256()
    for f in (*GROUND_FILES, PIECES, *STACK_FILES):
        h.update(f.name.encode() + (hashlib.sha256(f.read_bytes()).digest() if f.exists() else b"-"))
    h.update(json.dumps([G.build_id, G.places, G.water], sort_keys=True).encode())
    h.update(json.dumps(P, sort_keys=True).encode())
    h.update(codekey.files_digest(codekey.closure("tools.newworld.roadpieces", REPO), REPO).encode())
    return h.hexdigest()[:24]


def road_key(common: str, rid: str, spine: np.ndarray, row: dict | None, cut: tuple) -> str:
    """One road's key: the common key, its spine's bytes, its builder row, the junction cut at its two ends, its
    committed level line, and the roads' bed under it and 7 m to each side (`finished`: what its pieces are seated on)."""
    h = hashlib.sha256(common.encode() + rid.encode())
    h.update(np.ascontiguousarray(spine, dtype=np.float64).tobytes())
    h.update(json.dumps([row, list(cut)], sort_keys=True).encode())
    f = LEVELS / f"p{rid}.json"
    h.update(f.read_bytes() if f.exists() else b"-")
    from tools.newworld import roadkit as rk
    for dx, dy in ((0, 0), (7, 0), (-7, 0), (0, 7), (0, -7)):
        h.update(np.round(rk.patch_dz(spine[:, 0] + dx * UPM, spine[:, 1] + dy * UPM), 1).tobytes())
    return h.hexdigest()[:24]


def junction_pass(G, P, builders, sp: dict, roads: dict, nodes: dict) -> tuple[list, dict]:
    """The three-way pieces where a main road's branch leaves, and how far each arm's bodies start from them."""
    main = {rid for rid, b in builders.items() if b["class"] == "main"}
    out, cut = [], {}
    for n, arms in sorted(junctions(sp, roads, nodes, main).items()):
        node = np.array([nodes[n]["world_x"], nodes[n]["world_y"]])
        if not G.held(node[0], node[1])[0] or any(a[0] not in sp for a in arms) \
                or G.built(node[0], node[1])[0] or G.wet(node[0], node[1])[0]:
            continue
        hs = {a: end_heading(sp[a[0]], a[1]) for a in arms}

        def opposed(p, q):
            return abs(abs((hs[p] - hs[q] + math.pi) % (2 * math.pi) - math.pi) - math.pi)
        _, p, q = min((opposed(p, q), p, q) for i, p in enumerate(arms) for q in arms[i + 1:])
        branch = [a for a in arms if a not in (p, q)][0]
        through = hs[q] + math.pi                            # along the through road, from q's side to p's
        right = math.sin(hs[branch] - through) < 0           # the piece's arm is its +x: the right of its +y
        heading = through if right else through + math.pi
        if builders[p[0]]["builder"] not in P["skins"]:
            continue
        skin = P["skins"][builders[p[0]]["builder"]]
        j = P["junction"]
        scale = float(rng(n, "junction").uniform(*P["scale"]))
        origin, rot, hover, _ = seat(G, j, node, heading, scale)
        if hover > HOVER:
            continue                                         # the land there takes no junction piece: the roads run on
        out.append(ref(skin["junction"], j["model"], origin, rot, scale, "road_junction", p[0]))
        for a in arms:
            cut[a] = int(JUNCTION_CLEAR / STEP)
    return out, cut


def lay(G, P, builders, db: Path = DB, store: Path | None = None, counts: dict | None = None):
    """The pieces of every road, junctions first. With `store`, a road whose key stands takes its pieces, faults and
    bare spots from the store and is not laid; `counts` gets {"laid", "kept"}."""
    line, roads, nodes = spines(db)
    sp = {rid: s for rid, s in ((rid, held_run(G, s)) for rid, s in line.items()) if len(s) >= 2}
    past = {rid: {"whole": line[rid]} for rid, s in sp.items() if len(s) != len(line[rid])}   # a block's edge cuts it
    BARE.clear()
    UNMET.clear()
    out, cut = junction_pass(finished(G), P, builders, sp, roads, nodes)
    faults: list = []
    common = common_key(G, P) if store is not None else ""
    laid = kept = 0
    for rid in sorted(sp, key=lambda r: (len(r), r)):
        if store is None:
            one(G, P, builders, rid, sp[rid], cut, out, faults, **past.get(rid, {}))
            continue
        key = road_key(common, rid, sp[rid], builders.get(rid), (cut.get((rid, 0), 0), cut.get((rid, -1), 0)))
        f = store / f"{rid}.json"
        try:
            got = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
        except ValueError:
            got = None
        if got and got.get("key") == key:
            out += got["refs"]
            faults += got["faults"]
            BARE.extend(got["bare"])
            JOINS.extend(got.get("joins", []))
            UNMET.extend(got.get("unmet", []))
            kept += 1
            continue
        o, fl, b0, j0, u0 = [], [], len(BARE), len(JOINS), len(UNMET)
        one(G, P, builders, rid, sp[rid], cut, o, fl, **past.get(rid, {}))
        out += o
        faults += fl
        store.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"key": key, "refs": o, "faults": fl, "bare": BARE[b0:], "joins": JOINS[j0:],
                                 "unmet": UNMET[u0:]}, separators=(",", ":")),
                     encoding="utf-8")
        laid += 1
    if store is not None:
        for f in store.glob("*.json"):       # a road gone from the network leaves no store behind
            if f.stem not in sp:
                f.unlink()
    if counts is not None:
        counts.update(laid=laid, kept=kept)
    return out, faults


JOIN_KIT_R = 6.0 * UPM   # a road end this near a kit route's spine meets the kit road
JOIN_RUN = 4.0           # metres: the meeting end's paving runs this far on over the kit road's end
_KIT: dict = {}


def join_kit(G, P, skin, builders, rid: str, s: np.ndarray, out: list, faults: list) -> None:
    """Where this road's end meets a kit-laid road, its chunk paving runs JOIN_RUN on along its heading over the kit
    road's end, so the kit's last slabs fade under the first chunks and no torn edge shows between them."""
    from scipy.spatial import cKDTree
    if "tree" not in _KIT:
        sp, _, _ = spines()
        kit = [p for k, v in sp.items() if builders.get(k, {}).get("builder") in P.get("elsewhere", {}) for p in v]
        _KIT["tree"] = cKDTree(kit) if kit else None
    if _KIT["tree"] is None or len(s) < 4:
        return
    for end, nxt in ((0, 3), (-1, -4)):
        q = s[end]
        if not _KIT["tree"].query_ball_point(q, JOIN_KIT_R):
            continue
        d = q - s[nxt]
        u = d / max(float(np.hypot(*d)), 1e-6)
        ext = np.array([q + u * k * STEP for k in range(-2, int(JOIN_RUN * UPM / STEP) + 1)])
        patch(G, P, skin, rid + ".join", ext, 0, len(ext) - 1, out, faults)
        JOINS.append([rid, round(float(q[0])), round(float(q[1]))])


JOINS: list = []   # (road, x, y): each road end that runs on over a kit road's end


def one(G, P, builders, rid: str, s: np.ndarray, cut: dict, out: list, faults: list, whole=None) -> None:
    """One road's pieces (its body runs, chunks and wet crossings) appended to `out`, its faults to `faults`. A road
    the small world's edge cuts (`whole` is its line on the province) keeps its committed level, which its bed there
    is cut to, and is laid only where the block has land."""
    b = builders.get(rid)
    if not b:
        faults.append(f"road {rid}: no row in builders.jsonl")
        return
    if b["class"] == "place":      # laid whole on the ground of the places it joins, by their own builds
        return
    elsewhere = b["builder"] in P.get("elsewhere", {})   # laid by its own stage (pieces.json "elsewhere") but for
    skin = P["skins"].get("native" if elsewhere else b["builder"])   # its wet ends, which that stage trims
    if skin is None:
        faults.append(f"road {rid}: builder {b['builder']} has no skin in pieces.json")
        return
    built = G.built(s[:, 0], s[:, 1])
    F = finished(G)        # what the pieces are seated on: the land with the roads' bed laid
    # a main road is laid to its level line (committed, else set now from the land without the bed): its crossings
    # where the line set them, its bodies on the line
    L = committed_level(rid, whole, b) if whole is not None and not elsewhere and b["class"] == "main" else None
    if L:
        s, n0 = whole, len(out)
        built = G.built(s[:, 0], s[:, 1])
    else:
        whole = None
    L = None if elsewhere or b["class"] != "main" else (L or committed_level(rid, s, b) or
                                                          level_line(G, P, b, rid, s, cut))
    if L and any(c["kind"] == "kit" for c in L["crossings"]) or L and L.get("settled"):
        # a road the kit settled is laid on its settled line (its crossings straightened onto their chords), sampled
        # as the spine is, so the pieces' places and the line's chainage are one
        from tools.newworld import roadkit as rk
        s = rk.level_spine(L, step=STEP / UPM)[0]
        built = G.built(s[:, 0], s[:, 1])
    if whole is not None:
        built = built | ~G.held(s[:, 0], s[:, 1])
    made: dict = {}
    if L:
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))] / UPM
        wet = np.zeros(len(s), bool)
        for sp_ in L["spans"]:
            if sp_["kind"] == "wet":
                wet |= (t >= sp_["from"] - 1e-3) & (t <= sp_["to"] + 1e-3)
        for c in L["crossings"]:
            made[int(np.argmin(np.abs(t - c["from"])))] = c
    else:
        wet = wet_runs(G, s)
    lo, hi = cut.get((rid, 0), 0), len(s) - cut.get((rid, -1), 0)
    for i0, i1, v in runs(wet):
        if elsewhere and not (v and (i0 == 0 or i1 == len(s))):
            continue
        if v:
            if not built[i0:i1].all():
                mk = made.get(i0) or next((c for k_, c in made.items() if abs(k_ - i0) <= 2), None)
                lay_wet(F, P["wet"][skin["wet"]], rid, s, i0, i1, out, mk)
            continue
        if b["class"] != "main":
            continue
        for k0, k1, inside in runs(built[i0:i1]):
            a, c = max(i0 + k0, lo), min(i0 + k1, hi)
            if not inside and c - a > 2:
                lay_dry(F, P, skin, rid, s, a, c, out, faults, L)
    if not elsewhere and b["class"] == "main":
        join_kit(G, P, skin, builders, rid, s, out, faults)
    if whole is not None:
        out[n0:] = [q for q in out[n0:] if G.held(q["x"], q["y"])[0]]


def alts(model: str, skin: dict) -> list[dict]:
    """The model's surface (3D index 0) and skirt (index 1) given the skin's textures (paths after textures\\)."""
    from tools.newworld.place import texsets
    out = []
    for s in texsets.shapes(resolver().read(model)):
        for idx, key in ((0, "surface"), (1, "skirt")):
            if s.index == idx and skin.get(key):
                out.append({"shape": s.name, "index": idx, "slots": skin[key] + [""] * (8 - len(skin[key]))})
    return out


def bases(P: dict) -> list[dict]:
    """bases.json rows: each skinned body, chunk and junction base, its surface and skirt swapped (NewWorld.cs Refs)."""
    rows, seen = [], set()
    for _, skin in sorted(P["skins"].items()):
        pairs = [(skin["bodies"][p["key"]], p["model"]) for p in P["bodies"]]
        pairs += [(skin["chunks"][p["key"]], p["model"]) for p in P["chunks"] if p["key"] in skin["chunks"]]
        pairs += [(skin["junction"], P["junction"]["model"])]
        for base, model in pairs:
            if base not in seen:
                seen.add(base)
                at = alts(model, skin)
                if at:
                    rows.append({"ref": base, "alt_textures": at})
    return rows


def write(out: Path, refs: list[dict], P: dict, build_id: str, faults: list[str]) -> dict:
    d = out / "refs/roads"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("cy*.jsonl"):
        old.unlink()
    rows: dict[int, list[str]] = defaultdict(list)
    for r in refs:
        rows[r["cell"][1]].append(json.dumps(r, separators=(",", ":")))
    h = hashlib.sha256()
    for cy in sorted(rows):
        txt = "\n".join(rows[cy]) + "\n"
        h.update(txt.encode())
        (d / f"cy{cy:+04d}.jsonl").write_text(txt, encoding="utf-8")
    (d / "bases.json").write_text(json.dumps({"schema": 1, "bases": bases(P)}, indent=1), encoding="utf-8")
    count: dict = defaultdict(int)
    for r in refs:
        count[r["cls"]] += 1
    clear = plants_on(out, refs)
    (d / "clear.json").write_text(json.dumps(clear, indent=1, sort_keys=True), encoding="utf-8")
    man = {"build_id": build_id, "count": dict(sorted(count.items())), "faults": faults, "bare": BARE, "joins": JOINS, "unmet": UNMET,
           "shard_sha256": h.hexdigest()[:16], "roads": road_hashes(refs),
           "cleared": {rid: len(v) for rid, v in sorted(clear["roads"].items())}}
    (d / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    return man


FLOOR_CLS = ("road_body", "road_chunk", "road_junction", "road_boardwalk", "road_bridge")


def plants_on(out: Path, refs: list[dict]) -> dict:
    """The things of the world's plant patch (patch/flora, flora-patch's output: plants and the painted roads' verge
    shrubs, flowers, rocks and cairns alike) standing on a laid piece: a thing whose foot lies under a walked piece's
    own top triangles in plan. Bethesda's roads keep their surface clear and
    set their densest shrubs, ferns and flowers right at its edge (docs/research/skyrim/roads.md section 4: 2.8 shrubs
    and ferns per 100 m2 at 0-1 m outside the edge, 12.8 times the open ground), so the margin off the edge is none.
    {"roads": {road: [ids]}, "rows": {id: shard row}}; the edits stage drops them from the placed refs."""
    floor = [r for r in refs if r["cls"] in FLOOR_CLS]
    rows_ = sorted({r["cell"][1] + k for r in floor for k in (-1, 0, 1)})
    pl = []
    for cy in rows_:
        f = out / "patch/flora" / f"cy{cy:+04d}.jsonl"
        if f.exists():
            pl += [json.loads(ln) for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()]
    res: dict = {"roads": {}, "rows": {}}
    cy_of = {o["id"]: o["cell"][1] for o in pl}
    for i, rid in plants_on_refs(pl, floor).items():
        res["roads"].setdefault(rid, []).append(i)
        res["rows"][i] = cy_of[i]
    res["roads"] = {k: sorted(v) for k, v in res["roads"].items()}
    return res


FOOT_ON = 0.3          # a thing stands on the road when this share of its own foot does (a rock lapping the edge stays)
FOOT_BAND = 25.0       # units: its foot is its mesh this near the road's height
FOOT_REACH = 8.0 * UPM  # how far a thing's stems stand from its own point (the undergrowth pieces: up to 7 m)


@lru_cache(maxsize=None)
def _verts(model: str) -> np.ndarray:
    """A model's own vertices, at most about 600 of them."""
    from tools.newworld import roadkit as rk
    try:
        v = rk.placed_tris(dict(model=model, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0, scale=1.0)).reshape(-1, 3)
    except Exception:           # a model with no triangles of its own (an effect): its point alone is judged
        return np.zeros((0, 3))
    return v[::max(1, len(v) // 600)]


def foot_share(o: dict, t: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> float:
    """The share of the thing's own foot (its mesh within FOOT_BAND of the road's height on the side it stands) that
    lies in plan under the piece's triangles t, whose bounds are lo and hi."""
    v = _verts(o["model"]) if o.get("model") else np.zeros((0, 3))
    p = np.array([o["x"], o["y"]])
    off = float(np.hypot(*np.maximum(0.0, np.maximum(lo[:2] - p, p - hi[:2]))))
    if not len(v) or off > float(np.hypot(v[:, 0], v[:, 1]).max()) * o.get("scale", 1.0):     # out of its own reach
        return 0.0
    w = (rotation(o["rx"], o["ry"], o["rz"]) @ (v * o.get("scale", 1.0)).T).T + [o["x"], o["y"], o["z"]]
    way = p + np.linspace(0.0, 1.0, 12)[:, None] * ((lo[:2] + hi[:2]) / 2 - p)
    z = tops(t, way)
    z = z[~np.isnan(z)]
    if not len(z):
        return 0.0
    zt = float(z[min(1, len(z) - 1)])
    foot = w[np.abs(w[:, 2] - zt) < FOOT_BAND][:, :2]
    return float((~np.isnan(tops(t, foot))).mean()) if len(foot) else 0.0


def plants_on_refs(pl: list[dict], laid: list[dict]) -> dict:
    """{plant id: road} for each plant that stands on a laid walked piece: its point under the piece's own top
    triangles in plan, or FOOT_ON of its own foot there (a clump's stems stand metres from its point: a bush whose
    point lay beside route 335 grew in the middle of it)."""
    from scipy.spatial import cKDTree
    from tools.newworld import roadkit as rk
    floor = [r for r in laid if r["cls"] in FLOOR_CLS]
    res: dict = {}
    if not pl or not floor:
        return res
    xy = np.array([[o["x"], o["y"]] for o in pl])
    T = cKDTree(xy)
    for r in floor:
        t = rk.placed_tris(r)
        lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        k = np.array(T.query_ball_point(((lo[:2] + hi[:2]) / 2), float(np.hypot(*(hi[:2] - lo[:2]))) / 2 + FOOT_REACH), int)
        if not len(k):
            continue
        on = ~np.isnan(tops(t, xy[k]))
        for i, yes in zip(k, on):
            if pl[i]["id"] not in res and (yes or foot_share(pl[i], t, lo, hi) >= FOOT_ON):
                res[pl[i]["id"]] = r["road"].split(".")[0]
    return res


def run(out: Path = OUT, store: Path | None = STORE) -> dict:
    """Lay and write. The store is the plugin folder's own (STORE beside the province's, a `--out`'s beside it)."""
    P, builders = tables()
    G = Ground()
    store = store if out == OUT or store is None else out.parent / "roadpieces-roads"
    n: dict = {}
    refs, faults = lay(G, P, builders, store=store, counts=n)
    man = write(out, refs, P, G.build_id, faults)
    print("roadpieces:", ", ".join(f"{v} {k}" for k, v in man["count"].items()), f"; {len(faults)} faults;",
          f"{n.get('laid', 0)} roads laid, {n.get('kept', 0)} kept from the store")
    return man


def road_hashes(refs: list[dict]) -> dict:
    """Each road's laid rows as one hash: what a later stage reads of it."""
    per: dict = {}
    for r in sorted(refs, key=lambda r: (r["road"], r["cls"], r["x"], r["y"], r["base"])):
        per.setdefault(r["road"], hashlib.sha256()).update(json.dumps(r, sort_keys=True).encode())
    return {k: v.hexdigest()[:16] for k, v in sorted(per.items())}


def redo_count(out: Path = OUT) -> dict:
    """{"redo", "of", "unit", "cells"}: the roads whose laid rows differ from the standing output's (laid again in
    memory, about twenty seconds, and compared row for row), and the cells those rows stand in: what the stages after
    this one must redo. A change of this tool's code that moves no road's rows redoes none."""
    P, builders = tables()
    refs, _ = lay(Ground(), P, builders)
    now = road_hashes(refs)
    was_rows = read_refs(out) if (out / "refs/roads").exists() else []
    was = road_hashes(was_rows)
    diff = sorted(k for k in set(now) | set(was) if now.get(k) != was.get(k))
    cells = {tuple(r["cell"]) for r in refs + was_rows if r["road"] in set(diff)}
    return {"redo": len(diff), "of": len(set(now) | set(was)), "unit": "roads", "cells": len(cells)}


def read_refs(out: Path) -> list[dict]:
    return [json.loads(ln) for f in sorted((out / "refs/roads").glob("cy*.jsonl"))
            for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()]


def check_faults(G, P, refs: list[dict]) -> list[str]:
    """Every body and junction measured against the land's own two triangulations (no surface point more than HOVER
    over the land, none of the land more than SINK over it; a chunk only the latter); every boardwalk module's deck
    at DECK_OVER over the water; every plank bridge with dry land under both ends."""
    by_model = {p["model"]: p for p in P["bodies"] + P["chunks"] + [P["junction"]]}
    steps = [r for r in refs if r["cls"] == "road_steps"]
    out = []
    for r in refs:
        o = np.array([r["x"], r["y"], r["z"]])
        rot = (r["rx"], r["ry"], r["rz"])
        at = f"{r['cls']} {r['base']} road {r['road']} at ({r['x']:.0f}, {r['y']:.0f})"
        if r["cls"] in ("road_body", "road_chunk", "road_junction"):
            pc = by_model[r["model"]]
            s = surface_world(pc, o, rot, r["scale"])
            hi, _ = G.tri(s[:, 0], s[:, 1])
            mis, snk = misfit(G, pc, o, rot, r["scale"], s), float((hi - s[:, 2]).max())
            if mis > HOVER + 1 or snk > SINK + 1:
                out.append(f"{at}: stands off the land (surface or rim; {mis / UPM:.2f} on the step's scale), "
                           f"the land {snk / UPM:.2f} m over it")
        elif r["cls"] == "road_boardwalk":
            w = next(w for w in P["wet"].values() for k in ("end", "middle") if w[k]["model"] == r["model"])
            piece = w["end"] if w["end"]["model"] == r["model"] else w["middle"]
            # off the water's deck height, every leg stands in the land or on a piling under its own foot
            feet = [o[:2] + rotation(0.0, 0.0, rot[2])[:2, :2] @ np.array(f) for f in leg_feet(r["model"])]
            footed = all(float(G.z(f[:1], f[1:2])[0]) >= r["z"] + legs(r["model"]) - 2 or
                         any(q["cls"] == "road_pier" and math.hypot(q["x"] - f[0], q["y"] - f[1]) < 60 for q in refs)
                         for f in feet)
            if abs(r["z"] + piece["deck"] - (G.water + DECK_OVER)) > 2 and not footed:
                out.append(f"{at}: deck neither at {DECK_OVER / UPM:.2f} m over the water nor on legs or piers reaching the land")
            if float(G.z(o[:1], o[1:2])[0]) > r["z"] + piece["deck"]:
                out.append(f"{at}: the land stands over its deck")
        elif r["cls"] == "road_bridge":
            br = next(b for w in P["wet"].values() for b in w["bridges"] if b["model"] == r["model"])
            m = rotation(*rot)
            ax = 0 if br.get("axis") == "x" else 1
            for sgn in (-1, 1):
                lp = np.zeros(3)
                lp[ax] = br.get("cx", 0.0) + sgn * (br["span"] * UPM / 2 - BANK_FOOT)
                e = o + m @ lp
                if G.wet(e[0], e[1])[0]:
                    out.append(f"{at}: an end rests on water or wet ground")
            lp = np.zeros((40, 3))
            lp[:, ax] = br.get("cx", 0.0) + np.linspace(-1, 1, 40) * (br["span"] * UPM / 2 - BANK_FOOT)
            mid = o + (m @ lp.T).T
            if float(G.z(mid[:, 0], mid[:, 1]).min()) >= G.water:
                out.append(f"{at}: crosses no open water (the land under it all stands over the water)")
            if deck_under(G, br, o, rot) > DECK_BURY:
                out.append(f"{at}: the land stands over its deck by {deck_under(G, br, o, rot) / UPM:.2f} m")
            for end, h in deck_ends(G, br, o, rot):
                if h > DECK_STEP and not any(s["road"] == r["road"] and min(
                        math.hypot(s.get("end", (s["x"], s["y"]))[0] - e[1][0], s.get("end", (s["x"], s["y"]))[1] - e[1][1]) for e in end_points(br, o, rot)) < 2.5 * UPM
                        for s in steps):
                    out.append(f"{at}: its deck's {end} end stands {h / UPM:.2f} m sheer over its bank")
    return out


JOIN_REACH = 8.0 * UPM   # a road end's last piece and the meeting road's nearest piece (or kit spine) lie this near


def piece_len(model: str) -> float:
    """The longest horizontal extent of a model's real triangles, game units."""
    if model not in _LEN:
        from tools.newworld import roadkit as rk
        t = rk.visual(model).reshape(-1, 3)
        _LEN[model] = float(max(np.ptp(t[:, 0]), np.ptp(t[:, 1])))
    return _LEN[model]


_LEN: dict = {}


def join_faults(G, refs: list[dict], kit: Path | None) -> list[str]:
    """A torn end: a main road's end that meets another laid road (within JOIN_KIT_R of its spine) with no piece of
    that road, or of the kit road's spine, within JOIN_REACH of its own last piece. An island: a chunk with no other
    road piece (or kit spine point) within its own length."""
    from scipy.spatial import cKDTree
    P, B = tables()
    sp, _, _ = spines()
    laid = [r for r in refs if r["cls"] in ("road_body", "road_chunk", "road_junction", "road_boardwalk", "road_bridge")]
    by_road: dict = defaultdict(list)
    for r in laid:
        by_road[r["road"]].append((r["x"], r["y"]))
    kitp = []
    kp = kit / "paint.json" if kit else None
    if kp and kp.exists():
        kitp = [p[:2] for p in json.loads(kp.read_text(encoding="utf-8"))["points"]]
    kt = cKDTree(kitp) if kitp else None
    out = []
    pts = [(p, k) for k, v in sp.items() for p in v[::4]]
    st = cKDTree([p[:2] for p, _ in pts]) if pts else None
    for rid, s in (sp.items() if st is not None else ()):
        b = B.get(rid, {})
        if b.get("class") != "main" or b.get("builder") in P.get("elsewhere", {}) or not by_road.get(rid):
            continue
        own = cKDTree(by_road[rid])
        for e in (s[0], s[-1]):
            if G.built(e[:1], e[1:2])[0]:     # an end inside a place meets the place's streets, not a laid road
                continue
            near = {pts[i][1] for i in st.query_ball_point(e[:2], JOIN_KIT_R)} - {rid}
            for o in near:
                ob = B.get(o, {})
                if ob.get("class") != "main":
                    continue
                d0, i0 = own.query(e[:2])
                if d0 > JOIN_REACH:      # the road's end lies in a place's streets: no laid end to meet
                    continue
                last = own.data[i0]
                if ob.get("builder") in P.get("elsewhere", {}):
                    if kt is None:
                        continue
                    d = kt.query(last)[0]
                elif by_road.get(o):
                    d = cKDTree(by_road[o]).query(last)[0]
                else:
                    continue
                if d > JOIN_REACH:
                    out.append(f"road {rid} meets road {o} at ({e[0]:.0f}, {e[1]:.0f}): a torn end, {d / UPM:.1f} m "
                               f"between its last piece and the meeting road's")
    allp = cKDTree([(r["x"], r["y"]) for r in laid])
    for i, r in enumerate(laid):
        if r["cls"] != "road_chunk":
            continue
        L = piece_len(r["model"]) * r.get("scale", 1.0)
        n = [j for j in allp.query_ball_point((r["x"], r["y"]), L / 2 + 15 * UPM) if j != i and math.hypot(
            laid[j]["x"] - r["x"], laid[j]["y"] - r["y"]) <= (L + piece_len(laid[j]["model"]) * laid[j].get("scale", 1.0)) / 2]
        if not n and not (kt is not None and kt.query((r["x"], r["y"]))[0] <= L):
            out.append(f"road_chunk {r['base']} road {r['road']} at ({r['x']:.0f}, {r['y']:.0f}): an island, touching "
                       f"no other road piece (each judged by its own length ({L / UPM:.1f} m)")
    return out


def check(out: Path = OUT, kit: Path | None = None) -> int:
    P, _ = tables()
    G = finished(Ground())      # the land with the roads' bed laid, as the lay seats its pieces: the raw land stands
    refs = read_refs(out)       # over a cutting and under a bank, and fails a road laid right
    fl = check_faults(G, P, refs)
    fl += join_faults(G, refs, kit or out / "refs/roadkit")
    man = json.loads((out / "refs/roads/manifest.json").read_text(encoding="utf-8"))
    fl += [f"stage: {f}" for f in man.get("faults", [])]
    print(f"roadpieces check: {len(refs)} pieces, {len(fl)} faults")
    for f in fl[:60]:
        print("  FAIL", f)
    return 1 if fl else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("plan", "run", "check", "count", "levels"))
    ap.add_argument("--whole", action="store_true", help="lay every road, neither reading nor writing the store")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--kit", type=Path, help="the kit roads' refs folder (default: <out>/refs/roadkit)")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        run(a.out, None if a.whole else STORE)
        return 0
    if a.cmd == "levels":
        print("roadpieces levels:", json.dumps(levels()))
        return 0
    if a.cmd == "count":
        print(json.dumps(redo_count(a.out)))
        return 0
    if a.cmd == "check":
        return check(a.out, a.kit)
    P, builders = tables()
    refs, faults = lay(Ground(), P, builders)
    count: dict = defaultdict(int)
    for r in refs:
        count[r["cls"]] += 1
    print(dict(sorted(count.items())), f"{len(faults)} faults")
    return 0


if __name__ == "__main__":
    sys.exit(main())
