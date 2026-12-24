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


def test_the_land_hides_a_buried_back():
    """Tsonac's terrace walls stand in the hill: only their fronts are ever seen."""
    hill = B.land(lambda i, j: 0., np.array([-20., -20]), np.array([20., 20]))
    assert (np.cross(hill[:, 1] - hill[:, 0], hill[:, 2] - hill[:, 0])[:, 2] > 0).all()
    buried = np.concatenate([wall(15., 1) - [0, 0, 7], wall(-5., 1)])
    E = np.array([[0., 0, 1.7]])
    assert B.backs(buried, E)[0][:2].sum() > 0
    assert B.backs(np.concatenate([buried, hill]), E)[0][:2].sum() == 0


def test_a_room_is_looked_at_from_its_floor():
    """Thorn's rooms: table tops and whole floors turned about, in rooms no walker of the streets sees."""
    c = np.array([[x, y, z] for z in (0, 3.) for y in (-3., 3.) for x in (-3., 3.)])
    quad = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (1, 5, 7, 3), (3, 7, 6, 2), (2, 6, 4, 0)]       # faces look inwards
    T = np.array([t for a, b, d, e in quad for t in ([c[a], c[b], c[d]], [c[a], c[d], c[e]])])
    E = B.floors(T)
    assert len(E) > 100 and np.allclose(E[:, 2], B.EYE)
    assert B.backs(T, E, inside=B.OPEN)[0].sum() == 0
    T[4:6] = T[4:6, ::-1]
    behind = B.backs(T, E, inside=B.OPEN)[0]
    assert behind[4:6].all() and behind.sum() == behind[4:6].sum()


def test_a_sheet_laid_twice_is_right_however_its_sides_are_cut():
    """Tsonac's doubled sheets: the two sides cut along other diagonals."""
    a, b, c, d = np.array([5., -9, 0]), np.array([5., 9, 0]), np.array([5., 9, 6]), np.array([5., -9, 6])
    away, towards = np.array([[a, b, c], [a, c, d]]), np.array([[a, d, b], [b, d, c]])
    E = np.array([[0., 0, 1.7]])
    assert B.backs(np.concatenate([away, wall(-5., 1)]), E)[0][:2].sum() > 0
    assert B.backs(np.concatenate([away, towards, wall(-5., 1)]), E)[0].sum() == 0


def test_a_drawn_face_close_behind_a_back_closes_it():
    """A sheet laid twice is right; a mat 15 mm thick turned inside out is not (Gideon's yard shelter)."""
    E = np.array([[0., 0, 1.7]])
    near, far = (B.backs(np.concatenate([wall(5., 1), wall(x, -1), wall(-5., 1)]), E)[0][:2].sum() for x in (5.002, 5.015))
    assert near < .05 * far


def test_the_check_reads_the_model_the_kit_gave_never_our_cut_of_it(monkeypatch):
    """Our cut opened gaps of its own, and 32 whole Tsonac models were listed as turned about (2026-12-24)."""
    P, I = np.array([[0., 0, 0], [1, 0, 0], [0, 1, 0]]), np.array([[0, 1, 2]])
    monkeypatch.setattr(B, "load", dict)
    monkeypatch.setattr(B, "double", lambda f: set())
    monkeypatch.setattr(B.K, "model_file", lambda r, t: B.Path("a.nif"))
    monkeypatch.setattr(B.K, "shapes", lambda f: {"wall.dds": (0, P, None, I)})
    monkeypatch.setattr(B.K, "once", lambda f: 1 / 0)
    assert len(B.city([], [{"id": "x", "rot": [0, 0, 0], "pos": [0, 0, 0]}])[0]) == 1


def test_a_street_door_behind_its_own_wall_is_listed():
    """Thorn's eight timber, reed and stone houses: a doorway standing on the wall's foot was filled in (2026-12-24)."""
    leaf = np.array([[[-.6, .3, 0], [.6, .3, 0], [.6, .3, 2.2]], [[-.6, .3, 0], [.6, .3, 2.2], [-.6, .3, 2.2]]])
    house = np.array([[[-3., 0, 0], [3, 0, 0], [3, 0, 4]], [[-3., 0, 0], [3, 0, 4], [-3, 0, 4]]])
    names = [("Leaf", "wood", "d", False), ("House", "reed", "h", False)]
    for yaw in (0., 1.1):
        turn = B.K.turn(0, 0, yaw)
        T, own = np.concatenate([leaf, house]) @ turn.T + 5, np.array([0, 0, 1, 1])
        got = B.shut(T, own, names, {"d": turn})
        assert len(got) == 1 and "House reed" in got[0]
        T[2:] += turn @ [0, 2., 0]                             # the wall stands behind the leaf
        assert B.shut(T, own, names, {"d": turn}) == []


def test_the_leaves_people_walk_on_are_paving():
    """Highwater has no street: its people walk on its leaves and the planks between them."""
    from tools.places import kit_land as L
    assert L.is_paving({"namespace": "highwater", "kit": "ARGHigLeaf4"}) and L.is_paving({"namespace": "highwater", "kit": "ARGHigPlanks45"})
    assert not L.is_paving({"namespace": "highwater", "kit": "ARGHigStalk4"})
