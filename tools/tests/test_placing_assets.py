"""The asset library's measures on made-up meshes (run in the kit's interpreter, which has shapely:
`<kit>/.venv/bin/python -m unittest tools.tests.test_placing_assets`; skipped where shapely is not)."""
import json
import math
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

try:
    import shapely  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


def box(lo, hi):
    """A closed box's 12 triangles, faces wound outward."""
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    f = [(0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3), (0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5),
         (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6)]
    return c[np.array(f)]


def chair():
    legs = [box((x, y, 0.0), (x + 0.05, y + 0.05, 0.45)) for x in (-0.25, 0.20) for y in (-0.25, 0.20)]
    return np.concatenate(legs + [box((-0.25, -0.25, 0.45), (0.25, 0.25, 0.50)),
                                  box((-0.25, -0.25, 0.50), (0.25, -0.20, 1.0))])


def cupboard():
    """Two sides, a back at +y, a foot board, two boards and a top: open to -y."""
    return np.concatenate([box((-0.5, -0.2, 0.0), (-0.47, 0.2, 1.6)), box((0.47, -0.2, 0.0), (0.5, 0.2, 1.6)),
                           box((-0.5, 0.17, 0.0), (0.5, 0.2, 1.6)),
                           box((-0.47, -0.2, 0.10), (0.47, 0.17, 0.13)), box((-0.47, -0.2, 0.60), (0.47, 0.17, 0.63)),
                           box((-0.47, -0.2, 1.10), (0.47, 0.17, 1.13)), box((-0.5, -0.2, 1.6), (0.5, 0.2, 1.63))])


