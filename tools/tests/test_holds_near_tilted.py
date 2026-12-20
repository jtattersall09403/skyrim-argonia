"""A tilted piece's hang test reads only the model points near the asked spot (a k-d tree per model) and answers as
posing its whole cloud does (Helstrom's footing 164.6 -> 71.1 CPU s, the same 23 findings)."""
import numpy as np

from tools.places import shape, xform
from tools.places.look import geom

shape.register("test/hang/limb.nif", np.array(shape.box_tris([-300, -20, 400], [300, 20, 440])).reshape(-1, 3),
               np.arange(36))


def brute(T, x, y, z0, z1):
    P = T.P
    d = np.hypot(P[:, 0] - x, P[:, 1] - y)
    return bool(((d <= geom.HANG_REACH) & (P[:, 2] >= z0) & (P[:, 2] <= z1)).any())


def test_tilted_answers_as_the_whole_cloud():
    p = {"id": "t", "model": "test/hang/limb.nif", "m": xform.matrix([100, 50, 0], [0.3, 0.2, 1.1], 1.3),
         "lo": [-300, -20, 400], "hi": [300, 20, 440]}
    T = shape.posed(p)
    rng = np.random.default_rng(1)
    for _ in range(200):
        x, y = rng.uniform(-400, 600, 2)
        z = rng.uniform(300, 700)
        assert geom._holds_near(T, x, y, z - 20, z + 60) == brute(T, x, y, z - 20, z + 60)
