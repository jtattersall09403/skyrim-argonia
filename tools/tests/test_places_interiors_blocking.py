"""The room check's `blocking` rule: furniture at a stair's head or foot, a doorway or an arrival, and a bed standing
free of every wall, read from triangles."""
import numpy as np

from tools.places import interiors


def box(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return np.array([[c[i] for i in t] for t in f])


def piece(pid, kind, edid, x=0, y=0, z=0):
    return {"id": pid, "kind": kind, "edid": edid, "model": pid, "base": pid,
            "m": [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]}


def tris_of(shapes):
    def f(p):
        t = shapes[p["id"]]
        m = np.asarray(p["m"], float)
        return t + m[:3, 3]
    return f


def stair():
    # a flight rising along +y from z 0 to 100: steps as a wedge of boxes
    t = np.concatenate([box((-60, i * 20, 0), (60, i * 20 + 20, 10 * (i + 1))) for i in range(10)])
    return t


def room(bed_xy, bed_z=0):
    shapes = {"stair": stair(), "bed": box((-45, -100, 0), (45, 100, 50)),
              "wall": box((-300, 400, 0), (300, 420, 300))}
    ps = [piece("stair", "building", "StoneStairs01"), piece("bed", "furniture", "BedDouble", *bed_xy, bed_z),
          piece("wall", "static", "RoomWall01")]
    return ps, shapes


def run(ps, shapes, **kw):
    return interiors.blocking(ps, tris=tris_of(shapes), **kw)


def test_a_bed_at_a_stair_head_fails():
    ps, sh = room((0, 280), 100)      # the head landing at y 200, z 100; the bed's foot end lies 80 past it... bed spans 180..380
    got = [x for x in run(ps, sh) if x["rule"] == "way"]
    assert got and got[0]["id"] == "bed" and "head of stair" in got[0]["blocks"]


def test_the_bed_two_metres_away_passes():
    ps, sh = room((0, 700))
    ps[2] = piece("wall", "static", "RoomWall01", 0, 400)    # a wall beside it for the second rule
    sh["wall"] = box((-300, 0, 0), (300, 20, 300))
    ps[1]["m"][1][3] = 120
    sh["bed"] = box((-45, -100, 0), (45, 100, 50))
    # the stair's head is 300 units from the bed's nearest face, the wall lies against its far end
    ps[0]["m"][1][3] = -700
    got = run(ps, sh)
    assert [x for x in got if x["rule"] == "way"] == []


def test_a_bed_standing_free_fails_and_one_by_a_wall_passes():
    ps, sh = room((0, 0))
    sh["wall"] = box((-300, 400, 0), (300, 420, 300))
    ps[0]["m"][1][3] = -2000
    free = [x for x in run(ps, sh) if x["rule"] == "free"]
    assert free and free[0]["id"] == "bed"
    ps[1]["m"][1][3] = 400 - 100 - 10      # its head end 10 units from the wall
    assert [x for x in run(ps, sh) if x["rule"] == "free"] == []


def test_a_door_and_an_arrival_are_ways():
    shapes = {"bed": box((-45, -100, 0), (45, 100, 50)), "wall": box((-300, -600, 0), (300, -580, 300)),
              "door": box((-50, -5, 0), (50, 5, 200))}
    ps = [piece("bed", "furniture", "BedDouble", 0, 0), piece("wall", "static", "RoomWall01"),
          piece("door", "door", "LoadDoor", 0, 130)]
    ps[2]["door"] = {"to_space": "exterior"}
    got = run(ps, shapes, arrivals=[([0, -150, 0], "x")])
    blocks = {x["blocks"] for x in got if x["rule"] == "way"}
    assert any("doorway" in b for b in blocks) or any("arrival" in b for b in blocks)


def test_a_bed_standing_at_the_head_level_blocks_it():
    # the bed's base a few units under the head tread (z 100): it stands on the same loft
    ps, sh = room((0, 280), 94)
    got = [x for x in run(ps, sh) if x["rule"] == "way"]
    assert got and "head of stair" in got[0]["blocks"] and got[0]["dist"] <= 40
    ps, sh = room((0, 280), -300)      # a floor below the loft is no block
    assert [x for x in run(ps, sh) if x["rule"] == "way"] == []


def test_a_bed_on_the_floor_above_a_stairs_head_is_in_nobodys_way():
    from tools.places.placing import space
    ps, shapes = room((0, 210), 100)
    assert any(h["id"] == "bed" and h["rule"] == "way" for h in interiors.blocking(ps, tris=tris_of(shapes)))
    ps, shapes = room((0, 210), 100 + 231 - 58)          # a storey of 3.3 m, and a banister that lifts what is read as the stair's head by 0.83
    assert not [h for h in interiors.blocking(ps, tris=tris_of(shapes)) if h["rule"] == "way"]
    assert abs(space.WAY_TALL * 70 - interiors.WAY_TALL) < 1e-6


def test_no_straight_way_is_kept_to_a_kit_rooms_hearth_nor_to_one_on_another_floor():
    door = piece("door", "door", "Leaf", 0, 0, 0)

    def ways_to(*hearth):
        return [w for w in interiors.ways([door], hearths=[hearth], tris=lambda p: None) if w[0].startswith("the way from")]
    assert ways_to([300, 0, 0], "hearth A") and not ways_to([300, 0, 0], interiors.KIT_HEARTH) and not ways_to([300, 0, -240], "hearth A")


def test_a_room_a_kit_built_has_its_ways_walked_and_no_straight_line_kept_from_a_door_to_a_stair():
    got = {k: [w[0] for w in interiors.ways([piece("door", "door", "Leaf", 0, 0, 0)], hearths=[([300, 0, 0], "hearth A")], tris=lambda p: None, walked=k)] for k in (False, True)}
    gone = [w for w in got[False] if w not in got[True]]
    assert len(gone) == 1 and "hearth A" in gone[0] and "doorway" in gone[0], gone
    assert any(w.startswith("the doorway") for w in got[True])
    kit = type("Room", (), dict(place_id="thorn", space="ResinShop"))
    assert interiors.kit_walked(kit) and not interiors.kit_walked(type("Room", (), dict(place_id="thorn", space="nowhere")))


def test_a_desk_clear_of_a_walls_skirting_by_its_triangles_is_no_cut_and_one_through_it_is():
    from tools.places import shape
    wall = np.concatenate([box((-120, 0, 0), (120, 36, 240)), box((-120, 36, 0), (120, 42, 13))])
    for name, t in (("t_wall", wall), ("t_desk", box((-45, 0, 0), (45, 60, 63)))):
        shape.register(name, t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))

    def cut(y):
        ps = [{**piece("t_desk", "furniture", "Desk", 0, y), "lo": [-45, y, 0], "hi": [45, y + 60, 63]},
              {**piece("t_wall", "static", "KitWall"), "lo": [-120, 0, 0], "hi": [120, 42, 240]}]
        return interiors.bleeders(ps)
    assert not cut(44.0) and cut(24.0)