@unittest.skipUnless(HAVE, "shapely is in the kit's interpreter only")
class Measures(unittest.TestCase):
    def setUp(self):
        from tools.places.placing import assets
        self.A = assets

    def test_a_four_legged_chair_bears_on_its_feet(self):
        rec = self.A.measure(chair(), None, [(0.0, 0.0, 35.0, 0.0, 1, 1 | 4 | 8)])
        self.assertEqual(rec["bed"]["kind"], "feet")
        self.assertEqual(len(rec["feet"]), 4)
        for f in rec["feet"]:
            self.assertAlmostEqual(f["area"], 0.0025, delta=0.0004)      # each leg's own 5 cm square
            self.assertAlmostEqual(abs(f["at"][0]), 0.225, delta=0.005)
        # the air between the legs is no foot: the patches cover a twentieth of the footprint
        self.assertLess(sum(f["area"] for f in rec["feet"]), 0.05 * 0.25)
        seat = [t for t in rec["tops"] if t["kind"] == "seat"]
        self.assertEqual(len(seat), 1)
        self.assertAlmostEqual(seat[0]["z"], 0.50, delta=0.002)
        self.assertEqual(rec["sides"]["front"], {"side": "+y", "conf": 0.9, "from": "marker"})

    def test_a_leg_drawn_open_underneath_is_still_a_foot(self):
        T = chair()
        T = T[~((T[:, :, 2].max(1) <= 1e-9))]          # the legs' under caps taken away
        rec = self.A.measure(T)
        self.assertEqual(len(rec["feet"]), 4)
        self.assertAlmostEqual(rec["feet"][0]["area"], 0.0025, delta=0.0005)

    def test_a_cupboards_boards_are_each_a_surface(self):
        rec = self.A.measure(cupboard())
        zs = [round(t["z"], 2) for t in rec["tops"]]
        self.assertEqual(zs, [0.13, 0.63, 1.13, 1.63])
        boards = [t for t in rec["tops"] if t["kind"] == "board"]
        self.assertEqual(len(boards), 3)
        for t in boards:
            self.assertAlmostEqual(t["area"], 0.94 * 0.37, delta=0.01)
            self.assertAlmostEqual(t["head"], 0.47, delta=0.02)
            self.assertGreaterEqual(t["open"]["-y"], 0.9)
            self.assertEqual(t["open"]["+y"], 0.0)
        self.assertEqual(rec["tops"][-1]["kind"], "top")
        self.assertIsNone(rec["tops"][-1]["head"])
        self.assertEqual(rec["sides"]["back"]["side"], "+y")
        self.assertEqual(rec["sides"]["back"]["from"], "mesh")
        self.assertEqual(rec["sides"]["front"]["side"], "-y")

    def test_a_surface_is_its_outline_less_what_stands_in_it(self):
        T = np.concatenate([box((-0.5, -0.3, 0.0), (0.5, 0.3, 0.8)), box((-0.1, -0.1, 0.8), (0.1, 0.1, 1.2))])
        top = [t for t in self.A.measure(T)["tops"] if abs(t["z"] - 0.8) < 0.01]
        self.assertEqual(len(top), 1)
        self.assertEqual(len(top[0]["outline"]), 2)                      # the outline and the jug's hole
        self.assertAlmostEqual(top[0]["area"], 0.6 - 0.04, delta=0.01)

    def test_a_top_that_rises_to_its_middle_is_one_top(self):
        c, k = [0.0, 0.0, 0.84], [[-0.5, -0.5, 0.8], [0.5, -0.5, 0.8], [0.5, 0.5, 0.8], [-0.5, 0.5, 0.8]]
        crown = np.array([[k[i], k[(i + 1) % 4], c] for i in range(4)], float)
        tops = self.A.measure(np.concatenate([box((-0.5, -0.5, 0.0), (0.5, 0.5, 0.8))[:-2][:10], crown]))["tops"]
        self.assertEqual(len(tops), 1)
        self.assertAlmostEqual(tops[0]["area"], 1.0, delta=0.01)
        # two boards drawn apart at one height are one surface; a flight of steps is cut into its steps
        two = np.concatenate([box((-0.5, -0.2, 0.0), (0.0, 0.2, 0.5)), box((0.0, -0.2, 0.0), (0.5, 0.2, 0.5))])
        self.assertEqual([round(t["area"], 2) for t in self.A.measure(two)["tops"]], [0.4])

    def test_a_tray_has_a_lip_and_a_shut_box_inside_is_no_surface(self):
        tray = np.concatenate([box((-0.3, -0.2, 0.0), (0.3, 0.2, 0.02)), box((-0.3, -0.2, 0.02), (-0.28, 0.2, 0.12)),
                               box((0.28, -0.2, 0.02), (0.3, 0.2, 0.12)), box((-0.3, -0.2, 0.02), (0.3, -0.18, 0.12)),
                               box((-0.3, 0.18, 0.02), (0.3, 0.2, 0.12))])
        floor = self.A.measure(tray)["tops"][0]
        self.assertEqual(floor["kind"], "floor of a vessel")
        self.assertEqual(floor["lip"], 0.08)
        self.assertEqual(self.A.measure(tray)["bed"]["kind"], "slab")
        shut = np.concatenate([tray, box((-0.3, -0.2, 0.12), (0.3, 0.2, 0.14))])
        self.assertEqual([round(t["z"], 2) for t in self.A.measure(shut)["tops"]], [0.14])

    def test_a_wall_piece_has_its_wall_side_and_patches(self):
        sconce = np.concatenate([box((0.0, -0.1, -0.2), (0.02, 0.1, 0.2)), box((0.02, -0.02, 0.0), (0.2, 0.02, 0.04))])
        rec = self.A.measure(sconce)
        self.assertEqual(rec["wall"]["side"], "-x")
        self.assertAlmostEqual(rec["wall"]["plane"], 0.0)
        from shapely.geometry import Polygon
        self.assertAlmostEqual(Polygon(rec["wall"]["patches"][0][0]).area, 0.2 * 0.4, delta=0.002)
        self.assertEqual(rec["sides"]["back"]["side"], "-x")
        self.assertNotIn("wall", self.A.measure(chair()))

    def test_rests_and_their_turns(self):
        plank = box((-1.0, -0.1, 0.0), (1.0, 0.1, 0.4))
        rests = {r["side"]: r for r in self.A.measure(plank)["rests"]}
        self.assertEqual(self.A.measure(plank)["rests"][0]["name"], "upright")
        self.assertIn("-y", rests)
        self.assertNotIn("+x", rests)        # stood on its end it tips at under ten degrees
        for side, r in rests.items():
            R = self.A.rotation(r["turn"])
            n = np.zeros(3)
            n["xyz".index(side[1])] = 1.0 if side[0] == "+" else -1.0
            np.testing.assert_allclose(R @ n, [0, 0, -1], atol=1e-9)     # the side is turned down
            low = (plank.reshape(-1, 3) @ R.T)[:, 2].min()
            self.assertAlmostEqual(low, r["bed_z"], places=4)

    def test_turns_go_there_and_back(self):
        for turn in ([0, 0, 37.0], [12.0, -30.0, 200.0], [-90.0, 0.0, 15.0]):
            R = self.A.rotation(turn)
            np.testing.assert_allclose(self.A.rotation(self.A.turn_of(R)), R, atol=1e-9)
        np.testing.assert_allclose(self.A.rotation(90.0) @ [1, 0, 0], [0, 1, 0], atol=1e-12)   # counter-clockwise

    def test_entries_equal_use_spaces(self):
        from tools.places import shape, use_space
        T = chair() * self.A.UNITS
        marks = [(0.0, 0.0, 35.0, 0.3, 1, 1 | 4 | 8), (5.0, 2.0, 35.0, math.pi, 2, 2 | 8)]
        shape.register("test/placing_chair.nif", T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))
        use_space.register("test/placing_chair.nif", marks)
        rec = self.A.measure(T / self.A.UNITS, None, marks, "test/placing_chair.nif")
        p = {"id": "a", "model": "test/placing_chair.nif", "kind": "furniture", "m": np.eye(4).tolist()}
        theirs = use_space.entries(p, [p])
        mine = [e for m in rec["markers"] for e in m["entries"]]
        self.assertEqual([e["way"] for e in theirs], [e["way"] for e in mine])
        self.assertEqual(len(mine), 5)
        self.assertEqual([m["use"] for m in rec["markers"]], ["sit", "sleep"])
        # the standing spot of the first marker's front: past the +y edge by use_space's 2 + STAND / 2 units
        front = mine[0]
        self.assertAlmostEqual(front["spot"][1], 0.25 + (2 + use_space.STAND / 2) / self.A.UNITS, places=3)

    def test_posed_reads_the_record_in_the_world(self):
        rec = self.A.record_of(self.A.measure(chair(), None, [(0.0, 0.0, 35.0, 0.0, 1, 1)]))
        P = self.A.posed(rec, [10.0, 5.0, 2.0], 90.0, 2.0)
        feet = P.feet()
        self.assertEqual(len(feet), 4)
        self.assertTrue(all(abs(f["at"][2] - 2.0) < 1e-9 for f in feet))
        self.assertAlmostEqual(max(f["at"][0] for f in feet), 10.0 + 0.45, places=3)
        np.testing.assert_allclose(P.markers()[0]["front"], [-1, 0, 0], atol=1e-9)   # +y turned a quarter left
        np.testing.assert_allclose(P.side("front"), [-1, 0, 0], atol=1e-9)
        seat = next(t for t in P.tops() if t["kind"] == "seat")
        self.assertAlmostEqual(seat["z"], 3.0)
        self.assertAlmostEqual(seat["area"], (0.25 - 0.025) * 4, delta=0.02)   # the back stands in it


