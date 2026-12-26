"""What a room's floor and walls are at a spot, in words (tools/places/kit/plan.py)."""
import numpy as np

from tools.places.kit import plan


def floor(x0, x1, y0=0, y1=100, z=0.0):
    return [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]


def test_the_gap_between_two_islands_is_measured_and_said_to_be_walked_through_or_not():
    V, T = floor(0, 100) + floor(130, 300), [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7]]
    deck = np.array(floor(-10, 320, -10, 110), float)[[[0, 1, 2], [0, 2, 3]]]
    a, b = plan.gaps(V, T, deck)
    assert (a["to"], b["to"]) == (1, 0) and a["gap"] == 30.0 and a["passes"]
    wall = np.array([[115, -10, -10], [115, 110, -10], [115, 110, 200], [115, -10, 200]], float)[[[0, 1, 2], [0, 2, 3]]]
    assert not plan.gaps(V, T, np.concatenate((deck, wall)))[0]["passes"]


def test_an_island_a_floor_above_is_no_gap():
    V, T = floor(0, 100) + floor(110, 200, z=300.0), [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7]]
    assert [r["to"] for r in plan.gaps(V, T, np.zeros((0, 3, 3)))] == [None, None]


def test_the_map_draws_each_piece_at_that_height_alone():
    wall = np.array([[0, 16, 0], [40, 16, 0], [40, 16, 100], [0, 16, 100]], float)[[[0, 1, 2], [0, 2, 3]]]
    beam = wall + [0, 16, 200]
    lines, names = plan.across([("wall", wall), ("beam", beam)], (0, 0, 40, 40), 50.0, 8.0)
    assert names == {"A": "wall"} and [x.split()[1] for x in lines] == ["......", "......", "......", "AAAAAA", "......", "......"]
    assert plan.across([("wall", wall), ("beam", beam)], (0, 0, 40, 40), 250.0, 8.0)[1] == {"A": "beam"}
