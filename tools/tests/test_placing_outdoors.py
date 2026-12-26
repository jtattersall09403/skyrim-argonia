"""Open ground read and proved, on a made-up court (run in the kit's interpreter:
`<kit>/.venv/bin/python -m unittest tools.tests.test_placing_outdoors`; skipped where Embree is not)."""
import json
import math
import unittest
from pathlib import Path

import numpy as np

try:
    import embreex  # noqa: F401
    import shapely  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False

from tools.tests.test_placing_assets import box


def court(fall=0.0):
    """A court twelve metres by eight, its ways in at the west and the east end, falling to the east."""
    from tools.places.placing import outdoors, scene
    from tools.places.placing.space import Space
    a, b, c, d = [(-6, -4, 0), (6, -4, -12 * fall), (6, 4, -12 * fall), (-6, 4, 0)]
    sc = scene.synthetic(np.array([[a, b, c], [a, c, d]], "f"), marks={"arrival": [-5.0, 0.0, 0.0]})
    sc.features = {"way in": [[-5.5, 0.0, 0.0], [5.5, 0.0, -11.5 * fall]]}
    sp = Space(sc)
    g = sp.ground = outdoors.Ground((-6.0, -4.0), (240, 160), 0.05)
    g.kind[:] = outdoors.BED
    x = -6.0 + (np.arange(240) + 0.5) * 0.05
    g.z[:] = (-(x + 6.0) * fall)[:, None]
    sp.walked = np.ones(g.kind.shape, bool)
    return sp


def geom_rays(tri):
    from tools.places.placing.geom import Rays
    return Rays(np.asarray(tri, "f"))