@unittest.skipUnless(HAVE, "shapely is in the kit's interpreter only")
class Library(unittest.TestCase):
    def test_every_held_base_is_a_row_or_a_counted_exclusion_and_a_rerun_measures_nothing(self):
        from tools.places import shape, use_space
        from tools.places.placing import assets as A
        cat = {
            "T.esp:000001": {"key": "T.esp:000001", "edid": "TestChair", "type": "FURN", "kind": "furniture",
                             "model": "test/pl_chair.nif", "has_model": True, "plugin": "T.esp"},
            "T.esp:000002": {"key": "T.esp:000002", "edid": "TestChairRed", "type": "FURN", "kind": "furniture",
                             "model": "test/pl_chair.nif", "has_model": True, "plugin": "T.esp"},
            "T.esp:000003": {"key": "T.esp:000003", "edid": "TestSword", "type": "WEAP", "kind": "clutter",
                             "model": "weapons/sword.nif", "has_model": True, "plugin": "T.esp"},
            "T.esp:000004": {"key": "T.esp:000004", "edid": "XMarkerThing", "type": "STAT", "kind": "marker",
                             "model": None, "has_model": False, "plugin": "T.esp"},
            "T.esp:000005": {"key": "T.esp:000005", "edid": "TestGone", "type": "MISC", "kind": "clutter",
                             "model": "test/pl_gone.nif", "has_model": True, "plugin": "T.esp"},
            "T.esp:000006": {"key": "T.esp:000006", "edid": "FXmist01", "type": "STAT", "kind": "static",
                             "model": "effects/fxmist01.nif", "has_model": True, "plugin": "T.esp"},
            "T.esp:000007": {"key": "T.esp:000007", "edid": "TestSound", "type": "SOUN", "kind": "sound",
                             "model": None, "has_model": False, "plugin": "T.esp"},
            "T.esp:000008": {"key": "T.esp:000008", "edid": "TestHouse", "type": "STAT", "kind": "building",
                             "model": "test/pl_house.nif", "has_model": True, "plugin": "T.esp"},
        }
        cat["T.esp:000009"] = {"key": "T.esp:000009", "edid": "TestHall", "type": "STAT", "kind": "static",
                               "model": "test/pl_hall.nif", "has_model": True, "plugin": "T.esp",
                               "bounds": [[-700, -300, 0], [700, 300, 400]]}
        cat["T.esp:00000A"] = {"key": "T.esp:00000A", "edid": "ArgoniaKitGideon_Home1", "type": "STAT", "kind": "static",
                               "model": "test/pl_home.nif", "has_model": True, "plugin": "T.esp"}
        tris = {"test/pl_chair.nif": chair() * A.UNITS}
        calls = []

        def model_tris(m):
            calls.append(m)
            return tris.get(m)
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.dict(os.environ, {"PLACING_CACHE": d}), \
                mock.patch("tools.places.draft_bundle.catalogue", lambda: cat), \
                mock.patch.object(A, "source", lambda m: (("k" + m.split("/")[-1][:-4]) if m in tris else None,
                                                          None if m in tris else "no such file")), \
                mock.patch("tools.places.look.outline.model_tris", model_tris), \
                mock.patch("tools.places.seat._collision_tris", lambda m: tris[m][:12]), \
                mock.patch.object(shape, "REAL", False):
            use_space.register("test/pl_chair.nif", [(0.0, 0.0, 35.0, 0.0, 1, 1)])
            A._LOADED.clear()
            s = A.build(workers=1)
            self.assertEqual((s["held"], s["bases"], s["models"], s["excluded_total"], s["waiting"]), (10, 2, 1, 8, 0))
            self.assertEqual(s["measured_this_run"], 1)
            rows = [json.loads(x) for x in (A.root() / "bases.jsonl").read_text().splitlines()]
            exc = {r["base"]: r["reason"] for r in map(json.loads, (A.root() / "excluded.jsonl").read_text().splitlines())}
            self.assertEqual({r["base"] for r in rows} | set(exc), set(cat))          # none silent
            self.assertEqual(exc["T.esp:000003"], "not a thing a room holds: a WEAP record (clutter)")
            self.assertEqual(exc["T.esp:000004"], "editor marker only")
            self.assertEqual(exc["T.esp:000005"], "model unreadable: no such file")
            self.assertEqual(exc["T.esp:000006"], "effect")
            self.assertEqual(exc["T.esp:000007"], "no model")
            self.assertEqual(exc["T.esp:000008"], "not a thing a room holds: building")
            self.assertIn("its record's reach is 20 by 9 by 6 m", exc["T.esp:000009"])
            self.assertIn("a part of a kit-built place", exc["T.esp:00000A"])
            a = A.asset("T.esp:000002")
            self.assertEqual((a.kind, a.key, a.rec.collision_state), ("furniture", "kpl_chair", "own"))
            self.assertEqual(a.rec.render().shape, (len(chair()), 3, 3))
            self.assertEqual(a.rec.collision().shape, (12, 3, 3))
            self.assertIsNone(A.asset("T.esp:000003"))
            self.assertEqual(A.why_excluded("T.esp:000003"), exc["T.esp:000003"])
            self.assertIs(A.model("test/pl_chair.nif"), A.model("kpl_chair"))
            # a second run reads no model that stands; a changed model (a new key) is measured, alone
            calls.clear()
            self.assertEqual(A.build(workers=1)["measured_this_run"], 0)
            self.assertEqual(calls, [])
            with mock.patch.object(A, "source", lambda m: ("k2", None) if m in tris else (None, "no such file")):
                s = A.build(workers=1)
            self.assertEqual((s["measured_this_run"], calls), (1, ["test/pl_chair.nif"]))
            self.assertEqual(A.asset("T.esp:000001").key, "k2")
            # while what a model is made from stands, a rerun does not even look its key up
            looked = []
            with mock.patch.object(A, "made_from", lambda m: ["loose", m, 1]), \
                    mock.patch.object(A, "source", lambda m: (looked.append(m), ("k2", None) if m in tris else (None, "no such file"))[1]):
                A.build(workers=1)
                self.assertEqual(sorted(set(looked)), ["test/pl_chair.nif", "test/pl_gone.nif"])
                looked.clear()
                s = A.build(workers=1)
                self.assertEqual((looked, s["measured_this_run"], s["bases"], s["excluded_total"]), ([], 0, 2, 8))
            # a record written whole or not at all: a half-written npz is no record
            (Path(d) / "x").write_text("")
            self.assertFalse(list((A.root() / "models").glob("*.tmp*")))


if __name__ == "__main__":
    unittest.main()
