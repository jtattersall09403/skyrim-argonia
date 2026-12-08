"""What a walker can see: a 2.5D field of solid columns read from real geometry, for line-of-sight tests.

The field is a grid of CELL-unit squares over a box of the world. Each square holds the land's height there and,
for every piece standing in it, the lowest and highest surface of that piece's real mesh over the square (the
piece's `shape.Posed` underside and top, never its bounding box). A ray from an eye to a target is blocked where,
at some square along it, the ray's height lies between a piece's underside and top, or under the land. A tree's
crown is solid only from its underside up, so a walker sees under the canopy as in the game.

Each piece keeps its own span over each square, so a line passing over a rock and under a crown in the same square
is open; the merged span (lowest underside, highest top) is only the quick reject. `at` names the pieces whose span
holds a point, so a blocked line says what stands in it.

    field = Field.build(pieces, height_at, box)        pieces: rows with "m" (4x4) and "model", as the scene's
    field.seen(eye, target) -> bool                    eye, target: world points
    field.first_seen(route, target, eye_h)            how far back along a route the target is first in sight
"""
from __future__ import annotations

import hashlib
import math
import os
from pathlib import Path

import numpy as np

import re

CELL = 32.0
NOT_SOLID = re.compile(r"^effects/|^sky/|(^|/)fx|marker|glow|lightbeam|mist|fog", re.I)   # light, mist, water spray
EYE = 120.0            # a standing walker's eye over the ground (Skyrim's first-person camera, about 1.7 m)
UNITS_PER_M = 70.0


COLS_CACHE = Path(os.environ.get("ARGONIA_SIGHT_CACHE") or Path(__file__).resolve().parents[2] / "out" / "places" / "cache" / "sight")
_CODE: list = []


def _code() -> str:
    """This file's and shape.py's code: a change to either makes every kept column set stale."""
    if not _CODE:
        from tools.places import shape
        _CODE.append(hashlib.sha256(Path(__file__).read_bytes() + Path(shape.__file__).read_bytes()).hexdigest()[:12])
        import shutil
        import time
        for d in COLS_CACHE.iterdir() if COLS_CACHE.is_dir() else []:   # other code's columns, a day unused, go
            if d.name != _CODE[0] and time.time() - d.stat().st_mtime > 86400:
                shutil.rmtree(d, ignore_errors=True)
    return _CODE[0]


def piece_columns(p: dict):
    """A piece's solid columns in the world: (x, y of each occupied shape cell's middle, its underside, its top), or
    None when it has none. Read from the piece's posed real mesh (shape.Posed), kept on disk by the model's converted
    content, the pose and this code: a town's 4,500 pieces took 136 s to pose on every check, and keeping each Posed
    for the run held 1.1 GB."""
    from tools.places import shape
    name = str(p.get("model") or "").lower()
    part = shape.WOOD if name.endswith(shape.WOOD) else ""
    mk = name[: -len(part)] if part else name
    mkey = None if mk in shape._REG or not shape.REAL else shape._index_key(mk)
    m = np.round(np.asarray(p["m"], float).ravel(), 3)
    f = None
    if mkey:
        k = hashlib.sha256(f"{mkey}|{part}|{p.get('lo')}|{p.get('hi')}".encode() + m.tobytes()).hexdigest()
        f = COLS_CACHE / _code() / k[:2] / f"{k}.npz"
        try:
            with np.load(f) as z:
                return None if not len(z["x"]) else (z["x"].astype(float), z["y"].astype(float), z["u"], z["t"])
        except (OSError, ValueError, KeyError):
            pass
    key = (name, tuple(m), tuple(p.get("lo") or ()), tuple(p.get("hi") or ()))
    S = shape._POSED.get(key) or shape.Posed(p)   # posed here and let go: never kept for the run
    if S.occ.any():
        ii, jj = np.nonzero(S.occ)
        wx, wy = S.cell_xy(ii, jj)
        got = (np.asarray(wx, float), np.asarray(wy, float), S.under[ii, jj].astype(np.float32), S.top[ii, jj].astype(np.float32))
    else:
        got = None
    if f is not None:
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_suffix(f".{os.getpid()}.tmp.npz")
            e = np.zeros(0, np.float32)
            # a cell's middle is a multiple of half a shape cell: exact in float32 anywhere in the world
            np.savez(tmp, x=got[0].astype(np.float32) if got else e, y=got[1].astype(np.float32) if got else e,
                     u=got[2] if got else e, t=got[3] if got else e)
            os.replace(tmp, f)
        except OSError:
            pass
    return got


