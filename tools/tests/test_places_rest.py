"""A laid thing rests as its shape rests (tools/places/rest.py): a fish lies on its side, a thing stands on a face
whose polygon holds its centre; read from triangles, never bounds."""
import numpy as np

from tools.places import rest


def box(lx, ly, lz, tilt_about_x=0.0):
    """A closed box's twelve triangles, its long side along x, turned about x by tilt (radians), resting at z 0."""
    x, y, z = lx / 2, ly / 2, lz / 2
    V = np.array([[sx * x, sy * y, sz * z] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float)
    F = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4),
         (1, 5, 7), (1, 7, 3)]
    c, s = np.cos(tilt_about_x), np.sin(tilt_about_x)
    V = V @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T
    V[:, 2] -= V[:, 2].min()
    return V[np.array(F)]


def test_a_fish_on_its_side_rests_and_one_on_its_edge_does_not():
    assert rest.judge(box(60, 6, 20), "FoodSalmon") is not None               # thin side upright: on its fins
    assert rest.judge(box(60, 6, 20, np.pi / 2), "FoodSalmon") is None        # turned onto its side


def test_a_jar_on_its_base_rests_and_one_on_its_corner_does_not():
    assert rest.judge(box(20, 20, 30), "Jar") is None
    assert rest.judge(box(20, 20, 30, np.pi / 5), "Jar") is not None


def test_a_flat_thing_set_as_used_is_not_turned():
    assert rest.judge(box(100, 6, 80), "ALPAFenceWoven01") is None
    assert rest.judge(box(100, 3, 8, np.pi / 2), "PI_ArgonianFishSpear") is None        # a spear stood in its corner


def test_the_rest_pose_lays_a_fish_on_its_side():
    T = box(60, 6, 20)
    pos, rot = rest.rest_pose(T, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], "FoodSalmon")
    assert abs(abs(rot[0]) - np.pi / 2) < 0.05 or abs(abs(rot[1]) - np.pi / 2) < 0.05


def test_a_practice_dummy_stands_as_it_is_used():
    """Its post is planted in the floor: the cross-piece's weight is off the post's foot, and it is no fault."""
    post = np.array([[[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 0, 100], [40, 0, 100], [40, 9, 120]], [[0, 0, 0], [0, 0, 100], [1, 0, 100]]], float)
    assert rest.judge(post, "SomeThing") and rest.judge(post, "PracticeDummy01") is None


def test_a_thing_is_laid_only_on_a_face_straight_under_it():
    """The faces are culled by bounds before the rays (a city's rooms took a third of its draft check, 2026-12-26): a table under
    a thing counts at its very edge, one beside it, one facing down and one too far below do not."""
    import numpy as np

    from tools.places import rest
    box = np.array([[x, y, z] for z in (10.0, 14.0) for x, y in ((0, 0), (4, 0), (4, 4), (0, 4))])
    thing = box[[[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7]]]

    def top(x0, x1, z, up=True):
        q = np.array([[x0, -5.0, z], [x1, -5.0, z], [x1, 9.0, z], [x0, 9.0, z]])
        return q[[[0, 1, 2], [0, 2, 3]] if up else [[0, 2, 1], [0, 3, 2]]]
    for table, on in ((top(-5, 9, 9.5), True), (top(-50, 0.0, 9.5), True), (top(4.5, 9, 9.5), False), (top(-5, 9, 9.5, up=False), False),
                      (top(-5, 9, 9.5 - rest.UNDER - 5), False)):
        posed = {"thing": [thing], "table": [table]}
        assert rest.laid(thing, "thing", posed) is on
        assert rest.laid(thing, "thing", posed, rest.bounds_of(posed)) is on


def test_a_shovel_against_a_wall_rests_and_one_in_the_open_does_not():
    """Skyrim's own shovels and off wheels lean on what is beside them; a wheel is no eel and a pitchfork no fork."""
    shovel = box(4, 10, 90, tilt_about_x=0.14)
    shovel[..., 2] -= shovel[..., 2].min()
    y = shovel[..., 1].min() - 2
    wall = np.array([[[-80, y, -5], [80, y, -5], [0, y, 300]]], float)
    assert rest.judge(shovel, "Shovel02")
    for there, held in (({"s": [shovel], "w": [wall]}, True), ({"s": [shovel], "w": [wall - [0, 40, 0]]}, False)):
        assert rest.propped(shovel, "s", there, rest.bounds_of(there)) is held
    assert not any(map(rest.lies, ("HandCartWheelL01", "StillPitchfork02", "WoodenBowl"))) and all(map(rest.lies, ("RiverEel", "Fork01", "HuntingBow")))


def test_a_shovel_short_of_its_wall_is_tipped_until_it_meets_it():
    shovel = box(4, 10, 90, tilt_about_x=0.14)
    shovel[..., 2] -= shovel[..., 2].min()
    for y in (shovel[..., 1].min() - 12, shovel[..., 1].max() + 12):
        wall = np.array([[[-80, y, -5], [80, y, -5], [0, y, 300]]], float)
        got = rest.lean_to(shovel, [0, 0, 45], [0, 0, 0], [wall])
        if got:
            break
    from tools.places import xform
    R = np.array(xform.rotation(got[1]))
    new = (shovel.reshape(-1, 3) - [0, 0, 45]) @ R.T + got[0]
    assert abs(new[:, 2].min()) < .1 and rest.propped(new.reshape(-1, 3, 3), "s", {"w": [wall]}, rest.bounds_of({"w": [wall]}))
    assert (new[:, 1].min() > y - .5 or new[:, 1].max() < y + .5) and rest.lean_to(shovel, [0, 0, 45], [0, 0, 0], [wall + [0, 0, 900]]) is None