def test_a_walls_board_let_into_its_post_is_no_cut_and_a_shelf_or_a_bed_in_it_is(monkeypatch):
    """Helstrom's boarded rooms, 2026-12-25: 2,679 findings were a board, a post and a rail of one wall built through one another."""
    from tools.places import shape
    t = box((-20, -20, 0), (20, 20, 40))
    shape.register("t_cube", t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))

    def cut(kind, edid):
        ps = [{**piece("t_cube", k, e, x), "id": n, "lo": [x - 20, -20, 0], "hi": [x + 20, 20, 40]}
              for n, k, e, x in (("a", "static", "PlatformPillar01", 0), ("b", kind, edid, 15))]
        return bool(interiors.bleeders(ps))
    assert not cut("static", "PlankWall03B") and not cut("building", "PlankWall03B") and not cut("static", "Woodbeam01")
    assert cut("static", "WallShelf01") and cut("furniture", "PlankBed") and cut("static", "Barrel01")
    wide = box((-300, -20, 0), (300, 20, 240))                               # a wall wide in plan is measured as the shell
    shape.register("t_wide", wide.reshape(-1, 3), np.arange(len(wide) * 3).reshape(-1, 3))
    wall = {**piece("t_wide", "building", "PlankWall03B"), "id": "w", "lo": [-300, -20, 0], "hi": [300, 20, 240]}
    monkeypatch.setattr(interiors, "shell_cut_depth", lambda *a: 30.0)
    post = lambda k, e: {**piece("t_cube", k, e, 0), "id": "a", "lo": [-20, -20, 0], "hi": [20, 20, 40]}   # noqa: E731
    assert not interiors.bleeders([wall, post("static", "PlatformPillar01")]) and interiors.bleeders([wall, post("furniture", "Bed01")])


