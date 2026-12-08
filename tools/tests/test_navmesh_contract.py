"""tools/navmesh/contract.py: split pieces, stacked triangles and the index limit, each on a good and a bad hand-made mesh."""
from types import SimpleNamespace as NS

import numpy as np

from tools.navmesh import contract as K


def mesh(fk, verts, tris, links=()):
    """tris: (v0, v1, v2, e0, e1, e2, flags)."""
    return NS(fk=fk, verts=np.array(verts, float), tri=np.array([t[:3] for t in tris]), edge=np.array([t[3:6] for t in tris]),
              flags=np.array([t[6] for t in tris]), links=list(links))


def square(fk, z=0.0, extra=0.0):
    """A square of two triangles at height z; with `extra`, a second square `extra` units above it."""
    v = [[0, 0, z], [100, 0, z], [100, 100, z], [0, 100, z]]
    t = [(0, 1, 2, -1, -1, 1, 0), (0, 2, 3, 0, -1, -1, 0)]
    if extra:
        v += [[0, 0, z + extra], [100, 0, z + extra], [100, 100, z + extra], [0, 100, z + extra]]
        t += [(4, 5, 6, -1, -1, 3, 0), (4, 6, 7, 2, -1, -1, 0)]
    return mesh(fk, v, t)


def test_split_flags_walkable_ground_nothing_links_to():
    assert K.split_pieces({"a": square("a")}) == []                       # one piece: the record itself
    # a linked square and a walkable triangle (5,000 units2) with no link: the triangle is unreachable
    v = [[0, 0, 0], [100, 0, 0], [100, 100, 0], [0, 100, 0], [500, 0, 0], [600, 0, 0], [600, 100, 0]]
    t = [(0, 1, 2, 0, -1, 1, 1), (0, 2, 3, 0, -1, -1, 0), (4, 5, 6, -1, -1, -1, 0)]
    out = K.split_pieces({"b": mesh("b", v, t, [(0, "x", 0)])})
    assert len(out) == 1 and "b:" in out[0] and "1 piece(s)" in out[0]
    # the same with the lone piece a scrap (50 units2): no finding
    v2 = v[:4] + [[500, 0, 0], [510, 0, 0], [510, 10, 0]]
    assert K.split_pieces({"c": mesh("c", v2, t, [(0, "x", 0)])}) == []
    # the lone piece linked out of the record: no finding
    t3 = t[:2] + [(4, 5, 6, 1, -1, -1, 1)]
    assert K.split_pieces({"d": mesh("d", v, t3, [(0, "x", 0), (0, "y", 0)])}) == []


def link_pair(gap):
    """a's edge (0,0)-(100,0) linked to b's edge, which meets it exactly or `gap` units off in x."""
    a = mesh("a", [[0, 0, 0], [100, 0, 0], [0, 100, 0]], [(0, 1, 2, 0, -1, -1, 1)], [(0, "b", 0)])
    b = mesh("b", [[100 + gap, 0, 0], [gap, 0, 0], [gap, -100, 0]], [(0, 1, 2, 0, -1, -1, 1)], [(0, "a", 0)])
    return {"a": a, "b": b}


def test_stack_good_and_bad():
    assert K.stacked({"g": square("g")}) == []
    assert K.stacked({"g": square("g", extra=200)}) == []          # a floor and the one above: room to stand
    bad = square("s", extra=30)
    out = K.stacked({"s": bad})
    assert out and "30 units" in out[0]
    bad.flags = np.array([0, 0, K.WATER, K.WATER])
    assert K.stacked({"s": bad}) == []                             # water triangles are not walked


def test_size_limit_good_and_bad():
    import numpy as np
    ok = NS(fk="ok", tri=np.zeros((10, 3)), verts=np.zeros((10, 3)))
    big = NS(fk="big", tri=np.zeros((K.INDEX_MAX + 1, 3)), verts=np.zeros((10, 3)))
    assert K.size_limit({"ok": ok}) == []
    assert len(K.size_limit({"big": big})) == 1


def two_pieces(fk):
    v = [[0, 0, 0], [100, 0, 0], [100, 100, 0], [0, 100, 0], [500, 0, 0], [600, 0, 0], [600, 100, 0]]
    return mesh(fk, v, [(0, 1, 2, -1, -1, 1, 0), (0, 2, 3, 0, -1, -1, 0), (4, 5, 6, -1, -1, -1, 0)])


def test_unreachable_ground_fails_only_where_the_place_stands_something_on_it():
    # two pieces with no link: nothing on them is a note; a stop on the small one is a placement on unreachable ground
    bad, notes = K.split_and_stack("w", two_pieces("w"))
    assert bad == [] and len(notes) == 2 and all("nothing on it" in x for x in notes)
    bad, notes = K.split_and_stack("w", two_pieces("w"), {2})
    assert len(bad) == 1 and "a placement on unreachable ground" in bad[0] and len(notes) == 1
    bad, _ = K.split_and_stack("w", two_pieces("w"), {2: "stop p.cook at [550, 30]"})
    assert "stop p.cook at [550, 30]" in bad[0]   # the finding names what stands there, and where


def test_a_planes_height_by_cramers_rule_is_numpys_solve():
    """2026-12-08: a numpy solve a point took 18 s of Helstrom's navmesh check; the plain-float rule gives the same."""
    import numpy as np
    from tools.navmesh import contract as K
    rng = np.random.default_rng(3)
    for _ in range(200):
        tri = rng.uniform(-5000, 5000, (3, 3))
        x, y = rng.uniform(-5000, 5000, 2)
        a, b, c = tri
        m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        u, v = np.linalg.solve(m, [x - a[0], y - a[1]])
        want = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
        assert abs(K._z_at(tuple(map(tuple, tri)), x, y) - want) <= 1e-6 * max(1.0, abs(want))
