"""House fronts chosen by who lives there, and a city still in its kit's draft read as a taken-in one is."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
try:
    import shapely  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False
import numpy as np

from tools.places.placing import compose, fronts

TABLE = json.loads((Path(fronts.__file__).parent / "fronts.json").read_text())


def who(seed, trade="", wealth=2):
    return dict(seed=seed, trade=trade, does=trade, wealth=wealth)


class Fronts(unittest.TestCase):
    def test_every_set_of_the_table_is_a_set_and_asks_for_its_front(self):
        for r in TABLE["trades"] + TABLE["common"]:
            self.assertIn("front", compose.sets()[r["set"]]["anchor"]["stands"]["like"], r["set"])

    def test_a_kit_door_is_known_by_the_room_behind_it(self):
        rooms = {"Home34", "HomeDyer", "BathInn"}
        self.assertEqual(fronts.room_of("Tenement 34/entry.1", rooms), "Home34")
        self.assertEqual(fronts.room_of("Dyer/entry.1", rooms), "HomeDyer")
        self.assertIsNone(fronts.room_of("Arena/swing.1", rooms))

    def test_a_trade_leaves_its_own_things_first(self):
        got = [r["set"] for r in fronts.rows_of(who("a", "cloth dyer"), TABLE, "s", None)]
        self.assertEqual(got[:2], ["dye tubs", "cloth drying"])
        self.assertNotIn("household wash", got)         # one line of cloth is enough before one house

    def test_an_elder_of_the_an_xileel_is_no_eel_seller(self):
        f = dict(who("b", "Speaker of the civic council", 5), does="lost her mother to the an-xileel's weapon")
        self.assertNotIn("eel tubs", [r["set"] for r in fronts.rows_of(f, TABLE, "s", None)])

    def test_neighbours_do_not_start_alike(self):
        last = None
        for n in range(30):
            common = [r["set"] for r in fronts.rows_of(who(f"p{n}"), dict(TABLE, each=[1, 1]), "s", last)]
            self.assertNotEqual(common[0], last)
            last = common[0]

    def test_about_half_the_doors_stand_bare_as_in_skyrims_cities(self):
        got = [len(fronts.rows_of(who(f"p{n}"), TABLE, "s", None)) for n in range(200)]
        self.assertTrue(0.3 < got.count(0) / 200 < 0.65)
        self.assertLessEqual(max(got), 1)


class Lists(unittest.TestCase):
    """A place's outdoor list: a row a space, sets by word, no position."""

    def test_a_builders_own_dressing_is_never_taken_for_an_earlier_run(self):
        """575 things of Tsonac's builder stood under the names of its zones, and the first run of a list took them out."""
        from tools.places.placing import streets
        stood = json.dumps({"id": "LAY1", "layout": "market"}) + "\n" + json.dumps({"id": "K", "kit": {}})
        self.assertEqual(streets.anothers("no such place", [{"space": "market"}, {"space": "quay"}], stood), ["market"])
        self.assertEqual(streets.anothers("no such place", [{"space": "market surrounds"}], stood), [])
        self.assertEqual(streets.anothers("gideon", streets.spaces("gideon")), [])        # its own list's, laid before

    def test_a_row_becomes_a_whole_description(self):
        from tools.places.placing import streets
        row, = streets.spaces("x", dict(defaults=dict(palette="imperial street", fronts=True), spaces=[
            dict(zones=["Toll court"], why="w", sets=["clerk's table@inspection table", "cargo", "cargo"]), dict(zones=["Sand"], bare=True, why="w")]))
        self.assertEqual((row["space"], row["palette"], row["fronts"]), ("toll court", "imperial street", True))
        self.assertEqual(row["things"][0]["fills"], "inspection table")
        self.assertEqual(len({t["id"] for t in row["things"]}), 3)
        self.assertTrue(all(t["optional"] for t in row["things"]))

    def test_every_word_of_every_places_list_is_known(self):
        from tools.places.placing import streets
        for f in (Path(__file__).resolve().parents[2] / "newworld/places").glob("*/outdoors.json"):
            d = json.loads(f.read_text())
            self.assertTrue(all(r.get("why") for r in d["spaces"]), f)
            for r in streets.spaces(f.parent.name, d):
                compose.palette(r["palette"])
                for t in r["things"]:
                    self.assertIn(t["set"], compose.sets(), f"{f.parent.name}: {r['space']}")
                self.assertNotIn("position", json.dumps(r))

    def test_every_role_an_outdoor_set_uses_has_a_piece(self):
        """One in some outdoor palette: a quarry town's sets ask for pieces that a port's palette has no use for."""
        here = Path(fronts.__file__).parent
        roles = {r for p in json.loads((here / "palettes_outdoors.json").read_text()) for r in compose.palette(p)}

        def asked(x):
            if isinstance(x, dict):
                yield from [v for k, v in x.items() if k == "role" or (k == "of" and "how" in x)]
                for v in x.values():
                    yield from asked(v)
            elif isinstance(x, list):
                for v in x:
                    yield from asked(v)
        own = json.loads((Path(fronts.__file__).parent / "sets_outdoors.json").read_text())
        self.assertEqual({r for r in asked(own) if not r.startswith("stock") and r not in roles}, set())


