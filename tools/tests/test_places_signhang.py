"""signhang: the hung disc's beam is let into the post's real surface, its discs hang under the beam's outer end with
their faces across the beam, and a flat banner's back meets the wall's face."""
import math

import numpy as np

from tools.places import signhang as sh, xform

BOUNDS = {sh.BEAM: [[-11, -71, -9], [11, 71, 9]], sh.ROPE: [[-2, -6, -62], [1, 2, 0]],
          sh.CHIME: [[-77, -7, -18], [75, 18, 79]], "disc": [[-16.6, -16.6, 27.2], [16.6, 16.6, 31.5]]}


def wall(x0: float) -> np.ndarray:
    """A wall face at x = x0 facing +x, two triangles, 1000 units square."""
    a, b, c, d = [x0, -500, -500], [x0, 500, -500], [x0, 500, 500], [x0, -500, 500]
    return np.array([[a, b, c], [a, c, d]], float)


def world_points(row: dict, pts) -> np.ndarray:
    m = np.asarray(xform.matrix(row["pos"], row["rot"], row["scale"]), float)
    return np.asarray(pts, float) @ m[:3, :3].T + m[:3, 3]


def test_beam_let_into_the_post_and_discs_hung_across():
    at = np.array([10.0, 0.0, 200.0])                      # the beam's top meets the wall at x = 10, heading east
    depth = sh.seat_depth(wall(10.0), at, *sh.frame(90)[:1], sh.end_face(BOUNDS, 90))
    assert math.isclose(depth, -sh.SET_IN, abs_tol=1e-6)    # the end goes 3 cm past the face, never clear of it
    rows = {r["id"].split("SIGNT")[-1]: r for r in sh.hanging("p", "T", "disc", at, 90, depth, BOUNDS, "w")}
    beam = world_points(rows["BEAM"], [[0, -71, 9], [0, 71, 9]])
    assert beam[:, 0].min() < 10 < beam[:, 0].max()          # the inner end inside the wall, the beam out east
    assert np.allclose(beam[:, 2], 200.0, atol=0.01)         # its top at the given height
    for k in "AB":
        d = world_points(rows[f"DISC{k}"], [[16.6, 0, 29.35], [-16.6, 0, 29.35], [0, 16.6, 29.35], [0, -16.6, 29.35]])
        assert np.ptp(d[:, 1]) < 10                          # the disc's plane runs along the beam (x) and up (z)
        assert d[:, 2].max() < 200 - 18 * 0.6 - sh.TIE + 1   # its top under the beam by the ties' drop
        assert d[:, 0].max() <= beam[:, 0].max()             # inside the beam's outer end
    for k in "AB":                                           # each tie's knot under the beam, inside its length
        t = rows[f"TIE{k}"]["pos"]
        assert 10 < t[0] < beam[:, 0].max() and abs(t[2] - (200 - 18 * 0.6 + 1)) < 0.01


def test_flat_banner_back_on_the_wall():
    # a banner leaning 27 degrees at rest: a flat sheet from the origin down along -z, leaning out along -x
    a = math.radians(27)
    tip = [-183 * math.sin(a), 0, -183 * math.cos(a)]
    tris = np.array([[[0, -45, 0], [0, 45, 0], [tip[0], 45, tip[2]]], [[0, -45, 0], [tip[0], 45, tip[2]], [tip[0], -45, tip[2]]]])
    got = sh.flat("p", "T", "b", tris, 27, [10, 0, 300], 90, wall(10.0), "w")
    p = world_points(got["row"], tris.reshape(-1, 3))
    assert np.ptp(p[:, 0]) < 1.0                             # upright: the sheet stands in one plane
    assert math.isclose(p[:, 0].min(), 10 + sh.GAP, abs_tol=0.01)   # its back just off the wall's face
    assert math.isclose(p[:, 2].max(), 300, abs_tol=0.01)    # its top at the given height


