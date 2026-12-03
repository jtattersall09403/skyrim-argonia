"""The look tool's street views: `along` stops on a line, and --no-plants leaving the trees out of what is drawn."""
import math

import pytest

from tools.places.look import verbs


def test_along_stops_spread_and_look_ahead():
    line = [[0, 0], [4000, 0], [4000, 4000]]
    stops = verbs.along_stops(line, 3, ahead=1000)
    assert len(stops) == 3
    assert stops[0][0] == pytest.approx([0, 0])
    assert stops[0][1] == pytest.approx([1000, 0])
    # the last stop stands short of the end by the look-ahead, looking at the end
    assert stops[-1][1] == pytest.approx([4000, 4000])
    assert math.dist(stops[-1][0], [4000, 3000]) < 1e-6


def test_along_stops_short_line():
    stops = verbs.along_stops([[0, 0], [500, 0]], 2, ahead=1600)
    assert stops[0][0] == pytest.approx([0, 0])
    assert stops[-1][1] == pytest.approx([500, 0])


class _Sc:
    files = {"paths": [{"id": "p.ABC123", "name": "Market Street", "points": [[0, 0, 5], [100, 0, 5]]}]}

    def everything(self):
        return [{"id": "a", "kind": "tree"}, {"id": "b", "kind": "building"}, {"id": "c", "kind": "plant"}]


def test_along_line_by_id_name_or_points():
    sc = _Sc()
    assert verbs.along_line(sc, ["abc123"]) == [[0, 0], [100, 0]]
    assert verbs.along_line(sc, ["market street"]) == [[0, 0], [100, 0]]
    assert verbs.along_line(sc, ["1,2", "3,4"]) == [[1, 2], [3, 4]]
    with pytest.raises(ValueError):
        verbs.along_line(sc, ["nothing"])


class _Flat:
    def height(self, x, y):
        return 100.0


def test_a_stop_under_a_crown_steps_on_then_back_then_crouches():
    tries = verbs.along_tries([0, 0], [1000, 0], _Flat())
    assert tries[0] == [0, 0]
    assert tries[1] == pytest.approx([verbs.ALONG_PACE, 0])
    assert tries[2] == pytest.approx([-verbs.ALONG_PACE, 0])
    assert tries[3] == pytest.approx([0, 0, 100.0 + verbs.ALONG_LOW_EYE])


def test_which_failures_a_pace_mends():
    assert verbs.along_plant_fault("the camera is inside a tree's crown (ANW_BMN_01cypress2)")
    assert verbs.along_plant_fault("01tROPICAL2 lies 0 u from the lens and covers 45% of it")
    assert not verbs.along_plant_fault("no ground is drawn")


def test_no_plants_draws_only_the_built():
    sc = _Sc()
    assert [p["id"] for p in verbs.drawn(sc, True)] == ["b"]
    assert len(verbs.drawn(sc, False)) == 3


def test_strip_stops_stand_at_each_station_out_from_the_threshold_and_one_inside():
    from tools.places.look import verbs
    line = [[0.0, -400 * 70.0], [0.0, 0.0], [0.0, 100 * 70.0]]
    stops, labels = verbs.strip_stops(line, 400 * 70.0, None)
    assert labels == ["300 m out", "150 m out", "60 m out", "20 m out", "threshold", "first view inside"]
    ys = [s[0][1] / 70.0 for s in stops]
    assert [round(y) for y in ys] == [-300, -150, -60, -20, 0, 15]
    assert all(round(a[1] - s[1]) == 40 * 70 for s, a in stops)


def test_strip_stops_skip_a_station_beyond_the_line():
    from tools.places.look import verbs
    stops, labels = verbs.strip_stops([[0.0, 0.0], [0.0, 100 * 70.0]], 100 * 70.0, "300,60,0")
    assert labels == ["60 m out", "threshold", "first view inside"]


def test_strip_stands_on_a_walked_surface_when_the_line_carries_heights():
    from tools.places.look import framing, verbs
    line = [[0.0, -200 * 70.0, 500.0], [0.0, 0.0, 900.0]]   # a bridge's deck rising to the gate
    stops, _ = verbs.strip_stops(line, 200 * 70.0, "100,0")
    assert round(stops[0][0][2]) == round(700.0 + framing.STAND_EYE)
    tries = verbs.along_tries(stops[0][0], stops[0][1], None)
    assert all(len(t) == 3 for t in tries) and tries[1][2] == stops[0][0][2]


def test_strip_legend_says_what_is_not_drawn():
    from tools.places.look import draw, verbs
    assert any("Not drawn" in ln for ln in verbs.STRIP_LEGEND) and any("grass" in ln for ln in verbs.STRIP_LEGEND)
    assert draw.legend_tile((320, 240), verbs.STRIP_LEGEND).size == (320, 240)


def test_a_source_view_draws_what_an_ordinary_game_starts_with():
    from tools.places.look.scene import starts_enabled
    refs = [{"id": "siege", "flags": ["initially_disabled"]},
            {"id": "barricade", "enable_parent": {"ref": "siege", "flags": "0"}},
            {"id": "peace", "enable_parent": {"ref": "siege", "flags": "SetEnableStateToOppositeOfParent"}},
            {"id": "wall", "flags": []}]
    assert [r["id"] for r in starts_enabled(refs)] == ["peace", "wall"]


def test_a_water_route_stands_on_the_water_not_its_bed():
    from tools.places.look import verbs

    class G:
        def water(self, x, y):
            return 100.0

        def height(self, x, y):
            return -300.0 if x < 50 else 400.0
    assert verbs.on_water(G(), [0.0, 0.0]) == [0.0, 0.0, 140.0]
    assert verbs.on_water(G(), [80.0, 0.0]) == [80.0, 0.0]
    assert verbs.on_water(None, [1.0, 2.0]) == [1.0, 2.0]
