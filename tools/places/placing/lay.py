"""Things laid on a thing: a row along a board, a stack, a heap in a basket, one piece where it is wanted.

Every surface is read from the real triangles as heights a centimetre apart, in the supporter's own frame: what a
board or a basket's floor offers, what stands up through it, and the clear height over it. A thing is let down
onto that ground from above until its own underside meets it, and the ground is raised by the thing's own top, so
the next one lies on it. Nothing is laid that would not stay: the point its weight falls on must be within what it
touches. The result is a pose in the supporter's frame, right wherever the supporter is stood.
"""
from __future__ import annotations

import hashlib
import json
import math

import numpy as np

from .body import Body

CELL = 0.01
TOUCH = 0.006        # heights this near are touching
LOW = 0.012          # what is this near a thing's lowest point is its low side
RIM = 0.012          # how far a thing stays from a board's edge


def number(*parts) -> float:
    """A choice in 0..1 of its own address: it depends on nothing but its name (the kit's kits/core/ground_dress.py
    `number`, taken as it is), so adding a thing changes no other thing's choice."""
    tag = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()
    return (int.from_bytes(hashlib.blake2b(tag, digest_size=6).digest(), "big") + 0.5) / 2 ** 48


class Form:
    """A body turned one way, as two height maps about its own origin: its underside and its top."""

    def __init__(self, body: Body, yaw: float):
        a = math.radians(yaw)
        c, s = math.cos(a), math.sin(a)
        P = body.tris.reshape(-1, 3)
        q = np.column_stack((P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c))
        self.lo = np.floor(q.min(0) / CELL).astype(int)
        n = np.ceil(q.max(0) / CELL).astype(int) - self.lo
        i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing="ij")
        w = (np.stack([i, j], -1).reshape(-1, 2) + self.lo + 0.5) * CELL
        own = np.column_stack((w[:, 0] * c + w[:, 1] * s, -w[:, 0] * s + w[:, 1] * c))
        up, _, _ = body.rays().cast(np.column_stack((own, np.full(len(own), body.lo[2] - 0.1))), (0.0, 0.0, 1.0), 1e3)
        dn, _, _ = body.rays().cast(np.column_stack((own, np.full(len(own), body.hi[2] + 0.1))), (0.0, 0.0, -1.0), 1e3)
        ok = np.isfinite(up) & np.isfinite(dn)
        self.under = np.where(ok, body.lo[2] - 0.1 + up, np.inf).reshape(n)
        self.over = np.where(ok, body.hi[2] + 0.1 - dn, -np.inf).reshape(n)
        self.mask = ok.reshape(n)
        ij = np.argwhere(self.mask)
        self.mid = ij.mean(0) if len(ij) else np.asarray(n) / 2
        self.size = np.asarray(n) * CELL
        self.tall = float(body.hi[2] - body.lo[2])


