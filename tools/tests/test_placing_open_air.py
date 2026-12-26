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
        t = rays.far([[0.0, 0.0, 3.0]], (0.0, 0.0, -1.0))
        self.assertAlmostEqual(float(t[0]), 2.0, places=4)

    def test_his_ground_is_his_zones_and_a_pace_about_what_he_stood(self):
        from tools.places.placing.open_air import ground_of
        got = ground_of(dict(world=[700.0, 0.0, 0.0], zones=[dict(lo=[0, 0, 0], hi=[2, 3, 3])]), [dict(pose=[5.0, 1.0, 0.0, 0.0]), dict(id="goods")])
        self.assertEqual(got, [[980.0, 0.0, 1120.0, 140.0], [700.0, 0.0, 840.0, 210.0]])

    def test_the_other_spots_of_a_thing_move_with_it(self):
        from tools.places.placing.open_air import moved
        r = moved([dict(id="a", put_at=dict(pose=[1.0, 2.0, 0.0, 90.0], **{"or": [[1.5, 2.0, 0.0, 90.0]]}))], (10.0, 20.0, 1.0))[0]
        self.assertEqual(r["put_at"]["or"], [[11.5, 22.0, 1.0, 90.0]])

    def test_dressing_again_never_loses_a_chest(self):
        from tools.places.placing.open_air import not_put_back
        chest, cup = dict(id="A", kind="container"), dict(id="B", kind="clutter")
        ops = [dict(op="ref.remove", id="A", before=chest), dict(op="ref.remove", id="B", before=cup)]
        self.assertEqual(not_put_back(ops), [chest])
        self.assertEqual(not_put_back([*ops, dict(op="ref.add", ref=chest)]), [])

    def test_a_spot_on_a_bank_stands_on_the_bank(self):
        from tools.places.placing.geom import Rays
        from tools.places.placing.open_air import on_the_ground
        rec = dict(reserves=[dict(id="dry", position=[0.0, 0.0, 0.0, 0.85], built=False), dict(id="built", position=[0.0, 0.0, 0.0], built=True),
                             dict(id="over water", position=[9.0, 9.0, 0.0])])
        got = on_the_ground(rec, Rays(block(4, 4, 0.47, (5, 5, 0))), np.array([5.0, 5.0, 0.0]))
        self.assertEqual(got, {"dry": 0.47})
        self.assertEqual([r["position"][2] for r in rec["reserves"]], [0.47, 0.0, 0.0])

    def test_a_turned_space_is_written_about_the_worlds_axes(self):
        from math import pi

        from tools.places.placing.open_air import squared
        record = dict(shell="Bar", turn=-pi / 2, zones=[dict(zone="A", lo=[0, 0, 0], hi=[4, 2, 3])], doors=[dict(position=[1, 0, 0, 0.0], arrival=[1, 0.5, 0, 0.0])],
                      reserves=[dict(role="seat", id="seat", position=[1.0, 0.0, 0.0, 0.5], extent=[1, 1, 1])])
        furnish = dict(things=[dict(id="rug", put=dict(middle="zone:A", faces="n"), pose=[2.0, 1.0, 0.0, 0.0]), dict(id="stool", put=dict(fills="seat"))])
        rec, fur, solids = squared(record, furnish, [[1, 0, 0, 2, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1]])
        np.testing.assert_allclose(rec["reserves"][0]["position"], [0, 1, 0, 0.5 + pi / 2], atol=1e-4)
        np.testing.assert_allclose(rec["reserves"][1]["position"], [-1, 2, 0, pi / 2], atol=1e-4)
        np.testing.assert_allclose([*rec["zones"][0]["lo"], *rec["zones"][0]["hi"]], [-2, 0, 0, 0, 4, 3], atol=1e-4)
        self.assertEqual([r["put"] for r in fur["things"]], [dict(fills="rug.spot"), dict(fills="seat")])
        np.testing.assert_allclose(solids[0], [0, 1, 0, 2, 1, 1, 0, -1, 0, 1, 0, 0, 0, 0, 1], atol=1e-4)
        self.assertEqual((rec["turn"], record["turn"], furnish["things"][0]["put"]["middle"]), (0.0, -pi / 2, "zone:A"))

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

    def test_a_feather_its_makers_stood_on_its_edge_lies_flat(self):
        from tools.places.placing.resting import flat_down, tip_of
        feather, edge = block(0.25, 0.23, 0.05), tip_of((1, 0, 0))
        self.assertGreater(self.lies(feather, edge)[2], 0.2)
        self.assertLess(self.lies(feather, flat_down(feather, edge, "HawkFeathers"))[2], 0.06)
        self.assertEqual(flat_down(feather, edge, "WallPlate"), edge)       # a plate in a rack stands as it is used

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

    def test_a_shallow_shelf_with_a_rail_along_its_back_is_filled_with_what_fits_it(self):
        from tools.places.placing import lay
        from tools.places.placing.body import Body
        board, rail, roof = block(1.2, 0.3, 0.02), block(1.2, 0.04, 0.35), block(1.2, 0.3, 0.02)
        rail[..., 1] += -0.13
        roof[..., 2] += 0.35
        shelf = Body.measure("shelf", np.concatenate([board, rail, roof]))
        items = [("cup", Body.measure("c", block(0.14, 0.14, 0.12))), ("urn", Body.measure("u", block(0.25, 0.28, 0.5)))]
        got = lay.row(lay.boards(shelf)[0], items, ["t"], fill=0.5)
        self.assertGreaterEqual([k for k, _ in got].count("cup"), 3)       # the tall urn takes no cup's place, nor the rail



