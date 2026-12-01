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