class Ground:
    """What one surface of a supporter offers: heights a centimetre apart over it, and the height nothing may pass."""

    def __init__(self, body: Body, z: float | None, head: float, lo, hi, pad: float = 0.0):
        self.zone = np.asarray(lo, float), np.asarray(hi, float)     # what is laid on; past it things may only hang over
        lo, hi = self.zone[0] - pad, self.zone[1] + pad
        self.lo = np.floor(np.asarray(lo) / CELL).astype(int)
        n = np.maximum(np.ceil(np.asarray(hi) / CELL).astype(int) - self.lo, 1)
        i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing="ij")
        xy = (np.stack([i, j], -1).reshape(-1, 2) + self.lo + 0.5) * CELL
        self.z = z
        self.roof = math.inf if not math.isfinite(head) else z + head
        top = float(body.hi[2]) + 0.05 if not math.isfinite(head) else self.roof - 0.005
        ceil = np.full(tuple(n), self.roof)       # what hangs or reaches over each cell: a hook, a rail, a brace
        post = np.zeros(tuple(n), bool)
        if math.isfinite(self.roof):
            from .geom import in_parts
            q = np.concatenate([p.reshape(-1, 3) for _, p in in_parts(body.tris, step=CELL / 2)])
            q = q[(q[:, 2] > z + 0.02) & (q[:, 2] < self.roof - 0.02)]
            ij = np.floor(q[:, :2] / CELL).astype(int) - self.lo
            ok = ((ij >= 0) & (ij < n)).all(1)
            np.minimum.at(ceil, tuple(ij[ok].T), q[ok, 2])
            post = ceil < z + 0.06        # it stands on the board: its skin, for a ray let down inside it meets nothing
            from scipy import ndimage
            ceil = np.where(post, ceil, ndimage.minimum_filter(np.where(post, np.inf, ceil), 3))      # a thin brace misses a cell here and there
        start = np.where(post, top, np.minimum(ceil - 0.005, top)).ravel()
        t, _, nn = body.rays().cast(np.column_stack((xy, start)), (0.0, 0.0, -1.0), 1e3)
        h = np.where(np.isfinite(t), start - t, -np.inf)
        if z is not None:            # a board: what is under it is no part of it
            h = np.where(h < z - 0.03, -np.inf, h)
        h = h.reshape(n)
        h[post] = self.roof
        self.ceil = ceil
        # a post, a rim or a back is kept a finger's breadth off: what stands well over a cell bars its neighbours too
        from scipy import ndimage
        tall = ndimage.maximum_filter(h, 3)
        self.h = np.where(np.isfinite(h) & (tall > h + 0.03), tall, h)
        self.shape = tuple(n)
        self.first = self.h.copy()

    def drop(self, f: Form, at):
        """Where the form comes to rest with its origin at that plan point: (z, share of it borne, whether it
        stays), or None where it leaves the surface or meets what is over it."""
        o = np.floor(np.asarray(at) / CELL + 0.5).astype(int) + f.lo - self.lo
        e = o + f.mask.shape
        if (o < 0).any() or (e > self.shape).any():
            return None
        H = self.h[o[0]:e[0], o[1]:e[1]]
        gap = np.where(f.mask, H - f.under, -np.inf)
        z = float(gap.max())
        if not math.isfinite(z) or (z + f.over[f.mask] > self.ceil[o[0]:e[0], o[1]:e[1]][f.mask]).any():
            return None
        near = f.mask & (gap >= z - LOW)          # a round fish touches with its belly and is borne all the same
        foot = f.mask & (f.under <= f.under[f.mask].min() + LOW)
        share = float((foot & (gap >= z - LOW - TOUCH)).sum() / max(foot.sum(), 1))
        ij = np.argwhere(near)
        return z, share, _within(f.mid, ij)

    def put(self, f: Form, at, z: float):
        o = np.floor(np.asarray(at) / CELL + 0.5).astype(int) + f.lo - self.lo
        e = o + f.mask.shape
        H = self.h[o[0]:e[0], o[1]:e[1]]
        H[f.mask] = np.maximum(H[f.mask], f.over[f.mask] + z)


def _within(p, ij, slack: float = 1.5) -> bool:
    """Whether a point is over what the contact cells span (cells; their hull)."""
    if not len(ij):
        return False
    d = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    D = np.column_stack((np.cos(d), np.sin(d)))
    return bool(((ij @ D.T).max(0) + slack >= np.asarray(p) @ D.T).all())


def boards(body: Body) -> list[Ground]:
    """The surfaces things are laid on, lowest first: each a height with a lip-free run of its own and clear air
    over it (a shelf's boards, a table's top)."""
    if not body.tops:
        return []
    big = max(t.area for t in body.tops)
    out = []
    for t in body.tops:
        if t.area < 0.35 * big or t.head < 0.09 or not _open(body, t):
            continue
        if out and abs(out[-1].z - t.z) < 0.03:      # one board read in two pieces: a shelf with a joint
            g = out[-1]
            lo = np.minimum(g.lo * CELL, t.lo)
            hi = np.maximum((g.lo + g.shape) * CELL, t.hi)
            out[-1] = Ground(body, max(g.z, t.z), min(t.head, g.roof - g.z), lo, hi)
            continue
        out.append(Ground(body, t.z, t.head, t.lo, t.hi))
    return out


def vessel(body: Body) -> Ground:
    """A basket, a crate, a barrel's head, a trough: whatever is seen from above, its floor and its rim."""
    return Ground(body, None, math.inf, body.lo[:2], body.hi[:2], pad=0.2)


def _open(body: Body, t) -> bool:
    """Whether a hand can reach the board from some side: most of the way out from over it is clear."""
    if not math.isfinite(t.head):
        return True
    p = t.pts[np.linspace(0, len(t.pts) - 1, min(len(t.pts), 60)).astype(int)]
    o = np.column_stack((p, np.full(len(p), t.z + min(0.12, t.head / 2))))
    return any(np.isinf(body.rays().cast(o, (*d, 0.0), 1e3)[0]).mean() > 0.6 for d in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)))


def _zone(g: Ground, zone):
    lo, hi = g.zone
    n = hi - lo
    u0, v0, u1, v1 = zone or (0, 0, 1, 1)
    return lo + n * [u0, v0], lo + n * [u1, v1]


def one(g: Ground, body: Body, at, yaw: float, flat: bool = True):
    """One thing at one plan point of the surface: [x, y, z, yaw], or None."""
    f = Form(body, yaw)
    got = g.drop(f, at)
    if got is None or not got[2] or (flat and got[1] < 0.55):
        return None
    g.put(f, at, got[0])
    return [float(at[0]), float(at[1]), got[0] + 0.001, yaw]


