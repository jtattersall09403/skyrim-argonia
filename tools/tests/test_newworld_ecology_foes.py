"""The way's encounters (tools/newworld/ecology/foes.py): reach, grouping, the number a leg wants, the friendly
clearance, and the placer's exceptions for an encounter row."""
from __future__ import annotations

import numpy as np

from tools.newworld.ecology import foes as F
from tools.newworld.ecology import place as P

U = 70.0


def _leg(m: float, way: str = "road") -> dict:
    return {"a": "a", "b": "b", "way": way, "pts": [(0.0, 0.0), (m * U, 0.0)], "km": m / 1000, "mn": 1}


def test_line_dist_is_metres_off_the_way():
    d = F.line_dist(np.array([50 * U, 50 * U]), np.array([10 * U, -3 * U]), _leg(100)["pts"]) / U
    assert np.allclose(d, [10, 3])


def test_encounters_group_within_reach(monkeypatch):
    monkeypatch.setattr(F, "reach_m", lambda rec: 36.0 if "Bandit" in rec else (7.0 if "Leech" in rec else None))
    acts = {"B@D1": {"src": "S:Bandit"}, "L@D1": {"src": "S:Leech"}, "K@D1": {"src": "S:Kotu"}}
    foes = [{"actor": "B@D1", "x": 100 * U, "y": 20 * U}, {"actor": "B@D1", "x": 103 * U, "y": 22 * U},   # one pair
            {"actor": "L@D1", "x": 300 * U, "y": 5 * U},                                                   # a ford
            {"actor": "L@D1", "x": 200 * U, "y": 20 * U},                                                  # out of reach
            {"actor": "K@D1", "x": 250 * U, "y": 1 * U}]                                                   # never attacks
    got = F.encounters_of(_leg(400), foes, acts)
    assert sorted(len(g) for g in got) == [1, 2]


def test_want_follows_skyrim_and_room(monkeypatch):
    monkeypatch.setattr(F, "roads", lambda: {"per_km_100m": {"median": 8.6}})
    monkeypatch.setattr(F, "clear_m", lambda: 69.0)
    monkeypatch.setattr(F, "_cells", lambda: {(c, 0): {"danger_band_id": "D1"} for c in range(-2, 40)})
    none = F.Near([])
    assert F.want(_leg(500), none) == 2                       # 4.3 hostiles a leg: two encounters
    assert F.want(_leg(1600), none) == 7                      # 13.8 hostiles: seven
    assert F.want(_leg(500, "water"), none) == 0              # a swim is not a road
    crowded = F.Near([(0.0, 0.0), (160 * U, 0.0)])
    assert F.want(_leg(160), crowded) == 0                    # no stretch beyond 69 m of the places


def test_near_holds_the_clearance():
    n = F.Near([(0.0, 0.0)])
    assert n.within(68 * U, 0.0, 69 * U) and not n.within(70 * U, 0.0, 69 * U)


def test_placer_lets_an_encounter_stand_in_held_ground_at_d1():
    o = {"id": "foes/x/pair/npc/1/0", "cell": [0, 0], "hostile": True, "x": 0.0, "y": 0.0}
    assert P.clear_faults(o, {(0, 0)}, {(0, 0)}, {(0, 0): [(10.0, 0.0)]}) == []
    o2 = dict(o, id="0,0/crocodile/0")
    assert P.clear_faults(o2, {(0, 0)}, set(), {}) != []
