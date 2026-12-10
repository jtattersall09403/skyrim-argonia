"""Seen, not only there: a small calm animal stands where the grass is lower than itself."""
import json

import numpy as np

from tools.newworld.ecology import grass as G, seen as S


def test_every_small_kind_has_a_measured_height_and_its_record_is_bound():
    b = json.loads((S.P.SRC / "bindings.json").read_text())["kinds"]
    for k, u in S.stands().items():
        assert 5 < u < 120 and b[k]["stands"]["record"] in b[k]["records"]


def test_grass_rows_give_a_blade_between_its_mesh_top_and_its_range():
    gr = json.loads(G.TABLE.read_text())["grasses"]
    assert all(v["zmax"] > 0 and 0 <= v["height_range"] <= 1 for v in gr.values())


class View:
    def __init__(self, ok):
        self._ok = ok

    def mask(self, r):
        return np.ones((32, 32), bool)

    def world(self, j, i):
        return i * 128.0, j * 128.0


def test_a_small_kind_is_put_on_open_ground_when_its_cell_has_some(monkeypatch):
    tall = np.full((32, 32), 150.0)
    tall[5, 5] = 10.0
    monkeypatch.setattr(S, "open_to", lambda v, u: tall < u)
    ok = np.ones((32, 32), bool)
    got = S.prefer(View(ok), {"kind": "marsh-turtle"}, ok, {"marsh-turtle": 58})
    assert got.sum() == 1 and got[5, 5]
    monkeypatch.setattr(S, "open_to", lambda v, u: np.zeros((32, 32), bool))
    assert not S.prefer(View(ok), {"kind": "marsh-turtle"}, ok, {"marsh-turtle": 58}).any()   # no open ground: none here
    assert S.prefer(View(ok), {"kind": "spike-ox"}, ok, {"marsh-turtle": 58}).all()       # a big kind: anywhere
