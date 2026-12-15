"""A thing on a lower shelf board is held (falls._rests, shape.Posed.shelf_near): every upward-facing board of the
shelf's real triangles, not only its top and walked layers. Measured 2026-12-15: OrcShelf01's boards at 17, 62, 107
and 154 units; surface_near saw 17 and 154 only, so Karsh-Naal's ruins pot 099E68 on the 107 board was called
falling."""
import numpy as np
import pytest

from tools.places import shape
from tools.places.draft import falls, obvious

SHELVES = ["furniture/orcfurniture/orcshelf01.nif", "clutter/upperclass/uppershelf01.nif"]


def _shelf(model):
    p = obvious.piece({"id": "shelf", "base": "_", "pos": [100.0, 50.0, -40.0], "rot": [0, 0, 0.7], "scale": 1},
                      {"_": {"model": model, "type": "STAT"}})
    s = shape.posed(p)
    if not getattr(s, "mesh", False) or not len(s.P):
        pytest.skip(f"{model} not readable on this machine")
    return p, s


@pytest.mark.parametrize("model", SHELVES)
def test_every_board_of_a_shelf_holds_what_stands_on_it(model):
    p, s = _shelf(model)
    up = s.P[s.N[:, 2] >= shape.WALK_NZ]
    boards = [z for z in np.unique(np.round(up[:, 2])) if (np.round(up[:, 2]) == z).sum() >= 60]
    assert len(boards) >= 3                      # bottom and the two middle boards at least
    for z in boards:
        q = up[np.round(up[:, 2]) == z]
        x, y = float(q[:, 0].mean()), float(q[:, 1].mean())
        assert s.shelf_near(x, y, z + 2, shape.CELL, falls.REACH) is not None
        assert falls._rests([p], x, y, z + 2, skip="pot")
    # and in the air between two boards, nothing holds it
    mid = (boards[1] + boards[2]) / 2
    q = up[np.round(up[:, 2]) == boards[1]]
    assert not falls._rests([p], float(q[:, 0].mean()), float(q[:, 1].mean()), mid, skip="pot")
