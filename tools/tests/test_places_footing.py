"""footing.py on tiny meshes of known shape: a lean-to whose roof rests on a house wall floats when its posts stop
short (the whole-piece probe calls it held), a door whose sill the ground climbs is sunk, and the build check's
accepted footing finding must name a still that exists."""
from pathlib import Path

import numpy as np
import pytest

from tools.places import check, footing, shape, xform
from tools.places.look import geom

TOL = {"float": 56.0, "door": 8.0}


def box(x0, y0, z0, x1, y1, z1, k=0):
    v = [[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4),
         (1, 5, 7), (1, 7, 3)]
    return v, [[a + k, b + k, c + k] for a, b, c in f]


def mesh(*boxes):
    v, t = [], []
    for b in boxes:
        bv, bt = box(*b, k=len(v))
        v += bv
        t += bt
    return v, t


class Ground:
    def __init__(self, f):
        self.f = f

    def height(self, x, y):
        return self.f(x, y)

    def water(self, x, y):
        return None


@pytest.fixture(autouse=True, scope="module")
def meshes():
    # a lean-to: a roof slab on four thin posts, 300 by 120, posts 200 high
    shape.register("test/leanto.nif", *mesh((0, 0, 200, 300, 120, 220), (0, 0, 0, 16, 16, 200), (284, 0, 0, 300, 16, 200),
                                           (0, 104, 0, 16, 120, 200), (284, 104, 0, 300, 120, 200)))
    shape.register("test/wall.nif", *mesh((-50, 0, 0, 350, 200, 400)))      # a house wall the roof's back edge meets
    shape.register("test/door.nif", *mesh((-60, -4, 0, 60, 4, 180)))
    shape._POSED.clear()


def piece(pid, model, pos, kind="building", edid=None):
    s = shape.Posed({"id": pid, "model": model, "m": xform.matrix(list(pos), [0, 0, 0], 1.0)})
    lo = [float(a) - float(b) for a, b in zip(s.lo, pos)]
    hi = [float(a) - float(b) for a, b in zip(s.hi, pos)]
    return {"id": pid, "model": model, "m": xform.matrix(list(pos), [0, 0, 0], 1.0), "lo": lo, "hi": hi,
            "resolved": True, "kind": kind, "edid": edid or pid}


def scene(over):
    lean = piece("leanto", "test/leanto.nif", (1000, 1000, over))
    wall = piece("house", "test/wall.nif", (1000, 1120 - 1, 0))
    return lean, wall


def test_a_lean_to_on_short_posts_floats_though_its_roof_rests_on_a_house():
    lean, wall = scene(64)
    flat = Ground(lambda x, y: 0.0)
    got = footing.measure([lean, wall], flat, tol=TOL)
    assert [(r["id"], r["fault"]) for r in got] == [("leanto", "floats")]
    assert abs(got[0]["by"] - 64) <= 2


def test_the_same_lean_to_seated_passes():
    lean, wall = scene(20)
    assert footing.measure([lean, wall], Ground(lambda x, y: 0.0), tol=TOL) == []


def test_on_sloping_ground_the_low_side_posts_are_found():
    lean, wall = scene(0)
    slope = Ground(lambda x, y: -0.4 * (x - 1000))           # the ground falls 120 across the lean-to
    got = footing.measure([lean, wall], slope, tol=TOL)
    assert got and got[0]["fault"] == "floats" and got[0]["by"] >= 100 and got[0]["at"][0] > 1200


def test_a_door_the_ground_climbs_is_sunk_and_a_level_one_is_not():
    door = piece("door", "test/door.nif", (0, 0, 100), kind="door")
    bank = Ground(lambda x, y: 100.0 + (30.0 if x < -30 else 0.0))   # a bank against one jamb, 30 over the sill
    got = footing.measure([door], bank, tol=TOL)
    assert [(r["id"], r["fault"]) for r in got] == [("door", "door sunk")] and abs(got[0]["by"] - 30) <= 1
    assert footing.measure([door], Ground(lambda x, y: 98.0), tol=TOL) == []


def test_a_lean_to_named_overhang_is_no_hanging_thing():
    from tools.places.classify import kind_of
    p = {"kind": "building", "model": "argonia/mudhuts/overhang05.nif", "edid": None}
    assert kind_of(p) != "hanging fixture" and not geom.hangs(p)
    assert geom.hangs({"kind": "static", "model": "clutter/lantern01.nif"})


def test_an_accepted_footing_finding_needs_a_still(tmp_path: Path, monkeypatch):
    from tools.places import accept
    monkeypatch.setattr(accept, "STILLS", tmp_path)     # an accepted still lives under the accepted-stills folder
    res = {"footing": ["helstrom.X: floats: a foot of its mesh 80 units (1.1 m) over the ground at 1,2, nothing"]}
    why = "the posts stand on the rock the world places there, seen in the still from the street"
    fails, acc = check.apply_accepted(res, [{"check": "footing", "ids": ["helstrom.X"], "why": why}])
    assert fails["footing"] and "no still" in fails["footing"][-1] and not acc["footing"]
    still = tmp_path / "s.jpg"
    still.write_bytes(b"x")
    fails, acc = check.apply_accepted(res, [{"check": "footing", "ids": ["helstrom.X"], "why": why, "still": str(still)}])
    assert fails["footing"] == [] and len(acc["footing"]) == 1


