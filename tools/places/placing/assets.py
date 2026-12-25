"""The asset library: what each model is, measured once from its real triangles (CONTRACT.md, "The asset library").

    python -m tools.places.placing.assets build [--bases K,K] [--limit N] [--workers N]
    python -m tools.places.placing.assets show <base key>
    python -m tools.places.placing.assets prove          every proof of the library, counted

One record per model (keyed by the converted model's content key, the key tools/places/shape.py keys its cache
by), one row per base we hold over its model, and one row in excluded.jsonl for every base not offered, with why.
Run in the kit's interpreter (shapely and Embree); nothing is installed there. Lengths are metres in the model's
own frame; a turn is [rx, ry, rz] in degrees, each counter-clockwise about its axis, R = Rx . Ry . Rz (the game
record's angles negated: tools/places/xform.py), a single number a turn about z.

How each property is measured (never from the box where the triangles say more):

- feet: the mesh clipped to BAND over its lowest point, laid on the plan and joined; each joined patch is a foot.
  A leg with no cap under it (drawn open) is its outline filled. One patch is a `slab`, one ring a `rim`.
- tops: the faces turned up (within LEVEL of level), grouped by height; each group's joined outline less what of
  the mesh stands in it (an upright, a baked jug); `head` is the least clear height above it by rays, `lip` the
  height to which a rim closes its edge, `open` the sides a hand reaches it from.
- sides: the front from the sit markers' own heading; else the back from the mesh (the one closed flat side whose
  opposite is open, or the side its origin lies on as a wall piece's does). Makers' usage is laid over these at
  read time from the assemblies' usage file. What cannot be measured is absent.
- wall: the side the model's origin lies on (settle.on_wall's test, on the real triangles) and the patches of the
  mesh that lie in that plane.
- rests: the sides it lies stably on, by its hull's centre over the hull of what touches the ground that way.
- markers: the mesh's own furniture markers (use_space.markers) and each one's entry spots as use_space.entries
  stands a person at them.
- void: room under a top that is open to a side (a chair goes under a table).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ASSETS_VERSION = 2
UNITS = 70.0
BAND = 0.02          # what of the mesh lies this near its lowest point touches the ground
GROW = 0.003         # faces laid on the plan are joined across seams this wide
LEVEL = 0.96         # a face whose normal's z is past this (16 degrees) is a surface a thing rests on
TOP_BAND = 0.03      # a joined run of faces that climbs is cut into surfaces this high
TOP_MIN = 0.008      # a surface smaller than this (m2), or narrower than TOP_WIDE, holds nothing
TOP_WIDE = 0.05
HEAD_MIN = 0.10      # a surface with less than this clear above it holds nothing a hand lays (a bed's slats)
LIP_LEVELS = (0.01, 0.02, 0.04, 0.08, 0.15, 0.3)
VOID_MIN = 0.3       # room this high under a top is room for another thing
SIDES = {"+x": (1.0, 0.0), "-x": (-1.0, 0.0), "+y": (0.0, 1.0), "-y": (0.0, -1.0)}
OPPOSITE = {"+x": "-x", "-x": "+x", "+y": "-y", "-y": "+y", "+z": "-z", "-z": "+z"}
REST_TURNS = {"-z": ("upright", (0.0, 0.0, 0.0)), "-x": ("on its -x side", (0.0, -90.0, 0.0)),
              "+x": ("on its +x side", (0.0, 90.0, 0.0)), "-y": ("on its -y side", (90.0, 0.0, 0.0)),
              "+y": ("on its +y side", (-90.0, 0.0, 0.0)), "+z": ("upside down", (180.0, 0.0, 0.0))}
USES = {1: "sit", 2: "sleep", 4: "lean"}
KINDS = {"clutter": "misc", "plant": "flora"}
OVERRIDES = Path(__file__).with_name("overrides.json")


def root() -> Path:
    base = os.environ.get("PLACING_CACHE") or Path.home() / ".argonia/cache/placing"
    return Path(base) / "assets" / f"v{ASSETS_VERSION}"


# ---------- geometry ----------
def rotation(turn) -> np.ndarray:
    """The 3x3 of a turn in degrees ([rx, ry, rz] or a turn about z), counter-clockwise: Rx . Ry . Rz."""
    from tools.places import xform
    t = [0.0, 0.0, float(turn)] if isinstance(turn, (int, float)) else [float(v) for v in turn]
    return np.asarray(xform.rotation([-math.radians(v) for v in t]), float)


def turn_of(R) -> list[float]:
    """A rotation back to its turn in degrees."""
    from tools.places import xform
    return [round(-math.degrees(v), 6) + 0.0 for v in xform._angles([list(map(float, r)) for r in np.asarray(R)])]


def _clip(T: np.ndarray, axis: int, lo: float, hi: float) -> list[np.ndarray]:
    """Each triangle's part between lo and hi along an axis, as polygons of 3D points."""
    v = T[:, :, axis]
    inside = (v.min(1) >= lo) & (v.max(1) <= hi)
    out = [t for t in T[inside]]
    for t in T[~inside & (v.max(1) > lo) & (v.min(1) < hi)]:
        poly = [p for p in t]
        for bound, keep_below in ((hi, True), (lo, False)):
            nxt = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                ia = a[axis] <= bound if keep_below else a[axis] >= bound
                ib = b[axis] <= bound if keep_below else b[axis] >= bound
                if ia:
                    nxt.append(a)
                if ia != ib:
                    f = (bound - a[axis]) / (b[axis] - a[axis])
                    nxt.append(a + f * (b - a))
            poly = nxt
            if len(poly) < 3:
                break
        if len(poly) >= 3:
            out.append(np.array(poly))
    return out


def _joined(polys: list[np.ndarray], axes=(0, 1), grow: float = GROW, fill: bool = False, grown: bool = False):
    """Polygons laid on a plane and joined (seams of `grow` healed); with `fill`, an outline drawn with no face
    inside it (a leg open underneath) is filled. Returns a shapely geometry in true size, or with `grown` still
    grown by `grow` (an upright wall seen from above is a line: it is kept as a strip)."""
    import shapely
    from shapely.geometry import LineString, Polygon
    from shapely.ops import unary_union
    geoms = []
    for p in polys:
        q = np.asarray(p)[:, list(axes)]
        if len(q) < 3:
            continue
        pg = Polygon(q)
        geoms.append(pg if pg.is_valid and pg.area > 1e-9 else LineString(np.r_[q, q[:1]]))
    if not geoms:
        return Polygon()
    g = unary_union(shapely.buffer(np.array(geoms, dtype=object), grow, quad_segs=2))
    if fill:
        parts = [Polygon(p.exterior) for p in _parts(g)]
        g = unary_union(parts)
    return g if grown else g.buffer(-grow, quad_segs=2).buffer(0)


def _parts(g) -> list:
    if g is None or g.is_empty:
        return []
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and not p.is_empty]


