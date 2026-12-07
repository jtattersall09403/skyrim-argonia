"""tools/places/reach.py on a made-up mesh: two squares joined by a shared edge, one island apart."""
from types import SimpleNamespace as NS

import numpy as np

from tools.places import reach as R


def nav(fk, verts, tris, edges, doors=()):
    return NS(fk=fk, space="exterior", verts=np.array(verts, float), tri=np.array(tris), flags=np.zeros(len(tris), int),
              edge=np.array(edges), links=[], doors=list(doors))


def test_connected_and_cut_off():
    # tris 0,1 share an edge; tri 2 stands apart
    n = nav("m", [[0, 0, 0], [100, 0, 0], [0, 100, 0], [100, 100, 50], [1000, 0, 0], [1100, 0, 0], [1000, 100, 0]],
            [[0, 1, 2], [1, 3, 2], [4, 5, 6]], [[-1, 1, -1], [-1, -1, 0], [-1, -1, -1]])
    navs = {"m": n}
    r = R.solve(navs, {}, ("m", 0), ("m", 1))
    assert r["yes"] and r["tris"] == 2 and r["length"] > 0 and r["steep"][0] > 0
    r = R.solve(navs, {}, ("m", 0), ("m", 2))
    assert not r["yes"] and r["island"] == [("m", 0), ("m", 1)]
