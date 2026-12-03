"""A room's arrival still stands where the way in lands a player, facing its heading, eye 135 over the feet, pitched
a little down, the same for every room."""
import math

import pytest

from tools.places.look import verbs


class Sc:
    space, info = "hut", {"door_from": "d1"}
    files = {"spaces": {"exterior": {"refs": [
        {"id": "d0", "door": {"to_space": "other", "to_pos": [9, 9, 9], "to_rot": [0, 0, 0]}},
        {"id": "d1", "door": {"to_space": "hut", "to_pos": [100, 200, 10], "to_rot": [0, 0, math.pi / 2]}}]},
        "hut": {"refs": [{"id": "d2", "door": {"to_space": "hut", "to_pos": [0, 0, 50], "to_rot": [0, 0, 0]}}]}}}


def test_the_arrival_still_stands_on_the_landing_facing_its_heading():
    c = verbs.arrival_cam(Sc(), None, 800, 600)
    assert c["by"] == "d1" and c["pos"] == [100.0, 200.0, 145.0]
    dx, dy, dz = (c["target"][i] - c["pos"][i] for i in range(3))
    assert dx == pytest.approx(400) and abs(dy) < 1e-6                 # heading pi/2 faces east
    assert math.degrees(math.atan2(-dz, math.hypot(dx, dy))) == pytest.approx(verbs.ARRIVAL_PITCH)


def test_a_named_door_is_used_and_an_unknown_one_refused():
    assert verbs.arrival_cam(Sc(), "d2", 800, 600)["pos"] == [0.0, 0.0, 185.0]
    with pytest.raises(ValueError):
        verbs.arrival_cam(Sc(), "nope", 800, 600)
