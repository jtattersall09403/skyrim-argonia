"""Whether two shapes share space, from their real triangles: the one test the solver, the final proof and the
tests use.

Four ways two things are in one place, each found apart:
    crosses      an edge of one passes through a face of the other
    inside       one stands wholly within the other (its points see the other on five sides or all six)
    coincident   one stands where the other stands: its faces lie on the other's faces, looking the same way
    (touching, a face lying on a face that looks the other way, is contact: a cup on a table, a chest at a wall)
"""
from __future__ import annotations

import numpy as np

TOL = 0.012      # an edge this far through a face on both sides crosses it; a thing resting on a face does not
SIX = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], "f")


def pierce(e0, e1, tri, tol=TOL, within=None) -> int:
    """How many edges e0->e1 pass through a triangle with both ends at least tol off its plane. `within` (lo, hi):
    only where the edge passes through inside that box."""
    if not len(e0) or not len(tri):
        return 0
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    n = np.cross(b - a, c - a)
    ln = np.linalg.norm(n, axis=1)
    ok = ln > 1e-12
    a, b, c, n = a[ok], b[ok], c[ok], n[ok] / ln[ok][:, None]
    count = 0
    for s in range(0, len(e0), 512):
        p0, p1 = e0[s:s + 512], e1[s:s + 512]
        d0 = np.einsum("ijk,jk->ij", p0[:, None, :] - a[None], n)
        d1 = np.einsum("ijk,jk->ij", p1[:, None, :] - a[None], n)
        cand = (d0 * d1 < 0) & (np.minimum(np.abs(d0), np.abs(d1)) >= tol)
        if not cand.any():
            continue
        i, j = np.nonzero(cand)
        t = d0[i, j] / (d0[i, j] - d1[i, j])
        x = p0[i] + t[:, None] * (p1[i] - p0[i])
        v0, v1, v2 = c[j] - a[j], b[j] - a[j], x - a[j]
        d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
        d02, d12 = (v0 * v2).sum(1), (v1 * v2).sum(1)
        den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
        u, w = (d11 * d02 - d01 * d12) / den, (d00 * d12 - d01 * d02) / den
        hit = (u >= 0) & (w >= 0) & (u + w <= 1)
        if within is not None:
            hit &= ((x >= within[0]) & (x <= within[1])).all(1)
        count += int(hit.sum())
    return count


def edges(tri):
    return (np.concatenate([tri[:, 0], tri[:, 1], tri[:, 2]]), np.concatenate([tri[:, 1], tri[:, 2], tri[:, 0]]))


def crossing(ta, tb, tol=TOL, floor=None) -> int:
    """Edges of either mesh through a face of the other, within the space the two share. Two shapes that only
    touch (a cup's foot on a chest's top, two chests side by side) share a space with no depth, and nothing
    crosses in it. `floor`: what lies under this height is the face the thing rests on, and is not counted."""
    if not len(ta) or not len(tb):
        return 0
    pa, pb = ta.reshape(-1, 3), tb.reshape(-1, 3)
    alo, ahi, blo, bhi = pa.min(0), pa.max(0), pb.min(0), pb.max(0)
    lo, hi = np.maximum(alo, blo), np.minimum(ahi, bhi)
    deep = ((ahi - alo) > 4 * tol) & ((bhi - blo) > 4 * tol)   # along an axis both have depth in, a shared
    if (deep & (hi - lo <= 2 * tol)).any():                     # sliver is touching, not sharing
        return 0
    lo, hi = lo - tol, hi + tol
    if floor is not None:
        lo[2] = max(lo[2], floor)
    if (lo > hi).any():
        return 0
    a = ta[((ta.max(1) >= lo) & (ta.min(1) <= hi)).all(1)]
    b = tb[((tb.max(1) >= lo) & (tb.min(1) <= hi)).all(1)]
    if floor is not None:
        a, b = a[a[:, :, 2].max(1) > floor], b[b[:, :, 2].max(1) > floor]
    if not len(a) or not len(b):
        return 0
    return pierce(*edges(a), b, tol) + pierce(*edges(b), a, tol)


def through(tri, rays, tol=TOL, floor=None, box=None) -> int:
    """How many edges of the triangles pass through a face of the shape the rays are cast at, with both ends at
    least tol off that face (the same rule as `pierce`, asked of the ray caster: for a shape of many faces).
    `box` (lo, hi): only where the edge passes through inside it."""
    if not len(tri):
        return 0
    e0, e1 = edges(np.asarray(tri, float))
    d = e1 - e0
    ln = np.linalg.norm(d, axis=1)
    ok = ln > 2 * tol
    e0, d, ln = e0[ok], d[ok] / ln[ok][:, None], ln[ok]
    start = np.zeros(len(e0))
    live = np.arange(len(e0))
    count = 0
    for _ in range(4):   # a graze first and a true crossing after it: the ray goes on past the graze
        if not len(live):
            break
        t, _p, n = rays.cast(e0[live] + d[live] * start[live, None], d[live], ln[live] - start[live])      # no further than the edge goes
        hit = np.isfinite(t) & (t + start[live] < ln[live] - 1e-6)
        t = np.where(hit, t + start[live], 0.0)
        slope = np.abs(np.einsum("ij,ij->i", n, d[live]))
        deep = hit & (np.minimum(t, ln[live] - t) * slope >= tol)
        if floor is not None:
            deep &= (e0[live, 2] + d[live, 2] * t) > floor
        if box is not None:
            x = e0[live] + d[live] * t[:, None]
            deep &= ((x >= box[0]) & (x <= box[1])).all(1)
        count += int(deep.sum())
        go = hit & ~deep
        start[live[go]] = t[go] + 1e-4
        live = live[go]
    return count


