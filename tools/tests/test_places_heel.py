"""A ship laid over as a wreck turns with everything on her: each piece keeps its place against her hull."""
import copy

import numpy as np

from tools.places import xform
from tools.places.draft import heel


def _m(r):
    return np.array(xform.matrix(r["pos"], r["rot"], r.get("scale", 1.0)))


def test_every_piece_keeps_its_place_against_the_hull_and_the_hull_takes_the_pose():
    hull = {"id": "p.H", "src": "S:1", "pos": [100.0, 200.0, -300.0], "rot": [0, 0, 3.44], "scale": 1}
    door = {"id": "p.D", "src": "S:2", "pos": [541.0, 738.0, -308.0], "rot": [0, 0, 3.4], "scale": 1,
            "door": {"to_space": "hold", "arrival": [560.0, 760.0, -300.0]}}
    lamp = {"id": "p.L", "src": "S:3", "pos": [-20.0, 90.0, 100.0], "rot": [0.4, -0.2, 1.0], "scale": 2.0}
    added = {"id": "p.A", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0]}
    room = {"hold": [{"id": "p.O", "door": {"to_space": "exterior", "to_pos": [560.0, 760.0, -300.0]}}]}
    rows = [hull, door, lamp, added]
    was = copy.deepcopy(rows)
    m = heel.move_of(hull, [5000.0, 6000.0, -800.0], 10, 30, 3)
    assert heel.turn(rows, room, m) == 3
    assert np.allclose(_m(hull), heel.pose([5000.0, 6000.0, -800.0], 10, 30, 3), atol=0.02)
    for r, w in ((door, was[1]), (lamp, was[2])):
        assert np.allclose(np.linalg.inv(_m(hull)) @ _m(r), np.linalg.inv(_m(was[0])) @ _m(w), atol=0.03)
    assert added == was[3]
    assert np.allclose(room["hold"][0]["door"]["to_pos"], door["door"]["arrival"], atol=0.02)


def test_heel_puts_the_hulls_own_right_side_down_and_pitch_its_bow_up():
    m = heel.pose([0, 0, 0], 0, 30, 0)
    assert (m @ [1, 0, 0, 1])[2] < -0.4 and (heel.pose([0, 0, 0], 0, 0, 10) @ [0, 1, 0, 1])[2] > 0.1