def test_a_piece_taken_in_by_itself_is_known_by_where_it_stands(tmp_path, monkeypatch):
    """Giovesse's ward: its mat shelter came in as a change to the city, with no word of which furniture it is."""
    import json

    from tools.places import kit_intake
    from tools.places.placing import open_air
    rows = [json.loads(x) for x in (open_air.HERE.parents[2] / "newworld/places/giovesse/spaces/exterior/refs.jsonl").read_text().splitlines()]
    one = next(r for r in rows if "YardMatShelter" in str((r.get("kit") or {}).get("id")))
    monkeypatch.setattr(kit_intake, "kit_refs", lambda _d: [])
    assert open_air.refs_of("giovesse", "ward", tmp_path, ["roof"], {"roof": one["pos"]}) == {"roof": one["id"]}
    try:
        open_air.refs_of("giovesse", "ward", tmp_path, ["roof"], {"roof": [0, 0, 0]})
    except SystemExit as e:
        assert "roof" in str(e)
    else:
        raise AssertionError("a piece that stands nowhere was taken as standing")


def test_a_pier_is_dressed_along_one_side_and_walked_along_the_other():
    from tools.places.placing.open_air import lanes_of
    spots = [dict(position=[x, -0.85, 0.0, 0.0], extent=[0.8, 0.75, 2.0]) for x in (-7.0, -3.0)]
    pier = dict(zones=[dict(lo=[-11.0, -1.3, 0.0], hi=[2.0, 1.2, 3.0])], reserves=spots, doors=[dict(arrival=[1.4, 0.55, 0.0, 0.0])])
    assert lanes_of(pier) == [[-11.0, -0.175, 2.0, 1.2]]
    north = dict(pier, reserves=[dict(q, position=[q["position"][0], 0.75, 0.0, 0.0]) for q in spots])
    assert lanes_of(north) == [[-11.0, -1.3, 2.0, 0.075]]
    assert lanes_of(dict(pier, zones=[dict(lo=[-11.0, -5.0, 0.0], hi=[2.0, 5.0, 3.0])])) == []          # a yard has no side to keep
    assert lanes_of(dict(pier, doors=[])) == []


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
def test_a_roof_on_posts_is_no_leg_room():
    from tools.places.placing import clash
    from tools.places.placing.body import Body, Posed
    chest = Posed(Body.measure("chest", block(0.6, 0.4, 0.5)), (0, 0, 0), 0.0)
    roof = Posed(Body.measure("roof", block(3, 3, 0.1, (0, 0, 2.2))), (0, 0, 0), 0.0)
    desk = Posed(Body.measure("desk", block(1.6, 0.8, 0.05, (0, 0, 0.75))), (0, 0, 0), 0.0)
    assert clash.overhead(chest, roof) > clash.HEADROOM > clash.overhead(chest, desk)


