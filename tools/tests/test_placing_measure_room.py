"""What is counted in a furnished interior (tools/places/placing/measure_room.py), and the still's account read right."""
import numpy as np
import pytest

pytest.importorskip("shapely")

from tools.places.placing import measure_room, rooms  # noqa: E402
from tools.places.placing.geom import Rays, box  # noqa: E402


def test_a_cup_is_on_the_table_under_it_and_a_jar_on_the_floor_is_on_nothing():
    table = np.asarray(box(0, 0, 0, 1, 1, .8), float).reshape(-1, 3, 3)
    low = np.array([[.5, .5, .8], [3.0, 3.0, 0.0]])
    got = measure_room.tops(low, Rays(table), np.zeros(len(table), int), ["table"], ["cup", "jar"])
    assert got == ["table", None]


def test_what_the_look_says_on_starting_does_not_hide_its_account():
    said = '{"census": {"failed": [], "stand_in": 0}}\nlook: the viewer starts'
    assert rooms.not_real(said) == []
    assert rooms.not_real('{"census": {"stand_in": 2}} note') == ["2 pieces"]
    assert rooms.not_real("nothing at all")