def stood(w, d, h, at, yaw=0.0, name="it"):
    from tools.places.placing.body import Body, Posed
    return Posed(Body.measure(name, box((-w / 2, -d / 2, 0.0), (w / 2, d / 2, h))), (*at, 0.0), yaw, name)


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Ways(unittest.TestCase):
    def test_every_way_stays_open_past_a_stall(self):
        from tools.places.placing import outdoors
        got = outdoors.walk_proof(court(), {"stall": stood(3.0, 1.2, 1.1, (0.0, 2.5))})
        self.assertEqual(got["status"], "every way stays open")
        self.assertEqual(got["joined"], 1)

    def test_a_row_across_the_court_is_caught_and_the_thing_named(self):
        from tools.places.placing import outdoors
        row = {"stall": stood(1.0, 7.8, 1.1, (0.0, 0.0)), "barrel": stood(0.6, 0.6, 1.0, (3.0, 3.0))}
        got = outdoors.walk_proof(court(), row)
        self.assertEqual(got["status"], "review")
        self.assertEqual(list(got["cut_by"]), ["stall"])

    def test_a_person_is_never_shut_in_a_corner(self):
        """Pel-Jeen's corner of Tsonac's Hist square: a row of casks across its mouth, with every way in still open, cut her off."""
        from tools.places.placing import outdoors
        sp, row = court(), {"casks": stood(12.4, 0.3, 1.0, (0.0, 1.2))}
        self.assertEqual(outdoors.walk_proof(sp, row)["status"], "every way stays open")
        sp.scene.spots = np.array([[0.0, 3.6, 0.0]])
        self.assertEqual(list(outdoors.walk_proof(sp, row)["cut_by"]), ["casks"])
        self.assertIsNotNone(outdoors._shuts(sp)(list(row.values())))

    def test_many_spots_are_asked_at_once_as_one_is(self):
        from tools.places.placing import outdoors
        g = court().ground
        rng = np.random.default_rng(4)
        g.kind[:, :20], g.kind[100:140, 60:90], g.kind[30:60, 100:] = 0, outdoors.KEPT, outdoors.WATER
        kept, body = outdoors.KeptGround(g), stood(1.4, 0.7, 1.0, (0.0, 0.0)).body
        spots, yaws = rng.uniform((-7, -5), (7, 5), (300, 2)), rng.choice([0.0, 30.0, 90.0, 215.0], 300)
        one = [kept.words if kept.holds_body(body, at, yaw) else "" for at, yaw in zip(spots, yaws)]
        self.assertEqual(kept.refuses(body, spots, yaws), one)
        self.assertEqual(len(set(one)), 2)

    def test_the_way_past_things_is_the_whole_grounds(self):
        from scipy import ndimage

        from tools.places.placing import outdoors
        sp = court()
        sp.walked[60:64, 30:] = False
        for things in ([], [stood(1.0, 2.0, 1.0, (0.0, 1.0), 30.0)], [stood(1.0, 2.0, 1.0, (0.0, 1.0), 30.0), stood(0.6, 0.6, 1.0, (5.9, -3.9))]):
            free = sp.walked.copy()
            for p in things:
                c, n = math.cos(math.radians(p.yaw)), math.sin(math.radians(p.yaw))
                xy = outdoors.outline_points(p.body) @ np.array([[c, n], [-n, c]]) + np.asarray(p.at[:2])
                for d in (0.0, 0.02, -0.02):
                    ij = np.floor((xy + d - sp.ground.lo) / sp.ground.cell).astype(int)
                    ij = ij[((ij >= 0) & (ij < free.shape)).all(1)]
                    free[ij[:, 0], ij[:, 1]] = False
            whole = ndimage.distance_transform_edt(np.pad(free, 1))[1:-1, 1:-1] * sp.ground.cell
            for wide in (outdoors.CLEAR, outdoors.PERSON):
                np.testing.assert_array_equal(outdoors._room(sp, things) >= wide, whole >= wide)

    def test_a_face_passed_over_would_have_marked_no_ground(self):
        from tools.places.placing import outdoors
        g = court(0.04).ground
        g.z[200:, 100:] = np.nan
        rng = np.random.default_rng(7)
        at = rng.uniform((-7, -5, -1.0), (7, 5, 4.0), (600, 3))
        t = (at[:, None] + rng.normal(0, 1, (600, 3, 3)) * rng.choice([0.05, 0.4, 3.0], 600)[:, None, None]).astype("f")
        z = np.where(np.isfinite(g.z), g.z, 1e9)
        kept = outdoors._about_a_walker(t, g, outdoors._heights(z, outdoors.WIDE))

        def marked(tris):
            out = np.zeros(z.shape, bool)
            for _, pts in outdoors.in_parts(tris, step=g.cell):
                q = pts.reshape(-1, 3)
                ij = np.floor((q[:, :2] - g.lo) / g.cell).astype(int)
                ok = ((ij >= 0) & (ij < z.shape)).all(1)
                q, ij = q[ok], ij[ok]
                up = q[:, 2] - z[ij[:, 0], ij[:, 1]]
                ij = ij[(up > 0.3) & (up < 1.85)]
                out[ij[:, 0], ij[:, 1]] = True
            return out
        self.assertFalse(marked(t[~kept]).any())
        self.assertTrue(marked(t[kept]).any() and (~kept).sum() > 50)

    def test_a_long_stall_is_not_cut_by_the_falling_ground_it_settles_into(self):
        sp = court(0.04)
        sp.fall = 0.06
        z, why = sp.rest(stood(2.6, 1.9, 2.7, (0.0, 0.0)), -0.24)
        self.assertIsNone(why)
        self.assertIsNone(sp.cuts(stood(2.6, 1.9, 2.7, (0.0, 0.0)).moved((0.0, 0.0, z))))

    def test_a_belly_may_lean_over_a_plinth_and_a_foot_may_not(self):
        from tools.places.placing import outdoors
        from tools.places.placing.body import Body
        g = court().ground
        g.kind[:, :20] = 0                 # a wall's plinth stands on the south metre
        keg = Body.measure("keg", np.concatenate((box((-0.25, -0.25, 0.0), (0.25, 0.25, 0.4)), box((-0.33, -0.33, 0.4), (0.33, 0.33, 0.6)))))
        kept = outdoors.KeptGround(g)
        self.assertEqual(kept.holds_body(keg, (0.0, -2.72, 0.0), 0.0), 0)
        self.assertGreater(kept.holds_body(keg, (0.0, -2.85, 0.0), 0.0), 0)
        g.kind[:, :20] = outdoors.KEPT     # ground that is kept is kept from all of it
        self.assertGreater(kept.holds_body(keg, (0.0, -2.72, 0.0), 0.0), 0)

    def test_a_long_wall_on_falling_ground_is_used_all_along(self):
        sp = court(0.05)
        self.assertEqual(sp.foot((5.0, 0.0), -0.2), -0.2)          # in a room the wall's own foot is the floor
        sp.fall = 0.06
        self.assertAlmostEqual(sp.foot((5.0, 0.0), -0.2), -0.55, delta=0.02)
        self.assertAlmostEqual(sp.foot((-5.0, 0.0), -0.2), -0.05, delta=0.02)

    def test_a_way_made_too_narrow_for_two_is_a_way_lost(self):
        from tools.places.placing import outdoors
        got = outdoors.walk_proof(court(), {"stall": stood(1.0, 7.0, 1.1, (0.0, 0.5))})       # 1.0 m is left
        self.assertEqual(got["status"], "review")

    def test_the_same_is_refused_before_it_is_placed(self):
        from tools.places.placing import outdoors
        shuts = outdoors._shuts(court())
        self.assertIsNone(shuts([stood(3.0, 1.2, 1.1, (0.0, 2.5))]))
        self.assertIn("way in 2 from way in 1", shuts([stood(1.0, 7.8, 1.1, (0.0, 0.0))]))
        self.assertIsNotNone(shuts([stood(1.0, 7.8, 1.1, (0.0, 0.0), yaw=30.0)]) or shuts([stood(1.0, 9.6, 1.1, (0.0, 0.0), yaw=30.0)]))

    def test_a_spawner_and_a_mist_are_no_bodies(self):
        from tools.places.placing import outdoors
        self.assertTrue(all(outdoors.FX.search(e) for e in ("ANW_CritterRain_critterSpawnPond_Shallow", "FXMistLow01")))
        self.assertFalse(outdoors.FX.search("ANW_KotM_ArgoniaRockPileL02Rainforest"))

    def test_no_one_crosses_a_space_with_one_way_in_but_its_users_are_still_reached(self):
        from tools.places.placing import outdoors
        sp = court()
        sp.scene.row = dict(one_way_in=True)
        counter = stood(1.0, 7.8, 1.1, (0.0, 0.0))
        self.assertEqual(outdoors.walk_proof(sp, {"counter": counter})["status"], "every way stays open")
        self.assertEqual(list(outdoors._stations(sp)), ["way in 1"])       # the arrival's own end
        from types import SimpleNamespace as N
        self.assertIsNotNone(outdoors._shuts(sp)([counter], [N(centre=(3.0, 0.0), of="counter")]))
        self.assertIsNone(outdoors._shuts(sp)([counter], [N(centre=(-3.0, 0.0), of="counter")]))

    def test_two_things_that_shut_a_way_between_them_are_told_by_the_last_put_there(self):
        from tools.places.placing import outdoors
        row = {"stall": stood(1.0, 7.0, 1.1, (0.0, 0.5)), "crate": stood(1.0, 1.0, 1.0, (0.0, -3.5))}
        got = outdoors.walk_proof(court(), row)
        self.assertEqual(got["status"], "review")
        self.assertTrue(got["cut_by"])

    def test_what_the_city_stood_there_itself_is_no_fault_of_ours(self):
        from tools.places.placing import outdoors
        sp, wall = court(), {"wall": stood(1.0, 7.8, 1.1, (0.0, 0.0))}
        sp.scene.row = dict(standing={"wall": "x"})
        self.assertEqual(outdoors.walk_proof(sp, wall)["status"], "every way stays open")

    def test_a_mat_shuts_nothing(self):
        from tools.places.placing import outdoors
        self.assertEqual(outdoors.walk_proof(court(), {"mat": stood(1.5, 7.9, 0.01, (0.0, 0.0))})["status"], "every way stays open")


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Sellers(unittest.TestCase):
    """A stall is sold across: its buyers' side open, its seller behind the counter facing them (Gideon F023)."""
    def scene(self, wall_y):
        sp = court()
        sp.fab_rays = geom_rays(np.concatenate((sp.scene.fabric, box((-6.0, wall_y, 0.0), (6.0, wall_y + 0.2, 4.0)))))
        return sp

    def test_a_pitch_that_looks_into_a_wall_is_turned(self):
        from types import SimpleNamespace
        from tools.places.placing import outdoors
        def turn(wall_y, built=False):
            r = dict(role="pitch", position=[0.0, 0.0, 0.0, 0.0], extent=[2.6, 1.9, 2.0], access=[0.0, 1.5, 0.0, 0.0], built=built)
            outdoors._face_buyers(SimpleNamespace(programme=dict(reserves=[r])), self.scene(wall_y).fab_rays)
            return r["position"][3], r["access"][1]
        self.assertEqual(turn(-2.0), (math.pi, -1.5))           # its front is -y, a metre from the wall
        self.assertEqual(turn(3.0), (0.0, 1.5))
        self.assertEqual(turn(-2.0, built=True), (0.0, 1.5))    # what the kit built stands as it built it

    def test_the_seller_stands_behind_the_counter_and_a_built_one_from_the_shut_side(self):
        from tools.places.placing import outdoors
        sp = self.scene(-2.0)
        sp.scene.programme = dict(reserves=[dict(role="counter", built=True)])
        stall = stood(2.4, 0.6, 1.0, (0.0, 0.0))
        def post(**t):
            got, = outdoors.posts_of(sp, {"s": stall}, [dict(id="s", holder="p", role="market stall", **t)], [0.0, 0.0, 0.0])
            return got["pos"][1] / 70, got["heading"]
        y, h = post()                           # one with no pitch of the kit's has its seller too
        self.assertTrue(0.3 + outdoors.BODY <= y < 1.0 and h == 180.0, (y, h))
        y, h = post(fills="counter")
        self.assertTrue(-1.0 < y <= -0.3 - outdoors.BODY and h == 0.0, (y, h))
        self.assertEqual(outdoors.posts_of(sp, {"s": stall}, [dict(id="s", holder="p", role="small table")], [0.0, 0.0, 0.0]), [])


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Used(unittest.TestCase):
    def test_only_a_stall_is_placed_again_over_its_sellers_spot(self):
        """Nodeex sweeps Masons' Lane: with a basket of the run's own near her, the second run put one on her spot."""
        from unittest import mock

        from tools.places import draft_bundle
        from tools.places.placing import outdoors
        names = {"a": {"edid": "ArgoniaKitTownware_DeepBasket"}, "b": {"edid": "ALPARusticBench"}, "c": {"edid": "ArgoniaKitTownware_MarketStallRed"}}
        with mock.patch.object(draft_bundle, "catalogue", lambda: names):
            self.assertEqual([outdoors.used(k) for k in ("a", "b", "c", "none")], [False, False, True, False])


