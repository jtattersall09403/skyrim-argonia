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
