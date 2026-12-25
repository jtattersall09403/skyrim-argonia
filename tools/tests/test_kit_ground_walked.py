"""What people walk on in a kit city: it is solid, it is drawn, no bank rises from it, no land stands over it, its lanterns are lit."""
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


def _slab(x0, x1, y0=0., y1=4.):
    """A solid floor, its top at nought, .3 thick."""
    a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    top = np.array([[[*a, 0], [*b, 0], [*c, 0]], [[*a, 0], [*c, 0], [*d, 0]]], float)
    return np.concatenate([top, top[:, ::-1] - [0, 0, .3]])


def _doorway(sill, solid):
    """Two rooms and the sill between them, .6 deep and 1.4 wide: the drawn and the solid of each, and the way cut on it all."""
    none, door = np.zeros((0, 3, 3)), _slab(4, 4.6, 1.3, 2.7)
    ways = [np.concatenate([_slab(.3, 3.7, .3, 3.7)[:2], _slab(3.7, 4.9, 1.6, 2.4)[:2], _slab(4.9, 8.3, .3, 3.7)[:2]])]
    return ways, [_slab(0, 4), _slab(4.6, 8.6), door if sill else none], [_slab(0, 4), _slab(4.6, 8.6), door if solid else none]


def test_a_sill_that_is_solid_and_not_drawn_is_a_floor_nobody_can_see():
    """The walking mesh runs over it, and the check once called such points open land."""
    (area, piece, at), = W.blind(*_doorway(False, True))
    assert piece == 2 and .35 < area < .6 and 4 < at[0] < 4.6 and 1.6 < at[1] < 2.4
    assert not W.blind(*_doorway(True, True)) and not W.blind(*_doorway(True, False))


def test_a_sill_two_pieces_share_is_one_hole_and_a_turned_house_hides_none():
    ways, drawn, solids = _doorway(False, True)
    halves = [_slab(0, 4.3), _slab(4.3, 8.6)]          # each room's own floor runs half way through the wall
    for a in (0, .3, .785, 1.2):
        R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
        turned = [[t @ R for t in v] for v in (ways, drawn, halves)]
        assert len(W.blind(*turned)) == 1
        assert not W.blind(turned[0], [*turned[1][:2], _slab(4, 4.6, 1.3, 2.7) @ R], turned[2])


def test_a_solids_rim_is_no_unseen_floor_and_a_broad_one_is():
    ways = [_slab(0, 4)[:2]]
    assert not W.blind(ways, [_slab(0, 3.65)], [_slab(0, 4)])
    (area, _, at), = W.blind(ways, [_slab(0, 2.5)], [_slab(0, 4)])
    assert 3.5 < area < 6.1 and at[0] > 2.8


def test_land_mats_and_a_joint_are_no_unseen_floor():
    ways, drawn, solids = _doorway(False, True)
    assert not W.blind(ways, drawn, solids, lambda P: np.full(len(P), -.1))          # our land shows there
    assert W.blind(ways, drawn, solids, lambda P: np.full(len(P), -2.))              # and there it lies far below
    assert not W.blind(ways, [*drawn[:2], _slab(4, 4.45, 1.3, 2.7)], solids)         # a joint a foot steps over
    boards = [_slab(.6 * i, .6 * i + .3) for i in range(7)]
    assert not W.blind([_slab(0, 3.9)[:2]], [*boards, _slab(0, 4) - [0, 0, 2]], [_slab(0, 3.9)])          # and boards over a bed


def test_land_goes_under_the_paving_and_no_deeper():
    P = np.array([[x, y, 100. if x < 300 else 40.] for x in range(10, 620, 20) for y in range(10, 250, 20)])
    height = lambda gx, gy: 120.   # noqa: E731
    d, n = L.lowered(P, height)
    assert n == len(P) and all(v % 8 == 0 and v >= -(120 - 40 + 4 + 8) for v in d.values())
    again, left = L.lowered(P, lambda x, y: 120. + d.get((x, y), 0.))
    assert not again and not left


def test_land_under_already_is_left():
    assert L.lowered(np.array([[64., 64, 100.]]), lambda x, y: 90.) == ({}, 0)


def test_a_walled_yard_between_the_feet_is_raised_to_the_kits_ground():
    """Giovesse's ward sank 1.6 m under its mat shelter, between the feet of its walls (2026-12-24)."""
    import numpy as np

    from tools.places import kit_land as L
    X, Y = np.arange(4) * 128, np.arange(3)[::-1] * 128            # row nought north, as LAND.npz
    Z, W = np.full((3, 4), 1248.0), np.ones((3, 4))
    W[:, 3] = .5
    ours = {(1, 1): 1136.0, (2, 1): 1251.0, (0, 0): 900.0}
    got = L.levelled((384, 256, 100, 100), X, Y, Z, W, lambda x, y: ours.get((x, y), 1208.0))
    assert got == {(1, 1): 112.0, (1, 2): 40.0, (2, 2): 40.0}       # never lowered, never past the kit's own ground, never outside the box


def test_a_kit_whose_paving_nobody_has_said_is_not_passed(tmp_path):
    """Fort Thornmoth's hill stood through its court: the check knew none of its pieces for paving and said nought."""
    import json
    for p, n in (("fort", "thornmoth"), ("new", "stilts"), ("old", None)):
        (tmp_path / p).mkdir()
        (tmp_path / p / "place.json").write_text(json.dumps({"kit": {"namespace": n}} if n else {}))
    assert L.unsaid(["fort", "new", "old"], tmp_path) == ["stilts"]
    assert L.is_paving({"namespace": "thornmoth", "kit": "ARGFtmCourt"}) and not L.is_paving({"namespace": "thornmoth", "kit": "ARGFtmCourtWorks"})