class KeptGround(unittest.TestCase):
    def test_the_real_outline_is_asked_not_its_box(self):
        from tools.places.placing import outdoors
        sp = court()
        g = sp.ground
        g.kind[200:, 120:] = outdoors.KEPT                                      # the north east corner, x over 4, y over 2
        g.name[200:, 120:] = g.call("the walk to the well")
        k = outdoors.KeptGround(g)
        slant = stood(4.0, 0.3, 1.0, (3.0, 1.5), yaw=-45.0)                      # its box reaches the corner, itself never
        self.assertFalse(k.holds_body(slant.body, slant.at, slant.yaw))
        self.assertTrue(k.holds_body(slant.body, (4.5, 2.5, 0.0), 0.0))
        self.assertEqual(k.words, "on the walk to the well")
        self.assertTrue(k.holds_body(slant.body, (5.5, 0.0, 0.0), 0.0))          # and over the edge of the space

    def test_what_hangs_over_kept_ground_is_not_on_it(self):
        from tools.places.placing import outdoors
        sp = court()
        sp.ground.kind[:] = outdoors.KEPT
        k = outdoors.KeptGround(sp.ground)
        sign = stood(0.6, 0.1, 0.5, (0.0, 0.0))
        self.assertFalse(k.holds_body(sign.body, (0.0, 0.0, 2.6), 0.0))
        self.assertTrue(k.holds_body(sign.body, (0.0, 0.0, 0.0), 0.0))


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Fall(unittest.TestCase):
    def test_a_stall_settles_to_its_lowest_foot_on_the_kits_fall(self):
        from tools.places.placing.body import Body, Posed
        legs = [box((x, y, 0.0), (x + 0.1, y + 0.1, 0.8)) for x in (-1.5, 1.4) for y in (-0.6, 0.5)]
        table = Posed(Body.measure("table", np.concatenate(legs + [box((-1.5, -0.6, 0.8), (1.5, 0.6, 0.85))])), (0.0, 0.0, 0.0), 0.0, "table")
        sp = court(0.02)                                                     # six centimetres from foot to foot
        self.assertIsNone(sp.rest(table, -0.12)[0])                          # a room's floor has no fall
        sp.fall = 0.06
        self.assertAlmostEqual(sp.rest(table, -0.12)[0], -0.15, delta=0.01)
        sp.fall = 0.01
        self.assertIsNone(sp.rest(table, -0.12)[0])                          # steeper than the ground is let be


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Reading(unittest.TestCase):
    def test_a_triangle_is_cut_to_the_box_and_keeps_its_plane(self):
        from tools.places.placing import outdoors
        t = np.array([[(-10, -10, 0), (10, -10, 0), (0, 10, 5)]], float)
        cut, own = outdoors.clip(t, np.array([7]), np.array([-1.0, -1.0, -9.0]), np.array([1.0, 1.0, 9.0]))
        self.assertTrue((np.abs(cut[:, :, :2]) <= 1 + 1e-9).all())
        self.assertTrue(np.allclose(cut[:, :, 2], (cut[:, :, 1] + 10) / 4))
        self.assertEqual(set(own.tolist()), {7})
        area = np.linalg.norm(np.cross(cut[:, 1] - cut[:, 0], cut[:, 2] - cut[:, 0]), axis=1).sum() / 2
        self.assertAlmostEqual(area, 4 * math.sqrt(1 + 1 / 16), places=6)

    def test_a_stall_sells_its_own_sellers_stock(self):
        from tools.places.placing import outdoors
        rows = [json.loads(x) for x in (Path(__file__).parents[2] / "newworld/story/data/db/trader_item.jsonl").read_text().splitlines() if x]
        who = rows[0]["person_id"]
        got = outdoors.with_stock({"things": [{"set": "fish stall", "holder": who}, "hand cart"]}, "p")["things"]
        self.assertEqual(got[0]["cast"]["stock"], [r["item_id"] for r in rows if r["person_id"] == who])
        self.assertEqual(got[1], "hand cart")
        with self.assertRaises(SystemExit):
            outdoors.with_stock({"things": [{"set": "fish stall", "holder": "nobody"}]}, "p")