def _rings(p, tol: float = 0.002) -> list[list[list[float]]]:
    """A polygon as the contract writes it: rings of [x, y], the outline first and counter-clockwise."""
    from shapely.geometry.polygon import orient
    s = p.simplify(tol)
    p = orient(s if s.geom_type == "Polygon" and not s.is_empty else p, 1.0)
    return [[[round(float(x), 4), round(float(y), 4)] for x, y in list(r.coords)[:-1]]
            for r in (p.exterior, *p.interiors)]


def polygon(rings):
    """A contract polygon back as a shapely one."""
    from shapely.geometry import Polygon
    return Polygon(rings[0], rings[1:])


class Rays:
    """Rays against a set of triangles: Embree where the interpreter has it, plain arithmetic otherwise."""
    def __init__(self, T: np.ndarray):
        self.T = np.ascontiguousarray(T, "f")
        self.scene = None
        if len(self.T):
            try:
                from embreex.mesh_construction import TriangleMesh
                from embreex.rtcore_scene import EmbreeScene

                from tools.places.placing.geom import device
                self.scene = EmbreeScene(device())
                TriangleMesh(self.scene, self.T)
            except ImportError:
                self.scene = None

    def dist(self, O, D) -> np.ndarray:
        """How far each ray goes before a face; infinity when it meets none."""
        O = np.ascontiguousarray(np.asarray(O, "f").reshape(-1, 3))
        D = np.asarray(D, "f")
        D = np.ascontiguousarray(np.tile(D, (len(O), 1)) if D.ndim == 1 else D)
        if not len(O) or not len(self.T):
            return np.full(len(O), np.inf)
        if self.scene is not None:
            h = self.scene.run(O, D, output=1)
            return np.where(h["geomID"] >= 0, h["tfar"], np.inf).astype(float)
        out = np.full(len(O), np.inf)
        a, e1, e2 = self.T[:, 0].astype(float), (self.T[:, 1] - self.T[:, 0]).astype(float), (self.T[:, 2] - self.T[:, 0]).astype(float)
        for i, (o, d) in enumerate(zip(O.astype(float), D.astype(float))):
            h = np.cross(d, e2)
            det = (e1 * h).sum(1)
            ok = np.abs(det) > 1e-12
            inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
            s = o - a
            u = (s * h).sum(1) * inv
            q = np.cross(s, e1)
            v = (q @ d) * inv
            t = (q * e2).sum(1) * inv
            hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
            if hit.any():
                out[i] = t[hit].min()
        return out


def _grid_in(p, step: float) -> np.ndarray:
    """Points inside a polygon on a grid of `step`, its own inner point always among them."""
    import shapely
    x0, y0, x1, y1 = p.bounds
    n = max(int((x1 - x0) / step), 1), max(int((y1 - y0) / step), 1)
    if n[0] * n[1] > 4000:
        step = math.sqrt((x1 - x0) * (y1 - y0) / 4000)
    xs = np.arange(x0 + step / 2, x1, step)
    ys = np.arange(y0 + step / 2, y1, step)
    G = np.array([[x, y] for x in xs for y in ys]).reshape(-1, 2)
    keep = shapely.contains_xy(p, G[:, 0], G[:, 1]) if len(G) else np.zeros(0, bool)
    r = p.representative_point()
    return np.r_[G[keep], [[r.x, r.y]]]


def _open_sides(rays: Rays, pts: np.ndarray, z: float, lo, hi) -> dict[str, float]:
    """For each side, the share of the points whose way out that side, at height z, is clear of the mesh to past
    the model's own reach."""
    out = {}
    O = np.c_[pts, np.full(len(pts), z)]
    for side, (dx, dy) in SIDES.items():
        d = rays.dist(O, [dx, dy, 0.0])
        edge = (hi[0] - pts[:, 0]) if dx > 0 else (pts[:, 0] - lo[0]) if dx < 0 else (hi[1] - pts[:, 1]) if dy > 0 else (pts[:, 1] - lo[1])
        out[side] = round(float((d >= edge + 0.01).mean()), 2) if len(pts) else 0.0
    return out


# ---------- one model ----------
def feet_of(T: np.ndarray) -> tuple[list[dict], dict | None]:
    from shapely.geometry import MultiPolygon
    z0 = float(T[:, :, 2].min())
    low = _clip(T, 2, z0 - 1.0, z0 + BAND)
    g = _joined(low, fill=False)
    parts = _parts(g)
    ring = len(parts) == 1 and parts[0].interiors and \
        sum(_poly_area(r) for r in parts[0].interiors) >= 0.5 * _poly_area(parts[0].exterior) and \
        max(parts[0].bounds[2] - parts[0].bounds[0], parts[0].bounds[3] - parts[0].bounds[1]) >= 0.15
    if not ring:
        parts = _parts(_joined(low, fill=True))
    parts = [p for p in parts if p.area >= 1e-5] or parts
    if not parts:
        return [], None
    feet = []
    for p in sorted(parts, key=lambda p: (round(p.centroid.x, 3), round(p.centroid.y, 3))):
        c = p.centroid
        feet.append({"at": [round(c.x, 4), round(c.y, 4), round(z0, 4)], "patch": _rings(p, 0.001)[0],
                     "area": round(float(p.area), 5)})
    hull = MultiPolygon(parts).convex_hull
    kind = "rim" if ring else "slab" if len(parts) == 1 else "feet"
    bed = {"z": round(z0, 4), "kind": kind,
           "outline": _rings(hull) if hull.geom_type == "Polygon" else [feet[0]["patch"]]}
    return feet, bed


def _poly_area(ring) -> float:
    from shapely.geometry import Polygon
    return Polygon(ring).area


def tops_of(T: np.ndarray, rays: Rays, lo, hi, marks: list[dict]) -> list[dict]:
    from shapely.geometry import Point
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(n, axis=1)
    up = (ln > 1e-12) & (n[:, 2] > LEVEL * np.maximum(ln, 1e-12))
    idx = np.nonzero(up)[0]
    if not len(idx):
        return []
    zc = T[idx, :, 2].mean(1)
    area = ln[idx] / 2
    groups = _surfaces(T[idx], zc)
    out = []
    for sel in groups:
        if area[sel].sum() < TOP_MIN:
            continue
        own = idx[sel]
        zs = float(np.average(zc[sel], weights=area[sel]))
        ztop = float(T[own, :, 2].max())
        g = _joined([t for t in T[own]], grow=0.001)
        others = np.ones(len(T), bool)
        others[own] = False
        obst = _clip(T[others], 2, ztop + 0.008, ztop + 0.06)
        if obst:
            g = g.difference(_joined(obst, grown=True))
        for p in _parts(g):
            if p.area < TOP_MIN or p.buffer(-TOP_WIDE / 2).is_empty:
                continue
            pts = _grid_in(p, 0.03)
            d = rays.dist(np.c_[pts, np.full(len(pts), ztop + 0.012)], [0.0, 0.0, 1.0])
            near = np.sort(d[np.isfinite(d)])
            # the least clear height over it (its 5th percentile: one stray face is no ceiling); open above: None
            head = round(float(near[int(0.05 * len(d))]) + 0.012, 3) if len(near) > 0.05 * len(d) else None
            if head is not None and head < HEAD_MIN:
                continue
            opened = _open_sides(rays, pts, ztop + min(0.05, (head or 1.0) / 2), lo, hi)
            if head is not None and max(opened.values()) < 0.3:
                continue        # shut in on every side and above (a chest's inside under its lid): no hand reaches it
            lip = _lip(p, rays, ztop)
            user = next((m["use"] for m in marks if m["use"] in ("sit", "sleep") and abs(m["at"][2] - zs) <= 0.25
                         and p.buffer(0.1).contains(Point(m["at"][:2]))), None)
            kind = "floor of a vessel" if lip >= 0.04 else "seat" if user == "sit" else "top" if head is None else "board"
            row = {"z": round(zs, 4), "outline": _rings(p), "area": round(float(p.area), 4), "head": head,
                   "lip": lip, "kind": kind, "open": opened}
            if user:
                row["user"] = user
            out.append(row)
    out.sort(key=lambda t: (t["z"], -t["area"]))
    for i, t in enumerate(out):
        t["id"] = f"t{i}"
    return out