def test_trade_banner_hangs_upright_from_its_rod_across_the_beam():
    a = math.radians(27)
    tip = [-183 * math.sin(a), 0, -183 * math.cos(a)]
    tris = np.array([[[0, -45, 0], [0, 45, 0], [tip[0], 45, tip[2]]], [[0, -45, 0], [tip[0], 45, tip[2]], [tip[0], -45, tip[2]]]])
    at = np.array([10.0, 0.0, 230.0])
    rows = {r["id"].split("SIGNT")[-1]: r for r in sh.trade_banner("p", "T", "b", tris, 27, at, 90, -sh.SET_IN, BOUNDS, "w")}
    assert set(rows) == {"BEAM", "ROD", "BANNER", "TIEA", "TIEB"}
    p = world_points(rows["BANNER"], tris.reshape(-1, 3))
    assert np.ptp(p[:, 1]) < 1.0                             # upright, its face across the beam (looking north and south)
    beam = world_points(rows["BEAM"], [[0, -71, 9], [0, 71, 9]])
    assert beam[:, 0].min() < p[:, 0].min() and p[:, 0].max() < beam[:, 0].max()   # under the beam, within its length
    rod = world_points(rows["ROD"], [[0, 0, 0]])[0]
    assert math.isclose(p[:, 2].max(), rod[2], abs_tol=0.5)  # its top edge on the rod's middle
    assert rod[2] < 230 - 18 * 0.6 - sh.TIE + 1             # the rod under the beam by the ties' drop
    assert abs(np.ptp(p[:, 2]) - 183 * 0.55) < 2             # 1.5 m long at the trade banner's scale


def test_wall_disc_lies_on_the_wall_face_out_picture_upright():
    got = sh.wall_disc("p", "T", "disc", [10, 0, 150], 90, wall(10.0), BOUNDS, "w")
    r = got["row"]
    assert r["id"] == "p.SIGNTDISC" and r["scale"] == sh.WALL_DISC_SCALE
    back = world_points(r, [[16.6, 0, 27.2], [-16.6, 0, 27.2], [0, 16.6, 27.2], [0, -16.6, 27.2]])
    face = world_points(r, [[0, 0, 31.5]])[0]
    assert np.allclose(back[:, 0], 10 + sh.GAP, atol=0.01)   # its back just off the wall's face
    assert face[0] > back[:, 0].max()                         # the painted face (model +Z) out
    assert math.isclose(back[:, 2].mean(), 150, abs_tol=0.01)  # its centre at z
    top, bottom = world_points(r, [[0, 16.6, 31.5], [0, -16.6, 31.5]])
    assert top[2] > bottom[2] and abs(top[1] - bottom[1]) < 0.01   # the picture's top (model +Y, seen on the disc) up


def test_flat_on_rod_rod_let_into_the_post_cloth_on_its_front_ties_over_it():
    a = math.radians(27)
    tip = [-183 * math.sin(a), 0, -183 * math.cos(a)]
    tris = np.array([[[0, -45, 0], [0, 45, 0], [tip[0], 45, tip[2]]], [[0, -45, 0], [tip[0], 45, tip[2]], [tip[0], -45, tip[2]]]])
    rows = {r["id"].split("SIGNT")[-1]: r for r in sh.flat_on_rod("p", "T", "b", tris, 27, [10, 0, 300], 90, wall(10.0),
                                                                  BOUNDS, "w", 0.4)}
    assert set(rows) == {"ROD", "BANNER", "TIEA", "TIEB"}
    assert rows["ROD"]["kind"] == "static" and {rows[k]["kind"] for k in ("BANNER", "TIEA", "TIEB")} == {sh.HUNG}
    from tools.places.check import SOLID
    assert sh.HUNG not in SOLID                                          # a hanging on a wall stands inside nothing
    rod =world_points(rows["ROD"], [[-11, 0, 0], [11, 0, 0], [0, -71, 0], [0, 71, 0], [0, 0, 9]])
    assert math.isclose(rod[:2, 0].min(), 10 - sh.SET_IN, abs_tol=0.01)   # its back let into the wall
    assert np.ptp(rod[2:4, 0]) < 0.01 and np.ptp(rod[2:4, 1]) > 50       # along the wall
    assert math.isclose(rod[:4, 2].mean(), 300, abs_tol=0.01)
    p = world_points(rows["BANNER"], tris.reshape(-1, 3))
    assert np.ptp(p[:, 0]) < 1.0                                         # upright
    assert math.isclose(p[:, 0].min(), rod[:2, 0].max() + sh.GAP, abs_tol=0.01)   # its back on the rod's front
    assert math.isclose(p[:, 2].max(), 300, abs_tol=0.01)               # its top on the rod's middle
    for k in "AB":
        t = world_points(rows[f"TIE{k}"], [[0, 0, 0], [0, 0, -62]])
        assert t[0, 2] > rod[4, 2] and t[1, 2] < 300 - 9 * 0.4           # over the rod's top, down past its underside
        assert t[0, 0] > p[:, 0].max()                                   # in front of the cloth
        assert abs(t[0, 1]) < 45 * 0.4                                   # at the cloth's top corners