def row(g: Ground, items: list, tag, zone=None, fill: float = 1.0, turn: float = 0.0, untidy: float = 0.3,
        deep: int | None = None, layers: int = 1):
    """Things side by side along the surface's long way, in as many rows as its depth takes, each at its own real
    size with a hand's unevenness; the rest of the run left bare past `fill`. `items`: a choice of (key, Body) by
    number. With `layers`, more laid on those. [(key, [x, y, z, yaw])]."""
    lo, hi = _zone(g, zone)
    ax = int(hi[1] - lo[1] > hi[0] - lo[0])
    out = []
    for layer in range(layers):
        side = lo[1 - ax] + RIM
        lane = 0
        while side < hi[1 - ax] and (deep is None or lane < deep):
            along = lo[ax] + RIM + (0.02 * layer)
            wide = 0.0
            k = 0
            end = lo[ax] + (hi[ax] - lo[ax]) * (fill if layer == 0 else fill * 0.75)
            miss = 0
            while along < end and miss < 40:
                key, b = items[int(number(tag, layer, lane, k, "which") * len(items)) % len(items)]
                yaw = turn + (90.0 if ax else 0.0) + (number(tag, layer, lane, k, "turn") - 0.5) * 50 * untidy
                f = Form(b, yaw)
                k += 1
                c = np.zeros(2)
                c[ax] = along - f.lo[ax] * CELL
                c[1 - ax] = side - f.lo[1 - ax] * CELL + number(tag, layer, lane, k, "in") * 0.02 * untidy
                if c[ax] + (f.lo[ax] + f.mask.shape[ax]) * CELL > hi[ax] - RIM or \
                        c[1 - ax] + (f.lo[1 - ax] + f.mask.shape[1 - ax]) * CELL > hi[1 - ax] + 0.004:
                    miss += 4       # too long for what is left, or too deep: another of the goods may do
                    continue
                got = g.drop(f, c)
                flat = layer == 0
                if got is None or not got[2] or (flat and (got[1] < 0.6 or (g.z is not None and got[0] + b.lo[2] > g.z + 0.03))):
                    along += 0.02
                    miss += 1
                    continue
                g.put(f, c, got[0])
                out.append((key, [float(c[0]), float(c[1]), got[0] + 0.001, yaw]))
                wide = max(wide, float(f.size[1 - ax]))
                along += float(f.size[ax]) + 0.004 + number(tag, layer, lane, k, "gap") * 0.05 * untidy
            if not wide:
                break
            side += wide + 0.006
            lane += 1
    return out


def stack(g: Ground, items: list, tag, at, n: int, turn: float = 0.0, untidy: float = 0.3):
    """One on another where it is wanted, each a little out of true."""
    out = []
    for k in range(n):
        key, b = items[int(number(tag, k, "which") * len(items)) % len(items)]
        c = np.asarray(at) + (np.array([number(tag, k, "x"), number(tag, k, "y")]) - 0.5) * 0.02 * untidy
        p = one(g, b, c, turn + (number(tag, k, "turn") - 0.5) * 60 * untidy, flat=False)
        if p is None:
            break
        out.append((key, p))
    return out


def heap(g: Ground, items: list, tag, n: int, zone=None, tries: int = 26, over: float = 0.12):
    """Things let fall where they come lowest: a basket filled from its floor, a pile that spreads. A thing that
    would not stay, or would stand more than `over` proud of the vessel's rim, is not laid."""
    lo, hi = _zone(g, zone)
    rim = float(g.first[np.isfinite(g.first)].max()) if np.isfinite(g.first).any() else 0.0
    out = []
    for k in range(n):
        key, b = items[int(number(tag, k, "which") * len(items)) % len(items)]
        best = None
        for q in range(tries):
            if q % 4 == 0:
                yaw = number(tag, k, q, "turn") * 360
                f = Form(b, yaw)
            c = lo + (hi - lo) * [number(tag, k, q, "x"), number(tag, k, q, "y")]
            if (c + f.lo * CELL < lo - 0.02).any() or (c + (f.lo + f.mask.shape) * CELL > hi + 0.02).any():
                continue        # it would hang out over the side
            got = g.drop(f, c)
            if got is None or not got[2]:
                continue
            if g.z is None and got[0] + f.tall > rim + over:
                continue
            if best is None or got[0] < best[0]:
                best = (got[0], c, yaw, f)
        if best is None:
            continue
        z, c, yaw, f = best
        g.put(f, c, z)
        out.append((key, [float(c[0]), float(c[1]), z + 0.001, yaw]))
    return out