def _surfaces(U: np.ndarray, zc: np.ndarray) -> list[np.ndarray]:
    """The level faces grouped into surfaces: faces that share a corner are one surface (a top that rises a little
    to its middle is one top, never cut at a height), and surfaces within 5 mm of one height are one (a board drawn
    in two parts). A joined run that climbs more than 10 cm (a spiral of steps) is cut into TOP_BAND heights."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(U)
    _, vid = np.unique(np.round(U.reshape(-1, 3), 3), axis=0, return_inverse=True)
    vid = np.asarray(vid).reshape(-1)
    tri = np.repeat(np.arange(n), 3)
    B = coo_matrix((np.ones(len(vid), np.int8), (tri, vid)), shape=(n, int(vid.max()) + 1)).tocsr()
    _, lab = connected_components(B @ B.T, directed=False)
    comps = []
    for c in np.unique(lab):
        sel = np.nonzero(lab == c)[0]
        z = zc[sel]
        if z.max() - z.min() <= 0.10:
            comps.append(sel)
            continue
        o = sel[np.argsort(z, kind="stable")]
        start = 0
        for k in range(1, len(o) + 1):
            if k == len(o) or zc[o[k]] > zc[o[start]] + TOP_BAND:
                comps.append(o[start:k])
                start = k
    comps.sort(key=lambda sel: float(zc[sel].mean()))
    out = []
    for sel in comps:
        if out and abs(float(zc[sel].mean()) - float(zc[out[-1]].mean())) <= 0.005:
            out[-1] = np.concatenate([out[-1], sel])
        else:
            out.append(sel)
    return out


def _lip(p, rays: Rays, z: float) -> float:
    """The height to which the mesh closes a surface's edge all round: at each level, rays from just inside the
    outline outward; a rim where seven in ten meet a face within 5 cm."""
    ring = p.exterior
    n = int(min(max(ring.length / 0.02, 12), 240))
    inner = p.buffer(-0.01)
    if inner.is_empty:
        return 0.0
    O, D = [], []
    for k in range(n):
        q = ring.interpolate(k / n, normalized=True)
        from shapely.ops import nearest_points
        s = nearest_points(inner, q)[0]
        d = np.array([q.x - s.x, q.y - s.y])
        if np.linalg.norm(d) < 1e-6:
            continue
        O.append([s.x, s.y])
        D.append([*(d / np.linalg.norm(d)), 0.0])
    if len(O) < 6:
        return 0.0
    O, D = np.array(O), np.array(D)
    lip = 0.0
    for level in LIP_LEVELS:
        d = rays.dist(np.c_[O, np.full(len(O), z + level)], D)
        if (d <= 0.06).mean() < 0.7:
            break
        lip = level
    return lip


def _closed(rays: Rays, lo, hi) -> dict[str, float]:
    """For each side, the share of a grid of rays shot in at it that meet the mesh within 2 cm and an eighth of its
    depth of that side's plane: a cupboard's back is closed (set in a little under its crown), its front is not."""
    out = {}
    zs = np.linspace(lo[2] + 0.15 * (hi[2] - lo[2]), hi[2] - 0.15 * (hi[2] - lo[2]), 6)
    for side, (dx, dy) in SIDES.items():
        ax = 0 if dx else 1
        us = np.linspace(lo[1 - ax] + 0.15 * (hi[1 - ax] - lo[1 - ax]), hi[1 - ax] - 0.15 * (hi[1 - ax] - lo[1 - ax]), 6)
        plane = (hi[ax] if (dx + dy) > 0 else lo[ax]) + 0.05 * (dx + dy)
        O = np.array([[plane, u, z] if ax == 0 else [u, plane, z] for u in us for z in zs])
        d = rays.dist(O, [-dx, -dy, 0.0])
        out[side] = round(float((d <= 0.07 + 0.12 * float(hi[ax] - lo[ax])).mean()), 2)
    return out


def sides_of(marks: list[dict], closed: dict[str, float], wall: dict | None, tops: list[dict]) -> dict:
    out = {}
    sit = [m for m in marks if m["use"] == "sit"]
    ways = set()
    for m in sit:
        h = math.radians(m["heading"])
        f = (math.sin(h), math.cos(h))          # the heading's way in the model's frame (use_space.SIDES, front)
        best = max(SIDES, key=lambda s: SIDES[s][0] * f[0] + SIDES[s][1] * f[1])
        if SIDES[best][0] * f[0] + SIDES[best][1] * f[1] >= math.cos(math.radians(20)):
            ways.add(best)
        else:
            ways.add(None)
    if len(ways) == 1 and None not in ways:
        s = ways.pop()
        out["front"] = {"side": s, "conf": 0.9, "from": "marker"}
        out["back"] = {"side": OPPOSITE[s], "conf": 0.9, "from": "marker"}
        return out
    if sit:
        return out          # seats facing several ways (a round bench): no one front
    if wall:
        out["back"] = {"side": wall["side"], "conf": wall["conf"], "from": "mesh"}
        out["front"] = {"side": OPPOSITE[wall["side"]], "conf": wall["conf"], "from": "mesh"}
        return out
    # the one side its boards are open to, the opposite closed and flat
    boards = [t for t in tops if t["kind"] == "board"]
    cand = [s for s in SIDES if closed[s] >= 0.8 and closed[OPPOSITE[s]] <= 0.5]
    if len(cand) == 1 and (not boards or all(t["open"].get(OPPOSITE[cand[0]], 0) >= 0.5 for t in boards)):
        conf = round(0.4 + 0.3 * (closed[cand[0]] - closed[OPPOSITE[cand[0]]]) + (0.1 if boards else 0.0), 2)
        out["back"] = {"side": cand[0], "conf": conf, "from": "mesh"}
        out["front"] = {"side": OPPOSITE[cand[0]], "conf": conf, "from": "mesh"}
    return out


def wall_of(T: np.ndarray, lo, hi) -> dict | None:
    """The side the model's origin lies on (settle.on_wall's test of the bounds, here the real triangles'), with the
    patches of the mesh within 1.5 cm of that plane, as polygons in the plane: [along, z]."""
    from tools.places.settle import BACK
    cand = []
    for k in (0, 1):
        depth = float(hi[k] - lo[k])
        if depth <= 0:
            continue
        if abs(lo[k]) <= BACK * depth and hi[k] > 0:
            cand.append((depth, "-x" if k == 0 else "-y", k, float(lo[k]), 1))
        if abs(hi[k]) <= BACK * depth and lo[k] < 0:
            cand.append((depth, "+x" if k == 0 else "+y", k, float(hi[k]), -1))
    if not cand:
        return None
    depth, side, k, plane, sgn = min(cand)
    other = float(hi[1 - k] - lo[1 - k])
    near = _clip(T, k, plane - 0.015, plane + 0.015)
    g = _joined(near, axes=(1 - k, 2), fill=True)
    patches = [_rings(p) for p in _parts(g) if p.area >= 1e-4]
    if not patches:
        return None
    conf = 0.5 if len(cand) == 1 and depth <= 0.6 * max(other, float(hi[2] - lo[2])) else 0.3
    return {"side": side, "plane": round(plane, 4), "patches": patches, "conf": conf, "from": "mesh"}


def hang_of(T: np.ndarray, lo, hi) -> list[dict]:
    """Where it would be held from above: the middle of what lies within 1.5 cm of its highest point; a `chain`
    where its top sixth is a thin run (under a sixth of its width)."""
    V = T.reshape(-1, 3)
    top = V[V[:, 2] >= hi[2] - 0.015]
    c = top.mean(0)
    upper = V[V[:, 2] >= hi[2] - (hi[2] - lo[2]) / 6]
    thin = float(max(upper[:, :2].max(0) - upper[:, :2].min(0))) < max(float(max(hi[:2] - lo[:2])) / 6, 1e-6)
    return [{"at": [round(float(c[0]), 4), round(float(c[1]), 4), round(float(hi[2]), 4)],
             "kind": "chain" if thin and hi[2] - lo[2] > 0.2 else "top"}]


def rests_of(T: np.ndarray, lo, hi) -> list[dict]:
    """The ways it lies: upright first, then each other side on which its hull's centre stands over the hull of
    what touches the ground that way, with the margin and the angle it must be tipped through to fall."""
    from scipy.spatial import ConvexHull, QhullError
    from shapely.geometry import MultiPoint, Point
    V = np.unique(np.round(T.reshape(-1, 3), 4), axis=0)
    com = (lo + hi) / 2
    try:
        H = ConvexHull(V)
        P = V[H.simplices]
        c0 = V[H.vertices].mean(0)
        vol = np.abs(np.einsum("ij,ij->i", P[:, 0] - c0, np.cross(P[:, 1] - c0, P[:, 2] - c0))) / 6
        if vol.sum() > 1e-12:
            com = ((P.sum(1) + c0) / 4 * vol[:, None]).sum(0) / vol.sum()
    except (QhullError, ValueError):
        pass
    out = []
    for side, (name, turn) in REST_TURNS.items():
        ax = "xyz".index(side[1])
        sgn = 1.0 if side[0] == "+" else -1.0
        ext = float(hi[ax] if sgn > 0 else lo[ax])
        touch = V[np.abs(V[:, ax] - ext) <= 0.01]
        others = [k for k in range(3) if k != ax]
        hull = MultiPoint(touch[:, others]).convex_hull
        height = abs(float(com[ax]) - ext)
        if hull.geom_type != "Polygon" or hull.area < 1e-5:
            margin = -1.0
        else:
            q = Point(com[others])
            margin = hull.exterior.distance(q) * (1 if hull.contains(q) else -1)
        tip = math.degrees(math.atan2(margin, max(height, 1e-6))) if margin > 0 else 0.0
        R = rotation(turn)
        bed = float((np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ R.T)[:, 2].min())
        row = {"name": name, "side": side, "turn": list(turn), "bed_z": round(bed, 4), "margin": round(float(margin), 3),
               "tip": round(tip, 1), "conf": round(min(tip / 30.0, 1.0), 2), "from": "mesh"}
        if side == "-z" or tip >= 10.0:
            out.append(row)
    return out


def marks_of(raw: list[tuple], lo, hi) -> list[dict]:
    """The mesh's furniture markers in metres, each with its entry spots as use_space.entries stands a person."""
    from tools.places import use_space as us
    out = []
    for (x, y, z, h, kind, e) in raw:
        c, sn = math.cos(h), math.sin(h)
        ents = []
        for bit, (ax, ay) in us.SIDES.items():
            if not e & bit:
                continue
            wx, wy = ax * c + ay * sn, -ax * sn + ay * c
            if abs(wx) >= abs(wy):
                edge = hi[0] if wx > 0 else lo[0]
                spot = [edge + math.copysign((2 + us.STAND / 2) / UNITS, wx), y / UNITS]
                half = [us.STAND / 2 / UNITS, us.WIDE / UNITS]
            else:
                edge = hi[1] if wy > 0 else lo[1]
                spot = [x / UNITS, edge + math.copysign((2 + us.STAND / 2) / UNITS, wy)]
                half = [us.WIDE / UNITS, us.STAND / 2 / UNITS]
            ents.append({"way": {1: "front", 2: "behind", 4: "right", 8: "left"}[bit],
                         "out": [round(wx, 4), round(wy, 4)], "spot": [round(v, 4) for v in spot],
                         "half": [round(v, 4) for v in half],
                         "z": [round(lo[2] + us.KNEE / UNITS, 4), round(lo[2] + us.HEAD / UNITS, 4)]})
        out.append({"at": [round(x / UNITS, 4), round(y / UNITS, 4), round(z / UNITS, 4)],
                    "heading": round(math.degrees(h), 3), "kind": int(kind), "entry": int(e),
                    "use": USES.get(int(kind), "other"), "entries": ents})
    return out


