"""Steep cover: every sample steeper than the row's degrees is offered a cliff piece (a boulder on every third), from
the region's own cliff-face mix, else the province's."""
from types import SimpleNamespace

import numpy as np

from tools.newworld.place import place as P


def _pal(rows):
    cls = {"c1": "cliff", "c2": "cliff", "b1": "boulder", "t1": "canopy_tree"}
    return SimpleNamespace(habs=["none", "forest", "cliff_face"], rows=rows, class_of=cls)


def test_region_mix_then_province_fallback():
    pal = _pal({(0, 2): [("c1", 8.0), ("b1", 2.0)], (1, 1): [("t1", 5.0)], (3, 2): [("c2", 4.0)]})
    assert P.steep_mix(pal, 0, "cliff") == [("c1", 8.0)]
    assert P.steep_mix(pal, 1, "cliff") == [("c1", 8.0), ("c2", 4.0)]  # region 1 grows no cliff face
    assert P.steep_mix(pal, 1, "boulder") == [("b1", 2.0)]


def test_candidates_on_every_steep_sample():
    pal = _pal({(0, 2): [("c1", 8.0), ("b1", 2.0)]})
    slope = np.zeros((32, 32), np.uint8); slope[5, 5:11] = 60; slope[9, 9] = 44
    hab = np.full((32, 32), 2); reg = np.zeros((32, 32), int)
    W = SimpleNamespace(slope=slope)
    out = P.steep_candidates(W, pal, np.random.default_rng(1), 0, 0, hab, reg, 0.0, 4096.0, 45)
    cl = [o for o in out if o[2] == "c1"]; bo = [o for o in out if o[2] == "b1"]
    assert len(cl) == 6 and len(bo) == 6  # a small face: a boulder offered on every sample
    slope[20:24, 0:10] = 60  # 46 samples: a boulder on every third
    out = P.steep_candidates(W, pal, np.random.default_rng(1), 0, 0, hab, reg, 0.0, 4096.0, 45)
    assert sum(o[2] == "b1" for o in out) == 16
    assert all(5 * P.SAMPLE <= o[0] < 11 * P.SAMPLE and 4096 - 6 * P.SAMPLE <= o[1] <= 4096 - 5 * P.SAMPLE for o in cl)
    assert all(o[3] == 2 for o in out)
