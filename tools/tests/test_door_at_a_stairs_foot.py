"""A door at the foot of a stair steps out at the stair's head: the floor before the leaf is what it stands on."""
import types

import numpy as np

from tools.places.look import geom


def report(monkeypatch, floor):
    monkeypatch.setattr(geom.shape, "posed", lambda p: types.SimpleNamespace(low=lambda: 5.0))
    monkeypatch.setattr(geom, "support_under", lambda pieces, x, y, z, *a: "pit" if floor and y > 0 and y < 150 else None)
    ground = types.SimpleNamespace(height=lambda x, y: 156.0 if y > 300 else -300.0)
    p = dict(id="d", m=np.eye(4), lo=[-20, -2, 0], door={"arrival": [0, 400, 158]})
    return geom.door_report(p, ground, [], {})


def test_the_pit_floor_before_the_leaf_holds_it(monkeypatch):
    assert report(monkeypatch, True)["walkable"]


def test_a_door_with_nothing_before_it_still_fails(monkeypatch):
    assert not report(monkeypatch, False)["walkable"]
