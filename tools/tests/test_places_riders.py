"""What rests on a moved piece moves with it (tools/places/riders.py)."""
import numpy as np

from tools.places import riders


def _box(lo, hi, n=None):
    g = [np.linspace(a, b, n or max(2, int(np.ceil((b - a) / 4)) + 1)) for a, b in zip(lo, hi)]
    return np.array([[x, y, z] for x in g[0] for y in g[1] for z in g[2]])


SHAPES = {"counter": ((-100, -30, 0), (100, 30, 90)), "blade": ((-40, -3, 0), (40, 3, 2)),
          "floor": ((-1000, -1000, -10), (1000, 1000, 0))}


def pts(r):
    lo, hi = SHAPES[r["base"]]
    return _box(lo, hi, 6 if r["base"] == "floor" else None) + np.asarray(r["pos"], float)


SOURCE = [{"id": "c", "base": "counter", "pos": [0, 0, 0]}, {"id": "b", "base": "blade", "pos": [0, 0, 91]},
          {"id": "f", "base": "floor", "pos": [0, 0, 0]}]


def test_a_ware_left_on_a_moved_counter_fails():
    bad = riders.left_behind(SOURCE, {"c": {"pos": [0, -100, 0]}}, pts)
    assert len(bad) == 1 and bad[0].startswith("b ")


def test_a_ware_moved_with_its_counter_passes_and_the_floor_never_rides():
    assert riders.left_behind(SOURCE, {"c": {"pos": [0, -100, 0]}, "b": {"pos": [0, -100, 91]}}, pts) == []


def test_a_ware_the_moved_counter_still_bears_passes():
    assert riders.left_behind(SOURCE, {"c": {"pos": [10, 0, 0]}}, pts) == []


def test_carry_gives_the_shifted_spot():
    got = []
    riders.left_behind(SOURCE, {"c": {"pos": [0, -100, 0]}}, pts, got)
    assert got == [("b", [0.0, -100.0, 91.0], "c")]


def test_a_thing_standing_beside_the_carrier_on_the_floor_is_no_rider():
    shapes = dict(SHAPES, pot=((0, -10, 0), (20, 10, 30)), burner=((-50, -20, -15), (0, 20, 40)))
    src = [{"id": "c", "base": "burner", "pos": [0, 0, 0]}, {"id": "p", "base": "pot", "pos": [1, 0, 0]}]

    def pts2(r):
        lo, hi = shapes[r["base"]]
        return _box(lo, hi) + np.asarray(r["pos"], float)
    assert riders.left_behind(src, {"c": {"pos": [300, 0, 0]}}, pts2) == []