def test_the_tolerances_are_measured_from_skyrim():
    t = footing.tolerances()
    c = footing.json.loads(footing.CALIBRATION.read_text())
    assert set(c["towns"]) == set(footing.SKYRIM_TOWNS) and c["percentile"] == 99.0
    assert t["float"] >= c["quantiles"]["float"]["99"] and t["door"] >= c["quantiles"]["door"]["99"]


def test_an_owed_finding_passes_a_moved_or_shrunk_one_passes_a_worse_or_new_one_fails():
    f = {"id": "p.a", "fault": "floats", "by": 60.0, "at": [0, 0], "feet": 1, "model": "m"}
    rows = [{"id": "p.a", "fault": "floats", "by": 60.0, "why": "owed"}]
    assert footing.apply_owed([f], rows) == ([], [footing.line(f)], [])
    assert not footing.apply_owed([dict(f, by=70.0, at=[5, 5])], rows)[0]          # moved, within two land steps
    fails, owed, _ = footing.apply_owed([dict(f, by=80.0)], rows)
    assert len(fails) == 1 and "worse than owed" in fails[0] and not owed
    fails, _, notes = footing.apply_owed([dict(f, id="p.b")], rows)
    # the cured row is stale: it fails, with the one command that deletes it
    assert [x for x in fails if "p.b" in x] and any("p.a" in x and "owedlist drop" in x for x in fails)
    fails, _, _ = footing.apply_owed([], [{"fault": "floats", "by": 3}])
    assert fails and "without its ref" in fails[0]


def test_land_hidden_under_a_towers_plinth_floor_is_never_ground_over_its_door_sill(monkeypatch):
    """Helstrom's Y9TQ and JMJN (2026-12-08): the land under the tower entrance's raised plinth floor read 98 and 71
    over their maker's doors' sills; a walker stands on the plinth, not the land under it."""
    from types import SimpleNamespace

    from tools.places import footing, shape
    monkeypatch.setattr(shape, "posed", lambda p: SimpleNamespace(low=lambda: 382.0))
    p = {"m": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], "lo": [-88, -8, 0], "hi": [88, 8, 292]}
    ground = SimpleNamespace(height=lambda x, y: 478.0)
    assert footing.door_threshold(p, ground)["ground_over_sill"] == 96.0
    assert footing.door_threshold(p, ground, lambda x, y, g: 475.0) is None


def test_the_footing_command_gives_the_place_rules_verdict_accepted_rows_and_maker_seats(tmp_path, monkeypatch):
    """`python -m tools.places footing <place>` and the build's check read one verdict (footing.verdict): Giovesse's
    kit ivy, accepted after looking, is no failure there (2026-12-20: the command listed it floating 1.1 to 2.9 m)."""
    import json as _json
    from tools.places import accept, footing
    monkeypatch.setattr(accept, "STILLS", tmp_path)
    still = tmp_path / "ivy.png"
    still.write_bytes(b"x")
    (tmp_path / "place.json").write_text(_json.dumps({"draft": {"accepted_checks": [
        {"check": "footing", "ids": ["g.IVY"], "why": "the kit's own ivy hung on the castle wall as placed",
         "still": str(still)}]}}))
    found = [{"id": "g.IVY", "fault": "floats", "by": 110.0, "at": [0, 0], "feet": 1, "model": "ivy.nif"},
             {"id": "g.POT", "fault": "floats", "by": 40.0, "at": [5, 5], "feet": 1, "model": "pot.nif"},
             {"id": "g.DOOR", "kind": "door", "fault": "door sunk", "by": 20.0, "at": [9, 9], "model": "door.nif"}]
    fails, owed, notes = footing.verdict(found, tmp_path, seated=lambda i: i == "g.DOOR")
    assert [f.split(":")[0] for f in fails] == ["g.POT"]
    assert any("g.IVY" in n for n in notes)
    fails, _, _ = footing.verdict(found, tmp_path, seated=lambda i: i == "g.DOOR", accepted=False)
    assert sorted(f.split(":")[0] for f in fails) == ["g.IVY", "g.POT"]   # the build's runner applies them after


def test_a_foundation_ending_over_the_ground_is_no_fault_only_where_no_look_reaches_the_gap():
    class Land:
        def height(self, x, y):
            return 0.0

    class Wall:                      # a square of terrace wall, 64 to 640 from the middle, 900 high
        def __init__(self, gap=False):
            self.i0 = self.j0 = -2000 // int(shape.CELL)
            n = -2 * self.i0
            at = (np.arange(n) + self.i0 + 0.5) * shape.CELL
            x, y = np.meshgrid(at, at, indexing="ij")
            far = np.maximum(abs(x), abs(y))
            solid = (64 <= far) & (far <= 640) & ~(gap & (abs(y) < 200) & (x > 0))
            self.under, self.top = np.where(solid, 0.0, np.nan), np.where(solid, 900.0, np.nan)
            self.walk = self.walk_low = np.full((n, n), np.nan)

    assert footing._shut_in(0.0, 0.0, 394.0, 0.0, Land(), [("w", Wall())])
    assert not footing._shut_in(0.0, 0.0, 394.0, 0.0, Land(), [("w", Wall(gap=True))])
    assert not footing._shut_in(0.0, 0.0, 394.0, 0.0, Land(), [])
