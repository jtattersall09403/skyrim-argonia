"""nw-02 step 8 placer: the rotation conventions the seating and the open-side rule rest on."""
import math

import numpy as np

from tools.navmesh.placed import rotation
from tools.newworld.place.place import tilt_rot


def test_tilt_tips_the_up_axis_down_the_slope_by_theta():
    for gx, gy, theta in ((0.3, 0.0, 10), (0.0, -0.5, 20), (0.4, 0.4, 7.5), (-1.2, 0.3, 30)):
        rx, ry = tilt_rot(theta, gx, gy)
        up = rotation(rx, ry, 1.234) @ np.array([0.0, 0.0, 1.0])  # yaw does not move the up axis
        assert math.isclose(math.degrees(math.acos(up[2])), theta, abs_tol=1e-6)
        down = np.array([-gx, -gy]) / math.hypot(gx, gy)
        assert np.allclose(up[:2] / np.linalg.norm(up[:2]), down, atol=1e-6)


def test_flat_ground_stays_upright():
    assert tilt_rot(0.0, 0.5, 0.5) == (0.0, 0.0)
    assert tilt_rot(10.0, 0.0, 0.0) == (0.0, 0.0)


def test_yaw_is_clockwise_so_the_open_side_lands_uphill():
    # a mesh open towards azimuth a (CCW from +X) placed with rz = a - uphill faces its open side uphill
    for a, uphill in ((180.0, 30.0), (-90.0, 200.0), (87.0, -45.0)):
        rz = math.radians((a - uphill) % 360)
        v = rotation(0.0, 0.0, rz) @ np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0])
        got = math.degrees(math.atan2(v[1], v[0]))
        assert abs((got - uphill + 180) % 360 - 180) < 1e-6


def test_margin_cells_are_read_as_skyrim_cells():
    """A margin map cell (8192 units) marks its four Skyrim cells (4096), negative cells included."""
    from tools.newworld.place.place import margin_skyrim_cells
    m = margin_skyrim_cells([[-50, -129], [3, 4]])
    assert m == {(-100, -258), (-99, -258), (-100, -257), (-99, -257), (6, 8), (7, 8), (6, 9), (7, 9)}
    assert (-50, -129) not in m and (3, 4) not in m


def test_a_road_verge_holds_trees_from_two_and_a_half_metres_at_the_open_grounds_canopy():
    """docs/design/road-edges.md: Skyrim's trees stand from 2.3 m (p5) past a road's edge at its open ground's
    density; the landcover's 8 m skirt is undone by the placer."""
    from tools.newworld.place.place import verge_canopy
    clear = np.array([1.0, 2.5, 3.25, 4.0, 6.0, 1e9])
    road_m = np.array([4.0, 6.0, 7.0, 8.0, 10.0, 30.0])
    got = verge_canopy(np.array([0.0, 0.0, 0.0, 0.0, 0.1, 0.4]), road_m, clear, 0.6)
    assert np.allclose(got, [0.0, 0.0, 0.3, 0.6, 0.6, 0.4])
