"""The assembly library on a made-up room (run in the kit's interpreter:
`<kit>/.venv/bin/python -m unittest tools.tests.test_placing_assemblies`; skipped where shapely is not)."""
import json
import math
import os
import random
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

from tools.tests.test_placing_assets import box, chair

U = 70.0


def table():
    legs = [box((x, y, 0.0), (x + 0.08, y + 0.08, 0.8)) for x in (-0.9, 0.82) for y in (-0.5, 0.42)]
    return np.concatenate(legs + [box((-1.0, -0.6, 0.8), (1.0, 0.6, 0.85))])


MESH = {
    "t/table.nif": table(), "t/chair.nif": chair(),
    "t/widechair.nif": chair() * [1.4, 1.2, 1.0] + [0.0, 0.1, 0.0],
    "t/plate.nif": box((-0.12, -0.12, 0.0), (0.12, 0.12, 0.02)),
    "t/cup.nif": box((-0.04, -0.04, 0.0), (0.04, 0.04, 0.1)),
    "t/tallcup.nif": box((-0.03, -0.03, -0.05), (0.03, 0.03, 0.15)),
    "t/rug.nif": box((-1.5, -1.0, 0.0), (1.5, 1.0, 0.02)),
    "t/sconce.nif": np.concatenate([box((0.0, -0.1, -0.2), (0.02, 0.1, 0.2)), box((0.02, -0.02, 0.0), (0.2, 0.02, 0.04))]),
    "t/sword.nif": box((-0.5, -0.03, -0.01), (0.5, 0.03, 0.01)),
}
MARKS = {"t/chair.nif": [(0.0, 0.0, 35.0, 0.0, 1, 1 | 4 | 8)], "t/widechair.nif": [(0.0, 0.0, 35.0, 0.0, 1, 1 | 4 | 8)]}
BASES = {
    "T:01": ("TestTable", "furniture", "t/table.nif"), "T:02": ("TestChair", "furniture", "t/chair.nif"),
    "T:03": ("TestPlate", "clutter", "t/plate.nif"), "T:04": ("TestCup", "clutter", "t/cup.nif"),
    "T:05": ("TestRug", "static", "t/rug.nif"), "T:06": ("TestWallSconce", "static", "t/sconce.nif"),
    "T:07": ("TestSword", "clutter", "t/sword.nif"), "T:08": ("TestWideChair", "furniture", "t/widechair.nif"),
    "T:09": ("TestTallCup", "clutter", "t/tallcup.nif"),
    "T:10": ("TestRoomFloor", "building", "t/floor.nif"),
}


def refs():
    """A table turned 30 degrees clockwise at (10, 20) m with two chairs, a plate with a cup, a sword laid tilted, a
    rug under it and a sconce over it; a floor piece; game units and radians as a bundle holds them."""
    from tools.places import xform
    T = [10.0 * U, 20.0 * U, 0.0]
    rz = math.radians(30)
    Rt = np.asarray(xform.rotation([0, 0, rz]))

    def put(i, base, local, rot=(0, 0, 0), scale=1.0, own=None):
        pos = (np.asarray(T) + Rt @ (np.asarray(local, float) * U)).tolist()
        return {"id": f"R:{i:02d}", "base": base, "pos": pos, "rot": list(own or [rot[0], rot[1], rz + rot[2]]), "scale": scale}
    return [
        {"id": "R:00", "base": "T:10", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0},
        put(1, "T:01", (0, 0, 0)),
        put(2, "T:02", (0.3, -0.95, 0)),                                  # a chair drawn up at -y, facing the table
        put(3, "T:02", (-0.3, 0.95, 0), rot=(0, 0, math.pi), scale=1.1),  # one at +y, turned round, a tenth bigger
        put(4, "T:03", (0.3, -0.3, 0.85)),                                # a plate on the top
        put(5, "T:04", (0.3, -0.3, 0.87), rot=(0, 0, 0.7)),               # a cup on the plate
        put(6, "T:07", (-0.5, 0.1, 0.87), own=[0.0, 0.25, 1.9]),          # a sword laid on the top, tilted
        put(7, "T:05", (0, 0, 0)),                                        # the rug under all
        put(8, "T:06", (0.6, 0.2, 1.6)),                                  # a sconce over the table
    ]


