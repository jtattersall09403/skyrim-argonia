"""A room's free space as the kit reads it before it puts anything down (the kit's ground_dress and review/clearance:
slots kept only where they clear every keep-out): every solid triangle of the room, the shell's walls, stairs and
beams and every piece standing in it, sampled finely and laid on a plan grid of CELL units, each cell holding the
lowest height something solid stands at over the room's floor. A thing fits a spot when, cell by cell under its own
triangles, nothing solid stands lower than its top there. Read once for a room; each thing put becomes an obstacle
for the next (`add`), so a batch is judged in one read. The finder judges each spot here first (microseconds) and
passes only a spot that is free to settle and the room's judge.
"""
from __future__ import annotations

import math

import numpy as np

CELL = 4.0          # the plan grid; finer than any leg or post a thing could stand between
ABOVE = 3.0         # what stands lower than this over the floor is the floor (its boards, a rug)
SKIP = ("light", "marker", "actor", "sound", "other")


def sample(T: np.ndarray, step: float = CELL) -> np.ndarray:
    """Points over triangles T (k, 3, 3), no two further apart than step: each triangle cut by its longest edge."""
    if T is None or not len(T):
        return np.zeros((0, 3))
    e = np.maximum.reduce([np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1),
                           np.linalg.norm(T[:, 0] - T[:, 2], axis=1)])
    n = np.clip(np.ceil(e / step).astype(int), 1, 256)
    out = [T.reshape(-1, 3)]
    for k in np.unique(n):
        G = T[n == k]
        ij = [(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]
        u = np.array([a for a, _ in ij])[None, :, None]
        v = np.array([b for _, b in ij])[None, :, None]
        out.append((G[:, None, 0] * (1 - u - v) + G[:, None, 1] * u + G[:, None, 2] * v).reshape(-1, 3))
    return np.concatenate(out)


def tris_of(p: dict):
    from tools.places import interiors
    return interiors._solid_tris(p)


class Room:
    """The room's lowest solid over its floor, cell by cell."""

    def __init__(self, pieces: list[dict], floor: float, skip_ids=()):
        self.floor = float(floor)
        pts = []
        for p in pieces:
            if p["id"] in skip_ids or p.get("kind") in SKIP or p.get("kind") == "door" or not p.get("model") or p.get("m") is None:
                continue
            T = tris_of(p)
            if T is None:
                continue
            P = sample(T)
            pts.append(P[P[:, 2] > self.floor - 64.0])
        P = np.concatenate(pts) if pts else np.zeros((0, 3))
        self.lo = (P[:, :2].min(0) if len(P) else np.zeros(2)) - 64.0
        hi = (P[:, :2].max(0) if len(P) else np.zeros(2)) + 64.0
        F, P = P[P[:, 2] <= self.floor + ABOVE], P[P[:, 2] > self.floor + ABOVE]
        self.shape = tuple(np.ceil((hi - self.lo) / CELL).astype(int) + 1)
        self.low = np.full(self.shape, np.inf)
        self.ground = np.full(self.shape, -np.inf)   # the floor's top in each cell: a step or a sill shows here
        self._fold(self.ground, F, np.maximum)
        self.add_points(P)

    def _cells(self, P):
        ij = np.floor((P[:, :2] - self.lo) / CELL).astype(int)
        ok = (ij >= 0).all(1) & (ij[:, 0] < self.shape[0]) & (ij[:, 1] < self.shape[1])
        return ij, ok

    def _fold(self, grid, P, op):
        """Each cell's lowest (op=np.minimum) or highest (np.maximum) z of the points P, folded into grid; by one sort,
        never ufunc.at (65 s for a room's shell, 2026-12-20)."""
        ij, ok = self._cells(P)
        if not ok.any():
            return
        flat = ij[ok, 0] * self.shape[1] + ij[ok, 1]
        o = np.argsort(flat, kind="stable")
        flat, z = flat[o], P[ok, 2][o]
        starts = np.nonzero(np.r_[True, flat[1:] != flat[:-1]])[0]
        v = op.reduceat(z, starts)
        g = grid.reshape(-1)
        g[flat[starts]] = op(g[flat[starts]], v)

    def add_points(self, P):
        self._fold(self.low, P, np.minimum)

    def add(self, p: dict):
        """A thing put: an obstacle for whatever comes after it."""
        T = tris_of(p)
        if T is not None:
            P = sample(T)
            self.add_points(P[P[:, 2] > self.floor + ABOVE])

    def ground_under(self, P) -> float | None:
        """The floor's top under the thing's plan: where its underside goes."""
        ij, ok = self._cells(P)
        g = self.ground[ij[ok, 0], ij[ok, 1]]
        g = g[g > -np.inf]
        return float(g.max()) if len(g) else None

    def blocked(self, P) -> int:
        """How many plan cells under the thing's points P (world) hold something solid lower than its top there."""
        if not len(P):
            return 0
        ij, ok = self._cells(P)
        if not ok.all():
            return int((~ok).sum())
        flat = ij[:, 0] * self.shape[1] + ij[:, 1]
        o = np.lexsort((-P[:, 2], flat))
        flat, z = flat[o], P[o, 2]
        first = np.r_[True, flat[1:] != flat[:-1]]
        cells, top = flat[first], z[first]          # each cell under it, and the thing's top there
        g = self.ground.ravel()[cells]
        g = g[g > -np.inf]
        uneven = int(len(g) and g.max() - g.min() > 2.0)   # it would straddle a step: it cannot stand level
        return int((self.low.ravel()[cells] < top - 1.0).sum()) + uneven * len(cells)


class Thing:
    """A thing's own sampled triangles about its origin, unturned, so each spot it is tried at is a turn and a shift."""

    def __init__(self, p: dict):
        from tools.places import xform
        q = dict(p, m=xform.matrix([0, 0, 0], [0, 0, 0], p.get("scale", 1) or 1))
        T = tris_of(q)
        P = sample(T, CELL / 2) if T is not None else np.zeros((0, 3))
        # one point per unit square of its plan, at its top there: all a spot is judged by
        if len(P):
            k = np.floor(P[:, :2]).astype(np.int64)
            key = k[:, 0] * 100003 + k[:, 1]
            o = np.lexsort((-P[:, 2], key))
            first = np.r_[True, key[o][1:] != key[o][:-1]]
            P = P[o][first]
        self.P = P

    def at(self, x: float, y: float, z: float, yaw: float) -> np.ndarray:
        c, s = math.cos(yaw), math.sin(yaw)
        R = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        return self.P @ R.T + np.array([x, y, z])


def backed(room: Room, thing: Thing, x: float, y: float, yaw: float, gap: float = 6.0, share: float = 0.7) -> bool:
    """A thing's long side against a wall: a strip of the plan just behind one of its long sides (within gap) is
    solid from low down for at least share of its length (a cupboard backed on the wall, never standing free)."""
    if not len(thing.P):
        return False
    lo, hi = thing.P[:, :2].min(0), thing.P[:, :2].max(0)
    long_x = hi[0] - lo[0] >= hi[1] - lo[1]
    c, s = math.cos(yaw), math.sin(yaw)
    R = np.array([[c, -s], [s, c]])
    for side in (0, 1):
        hit = None
        for g in np.arange(1.0, gap + 4.1, 2.0):   # a wall is its faces: look a few steps out for its near face
            if long_x:
                t = np.arange(lo[0] + 2, hi[0] - 1, 2.0)
                L = np.stack([t, np.full_like(t, lo[1] - g if side == 0 else hi[1] + g)], 1)
            else:
                t = np.arange(lo[1] + 2, hi[1] - 1, 2.0)
                L = np.stack([np.full_like(t, lo[0] - g if side == 0 else hi[0] + g), t], 1)
            if not len(L):
                break
            W = L @ R.T + np.array([x, y])
            ij, ok = room._cells(np.c_[W, np.zeros(len(W))])
            if not ok.all():
                break
            h = room.low[ij[:, 0], ij[:, 1]] < room.floor + 60.0
            hit = h if hit is None else hit | h
        if hit is not None and float(hit.mean()) >= share:
            return True
    return False


def wall_runs(room: Room, pieces: list[dict], height: float = 150.0, min_len: float = 24.0, walked=None) -> list[dict]:
    """The free runs along the room's walls at its floor: plan cells with no solid under `height`, on floor, beside a
    cell solid from low down (a wall, a stair's side, a standing piece). Each run: its middle, length, the side its wall is on
    (+x east, -x west, +y north, -y south), the clear height over it, and the nearest pieces at its two ends (what stops it)."""
    from scipy import ndimage
    wall = room.low < room.floor + 60.0
    clear = np.where(np.isfinite(room.low), room.low - room.floor, 1e9)
    free = (clear > height) & np.isfinite(room.ground)
    named = [(p["id"], p.get("edid") or "", np.asarray(p["m"], float)[:2, 3]) for p in pieces
             if p.get("m") is not None and p.get("kind") not in SKIP]

    def near(e):
        d = [(float(np.hypot(*(q - e))), i, ed) for i, ed, q in named]
        d = [x for x in d if x[0] < 120.0]
        return f"{min(d)[1]} ({min(d)[2]})" if d else "the room's own shell"
    out = []
    # one wall face at a time: the free cells with solid just past them on one side (+x, -x, +y, -y), each run straight
    for (di, dj), face in (((1, 0), 0.0), ((-1, 0), 180.0), ((0, 1), 90.0), ((0, -1), 270.0)):
        nb = np.zeros_like(wall)
        for k in (1, 2):   # the wall within two cells
            sh = np.roll(wall, (-di * k, -dj * k), axis=(0, 1))
            nb |= sh
        edge = free & nb
        lab, n = ndimage.label(edge, structure=np.ones((3, 3), bool))
        for k in range(1, n + 1):
            ij = np.argwhere(lab == k)
            xy = room.lo + (ij + 0.5) * CELL
            along = 1 if di else 0          # a wall on +-x runs along y
            t = xy[:, along]
            length = float(t.max() - t.min()) + CELL
            if length < min_len:
                continue
            c = xy.mean(0)
            if walked is not None and sum(walked(float(x), float(y)) for x, y in xy[::max(1, len(xy) // 8)]) \
                    < 0.5 * len(xy[::max(1, len(xy) // 8)]):
                continue   # off the room's walked floor: past its walls, under its eaves
            a, b = xy[np.argmin(t)], xy[np.argmax(t)]
            h = float(np.min(np.minimum(clear[ij[:, 0], ij[:, 1]], 1e4)))
            out.append({"middle": [round(float(c[0])), round(float(c[1]))], "length": round(length),
                        "wall_at": {0.0: "+x (east)", 180.0: "-x (west)", 90.0: "+y (north)", 270.0: "-y (south)"}[face],
                        "clear_height": None if h >= 1e4 else round(h),
                        "from": [round(float(v)) for v in a], "to": [round(float(v)) for v in b],
                        "stopped_by": [near(a), near(b)]})
    return sorted(out, key=lambda r: -r["length"])
