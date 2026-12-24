"""Land that climbs through a kit wall shows as teeth before it: found, and brought down only where nobody sees it go."""
import numpy as np

from tools.places import kit_spikes as S


def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    c = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([c[list(t)] for a, b, d, e in q for t in ((a, b, d), (a, d, e))])


def solid(*boxes):
    return S.Solid.__new__(S.Solid).set(np.concatenate([box(*b) for b in boxes]))


def ground():
    """Low country west of x = 6 x 128, a road's bed 200 units up east of it; the road's wall stands between, at 5.6."""
    Z = np.zeros((12, 12))
    Z[:, 6:] = 200.
    return Z


WALL = ((5.6 * 128, -2000, -100), (5.7 * 128, 4000, 260))


def test_the_climb_is_brought_down_under_the_roads_own_bed():
    s = solid(WALL, ((5.6 * 128, -2000, 210), (3000, 4000, 220)))
    change, left, n = S.lowered(ground(), 0, 0, s)
    assert n and not left and {v[0] for v in change} == {6}               # the row behind the wall, and no other
    assert all(200 + d < 60 for d in change.values())


def test_open_ground_behind_a_wall_is_never_sunk():
    change, left, n = S.lowered(ground(), 0, 0, solid(WALL))
    assert n and left and not change


def test_a_slope_that_meets_no_wall_is_no_spike():
    assert not S.spikes(ground(), 0, 0, solid(((5000, 5000, 0), (5010, 5010, 10))))


def test_land_inside_a_tall_wall_is_brought_down_and_under_a_high_roof_it_is_not():
    """Thorn's palace wall is a hollow shell 1,630 units tall: the land in it stood as a heap in its blind arch."""
    Z = ground()
    Z[:, 8:] = 0.
    thick = ((5.6 * 128, -2000, -100), (8.4 * 128, 4000, 1600))
    change, left, n = S.lowered(Z, 0, 0, solid(thick))
    assert n and not left and {v[0] for v in change} <= {6, 7}
    roof = ((5.6 * 128, -2000, 1500), (3000, 4000, 1600))
    change, left, n = S.lowered(Z, 0, 0, solid(WALL, roof))
    assert n and left and not change
