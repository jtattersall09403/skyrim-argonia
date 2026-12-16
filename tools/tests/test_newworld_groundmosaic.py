"""The ragged road edge, the verge's spots and a swathe's spots (tools/newworld/world/groundmosaic.py)."""
import numpy as np

from tools.newworld.world import groundmosaic as gm

Q = gm.Q
MAXL = 6
ROAD = np.zeros(256, bool)
ROAD[[1, 2]] = True            # 1 a track, 2 the verge
VERGE = np.zeros(256, bool)
VERGE[2] = True
GRASSY = np.zeros(256, bool)
GRASSY[[3]] = True             # 3 grassy ground, 4 its grassless twin, 5 rock


def quad(mats, W):
    row = np.zeros(1 + MAXL + (MAXL - 1) * Q * Q, np.uint8)
    return gm.encode(row, MAXL, mats, np.asarray(W, float))


def coords(ox=0.0, oy=0.0):
    r, c = np.divmod(np.arange(Q * Q), Q)
    return ox + c * gm.VERTEX_M, oy + r * gm.VERTEX_M


def test_decode_encode_round_trip():
    W = np.stack([np.full(Q * Q, 0.5), np.full(Q * Q, 0.3), np.full(Q * Q, 0.2)])
    mats, got = gm.decode(quad([3, 2, 5], W), MAXL)
    assert mats == [3, 2, 5] and np.abs(got - W).max() < 1 / 255 + 1e-9


def test_a_shared_vertex_gets_the_same_weights_in_every_layer_order():
    xm, ym = coords(100.0, 40.0)
    e = np.linspace(0.6, 7.0, Q * Q)
    z = np.zeros(Q * Q, bool)
    t = np.zeros(Q * Q, bool)
    W = np.stack([np.full(Q * Q, 0.4), np.full(Q * Q, 0.35), np.full(Q * Q, 0.25)])
    a_m, a_W = [3, 2, 5], W
    b_m, b_W = [5, 3, 2], W[[2, 0, 1]]
    out = []
    for mats, WW in ((a_m, a_W), (b_m, b_W)):
        WW = gm.edge(WW, mats, ROAD, e, np.ones(Q * Q), xm, ym, z, GRASSY)
        WW = gm.verge(WW, mats, ROAD, VERGE, e, xm, ym, z, GRASSY, t)
        out.append({m: WW[k] for k, m in enumerate(mats)})
    for m in (2, 3, 5):
        assert np.abs(out[0][m] - out[1][m]).max() < 1e-9


def test_the_edge_wanders_and_the_surface_keeps_its_road():
    xm, ym = coords()
    xm = np.linspace(0, 120, Q * Q)
    e = np.where(np.arange(Q * Q) % 2, 0.2, 3.0)
    W = np.stack([np.full(Q * Q, 0.5), np.full(Q * Q, 0.5)])
    got = gm.edge(W, [5, 1], ROAD, e, np.ones(Q * Q), xm, np.zeros(Q * Q), np.zeros(Q * Q, bool), GRASSY)
    on = e < gm.EDGE_IN_M
    assert np.allclose(got[:, on], W[:, on])
    assert got[1, ~on].std() > 0.05                 # the road's weight at 3 m varies along the road
    assert np.allclose(got.sum(0), 1)


def test_verge_spots_give_the_ground_its_place_and_never_grass_on_the_zero_set():
    xm, ym = coords(7.0, 3.0)
    e = np.full(Q * Q, 3.0)
    W = np.stack([np.full(Q * Q, 0.4), np.full(Q * Q, 0.6)])
    t = np.zeros(Q * Q, bool)
    got = gm.verge(W, [3, 2], ROAD, VERGE, e, xm, ym, np.zeros(Q * Q, bool), GRASSY, t)
    spots = got[1] < 0.6 - 1e-9
    assert 0.1 < spots.mean() < 0.7 and np.allclose(got[0][spots], 0.4 + 0.6 * gm.VERGE_SHARE)
    z = np.ones(Q * Q, bool)
    got = gm.verge(W, [3, 2], ROAD, VERGE, e, xm, ym, z, GRASSY, t)
    assert np.allclose(got, W)                       # the only ground is grassy, and the zero set takes none


def test_a_swathe_breaks_into_spots_with_a_companion_inside_the_quadrant_only():
    xm, ym = coords(500.0, 900.0)
    W = np.ones((1, Q * Q))
    S = np.ones(Q * Q, bool)
    mats, got = gm.swathe(W, [5], ROAD, GRASSY, np.zeros(Q * Q, bool), S, xm, ym, 4)
    assert mats == [5, 4]
    edge = np.zeros((Q, Q), bool)
    edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    assert np.allclose(got[0][edge.reshape(-1)], 1)   # a shared edge vertex never changes
    share = (got[1] > 0).mean()
    assert 0.1 < share < 0.6


def test_one_texture_areas_keeps_only_the_big_ones():
    dom = np.zeros((40, 40), np.int16)
    dom[:, 20:] = 1
    dom[5:8, 25:28] = 2
    got = gm.one_texture_areas(dom, np.ones_like(dom, bool), 100)
    assert got[0, 0] and got[0, 39] and not got[6, 26]


def test_a_base_that_weighs_nothing_is_left_nothing_by_the_rounding():
    W = np.stack([np.zeros(Q * Q), np.full(Q * Q, 1 / 3), np.full(Q * Q, 1 / 3), np.full(Q * Q, 1 / 3)])
    _, got = gm.decode(quad([3, 2, 5, 4], W), MAXL)
    assert got[0].max() == 0


def test_the_edge_never_makes_a_road_vertex_over_grass():
    """#128 item 24: the ragged edge raised the road to 0.9 or more where grassy ground stayed beside it (8-15
    quadrants of the world file broke the road grass rule); where grass remains the road stops short of a road vertex."""
    xm = np.linspace(0, 400, Q * Q)
    e = np.full(Q * Q, 0.6)                         # just past the surface: the ramp wants nearly all road
    W = np.stack([np.full(Q * Q, 0.3), np.full(Q * Q, 0.7)])
    got = gm.edge(W, [3, 1], ROAD, e, np.ones(Q * Q), xm, np.zeros(Q * Q), np.zeros(Q * Q, bool), GRASSY)
    road_b = np.rint(got[1] * 255)
    assert road_b.max() <= gm.ROAD_VERTEX_CAP * 255 + 1e-6 and (np.rint(got[0] * 255) > 0).all()
    rock = gm.edge(W, [5, 1], ROAD, e, np.ones(Q * Q), xm, np.zeros(Q * Q), np.zeros(Q * Q, bool), GRASSY)
    assert rock[1].max() > gm.ROAD_VERTEX_CAP       # grassless ground: the road may take the vertex whole
