"""A thing's tops read from its triangles (tools/places/placing/body.py)."""
import unittest

try:
    import numpy as np

    from tools.places.placing import lay
    from tools.places.placing.body import Body
except ImportError:
    np = None


def box(lo, hi):
    """Twelve triangles, facing out."""
    p = [[(lo, hi)[(i >> k) & 1][k] for k in range(3)] for i in range(8)]
    q = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))
    return [[p[a], p[b], p[c]] for f in q for a, b, c in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]


@unittest.skipIf(np is None, "the kit's python only")
class Tops(unittest.TestCase):
    def bench(self, rail: float):
        """A seat 1.5 by 0.5 m, 0.45 high, with a rail `rail` deep low over the back of it."""
        t = box((-0.75, -0.25, 0.0), (0.75, 0.25, 0.45)) + box((-0.75, 0.25 - rail, 0.5), (0.75, 0.25, 0.55))
        return Body.measure("bench", t)

    def test_a_seat_partly_under_its_back_rail_takes_things_on_the_rest(self):
        seats = [b for b in lay.boards(self.bench(0.15)) if abs(b.z - 0.45) < 0.01]
        self.assertEqual(len(seats), 1)

    def test_a_board_wholly_under_another_takes_nothing(self):
        self.assertFalse([b for b in lay.boards(self.bench(0.45)) if abs(b.z - 0.45) < 0.01])