class Field:
    def __init__(self, x0: float, y0: float, nx: int, ny: int):
        self.x0, self.y0, self.nx, self.ny = x0, y0, nx, ny
        self.land = np.full((nx, ny), -1e9, np.float32)
        self.under = np.full((nx, ny), np.inf, np.float32)
        self.top = np.full((nx, ny), -np.inf, np.float32)
        self.spans = None      # (cell, under, top) per piece and square, sorted by cell; None: the merged span is exact
        self.owner, self.ids = None, []   # each span's piece (an index into ids): what stands in a line, by name

    @classmethod
    def build(cls, pieces: list[dict], height_at, box, skip=lambda p: False) -> "Field":
        """box = (x0, y0, x1, y1). height_at(x, y) -> land height or None."""
        x0, y0, x1, y1 = box
        nx, ny = int(math.ceil((x1 - x0) / CELL)), int(math.ceil((y1 - y0) / CELL))
        F = cls(x0, y0, nx, ny)
        F.fill_land(height_at)
        cells, unders, tops, owner = [], [], [], []
        F.ids = []
        for p in pieces:
            if skip(p) or not p.get("model") or NOT_SOLID.search(p["model"]):
                continue
            cols = piece_columns(p)
            if cols is None:
                continue
            wx, wy, u, t = cols
            gi = np.floor((wx - x0) / CELL).astype(int)
            gj = np.floor((wy - y0) / CELL).astype(int)
            ok = (gi >= 0) & (gi < nx) & (gj >= 0) & (gj < ny)
            gi, gj, u, t = gi[ok], gj[ok], u[ok], t[ok]
            np.minimum.at(F.under, (gi, gj), u.astype(np.float32))
            np.maximum.at(F.top, (gi, gj), t.astype(np.float32))
            cells.append(gi * ny + gj)
            unders.append(u.astype(np.float32))
            tops.append(t.astype(np.float32))
            owner.append(np.full(len(gi), len(F.ids), np.int32))
            F.ids.append(p.get("id"))
        if cells:   # each piece's own span per square, so a crown over a rock is not one solid column
            c = np.concatenate(cells)
            o = np.argsort(c, kind="stable")
            F.spans = (c[o], np.concatenate(unders)[o], np.concatenate(tops)[o])
            F.owner = np.concatenate(owner)[o]
        return F

    def at(self, gi: int, gj: int, z: float) -> list:
        """The ids of the pieces whose own span over the square holds z."""
        if self.spans is None or self.owner is None:
            return []
        c, u, t = self.spans
        k = gi * self.ny + gj
        lo, hi = np.searchsorted(c, k, "left"), np.searchsorted(c, k, "right")
        m = (u[lo:hi] <= z) & (z <= t[lo:hi])
        return [self.ids[i] for i in self.owner[lo:hi][m]]

    def solid(self, gi: int, gj: int, z: float) -> bool:
        """Whether z lies inside one piece's span over the square (the merged span is only the quick reject)."""
        if self.spans is None:
            return True
        c, u, t = self.spans
        k = gi * self.ny + gj
        lo, hi = np.searchsorted(c, k, "left"), np.searchsorted(c, k, "right")
        return bool(np.any((u[lo:hi] <= z) & (z <= t[lo:hi])))

    def fill_land(self, height_at) -> None:
        """The land's height at every square's middle. height_at is a function of (x, y), or a bundle Terrain,
        whose cells are then read whole (bilinear between their vertices, as Terrain.height_at)."""
        from tools.places.bundle import CELL as TC, STEP, V
        xs = self.x0 + (np.arange(self.nx) + 0.5) * CELL
        ys = self.y0 + (np.arange(self.ny) + 0.5) * CELL
        if not hasattr(height_at, "heights"):
            for i, x in enumerate(xs):
                for j, y in enumerate(ys):
                    h = height_at(x, y)
                    if h is not None:
                        self.land[i, j] = h
            return
        T = height_at
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        CX, CY = np.floor(X / TC).astype(int), np.floor(Y / TC).astype(int)
        for cx, cy in set(zip(CX.ravel().tolist(), CY.ravel().tolist())):
            h = T.heights(cx, cy)
            if h is None:
                continue
            H = np.asarray(h, np.float32).reshape(V, V)        # [row (south to north), col (west to east)]
            sel = (CX == cx) & (CY == cy)
            fx, fy = (X[sel] - cx * TC) / STEP, (Y[sel] - cy * TC) / STEP
            c0, r0 = np.minimum(fx.astype(int), V - 2), np.minimum(fy.astype(int), V - 2)
            tx, ty = fx - c0, fy - r0
            a, b, c, d = H[r0, c0], H[r0, c0 + 1], H[r0 + 1, c0], H[r0 + 1, c0 + 1]
            self.land[sel] = (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty

    def ground(self, x: float, y: float) -> float:
        i, j = int((x - self.x0) // CELL), int((y - self.y0) // CELL)
        if 0 <= i < self.nx and 0 <= j < self.ny:
            return float(self.land[i, j])
        return -1e9

    def first_block(self, eye, target, near_target: float = 48.0):
        """The first point (x, y, z) where something solid or the land stands between eye and target; None when the
        way is open (the last near_target units are the target's own)."""
        e, t = np.asarray(eye, float), np.asarray(target, float)
        d = t - e
        L = float(np.linalg.norm(d[:2]))
        if L < 1:
            return None
        n = int(L / (CELL / 2))
        s = np.linspace(0, 1, n + 1)[1:]
        s = s[s * L < L - near_target]
        if not len(s):
            return None
        P = e + np.outer(s, d)
        gi = np.floor((P[:, 0] - self.x0) / CELL).astype(int)
        gj = np.floor((P[:, 1] - self.y0) / CELL).astype(int)
        ok = (gi >= 0) & (gi < self.nx) & (gj >= 0) & (gj < self.ny)
        P, gi, gj = P[ok], gi[ok], gj[ok]
        z = P[:, 2]
        land = z < self.land[gi, gj] - 4
        hit = land | ((z >= self.under[gi, gj]) & (z <= self.top[gi, gj]))
        for k in np.flatnonzero(hit):
            if land[k] or self.solid(int(gi[k]), int(gj[k]), float(z[k])):
                return tuple(float(v) for v in P[k])
        return None

    def seen(self, eye, target, near_target: float = 48.0) -> bool:
        """True when nothing solid stands between eye and target (the last near_target units are the target's own)."""
        return self.first_block(eye, target, near_target) is None

    def seen_any(self, eye, targets) -> bool:
        return any(self.seen(eye, t) for t in targets)

    def seen_share(self, eye, targets) -> float:
        """The share of the target points in sight from eye (0 with no targets)."""
        return sum(self.seen(eye, t) for t in targets) / len(targets) if targets else 0.0


def along(route: list, s: float) -> tuple[float, float]:
    """The point s units along a polyline [[x, y, ...], ...]."""
    for a, b in zip(route, route[1:]):
        L = math.dist(a[:2], b[:2])
        if s <= L:
            f = s / L if L else 0
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        s -= L
    return route[-1][0], route[-1][1]


def length(route: list) -> float:
    return sum(math.dist(a[:2], b[:2]) for a, b in zip(route, route[1:]))


def first_seen(F: Field, route: list, targets, step: float = 350.0, limit: float | None = None) -> float:
    """route runs from the threshold outward. The farthest distance (units, along the route) from which some target
    point is in sight with every station nearer also in sight once seen: the distance at which a walker coming in
    first sees it and keeps it. 0 when never seen."""
    L = length(route) if limit is None else min(limit, length(route))
    best = 0.0
    s = L
    while s >= 0:
        x, y = along(route, s)
        eye = (x, y, F.ground(x, y) + EYE)
        if F.seen_any(eye, targets):
            best = max(best, s)
            break
        s -= step
    return best
