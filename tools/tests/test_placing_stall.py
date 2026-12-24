"""The wares on a stall the city built whole: on its counter and its low steps, never on its roof's timbers."""
import numpy as np

from tools.places.placing import stall


def _box(lo, hi):
    (a, b, c), (d, e, f) = lo, hi
    v = np.array([(a, b, c), (d, b, c), (d, e, c), (a, e, c), (a, b, f), (d, b, f), (d, e, f), (a, e, f)], float)
    quads = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return np.array([v[list(t)] for q in quads for t in (q[:3], (q[0], q[2], q[3]))])


def _pot(_base):
    from tools.places.placing.body import Body
    from tools.places.placing.geom import box
    return Body.measure("pot", box(-0.07, -0.07, 0.0, 0.07, 0.07, 0.2))


def test_the_steps_are_filled_and_the_roof_beam_is_not():
    steps = np.concatenate([_box((-1.0, y, 0.0), (1.0, y + 0.35, z)) for y, z in ((-0.6, 0.36), (-0.25, 0.62), (0.1, 0.88))])
    beam = _box((-1.0, 0.1, 2.0), (1.0, 0.45, 2.1))
    ground = np.array([[(-6, -6, 0), (6, -6, 0), (6, 6, 0)], [(-6, -6, 0), (6, 6, 0), (-6, 6, 0)]], float)
    got = stall.stocked(np.concatenate((steps, beam)), ground, ["pot"], [], "t", _pot)
    high = {round(p[2], 1) for _b, p in got}
    assert high == {0.4, 0.6, 0.9}, high
