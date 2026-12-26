"""Occlusion planes found in a place's own closed mass (tools/places/occluders.py)."""
import numpy as np

from tools.places import occluders as O


def box(lo, hi):
    x, y, z = zip(lo, hi)
    P = np.array([[a, b, c] for a in x for b in y for c in z], float)
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([[P[f[0]], P[f[i]], P[f[i + 1]]] for f in F for i in (1, 2)])


def test_a_plane_is_set_in_a_closed_hall_and_none_in_the_open_or_where_people_walk():
    hall, slab = box([0, 0, 0], [20, 8, 9]), box([40, 0, 0], [60, 8, .5])
    E, lo = O.closed(np.concatenate([hall, slab]), np.zeros((0, 3)))
    got = O.candidates(E, lo)
    assert got and all(-.1 < m[0] < 20.1 and 0 < m[1] < 8 and h > 2 for m, _u, h in got)
    walk = np.stack(np.meshgrid(np.arange(.5, 20), np.arange(.5, 8), [0.]), -1).reshape(-1, 3)
    E, _ = O.closed(hall, walk)
    assert not E[:, :, :3].any() and E[:, :, 4:].any()


def test_the_plane_that_hides_most_comes_first():
    eyes = [[0, 0, -120]]
    thing = lambda x, y, n: ("loose dressing", "a", np.array([x, y, 0.]), 10., n, [])
    got = [thing(4000, 0, 9000), thing(0, 4000, 100)]
    wall = lambda x, y: (np.array([x, y, 0.]), np.array([0, 500., 0]) if x else np.array([500., 0, 0]), np.array([0, 0, 500.]))
    assert O.chosen([wall(0, 1000), wall(1000, 0)], got, eyes) == [1, 0] and O.chosen([wall(-1000, 0)], got, eyes) == []
