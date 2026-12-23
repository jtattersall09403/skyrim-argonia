"""The kit's room lights go in as Skyrim's own, never more than six reaching a spot."""
import numpy as np
import pytest

from tools.places import kit_lights as K


def _day(x, y, watts=60, cool=True):
    return {"position": [x, y, 1.7], "color": [.8, .9, 1] if cool else [1, .9, .7], "watts": watts, "direction": [0, 1, -.3]}


def test_both_kits_forms_are_read():
    rec = {"lights": [_day(0, 0), _day(9, 0, cool=False), {"position": [0, 5, 2], "color": [1, .6, .3], "watts": 40},
                      {"kind": "flame", "at": [5, 5, 1.3], "strength": 1., "colour": [1, .56, .25]},
                      {"kind": "daylight", "at": [5, 9, 1.8], "strength": 1.3, "colour": [1, .87, .68]}]}
    assert [k for k, *_ in K.read(rec)] == ["cool", "warm", "lamp", "lamp", "warm"]


def test_no_spot_is_reached_by_more_than_six_and_a_pair_at_one_window_is_one():
    rng = np.random.default_rng(3)
    lights = [("lamp" if i % 2 else "cool", np.r_[rng.uniform(0, 9, 2), 1.7], 1.) for i in range(90)]
    out = K.chosen(lights)
    spots = np.stack(np.meshgrid(*[np.arange(0, 9.1, .5)] * 2, [1.7], indexing="ij"), -1).reshape(-1, 3)
    n = sum((np.linalg.norm(spots - p, axis=1) <= K.BASES[k][1] / K.UNITS).astype(int) for k, p in out)
    assert 4 <= n.max() <= 6
    assert len(K.chosen([("cool", np.array([0, 0, 1.7]), 1.), ("cool", np.array([0, .3, 1.8]), 9.)])) == 1


def test_a_light_the_room_has_already_stands_for_the_kits():
    there = [{"id": "x", "kind": "light", "base": "a", "pos": [0, 0, 1.7 * 70]}]
    rec = {"shell": "S", "lights": [_day(0, .2), _day(9, 0)]}
    got = K.rows(rec, "gideon", "S", there)
    assert [r["pos"][0] for r in got] == [630.0] and got[0]["base"] == "Skyrim.esm:0B9522"


@pytest.mark.parametrize("none", [{}, {"lights": []}])
def test_a_room_drawn_with_no_light_gets_none(none):
    assert K.rows({"shell": "S", **none}, "gideon", "S", []) == []
