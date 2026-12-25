"""footing._carried: a kit piece wholly in the air is held by the piece it is fitted to; one with a leg on the land is not."""
import numpy as np

from tools.places import footing


class Shape:
    def __init__(self, pts, over):
        self.P = np.array(pts, float)
        self.lo, self.hi, self.over = self.P.min(0), self.P.max(0), over

    def clearance(self, _ground):
        return {"over": self.over}


def test_a_roofs_hip_stands_on_its_walls_and_a_house_on_its_own_feet():
    wall = Shape([[0, 0, 0], [0, 0, 100]], 0)
    hip = [[0, 0, 101], [50, 0, 150]]
    assert footing._carried(Shape(hip, 101), None, [("wall", wall)], 40) == "wall"
    assert footing._carried(Shape(hip, 10), None, [("wall", wall)], 40) is None
    assert footing._carried(Shape([[0, 0, 110], [50, 0, 150]], 110), None, [("wall", wall)], 40) is None