def test_a_caller_that_asks_of_its_own_things_is_not_answered_for_others():
    from tools.places import shape
    t = box((-20, -20, 0), (20, 20, 40))
    shape.register("t_cube", t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
    ps = [{**piece("t_cube", "clutter", "Cube", x), "id": n, "lo": [x - 20, -20, 0], "hi": [x + 20, 20, 40]} for n, x in (("a", 0), ("b", 15), ("c", 500), ("d", 515))]
    pairs = lambda got: {frozenset((b["id"], b["into"])) for b in got}   # noqa: E731
    assert pairs(interiors.bleeders(ps)) == {frozenset("ab"), frozenset("cd")} and pairs(interiors.bleeders(ps, of={"d"})) == {frozenset("cd")}


def test_a_kits_leaf_modelled_from_its_hinge_has_its_doorway_at_its_middle():
    """Tsonac's leaves run from x 0: the doorway stood a pace beside the door and refused what stood clear of it (2026-12-24)."""
    import numpy as np

    from tools.places import interiors as I
    m = np.eye(4)
    m[:3, 3] = [100, 0, 0]
    leaf = np.array([[[100, 0, 0], [184, 0, 0], [184, 0, 160]]], float)
    door = {"id": "d", "kind": "door", "m": m, "model": "Argonia/Tsonac/Leaf.nif"}
    assert list(I.door_mid(door, leaf)) == [142, 0]
    assert list(I.door_mid({**door, "model": "architecture/door01.nif"}, leaf)) == [100, 0]


def test_a_pot_hung_over_its_hearth_does_not_block_the_hearths_mouth():
    from tools.places import shape
    t = box((-20, -20, 0), (20, 20, 60))
    shape.register("t_block", t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
    hearth = {**piece("t_block", "static", "CityHearth"), "id": "h"}

    def said(edid):
        pot = {**piece("t_block", "furniture", edid), "id": "p"}
        return [b["blocks"] for b in interiors.blocking([hearth, pot], (), {"p"}, hearths=[([0, 0, 0], "hearth h")])]
    assert not said("CraftingCookingPotSm") and said("Desk") == ["the mouth of hearth h"]

    def built_in(edid):        # a hearth built into the kit's shell is no piece of its own
        pot = {**piece("t_block", "furniture", edid), "id": "p"}
        return [b["blocks"] for b in interiors.blocking([pot], (), {"p"}, hearths=[([0, 0, 0], interiors.KIT_HEARTH)])]
    assert not built_in("CraftingCookingPotSm") and built_in("Desk") == [f"the mouth of {interiors.KIT_HEARTH}"]


def test_a_bed_swapped_where_the_sources_own_stood_needs_no_wall():
    """Helstrom's safe house (2026-12-25): six mats swapped for the maker's beds were owed a wall the maker never gave them."""
    ps, sh = room((0, 900))
    assert [x["rule"] for x in run(ps, sh)] == ["free"]
    ps[1]["swapped_from"] = "Skyrim.esm:030091"
    assert run(ps, sh) == []