def test_flat_on_rod_on_a_pole_narrower_than_the_cloth():
    # a pole 30 units wide facing +x: the rod is let into it; the cloth, wider than the pole, hangs from the rod
    a = math.radians(27)
    tip = [-183 * math.sin(a), 0, -183 * math.cos(a)]
    tris = np.array([[[0, -45, 0], [0, 45, 0], [tip[0], 45, tip[2]]], [[0, -45, 0], [tip[0], 45, tip[2]], [tip[0], -45, tip[2]]]])
    q = [[10, -15, -500], [10, 15, -500], [10, 15, 500], [10, -15, 500]]
    pole = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], float)
    rows = {r["id"].split("SIGNT")[-1]: r for r in sh.flat_on_rod("p", "T", "b", tris, 27, [10, 0, 300], 90, pole,
                                                                  BOUNDS, "w", 0.5)}
    rod = world_points(rows["ROD"], [[-11, 0, 0], [11, 0, 0]])
    p = world_points(rows["BANNER"], tris.reshape(-1, 3))
    assert np.ptp(p[:, 1]) > 30                                          # the cloth is wider than the pole
    assert math.isclose(p[:, 0].min(), rod[:, 0].max() + sh.GAP, abs_tol=0.01)   # its back on the rod's front
    assert math.isclose(p[:, 2].max(), 300, abs_tol=0.01)


def test_a_skinned_banner_row_carrying_a_tilt_fails_the_check(monkeypatch):
    from tools.places import signhang
    monkeypatch.setattr(signhang, "is_banner", lambda b: True)
    monkeypatch.setattr(signhang, "skinned", lambda b: True)
    monkeypatch.setattr(signhang, "cloth_tris", lambda b: None)
    refs = [{"id": "b1", "base": "x", "pos": [0, 0, 0], "rot": [0.47, 0, 1.0]},
            {"id": "b2", "base": "x", "pos": [0, 0, 0], "rot": [0, 0, 1.0]}]
    got = signhang.faults(refs, {"x": {}})
    assert len(got) == 1 and got[0].startswith("banner b1: a skinned cloth tilted 27 degrees")


def test_a_hanging_in_a_room_is_kept_to_its_own_wall():
    import numpy as np

    from tools.places.signhang import near_wall
    wall = np.array([[[0, 0, 0], [10, 0, 0], [0, 0, 10]]], float)          # facing north from y 0
    other = wall + [0, 150, 0]
    got = near_wall(np.concatenate([wall, other]), (0, 0, 5), 0.0)
    assert len(got) == 1 and got[0][0][1] == 0


def test_the_signs_are_read_again_only_for_what_they_read(tmp_path, monkeypatch):
    from tools.places.look import piecekeep
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    mesh = {"sign.nif": "s1", "wall.nif": "w1"}
    monkeypatch.setattr(piecekeep, "mesh_key", lambda p: mesh.get(p.get("model")))
    ran = []
    monkeypatch.setattr(sh, "sign_faults", lambda refs, bases, ground, only=None: ran.append([r["id"] for r in refs]) or ["x"])
    bases = {"S": {"edid": "InnSign", "model": "sign.nif"}, "W": {"edid": "Wall", "model": "wall.nif", "type": "STAT"},
             "P": {"edid": "Reed", "model": "reed.nif"}}
    assert sh._is_part({"id": "a.SIGN1BOARD"}, bases["S"])
    refs = [{"id": "a.SIGN1BOARD", "base": "S", "kind": "static", "pos": [0, 0, 0]}, {"id": "w", "base": "W", "kind": "building", "pos": [9, 0, 0]},
            {"id": "p", "base": "P", "kind": "plant", "pos": [50, 0, 0]}]
    ask = lambda rs: sh.kept_faults("a", rs, bases, None)  # noqa: E731
    assert ask(refs) == ["x"] and ran == [["a.SIGN1BOARD", "w"]]
    ask([*refs[:2], {**refs[2], "pos": [60, 0, 0]}])                                # a plant moved: nothing a sign reads
    assert len(ran) == 1
    ask([refs[0], {**refs[1], "pos": [10, 0, 0]}, refs[2]])                         # the wall moved
    mesh["wall.nif"] = "w2"
    ask(refs)                                                                      # the wall's model changed
    assert len(ran) == 3
    assert sh.kept_faults("a", refs[1:], bases, None) == [] and len(ran) == 3    # no sign at all
