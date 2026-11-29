"""tools/navmesh/contract.py: split pieces, portal gaps and stacked triangles, each on a good and a bad hand-made mesh."""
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


def test_split_good_and_bad():
    assert K.split_pieces({"a": square("a")}) == []
    v = [[0, 0, 0], [100, 0, 0], [100, 100, 0], [0, 100, 0], [500, 0, 0], [600, 0, 0], [600, 100, 0]]
    t = [(0, 1, 2, -1, -1, 1, 0), (0, 2, 3, 0, -1, -1, 0), (4, 5, 6, -1, -1, -1, 0)]
    out = K.split_pieces({"b": mesh("b", v, t)})
    assert len(out) == 1 and "b:" in out[0] and "[2, 1]" in out[0]


def link_pair(gap):
    """a's edge (0,0)-(100,0) linked to b's edge, which meets it exactly or `gap` units off in x."""
    a = mesh("a", [[0, 0, 0], [100, 0, 0], [0, 100, 0]], [(0, 1, 2, 0, -1, -1, 1)], [(0, "b", 0)])
    b = mesh("b", [[100 + gap, 0, 0], [gap, 0, 0], [gap, -100, 0]], [(0, 1, 2, 0, -1, -1, 1)], [(0, "a", 0)])
    return {"a": a, "b": b}


def test_portal_good_and_bad():
    good = link_pair(0.0)
    assert K.portal_gaps({"a": good["a"]}, good) == []
    assert K.portal_gaps({"a": link_pair(10.0)["a"]}, link_pair(10.0)) == []     # inside the 16 units
    bad = link_pair(40.0)
    out = K.portal_gaps({"a": bad["a"]}, bad)
    assert len(out) == 1 and "40 units" in out[0]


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