class Written(unittest.TestCase):
    def test_a_space_file_gives_no_place(self):
        for f in (Path(__file__).parents[2] / "newworld/places").glob("*/outdoors/*.json"):
            for t in json.loads(f.read_text())["things"]:
                self.assertFalse(set(t) & {"at", "from", "yaw", "position", "d", "turn"} if isinstance(t, dict) else None, f"{f.name}: {t}")


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class Stalls(unittest.TestCase):
    """A counter under a pitched cloth, with a rail of hooks over it."""
    def booth(self):
        from tools.places.placing.body import Body
        a, b, c, d = [(-1.2, -1.0, 2.1), (1.2, -1.0, 2.1), (1.2, 1.0, 2.8), (-1.2, 1.0, 2.8)]
        cloth = np.array([[a, b, c], [a, c, d]], float)
        return Body.measure("booth", np.concatenate((box((-1.2, -0.6, 0.0), (1.2, 0.1, 0.8)), cloth, box((-0.3, -0.3, 2.0), (-0.28, -0.28, 2.06)))))

    def test_a_pitched_cloth_is_no_top_and_the_counter_under_it_is(self):
        from tools.places.placing import lay
        self.assertEqual([round(float(g.z), 2) for g in lay.boards(self.booth())], [0.8])

    def test_a_flat_roof_is_no_shelf(self):
        from tools.places.placing import lay
        from tools.places.placing.body import Body
        b = Body.measure("roofed", np.concatenate((box((-1.2, -0.6, 0.0), (1.2, 0.1, 0.8)), box((-1.2, -0.6, 3.1), (1.2, 0.6, 3.2)))))
        self.assertEqual([round(float(g.z), 2) for g in lay.boards(b)], [0.8])

    def test_a_hook_over_a_counter_does_not_shut_it(self):
        from tools.places.placing import lay
        from tools.places.placing.body import Body
        g = lay.boards(self.booth())[0]
        self.assertIsNotNone(lay.one(g, Body.measure("tray", box((-0.3, -0.2, 0.0), (0.3, 0.2, 0.1))), (-0.3, -0.28), 0.0))

    def test_a_round_fish_is_borne(self):
        from tools.places.placing import lay
        from tools.places.placing.body import Body
        t = np.linspace(0, 2 * math.pi, 25)
        y, z = 0.05 * np.cos(t), 0.05 + 0.05 * np.sin(t)
        q = [[(x0, y[i], z[i]), (x1, y[i], z[i]), (x1, y[i + 1], z[i + 1])] for i in range(24) for x0, x1 in ((-0.3, 0.3), (0.3, -0.3))]
        self.assertIsNotNone(lay.one(lay.boards(self.booth())[0], Body.measure("fish", np.array(q)), (0.4, -0.25), 0.0))

    def test_a_yard_stops_at_the_street_and_goes_on_behind(self):
        import shapely as sh
        from tools.places.placing import outdoors
        got = outdoors.yard(sh.box(-5, -2, 5, 0), [[(-3, 2, 0), (3, 2, 0)]])
        self.assertLess(got.bounds[3], 2.0)
        self.assertLess(got.bounds[1], -6.0)

    def test_pitches_turn_to_the_street_with_their_sellers_behind(self):
        from types import SimpleNamespace

        import shapely as sh
        from tools.places.placing import outdoors
        r = dict(kind="object", role="stall", position=[0.0, 0.0, 0.0, 0.0], access=[0.0, 1.0, 0.0])      # it looks to -y
        outdoors._face_street(SimpleNamespace(site=SimpleNamespace(kept=[("road/a", sh.LineString([(-9, 5), (9, 5)]), 0.1)]), programme=dict(reserves=[r])))
        self.assertAlmostEqual(r["position"][3], math.pi)
        self.assertEqual(r["access"][1], -1.0)


