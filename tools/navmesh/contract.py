"""Navmesh contract checks, each a pure function over decoded meshes (objects with verts, tri, flags, edge, links, fk).

split_pieces: a NAVM record is one connected piece (separate pieces are separate records joined by NAVI islands).
portal_gaps: an edge link's two edges meet end to end (within PORTAL_TOL units, 3D).
stacked: two walkable triangles over each other in plan with less than STACK_GAP units between them.
"""
from __future__ import annotations

import numpy as np

PORTAL_TOL = 16.0
STACK_GAP = 64.0
WATER = 0x200
LINK_BITS = (1, 2, 4)


def components(n) -> list[int]:
    """Sizes (triangles) of the pieces of one mesh, joined by internal neighbour edges only, largest first."""
    t = len(n.tri)
    lab = list(range(t))

    def f(i):
        while lab[i] != i:
            lab[i] = lab[lab[i]]
            i = lab[i]
        return i
    for i in range(t):
        for k in range(3):
            e = int(n.edge[i][k])
            if 0 <= e < t and not int(n.flags[i]) & LINK_BITS[k]:
                a, b = f(i), f(e)
                if a != b:
                    lab[max(a, b)] = min(a, b)
    sizes: dict[int, int] = {}
    for i in range(t):
        r = f(i)
        sizes[r] = sizes.get(r, 0) + 1
    return sorted(sizes.values(), reverse=True)


INDEX_MAX = 32767   # a NAVM's triangle and vertex indices are signed 16-bit (-1 is "no link")


def size_limit(navs: dict) -> list[str]:
    """A record past the format's index range cannot be written whole (Skyrim's own largest is 3,342 triangles)."""
    bad = []
    for n in navs.values():
        nt, nv = len(n.tri), len(n.verts)
        if nt > INDEX_MAX or nv > INDEX_MAX:
            bad.append(f"{n.fk}: {nt} triangles and {nv} vertices, past the 16-bit index range {INDEX_MAX}: split the record")
    return bad


def split_pieces(navs: dict) -> list[str]:
    bad = []
    for n in navs.values():
        s = components(n)
        if len(s) > 1:
            bad.append(f"{n.fk}: {len(s)} disconnected pieces in one navmesh record (triangles {s}); a second piece is "
                       f"unreachable, give it its own record")
    return bad


def portal_gaps(mine: dict, navs: dict) -> list[str]:
    """Links from our meshes whose two edges' end points are not within PORTAL_TOL (the nearer pairing of the ends)."""
    bad = []
    for n in mine.values():
        for i in range(len(n.tri)):
            for k in range(3):
                if not int(n.flags[i]) & LINK_BITS[k]:
                    continue
                e = int(n.edge[i][k])
                if not 0 <= e < len(n.links):
                    continue
                _, tgt, tt = n.links[e]
                o = navs.get(tgt)
                if o is None or not 0 <= tt < len(o.tri):
                    continue
                a, b = n.verts[n.tri[i][k]], n.verts[n.tri[i][(k + 1) % 3]]
                best = None
                for q in range(3):
                    if int(o.flags[tt]) & LINK_BITS[q]:
                        j = int(o.edge[tt][q])
                        if 0 <= j < len(o.links) and o.links[j][1] == n.fk and o.links[j][2] == i:
                            c, d = o.verts[o.tri[tt][q]], o.verts[o.tri[tt][(q + 1) % 3]]
                            g = min(max(np.linalg.norm(a - c), np.linalg.norm(b - d)),
                                    max(np.linalg.norm(a - d), np.linalg.norm(b - c)))
                            best = g if best is None else min(best, g)
                if best is not None and best > PORTAL_TOL:
                    bad.append(f"{n.fk}: tri {i} links {tgt} tri {tt}, but the edges' end points are {best:.0f} units "
                               f"apart (limit {PORTAL_TOL:.0f})")
    return bad


def _clip(poly, a, b):
    """Sutherland-Hodgman: poly (list of xy) clipped to the left of a->b."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if sp >= 0:
            out.append(p)
        if (sp > 0 > sq) or (sp < 0 < sq):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def _z_at(tri, x, y):
    a, b, c = tri
    m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]], float)
    if abs(np.linalg.det(m)) < 1e-9:
        return float((a[2] + b[2] + c[2]) / 3)
    u, v = np.linalg.solve(m, [x - a[0], y - a[1]])
    return float(a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]))


def _ccw(t):
    a, b, c = t
    return t if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) >= 0 else (a, c, b)


def _overlap_gap(ta, tb):
    """The smallest vertical gap over the plan overlap of two triangles; None when they share no area."""
    ta, tb = _ccw(ta), _ccw(tb)
    poly = [(p[0], p[1]) for p in ta]
    for i in range(3):
        poly = _clip(poly, tb[i], tb[(i + 1) % 3])
        if not poly:
            return None
    m = len(poly)
    area = 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % m][1] - poly[(i + 1) % m][0] * poly[i][1] for i in range(m)))
    if area < 1.0:
        return None
    pts = poly + [(sum(p[0] for p in poly) / m, sum(p[1] for p in poly) / m)]
    return min(abs(_z_at(ta, x, y) - _z_at(tb, x, y)) for x, y in pts)


def stacked(navs: dict) -> list[str]:
    bad = []
    for n in navs.values():
        v = np.asarray(n.verts, float).reshape(-1, 3)
        t = np.asarray(n.tri, int).reshape(-1, 3)
        dry = np.flatnonzero((np.asarray(n.flags, int) & WATER) == 0)
        if len(dry) < 2:
            continue
        c = v[t[dry]]                      # (m, 3, 3)
        lo, hi = c[:, :, :2].min(axis=1), c[:, :, :2].max(axis=1)
        for a in range(len(dry) - 1):
            hit = np.flatnonzero((lo[a + 1:, 0] < hi[a, 0]) & (hi[a + 1:, 0] > lo[a, 0])
                                 & (lo[a + 1:, 1] < hi[a, 1]) & (hi[a + 1:, 1] > lo[a, 1])) + a + 1
            for b in hit:
                g = _overlap_gap(tuple(c[a]), tuple(c[b]))
                if g is not None and g < STACK_GAP:
                    bad.append(f"{n.fk}: tris {int(dry[a])} and {int(dry[b])} overlap in plan with only {g:.0f} units "
                               f"between them (an actor cannot stand between; limit {STACK_GAP:.0f})")
    return bad
