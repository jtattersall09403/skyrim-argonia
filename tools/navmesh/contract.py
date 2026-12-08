"""Navmesh contract checks, each a pure function over decoded meshes (objects with verts, tri, flags, edge, links, fk).

split_pieces: no walkable piece of a record that nothing links to (no edge link, no door).
stacked: two walkable triangles over each other in plan with less than STACK_GAP units between them (a note).
"""
from __future__ import annotations

import numpy as np

STACK_GAP = 64.0
WATER = 0x200
LINK_BITS = (1, 2, 4)


def pieces(n) -> list[list[int]]:
    """The pieces of one mesh (each a list of its triangles), joined by internal neighbour edges only, largest first."""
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
    groups: dict[int, list[int]] = {}
    for i in range(t):
        groups.setdefault(f(i), []).append(i)
    return sorted(groups.values(), key=len, reverse=True)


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


WALKABLE = 4415.0   # units^2: a piece smaller than the smallest 1% of Skyrim.esm's linked exterior pieces is a scrap


def piece_area(n, p) -> float:
    v = np.asarray(n.verts, float)[np.asarray(n.tri)[p]]
    u, w = v[:, 1, :2] - v[:, 0, :2], v[:, 2, :2] - v[:, 0, :2]
    return float(np.abs(u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]).sum() / 2)


def unreachable_pieces(n) -> list[tuple[list[int], float]]:
    """unreachable(), each piece as its triangles: [(triangles, area)]."""
    ps = pieces(n)
    if len(ps) < 2:
        return []
    doors = {int(d[0]) for d in getattr(n, "doors", []) or []}
    out = []
    for p in ps:
        if any(int(n.flags[i]) & LINK_BITS[k] for i in p for k in range(3)) or doors & set(p):
            continue
        a = piece_area(n, p)
        if a >= WALKABLE:
            out.append((p, a))
    return out


def unreachable(n) -> list[tuple[int, float]]:
    """The pieces of a record a person cannot reach: of walkable size (WALKABLE) with no edge link out of the record
    and no door triangle, the record holding other ground (a record that is one piece is the record itself: islands of
    Skyrim's own are whole records). [(triangles, area)], largest first."""
    ps = pieces(n)
    if len(ps) < 2:
        return []
    doors = {int(d[0]) for d in getattr(n, "doors", []) or []}
    out = []
    for p in ps:
        if any(int(n.flags[i]) & LINK_BITS[k] for i in p for k in range(3)) or doors & set(p):
            continue
        a = piece_area(n, p)
        if a >= WALKABLE:
            out.append((len(p), a))
    return out


def split_pieces(navs: dict) -> list[str]:
    """Walkable ground no person can reach: a piece with no link and no door (pieces that are linked, and scraps, are
    no finding: Skyrim's own data ships multi-piece records)."""
    bad = []
    for n in navs.values():
        u = unreachable(n)
        if u:
            bad.append(f"{n.fk}: {len(u)} piece(s) of walkable ground with no edge link and no door, nobody can reach "
                       f"them ({', '.join(f'{t} triangles, {a:.0f} units2' for t, a in u[:6])})")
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
    """The triangle's plane height at (x, y), by Cramer's rule in plain floats: a numpy solve a call took 18 s of the
    1.3 million a Helstrom check makes (2026-12-08)."""
    a, b, c = tri
    m00, m01, m10, m11 = float(b[0] - a[0]), float(c[0] - a[0]), float(b[1] - a[1]), float(c[1] - a[1])
    det = m00 * m11 - m01 * m10
    if abs(det) < 1e-9:
        return float((a[2] + b[2] + c[2]) / 3)
    rx, ry = float(x - a[0]), float(y - a[1])
    u, v = (rx * m11 - m01 * ry) / det, (m00 * ry - m10 * rx) / det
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
            ta = tuple(tuple(map(float, p)) for p in c[a])   # plain floats: numpy scalars cost the loop its time
            for b in hit:
                g = _overlap_gap(ta, tuple(tuple(map(float, p)) for p in c[b]))
                if g is not None and g < STACK_GAP:
                    bad.append(f"{n.fk}: tris {int(dry[a])} and {int(dry[b])} overlap in plan with only {g:.0f} units "
                               f"between them (an actor cannot stand between; limit {STACK_GAP:.0f})")
    return bad


def split_and_stack(fk, n, held: set | None = None) -> tuple[list[str], list[str]]:
    """A place's mesh n: a piece of walkable ground nothing reaches (no link, no door) that holds something of the
    place (`held`: the triangles under its stops, patrol points, markers, furniture, door arrivals, streets, walks and
    quest spots) is a finding, a placement on unreachable ground; one with nothing on it is a note, left as it is, as
    Skyrim leaves its own 2,293 unlinked pieces (nothing paths there either way). Stacked pairs are notes only:
    Skyrim.esm ships them (3% of interior records, half of them 0 to 7 units apart)."""
    held = held or set()
    bad, notes = [], []
    for p, a in unreachable_pieces(n):
        on = [t for t in p if t in held]
        if on:
            what = sorted({held[t] for t in on}) if isinstance(held, dict) else []
            bad.append(f"{fk}: a placement on unreachable ground: a piece of {len(p)} triangles ({a:.0f} units2) holds "
                       f"{'; '.join(what[:4]) if what else 'something of the place'}, and nothing links to it "
                       f"(no edge link, no door)")
        else:
            notes.append(f"navmesh {fk}: a piece of {len(p)} triangles ({a:.0f} units2) nothing reaches, with nothing on it (left as Skyrim leaves its own)")
    stack = stacked({fk: n})
    if stack:
        notes.append(f"navmesh {fk}: {len(stack)} stacked pair(s) of walkable triangles (as Skyrim's own meshes hold)")
    return bad, notes