def bundle_bases():
    return {k: {"key": k, "edid": e, "kind": kind, "model": m, "bounds": [[-10, -10, 0], [10, 10, 10]]}
            for k, (e, kind, m) in BASES.items()}


def fake_models(S, A):
    S._MODELS.clear()
    for model, T in MESH.items():
        rec = A.record_of(A.measure(T, None, MARKS.get(model, ()), model, "k" + model[2:-4]))
        object.__setattr__(rec, "data", dict(rec.data, _render=T))
        V = np.unique(np.round(T.reshape(-1, 3), 4), axis=0)
        S._MODELS[model] = {"key": rec.key, "rec": rec, "H": V, "tops": None}


@unittest.skipUnless(HAVE, "shapely is in the kit's interpreter only")
class Assemblies(unittest.TestCase):
    def setUp(self):
        from tools.places.placing import assemblies, assets
        self.S, self.A = assemblies, assets
        fake_models(assemblies, assets)
        self.patches = [mock.patch.object(assets, "_rows", lambda: {k: {"nordic": False} for k in BASES if k != "T:07"}),
                        mock.patch.object(assets, "model", lambda key: next(m["rec"] for m in assemblies._MODELS.values() if m["key"] == key)),
                        mock.patch.object(assets, "asset", lambda base: None)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.S._MODELS.clear()

    def rows(self, rs=None):
        things, shell, left = self.S.read_cell(rs or refs(), bundle_bases())
        self.assertEqual(len(shell), 1)
        self.S.support(things, lambda p: p["bed"])        # the room's floor is at 0
        return self.S.arrangements("src.t/Room", things, "home")

    def test_what_holds_what_is_read_from_the_records(self):
        rows = self.rows()
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual((r["anchor"]["ref"], r["kind"], r["room"]), ("R:01", "dining", "home"))
        m = {x["ref"]: x for x in r["members"]}
        self.assertEqual({k: (v["relation"], v["parent"]) for k, v in m.items()}, {
            "R:02": ("at", "R:01"), "R:03": ("at", "R:01"), "R:04": ("on", "R:01"), "R:05": ("on", "R:04"),
            "R:06": ("on", "R:01"), "R:07": ("at", "R:01"), "R:08": ("wall", "R:01")})
        self.assertEqual(m["R:04"]["on"]["top"], next(t["id"] for t in self.S._MODELS["t/table.nif"]["rec"].tops if abs(t["z"] - 0.85) < 0.01))
        self.assertAlmostEqual(m["R:04"]["on"]["at"][0], 0.3, places=3)
        self.assertEqual((m["R:02"]["at"]["side"], m["R:03"]["at"]["side"]), ("-y", "+y"))
        self.assertAlmostEqual(m["R:02"]["at"]["along"], 0.3, places=3)
        self.assertEqual(m["R:02"]["at"]["faces"], "+y")              # its own front looks at the table
        self.assertAlmostEqual(m["R:02"]["at"]["off"], 0.95 - 0.25 - 0.6, places=3)
        self.assertEqual((m["R:02"]["role"], m["R:04"]["role"], m["R:07"]["role"], m["R:08"]["role"]),
                         ("seat", "setting", "soft", "light"))
        self.assertEqual((m["R:03"]["scale"], m["R:04"]["optional"], m["R:02"]["optional"]), (1.1, True, False))
        self.assertFalse(m["R:06"]["offered"])                         # a sword is no base a layout is offered
        self.assertEqual([(u["member"], u["use"]) for u in r["users"]], [("R:02", "sit"), ("R:03", "sit")])
        self.assertIn(r["users"][0]["entry"], ("right", "left"))       # its front is under the table
        self.assertAlmostEqual(r["needs"]["height"], 1.8, places=2)
        # a cup on a plate on a table: the cup's place is in the plate's frame
        np.testing.assert_allclose(m["R:05"]["local"][:3], [0, 0, 0.02], atol=1e-5)

    def test_ids_are_by_content_never_by_order(self):
        a = self.rows()
        rs = refs()
        random.Random(4).shuffle(rs)
        b = self.rows(rs)
        self.assertEqual(a[0]["id"], b[0]["id"])
        self.assertEqual(a[0]["id"], self.S.aid_of("src.t/Room", "R:01"))
        self.assertEqual(sorted(json.dumps(m, sort_keys=True) for m in a[0]["members"]),
                         sorted(json.dumps(m, sort_keys=True) for m in b[0]["members"]))

    def test_the_round_trip_and_what_fails_it(self):
        row = self.rows()[0]
        src = {r["id"]: r for r in refs()}
        got = self.S.roundtrip_row(row, src)
        self.assertTrue(got["ok"])
        self.assertLess(got["pos_m"], 1e-4)
        self.assertLess(got["turn_deg"], 1e-3)
        moved = dict(src, **{"R:05": dict(src["R:05"], pos=[src["R:05"]["pos"][0] + 0.02 * U, *src["R:05"]["pos"][1:]])})
        bad = self.S.roundtrip_row(row, moved)
        self.assertEqual((bad["ok"], bad["why"], bad["worst_member"]), (False, "place off", "R:05"))
        turned = dict(src, **{"R:06": dict(src["R:06"], rot=[0.0, 0.25, 1.92])})
        self.assertEqual(self.S.roundtrip_row(row, turned)["why"], "turn off")
        scaled = dict(src, **{"R:03": dict(src["R:03"], scale=1.0)})
        self.assertEqual(self.S.roundtrip_row(row, scaled)["why"], "scale lost")
        gone = {k: v for k, v in src.items() if k != "R:04"}
        self.assertEqual(self.S.roundtrip_row(row, gone)["why"], "a member's source ref is gone")
        orphan = dict(row, members=[m for m in row["members"] if m["ref"] != "R:04"])
        self.assertEqual(self.S.roundtrip_row(orphan, src)["why"], "a member's parent is not in the row")

    def test_an_instance_is_the_makers_arrangement_wherever_it_is_put(self):
        from tools.places import xform
        row = self.rows()[0]
        a = self.S._of(row)
        src = {r["id"]: r for r in refs()}
        with mock.patch.object(self.S, "_thing", lambda base, key: self.A.model(key)):
            same = self.S.instance(a, row["anchor"]["world"][:3], row["anchor"]["world"][3:])
            self.assertEqual(same[0].ref, "R:01")
            self.assertEqual(len(same), 8)
            for P in same:
                s = src[P.ref]
                np.testing.assert_allclose(P.at, np.asarray(s["pos"]) / U, atol=1e-5)
                np.testing.assert_allclose(P.R, np.asarray(xform.rotation(s["rot"])), atol=1e-6)
                self.assertEqual(P.scale, s["scale"])
            # put elsewhere, turned: every member keeps its place against the anchor
            there = self.S.instance(a, [0.0, 0.0, 5.0], 90.0)
            cup = next(P for P in there if P.ref == "R:05")
            np.testing.assert_allclose(cup.at, self.A.rotation(90.0) @ [0.3, -0.3, 0.87] + [0, 0, 5.0], atol=1e-5)

    def test_a_swapped_member_is_placed_by_its_relation(self):
        row = self.rows()[0]
        a = self.S._of(row)
        recs = {k: self.S._MODELS[m]["rec"] for k, (_, _, m) in BASES.items() if m in self.S._MODELS}

        class As:
            def __init__(self, base):
                self.rec, self.key, self.base = recs[base], recs[base].key, base
        with mock.patch.object(self.A, "asset", lambda b: As(b) if b in ("T:08", "T:09") else None), \
                mock.patch.object(self.S, "_rec", lambda x: getattr(x, "rec", x)), \
                mock.patch.object(self.A, "posed", lambda t, at, turn, scale: self.A.Posed(getattr(t, "rec", t), at, turn, scale)):
            got = {P.ref: P for P in self.S.instance(a, [0, 0, 0], 0.0, swap={"R:02": "T:08", "T:04": "T:09"})}
        wide = got["R:02"]
        self.assertEqual(wide.base, "T:08")
        ys = (np.asarray(MESH["t/widechair.nif"]).reshape(-1, 3) @ wide.R.T + wide.at)[:, 1]
        self.assertAlmostEqual(-0.6 - ys.max(), 0.95 - 0.25 - 0.6, places=4)        # the same gap off the table's side
        xs = (np.asarray(MESH["t/widechair.nif"]).reshape(-1, 3) @ wide.R.T + wide.at)[:, 0]
        self.assertAlmostEqual((xs.min() + xs.max()) / 2, 0.3, places=4)             # the same place along it
        self.assertAlmostEqual(wide.at[2], 0.0, places=6)
        tall = got["R:05"]                                                           # its foot on the plate, though its origin is 5 cm up it
        self.assertAlmostEqual(tall.at[2] - 0.05, 0.87, places=5)
        np.testing.assert_allclose(tall.at[:2], [0.3, -0.3], atol=1e-5)
        np.testing.assert_allclose(got["R:04"].at, [0.3, -0.3, 0.85], atol=1e-5)     # what was not swapped stands as it stood

    def test_makers_usage_says_a_back_only_where_they_agree(self):
        class Wall:      # a wall 5 cm behind whatever stands, on its +y side only
            def dist(self, O, D):
                D = np.asarray(D, float)
                return np.full(len(O), 0.07 if D[1] > 0.9 else np.inf)
        rs = [{"id": f"R:{i}", "base": "T:02", "pos": [i * 200.0, 0, 0], "rot": [0, 0, 0], "scale": 1.0} for i in range(6)]
        rs += [{"id": "R:9", "base": "T:07", "pos": [0, 500.0, 0], "rot": [0, math.pi / 2, 0], "scale": 1.0}] * 3
        things, _, _ = self.S.read_cell(rs, bundle_bases())
        self.S.support(things, lambda p: 0.0)
        u = self.S.usage_of(things, Wall())
        self.assertEqual((u["T:02"]["seen"], u["T:02"]["floor"], u["T:02"]["sides"]), (6, 6, {"+y": 6}))
        got = self.S.merge_usage([u])
        self.assertEqual(got["T:02"]["back"], {"side": "+y", "conf": 1.0, "n": 6, "gap": 0.05})
        self.assertEqual(got["T:07"]["rests"][0]["n"], 3)
        self.assertEqual(got["T:02"]["walled"], {"side": "+y", "share": 1.0, "n": 6})
        few = self.S.merge_usage([{"T:02": dict(u["T:02"], floor=4, seen=4)}])
        self.assertNotIn("back", few["T:02"])                 # under five uses: makers have not said

    def test_a_cell_is_written_whole_and_read_once(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "bundles" / "src.t"
            sp = src / "spaces" / "Room"
            sp.mkdir(parents=True)
            (src / "bases.jsonl").write_text("".join(json.dumps(b) + "\n" for b in bundle_bases().values()))
            (sp / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs()))
            with mock.patch.dict(os.environ, {"PLACING_CACHE": d}), mock.patch.object(self.S, "BUNDLES", Path(d) / "bundles"), \
                    mock.patch.object(self.S, "_shell_tris", lambda m: (box((-50, -50, -0.1), (50, 50, 0.0))).astype(np.float32)), \
                    mock.patch.object(self.A, "source", lambda m: (self.S._MODELS[m]["key"], None)):
                self.S._BASES.clear()
                s = self.S.build(workers=1)
                self.assertEqual((s["cells"], s["rows"], s["roundtrip_ok"], s["read_this_run"], s["errors"]), (1, 1, 1, 1, {}))
                a = self.S.like("T:01")[0]
                self.assertEqual((a.id, a.kind, len(a.members)), (self.S.aid_of("src.t/Room", "R:01"), "dining", 7))
                self.assertIs(self.S.assembly(a.id), a)
                self.assertEqual(self.S.like("T:01", "bed"), [])
                self.assertTrue(self.S.roundtrip(a)["ok"])
                self.assertEqual(json.loads(self.A.usage_file().read_text())["T:02"]["seen"], 2)
                self.assertEqual(self.S.build(workers=1)["read_this_run"], 0)          # nothing changed: nothing read
                (sp / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs()[:-1]))
                s = self.S.build(workers=1)
                self.assertEqual(s["read_this_run"], 1)                                # its refs changed: read again
                self.assertEqual(len(self.S.like("T:01")[0].members), 6)
                self.assertTrue(self.S.prove(say=lambda m: None)["ok"] == 1)


if __name__ == "__main__":
    unittest.main()
