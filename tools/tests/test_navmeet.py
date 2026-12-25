"""Two places near each other, each cell between carried by one and joined to both (tools/places/navmeet.py)."""
import gzip
import json

import numpy as np

from tools.navmesh import nvnm
from tools.places import build as B
from tools.places import navmeet

C = 4096.0
W = 0x01000800


def _quad(cx, cuts=()):
    """A cell's floor as a fan of triangles: its west and east edges cut at `cuts` (heights along y) on the east side."""
    x0, x1 = cx * C, (cx + 1) * C
    east = [0.0, *cuts, C]
    verts = [[x0, 0, 0], [x0, C, 0]] + [[x1, y, 0] for y in east]
    tris = [(0, 2 + i, 3 + i) for i in range(len(east) - 1)] + [(0, 2 + len(east) - 1, 1)]
    t = np.zeros(len(tris), nvnm.TRI)
    t["v"], t["e"] = tris, -1
    for i in range(len(tris) - 1):
        t["e"][i][2], t["e"][i + 1][0] = i + 1, i
    return nvnm.Nvnm(W, (cx, 0), None, np.array(verts, np.float32), t)


def _row(cx, nv):
    n = {"fid": 0x01000100 + cx, "space": "exterior", "cell": [cx, 0], "nv": nv}
    return {"space": "exterior", "cell": [cx, 0], "doors": 0, **navmeet.row_of(n, W)}


def _joined(quads):
    navs = [{"fid": 0x01000100 + cx, "space": "exterior", "cell": [cx, 0], "nv": nv} for cx, nv in quads]
    B.join_seams(navs, 32.0)
    return {n["cell"][0]: _row(n["cell"][0], n["nv"]) for n in navs}


def _world(tmp_path):
    w = _joined([(x, _quad(x)) for x in range(4)])
    (tmp_path / "navm").mkdir()
    with gzip.open(tmp_path / "navm" / "cy+000.jsonl.gz", "wt") as f:
        for x, r in w.items():
            f.write(json.dumps({"x": x, "y": 0, "navm": r["record"]}) + "\n")
    return w


def _answered(rows):
    navs = {navmeet._fid(r["record"]): navmeet._nv(r["record"]) for r in rows}
    n = 0
    for f, nv in navs.items():
        for i, t in enumerate(nv.tris):
            for k in range(3):
                if t["flags"] & nvnm.EDGE_LINK[k]:
                    at = nv.links[t["e"][k]]
                    if int(at["navm"]) in navs:
                        o = navs[int(at["navm"])]
                        u = o.tris[int(at["tri"])]
                        assert any(u["flags"] & nvnm.EDGE_LINK[q] and int(o.links[u["e"][q]]["navm"]) == f
                                   and int(o.links[u["e"][q]]["tri"]) == i for q in range(3))
                        n += 1
    return n


def test_the_cells_between_two_places_are_carried_once_and_joined_to_both(tmp_path):
    w = _world(tmp_path)
    # a stands in cell 0 and made it and cell 1 again; b stands in cell 3 and made it, 2 and (its links alone) 1 again
    a = _joined([(0, _quad(0, (1000.0,))), (1, _quad(1)), (2, _quad(2))])
    b = _joined([(1, _quad(1)), (2, _quad(2, (3000.0,))), (3, _quad(3))])
    plans = {"a": [a[0], a[1], a[2]], "b": [b[1], b[2], b[3]]}
    got = navmeet.meet(plans, {"a": {(0, 0)}, "b": {(3, 0)}}, tmp_path, W)
    rows = {p: got.get(p, plans[p]) for p in plans}
    cells = [tuple(r["cell"]) for v in rows.values() for r in v]
    assert sorted(cells) == [(0, 0), (1, 0), (2, 0), (3, 0)]
    assert (2, 0) in {tuple(r["cell"]) for r in rows["b"]}          # b changed its floor there, a only its links
    assert _answered([r for v in rows.values() for r in v]) >= 8    # four joints or more, both ways
    assert w


def test_a_cell_two_places_stand_in_and_both_changed_is_left_to_the_writes_refusal(tmp_path):
    _world(tmp_path)
    a, b = {"cell": [1, 0], **_row(1, _quad(1, (1000.0,)))}, {"cell": [1, 0], **_row(1, _quad(1, (2000.0,)))}
    got = navmeet.meet({"a": [a], "b": [b]}, {"a": {(1, 0)}, "b": {(1, 0)}}, tmp_path, W)
    assert got == {}


def test_places_that_agree_are_not_touched(tmp_path):
    w = _world(tmp_path)
    assert navmeet.meet({"a": [w[0], w[1]], "b": [w[1], w[2]]}, {"a": {(0, 0)}, "b": {(2, 0)}}, tmp_path, W) == {}


def test_two_places_whose_rings_can_share_a_cell_are_read_together():
    """Calvian Waystation and Jal-Veesa stand four cells apart and both ship the cells between."""
    from tools.places import build as B
    assert navmeet.REACH >= 2 * B.NAV_RING
