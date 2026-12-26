"""A kit brought to Skyrim's cost: what is cut keeps its form and its picture, what nothing sees goes."""
import numpy as np
import pytest

from tools.kits.economy import blocks as B
from tools.kits.economy import mesh as M
from tools.kits.economy import nifs

needs_lib = pytest.mark.skipif(not M.LIB.exists(), reason="meshoptimizer is not built on this machine")
CUBE = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float)
SIDES = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])


def _slab(n=12, tilt=0.):
    """A flat field of n by n squares, each square's texture moved by a whole repeat, as the kit exports it."""
    P, U, I = [], [], []
    for x in range(n):
        for y in range(n):
            q = np.array([[x, y], [x + 1, y], [x, y + 1], [x + 1, y + 1]], float) / n
            P += [[*v, tilt * v[0]] for v in q]
            U += (q * 3 + [(x * 7) % 5, y % 3]).tolist()
            k = 4 * (x * n + y)
            I += [[k, k + 1, k + 2], [k + 1, k + 3, k + 2]]
    return np.array(P, "f4"), np.array(U, "f4"), np.array(I)


@needs_lib
def test_a_lone_model_is_cut_once_and_again_only_when_it_changed(tmp_path, monkeypatch):
    from tools.kits.economy import alone, nifs
    from tools.places.assets import nifglb, resolve
    home = tmp_path / "argonia-gideon/meshes/Argonia"
    home.mkdir(parents=True)
    for n in ("Door", "Wall"):
        (home / f"{n}.nif").write_bytes(b"made")
    table = {n: dict(namespace="gideon", sig=s, model=f"Argonia/{n}.nif") for n, s in (("Door", "DOOR"), ("Wall", "STAT"))}
    cut = []
    monkeypatch.setattr(alone, "own_frame", lambda f: {0: (0, 0, 0, [0] * 4, None)} if f.read_bytes() == b"made" else {})
    monkeypatch.setattr(nifglb, "dump", lambda b: {"shapes": [{"tris": 10}]})
    monkeypatch.setattr(nifs, "write_lean", lambda todo: cut.extend(f.name for f, _ in todo) or [f.write_bytes(b"cut") for f, _ in todo])
    monkeypatch.setattr(resolve, "to_write", lambda d: None)
    monkeypatch.setattr(resolve, "remade", lambda d: None)
    assert alone.after("gideon", tmp_path, table=table) == (1, 10, 4) and alone.after("gideon", tmp_path, table=table) == (0, 0, 0)
    (home / "Door.nif").write_bytes(b"made")            # taken in again
    assert alone.after("gideon", tmp_path, table=table)[0] == 1 and cut == ["Door.nif"] * 2 and (home / "Wall.nif").read_bytes() == b"made"


def test_a_flat_field_comes_to_two_triangles_with_its_picture_in_place():
    P, U, J = M.unwrap(*_slab())
    W, uv, K, part, bad = M.by_shape(P, U, J, np.zeros(len(J), int), .001)
    assert len(K) == 2 and not len(bad)
    d = uv.reshape(-1, 2) - W[K.ravel()][:, :2] * 3
    assert np.abs(d - d[0]).max() < 1e-3 and np.abs(d[0] - np.round(d[0])).max() < 1e-3


