"""build.cut_navmesh: a cut copy keeps the source's own walking mesh inside its box, renumbered, its ties out cut."""
import numpy as np

from tools.navmesh import nvnm
from tools.places import build


def _mesh(verts, tris, edges, flags=None, links=(), cover=()):
    t = np.zeros(len(tris), nvnm.TRI)
    for i, (v, e) in enumerate(zip(tris, edges)):
        t["v"][i], t["e"][i] = v, e
        t["flags"][i] = (flags or [0] * len(tris))[i]
    return {"verts": np.asarray(verts, float), "tris": t, "links": list(links), "cover": np.asarray(cover, "<i2")}


def test_a_strip_cut_to_its_box_keeps_the_inside_triangles_joined():
    # four triangles along X: 0 and 1 centred inside x <= 150, 2 straddles the edge centred past it, 3 beyond it
    verts = [(0, 0, 0), (0, 100, 0), (100, 0, 0), (100, 100, 0), (200, 0, 0), (200, 100, 0), (300, 0, 0), (300, 100, 0)]
    tris = [(0, 2, 1), (1, 2, 3), (2, 6, 3), (6, 7, 3)]
    edges = [(-1, 1, -1), (0, 2, -1), (-1, 3, 1), (-1, -1, 2)]
    m = _mesh(verts, tris, edges, cover=[1, 3])
    got = build.cut_navmesh({"A": m}, {"box": [-10, -10, 150, 110]})
    t = got["A"]["tris"]
    assert len(t) == 2 and [list(x) for x in t["v"]] == [[0, 2, 1], [1, 2, 3]]
    assert list(t["e"][0]) == [-1, 1, -1] and list(t["e"][1]) == [0, -1, -1]   # the tie to the cut-away one dropped
    assert list(got["A"]["cover"]) == [1]
    assert build.nav_islands(got) == 1


def test_a_link_into_a_triangle_cut_away_is_opened_and_one_kept_is_renumbered():
    verts = [(0, 0, 0), (0, 100, 0), (100, 0, 0), (900, 0, 0), (900, 100, 0), (950, 0, 0)]
    link = nvnm.EDGE_LINK[1]
    a = _mesh(verts, [(0, 2, 1), (3, 5, 4)], [(-1, 0, -1), (-1, -1, -1)], flags=[link, 0],
              links=[(0, "B", 1)])
    b = _mesh(verts, [(3, 5, 4), (0, 2, 1)], [(-1, -1, -1), (-1, -1, -1)])
    got = build.cut_navmesh({"A": a, "B": b}, {"box": [-10, -10, 200, 200]})
    assert got["A"]["links"] == [(0, "B", 0)] and got["A"]["tris"]["e"][0][1] == 0
    assert build.nav_islands(got) == 1
    gone = build.cut_navmesh({"A": a, "B": b}, {"box": [-10, -10, 120, 120]} | {"box": [800, -10, 1000, 200]})
    assert not gone["A"]["links"] and not (gone["A"]["tris"]["flags"][0] & link)
