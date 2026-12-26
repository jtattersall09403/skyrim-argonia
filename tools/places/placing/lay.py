"""Things laid on a thing: a row along a board, a stack, a heap in a basket, one piece where it is wanted.

Every surface is read from the real triangles as heights a centimetre apart, in the supporter's own frame: what a
board or a basket's floor offers, what stands up through it, and the clear height over it. A thing is let down
onto that ground from above until its own underside meets it, and the ground is raised by the thing's own top, so
the next one lies on it. Nothing is laid that would not stay: the point its weight falls on must be within what it
touches. The result is a pose in the supporter's frame, right wherever the supporter is stood.
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import json
import math

import numpy as np
from scipy.spatial import ConvexHull, QhullError

from .body import Body

CELL = 0.01
TOUCH = 0.006        # heights this near are touching
LOW = 0.012          # what is this near a thing's lowest point is its low side
RIM = 0.012          # how far a thing stays from a board's edge
HAND = 2.2           # nobody lays a thing higher than this over the foot of what holds it: a stall's roof is no shelf


def number(*parts) -> float:
    """A choice in 0..1 of its own address: it depends on nothing but its name (the kit's kits/core/ground_dress.py
    `number`, taken as it is), so adding a thing changes no other thing's choice."""
    tag = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()
    return (int.from_bytes(hashlib.blake2b(tag, digest_size=6).digest(), "big") + 0.5) / 2 ** 48


def rim(body: Body) -> np.ndarray:
    """The plan points of a body that can be the outermost any way it is turned: all but those a hair inside its outline."""
    if "rim" not in body._own:
        P = np.unique(body.tris.reshape(-1, 3)[:, :2], axis=0)
        if len(P) > 40:
            with contextlib.suppress(QhullError):       # all on one line: every point is asked
                a = ConvexHull(P).equations
                P = P[(P @ a[:, :2].T + a[:, 2]).max(1) > -1e-6]
        body._own["rim"] = P
    return body._own["rim"]


class Form:
    """A body turned one way, as two height maps about its own origin: its underside and its top."""

    def __init__(self, body: Body, yaw: float):
        a = math.radians(yaw)
        c, s = math.cos(a), math.sin(a)
        P = rim(body)
        q = np.column_stack((P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c))
        self.lo = np.floor(q.min(0) / CELL).astype(int)
        n = np.ceil(q.max(0) / CELL).astype(int) - self.lo
        self.n, self.size, self.tall = n, np.asarray(n) * CELL, float(body.hi[2] - body.lo[2])
        self._of = body, c, s

    def __getattr__(self, name):
        """The height maps, cast when first asked for: most things tried on a top are seen by their size alone not to go there."""
        if name not in ("under", "over", "mask", "mid"):
            raise AttributeError(name)
        (body, c, s), n = self._of, self.n
        i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing="ij")
        w = (np.stack([i, j], -1).reshape(-1, 2) + self.lo + 0.5) * CELL
        own = np.column_stack((w[:, 0] * c + w[:, 1] * s, -w[:, 0] * s + w[:, 1] * c))
        up = body.rays().reach(np.column_stack((own, np.full(len(own), body.lo[2] - 0.1))), (0.0, 0.0, 1.0), 1e3)
        dn = body.rays().reach(np.column_stack((own, np.full(len(own), body.hi[2] + 0.1))), (0.0, 0.0, -1.0), 1e3)
        ok = np.isfinite(up) & np.isfinite(dn)
        self.under = np.where(ok, body.lo[2] - 0.1 + up, np.inf).reshape(n)
        self.over = np.where(ok, body.hi[2] + 0.1 - dn, -np.inf).reshape(n)
        self.mask = ok.reshape(n)
        ij = np.argwhere(self.mask)
        self.mid = ij.mean(0) if len(ij) else np.asarray(n) / 2
        return getattr(self, name)


_FORMS: dict = {}


def form(body: Body, yaw: float) -> Form:
    """A body turned one way, read once however many tops it is tried on. A form is never written to."""
    got = _FORMS.get(key := (id(body.tris), yaw))
    if got is None or got._of[0].tris is not body.tris:
        if len(_FORMS) > 3000:
            _FORMS.clear()
        got = _FORMS[key] = Form(body, yaw)
    return got