def cross(a, b, floor=None, tol=TOL) -> int:
    """`crossing` for two posed things, asked of their ray casters (the same rule, for shapes of many faces)."""
    alo, ahi = a.box()
    blo, bhi = b.box()
    lo, hi = np.maximum(alo, blo), np.minimum(ahi, bhi)
    deep = ((ahi - alo) > 4 * tol) & ((bhi - blo) > 4 * tol)
    if (deep & (hi - lo <= 2 * tol)).any():
        return 0
    lo, hi = lo - tol, hi + tol
    if floor is not None:
        lo[2] = max(lo[2], floor)
    if (lo > hi).any():
        return 0
    ta, tb = a.tris(), b.tris()
    ta = ta[((ta.max(1) >= lo) & (ta.min(1) <= hi)).all(1)]
    tb = tb[((tb.max(1) >= lo) & (tb.min(1) <= hi)).all(1)]
    if not len(ta) or not len(tb):
        return 0
    return through(ta, b.rays(), tol, floor, (lo, hi)) + through(tb, a.rays(), tol, floor, (lo, hi))


def within(points, rays, reach: float = 6.0) -> int:
    """How many of the points stand inside the shape the rays are cast at: a point that meets it on five sides or
    all six."""
    p = np.ascontiguousarray(points, "f")
    if not len(p):
        return 0
    hit = np.zeros(len(p), int)
    for d in SIX:
        t = rays.reach(p, d, reach)
        hit += np.isfinite(t)
    return int((hit >= 5).sum())


def same_place(pa, na, tb_rays) -> int:
    """How many of a's surface points lie on b's surface with b's face looking the way a's does: one thing where
    another is. `pa` points, `na` their normals."""
    if not len(pa):
        return 0
    back = np.ascontiguousarray(pa - na * 0.006, "f")   # from just under a's own face, out along its normal
    t, _, ng = tb_rays.cast(back, np.ascontiguousarray(na, "f"), 0.012)
    return int((np.isfinite(t) & (np.einsum("ij,ij->i", ng, na) < -0.7)).sum())   # met from inside: b looks as a does


def shadow(a, b, most: int = 240) -> float:
    """The greater share of either thing's surface that has the other straight over it: one standing under the
    other (a crate in a desk's leg room)."""
    out = 0.0
    for x, y in ((a, b), (b, a)):
        p = x.points()
        p = p[np.linspace(0, len(p) - 1, min(len(p), most)).astype(int)]
        t = y.rays().reach(p, (0.0, 0.0, 1.0), 6.0)
        out = max(out, float(np.isfinite(t).mean()))
    return out


SUNK = 0.2           # a sack or a heap may lean on what stands by it: this much of either under or over the other, and it is in it
HEADROOM = 1.7        # m from the floor: a thing whose lowest part over another is higher is a roof to it, not its legs


def overhead(a, b, most: int = 120) -> float:
    """How high over the floor the lowest part of either thing that is straight over the other is."""
    out = np.inf
    for x, y in ((a, b), (b, a)):
        p = x.points()
        p = p[np.linspace(0, len(p) - 1, min(len(p), most)).astype(int)]
        t = y.rays().reach(p, (0.0, 0.0, 1.0), 6.0)
        k = np.isfinite(t)
        if k.any():
            out = min(out, float((p[k, 2] + t[k]).min() - min(x.box()[0][2], y.box()[0][2])))
    return out


MET: dict = {}        # two shapes as they stand to each other -> what `meets` said of them: a room is tried in rounds, most of it the same


def meets(a, b, resting: bool = False, soft: bool = False):
    """What two posed things share, or None: (kind, how many). `resting`: one stands on the other, so the face
    between them is not counted. `soft`: one of them is a cloth or a heap, which a thing may rest in."""
    alo, ahi = a.box()
    blo, bhi = b.box()
    if (alo > bhi + TOL).any() or (blo > ahi + TOL).any():
        return None
    got = MET.get(key := (a.key, b.key, resting, soft))
    if got is None:
        if len(MET) > 50_000:
            MET.clear()
        got = MET[key] = _meets(a, b, resting, soft), a.body.tris, b.body.tris       # the triangles, so that their ids stay theirs
    return got[0]


def _meets(a, b, resting: bool, soft: bool):
    alo, ahi = a.box()
    blo, bhi = b.box()
    if (alo > bhi + TOL).any() or (blo > ahi + TOL).any():
        return None
    floor = max(alo[2], blo[2]) + 0.02 if resting else None
    n = 0 if soft else cross(a, b, floor=floor)
    if n:
        return ("crosses", n)
    if not resting:   # one where the other is, before one within the other: the same shape twice is both
        from .geom import normals
        t = a.tris()
        c, nrm = t.mean(1), normals(t)
        ok = np.linalg.norm(nrm, axis=1) > 0.5
        pick = np.flatnonzero(ok)[np.linspace(0, ok.sum() - 1, min(int(ok.sum()), 200)).astype(int)] if ok.any() else []
        k = same_place(c[pick], nrm[pick], b.rays()) if len(pick) else 0
        if len(pick) and k > 0.5 * len(pick):
            return ("coincident", k)
    for x, y in (() if soft else ((a, b), (b, a))):
        p = x.points()
        p = p[np.linspace(0, len(p) - 1, min(len(p), 80)).astype(int)]
        k = within(p, y.rays())
        if k > 0.5 * len(p):
            return ("inside", k)
    return None