def void_of(rays: Rays, lo, hi, tops: list[dict]) -> list[dict]:
    """Room under a top: where a ray going up from the ground first meets the mesh VOID_MIN or more up, under a top
    of the model, joined; said only where a side of it is open."""
    import shapely
    from shapely.ops import unary_union
    if hi[2] - lo[2] < VOID_MIN + 0.05 or not tops:
        return []
    step = max(0.04, math.sqrt(float((hi[0] - lo[0]) * (hi[1] - lo[1])) / 2500))
    xs = np.arange(lo[0] + step / 2, hi[0], step)
    ys = np.arange(lo[1] + step / 2, hi[1], step)
    if not len(xs) or not len(ys):
        return []
    G = np.array([[x, y] for x in xs for y in ys])
    d = rays.dist(np.c_[G, np.full(len(G), lo[2] + 0.005)], [0.0, 0.0, 1.0])
    ok = np.isfinite(d) & (d >= VOID_MIN)
    if not ok.any():
        return []
    cells = shapely.box(G[ok, 0] - step / 2, G[ok, 1] - step / 2, G[ok, 0] + step / 2, G[ok, 1] + step / 2)
    out = []
    for p in _parts(unary_union(cells).buffer(0)):
        if p.area < 0.06:
            continue
        inside = shapely.contains_xy(p, G[:, 0], G[:, 1]) & ok
        zc = float(d[inside].min())
        opened = _open_sides(rays, G[inside], lo[2] + min(zc, 0.5) / 2, lo, hi)
        if max(opened.values()) < 0.5:
            continue
        x0, y0, x1, y1 = p.intersection(shapely.box(lo[0], lo[1], hi[0], hi[1])).bounds
        out.append({"lo": [round(x0, 3), round(y0, 3), round(float(lo[2]), 3)],
                    "hi": [round(x1, 3), round(y1, 3), round(float(lo[2]) + zc, 3)],
                    "outline": _rings(p, 0.01), "open": opened, "what": "under the top"})
    return out


