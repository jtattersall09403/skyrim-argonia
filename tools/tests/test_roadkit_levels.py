"""The kit roads' level lines and the bed layer (tools/newworld/roadkit.py, tools/newworld/world/patches.py)."""
import json

import numpy as np
import pytest

from tools.newworld import roadkit as rk
from tools.newworld.world import patches


def test_level_spine_marks_spans_and_world_frame():
    L = {"origin": [1000.0, 2000.0], "water_units": 10.0,
         "stations": [[0, 0, 1.0], [10, 0, 1.0], [20, 0, 2.0]], "spans": [{"from": 12, "to": 18, "kind": "deck"}]}
    s, z, span = rk.level_spine(L, step=1.0)
    assert np.allclose(s[0], [1000, 2000]) and np.isclose(s[-1][0], 1000 + 20 * rk.UPM)
    assert np.isclose(z[0], 10 + rk.UPM) and np.isclose(z[-1], 10 + 2 * rk.UPM)
    assert span[15] and not span[5] and not span[19]


def test_line_key_moves_with_the_plan_line_only():
    a = rk.line_key([[0, 0], [5, 5]])
    assert a == rk.line_key([[0.001, 0], [5, 5, 3.0]])
    assert a != rk.line_key([[0, 0], [5, 6]])


def test_patch_rows_read_from_several_files(tmp_path):
    row = {"id": "x", "why": "w", "cell": [0, 0], "verts": [[0, 0, 5]]}
    f1, f2 = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    f1.write_text(json.dumps(row) + "\n")
    f2.write_text(json.dumps({**row, "id": "y"}) + "\n")
    assert [r["id"] for r in patches.read_rows([f1, f2, tmp_path / "missing.jsonl"])] == ["x", "y"]


class _Flat:
    """A ground at one height everywhere, the water at 0."""
    water = 0.0

    def __init__(self, z):
        self.h = z

    def z(self, x, y):
        return np.full(np.shape(np.atleast_1d(x)), self.h, float)


def _line(z_m, spans=()):
    return {"origin": [0.0, 0.0], "water_units": 0.0, "width": 5.0,
            "stations": [[0, 0, z_m], [40, 0, z_m]], "spans": list(spans)}


def test_a_high_road_end_raises_no_column_out_of_the_water():
    # land just under the water at the route's end, the road 6 m over it: no made ground (it is a bank's edge)
    asks = rk.route_asks(_Flat(-0.3 * rk.UPM), _line(6.0))["asks"]
    assert not asks
    # the same reach with the road low over it is the kit's made ground: raised
    asks = rk.route_asks(_Flat(-0.3 * rk.UPM), _line(1.0))["asks"]
    assert asks and max(d for _, _, d in asks) > 0


def test_a_span_is_never_banked_under_but_the_bank_it_runs_into_is_cut():
    span = [{"from": 0, "to": 40, "kind": "arch"}]
    assert not rk.route_asks(_Flat(0.0), _line(5.0, span))["asks"]            # land far under the deck: nothing
    cut = rk.route_asks(_Flat(6.0 * rk.UPM), _line(5.0, span))["asks"]        # land over the deck: cut to it
    assert cut and max(d for _, _, d in cut) < 0


def test_a_road_ending_on_anothers_way_ends_at_its_level(tmp_path):
    """A lane that joins a road standing on its bank rises to it; one that meets only its end, or none, keeps the land."""
    import json
    (tmp_path / "278.json").write_text(json.dumps({"origin": [0.0, 0.0], "water_units": 0.0, "spans": [],
                                                   "stations": [[0, 0, 9.0], [100, 0, 9.0]]}))
    U = rk.UPM
    assert rk.joined_level("link", np.array([50 * U, -1 * U]), tmp_path) == pytest.approx(9.0)
    assert rk.joined_level("link", np.array([0.0, -1 * U]), tmp_path) is None        # end to end: the kit's own junction
    assert rk.joined_level("link", np.array([50 * U, -20 * U]), tmp_path) is None    # it meets no road
    assert rk.joined_level("278", np.array([50 * U, 0.0]), tmp_path) is None         # never itself
