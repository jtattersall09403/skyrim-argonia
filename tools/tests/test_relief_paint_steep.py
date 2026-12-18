"""The relief's steep faces are painted dark rock, never the base's rock_grass clay (relief_paint.painter)."""
import numpy as np

from tools.newworld.world import relief_paint as rp
from tools.newworld.world import texture as tx


def test_a_face_over_45_degrees_is_rock_alone_and_a_gentle_slope_keeps_the_base(monkeypatch):
    slope = np.array([[10.0, 38.0, 41.5, 45.0, 70.0]], np.float32)
    clay = tx.vec({"rock_grass": 1.0})

    class Base:
        def __init__(self, legend):
            self.arr = {"slope": slope}

        def weights(self, r0, r1, c0, c1):
            return np.broadcast_to(clay, slope.shape + clay.shape).copy(), np.zeros(slope.shape), None

    monkeypatch.setattr(tx, "Painter", Base)
    w, _, _ = rp.painter({}).weights(0, 1, 0, 5)
    rock = w[..., tx.MI["rock"]] + w[..., tx.MI["rock2"]]
    assert rock[0, 0] == 0 and rock[0, 1] == 0
    assert 0.4 < rock[0, 2] < 0.6
    assert rock[0, 3] > 0.999 and rock[0, 4] > 0.999
    assert w[0, 4, tx.MI["rock_grass"]] < 1e-6
