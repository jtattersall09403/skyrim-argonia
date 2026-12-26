"""A thing that stands where nothing may goes to the nearest free place (tools/places/placing/moved.py)."""
import types

import numpy as np

from tools.places import rooms_rest
from tools.places.placing import moved


def block(x, y, w, d, h=60.0):
    g = [np.arange(-s / 2, s / 2 + 1.5, 1.5) for s in (w, d)]
    return np.array([[x + a, y + b, c] for a in g[0] for b in g[1] for c in np.arange(0, h, 4.0)])


def test_the_nearest_free_place_is_found_from_the_shapes_themselves():
    """An L of wall: a square chest goes into its open corner, which the L's bounding box covers."""
    ell = np.concatenate((block(0, 40, 200, 10), block(-95, 0, 10, 90)))
    chest = block(0, 40, 30, 30)
    got = moved.free(chest, ell, reach=120)
    assert len(got) and abs(np.hypot(*got[0]) - 17) < 6 and (np.diff(np.hypot(*got.T)) >= 0).all()
    at = chest[:, :2] + got[0]
    near = np.abs(at[:, None] - ell[None, ::7, :2]).max(2).min()
    assert near >= 0 and (at[:, 1].max() < 39 or at[:, 1].min() > 41)


def test_a_thing_may_stand_under_what_hangs_over_it():
    over = block(0, 0, 200, 200) + [0, 0, 90]
    assert np.hypot(*moved.free(block(0, 0, 30, 30), over)[0]) <= moved.CELL * 1.5


def test_it_goes_with_its_goods_and_only_where_the_judge_finds_nothing_new(monkeypatch):
    refs = {i: dict(id=i, pos=[0.0, 0.0, z], rot=[0, 0, 0]) for i, z in (("LAY1", 0.0), ("LAY2", 40.0))}
    sc = types.SimpleNamespace(space="Room", refs=refs, pieces=[])
    monkeypatch.setattr(moved, "places", lambda s, i, **_: ({"LAY1", "LAY2"}, [np.array([10.0, 0.0]), np.array([20.0, 0.0]), np.array([30.0, 0.0])]))
    monkeypatch.setattr(moved, "beside", lambda s, ids, far: set(ids))
    monkeypatch.setattr(rooms_rest, "after", lambda s, ops: {o["ref"]["id"]: o["ref"]["pos"][0] for o in ops if o["op"] == "ref.add"})
    says = {10.0: [dict(id="LAY1", rule="use", into="x")], 20.0: [dict(id="LAY9", rule="use", into="LAY1")], 30.0: []}
    ops, far = moved.one(sc, "LAY1", lambda v, only=None: says[v["LAY1"]], set())
    assert {o["ref"]["id"]: o["ref"]["pos"] for o in ops if o["op"] == "ref.add"} == {"LAY1": [30.0, 0.0, 0.0], "LAY2": [30.0, 0.0, 40.0]}
    assert abs(far - 30 / 70) < 1e-9
    assert moved.one(sc, "LAY1", lambda v, only=None: says[10.0], set()) is None
    assert moved.one(sc, "LAY1", lambda v, only=None: [], set(), still=lambda ops: False) is None
