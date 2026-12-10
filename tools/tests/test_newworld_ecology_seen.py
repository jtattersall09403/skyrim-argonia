"""Seen, not only there: a small calm animal stands where the grass is lower than itself."""
import json

import numpy as np

from tools.newworld.ecology import grass as G, seen as S


def test_every_small_kind_has_a_measured_height_and_its_record_is_bound():
    b = json.loads((S.P.SRC / "bindings.json").read_text())["kinds"]
    for k, u in S.stands().items():
        assert 5 < u < 500 and b[k]["stands"]["record"] in b[k]["records"]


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


def test_a_places_country_is_judged_only_with_enough_of_a_kind_and_open_ground(tmp_path, monkeypatch):
    rows = [{"actor": "r", "kind": "marsh-rat", "region": "reg", "cell": [0, 0], "x": 100.0 + i, "y": 100.0,
             "hostile": False} for i in range(6)]
    (tmp_path / "cy+000.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(S.P, "place_clear", lambda out: ({}, set(), {"camp": {(0, 0)}}))
    monkeypatch.setattr(S, "stands", lambda: {"marsh-rat": 29})
    monkeypatch.setattr(S.G, "at", lambda x, y: np.full(np.shape(x), 70.0))       # every rat hidden
    monkeypatch.setattr(S.G, "cell", lambda cx, cy: np.full((33, 33), 70.0))      # and no open ground at all
    got = S.faults(tmp_path, {})
    assert [g for g in got if g.startswith("reg:")] and not [g for g in got if "country" in g]
    open_ = np.full((33, 33), 70.0)
    open_[:4, :] = 5.0                                                             # a tenth of the country open
    monkeypatch.setattr(S.G, "cell", lambda cx, cy: open_)
    assert [g for g in S.faults(tmp_path, {}) if g.startswith("camp's country")]