class Ground:
    """What one surface of a supporter offers: heights a centimetre apart over it, and the height nothing may pass."""

    flat = None          # `free`'s reading of the bare board, kept while the board is the same

    def __init__(self, body: Body, z: float | None, head: float, lo, hi, pad: float = 0.0):
        self.zone = np.asarray(lo, float), np.asarray(hi, float)     # what is laid on; past it things may only hang over
        lo, hi = self.zone[0] - pad, self.zone[1] + pad
        self.lo = np.floor(np.asarray(lo) / CELL).astype(int)
        n = np.maximum(np.ceil(np.asarray(hi) / CELL).astype(int) - self.lo, 1)
        i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing="ij")
        xy = (np.stack([i, j], -1).reshape(-1, 2) + self.lo + 0.5) * CELL
        self.z = z
        self.roof = math.inf if not math.isfinite(head) else z + head
        top = float(body.hi[2]) + 0.05 if not math.isfinite(head) else self.roof - 0.02      # below a batten or a peg of the board above, as `ceil` is read
        ceil = np.full(tuple(n), self.roof)       # what hangs or reaches over each cell: a hook, a rail, a brace
        post = np.zeros(tuple(n), bool)
        if math.isfinite(self.roof):
            from . import fast
            T = body.tris
            lo_, hi_ = np.minimum(np.minimum(T[:, 0], T[:, 1]), T[:, 2]), np.maximum(np.maximum(T[:, 0], T[:, 1]), T[:, 2])
            a, b = self.lo * CELL, (self.lo + n) * CELL
            T = T[(lo_[:, 2] < self.roof - 0.02) & (hi_[:, 2] > z + 0.02) & (lo_[:, :2] < b).all(1) & (hi_[:, :2] >= a).all(1)]
            fast.lowest(T, CELL / 2, z + 0.02, self.roof - 0.02, CELL, self.lo, ceil)
            post = ceil < z + 0.06        # it stands on the board: its skin, for a ray let down inside it meets nothing
            from scipy import ndimage
            ceil = np.where(post, ceil, ndimage.minimum_filter(np.where(post, np.inf, ceil), 3))      # a thin brace misses a cell here and there
        start = np.where(post, top, np.minimum(ceil - 0.005, top)).ravel()
        t, _, nn = body.rays().cast(np.column_stack((xy, start)), (0.0, 0.0, -1.0), 1e3)
        h = np.where(np.isfinite(t), start - t, -np.inf)
        if z is not None:            # a board: what is under it is no part of it
            near = h[(h > z - 0.06) & (h < z + 0.03)]        # planks between two raised edges are the board, and the edges are not
            self.z = z = float(np.median(near)) if len(near) else z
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

    @classmethod
    def built(cls, cast, at, t, f, reach, head: float = 1.0, solid=None) -> "Ground":
        """A top built into the room (a sill, a counter, a ledge) as a surface: its heights read by rays let down in its
        own frame. `cast(origins, way, most)` asks the room's drawn triangles; `at` is a point on the top, `t` and `f`
        the ways along it and to its front, `reach` how far it goes: (back along, along, to the back, to the front). `solid`: the room's solid
        asked as `cast` is; a top bears only where it is solid within borne.DROP of what is drawn."""
        g = cls.__new__(cls)
        lo, hi = np.array([-reach[0], -reach[2]]), np.array([reach[1], reach[3]])
        g.zone, g.lo, g.z = (lo, hi), np.floor(lo / CELL).astype(int), float(at[2])
        n = np.maximum(np.ceil(hi / CELL).astype(int) - g.lo, 1)
        i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing="ij")
        uv = (np.stack([i, j], -1).reshape(-1, 2) + g.lo + 0.5) * CELL
        xy = np.asarray(at[:2]) + uv[:, :1] * t + uv[:, 1:] * f
        o = np.column_stack((xy, np.full(len(xy), g.z + 0.08)))
        dn, up = cast(o, [0.0, 0.0, -1.0], 1.0), cast(o, [0.0, 0.0, 1.0], head)
        g.h = (g.z + 0.08 - dn).reshape(n)
        g.ceil = (g.z + 0.08 + up).reshape(n)
        g.h[(np.abs(g.h - g.z) > 0.03)] = -np.inf
        if solid is not None:
            from .borne import DROP
            g.h[~(solid(np.column_stack((xy, g.h.ravel().clip(g.z - 0.03) + 0.05)), [0.0, 0.0, -1.0], 1.0) - 0.05 < DROP).reshape(n)] = -np.inf
        g.roof, g.shape, g.first = g.z + head, tuple(n), g.h.copy()
        return g

    def on_solid(self, body) -> None:
        """Only where the piece is solid under what is drawn does it bear anything: a rack modelled as boards and solid
        as one block, or a basket with no solid at all, lets fall what is laid there."""
        if getattr(body, "bears", None) is None:       # a shape of our own making, not a held piece
            return
        from .borne import DROP
        i, j = np.nonzero(np.isfinite(self.h) & (self.h < self.roof))
        if not len(i):
            return
        xy = (np.stack([i, j], -1) + self.lo + 0.5) * CELL
        fall = body.bears.reach(np.column_stack((xy, self.h[i, j] + 0.05)), (0.0, 0.0, -1.0), 10.0) - 0.05
        off = ~(fall < DROP)
        self.h[i[off], j[off]] = -np.inf
        self.first = self.h.copy()

    def whole(self) -> None:
        """The surface kept to the one slab its middle lies on, and its zone drawn in to that slab's own edges."""
        from scipy import ndimage
        named, n = ndimage.label(np.isfinite(self.h))
        if not n:
            return
        mid = tuple((np.array(self.shape) / 2).astype(int))
        k = named[mid] or int(np.bincount(named[named > 0]).argmax())
        on = named == k
        self.h[~on] = -np.inf
        self.first = self.h.copy()
        lo, hi = [], []
        for ax in (0, 1):
            share = on.sum(1 - ax)
            at = np.flatnonzero(share > 0.5 * share.max())
            lo.append((at[0] + self.lo[ax]) * CELL)
            hi.append((at[-1] + 1 + self.lo[ax]) * CELL)
        self.zone = (np.array(lo), np.array(hi))

    def free(self, f: Form) -> np.ndarray:
        """Every point of the surface the form can stand at, flat on the board and clear of all that is on it, a
        finger's breadth round it: found at once for the whole surface, before anything is put there."""
        from scipy import ndimage

        from . import fast
        if (np.array(f.n) > self.shape).any():
            return np.zeros((0, 2))
        z = self.z if self.z is not None else float(np.median(self.h[np.isfinite(self.h)]))
        if self.flat is None or self.flat[0] != z or self.flat[1] is not self.first:
            self.flat = (z, self.first, ndimage.binary_closing(np.pad(np.abs(self.first - z) < 0.012, 4), iterations=2)[4:-4, 4:-4])      # the joint between two planks is no hole
        whole = self.flat[2]
        bad = ~whole | (self.h > self.first + 0.002) | (self.ceil < z + f.tall + 0.005)
        if bad.all():
            return np.zeros((0, 2))
        m = ndimage.binary_fill_holes(f.mask)
        if not m.any():
            return np.zeros((0, 2))
        return (fast.fits(ndimage.binary_dilation(bad & np.isfinite(self.h)) | bad, m) + self.lo - f.lo) * CELL

    def drop(self, f: Form, at):
        """Where the form comes to rest with its origin at that plan point: (z, share of it borne, whether it
        stays), or None where it leaves the surface or meets what is over it."""
        o = np.floor(np.asarray(at) / CELL + 0.5).astype(int) + f.lo - self.lo
        e = o + f.n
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
        e = o + f.n
        H = self.h[o[0]:e[0], o[1]:e[1]]
        H[f.mask] = np.maximum(H[f.mask], f.over[f.mask] + z)