if __name__ == "__main__":
    unittest.main()


def test_a_spaces_survey_is_kept_small_and_an_older_plain_one_still_read(tmp_path):
    """2026-12-23: ninety surveys kept plain took 7.5 GB of the disk in a day."""
    import pickle

    import numpy as np
    from tools.places.placing import outdoors
    st = object.__new__(outdoors.Stored)
    st.dir, st.key = tmp_path, "k1"
    (tmp_path / "survey-k1.pickle").write_bytes(pickle.dumps("plain"))
    assert st.read("survey") == "plain"
    st.write("survey", np.zeros(1_000_000))
    assert [f.name for f in tmp_path.iterdir()] == ["survey-k1.pickle.gz"] and (tmp_path / "survey-k1.pickle.gz").stat().st_size < 1e5
    assert st.read("survey").shape == (1_000_000,)
    st.key = "k2"
    assert st.read("survey") is None


def test_a_kits_own_flame_is_no_body_for_the_pot_that_hangs_in_it():
    """2026-12-25: a stew pot was refused over its hearth, since the flame's two crossed cards were read as the kit's stone."""
    from types import SimpleNamespace

    import pytest
    import shapely as sh
    from tools.places import assets
    from tools.places.placing import outdoors
    if not hasattr(assets, "mesh_info"):
        pytest.skip("no meshes on this machine")
    m = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]

    def key(edids):
        P = [dict(id=f"p.{i}", kind="other", edid=e, model="x/none.nif", kit={}, m=m) for i, e in enumerate(edids)]
        sc = SimpleNamespace(pieces=P, world=[], refs={p["id"]: dict(kit=dict(id="k")) for p in P}, ground=SimpleNamespace(height=lambda x, y: 0.0))
        return outdoors.Stored("p", dict(space="s"), sc, np.zeros(3), np.full(3, -5.0), np.full(3, 5.0), sh.box(-1, -1, 1, 1)).key
    assert key(["ARGHearth", "FXfireWithEmbersLight"]) == key(["ARGHearth"]) != key([])


