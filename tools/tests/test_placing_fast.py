"""The placing modules' C loops give the numpy lines' own bits (tools/places/placing/fast.py)."""
import numpy as np
import pytest

from tools.places.placing import fast
from tools.places.placing.geom import in_parts
from tools.places.placing.survey import Grid


def triangles(n, kind, seed=3):
    rng = np.random.default_rng(seed)
    size = rng.choice([0.0, 0.01, 0.1, 0.7, 4.0], (n, 1, 1))
    return (rng.random((n, 1, 3)) * [12, 9, 5] - 3 + (rng.random((n, 3, 3)) - 0.5) * size).astype(kind)


@pytest.fixture
def by_numpy(monkeypatch):
    def call(f, *a):
        with monkeypatch.context() as m:
            m.setattr(fast, "lib", lambda: None)
            return f(*a)
    return call


@pytest.mark.parametrize("kind", ["f", "d"])
@pytest.mark.parametrize("step", [0.005, 0.03, 0.04])
def test_the_points_are_in_parts_own(kind, step, by_numpy):
    if fast.lib() is None:
        pytest.skip("no compiler here")
    t = triangles(4600 if step > 0.01 else 60, kind)
    want = np.concatenate([p.reshape(-1, 3) for _, p in in_parts(t, step)])
    got = fast.points(t, step)
    assert got.dtype == want.dtype and got.tobytes() == want.tobytes()
    assert by_numpy(fast.points, t, step).tobytes() == want.tobytes()
    assert fast.points(t[:0], step).shape == (0, 3)


def test_the_room_grid_and_its_tops_are_as_numpy_reads_them(by_numpy):
    t = triangles(4600, "f")
    P = t.reshape(-1, 3)
    lo = P.min(0) - 0.5
    shape = tuple(int(v) for v in np.ceil((P.max(0) + 0.5 - lo) / 0.05).astype(int) + 1)
    a, b = Grid(shape), Grid(shape)
    fast.fill(a, t, lo, 0.05)
    by_numpy(fast.fill, b, t, lo, 0.05)
    assert a.bits.any() and np.array_equal(a.bits, b.bits)
    got, want = fast.tops(t, lo, 0.05, shape), by_numpy(fast.tops, t, lo, 0.05, shape)
    assert all(np.array_equal(g, w) and g.dtype == w.dtype for g, w in zip(got, want))


@pytest.mark.parametrize("spread", [5, 40, 100000])
def test_cells_once_each_are_uniques_own(spread):
    c = np.random.default_rng(1).integers(-spread, spread, (3000, 3))
    for q in (c, c[:, :2], c[:0]):
        want = np.unique(q, axis=0) if len(q) else q
        assert np.array_equal(fast.cells(q), want) and fast.cells(q).dtype == want.dtype


def test_the_lowest_over_each_cell_is_as_numpy_reads_it(by_numpy):
    t = triangles(300, "d")
    a = np.full((400, 300), 1.5)
    b = a.copy()
    fast.lowest(t, 0.02, 0.1, 1.4, 0.04, [-60, -60], a)
    by_numpy(fast.lowest, t, 0.02, 0.1, 1.4, 0.04, [-60, -60], b)
    assert (a < 1.5).any() and np.array_equal(a, b)


def boxes(n=60):
    rng = np.random.default_rng(5)
    a = rng.choice([0.0, 90.0, 30.0], n) * np.pi / 180
    R = np.array([[[np.cos(x), -np.sin(x), 0], [np.sin(x), np.cos(x), 0], [0, 0, 1]] for x in a])
    return rng.random((n, 3)) * 6, rng.random((n, 3)) * 0.8 + 0.05, R


