"""A room's entering view looks the way the player faces on landing (the arrival's turn), not at a guessed middle."""
import math

import numpy as np

from tools.places.look.verbs import entry_target


def test_the_entering_view_faces_the_arrivals_turn():
    t = entry_target([0, 0], [10, 50], np.array([math.sin(math.pi), math.cos(math.pi)]))
    assert t[1] < -390 and abs(t[0]) < 1          # faces south, as the arrival turns the player


def test_with_no_turn_it_looks_to_the_middle():
    assert list(entry_target([0, 0], [0, -900], None)) == [0, -900]
    assert list(entry_target([0, 0], [0, -100], None)) == [0, 400]