def measure(render: np.ndarray, collision: np.ndarray | None = None, markers: list[tuple] = (), model: str = "",
            key: str = "") -> dict:
    """A model's record from its drawn triangles (metres, its own frame), its solid triangles and its markers
    (use_space's rows, game units)."""
    T = np.asarray(render, float).reshape(-1, 3, 3)
    T = T[np.isfinite(T).all(axis=(1, 2))]
    if not len(T):
        raise ValueError("no triangles")
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    rays = Rays(T)
    marks = marks_of(list(markers), lo, hi)
    feet, bed = feet_of(T)
    tops = tops_of(T, rays, lo, hi, marks)
    wall = wall_of(T, lo, hi)
    rec = {"key": key, "model": model, "version": ASSETS_VERSION,
           "lo": [round(float(v), 4) for v in lo], "hi": [round(float(v), 4) for v in hi],
           "tris": int(len(T)),
           "collision": "none" if collision is None else "own",
           "feet": feet, "bed": bed, "tops": tops,
           "closed": _closed(rays, lo, hi),
           "hang": hang_of(T, lo, hi), "rests": rests_of(T, lo, hi), "markers": marks,
           "void": void_of(rays, lo, hi, tops)}
    rec["sides"] = sides_of(marks, rec["closed"], wall, tops)
    if wall:
        rec["wall"] = wall
    if bed is None:
        del rec["bed"]
    return rec


# ---------- the library on disk ----------
def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def source(model: str) -> tuple[str | None, str | None]:
    """The model's content key (shape.py's), or why it cannot be read."""
    from tools.places import shape
    return shape._glb_key(model.lower())


_MADE: dict = {}
_KNOWN: dict = {}      # model -> {key, why, from}: what the last build read, trusted while `from` stands


def made_from(model: str):
    """What the model's converted key is made from now (its source file's identity and the converter's version:
    shape._made_from), read without the model's bytes; None when it cannot be said."""
    m = model.lower()
    if m not in _MADE:
        from tools.places import shape
        try:
            _MADE[m] = shape._made_from(m)
        except Exception:  # noqa: BLE001
            _MADE[m] = None
    return _MADE[m]


def key_now(model: str, was_from=None, was_key: str | None = None) -> str | None:
    """The model's key now: the known one while what it was made from stands (3 ms), else looked up again."""
    made = made_from(model)
    if made is not None and was_from is not None and json.loads(json.dumps(made)) == was_from:
        return was_key
    return source(model)[0]


def build_model(model: str) -> dict:
    """One model's record written (whole or not at all); returns {model, key, why, from, seconds, made}."""
    t0 = time.time()
    model = model.lower()
    made = made_from(model)
    known = _KNOWN.get(model)
    if known and made is not None and known.get("from") == json.loads(json.dumps(made)):
        key, why = known.get("key"), known.get("why")     # its source stands as it was read: no model is opened
    else:
        key, why = source(model)
    if not key:
        return {"model": model, "key": None, "why": why or "unreadable", "from": made, "seconds": time.time() - t0,
                "made": False}
    d = root() / "models"
    if (d / f"{key}.json").exists():
        return {"model": model, "key": key, "why": None, "from": made, "seconds": time.time() - t0, "made": False}
    from tools.places import use_space
    from tools.places.look import outline
    try:
        t = outline.model_tris(model)
        if t is None or not len(t):
            return {"model": model, "key": None, "why": "the converted model has no triangles", "from": made,
                    "seconds": time.time() - t0, "made": False}
        render = np.asarray(t, float) / UNITS
        state = "none"
        col = None
        try:
            from tools.places.seat import _collision_tris
            c = _collision_tris(model)
            if c is not None and len(c):
                col, state = np.asarray(c, float) / UNITS, "own"
        except Exception as e:  # noqa: BLE001 - an unreadable collision is said in the record, the drawn mesh still read
            state = f"unreadable: {type(e).__name__}"[:60]
        rec = measure(render, col, use_space.markers(model), model, key)
        rec["collision"] = state if state != "own" else "own"
    except Exception as e:  # noqa: BLE001 - one model that cannot be measured is said, never stops the rest
        return {"model": model, "key": None, "why": f"{type(e).__name__}: {e}"[:200], "from": made,
                "seconds": time.time() - t0, "made": False}
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / f".{key}.{os.getpid()}.tmp.npz"
    arrays = {"render": render.astype(np.float32)}
    if col is not None:
        arrays["collision"] = col.astype(np.float32)
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, d / f"{key}.npz")
    rec["seconds"] = round(time.time() - t0, 2)
    _write(d / f"{key}.json", json.dumps(rec, separators=(",", ":")))     # the record last: it is the mark of done
    return {"model": model, "key": key, "why": None, "from": made, "seconds": time.time() - t0, "made": True}


BIG = (8.0, 7.0)     # a record whose own bounds run past this in plan or height (m) is no furnishing
EFFECT = re.compile(r"^(effects|fxs?|magic)/|/fx", re.I)
MARKER = re.compile(r"(^|/)markers?/|marker[^/]*\.nif$|^marker", re.I)


def exclusion(r: dict) -> str | None:
    """Why a base we hold is not offered to a layout, or None: pieces.is_candidate is the list (what a room holds),
    said here by its cause."""
    from tools.places import classify, pieces
    model = (r.get("model") or "").replace("\\", "/").lower()
    edid = r.get("edid") or ""
    if r.get("kind") == "marker" or r.get("type") == "IDLM":
        return "editor marker only"
    if not r.get("has_model") or not model:
        return "no model"
    if pieces.is_candidate(r):
        if edid.startswith("ArgoniaKit"):
            return "not a thing a room holds: a part of a kit-built place (the kit builds and places its own)"
        lo, hi = r.get("bounds") or ([0, 0, 0], [0, 0, 0])
        size = [(float(hi[i]) - float(lo[i])) / UNITS for i in range(3)]
        if max(size[0], size[1]) > BIG[0] or size[2] > BIG[1]:
            return (f"not a thing a room holds: its record's reach is {size[0]:.0f} by {size[1]:.0f} by "
                    f"{size[2]:.0f} m (a building, a dungeon's run or a heap)")
        return None
    if MARKER.search(model) or re.search(r"marker$|xmarker|trigger|collision", edid, re.I):
        return "editor marker only"
    if classify.effect(r) or EFFECT.search(model) or re.search(r"^fx|ambfx|mist|fog", edid, re.I):
        return "effect"
    if r.get("type") not in pieces.TYPES:
        return f"not a thing a room holds: a {r.get('type')} record ({r.get('kind')})"
    if r.get("kind") in pieces.EXCLUDE_KIND:
        return f"not a thing a room holds: {r.get('kind')}"
    hit = pieces.EXCLUDE_PATH.search(model)
    if hit:
        return f"not a thing a room holds: {r.get('kind')} under {hit.group(0).strip('/')}/"
    return f"not a thing a room holds: {r.get('kind')} by its editor id"


