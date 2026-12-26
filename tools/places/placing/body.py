"""A thing's own shape, in its own frame, and the thing posed in a room.

A `Body` is what the placing modules know of a model: its drawn and solid triangles, the patches it comes down on
(feet, or one flat underside), the upward surfaces something can rest on, and its sides. It is read from the asset
library's record (CONTRACT.md) where the model has one; `Body.measure` reads the same from bare triangles for a
thing with no record (a test's box, a piece that already stands in a room).

Lengths in metres, turns in degrees counter-clockwise from above.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import fast
from .geom import Rays, normals
from .kept import kept

GRID = 0.02
CLIMB = 0.12           # a surface that rises more than this from one part to another is a slope, no top
SIDES = {"-y": (0.0, -1.0), "+x": (1.0, 0.0), "+y": (0.0, 1.0), "-x": (-1.0, 0.0)}


_KNOWN: dict = {}     # (base, tip) -> (row, Body): what this process has measured


LOW, WIDE = 0.06, 0.8      # a rug: this low, and at least this wide both ways, it is walked on and stood on


@dataclass
class Top:
    id: str
    z: float
    pts: np.ndarray        # (n, 2) the surface's cells' middles, GRID apart, in the body's frame
    area: float
    head: float            # clear height over it inside the body's own shape (inf: open above)
    lo: tuple = (0.0, 0.0)
    hi: tuple = (0.0, 0.0)


@dataclass
class Body:
    name: str
    tris: np.ndarray                       # drawn, own frame
    solid: np.ndarray | None = None        # what the game makes solid, where the model has it
    lo: np.ndarray = None
    hi: np.ndarray = None
    feet: np.ndarray = None                # (n, 2) where it bears: points over its contact patches
    foot: np.ndarray = None                # (n,) which patch each point is of
    slab: bool = True                      # one flat underside (a chest), or feet (a chair)
    bed_z: float = 0.0                     # its lowest point
    tops: list = field(default_factory=list)
    front: str | None = None               # the side a person uses it from
    back: str | None = None                # the side made to meet a wall
    markers: list = field(default_factory=list)   # [{at, heading, use, entry}] its furniture markers
    wall_made: bool = False
    hangs: bool = False
    flat: bool = False                     # no height to speak of: a rug, scattered hay
    furniture: bool = False                # it stands in a walker's way where it is put (the room's judge's test)
    soft: bool = False                     # a cloth or a heap (straw, a sack, a cobweb): it lies as what is under it
    #                                        lies and a thing may rest in it (the room's judge's word: interiors.soft)
    seat: bool = False                     # a person sits on it, looking out over its front (its own sit marker's heading)
    moving: bool = False                   # the game moves it (a body that falls): it must rest on something
    bears: object = field(default=None, repr=False)       # rays against what the game makes solid of it: what lies on it lies there
    _rays: object = field(default=None, repr=False)
    _own: dict = field(default_factory=dict, repr=False)     # what is read of its triangles once, shared by its askers' copies

    @staticmethod
    def measure(name: str, tris, solid=None, front=None, back=None) -> "Body":
        t = np.asarray(tris, float).reshape(-1, 3, 3)
        P = t.reshape(-1, 3)
        lo, hi = P.min(0), P.max(0)
        b = Body(name, t, None if solid is None else np.asarray(solid, float).reshape(-1, 3, 3), lo, hi,
                 front=front, back=back, bed_z=float(lo[2]), flat=bool(hi[2] - lo[2] < (LOW if min(hi[:2] - lo[:2]) > WIDE else 0.03)))
        b._feet()
        b._tops()
        return b

    @staticmethod
    def where_it_stands(name: str, tris) -> "Body":
        """The same of what stands in a room already, measured where it stands and once for as long as it stands there."""
        from .kept import of_shell

        def make():
            b = Body.measure(name, tris)
            b.tris = b._rays = None
            return b
        t = np.asarray(tris)
        b = of_shell("body", (name, t), ("body.py", "geom.py", "fast.py", "fast.c"), make)
        b.tris = np.asarray(t, float).reshape(-1, 3, 3)
        return b

    @staticmethod
    def of(base: str, tip=None) -> tuple:
        """(a held piece's row, its shape), read and measured once however many rooms it stands in. The shape is the
        asker's own to give a front to; its triangles and tops are shared and never written."""
        import copy

        from tools.places import layout
        key = (base, tuple(tip) if tip else None)
        if key not in _KNOWN:
            def made():
                from . import lay
                m = layout.measure(base)
                b = Body.measure(str(m.get("edid") or base), layout.shape_of(m, key[1]))
                lay.boards(b)
                b._rays = b.tris = b.bears = None         # both follow from the piece's own triangles
                return m, b
            m, b = kept("shape", base, key[1], ("body.py", "lay.py:boards", "geom.py", "fast.py", "fast.c", "../layout.py", "../look/outline.py"), made)
            b.tris = np.asarray(layout.shape_of(m, key[1]), float).reshape(-1, 3, 3)
            b.rays()
            _KNOWN[key] = (m, b)
        m, b = _KNOWN[key]
        if b.bears is None:
            from .borne import solid
            t = solid(base)
            _, R, c = layout.tipped(m, key[1])
            b.bears = Rays(np.zeros((0, 3, 3)) if t is None else ((t.reshape(-1, 3) @ np.asarray(R).T - c) / layout.UNITS).reshape(-1, 3, 3))
        return m, copy.copy(b)

    @staticmethod
    def box(name: str, w: float, d: float, h: float, **kw) -> "Body":
        from .geom import box
        return Body.measure(name, box(-w / 2, -d / 2, 0.0, w / 2, d / 2, h), **kw)

    def rays(self) -> Rays:
        if self._rays is None:
            self._rays = Rays(self.tris)
        return self._rays

    def points(self) -> np.ndarray:
        if "points" not in self._own:
            p = fast.points(self.tris, 0.04)
            self._own["points"] = p if len(p) <= 4000 else p[np.linspace(0, len(p) - 1, 4000).astype(int)]
        return self._own["points"]

    @property
    def size(self):
        return tuple(float(v) for v in self.hi - self.lo)

    def _cells(self, pts):
        return fast.cells(np.floor((pts[:, :2] - self.lo[:2]) / GRID).astype(int))

    def _feet(self):
        from scipy import ndimage
        band = min(0.02, max(0.004, (self.hi[2] - self.lo[2]) * 0.5))
        low = self.tris[self.tris[:, :, 2].min(1) <= self.lo[2] + band]
        pts = fast.points(low, GRID / 2)
        pts = pts[pts[:, 2] <= self.lo[2] + band]
        if not len(pts):
            pts = self.tris.reshape(-1, 3)[[int(np.argmin(self.tris.reshape(-1, 3)[:, 2]))]]
        c = self._cells(pts)
        shape = tuple(c.max(0) + 1)
        g = np.zeros(shape, bool)
        g[c[:, 0], c[:, 1]] = True
        lab, n = ndimage.label(g, structure=np.ones((3, 3)))
        ij = np.argwhere(g)
        self.feet = self.lo[:2] + (ij + 0.5) * GRID
        self.foot = lab[ij[:, 0], ij[:, 1]] - 1
        box_area = max(float(np.prod(self.hi[:2] - self.lo[:2])), 1e-9)
        self.slab = bool(n == 1 or len(ij) * GRID * GRID >= 0.4 * box_area)
        if self.slab:
            self.foot = np.zeros(len(ij), int)
        if len(self.feet) > 400:   # enough to judge by, spread evenly
            keep = np.linspace(0, len(self.feet) - 1, 400).astype(int)
            self.feet, self.foot = self.feet[keep], self.foot[keep]

    def _tops(self):
        from scipy import ndimage
        n = normals(self.tris)
        up = self.tris[n[:, 2] > 0.82]
        if not len(up):
            return
        pts = fast.points(up, GRID / 2)
        pts = pts[pts[:, 2] > self.lo[2] + 0.02] if self.hi[2] - self.lo[2] > 0.05 else pts
        if not len(pts):
            return
        order = np.argsort(pts[:, 2])
        pts = pts[order]
        grp = np.concatenate(([0], np.cumsum(np.diff(pts[:, 2]) > 0.025)))
        found = []
        for g in np.unique(grp):
            q = pts[grp == g]
            z = float(np.percentile(q[:, 2], 90))
            c = self._cells(q)
            m = np.zeros(tuple(c.max(0) + 1), bool)
            m[c[:, 0], c[:, 1]] = True
            lab, k = ndimage.label(m)
            for i in range(1, k + 1):
                ij = np.argwhere(lab == i)
                area = len(ij) * GRID * GRID
                if area < 0.01:
                    continue
                own = lab[tuple((np.floor((q[:, :2] - self.lo[:2]) / GRID).astype(int)).T)] == i
                if np.subtract(*np.percentile(q[own, 2], (92, 8))) > CLIMB:      # a pitched roof or an awning: nothing lies on it
                    continue
                xy = self.lo[:2] + (ij + 0.5) * GRID
                # the clear air over it, asked of its own cells: a post or a brace over a few of them is no roof
                up_ = self.rays().reach(np.column_stack((xy, np.full(len(xy), z + 0.03))), (0.0, 0.0, 1.0), 1e3)
                hit = up_[np.isfinite(up_)]
                head = float(np.percentile(hit, 10)) + 0.03 if len(hit) > 0.15 * len(xy) else math.inf
                low = up_ < 0.2
                if head < 0.09 and low.mean() < 0.5:        # a bench's back rail or arms over part of its seat: the rest is its top
                    xy, up_ = xy[~low], up_[~low]
                    area, hit = len(xy) * GRID * GRID, up_[np.isfinite(up_)]
                    head = float(np.percentile(hit, 10)) + 0.03 if len(hit) > 0.15 * len(xy) else math.inf
                found.append((z, xy, area, head))
        found.sort(key=lambda f: (round(f[0], 2), -f[2]))
        self.tops = [Top(f"t{k}", z, xy, area, head, tuple(xy.min(0) - GRID / 2), tuple(xy.max(0) + GRID / 2))
                     for k, (z, xy, area, head) in enumerate(found)]

    def top(self, which: str | None = None) -> Top | None:
        """A top by its id; with no id, the highest one of a useful size (the table's top, not a stretcher)."""
        if which:
            return next((t for t in self.tops if t.id == which), None)
        big = [t for t in self.tops if t.area >= 0.25 * max(t.area for t in self.tops)] if self.tops else []
        return max(big, key=lambda t: t.z) if big else None


class PosedRays:
    def __init__(self, posed: "Posed"):
        self.p = posed

    def cast(self, origins, directions, limit: float = 1e9):
        p = self.p
        o = p.local(np.asarray(origins, float).reshape(-1, 3))
        d = np.asarray(directions, float) @ p.R
        t, prim, n = p.body.rays().cast(o, d, limit)
        return t, prim, n @ p.R.T

    def reach(self, origins, directions, limit: float = 1e9):
        p = self.p
        return p.body.rays().reach(p.local(np.asarray(origins, float).reshape(-1, 3)), np.asarray(directions, float) @ p.R, limit)


def rot(turn) -> np.ndarray:
    """The turn as a matrix: a number is a turn about the upright axis; [rx, ry, rz] turns about x, then y, then z."""
    rx, ry, rz = (0.0, 0.0, float(turn)) if np.isscalar(turn) else [float(v) for v in turn]
    cx, sx, cy, sy, cz, sz = (f(math.radians(a)) for a in (rx, ry, rz) for f in (math.cos, math.sin))
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


class Posed:
    """A body at a place in the room: `at` is where its own origin stands, `turn` its turn (see rot)."""

    def __init__(self, body: Body, at, turn=0.0, tid: str | None = None):
        self.body, self.id = body, tid or body.name
        self.at = np.array([float(v) for v in at[:3]])
        self.turn = turn
        self.R = rot(turn)
        self._tris = self._rays = self._pts = self._box = None

    @property
    def key(self) -> tuple:
        """What it is and how it stands, for an answer kept of it, beside its triangles, which are its shape's alone."""
        b = self.body
        return id(b.tris), b.flat, b.soft, self.at.tobytes(), repr(self.turn)

    @property
    def yaw(self) -> float:
        return float(self.turn) if np.isscalar(self.turn) else float(self.turn[2])

    def moved(self, at=None, turn=None) -> "Posed":
        return Posed(self.body, self.at if at is None else at, self.turn if turn is None else turn, self.id)

    def world(self, pts) -> np.ndarray:
        return np.asarray(pts, float) @ self.R.T + self.at

    def local(self, pts) -> np.ndarray:
        return (np.asarray(pts, float) - self.at) @ self.R

    def tris(self) -> np.ndarray:
        if self._tris is None:
            self._tris = self.world(self.body.tris.reshape(-1, 3)).reshape(-1, 3, 3)
        return self._tris

    def rays(self) -> "PosedRays":
        """Rays cast at it where it stands (the shape's own rays, made once, asked in its own frame)."""
        if self._rays is None:
            self._rays = PosedRays(self)
        return self._rays

    def points(self) -> np.ndarray:
        """Points over its surface, about 4 cm apart, at most a few thousand."""
        if self._pts is None:
            self._pts = self.world(self.body.points())
        return self._pts

    def box(self):
        if self._box is None:
            p = self.tris().reshape(-1, 3)
            self._box = (p.min(0), p.max(0))
        return self._box[0].copy(), self._box[1].copy()

    def feet(self) -> np.ndarray:
        """Where it bears, in the room: (n, 3)."""
        b = self.body
        return self.world(np.column_stack((b.feet, np.full(len(b.feet), b.bed_z))))

    def side(self, name: str) -> tuple:
        """One of its own sides as a plan direction in the room."""
        v = SIDES[name]
        w = self.R @ np.array([v[0], v[1], 0.0])
        return (float(w[0]), float(w[1]))

    def top_points(self, top: Top) -> np.ndarray:
        return self.world(np.column_stack((top.pts, np.full(len(top.pts), top.z))))