def test_every_place_a_person_stands_out_of_doors_is_a_spot():
    from tools.places.placing.outdoors import spots_of
    people = [{"id": "a", "work": {"space": "exterior", "pos": [1, 2, 3]}, "routine": [{"at": {"space": "Home1", "pos": [9, 9, 9]}},
               {"at": {"space": "exterior", "pos": [4, 5, 6]}}]}]
    refs = [{"id": "p.IDLE01", "kind": "marker", "pos": [7, 8, 9]}, {"id": "p.IDLE02", "kind": "marker", "pos": [0, 0, 0], "removed": True}]
    assert spots_of(people, refs).tolist() == [[1, 2, 3], [4, 5, 6], [7, 8, 9]]


def test_every_outdoor_palette_has_a_piece_for_every_role_of_every_outdoor_set():
    """A row asks for any set by its word, whatever its place's palette: a role nobody plays there broke the run."""
    import json

    from tools.places.placing import compose
    sets, table = compose.sets(), json.loads((compose.HERE / "palettes_outdoors.json").read_text())

    def roles(s):
        for p in [s["anchor"], *(s.get("parts") or [])]:
            for q in [p.get("one_of") or p.get("role"), *(g.get("of") for g in p.get("lay") or [])]:
                yield from q if isinstance(q, list) else [q]
    for pal in table:
        has = compose.palette(pal)
        lost = {(k, r) for k in json.loads((compose.HERE / "sets_outdoors.json").read_text()) for r in roles(sets[k])
                if r and ":" not in str(r) and r not in has and not str(r).startswith("stock ")}      # a stall's stock is its seller's
        assert not lost, f"{pal}: {sorted(lost)}"


