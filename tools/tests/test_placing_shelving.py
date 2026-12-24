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
    assert sorted(round(b["at"][2], 2) for b in shelves) == [0.63, 1.03, 1.43] and all(b["f"][1] < -0.9 for b in shelves)