def test_the_points_in_boxes_are_as_numpy_finds_them(by_numpy):
    c, h, R = boxes()
    p = np.random.default_rng(6).random((3000, 3)) * 6
    reach = np.einsum("nij,nj->ni", np.abs(R), h) + 1e-6
    for skin in (0.0, 0.03):
        got = fast.inside(p, c, h, R, reach, skin)
        assert got.any() and np.array_equal(got, by_numpy(fast.inside, p, c, h, R, reach, skin))


def test_near_is_every_triangle_whose_box_reaches_in(by_numpy):
    t = np.concatenate([triangles(3000, "d"), [[[-9, -9, 0], [30, 0, 0], [0, 30, 1]]]])
    a, b = fast.Near(t), by_numpy(fast.Near, t)
    for lo, hi in (([0, 0, 0], [1, 1, 1]), ([-50, -50, -50], [50, 50, 50]), ([90, 0, 0], [91, 1, 1]), ([-3, 2, 0.5], [6, 2.1, 0.6])):
        for strict in (False, True):
            assert np.array_equal(a.ask(lo, hi, strict), b.ask(lo, hi, strict))


def test_near_finds_a_tall_thin_triangle_all_the_way_up():
    t = np.concatenate([triangles(200, "d"), [[[5, 5, 0], [5.1, 5, 0], [5, 5, 9]]]])     # a wall's: missed past its third metre, a chest stood through it
    assert all(200 in fast.Near(t).ask([4.9, 4.9, z], [5.2, 5.2, z + 0.2]) for z in range(9))


def test_how_far_alone_is_as_the_whole_cast_says():
    from tools.places.placing.geom import Rays
    r = Rays(triangles(4000, "d"))
    o = np.random.default_rng(7).random((500, 3)) * 4 - 2
    for d, most in (([0, 0, -1.0], 30.0), ([0.6, 0.8, 0.0], 0.5)):
        t = r.cast(o, d, most)[0]
        got = r.far(o, d, most)
        assert np.isfinite(t).any() and np.array_equal(got, np.where(np.isfinite(t), t, most)) and got.dtype == np.where(np.isfinite(t), t, most).dtype


def test_a_ray_with_an_end_answers_as_one_without_it_does_within_its_reach():
    from tools.places.placing.geom import Rays
    r = np.random.default_rng(5)
    R = Rays.of(r.random((3000, 1, 3)) * 8 + r.random((3000, 3, 3)) * 0.6)
    o, d = r.random((2000, 3)) * 8, r.normal(size=(2000, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    t, prim, n = R.cast(o, d)
    for reach in (0.2, 1.5, np.linspace(0.01, 3, 2000)):
        hit = np.isfinite(t) & (t <= reach)
        got = R.cast(o, d, reach)
        assert hit.any() and np.array_equal(got[0], np.where(hit, t, np.inf)) and np.array_equal(got[1], np.where(hit, prim, -1))
        assert np.array_equal(got[2], np.where(hit[:, None], n, 0.0))


def test_the_shell_in_hand_has_one_tree():
    from tools.places.placing import geom
    t = np.random.default_rng(6).random((50, 3, 3))
    assert geom.Rays.of(t) is geom.Rays.of(t.copy()) and geom.Rays.of(t) is not geom.Rays.of(t + 1)
    for k in range(9):
        geom.Rays.of(t + k)
    assert len(geom._TREES) <= 4


@pytest.mark.parametrize("seed", range(6))
def test_where_a_shape_fits_is_as_the_convolution_says(seed, by_numpy):
    r = np.random.default_rng(seed)
    bad, mask = r.random((40 + seed, 63)) < 0.04, r.random((5, 7 + seed)) < 0.5
    mask[2, 3] = True
    got = fast.fits(bad, mask)
    want = by_numpy(lambda: fast.fits(bad, mask))
    assert len(got) and np.array_equal(got, want)
    assert all(not (bad[i:i + 5, j:j + 7 + seed] & mask).any() for i, j in got)
    assert not len(fast.fits(np.ones((9, 9), bool), mask[:, :7])) and not len(fast.fits(bad[:3], mask))
