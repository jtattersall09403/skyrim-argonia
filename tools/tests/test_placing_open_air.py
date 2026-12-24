"""An outdoor space taken in from its builder, and how loose things lie."""
import importlib.util
import unittest

import numpy as np

HAVE = all(importlib.util.find_spec(m) for m in ("embreex", "scipy", "shapely"))


def block(w, d, h, at=(0.0, 0.0, 0.0)):
    from tools.places.placing.geom import box
    x, y, z = at
    return box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h)


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Space(unittest.TestCase):
    def test_his_metres_become_the_spaces(self):
        from tools.places.placing.open_air import moved
        rows = moved([dict(id="a", put_at=dict(pose=[1.0, 2.0, 0.0, 90.0], cord=[50, [1.0, 2.0, 3.0]])), dict(id="b", on="a")], (10.0, 20.0, 1.0))
        self.assertEqual(rows[0]["put_at"], dict(pose=[11.0, 22.0, 1.0, 90.0], cord=[50, [11.0, 22.0, 4.0]]))
        self.assertEqual(rows[1], dict(id="b", on="a"))

    def test_his_rays_ask_the_spaces_triangles(self):
        from tools.places.placing.geom import Rays
        from tools.places.placing.open_air import Shifted
        rays = Shifted(Rays(block(2, 2, 1, (10, 20, 0))), (10.0, 20.0, 0.0))
        t, _, _ = rays.cast([[0.0, 0.0, 3.0]], (0.0, 0.0, -1.0))
        self.assertAlmostEqual(float(t[0]), 2.0, places=4)

    def test_his_ground_is_his_zones_and_a_pace_about_what_he_stood(self):
        from tools.places.placing.open_air import ground_of
        got = ground_of(dict(world=[700.0, 0.0, 0.0], zones=[dict(lo=[0, 0, 0], hi=[2, 3, 3])]), [dict(pose=[5.0, 1.0, 0.0, 0.0]), dict(id="goods")])
        self.assertEqual(got, [[980.0, 0.0, 1120.0, 140.0], [700.0, 0.0, 840.0, 210.0]])

    def test_a_wall_cell_beside_good_ground_is_grazed_and_no_more(self):
        from tools.places.placing import outdoors
        g = outdoors.Ground((0, 0), (6, 6), 0.05)
        g.kind[:3] = outdoors.BED
        self.assertTrue(g.graze()[3].all())
        self.assertFalse(g.graze()[4:].any())
        self.assertFalse(g.graze()[:3].any())


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Rest(unittest.TestCase):
    hammer = np.concatenate([block(0.03, 0.03, 0.4), block(0.12, 0.05, 0.05, (0, 0, 0.4))]) if HAVE else None

    def lies(self, tris, tip):
        from tools.places.placing.body import rot
        P = tris.reshape(-1, 3) @ (rot(tip) if tip else np.eye(3)).T
        return np.ptp(P, axis=0)

    def test_the_way_down_is_put_down(self):
        from tools.places.placing.body import rot
        from tools.places.placing.resting import tip_of
        for v in ((1, 0, 0), (0, -1, 0), (0, 0, 1), (0.3, -0.5, 0.2), (0.6, 0.0, -0.8)):
            v = np.array(v, float) / np.linalg.norm(v)
            self.assertTrue(np.allclose(rot(tip_of(v)) @ v, (0, 0, -1), atol=1e-3), v)
        self.assertIsNone(tip_of((0, 0, -1)))

    def test_a_hammer_lies_as_its_makers_lay_it(self):
        from tools.places.placing.resting import on_end, rest_of
        side = np.array([[0, 1, 0]] * 5 + [[0.05, 0.99, 0]] * 4 + [[1, 0, 0]] * 3, float)
        tip = rest_of(self.hammer, side / np.linalg.norm(side, axis=1)[:, None])
        self.assertLess(self.lies(self.hammer, tip)[2], 0.13)
        self.assertTrue(on_end(self.hammer))
        self.assertFalse(on_end(self.hammer, tip))

    def test_leaned_in_a_basket_by_its_makers_it_still_lies_on_a_table(self):
        from tools.places.placing.resting import rest_of
        self.assertLess(self.lies(self.hammer, rest_of(self.hammer, np.array([[0, 0, -1.0]] * 6)))[2], 0.13)

    def test_a_jug_stands(self):
        from tools.places.placing.resting import rest_of
        jug = block(0.14, 0.14, 0.3)
        self.assertIsNone(rest_of(jug))
        self.assertIsNone(rest_of(jug, np.array([[0, 0, -1.0]] * 6)))

    def test_the_games_own_hammer_and_jug(self):
        import json

        from tools.places.placing.resting import OUT
        t = json.loads(OUT.read_text())["tips"]
        self.assertAlmostEqual(abs(t["Skyrim.esm:05CAE1"][0]), 90, delta=5)       # the smith's hammer
        self.assertIsNone(t["Skyrim.esm:0B9BCC"])


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Few(unittest.TestCase):
    def test_no_top_holds_a_heap_of_one_thing(self):
        from tools.places.placing import lay
        from tools.places.placing.body import Body
        top = Body.measure("top", block(2.0, 0.8, 0.9))
        items = [("knife", Body.measure("k", block(0.2, 0.03, 0.02))), ("jug", Body.measure("j", block(0.1, 0.1, 0.2)))]
        for got in (lay.strew(lay.boards(top)[-1], items, ["t"], 30, 0.9, most=3), lay.row(lay.boards(top)[-1], items, ["t"], most=3)):
            keys = [k for k, _ in got]
            self.assertTrue(0 < keys.count("knife") <= 3 and 0 < keys.count("jug") <= 3, keys)


if __name__ == "__main__":
    unittest.main()
