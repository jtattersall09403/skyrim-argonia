"""tools/places/build.py drop_unreachable: a record's pieces nothing walks onto are emptied in place, so links into the
record by triangle index stay true."""
import numpy as np

from tools.navmesh import nvnm
from tools.places import build as B


def tri(v, e, flags=0):
    t = np.zeros(1, nvnm.TRI)
    t["v"], t["e"], t["flags"] = v, e, flags
    return t


def nav(fid, verts, tris, links=()):
    n = nvnm.Nvnm(1, (0, 0), None, np.array(verts, np.float32), np.concatenate(tris))
    n.links = np.array(list(links), nvnm.LINK) if links else np.zeros(0, nvnm.LINK)
    return {"fid": fid, "space": "exterior", "cell": [0, 0], "nv": n}


def scene():
    # record A: a lone triangle first (nothing links to it), then a triangle linked to record B
    a = nav(0xA, [[1000, 1000, 0], [1100, 1000, 0], [1000, 1100, 0], [0, 0, 0], [100, 0, 0], [0, 100, 0]],
            [tri([0, 1, 2], [-1, -1, -1]), tri([3, 4, 5], [0, -1, -1], nvnm.EDGE_LINK[0])], [(0, 0xB, 0)])
    b = nav(0xB, [[0, 0, 0], [100, 0, 0], [0, -100, 0]], [tri([0, 1, 2], [0, -1, -1], nvnm.EDGE_LINK[0])], [(0, 0xA, 1)])
    return [a, b]


def test_a_piece_nothing_walks_onto_is_emptied_where_it_stands():
    navs = scene()
    notes = B.drop_unreachable(navs, {"refs": []})
    a, b = navs
    t = a["nv"].tris
    assert len(t) == 2 and len(set(int(x) for x in t["v"][0])) == 1     # the lone triangle: one point, no area
    assert list(t["e"][0]) == [-1, -1, -1] and int(t["flags"][0]) == 0
    assert list(t["v"][1]) == [3, 4, 5]                                  # the linked triangle keeps its index
    assert int(b["nv"].links["tri"][0]) == 1                             # B's link into A is unchanged and still true
    assert any("emptied" in x for x in notes)


def test_a_piece_holding_a_stop_is_kept_and_named():
    navs = scene()
    notes = B.drop_unreachable(navs, {"refs": [{"kind": "marker", "pos": [1030, 1030, 0]}]})
    assert len(navs[0]["nv"].tris) == 2 and any("holds a stop" in x for x in notes)
