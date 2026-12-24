import numpy as np

from tools.places import kit_backs as B


def wall(x, front):
    """A wall 20 m long at x, its front towards -x or +x."""
    a, b, c, d = ([x, -10., 0], [x, 10., 0], [x, 10., 6], [x, -10., 6])
    T = np.array([[a, c, b], [a, d, c]])
    return T if front < 0 else T[:, ::-1]


def test_a_wall_turned_about_is_met_from_behind():
    """Gideon's road sides, Tsonac's cornices and Thorn's fort wall all faced inwards, unseen in previews that draw both sides."""
    E = np.array([[0., 0, 1.7]])
    good, bad = (B.backs(np.concatenate([wall(15., s), wall(-5., 1)]), E) for s in (-1, 1))
    assert good[0].sum() == 0 and good[1].sum() > 20
    assert (bad[0][:2] == bad[1][:2]).all() and bad[0][:2].sum() > 0 and bad[0][2:].sum() == 0


def test_an_eye_under_a_street_is_not_asked():
    top = np.array([[[-9., -9, 4], [9., -9, 4], [9., 9, 4]], [[-9., -9, 4], [9., 9, 4], [-9., 9, 4]]])
    assert B.backs(top, np.array([[0., 0, 1.7]]))[1].sum() == 0
    assert B.twinned(np.concatenate([top, top[:, ::-1]])).all() and not B.twinned(top).any()


def test_the_land_hides_a_buried_back():
    """Tsonac's terrace walls stand in the hill: only their fronts are ever seen."""
    hill = B.land(lambda i, j: 0., np.array([-20., -20]), np.array([20., 20]))
    assert (np.cross(hill[:, 1] - hill[:, 0], hill[:, 2] - hill[:, 0])[:, 2] > 0).all()
    buried = np.concatenate([wall(15., 1) - [0, 0, 7], wall(-5., 1)])
    E = np.array([[0., 0, 1.7]])
    assert B.backs(buried, E)[0][:2].sum() > 0
    assert B.backs(np.concatenate([buried, hill]), E)[0][:2].sum() == 0
