"""The built footing check keeps each piece's grounding by the land under it: the built land carries its cells, so
a kept piece's key moves when a cell under it moves and not otherwise (check._BuiltLand, look/piecekeep.ground_key)."""
import numpy as np

from tools.places import check as C
from tools.places.look import piecekeep


def test_a_kept_pieces_key_moves_only_with_the_land_under_it():
    cells = {(0, 0): np.zeros((33, 33)), (5, 5): np.zeros((33, 33))}
    G = C._BuiltLand(lambda x, y: 0.0, cells)
    a = piecekeep.ground_key(G, [10, 10, 0], [20, 20, 0])
    cells[(5, 5)] = np.ones((33, 33))
    assert piecekeep.ground_key(G, [10, 10, 0], [20, 20, 0]) == a      # a far cell moved: the key stands
    cells[(0, 0)] = np.ones((33, 33))
    assert piecekeep.ground_key(G, [10, 10, 0], [20, 20, 0]) != a      # the cell under it moved
