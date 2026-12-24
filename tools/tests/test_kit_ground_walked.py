"""What people walk on in a kit city: it is solid, no bank rises from it, no land stands over it, its lanterns are lit."""
import numpy as np

from tools.kits.economy import walked as W
from tools.places import kit_land as L


def _sheet(z, x0=0., x1=4., n=8):
    a = np.linspace(x0, x1, n + 1)
    X, Y = np.meshgrid(a, np.linspace(0, 4, n + 1), indexing="ij")
    P = np.stack([X, Y, z(X, Y)], -1)
    q = [P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]]
    return np.concatenate([np.stack([q[0], q[1], q[2]], 2).reshape(-1, 3, 3), np.stack([q[0], q[2], q[3]], 2).reshape(-1, 3, 3)])


def test_prisms_cover_the_floor_and_their_tops_are_its_height():
    T = _sheet(lambda x, y: .1 * x)
    H = W.prisms(T)
    assert 0 < len(H) <= W.MOST
    top = np.concatenate([P for P, _ in H])
    assert top[:, :2].min() < .01 and top[:, :2].max() > 3.99
    assert (top[:, 2] <= .1 * top[:, 0] + .01).all() and (top[:, 2] >= .1 * top[:, 0] - W.DEEP - .01).all()


def test_a_bank_where_people_walk_is_found_and_a_ramp_or_a_wall_is_not():
    from pathlib import Path
    foot = np.array([[0., 2, 0], [0, 1, 0]])
    found = lambda k: W.banks([({}, Path("a.nif"))], [_sheet(lambda x, y: k * x)], foot)   # noqa: E731
    assert len(found(1.2)) == 1 and not found(.5) and not found(6.)
    assert not W.banks([({}, Path("ARGTsoRockSplitA.nif"))], [_sheet(lambda x, y: 1.2 * x)], foot)      # a boulder's side


def test_land_goes_under_the_paving_and_no_deeper():
    P = np.array([[x, y, 100. if x < 300 else 40.] for x in range(10, 620, 20) for y in range(10, 250, 20)])
    height = lambda gx, gy: 120.   # noqa: E731
    d, n = L.lowered(P, height)
    assert n == len(P) and all(v % 8 == 0 and v >= -(120 - 40 + 4 + 8) for v in d.values())
    again, left = L.lowered(P, lambda x, y: 120. + d.get((x, y), 0.))
    assert not again and not left


def test_land_under_already_is_left():
    assert L.lowered(np.array([[64., 64, 100.]]), lambda x, y: 90.) == ({}, 0)