def nearest(g: Ground, body: Body, at, yaws, far: float = math.inf):
    """One thing at the free point of the surface nearest where it is wanted, turned the first of the ways it fits:
    [x, y, z, yaw], or None where the surface has no room for it."""
    for yaw in yaws:
        f = form(body, yaw)
        P = g.free(f)
        if not len(P):
            continue
        d = np.linalg.norm(P + f.mid * CELL + f.lo * CELL - np.asarray(at), axis=1)
        for k in np.argsort(d)[:200:20]:
            if d[k] > far:
                break
            got = g.drop(f, P[k])
            if got and got[2]:
                g.put(f, P[k], got[0])
                return [float(P[k][0]), float(P[k][1]), got[0] + 0.001, yaw]
    return None


def strew(g: Ground, items: list, tag, n: int, cover: float = 0.45, wants=(), most: int | None = None):
    """A surface as people leave it: first what is wanted at a point of it (`wants`: (items, point, yaw)), then up to
    `n` more in twos and threes, each at the free place nearest its group, until the free part is `cover` used.
    `most`: how many of one thing there are, where people have one or two of it and no heap (a craftsman's hammers). [(key, [x, y, z, yaw])]."""
    out, last = [], None
    lo, hi = g.zone
    open_ = float(np.isfinite(g.first).sum()) * CELL ** 2

    def used():
        return float((np.isfinite(g.h) & (g.h > g.first + 0.004)).sum()) * CELL ** 2 / max(open_, 1e-6)
    for k, (of, at, yaw) in enumerate(wants):
        for q in range(len(of)):         # the first of its shapes there is room for, from one of its own choice
            key, b = of[(int(number(tag, "want", k) * len(of)) + q) % len(of)]
            turn = number(tag, "want", k, "turn") * 360 if yaw is None else yaw + (number(tag, "want", k, "turn") - 0.5) * 20
            if p := nearest(g, b, at, (turn, turn + 90), 0.3):
                out.append((key, p))
                break
    group, left = None, 0
    for k in range(n):
        if used() > cover or not items:
            break
        if left <= 0:
            group, left = lo + (hi - lo) * [0.08 + 0.84 * number(tag, k, "x"), 0.12 + 0.76 * number(tag, k, "y")], 2 + int(number(tag, k, "group") * 2.99)
        order = sorted((q for q in items if not most or sum(o[0] == q[0] for o in out) < most), key=lambda q: (q[0] == last, number(tag, k, str(q[0]))))
        for key, b in order:
            turn = number(tag, k, "turn") * 360
            if p := nearest(g, b, group, (turn, turn + 90, turn + 45)):
                out.append((key, p))
                last = key
                break
        left -= 1
    return out