def test_a_run_of_one_space_keeps_the_others_strokes(tmp_path):
    from tools.places.placing import streets
    for name, key in (("the yard", "1"), ("the gate", "1"), ("the lane", "old")):
        d = tmp_path / streets.slug(name)
        d.mkdir()
        (d / "key").write_text(key)
        (d / "ops.json").write_text(json.dumps([name]))
    rows = [{"space": n} for n in ("the yard", "the gate", "the lane")]
    assert streets.strokes_of(tmp_path, rows, {"the yard"}, {"the yard"}, lambda r: "1") == ["the yard", "the gate"]
    assert streets.strokes_of(tmp_path, rows, set(), {"the yard"}, lambda r: "1") == ["the gate"]


def test_what_a_run_remembers_on_a_space_has_a_word_of_its_own():
    """A run stores its proofs on the space; a word the outdoor space already uses for its ground broke every street at once."""
    import re
    here = Path(__file__).parents[1] / "places/placing"
    kept = set(re.findall(r'vars\(sp\)\.setdefault\("(\w+)"', (here / "run.py").read_text()))
    own = set(re.findall(r"\bsp\.(\w+)\s*=[^=]", (here / "outdoors.py").read_text()))
    assert kept and not kept & own


def test_an_arenas_sand_is_ground_and_its_wall_and_seats_are_not():
    """Gideon's ring is one model, sand, wall and seats: all of it was refused, and its goods went up behind the seats."""
    from tools.places.placing import outdoors as O
    assert O.MERGED.match("Arena") and not O.MERGED.match("RoadWall5c7bb88fb0")
    from types import SimpleNamespace
    g = SimpleNamespace(cell=.1, kind=np.zeros((120, 60), np.uint8))
    ij = np.argwhere(np.ones((120, 60), bool))
    z = np.where(ij[:, 0] < 60, 0.12, 2.0 + 0.45 * ((ij[:, 0] - 60) // 8))          # six metres of sand, then seats 0.8 m deep
    laid = O._level(ij, z, g)
    assert laid[ij[:, 0] < 50].all() and not laid[ij[:, 0] > 66].any()


def test_a_high_street_has_its_own_pavement_over_the_yards_below():
    """Gideon's North Rise runs nine metres over the barracks court, and the court's zone was cut out of it in plan: no row held its pavement."""
    import shapely as sh

    from tools.places.placing import outdoors as O
    yard = lambda x, z: {"centre": [x, 10, z], "geometry": {"type": "Polygon", "coordinates": [[[x - 3, 0], [x + 3, 0], [x + 3, 20], [x - 3, 20], [x - 3, 0]]]}}   # noqa: E731
    zones = O.Zones({"below": yard(-6, 2.5), "beside": yard(6, 11.0)})
    zones.roads = {"Rise": {"line": [[0, 0, 11.3], [0, 20, 11.3]], "width": 5.0}}
    g = O.outline_of({"space": "rise", "street": "Rise"}, zones)
    assert g.contains(sh.Point(-6, 10)) and not g.contains(sh.Point(6, 10))