def test_the_grass_under_a_table_gives_way_and_the_tree_beside_it_stands(monkeypatch):
    from tools.places import draft_bundle
    from tools.places.placing import open_air
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {"g": dict(kind="plant", bounds=[[0, 0, 0], [70, 70, 60]]), "t": dict(kind="tree", bounds=[[0, 0, 0], [70, 70, 900]])})
    refs = [dict(id="under", base="g", pos=[70.0, 0.0, 0.0]), dict(id="far", base="g", pos=[700.0, 0.0, 0.0]), dict(id="tree", base="t", pos=[70.0, 0.0, 0.0]),
            dict(id="citys", base="g", pos=[70.0, 0.0, 0.0], kit=dict(id="k"))]
    monkeypatch.setattr(open_air, "ours_of", lambda place: refs)
    things = [dict(base="table", put_at=dict(pose=[1.0, 0.0, 0.0, 0.0])), dict(base="table", put_at=dict(pose=[10.0, 0.0, 0.0, 0.0], air=True))]
    assert open_air.grown_over("p", things, np.zeros(3), {"table": [1.0, 0.6]}) == ["under"]


def test_what_a_promise_points_at_never_gives_way_as_a_plant():
    from tools.places.placing import open_air
    purse = "imperial-ruin-m25-m85.LOOK025XCPLACE"
    assert purse in open_air.promised("imperial-ruin-m25-m85") and open_air.promised("no-such-place") == set()
    at = next(r for r in open_air.ours_of("imperial-ruin-m25-m85") if r["id"] == purse)["pos"]
    got = open_air.grown_over("imperial-ruin-m25-m85", [dict(base="b", put_at=dict(pose=[0, 0, 0, 0]))], np.array(at, float), {"b": (1.0, 1.0)})
    assert purse not in got


def test_a_container_that_stands_is_told_by_its_ref_and_one_left_out_is_not():
    from tools.places import layout
    from tools.places.placing import open_air
    rows = [dict(id="chest", role="container", piece="household chest", contents="household", lock=1, why="her clothes"),
            dict(id="barrel", role="container", piece="barrel"), dict(id="mat", role="bed", piece="pallet")]
    got = open_air.holds("Trader", rows, {"chest", "mat"})
    assert list(got) == ["chest"] and got["chest"]["ref"] == layout.ref_id("exterior#Trader", "chest") and got["chest"]["why"] == "her clothes"


@unittest.skipUnless(HAVE, "run in the kit's interpreter")
class InTheOpen(unittest.TestCase):
    """What would stand by a wall is set down at the edge of a space that has none; a street keeps to its walls."""

    def space(self, *runs):
        from types import SimpleNamespace as N

        import shapely as sh
        faces = [N(a=a, tan=t, length=n, low=False) for a, t, n in runs]
        return N(scene=N(area=sh.box(0, 0, 10, 10)), clear_of=lambda *_: "", survey=N(faces=faces))

    def test_the_share_of_its_edge_with_a_wall(self):
        from tools.places.placing import stands
        self.assertEqual(stands.walled(self.space()), 0.0)
        one = stands.walled(self.space(((0.0, -0.2), (1.0, 0.0), 10.0)))
        self.assertTrue(0.24 < one < 0.3)
        self.assertGreater(stands.walled(self.space(((0.0, 0.0), (1.0, 0.0), 10.0), ((0.0, 10.0), (1.0, 0.0), 10.0))), stands.WALLED)

    def test_a_room_is_never_in_the_open(self):
        from types import SimpleNamespace as N

        from tools.places.placing import stands
        self.assertEqual(stands.walled(N(scene=N(), survey=N(faces=[]))), 1.0)

    def test_a_feature_a_space_has_none_of_draws_nothing(self):
        from types import SimpleNamespace as N

        from tools.places.placing import stands
        sp = N(_features={"way in": [], "door": [[1.0, 1.0, 0.0]]})
        got = stands._wants(sp, N(placed={}), None, {"way in": -0.3, "door": 1.0})
        self.assertEqual(len(got), 1)
        self.assertEqual(stands._pull(got, [[1.0, 1.0]], 0.0).shape, (1,))