def _record_hash(r: dict) -> str:
    keep = {k: r.get(k) for k in ("key", "edid", "type", "name", "model", "bounds", "plugin", "keywords", "nordic",
                                  "kind", "alt_tex", "furniture")}
    return hashlib.sha1(json.dumps(keep, sort_keys=True, default=str).encode()).hexdigest()[:16]


def _base_row(r: dict, key: str, rec: dict, seen: int) -> dict:
    from tools.places import classify, pieces, settle
    p = {"edid": r.get("edid"), "model": r.get("model"), "name": r.get("name"), "kind": r.get("kind"),
         "lo": [v * UNITS for v in rec["lo"]], "hi": [v * UNITS for v in rec["hi"]]}
    return {"base": r["key"], "edid": r.get("edid"), "plugin": r.get("plugin"), "record": _record_hash(r),
            "model": (r.get("model") or "").lower(), "key": key, "kind": KINDS.get(r.get("kind"), r.get("kind")),
            "scale": 1.0, "use": [pieces.use_of(pieces.words_of(r))], "wall_made": bool(settle.on_wall(p)),
            "hangs": bool(classify.hanging(p)), "seen": int(seen), "nordic": bool(r.get("nordic")), "held": True}


def _work(model: str) -> dict:
    try:
        return build_model(model)
    except Exception as e:  # noqa: BLE001
        return {"model": model, "key": None, "why": f"{type(e).__name__}: {e}"[:200], "from": None, "seconds": 0.0,
                "made": False}


def build(bases: list[str] | None = None, workers: int = 2, limit: int | None = None, say=None) -> dict:
    """Every base we hold given its row or its exclusion, and every model of an offered base its record: only what
    is missing or stale is measured. `bases` narrows the models measured (the rows are always written whole: they
    are seconds). Returns the summary."""
    from tools.places.draft_bundle import catalogue
    t0 = time.time()
    cat = catalogue()
    excluded, offered = [], []
    for k in sorted(cat):
        r = cat[k]
        why = exclusion(r)
        if why:
            excluded.append({"base": k, "edid": r.get("edid"), "model": r.get("model"), "reason": why})
        else:
            offered.append(r)
    over = overrides()
    for r in list(offered):
        o = over.get(r["key"]) or {}
        if o.get("exclude"):
            offered.remove(r)
            excluded.append({"base": r["key"], "edid": r.get("edid"), "model": r.get("model"),
                             "reason": f"override: {o['exclude']}"})
    want = sorted({(r.get("model") or "").lower() for r in offered if bases is None or r["key"] in set(bases)})
    idx_f = root() / "index.json"
    index = json.loads(idx_f.read_text()) if idx_f.exists() else {}
    unread = dict(index.get("unread") or {})
    keys = dict(index.get("keys") or {})
    froms = dict(index.get("from") or {})
    _KNOWN.clear()
    _KNOWN.update({m: {"key": keys.get(m), "why": unread.get(m), "from": f} for m, f in froms.items()
                   if f is not None and (m in keys or m in unread)})
    todo = want[:limit] if limit else want
    made = 0
    log = (root() / "timing.jsonl")
    log.parent.mkdir(parents=True, exist_ok=True)

    def take(got: dict, n: int) -> None:
        nonlocal made
        if got["key"]:
            keys[got["model"]] = got["key"]
            unread.pop(got["model"], None)
        else:
            unread[got["model"]] = got["why"]
            keys.pop(got["model"], None)
        froms[got["model"]] = got.get("from")
        if got["made"]:
            made += 1
            with log.open("a") as fh:
                fh.write(json.dumps({"model": got["model"], "seconds": round(got["seconds"], 2)}) + "\n")
        if n % 200 == 0:
            _write(idx_f, json.dumps({"keys": keys, "unread": unread, "from": froms}))
            if say:
                say(f"assets: {n} of {len(todo)} models, {made} measured, {time.time() - t0:.0f} s")
    if workers > 1 and len(todo) > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(workers, maxtasksperchild=200) as pool:
            for n, got in enumerate(pool.imap_unordered(_work, todo, chunksize=4), 1):
                take(got, n)
    else:
        for n, m in enumerate(todo, 1):
            take(_work(m), n)
    _write(idx_f, json.dumps({"keys": keys, "unread": unread, "from": froms}))
    seen = usage_seen()
    rows, waiting = [], 0
    for r in offered:
        m = (r.get("model") or "").lower()
        if m in unread:
            excluded.append({"base": r["key"], "edid": r.get("edid"), "model": r.get("model"),
                             "reason": f"model unreadable: {unread[m]}"})
            continue
        key = keys.get(m)
        f = root() / "models" / f"{key}.json" if key else None
        if not f or not f.exists():
            waiting += 1          # not reached yet (a narrowed or limited run): neither offered nor excluded
            continue
        rows.append(_base_row(r, key, _read_json(f), seen.get(r["key"], 0)))
    excluded.sort(key=lambda e: e["base"])
    _write(root() / "bases.jsonl", "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    _write(root() / "excluded.jsonl", "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in excluded))
    reasons: dict[str, int] = {}
    for e in excluded:
        k = e["reason"].split(":")[0] if e["reason"].startswith(("model unreadable", "override")) else \
            e["reason"].split(" is ")[0] if "record's reach" in e["reason"] else e["reason"]
        reasons[k] = reasons.get(k, 0) + 1
    summary = {"version": ASSETS_VERSION, "held": len(cat), "models": len({r["key"] for r in rows}),
               "bases": len(rows), "excluded": dict(sorted(reasons.items(), key=lambda kv: -kv[1])),
               "excluded_total": len(excluded), "waiting": waiting, "unread": sorted(unread),
               "measured_this_run": made, "seconds": round(time.time() - t0, 1)}
    _write(root() / "summary.json", json.dumps(summary, indent=1))
    _LOADED.clear()
    return summary


# ---------- reading ----------
_LOADED: dict = {}


def _read_json(f: Path) -> dict:
    return json.loads(f.read_text())


def overrides() -> dict:
    try:
        return json.loads(OVERRIDES.read_text())
    except (OSError, ValueError):
        return {}


def usage_file() -> Path:
    """The makers' usage the assemblies build writes: per base, how often seen, backed to a wall on which side,
    laid which way."""
    return Path(os.environ.get("PLACING_CACHE") or Path.home() / ".argonia/cache/placing") / "usage.json"


