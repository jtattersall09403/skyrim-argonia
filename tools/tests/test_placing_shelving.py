"""The shelves and counters of a shell with no names, found from its triangles."""
import numpy as np
import pytest

pytest.importorskip("scipy")


def _box(x0, y0, z0, x1, y1, z1):
    from tools.places.placing.geom import box
    return np.asarray(box(x0, y0, z0, x1, y1, z1), float).reshape(-1, 3, 3)


def room():
    parts = [_box(-3, -3, -0.1, 3, 3, 0), _box(-3, 3, 0, 3, 3.1, 3), _box(-3, -3, 3, 3, 3, 3.1),
             _box(-1, -0.3, 0, 1, 0.3, 1.0),                                      # a counter in the middle of the floor
             *(_box(-2.0, 2.7, z, -0.8, 3.0, z + 0.03) for z in (0.6, 1.0, 1.4, 1.8)),       # shelves on the wall
             _box(1.5, 2.85, 1.1, 2.5, 3.0, 1.15)]                               # a sill: too narrow to lay goods on
    return np.concatenate(parts)


def test_a_counter_and_the_shelves_are_found_and_a_sill_is_not():
    from tools.places.placing.geom import Rays
    from tools.places.placing.shelving import boards
    t = room()
    rays = Rays(t)

    def cast(o, d, most=30.0):
        got = rays.cast(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)[0]
        return np.where(np.isfinite(got), got, most)
    x, y = np.meshgrid(np.arange(-2.8, 2.9, 0.2), np.arange(-2.8, 2.5, 0.2))
    stood = np.column_stack((x.ravel(), y.ravel()))
    stood = stood[(np.abs(stood[:, 0]) > 1.2) | (np.abs(stood[:, 1]) > 0.5)]
    got = boards(t, cast, [(0.0, stood)])
    tops, shelves = [b for b in got if b["counter"]], [b for b in got if not b["counter"]]
    assert len(tops) == 1 and tops[0]["wide"] == pytest.approx(2.0, abs=0.1) and tops[0]["at"][2] == pytest.approx(1.0, abs=0.02)
    assert sorted(round(b["at"][2], 2) for b in shelves) == [0.63, 1.03, 1.43, 1.83] and all(b["f"][1] < -0.9 for b in shelves)


def test_a_tread_beside_the_line_somebody_climbs_is_no_shelf():
    from tools.places.placing.shelving import by_a_stair
    rise = [[[-3.0, 2.0, 0.0], [-2.4, 2.0, 0.1], [2.4, 2.0, 3.3], [3.0, 2.0, 3.4]]]
    assert by_a_stair([-0.6, 2.1, 1.25], rise) and by_a_stair([0.0, 2.6, 1.7], rise)
    assert not by_a_stair([-0.6, 3.2, 1.25], rise)        # a shelf on the wall behind it
    assert not by_a_stair([2.0, 2.0, 0.8], rise)          # one built in under the flight


def test_goods_on_a_counter_stand_clear_of_its_grille_and_of_each_other():
    from types import SimpleNamespace as N

    from tools.places.placing.shelving import settled
    near = np.concatenate([_box(-1, -0.25, 0.9, 1, 0.25, 1.0), _box(-1, -0.02, 1.0, 0.2, 0.02, 1.6)])       # a grille along half of it
    pts = np.stack(np.meshgrid(np.arange(-0.1, 0.11, 0.04), np.arange(-0.1, 0.11, 0.04), [0.0, 0.3]), -1).reshape(-1, 3)
    pot = N(points=lambda: pts, lo=np.array([-0.1, -0.1, 0]), hi=np.array([0.1, 0.1, 0.3]))
    want = [("pot", (0.0, 0.0, 1.0, 0.0), None), ("bun", (0.0, 0.0, 0.02, 0.0), 0), ("pot", (0.1, 0.0, 1.0, 0.0), None), ("pot", (-0.9, 0.0, 1.0, 0.0), None)]
    got = settled(want, dict(pot=pot), np.array([0, 0, 1.0]), np.array([1.0, 0]), np.array([0, 1.0]), near, 2.0, 0.5)
    pots = [p for b, p, _ in got if b == "pot"]
    assert len(pots) == 3 and got[1][2] == 0
    assert all(p[0] > 0.29 or abs(p[1]) > 0.11 for p in pots)
    assert all(np.hypot(*np.subtract(a[:2], b[:2])) > 0.19 for n, a in enumerate(pots) for b in pots[:n])
    assert settled([("pot", (0.0, 0.0, 1.0, 0.0), None)], dict(pot=pot), np.array([0, 0, 1.0]), np.array([1.0, 0]), np.array([0, 1.0]),
                   np.concatenate([near, _box(-1, -0.25, 1.1, 1, 0.25, 1.2)]), 2.0, 0.5) == []        # no head room anywhere