PITCH = 0.55         # metres of a counter one kind of goods takes
LANE = 0.37          # a top this deep again has a second row behind the first: bare stone behind one row is an empty stall
HANDFUL = 1.4        # a bowl or a heap of small things is more of them than a place of jars
SMALL = (0.34, 0.32) # across and tall: what is sold by the handful, out of a bowl, a basket or a tray, or a heap
HEAPED = 0.24        # across: what lies in a heap on the bare top where no vessel takes it


def show(g: Ground, items: list, vessels: list, tag, rate: float):
    """A selling top set out along its whole length, as a stall is: one kind after the other, no kind beside itself; what is
    sold by the handful in a bowl, a basket or a tray, or in a heap where none has room; what is larger two or three together; a deep
    top in two rows. `rate`: how many
    things to a metre of it (Skyrim's own stalls and shop counters: markets.py).
    [(key, [x, y, z, yaw], which of them it lies in or on, or None)]."""
    lo, hi = g.zone
    ax = int(hi[1] - lo[1] > hi[0] - lo[0])
    long, deep = float(hi[ax] - lo[ax]), float(hi[1 - ax] - lo[1 - ax])
    n, lanes = max(1, round(long / PITCH)), max(1, int(deep / LANE + 0.05))
    out, order = [], []
    for s in range(n * lanes):
        k, lane = divmod(s, lanes)
        want = int((s + 1) * rate * long / (n * lanes) + 0.5) - int(s * rate * long / (n * lanes) + 0.5)
        if want < 1 or not items:
            continue
        if not order:           # every kind has its place before any has a second
            order = sorted(range(len(items)), key=lambda q: number(tag, len(out), q, "kind"))
            if len(order) > 1 and out and items[order[0]][0] == out[-1][0]:
                order.append(order.pop(0))
        key, b = items[order.pop(0)]
        c = np.zeros(2)
        c[ax] = lo[ax] + long * (k + 0.5 + (0.12 if lane % 2 else -0.12) * (lanes > 1)) / n
        c[1 - ax] = lo[1 - ax] + deep * (lane + 0.5) / lanes + (number(tag, s, "in") - 0.5) * 0.12 / lanes
        size = b.hi - b.lo
        fits = [v for v in vessels if min((v[1].hi - v[1].lo)[:2]) > 1.35 * max(size[:2])] if max(size[:2]) <= SMALL[0] else []
        want_, p, inside = max(4, round(want * HANDFUL)), None, []
        turn = (90.0 if ax else 0.0) + (number(tag, s, "askew") - 0.5) * 24
        last = next((q[0] for q in reversed(out) if q[2] is None), None)
        if size[2] <= SMALL[1]:
            for vk, vb in sorted(fits, key=lambda v: (v[0] == last, number(tag, s, str(v[0])))):        # the first of them that takes it and the top has room for, and not the last one's like
                if (inside := heap(vessel(vb), [(key, b)], [tag, s], want_, over=1.1 * size[2])) and (p := nearest(g, vb, c, (turn, turn + 90), PITCH / 2)):
                    break
        if p and inside:
            own = len(out)
            out.append((vk, p, None))
            a = math.radians(p[3])
            out += [(key, [p[0] + x * math.cos(a) - y * math.sin(a), p[1] + x * math.sin(a) + y * math.cos(a), p[2] + z, yaw + p[3]], own) for _, (x, y, z, yaw) in inside]
            continue
        if max(size[:2]) > HEAPED or size[2] > HEAPED:
            for q in range(max(1, min(want, 3))):
                turn = number(tag, s, q, "turn") * 60 - 30
                if (p := nearest(g, b, c + (0 if not q else [(number(tag, s, q, "x") - 0.5) * 0.3, (number(tag, s, q, "y") - 0.5) * 0.3]), (turn, turn + 90), PITCH)) is None:
                    break
                out.append((key, p, None))
            continue
        half, whole = np.full(2, min(PITCH * 0.3, 1.6 * max(size[:2]))), hi - lo       # a heap: its foot no wider than makes two layers of it
        u, v = (c - half - lo) / whole, (c + half - lo) / whole
        own = len(out)
        out += [(*q, own if n_ else None) for n_, q in enumerate(heap(g, [(key, b)], [tag, s], want_, (max(u[0], 0), max(u[1], 0), min(v[0], 1), min(v[1], 1)), high=1.9 * size[2]))]
    for q in range(3 * n * lanes if items else 0):       # what is sold by the piece fills what is still bare
        if len(out) >= round(rate * long):
            break
        key, b = items[int(number(tag, q, "more") * len(items))]
        turn = number(tag, q, "more turn") * 360
        if p := nearest(g, b, lo + (hi - lo) * [number(tag, q, "more x"), number(tag, q, "more y")], (turn, turn + 90), PITCH):
            out.append((key, p, None))
    return out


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
    got = getattr(body, "_boards", None)
    if got is None:
        got = body._boards = _boards(body)
    if getattr(body, "bears", None) is not None:
        for g in got:       # the piece's own boards, asked of its solid once
            if not getattr(g, "asked", False):
                g.on_solid(body)
                g.asked = True
    out = []
    for g in got:       # each asker lays its own things on it
        c = copy.copy(g)
        c.h = g.h.copy()
        out.append(c)
    return [g for g in out if np.isfinite(g.h).any()]