@needs_lib
def test_a_light_kits_model_is_read_whole_and_a_heavy_ones_cut(tmp_path, monkeypatch):
    """The walked check found a landing of the fort undrawn: it read the model after a cut the game never gets."""
    P, U, I = _slab()
    f = tmp_path / "Floor.nif"
    f.write_bytes(b"x")
    monkeypatch.setattr(B, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(B, "shapes", lambda _f: {"stone.dds": (0, P, U, I)})
    for light in (True, False):
        monkeypatch.setattr(B, "shaded", lambda _f, light=light: light)
        n = len(B.faces(B.once(f)[1])[0])
        assert n == len(I) if light else n < len(I)


def test_a_model_given_collision_has_its_copy_in_the_block_made_again(tmp_path, monkeypatch):
    """The fort's west road was made solid and its copy, which is what stands in the game, stayed empty."""
    did = []
    monkeypatch.setattr(nifs, "_run", lambda what, rows, jobs: did.append((what, len(rows))))
    (tmp_path / "solids").mkdir()
    (tmp_path / "solids" / "Road.nif").write_bytes(b"x")
    nifs.write_floors([(tmp_path / "Road.nif", []), (tmp_path / "Alone.nif", [])])
    assert did == [("floor", 2), ("solid", 1)]


@needs_lib
def test_a_cloth_is_never_cut_by_shape():
    """A thin sheet cut by shape loses its edge; its parts are told apart by their thickness."""
    P, _, J = _slab(4)
    assert M.thinness(P, J, np.zeros(len(J), int), 1)[0] < 1e-5
    assert M.thinness(CUBE, SIDES, np.zeros(12, int), 1)[0] > .9


def test_a_leaf_made_as_a_solid_is_one_face_of_its_own_size():
    P = CUBE * [.10, .06, .002]
    got, U, J = M.leaves(P, P[:, :2] * 9, SIDES)
    assert len(J) == 4
    assert abs(M.face(got, J)[1].sum() / (.10 * .06) - 1) < .25


def test_what_stands_in_a_closed_box_is_not_seen_and_the_box_is_from_its_own_distance():
    pytest.importorskip("embreex")
    box, inner = CUBE[SIDES] * 4, CUBE[SIDES] + 1.5
    d = B.seen(np.concatenate([box, inner]), np.arange(24), np.zeros(24, bool), np.array([[10., 2, 2]]))
    assert np.isinf(d[12:]).all()
    n = M.face(CUBE, SIDES)[0]
    assert (abs(d[:12][n[:, 0] > .9] - 6) < 1.5).all() and np.isinf(d[:12][n[:, 2] < -.9]).all()


def test_a_shape_over_the_formats_limit_is_split():
    n = 70000
    P = np.random.default_rng(0).random((n, 3))
    I = np.arange(n - n % 3).reshape(-1, 3)
    got = list(nifs.split(P, P[:, :2], P, I))
    assert len(got) > 1 and all(len(p) <= 65535 and len(i) <= 65535 for p, _, _, i, _ in got)
    assert np.allclose(np.concatenate([p[i] for p, _, _, i, _ in got]), P[I])


def test_a_big_texture_gives_up_only_its_largest_copy():
    import struct

    from tools.kits.economy import textures as T
    sizes = [max(1, s // 4) ** 2 * 8 for s in (16, 8, 4, 2, 1)]
    head = bytearray(128)
    head[:4], head[84:88] = b"DDS ", b"DXT1"
    struct.pack_into("<II", head, 12, 16, 16)
    struct.pack_into("<I", head, 28, 5)
    got = T.smaller(bytes(head) + b"".join(bytes([i]) * n for i, n in enumerate(sizes)), 8)
    assert struct.unpack_from("<II", got, 12) == (8, 8) and struct.unpack_from("<I", got, 28)[0] == 4
    assert got[128:] == b"".join(bytes([i]) * n for i, n in enumerate(sizes) if i)
    assert T.smaller(got, 8) is None


def test_a_pane_behind_a_cross_of_bars_is_seen_by_its_corners():
    pytest.importorskip("embreex")
    from tools.kits.economy import blocks as K
    pane = np.array([[[0, 0, 0], [0, .4, 0], [0, 0, .4]], [[0, .4, 0], [0, .4, .4], [0, 0, .4]]], "f4")
    if np.cross(pane[0, 1] - pane[0, 0], pane[0, 2] - pane[0, 0])[0] < 0:
        pane = pane[:, ::-1]
    mid = pane.mean(1)                                       # a stud before the middle of each half
    stud = np.stack([mid + [.02, -.03, -.03], mid + [.02, .03, -.03], mid + [.02, 0, .04]], 1)
    T = np.concatenate([pane, stud]).astype("f4")
    eye = np.array([[3, .2, .2]], "f4")
    assert np.isfinite(K.seen(T, np.arange(2), np.zeros(4, bool), eye)).all()


def test_a_banner_seen_in_part_is_left_whole():
    from tools.kits.economy import blocks as K
    g = np.linspace(0, 1, 9)
    x, z = (a.ravel() for a in np.meshgrid(g, g))
    n, at = len(x), np.arange(81).reshape(9, 9)
    P = np.concatenate([np.column_stack([x, .05 * np.sin(6 * x) + y, z]) for y in (0, .004)]).astype("f4")
    q = np.stack([at[:-1, :-1], at[:-1, 1:], at[1:, 1:], at[1:, :-1]], -1).reshape(-1, 4)
    one = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    rim = np.concatenate([np.stack([a, b, b + n]) .T for a, b in [(at[0, :-1], at[0, 1:]), (at[1:, 0], at[:-1, 0])]])
    J = np.concatenate([one, one[:, ::-1] + n, rim])
    d = np.full(len(J), np.inf, "f4")
    d[:20] = 5
    got = K.cut(P, np.column_stack([x, z]).repeat(2, 0).reshape(-1, 2).astype("f4"), J, d, "madder", dict(K.SET))
    whole = M.face(P, one)[1].sum()
    assert M.face(got[0], got[2])[1].sum() > 1.9 * whole


def test_a_missing_face_or_one_turned_over_is_a_hole():
    pytest.importorskip("embreex")
    from tools.kits.economy import holes
    wall = np.array([[[5, -2, -2], [5, -2, 2], [5, 2, 2]], [[5, -2, -2], [5, 2, 2], [5, 2, -2]]], "f4")
    o, d = np.zeros((2, 3)), np.array([[1, -.1, .1], [1, .1, -.1]])
    if np.cross(wall[0, 1] - wall[0, 0], wall[0, 2] - wall[0, 0])[0] > 0:
        wall = wall[:, ::-1]
    soft = np.zeros(2, bool)
    assert holes.through(wall, wall, o, d, soft)[1].tolist() == [False, False]
    assert holes.through(wall, wall[:1], o, d, soft)[1].tolist() == [False, True]
    assert holes.through(wall, wall[:, ::-1], o, d, soft)[1].all()


def test_a_piece_the_hole_check_saw_through_is_left_whole(tmp_path):
    from tools.kits.economy import blocks as K
    P = np.array([[x, 0, z] for x in (0, 1) for z in (0, 1)] + [[x + 3, 0, z] for x in (0, 1) for z in (0, 1)], "f4")
    J = np.array([[0, 2, 3], [0, 3, 1], [4, 6, 7], [4, 7, 5]])
    np.savez(tmp_path / "m.npz", tex=np.array(["t/basalt.dds"]), flat=np.array([False]), donor=np.array(["m|0"]), P0=P, U0=P[:, ::2], J0=J)
    d = np.array([5, 5, np.inf, np.inf], "f4")            # the second panel is one no eye saw

    def area(leaks):
        got, _ = K.join(([("m", tmp_path / "m.npz", np.zeros(3), np.eye(3), d, leaks)], np.zeros(3), dict(K.SET)))
        _, V, _, _, F = got["t/basalt.dds"]
        return M.face(V, F)[1].sum()
    assert abs(area(()) - 1) < .02 and abs(area(["basalt"]) - 2) < .02


def test_a_fit_that_tears_a_box_open_is_told_and_a_face_that_lies_along_nothing_stays():
    """Gideon's footways lost the faces under their edges, and one saw the dark through them (F018, F024)."""
    P = np.array([[x, y, z] for z in (0, 1) for y in (0, 1) for x in (0, 1)], float)
    J = np.array([[0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6], [0, 1, 5], [0, 5, 4], [2, 6, 7], [2, 7, 3], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]])
    one = np.zeros(len(J), int)
    assert M.rim(P, J, one, 1)[0] == 0
    assert np.isclose(M.rim(P, J[2:], one[2:], 1)[0], 4)
    lit = np.ones(len(J), bool)
    lit[:2] = False                                          # nothing sees the underside
    W = np.concatenate([P, [[.5, .5, .5]]])
    F = np.array([[0, 2, 3], [4, 5, 7], [0, 8, 7]])          # the underside, the top, a corner cut across
    assert M.still_seen(W, F, np.zeros(3, int), P, J, one, lit, .004, 1).tolist() == [False, True, True]


def test_an_eye_shut_in_a_houses_shell_is_no_walker():
    from tools.kits.economy import holes
    assert holes.indoors(np.array([[3., 4., 9.], [3., 4., np.inf], [3., 40., 2.]])).tolist() == [True, False, False]


def test_a_small_hole_in_a_long_wall_is_found_and_a_glance_past_an_edge_is_none():
    """F018's hole at the quay was thirty centimetres in a kerb of a hundred metres: one glance in thousands."""
    from tools.kits.economy import holes
    o, d = np.zeros((2, 3)), np.array([[1., 0, 0], [1., .5, 0]])

    def cast(o, d):                    # a hole 20 cm across at 3 m, and a crack 1 cm wide
        y = 3 * d[:, 1] / d[:, 0]
        return None, (np.hypot(y, 3 * d[:, 2] / d[:, 0]) < .1) | (abs(y - 1.5) < .005)
    assert holes.wide_open(cast, o, d, np.ones(2, bool), np.random.default_rng(0)).tolist() == [0]


def test_a_unit_test_never_writes_the_models_every_tree_reads(tmp_path, monkeypatch):
    """The intake's own tests once cut fourteen of a city's live models while the world was being built from them."""
    from pathlib import Path

    from tools.kits.economy import alone
    from tools.places import kit_intake as K
    from tools.places.assets import resolve
    live = Path.home() / ".argonia/derived"
    with pytest.raises(SystemExit, match="unit test"):
        resolve.to_write(live)
    for write in (lambda: (live / "argonia-x.nif").write_bytes(b""), lambda: (live / "argonia-x").mkdir(), lambda: resolve.remade(live)):
        with pytest.raises(PermissionError, match="unit test"):
            write()
    resolve.to_write(tmp_path)
    seen = []
    monkeypatch.setattr(K, "DERIVED", tmp_path)
    monkeypatch.setattr(alone, "after", lambda kit, derived, dry=False, table=None: seen.append((derived, table)) or (0, 0, 0))
    K.leaner("gideon", {})
    assert seen == [(tmp_path, {})] and alone.models("gideon", {}, live) == []          # a table with nothing in it is not the real one


def test_a_light_kits_unseen_faces_go_and_a_leaking_piece_gets_them_back():
    """Thorn and Tsonac were joined whole: one face in seven of theirs stands against another, where nobody sees it."""
    C = np.random.default_rng(0).random((8, 4)).astype("f4")
    shape = (("t/stone.dds", "x"), "a.nif|0", CUBE, np.zeros((8, 2), "f4"), np.tile([0., 0, 1], (8, 1)), SIDES.astype("i4"), C)
    d = np.full(12, np.inf, "f4")
    d[:2] = 3.                                                # one side of six is seen
    *_, P, _, _, I, c = B.lean(shape, d)
    assert len(I) == 2 and len(P) == 4 and np.allclose(P[I], CUBE[SIDES[:2]]) and np.allclose(c[I], C[SIDES[:2]])     # and wears its own shade
    assert len(B.lean(shape, d, ["stone"])[5]) == 10 and len(B.lean(shape, d, ["stone", "stone*"])[5]) == 12 and len(B.lean(shape, d, ["wood"])[5]) == 2


def test_eyes_stand_on_tops_with_room_in_the_open_and_tell_a_walker_from_a_climber():
    q = lambda x, y, z, w: np.array([[[x, y, z], [x + w, y, z], [x + w, y + w, z]], [[x, y, z], [x + w, y + w, z], [x, y + w, z]]], "f4")
    ground, roof = q(-30, -30, 0, 60), q(-3, -3, 6, 6)
    low = q(10, 10, 1.2, 4)                                   # a shelf nobody fits under
    walls = np.concatenate([q(0, 0, 0, 0.01)])
    foot, climb = B.stands(np.concatenate([roof, low, walls]), ground)
    assert (foot[:, 2] < 1.8).all() and (climb[:, 2] > 2).all() and len(climb)
    under = foot[(np.abs(foot[:, :2] - 12) < 1.5).all(1)]
    assert not len(under)


def test_the_hole_check_meets_the_face_that_looks_at_the_eye_of_two_back_to_back():
    """Two faces in one plane, back to back: the ray met either by chance, and 117 whole pieces of Thorn were called holed."""
    from tools.kits.economy import holes as H
    a = np.array([[[0, -5, -5], [0, 5, -5], [0, 0, 5]]], "f4")
    T = np.concatenate([a[:, ::-1], a])
    y = np.linspace(-1, 1, 400)
    o, d = np.column_stack([np.full(400, 4.), y, y * 0 - 2]).astype("f4"), np.tile(np.array([-1, 0, 0], "f4"), (400, 1))
    hit, hole, _ = H.through(T, T, o, d, np.zeros(2, bool))
    assert (hit >= 0).all() and not hole.any()