def test_sizes_of_one_thing_are_one_ware():
    from tools.places.placing.shelving import ware
    assert ware("SoulGemPetty") == ware("SoulGemLesserFilled") == "soulgem" != ware("WineBottle01A") and ware("x")


def test_a_shelf_is_only_as_deep_as_what_is_solid_under_it():
    from tools.places.placing.geom import Rays
    from tools.places.placing.shelving import boards
    drawn, short = Rays(room()), Rays(np.concatenate([_box(-3, -3, -0.1, 3, 3, 0), _box(-1, -0.12, 0, 1, 0.3, 1.0)]))      # the counter's front edge is drawn alone

    def cast(rays):
        def one(o, d, most=30.0):
            got = rays.cast(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)[0]
            return np.where(np.isfinite(got), got, most)
        return one
    stood = np.array([[x, y] for x in np.arange(-2.8, 2.9, 0.2) for y in np.arange(-2.8, 2.5, 0.2) if abs(x) > 1.2 or abs(y) > 0.5])
    got = boards(room(), cast(drawn), [(0.0, stood)], solid=cast(short))
    assert [round(b["at"][2], 1) for b in got] == [1.0] and got[0]["at"][1] > 0.05 and got[0]["deep"] < 0.5


def test_a_ledge_under_a_lintel_is_no_shelf():
    from tools.places.placing.geom import Rays
    from tools.places.placing.shelving import boards
    stood = np.array([[x, y] for x in np.arange(-2.8, 2.9, 0.2) for y in np.arange(-2.8, 2.5, 0.2)])
    for deep, n in ((0.1, 0), (0.3, 1)):
        t = np.concatenate([_box(-3, -3, -0.1, 3, 3, 0), _box(-3, 3, 0, 3, 3.1, 3), _box(0, 3 - deep, 1.2, 1.5, 3, 1.23), _box(0, 3 - deep, 1.6, 1.5, 3, 1.63)])
        rays = Rays(t)

        def cast(o, d, most=30.0, rays=rays):
            got = rays.cast(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)[0]
            return np.where(np.isfinite(got), got, most)
        assert sum(abs(b["at"][2] - 1.23) < 0.02 for b in boards(t, cast, [(0.0, stood)])) == n


def test_the_patches_of_a_shells_level_faces_are_numbered_as_a_whole_grid_would_number_them(monkeypatch):
    """A palace's box of 3 cm cells took over two gigabytes to label (Thorn's, 26 December 2026: a batch of 3.89 GB, 1.76 since)."""
    from scipy import ndimage

    from tools.places.placing import shelving as s
    monkeypatch.setattr(s, "PART", 100)
    r = np.random.default_rng(1)
    for _ in range(60):
        pts = (r.random((r.integers(1, 900), 3)) * r.uniform(0.05, 1.2, 3)).astype("f")
        lo = pts.min(0) - s.STEP
        ij = np.floor((pts - lo) / s.STEP).astype(int)
        grid = np.zeros(tuple(ij.max(0) + 2), bool)
        grid[tuple(ij.T)] = True
        assert (ndimage.label(grid, structure=np.ones((3, 3, 3)))[0][tuple(ij.T)] == s._hang_together(pts, lo)).all()