def usage() -> dict:
    if "usage" not in _LOADED:
        try:
            _LOADED["usage"] = json.loads(usage_file().read_text())
        except (OSError, ValueError):
            _LOADED["usage"] = {}
    return _LOADED["usage"]


def usage_seen() -> dict[str, int]:
    return {b: int(u.get("seen") or 0) for b, u in usage().items()}


@dataclass(frozen=True)
class ModelRecord:
    key: str
    model: str
    lo: tuple
    hi: tuple
    collision_state: str
    feet: tuple
    bed: dict | None
    tops: tuple
    sides: dict
    wall: dict | None
    hang: tuple
    rests: tuple
    markers: tuple
    void: tuple
    closed: dict
    data: dict = field(repr=False, compare=False, default_factory=dict)

    def render(self) -> np.ndarray:
        return _arrays(self.key)[0]

    def collision(self) -> np.ndarray | None:
        return _arrays(self.key)[1]


@dataclass(frozen=True)
class Asset:
    base: str
    edid: str | None
    plugin: str | None
    record: str
    model: str
    key: str
    kind: str
    scale: float
    use: tuple
    wall_made: bool
    hangs: bool
    seen: int
    nordic: bool
    held: bool
    sides: dict
    rests: tuple
    moves: tuple
    rec: ModelRecord = field(repr=False, compare=False, default=None)


def _arrays(key: str):
    got = _LOADED.setdefault("arrays", {}).get(key)
    if got is None:
        with np.load(root() / "models" / f"{key}.npz") as z:
            got = (z["render"].astype(float), z["collision"].astype(float) if "collision" in z.files else None)
        if len(_LOADED["arrays"]) > 400:
            _LOADED["arrays"].clear()
        _LOADED["arrays"][key] = got
    return got


def record_of(d: dict) -> ModelRecord:
    return ModelRecord(key=d.get("key", ""), model=d.get("model", ""), lo=tuple(d["lo"]), hi=tuple(d["hi"]),
                       collision_state=d.get("collision", "none"), feet=tuple(d.get("feet") or ()), bed=d.get("bed"),
                       tops=tuple(d.get("tops") or ()), sides=d.get("sides") or {}, wall=d.get("wall"),
                       hang=tuple(d.get("hang") or ()), rests=tuple(d.get("rests") or ()),
                       markers=tuple(d.get("markers") or ()), void=tuple(d.get("void") or ()),
                       closed=d.get("closed") or {}, data=d)


def model(key_or_path: str) -> ModelRecord:
    """One model's record, read once a run: by its key or by its path."""
    k = str(key_or_path)
    recs = _LOADED.setdefault("models", {})
    if k not in recs:
        k = _index().get("keys", {}).get(k.lower().replace("\\", "/")) or k
    if k not in recs:
        f = root() / "models" / f"{k}.json"
        if not f.exists():
            raise KeyError(f"no asset record for {key_or_path}")
        d = _read_json(f)
        o = overrides().get(d.get("model")) or {}
        for name, v in o.items():
            d[name] = {**v, "from": "override"} if isinstance(v, dict) else v
        recs[k] = record_of(d)
    return recs[k]


def _index() -> dict:
    if "index" not in _LOADED:
        f = root() / "index.json"
        _LOADED["index"] = _read_json(f) if f.exists() else {}
    return _LOADED["index"]


def _rows() -> dict:
    if "rows" not in _LOADED:
        f = root() / "bases.jsonl"
        _LOADED["rows"] = {r["base"]: r for r in map(json.loads, f.read_text().splitlines())} if f.exists() else {}
        g = root() / "excluded.jsonl"
        _LOADED["excluded"] = {r["base"]: r["reason"] for r in map(json.loads, g.read_text().splitlines())} if g.exists() else {}
    return _LOADED["rows"]


