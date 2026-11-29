"""The like-for-like swap tools (tools/places/swap.py, the look verb `swap`) and the interior checks
(tools/places/interiors.py): ranking by function, size and culture; floaters' companions bleeders, lone things,
ruled rows and near-copy rooms, measured on box stand-ins (real models off)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.places import interiors, shape, swap, xform  # noqa: E402

shape.REAL = False


def row(key, edid, typ="FURN", name=None, kw=(), size=(140, 200, 70), plugin="Skyrim.esm", model=None):
    w, d, h = size
    return {"key": key, "edid": edid, "type": typ, "name": name, "keywords": list(kw), "plugin": plugin,
            "model": model or f"m/{edid.lower()}.nif", "bounds": [[-w / 2, -d / 2, 0], [w / 2, d / 2, h]]}


def piece(pid, base, kind, x, y, z=0.0, size=(40, 40, 40), yaw=0.0, edid=None):
    w, d, h = size
    return {"id": pid, "base": base, "kind": kind, "edid": edid or base, "model": f"box/{pid}",
            "m": xform.matrix([x, y, z], [0, 0, yaw], 1), "lo": [-w / 2, -d / 2, 0], "hi": [w / 2, d / 2, h]}


def test_culture_reads_folders_ids_and_plugins():
    assert swap.culture(row("a", "OrcBedSingle01L", model="furniture/orcfurniture/orcbedsingle01.nif")) == "orcish"
    assert swap.culture(row("b", "Bedroll01F", model="furniture/bedroll/bedroll01.nif")) == "fur"
    assert swap.culture(row("c", "NorTentSmall")) == "nordic"
    assert swap.culture(row("d", "ALPARusticBed01L", plugin="King of the Murkmire.esp")) == "native"
    assert swap.culture(row("e", "DwaSpSSFurnitureBedSingle01L")) == "dwemer"
    assert swap.culture(row("f", "BedrollHay01MudL", plugin="King of the Murkmire.esp")) == "native"


def test_function_is_kept_by_keyword_family_and_light_record():
    bed = row("o", "OrcBedSingle01L", name="Bed", kw=["FurnitureBed"])
    assert swap.same_function(bed, row("n", "ALPARusticBed01L", name="Bed", kw=["FurnitureBed"]))
    assert not swap.same_function(bed, row("x", "ALPARusticChair02", name="Chair", kw=["FurnitureChair"]))
    roll = row("r", "Bedroll01F", name="Bed Roll", kw=["FurnitureBedRoll"])
    assert swap.same_function(roll, row("h", "BedrollHay01MudL", name="Hay Pile", kw=["FurnitureBedRoll"]))
    lamp = row("l", "CandleLanternwithCandle01", typ="STAT")
    assert swap.same_function(lamp, row("p", "SOMRLanternPaper01", typ="STAT"))
    assert not swap.same_function(lamp, row("t", "Torch01", typ="LIGH"))      # a light record only for a light record
    assert not swap.same_function(lamp, row("k", "BasketClosed01", typ="STAT"))


def test_rank_puts_native_first_and_drops_foreign_and_far_sizes():
    orig = row("o", "OrcBedSingle01L", name="Bed", kw=["FurnitureBed"], model="furniture/orcfurniture/orcbed.nif")
    pool = [row("n1", "CommonBed01L", name="Bed", kw=["FurnitureBed"]),
            row("n2", "ALPARusticBed01L", name="Bed", kw=["FurnitureBed"], plugin="King of the Murkmire.esp", size=(150, 210, 66)),
            row("n3", "NorthBedHuge", name="Bed", kw=["FurnitureBed"], model="furniture/nordic/bed.nif"),
            row("n4", "ALPATinyBed", name="Bed", kw=["FurnitureBed"], plugin="King of the Murkmire.esp", size=(40, 50, 20))]
    got = [r["key"] for r in swap.rank(orig, pool)]
    assert got == ["n2", "n1"]


def test_ruled_row_is_found_and_a_heap_is_not():
    row_ = [piece(f"b{i}", "Bundle", "static", 0, i * 30.0, edid="MorrClutterStickBundle") for i in range(5)]
    assert interiors.ruled(row_)[0]["count"] == 5
    heap = [piece(f"h{i}", "Bundle", "static", x, y, yaw=a, edid="MorrClutterStickBundle")
            for i, (x, y, a) in enumerate([(0, 0, 0.2), (25, 8, 1.9), (10, 30, 3.0), (-15, 18, 0.9), (30, 35, 2.4)])]
    assert interiors.ruled(heap) == []


def test_lone_loose_thing_against_one_by_a_wall_and_a_group():
    wall = piece("w", "Wall", "building", 0, 0, size=(400, 20, 300))
    by_wall = piece("c1", "Crate", "clutter", 0, 40, edid="CrateSmall01")
    alone = piece("c2", "Crate", "clutter", 0, 600, edid="CrateSmall01")
    group = [piece(f"g{i}", "Basket", "clutter", 900 + 40 * i, 900, edid="Basket01") for i in range(3)]
    got = {x["id"] for x in interiors.lone([wall, by_wall, alone] + group)}
    assert got == {"c2"}


def test_bleeder_is_a_hard_thing_cut_into_another_and_soft_things_give():
    table = piece("t", "Table", "furniture", 0, 0, size=(200, 100, 80), edid="ALPAFurnTable01")
    chest = piece("c", "Chest", "container", 60, 0, size=(80, 60, 60), edid="ChestSmall01")
    sack = piece("s", "Sack", "container", -60, 0, size=(60, 60, 50), edid="MiscSackLarge")
    got = interiors.bleeders([table, chest, sack])
    assert [(b["id"], b["into"]) for b in got] == [("c", "t")]
    apart = piece("c", "Chest", "container", 400, 0, size=(80, 60, 60), edid="ChestSmall01")
    assert interiors.bleeders([table, apart]) == []


def test_alike_flags_a_copied_room_and_passes_a_refurnished_one():
    def room(dx, bases):
        door = piece("d", "Door", "door", 0, 0)
        return [door] + [piece(f"f{i}", b, "furniture", 100 + 120 * i + dx, 200) for i, b in enumerate(bases)], door
    a, da = room(0, ["Bed", "Chair", "Table", "Chest"])
    b, db = room(0, ["Bed", "Chair", "Table", "Chest"])
    c, dc = room(0, ["Hammock", "Loom", "Basket", "Bed"])
    assert interiors.alike(a, b, da, db)["copy"]
    r = interiors.alike(a, c, da, dc)
    assert not r["copy"] and r["things"] < 0.5
    assert math.isclose(interiors.alike(a, b, da, db)["layout"], 1.0)


class _Room:
    """A room of box stand-ins, as much of a look Scene as the swap hand reads."""
    def __init__(self, rows, sizes):
        self.place_id, self.space, self.sizes = "test-place", "Hut", sizes
        self.refs = {r["id"]: r for r in rows}
        self.pieces = [self.piece(r) for r in rows]

    def piece(self, r):
        if r["base"] not in self.sizes:
            return {"id": r["id"], "missing": True}
        w, d, h, z0 = self.sizes[r["base"]]
        return {"id": r["id"], "base": r["base"], "kind": r.get("kind"), "edid": r["base"], "model": f"box/{r['base']}",
                "m": xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1)),
                "lo": [-w / 2, -d / 2, z0], "hi": [w / 2, d / 2, z0 + h]}


def test_swap_keeps_pose_and_owner_and_seats_the_new_underside_where_the_old_was():
    from tools.places.look import verbs
    old = {"id": "Skyrim.esm:000001", "base": "OrcBed", "kind": "furniture", "pos": [100.0, 50.0, 10.0],
           "rot": [0, 0, 1.2], "scale": 1, "owner": {"owner": "X:1"}, "flags": ["persistent"], "seat": {"mode": "free"}}
    sc = _Room([old], {"OrcBed": (140, 200, 70, 0.0), "MarshBed": (150, 210, 66, -6.0)})
    ops = verbs._swap(sc, [old], ["Skyrim.esm:000001", "MarshBed"], {"why": "a marsh bed"}, {})
    assert [o["op"] for o in ops] == ["ref.remove", "ref.add"]
    new = ops[1]["ref"]
    assert new["base"] == "MarshBed" and new["rot"] == [0, 0, 1.2] and new["owner"] == {"owner": "X:1"}
    assert new["pos"][:2] == [100.0, 50.0] and math.isclose(new["pos"][2], 16.0, abs_tol=0.01)   # its model starts 6 under
    rep = ops[0]["_swaps"][0]
    assert rep["old"] == old["id"] and rep["footprint_after"] != rep["footprint_before"]
    try:
        verbs._swap(sc, [old], ["Skyrim.esm:000001", "NoSuchBase"], {"why": "x"}, {})
        raise AssertionError("an unknown base is refused")
    except ValueError:
        pass
