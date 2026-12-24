"""The like-for-like swap tools (tools/places/swap.py, the look verb `swap`) and the interior checks
(tools/places/interiors.py): ranking by function, size and culture; floaters' companions bleeders, lone things,
ruled rows and near-copy rooms, measured on box stand-ins (real models off)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.places import interiors, shape, swap, xform  # noqa: E402

import pytest  # noqa: E402


@pytest.fixture(autouse=True, scope="module")
def _box_stand_ins():
    """Real models off for this module only: the flag is shared by every test in the run."""
    was = shape.REAL
    shape.REAL = False
    yield
    shape.REAL = was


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


def test_bleeder_is_a_hard_thing_cut_into_another_and_a_container_is_hard_whatever_its_name():
    table = piece("t", "Table", "furniture", 0, 0, size=(200, 100, 80), edid="ALPAFurnTable01")
    chest = piece("c", "Chest", "container", 60, 0, size=(80, 60, 60), edid="ChestSmall01")
    sack = piece("s", "Sack", "container", -60, 0, size=(60, 60, 50), edid="MiscSackLarge")
    got = interiors.bleeders([table, chest, sack])
    assert sorted((b["id"], b["into"]) for b in got) == [("c", "t"), ("s", "t")]
    apart = piece("c", "Chest", "container", 400, 0, size=(80, 60, 60), edid="ChestSmall01")
    assert interiors.bleeders([table, apart]) == []
    frame = piece("f", "Frame", "static", 1000, 0, size=(160, 60, 260), edid="MudHutDoorway02B")
    door = piece("d", "Door", "door", 1000, 0, size=(120, 20, 240), edid="ThatchHutDoor01")
    assert interiors.bleeders([frame, door]) == [], "a door sits in its own doorway"


def test_a_piece_swapped_back_to_its_source_base_is_the_sources_again():
    from types import SimpleNamespace
    back = {"id": "S:1", "base": "OrcDresser", "swapped_from": "OrcDresser", "why": "back to the source's", "pos": [0, 0, 0]}
    kept = {"id": "S:2", "base": "MarshBed", "swapped_from": "OrcBed", "why": "a marsh bed", "pos": [0, 0, 0]}
    sc = SimpleNamespace(space="Hall", refs={r["id"]: r for r in (back, kept)},
                         files={"spaces": {"Hall": {"refs": [back, kept]}}})
    assert interiors.hand_made(sc, {"S:1", "S:2"}) == {"S:2"}


def test_a_piece_given_only_a_name_stands_as_its_maker_set_it(tmp_path):
    import json
    from types import SimpleNamespace
    room = tmp_path / "spaces" / "Crypt"
    room.mkdir(parents=True)
    made = {"id": "S:1", "base": "Coffin", "pos": [1, 2, 3], "rot": [0, 0, 0], "scale": 1}
    (room / "refs.jsonl").write_text("".join(json.dumps({**made, "id": i}) + "\n" for i in ("S:1", "S:2")))
    named = {**made, "src": "S:1", "name": "Ayleid Reliquary", "why": "the boss chest"}
    moved = {**made, "id": "S:2", "src": "S:2", "pos": [9, 2, 3], "why": "moved"}
    sc = SimpleNamespace(space="Crypt", refs={r["id"]: r for r in (named, moved)}, maker_src=tmp_path,
                         info={"copy_of": "src/Crypt"}, files={"spaces": {"Crypt": {"refs": [named, moved]}}})
    assert interiors.hand_made(sc) == {"S:2"}
    ours = {**made, "id": "K:1", "why": "a kit's own row"}
    sc = SimpleNamespace(space="Hall", refs={"K:1": ours}, maker_src=tmp_path, info={"copy_of": "Skyrim.esm/Prison", "cut": {"empty": True}},
                         files={"spaces": {"Hall": {"refs": [ours]}}})
    assert interiors.hand_made(sc) == {"K:1"}, "a kit's room that takes a cell's header alone has no source rows to read"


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


def test_inside_a_room_its_shell_never_blocks_the_camera_and_views_are_lit_as_the_game_lights_them():
    from tools.places.look import capture, verbs
    shell = piece("shell", "Mound", "static", 0, 0, z=-50, size=(3000, 3000, 600), edid="01mudmound")
    crate = piece("crate", "Crate", "static", 500, 500, size=(200, 200, 200), edid="CrateLarge")
    assert capture.camera_inside([0.0, 0.0, 112.0], [shell], None, room=True) is None
    assert capture.camera_inside([500.0, 500.0, 100.0], [shell, crate], None, room=True)   # a crate still blocks
    assert not verbs.lit_fill(True, {}) and not verbs.lit_fill(True, {"own-light": True}) and verbs.lit_fill(True, {"lit": True})
    assert not verbs.lit_fill(False, {}) and verbs.lit_fill(False, {"lit": True})


def test_a_low_cave_roof_over_the_furniture_lowers_the_plan_cut():
    from types import SimpleNamespace
    from tools.places.look import room, verbs
    roof = piece("roof", "Roof", "static", 0, 0, z=200, size=(2000, 2000, 40), edid="01mudmound")
    bed = piece("bed", "Bed", "furniture", 100, 100, size=(140, 200, 70), edid="ALPAFurnSingleBed01")
    sc = SimpleNamespace(ground=SimpleNamespace(floor=0.0), pieces=[roof, bed])
    assert verbs.low_ceiling(sc) == 190.0
    sc.pieces = [bed]
    assert verbs.low_ceiling(sc) == room.CEILING


def test_a_room_of_a_shared_cell_is_framed_on_its_own_furnishing():
    from types import SimpleNamespace
    from tools.places.look import verbs
    things = [piece(f"t{i}", "Table", "furniture", 1000 + 100 * i, 2000, edid="ALPAFurnTable01") for i in range(3)]
    sc = SimpleNamespace(pieces=things)
    assert verbs.furnished_box(sc, (-5000, -5000, 9000, 9000)) == (700.0, 1700.0, 1500.0, 2300.0)
    assert verbs.furnished_box(SimpleNamespace(pieces=things[:1]), (0, 0, 10, 10)) == (0, 0, 10, 10)


def test_a_dome_over_the_furnishing_is_left_out_of_the_plan_view():
    from types import SimpleNamespace
    from tools.places.look import verbs
    dome = piece("dome", "Dome", "static", 0, 0, z=150, size=(2000, 2000, 30), edid="01mudmound")
    bed = piece("bed", "Bed", "furniture", 100, 100, size=(140, 200, 70), edid="ALPAFurnSingleBed01")
    sc = SimpleNamespace(pieces=[dome, bed])
    assert verbs.covers_room(sc, dome, 330.0)
    assert not verbs.covers_room(sc, dome, 120.0)   # cut away already


def _nif_with_marker(kind: int) -> bytes:
    """The smallest NIF the reader takes: one BSFurnitureMarkerNode block with one marker of this kind."""
    import struct
    head = b"Gamebryo File Format, Version 20.2.0.7\n" + struct.pack("<IBII", 0x14020007, 1, 12, 1) + struct.pack("<I", 100)
    head += b"\x00\x00\x00" + struct.pack("<H", 1) + struct.pack("<I", 21) + b"BSFurnitureMarkerNode"
    block = struct.pack("<II", 0, 1) + struct.pack("<3ff", 0, 0, 0, 1.5) + struct.pack("<HH", kind, 13)
    head += struct.pack("<H", 0) + struct.pack("<I", len(block)) + struct.pack("<II", 0, 0) + struct.pack("<I", 0)
    return head + block


def test_markers_say_whether_a_swapped_bed_still_sleeps():
    bed, chair = _nif_with_marker(2), _nif_with_marker(1)
    got = swap.markers("bed.nif", read=lambda m: bed)
    assert got == [{"kind": "sleep", "heading": 1.5, "entry": 13}]
    assert swap.keeps_markers(got, swap.markers("b2.nif", read=lambda m: bed))
    assert not swap.keeps_markers(got, swap.markers("c.nif", read=lambda m: chair))
    assert swap.markers("x.nif", read=lambda m: None) is None and swap.keeps_markers(None, got) is None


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
    assert [o["op"] for o in ops] == ["ref.move"] and ops[0]["id"] == old["id"]   # the row keeps its id: who names it stays right
    row = dict(old, **ops[0]["after"])
    assert row["base"] == "MarshBed" and row["swapped_from"] == "OrcBed" and row["why"] == "a marsh bed"
    assert row["rot"] == [0, 0, 1.2] and row["owner"] == {"owner": "X:1"} and row["flags"] == ["persistent"]
    assert row["pos"][:2] == [100.0, 50.0] and math.isclose(row["pos"][2], 16.0, abs_tol=0.01)   # its model starts 6 under
    assert ops[0]["before"]["base"] == "OrcBed" and ops[0]["before"]["pos"] == old["pos"]
    from tools.places import edits
    edits.check_op({k: v for k, v in ops[0].items() if not k.startswith("_")} | {"n": 1})   # a valid edit, as committed
    rep = ops[0]["_swaps"][0]
    assert rep["id"] == old["id"] and rep["to"] == "MarshBed" and rep["footprint_after"] != rep["footprint_before"]
    try:
        verbs._swap(sc, [old], ["Skyrim.esm:000001", "NoSuchBase"], {"why": "x"}, {})
        raise AssertionError("an unknown base is refused")
    except ValueError:
        pass


def test_a_candle_on_a_shelfs_middle_board_is_no_bleeder_and_one_cut_into_a_board_is():
    import numpy as np
    boards = np.concatenate([shape.box_tris([-60, -20, z], [60, 20, z + 4]) for z in (0, 50, 100)])
    sides = np.concatenate([shape.box_tris([x, -20, 0], [x + 4, 20, 104]) for x in (-64, 60)])
    tris = np.concatenate([boards, sides])
    shape.register("m/shelf_open.nif", tris.reshape(-1, 3), np.arange(len(tris) * 3).reshape(-1, 3))
    shelf = dict(piece("sh", "Shelf", "furniture", 0, 0, edid="ShelfOpen01"), model="m/shelf_open.nif",
                 lo=[-64, -20, 0], hi=[64, 20, 104])
    on_board = piece("c", "Candle", "clutter", 0, 0, z=54, size=(16, 16, 20), edid="CandleBowl01")
    assert interiors.bleeders([shelf, on_board]) == []
    cut = piece("c", "Candle", "clutter", 0, 0, z=30, size=(40, 30, 40), edid="CandleBowl01")
    assert [b["id"] for b in interiors.bleeders([shelf, cut])] == ["c"]


def test_a_small_thing_rests_on_a_board_sampled_sparser_than_its_plan():
    # a big shelf's cloud thins past its spacing (Jal-Veesa's log shelf: two of its board's points under a 15 by 14
    # chisel): the board under a thing smaller than a few cells is read half a cell past its edge, as the hull is
    from types import SimpleNamespace
    import numpy as np
    g = np.arange(-64, 65, shape.CELL)
    top = np.array([[x, y, 54.0] for x in g for y in g], float)
    foot = np.array([[0, 0, 0.0], [10, 0, 0.0], [0, 10, 0.0]])
    board = SimpleNamespace(P=np.vstack([top, foot]), N=np.array([[0, 0, 1.0]] * (len(top) + 3)), low=lambda: 0.0)
    chisel = SimpleNamespace(lo=np.array([2.0, 2.0, 54.0]), hi=np.array([14.0, 10.0, 57.0]), low=lambda: 54.0)
    assert interiors._support(board, chisel, interiors.BLEED) == 54.0
    big = SimpleNamespace(lo=np.array([2.0, 2.0, 54.0]), hi=np.array([60.0, 60.0, 57.0]), low=lambda: 54.0)
    assert interiors._support(board, big, interiors.BLEED) == 54.0
    above = SimpleNamespace(lo=np.array([2.0, 2.0, 80.0]), hi=np.array([14.0, 10.0, 83.0]), low=lambda: 80.0)
    assert interiors._support(board, above, interiors.BLEED) is None


def test_the_scale_hand_takes_a_rug_and_refuses_an_apple():
    from types import SimpleNamespace
    from tools.places.look import verbs
    rug = piece("r", "Rug", "clutter", 0, 0, edid="RugRound04")
    apple = piece("a", "Apple", "clutter", 50, 0, edid="FoodApple")
    sc = SimpleNamespace(pieces=[rug, apple], bases={"Rug": {"type": "STAT"}, "Apple": {"type": "ALCH"}})
    verbs.scale_allowed(sc, {"id": "r", "pos": [0, 0, 0]}, 4.2)
    try:
        verbs.scale_allowed(sc, {"id": "a", "pos": [50, 0, 0]}, 1.3)
        raise AssertionError("a picked-up thing is never scaled")
    except ValueError as e:
        assert "picked up" in str(e)


def test_a_rooms_eye_view_stands_inside_its_furnished_box():
    import numpy as np
    from types import SimpleNamespace
    from tools.places.look import verbs

    class G:
        T = np.zeros((2, 3))

        @staticmethod
        def centres():
            return np.array([[900.0, 0, 0], [400.0, 20, 0], [100.0, 0, 0]])
    sc = SimpleNamespace(ground=G())
    box = (-500, -500, 500, 500)
    got = verbs.first_step_in(sc, [900, 0], box)   # a landing out in the entry passage
    assert list(got) == [400.0, 20.0]
    assert list(verbs.first_step_in(sc, [0, 0], box)) == [0, 0]   # a landing inside stays


def _scaled(p, s, yaw=0.0):
    x, y, z = p["m"][0][3], p["m"][1][3], p["m"][2][3]
    return dict(p, m=xform.matrix([x, y, z], [0, 0, yaw], s))


def test_scaled_finds_a_picked_up_thing_a_standard_container_and_small_furniture():
    types = {"Apple": "Ingestible", "Barrel": "Container", "Chair": "Furniture", "Sack": "Container", "Basket": "Container"}
    ps = [_scaled(piece("a", "Apple", "clutter", 0, 0, edid="FoodApple"), 1.2),
          _scaled(piece("b", "Barrel", "container", 100, 0, edid="Barrel01"), 1.05),
          _scaled(piece("c", "Chair", "furniture", 200, 0, edid="ChairCommon"), 0.85),
          _scaled(piece("s", "Sack", "container", 300, 0, edid="SackLarge"), 0.8),
          _scaled(piece("k", "Basket", "container", 400, 0, edid="Basket01"), 1.05),
          _scaled(piece("k2", "Basket", "container", 500, 0, edid="Basket01"), 1.3)]
    got = {x["id"] for x in interiors.scaled(ps, types)}
    assert got == {"a", "b", "c", "k2"}


def test_books_twice_on_a_shelf_and_too_many_in_a_home():
    types = {f"B{i}": "Book" for i in range(5)}
    ps = [piece(f"b{i}", f"B{i}", "clutter", 20 * i, 0) for i in range(4)] + [piece("x", "B0", "clutter", 90, 0)]
    rules = [x["rule"] for x in interiors.books(ps, types, "Poles-Upriver's House")]
    assert "two copies of one book in a room" in rules and any("more than" in r for r in rules)
    assert [x["rule"] for x in interiors.books(ps, types, "The Bookseller")] == ["two copies of one book in a room"]


def test_hangings_allow_two_designs_in_a_room():
    two = [piece(f"t{i}", f"Tap{i % 2}", "static", 0, 50 * i, edid=f"Tapestry0{i % 2}") for i in range(4)]
    assert interiors.hangings(two) == []
    three = two + [piece("t9", "Tap9", "static", 0, 500, edid="Tapestry09")]
    assert interiors.hangings(three)[0]["count"] == 3


def test_a_table_half_on_a_rug_straddles_and_one_wholly_on_it_does_not():
    rug = piece("r", "Rug", "clutter", 0, 0, size=(200, 200, 2), edid="RugRound01")
    half = piece("t", "Table", "furniture", 100, 0, z=2, size=(120, 80, 80), edid="TableCommon")
    whole = piece("t", "Table", "furniture", 0, 0, z=2, size=(80, 80, 80), edid="TableCommon")
    assert [x["id"] for x in interiors.straddles([rug, half])] == ["t"]
    assert interiors.straddles([rug, whole]) == []


def test_five_shadow_lights_on_one_spot_are_crowded_and_four_are_not():
    table = {"S": {"radius": 300, "flags": "ShadowOmnidirectional"}, "P": {"radius": 300, "flags": "Dynamic"}}
    four = [piece(f"s{i}", "S", "light", 20 * i, 0) for i in range(4)]
    assert interiors.crowded_lights(four, table) == []
    five = four + [piece("s9", "S", "light", 100, 0)]
    assert {x["shadow"] for x in interiors.crowded_lights(five, table)} == {5}
    seven = [piece(f"p{i}", "P", "light", 10 * i, 0) for i in range(7)]
    assert interiors.crowded_lights(seven, table)[0]["lights"] == 7


def test_a_kit_shell_piece_off_a_right_angle_is_off_grid():
    square = _scaled(piece("w", "Wall", "building", 0, 0, edid="CaveHall01"), 1.0, yaw=math.pi / 2)
    skew = _scaled(piece("v", "Wall", "building", 0, 0, edid="CaveHall01"), 1.0, yaw=math.radians(7))
    assert [x["id"] for x in interiors.off_grid([square, skew])] == ["v"]