def _boards(body: Body) -> list[Ground]:
    big = max((t.area for t in body.tops if t.z - float(body.lo[2]) <= HAND), default=0.0)
    out = []
    for t in body.tops:
        if t.area < 0.35 * big or t.head < 0.09 or t.z - float(body.lo[2]) > HAND or not _open(body, t):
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
    g = Ground(body, None, math.inf, body.lo[:2], body.hi[:2], pad=0.2)
    g.on_solid(body)
    return g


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
    f = form(body, yaw)
    got = g.drop(f, at)
    if got is None or not got[2] or (flat and got[1] < 0.55):
        return None
    g.put(f, at, got[0])
    return [float(at[0]), float(at[1]), got[0] + 0.001, yaw]


PUSH = 0.0, 0.02, 0.04, 0.07        # m: how far off the back of a board a thing is moved to where it stands clear


def row(g: Ground, items: list, tag, zone=None, fill: float = 1.0, turn: float = 0.0, untidy: float = 0.3,
        deep: int | None = None, layers: int = 1, most: int | None = None):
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
            miss, last = 0, None
            while along < end and miss < 40:
                left = [q for q in items if not most or sum(o[0] == q[0] for o in out) < most]
                if not left:
                    return out
                pick = [q for q in left if q[0] != last] or left       # no thing beside its twin where there is another that fits
                first, got = int(number(tag, layer, lane, k, "which") * len(pick)) % len(pick), None
                k += 1
                for key, b in [*pick[first:], *pick[:first], *(q for q in left if q not in pick)]:        # another where this one is too tall, too deep or too long
                    yaw = turn + (90.0 if ax else 0.0) + (number(tag, layer, lane, k, "turn") - 0.5) * 50 * untidy
                    f = form(b, yaw)
                    c = np.zeros(2)
                    c[ax] = along - f.lo[ax] * CELL
                    if c[ax] + (f.lo[ax] + f.n[ax]) * CELL > hi[ax] - RIM:
                        continue
                    back = side - f.lo[1 - ax] * CELL + number(tag, layer, lane, k, "in") * 0.02 * untidy
                    for on in PUSH:                  # off whatever stands along the back: a panel's rail, a string of beads
                        c[1 - ax] = back + on
                        if c[1 - ax] + (f.lo[1 - ax] + f.n[1 - ax]) * CELL > hi[1 - ax] + 0.004:
                            break
                        q = g.drop(f, c)
                        if q is not None and q[2] and (layer or (q[1] >= 0.6 and (g.z is None or q[0] + b.lo[2] <= g.z + 0.03))):
                            got = q
                            break
                    if got is not None:
                        break
                if got is None:
                    along += 0.02
                    miss += 1
                    continue
                g.put(f, c, got[0])
                out.append((key, [float(c[0]), float(c[1]), got[0] + 0.001, yaw]))
                last = key
                wide = max(wide, on + float(f.size[1 - ax]))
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


