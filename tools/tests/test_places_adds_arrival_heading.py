"""A player stepping out of an added building's door faces the yard, away from the door (walk 1 at Jal-Veesa: the
dockmaster's and the jetty market's outside landings faced the door just used)."""
import math

from tools.places.draft.adds import away


def test_landing_west_of_the_door_faces_west():
    assert math.isclose(away([0, 0, 0], [-120, 0, 0], 1.0), 3 * math.pi / 2, abs_tol=1e-4)


def test_landing_north_faces_north_whatever_the_door_yaw():
    assert math.isclose(away([10, 10, 0], [10, 140, 0], 3.14159) % (2 * math.pi), 0.0, abs_tol=1e-4)


def test_landing_on_the_door_keeps_the_door_yaw():
    assert away([5, 5, 0], [5.2, 5.1, 0], 1.25) == 1.25