@unittest.skipUnless(HAVE, "the placing runs in the kit's python")
class Draft(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        root = Path(self.dir.name)
        space = dict(id="market", name="The market", use="market", outline=[[1000, 1000], [2400, 1000], [2400, 1700], [1000, 1700]],
                     ground=70.0, ways_in=[dict(at=[1000, 1350, 70], main=True, **{"from": "the gate"})],
                     ways=[dict(line=[[1000, 1350, 70], [2400, 1350, 70]], wide=2.0, **{"for": "people"})],
                     pitches=[dict(role="stall, its frame is built", at=[1700, 1140, 70], turn=1.5708, size=[2.6, 1.8], trade="food")])
        (root / "spaces.json").write_text(json.dumps(dict(spaces=[space])))
        (root / "registration.json").write_text(json.dumps(dict(T=dict(project=[1000.0, 1000.0, 0.0]))))
        x = y = np.arange(0, 4000, 128)
        np.savez(root / "LAND.npz", z=np.add.outer(np.zeros(len(y)), x * 0.5), x=x, y=y[::-1])
        from tools.places.placing.drafted import Draft as D
        self.draft = D(root)

    def tearDown(self):
        self.dir.cleanup()

    def test_metres_ground_and_kept_ways(self):
        self.assertEqual(self.draft.m([1700, 1140, 70]).round(3).tolist(), [10.0, 2.0, 1.0])
        self.assertAlmostEqual(self.draft.ground.height(1000, 700), 500.0, places=3)
        site = self.draft.site(self.draft.rows(["market"]), (0, 0), 0)
        self.assertFalse([n for n, _s, _m in site.kept if n.startswith("walk/")])        # a person's way is the walk proof's to hold open

    def test_a_bed_may_stand_on_its_own_spot(self):
        spots = [dict(id=i, kind=k, at=[1700, 1500, 70]) for i, k in (("bed.a", "bed"), ("work.a", "stand"))]
        (Path(self.dir.name) / "spots.json").write_text(json.dumps(spots))
        kept = {n for n, _s, _m in self.draft.site(self.draft.rows(["market"]), (0, 0), 0).kept}
        self.assertIn("spot/work.a", kept)
        self.assertNotIn("spot/bed.a", kept)

    def test_a_built_stall_is_a_pitch_turned_as_the_draft_turns_it(self):
        (r, actor), = self.draft.site(self.draft.rows(["market"]), (0, 0), 0).reserves()
        self.assertTrue(r["built"])
        self.assertAlmostEqual(r["position"][3], -1.5708)        # a draft's turn is clockwise from above
        self.assertGreater(actor[0], r["position"][0])           # its keeper stands behind, its buyer before

    def test_a_neighbours_strokes_already_applied_are_not_made_twice(self):
        from tools.places.placing.run import besides
        add, gone = {"op": "ref.add", "ref": {"id": "A"}}, {"op": "ref.remove", "id": "town.A"}
        self.assertEqual(besides([add], {"A"}), [])
        self.assertEqual(besides([gone], set()), [])
        self.assertEqual([o["op"] for o in besides([gone, add], {"A"})], ["ref.remove", "ref.add"])
        self.assertEqual([o["n"] for o in besides([gone, add], {"A"})], [10 ** 6, 10 ** 6 + 1])

    def test_a_run_that_broke_is_run_again(self):
        import tempfile
        from pathlib import Path

        from tools.places.placing.streets import stamp
        with tempfile.TemporaryDirectory() as d:
            stamp(Path(d), "a", True)
            self.assertEqual((Path(d) / "key").read_text(), "a")
            stamp(Path(d), "b", False)
            self.assertFalse((Path(d) / "key").exists())

    def test_a_set_that_stands_in_space_after_space_is_said(self):
        from tools.places.placing.streets import repeated
        rows = [{"sets": ["wall bench", {"set": "feed"}]}] * 5 + [{"sets": ["clay urns"]}] * 3 + [{"bare": True}]
        self.assertEqual(repeated({"spaces": rows}), {"wall bench": 5, "feed": 5})

    def test_merged_paving_is_known_from_its_steps_and_kerbs(self):
        from types import SimpleNamespace

        from tools.places.placing.outdoors import _level
        g = SimpleNamespace(cell=0.1, kind=np.zeros((120, 60)))
        z = np.zeros((120, 60))
        for i in range(60, 90):
            z[i] = ((i - 60) // 3 + 1) * 0.17       # treads 0.3 m deep
        z[90:] = 1.7
        z[:, 55:] += 0.15                           # a kerb half a metre wide
        ij = np.argwhere(z > -1)
        got = _level(ij, z[ij[:, 0], ij[:, 1]], g).reshape(z.shape)
        self.assertTrue(got[10:50, 5:48].all() and got[95:115, 5:48].all())
        self.assertLess(got[63:88].mean(), 0.05)
        self.assertFalse(got[10:50, 56:].any())

    def test_the_stall_is_cut_from_the_paving_it_was_built_with(self):
        from tools.places.placing.drafted import frame_of
        from tools.places.placing.geom import box
        paving, counter, wall = box(0, 0, -0.4, 20, 10, 0.0), box(9.3, 0.8, 0.0, 9.9, 3.2, 0.87), box(12, 0, 0, 12.4, 10, 5)
        r = dict(position=[10.0, 2.0, 0.0, -np.pi / 2], extent=[2.6, 1.8, 1.0])
        own, local = frame_of(np.concatenate((paving, counter, wall)), r)
        self.assertEqual(own.sum(), len(counter) - 2)            # all but its underside, which lies in the paving
        self.assertLess(local[:, :, 1].max(), 0.0)               # the counter is on the buyer's side
        self.assertAlmostEqual(float(local[:, :, 2].max()), 0.87)


if __name__ == "__main__":
    unittest.main()


def test_a_space_asked_for_by_a_name_the_list_lacks_stops_the_run():
    import pytest

    from tools.places.placing import streets
    rows = [{"space": "grille passage"}, {"space": "toll court"}]
    assert streets.asked(rows, ["Toll Court"]) == rows[1:]
    assert streets.asked(rows, []) == rows
    with pytest.raises(SystemExit, match="toll lane"):
        streets.asked(rows, ["toll lane"])


def test_a_thing_that_likes_a_feature_the_space_has_none_of_is_still_placed(monkeypatch):
    from tools.places.placing import stands
    monkeypatch.setattr(stands, "features", lambda _s: {"stair": []})
    wants = stands._wants(None, type("C", (), {"placed": {}})(), None, {"stair": 2.0})
    assert stands._pull(wants, [[1.0, 2.0]], 0.0).tolist() == [0.0]


def test_a_lamp_a_street_sets_out_casts_no_shadow_and_a_rooms_keeps_its_own(monkeypatch):
    """Two lamps of Tsonac's hearth court cast shadows, which no street of Skyrim's lamps does: the run asked for a room's light everywhere."""
    from types import SimpleNamespace as NS

    from tools.places import light_pairs
    from tools.places.placing import run
    monkeypatch.setattr(light_pairs, "pairs", lambda: {"Lamp": {"light": "Dark", "offset": [0, 0, 1]}})
    monkeypatch.setattr(light_pairs, "shadowless", lambda b: "Plain")
    ref = {"t": {"base": "Lamp", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0}}

    def lamp(room):
        return run._ops("p", room, "o", {"t": "LAY1"}, ref, {"t": NS(get=lambda *a: "a lamp")}, [], set(), None, dict, {})[-1]["ref"]["base"]
    assert (lamp("exterior"), lamp("Inn")) == ("Plain", "Dark")