def heap(g: Ground, items: list, tag, n: int, zone=None, tries: int = 26, over: float = 0.12, high: float = math.inf):
    """Things let fall where they come lowest: a basket filled from its floor, a pile that spreads. A thing that
    would not stay, or would stand more than `over` proud of the vessel's rim, or higher than `high` over a top, is not laid."""
    lo, hi = _zone(g, zone)
    rim = float(g.first[np.isfinite(g.first)].max()) if np.isfinite(g.first).any() else 0.0
    out = []
    for k in range(n):
        first, best = int(number(tag, k, "which") * len(items)), None
        for w in range(min(len(items), 4)):      # another of the goods where this one has no room
            key, b = items[(first + w) % len(items)]
            for q in range(tries):
                if q % 4 == 0:
                    yaw = number(tag, k, q, "turn") * 360
                    f = form(b, yaw)
                c = lo + (hi - lo) * [number(tag, k, q, "x"), number(tag, k, q, "y")]
                if (c + f.lo * CELL < lo - 0.02).any() or (c + (f.lo + f.n) * CELL > hi + 0.02).any():
                    continue        # it would hang out over the side
                got = g.drop(f, c)
                if got is None or not got[2]:
                    continue
                if g.z is None and got[0] + f.tall > rim + over:
                    continue
                if g.z is not None and got[0] + f.tall > g.z + high:
                    continue
                if best is None or got[0] < best[0]:
                    best = (got[0], c, yaw, f)
            if best is not None:
                break
        if best is None:
            continue
        z, c, yaw, f = best
        g.put(f, c, z)
        out.append((key, [float(c[0]), float(c[1]), z + 0.001, yaw]))
    return out