def moves_of(row: dict, rec: ModelRecord) -> tuple:
    """What of it moves when used, as use_space judges it: a chest's lid swings up through the chest's own lesser
    width over its top (container_faults), a door's leaf through its own width about its hinge, the model's origin
    (_swings_over). Read from the record's kind and words, so said with low confidence."""
    from tools.places import use_space as us
    lo, hi = rec.lo, rec.hi
    words = f"{row.get('edid') or ''} {row.get('model') or ''}"
    if row.get("kind") == "container" and re.search(us.LID_WORDS, words, re.I):
        i = 4 / UNITS
        ring = [[lo[0] + i, lo[1] + i], [hi[0] - i, lo[1] + i], [hi[0] - i, hi[1] - i], [lo[0] + i, hi[1] - i]]
        lift = min(hi[0] - lo[0], hi[1] - lo[1])
        return ({"kind": "lid", "sweep": [ring], "z": [round(hi[2] + 2 / UNITS, 4), round(hi[2] + lift, 4)],
                 "conf": 0.5, "from": "record"},)
    if row.get("kind") == "door":
        w = max(hi[0] - lo[0], hi[1] - lo[1])
        ring = [[round(w * math.cos(a), 4), round(w * math.sin(a), 4)] for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
        return ({"kind": "door", "sweep": [ring], "z": [round(lo[2], 4), round(hi[2], 4)], "conf": 0.4, "from": "record"},)
    return ()


def asset(base: str) -> Asset | None:
    """The base's row with its model's record; None when it is excluded (why_excluded says why) or not held."""
    row = _rows().get(base)
    if row is None:
        return None
    got = _LOADED.setdefault("assets", {}).get(base)
    if got is None:
        rec = model(row["key"])
        u = usage().get(base) or {}
        sides = dict(rec.sides)
        o = overrides().get(base) or {}
        if not sides.get("back") and u.get("back"):        # makers' usage, second to the markers and before nothing
            b = u["back"]
            sides["back"] = {"side": b["side"], "conf": b["conf"], "from": f"makers {b['n']}"}
            sides["front"] = {"side": OPPOSITE[b["side"]], "conf": b["conf"], "from": f"makers {b['n']}"}
        elif sides.get("back", {}).get("from") == "mesh" and u.get("back") and u["back"]["conf"] > sides["back"]["conf"]:
            b = u["back"]
            sides["back"] = {"side": b["side"], "conf": b["conf"], "from": f"makers {b['n']}"}
            sides["front"] = {"side": OPPOSITE[b["side"]], "conf": b["conf"], "from": f"makers {b['n']}"}
        w = u.get("walled")
        if w and sides.get("back", {}).get("from") == "mesh" and sides["back"]["side"] == w["side"]:
            conf = round(min(0.95, max(sides["back"]["conf"], 0.5 + 0.5 * w["share"])), 2)     # makers bear the mesh out
            for name in ("back", "front"):
                sides[name] = {**sides[name], "conf": conf, "from": f"mesh, makers {w['n']}"}
        for name, v in (o.get("sides") or {}).items():
            sides[name] = {**v, "from": "override"}
        rests = tuple(rec.rests) + tuple({**r, "from": f"makers {r['n']}"} for r in u.get("rests") or ())
        got = Asset(base=base, edid=row.get("edid"), plugin=row.get("plugin"), record=row["record"], model=row["model"],
                    key=row["key"], kind=row["kind"], scale=float(row.get("scale") or 1.0), use=tuple(row.get("use") or ()),
                    wall_made=bool(o.get("wall_made", row["wall_made"])), hangs=bool(o.get("hangs", row["hangs"])),
                    seen=int(u.get("seen") or row.get("seen") or 0), nordic=bool(row.get("nordic")), held=True,
                    sides=sides, rests=rests, moves=moves_of(row, rec), rec=rec)
        _LOADED["assets"][base] = got
    return got


def why_excluded(base: str) -> str | None:
    _rows()
    return _LOADED["excluded"].get(base)


class Posed:
    """An asset (or a bare model record) stood in the world: everything it is, read from its record in its pose."""
    def __init__(self, a, at, turn=0.0, scale: float = 1.0):
        self.asset = a if isinstance(a, Asset) else None
        self.rec = a.rec if isinstance(a, Asset) else a
        self.at = np.asarray(at, float)
        self.turn = [0.0, 0.0, float(turn)] if isinstance(turn, (int, float)) else [float(v) for v in turn]
        self.scale = float(scale)
        self.R = rotation(self.turn)
        self.M = np.eye(4)
        self.M[:3, :3] = self.R * self.scale
        self.M[:3, 3] = self.at
        self.upright = abs(self.R[2, 2] - 1.0) < 1e-6

    def to_world(self, P) -> np.ndarray:
        return np.asarray(P, float) @ self.M[:3, :3].T + self.at

    def way(self, v) -> np.ndarray:
        return np.asarray(v, float) @ self.R.T

    def render(self) -> np.ndarray:
        return self.to_world(self.rec.render())

    def collision(self) -> np.ndarray | None:
        c = self.rec.collision()
        return None if c is None else self.to_world(c)

    def _ring(self, ring, z: float) -> list[list[float]]:
        return self.to_world(np.c_[np.asarray(ring, float), np.full(len(ring), z)]).tolist()

    def feet(self) -> list[dict]:
        return [{"at": self.to_world(f["at"]).tolist(), "patch": self._ring(f["patch"], f["at"][2]), "area": f["area"] * self.scale ** 2}
                for f in self.rec.feet]

    def tops(self) -> list[dict]:
        return [{**{k: t[k] for k in ("id", "kind", "open")}, "z": float(self.to_world([0, 0, t["z"]])[2]) if self.upright else None,
                 "outline": [self._ring(r, t["z"]) for r in t["outline"]], "area": t["area"] * self.scale ** 2,
                 "head": None if t["head"] is None else t["head"] * self.scale, "lip": t["lip"] * self.scale,
                 "level": self.upright} for t in self.rec.tops]

    def markers(self) -> list[dict]:
        out = []
        for m in self.rec.markers:
            h = math.radians(m["heading"])
            out.append({"at": self.to_world(m["at"]).tolist(), "front": self.way([math.sin(h), math.cos(h), 0.0]).tolist(),
                        "kind": m["kind"], "use": m["use"], "entry": m["entry"],
                        "entries": [{"way": e["way"], "out": self.way([*e["out"], 0.0]).tolist(),
                                     "spot": self.to_world([*e["spot"], self.rec.lo[2]]).tolist(),
                                     "half": [v * self.scale for v in e["half"]],
                                     "z": [float(self.to_world([0, 0, z])[2]) for z in e["z"]]} for e in m["entries"]]})
        return out

    def side(self, name: str) -> np.ndarray | None:
        """The world way a named side (`front`, `back`) looks, or None when the record has none."""
        s = ((self.asset.sides if self.asset else self.rec.sides).get(name) or {}).get("side")
        return None if s is None else self.way([*SIDES[s], 0.0])


def posed(a, at, turn=0.0, scale: float = 1.0) -> Posed:
    return Posed(a, at, turn, scale)


# ---------- proofs ----------
def prove(say=print) -> dict:
    """The library's own proofs over everything built: every held base has a row or a counted exclusion; every
    marked model's entries equal use_space's; a record's reach equals its triangles'."""
    from tools.places import shape, use_space
    from tools.places.draft_bundle import catalogue
    cat = catalogue()
    rows = _rows()
    exc = _LOADED["excluded"]
    silent = [k for k in cat if k not in rows and k not in exc]
    both = [k for k in rows if k in exc]
    out = {"held": len(cat), "rows": len(rows), "excluded": len(exc), "silent": len(silent), "both": len(both),
           "silent_sample": silent[:8]}
    marked = bad = 0
    worst = 0.0
    wrong = []
    for key in sorted({r["key"] for r in rows.values()}):
        rec = model(key)
        if not rec.markers:
            continue
        marked += 1
        raw = use_space.markers(rec.model)
        p = {"id": "x", "model": rec.model, "m": np.eye(4).tolist(), "kind": "furniture"}
        theirs = use_space.entries(p, [p])
        mine = [e for m in rec.markers if m["kind"] in (use_space.SLEEP, use_space.SIT) for e in m["entries"]]
        same = len(raw) == len(rec.markers) and [e["way"] for e in theirs] == [e["way"] for e in mine] \
            and all(abs(a[i] / UNITS - m["at"][i]) < 1e-3 for a, m in zip(raw, rec.markers) for i in range(3)) \
            and all(m["kind"] == a[4] and m["entry"] == a[5] for a, m in zip(raw, rec.markers))
        if same and mine:      # the standing spot: theirs is measured off the cloud's reach, ours off the triangles'
            P = np.asarray(shape.model(rec.model).P, float)
            clo, chi = P.min(0) / UNITS, P.max(0) / UNITS
            worst = max(worst, float(np.abs(clo - rec.lo).max()), float(np.abs(chi - rec.hi).max()))
        if not same:
            bad += 1
            wrong.append(rec.model)
    out.update(marked_models=marked, entries_differ=bad, differ_sample=wrong[:8], reach_gap_m=round(worst, 4))
    say(json.dumps(out, indent=1))
    return out


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("build", "show", "prove"):
        print(__doc__)
        return 2
    if argv[0] == "build":
        def opt(name, cast, default=None):
            return cast(argv[argv.index(name) + 1]) if name in argv else default
        s = build(opt("--bases", lambda v: v.split(",")), opt("--workers", int, 2), opt("--limit", int),
                  say=lambda m: print(m, flush=True))
        print(json.dumps({k: v for k, v in s.items() if k != "unread"} | {"unread": len(s["unread"])}, indent=1))
        return 0
    if argv[0] == "prove":
        got = prove()
        return 0 if not got["silent"] and not got["both"] and not got["entries_differ"] else 1
    a = asset(argv[1])
    if a is None:
        print(f"{argv[1]}: {why_excluded(argv[1]) or 'not a base we hold'}")
        return 1
    d = dict(a.rec.data)
    print(json.dumps({"base": a.base, "edid": a.edid, "kind": a.kind, "wall_made": a.wall_made, "hangs": a.hangs,
                      "seen": a.seen, "sides": a.sides, "moves": a.moves, "record": d}, indent=1)[:6000])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
