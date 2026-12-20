"""Settle finishes the seat of pieces a hand placed in a room, from their real triangles: drop onto what is truly under,
push the least distance out of a wall or a neighbour, never off the surface or through a wall, and leave frames,
beams, accepted faults and the owner's rows alone."""
import numpy as np
import pytest

from tools.places import settle, shape
from tools.tests.test_places_room_new import _quads, _solid

S, H, T = 256.0, 320.0, 96.0


@pytest.fixture(scope="module", autouse=True)
def meshes():
    walls = []
    for x0 in (-S - T, S):     # two thick side walls along Y
        x1 = x0 + T
        walls += [[(x0, -S, H), (x0, S, H), (x0, S, 0), (x0, -S, 0)], [(x1, -S, 0), (x1, S, 0), (x1, S, H), (x1, -S, H)],
                  [(x0, -S, H), (x1, -S, H), (x1, S, H), (x0, S, H)]]
    floor = [[(-S - T, -S, 0), (S + T, -S, 0), (S + T, S, 0), (-S - T, S, 0)]]
    vault = [[(-S, -S, H), (-S, S, H), (S, S, H), (S, -S, H)]]
    shape.register("test/st_hall.nif", *_quads(floor + walls + vault))
    shape.register("test/st_table.nif", *_solid(60, 40, 75))
    shape.register("test/st_bowl.nif", *_solid(10, 10, 8))
    shape.register("test/st_bed.nif", *_solid(90, 50, 60))
    shape.register("test/st_stool.nif", *_solid(15, 15, 45))
    shape.register("test/st_barrel.nif", *_solid(20, 20, 50))
    shape.register("test/st_beam.nif", *_solid(80, 10, 10))
    shape.register("test/st_net.nif", *_solid(1, 40, 40))


def piece(i, model, kind, x, y, z, half, h, edid=None):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return {"id": i, "model": f"test/st_{model}.nif", "kind": kind, "m": m.tolist(), "lo": [-half[0], -half[1], 0],
            "hi": [half[0], half[1], h], "edid": edid or i}


def hall():
    return piece("hall", "hall", "static", 0, 0, 0, (S + T, S), H, "XanmeerIntHall")


def one(got, i):
    return next(g for g in got if g["id"] == i)


def test_a_table_drops_to_the_floor_and_a_bowl_onto_the_table():
    room = [hall(), piece("table", "table", "furniture", 0, 0, 10, (60, 40), 75),
            piece("bowl", "bowl", "clutter", 0, 0, 110, (10, 10), 8)]
    got = settle.settle(room, ["bowl", "table"])
    t, b = one(got, "table"), one(got, "bowl")
    assert t["on"] == "hall" and t["dz"] == pytest.approx(-10, abs=1.5) and not t["left"]
    assert b["on"] == "table" and b["dz"] == pytest.approx(75 - 110, abs=1.5)
    assert (b["dx"], b["dy"]) == (0, 0)


def test_a_sunk_bowl_comes_up_onto_the_table():
    room = [hall(), piece("table", "table", "furniture", 0, 0, 0, (60, 40), 75),
            piece("bowl", "bowl", "clutter", 20, 0, 70, (10, 10), 8)]
    b = one(settle.settle(room, ["bowl"]), "bowl")
    assert b["on"] == "table" and b["dz"] == pytest.approx(5, abs=1.5)


def test_a_stool_run_into_a_beds_head_leaves_it_and_the_bed_stays():
    room = [hall(), piece("bed", "bed", "furniture", -100, 0, 0, (90, 50), 60),
            piece("stool", "stool", "furniture", -100 + 90 + 15 - 12, 0, 0, (15, 15), 45)]
    got = settle.settle(room, ["bed", "stool"])
    s, b = one(got, "stool"), one(got, "bed")
    assert (b["dx"], b["dy"], b["dz"]) == (0, 0, 0)
    assert not s["left"] and 8 <= np.hypot(s["dx"], s["dy"]) <= 20 and s["dx"] > 0
    assert s["dz"] == 0


def test_a_barrel_18_into_a_wall_comes_out_of_it_into_the_room():
    room = [hall(), piece("barrel", "barrel", "container", S - 20 + 18, 0, 0, (20, 20), 50)]
    b = one(settle.settle(room, ["barrel"]), "barrel")
    assert not b["left"] and b["dx"] < 0 and 14 <= -b["dx"] <= 24, b
    assert "out of hall" in b["did"]


def test_a_framed_beam_and_the_owners_row_are_left_alone():
    room = [hall(), piece("beam", "beam", "static", S - 40, 0, 200, (80, 10), 10, "WoodBeam01"),
            piece("barrel", "barrel", "container", S - 2, 0, 0, (20, 20), 50)]
    got = settle.settle(room, ["beam", "barrel"], held={"barrel": "held by a hand: the owner's save x placed it"})
    assert one(got, "beam")["left"] and "by design" in one(got, "beam")["did"]
    assert one(got, "barrel")["left"] and "owner" in one(got, "barrel")["did"]


def test_a_bowl_on_a_table_edge_is_never_pushed_off_it():
    # the bowl is inside a chest as wide as the table: it can leave it only off the table, so it is left and reported
    room = [hall(), piece("table", "table", "furniture", 0, 0, 0, (60, 40), 75),
            piece("chest", "table", "container", 0, 0, 75, (60, 40), 75),
            piece("bowl", "bowl", "clutter", 0, 0, 75, (10, 10), 8)]
    b = one(settle.settle(room, ["bowl"]), "bowl")
    assert b["left"] and "could not settle" in b["did"] and (b["dx"], b["dy"], b["dz"]) == (0, 0, 0)   # where the hand put it


def test_nothing_under_is_reported():
    room = [piece("bowl", "bowl", "clutter", 0, 0, 75, (10, 10), 8)]
    b = one(settle.settle(room, ["bowl"]), "bowl")
    assert b["left"] and "nothing under" in b["did"]


def test_a_bed_is_never_seated_on_a_bed_nor_a_chair_on_a_table():
    """Only a surface meant to bear a thing holds it up: a bed over a bed and a chair over a table go to the floor."""
    room = [hall(), piece("bedA", "bed", "furniture", 0, 0, 0, (90, 50), 60, "RusticBedBare"),
            piece("bedB", "bed", "furniture", 0, 0, 70, (90, 50), 60, "RusticBedBare"),
            piece("table", "table", "furniture", 150, 0, 0, (60, 40), 75, "TableRound"),
            piece("chair", "stool", "furniture", 150, 0, 80, (15, 15), 45, "ChairWood"),
            piece("cup", "bowl", "clutter", 150, 0, 80, (10, 10), 8, "Cup")]
    got = settle.settle(room, ["bedB", "chair", "cup"])
    assert one(got, "bedB")["on"] == "hall" and one(got, "chair")["on"] == "hall"
    assert one(got, "cup")["on"] == "table"
    assert not settle.bears(room[1], room[2]) and settle.bears(room[3], room[5])


def test_settles_moves_go_into_the_look_session_numbered_after_the_hands_ops():
    """The look reads a session's edits back by their numbers: settle's moves are numbered on from the hand's."""
    from tools.places import interiors
    sess = {"strokes": [[{"op": "ref.move", "id": "x", "n": 1}]], "n_op": 1}
    interiors.add_stroke(sess, [{"op": "ref.move", "id": "a"}, {"op": "ref.move", "id": "b"}])
    assert [o["n"] for s in sess["strokes"] for o in s] == [1, 2, 3] and sess["n_op"] == 3


def test_a_tapestry_on_a_wall_stays_and_an_upright_mat_is_no_wall_thing():
    """A wall thing is told by its base's record (settle.on_wall: a tapestry, its bounds out from its origin on the
    wall's face), never guessed from its shape: the tapestry hung 130 up stays; a mat stood upright is no wall thing
    and drops to the floor; a mat lying flat drops."""
    shape.register("test/st_mat_up.nif", *_solid(2, 40, 60))
    shape.register("test/st_mat_flat.nif", *_solid(40, 40, 2))
    room = [hall(), dict(piece("hung", "mat_up", "static", S - 3, 0, 130, (2, 40), 60, "TapestryArgonian01"),
                         lo=[-4, -40, 0], hi=[0, 40, 60]),
            piece("free", "mat_up", "static", 0, 0, 130, (2, 40), 60, "ALPAFurnRug01"),
            piece("flat", "mat_flat", "static", 0, 150, 20, (40, 40), 2, "ALPAFurnRug01")]
    got = settle.settle(room, ["hung", "free", "flat"])
    assert one(got, "hung")["left"] and "wall" in one(got, "hung")["did"]
    assert not one(got, "free")["left"] and one(got, "free")["dz"] < -100
    assert one(got, "flat")["dz"] == pytest.approx(-20, abs=1.5)


def test_a_barrel_sunk_into_a_bench_stays_on_the_floor_and_one_placed_within_it_goes_on_it():
    """Gideon's Home41 (2026-12-20): a barrel the hand set 23 into a bench was lifted onto the bench. The surface is
    the hand's to choose: unnamed, the barrel stays on the floor and is pushed out of the bench; named (`place
    --within`), it comes up onto it."""
    shape.register("test/st_bench.nif", *_solid(60, 20, 20))
    bench = piece("bench", "bench", "furniture", 0, 0, 0, (60, 20), 20, "UpperBench01")
    floor_one = piece("b1", "barrel", "container", 0, 30, 2, (20, 20), 50, "BarrelFood01")   # 10 into the bench's side
    got = settle.settle([hall(), bench, floor_one], ["b1"])
    b = one(got, "b1")
    assert b["on"] == "hall" and b["dz"] == pytest.approx(-2, abs=1.5) and b["dy"] > 0 and not b["left"]
    named = dict(floor_one, id="b2", y=0, seat={"mode": "free", "carrier": "bench"})
    named["m"] = [list(r) for r in named["m"]]
    named["m"][1][3] = 0.0
    got = settle.settle([hall(), bench, named], ["b2"])
    assert one(got, "b2")["on"] == "bench" and one(got, "b2")["dz"] == pytest.approx(18, abs=1.5)


def test_a_pot_over_its_fire_is_left_and_the_fire_is_no_obstacle_to_it():
    """Matkeepers' pot on its stand over the cooking fire, Raftwright's cauldron over the pitch fire: the fire bears
    the pot, the pot is left as the hand set it, and the fire is never pushed out of its own pot."""
    shape.register("test/st_fire.nif", *_solid(30, 30, 10))
    shape.register("test/st_pot.nif", *_solid(15, 15, 40))
    room = [hall(), piece("fire", "fire", "static", 0, 0, 0, (30, 30), 10, "Campfire01Burning"),
            piece("pot", "pot", "furniture", 0, 0, 4, (15, 15), 40, "CraftingCookingPotSmArgonian")]
    got = settle.settle(room, ["fire", "pot"])
    assert one(got, "pot")["left"] and "cooks over fire" in one(got, "pot")["did"]
    f = one(got, "fire")
    assert (f["dx"], f["dy"]) == (0, 0) and not f["left"]
    assert settle.bears(room[1], room[2])


def test_a_lantern_on_a_table_stands_and_one_on_its_hook_hangs():
    """Matkeepers' candle lantern on the sorting table is seated on it (and the table is never pushed out from under
    it); the same lantern with no surface under its foot hangs and is left."""
    shape.register("test/st_lantern.nif", *_solid(6, 6, 20))
    room = [hall(), piece("table", "table", "furniture", 0, 0, 0, (60, 40), 75, "ALPAFurnTable03"),
            piece("lamp", "lantern", "clutter", 0, 0, 80, (6, 6), 20, "CandleLanternwithCandle01"),
            piece("hook", "lantern", "clutter", 150, 0, 200, (6, 6), 20, "CandleLanternwithCandle01")]
    got = settle.settle(room, ["table", "lamp", "hook"])
    assert one(got, "lamp")["on"] == "table" and one(got, "lamp")["dz"] == pytest.approx(-5, abs=1.5)
    assert one(got, "hook")["left"] and "hangs" in one(got, "hook")["did"]
    assert (one(got, "table")["dx"], one(got, "table")["dy"]) == (0, 0)


def test_a_stroke_the_look_cannot_read_is_never_written():
    from tools.places import interiors
    assert "numbered" in interiors.unreadable("helstrom", [[{"op": "ref.move", "id": "x"}]])


def test_feathers_in_a_basket_rest_in_it_and_a_feather_bundle_lying_down_is_no_hanging():
    """The Feather Exchange: feathers laid in an open basket stay in it (a basket bears small things inside it), and
    a flat bundle of tern feathers lying level is a thing on a surface, not a wall hanging, even beside a wall."""
    b = 30.0
    floor_ = [[(-b, -b, 2), (b, -b, 2), (b, b, 2), (-b, b, 2)]]
    sides = [[(-b, -b, 0), (b, -b, 0), (b, -b, 30), (-b, -b, 30)], [(b, b, 0), (-b, b, 0), (-b, b, 30), (b, b, 30)],
             [(b, -b, 0), (b, b, 0), (b, b, 30), (b, -b, 30)], [(-b, b, 0), (-b, -b, 0), (-b, -b, 30), (-b, b, 30)]]
    shape.register("test/st_basket.nif", *_quads(floor_ + sides))
    shape.register("test/st_feathers.nif", *_solid(12, 6, 1))
    room = [hall(), piece("basket", "basket", "container", 0, 0, 0, (b, b), 30, "ALPAClutterBasket01"),
            piece("in", "feathers", "clutter", 0, 0, 8, (12, 6), 1, "DLC2TernFeathers"),
            piece("lying", "feathers", "clutter", S - 14, 100, 20, (12, 6), 1, "DLC2TernFeathers")]
    got = settle.settle(room, ["in", "lying"])
    assert one(got, "in")["on"] == "basket" and one(got, "in")["dz"] == pytest.approx(-6, abs=1.5)
    assert not one(got, "lying")["left"] and one(got, "lying")["dz"] == pytest.approx(-20, abs=1.5)


def test_a_settled_lamp_takes_its_light_along():
    from types import SimpleNamespace
    lamp = {"id": "p.LOOK001PLACE", "kind": "clutter", "pos": [10.0, 0.0, 80.0], "rot": [0, 0, 0]}
    lit = {"id": "p.LOOK001PLACEL", "kind": "light", "pos": [31.0, -7.0, 100.0], "rot": [0, 0, 0]}
    sc = SimpleNamespace(refs={r["id"]: r for r in (lamp, lit)}, space="Hut")
    got = [{"id": lamp["id"], "dx": -44.0, "dy": 0.0, "dz": 7.0, "left": False}]
    moved = {o["id"]: o["after"]["pos"] for o in settle.ops(sc, got)}
    assert moved == {lamp["id"]: [-34.0, 0.0, 87.0], lit["id"]: [-13.0, -7.0, 107.0]}


def test_what_rests_on_a_shelf_is_its_rider_never_an_obstacle_to_it():
    # a shelf pushed 10 units into the side wall with a bowl set 5 into its top board: the bowl rides, never blocks
    room = [hall(), piece("shelf", "table", "furniture", S - 50, 0, 0, (60, 40), 75, "RusticShelf"),
            piece("bowl", "bowl", "clutter", S - 50, 0, 70, (10, 10), 8), piece("stool", "stool", "furniture", S - 50, 60, 0, (15, 15), 45)]
    assert settle.riders(room[1], room) == {"bowl"}
    s = one(settle.settle(room, ["shelf"]), "shelf")
    assert not s["left"] and (s["dx"] ** 2 + s["dy"] ** 2) ** 0.5 <= 16, s   # out of the wall's 10, not 32 out of its bowl


def _fake_scene(pieces, rows):
    class Sc:
        space = "room"
    sc = Sc()
    sc.pieces, sc.refs = pieces, {r["id"]: r for r in rows}
    byid = {p["id"]: p for p in pieces}

    def piece_of(r):
        p = dict(byid.get(r["id"]) or byid[r["base"]], id=r["id"])
        m = np.eye(4)
        m[:3, 3] = r["pos"]
        return dict(p, m=m.tolist())
    sc.piece = piece_of
    return sc


def test_a_hand_stroke_seats_what_it_moves_and_refuses_what_it_cannot():
    from tools.places.look import verbs
    room = [hall(), piece("table", "table", "furniture", 0, 0, 0, (60, 40), 75),
            piece("bowl", "bowl", "clutter", 0, 0, 60, (10, 10), 8)]   # sunk 15 into the table top
    rows = [{"id": "bowl", "base": "bowl", "kind": "clutter", "pos": [0, 0, 60], "rot": [0, 0, 0]}]
    sc = _fake_scene(room, rows)
    ops = [{"op": "ref.move", "id": "bowl", "before": {"pos": [0, 0, 60]}, "after": {"pos": [0, 0, 60], "rot": [0, 0, 0]}}]
    got = verbs.seat_and_clear(sc, ops)
    assert got[0]["after"]["pos"][2] == pytest.approx(75, abs=1.5) and "raised" in got[0]["_seated"]
    # a bowl set where nothing is under it within reach is refused, never written as typed
    ops = [{"op": "ref.add", "ref": {"id": "b2", "base": "bowl", "kind": "clutter", "pos": [S + T + 400, 0, 0], "rot": [0, 0, 0]}}]
    with pytest.raises(ValueError, match="not written"):
        verbs.seat_and_clear(sc, ops)


def test_a_net_hung_on_the_wall_over_a_bed_belongs_to_the_wall_never_rides_the_bed():
    from tools.places.look import verbs
    room = [hall(), piece("bed", "bed", "furniture", S - 91, 0, 0, (90, 50), 60),
            piece("net", "net", "clutter", S - 1, 0, 55, (1, 40), 40), piece("bowl", "bowl", "clutter", S - 91, 0, 60, (10, 10), 8)]
    rows = [{"id": p["id"], "base": p["id"], "pos": p["m"][0][3:] and [p["m"][0][3], p["m"][1][3], p["m"][2][3]]} for p in room]
    sc = _fake_scene(room, rows)
    bed = sc.refs["bed"]
    assert verbs.hung_elsewhere(sc, sc.refs["net"], [bed])
    assert not verbs.hung_elsewhere(sc, sc.refs["bowl"], [bed])


def _lifted(hx, hy, h, z):
    V, T = _solid(hx, hy, h)
    return V + [0, 0, z], T


def test_a_cloth_under_a_trees_canopy_is_judged_by_the_trees_collision_never_its_leaves():
    """Jal-Veesa's banner, 455 from a jungle tree, read 914 deep in the leaf cards over it; the tree's collision (its
    trunk here) is all the game makes solid, and the cloth cuts none of it. A cloth through the trunk still cuts."""
    tv, tt = _solid(20, 20, 400)
    cv, ct = _quads([[(-400, -400, 380), (400, -400, 380), (400, 400, 380), (-400, 400, 380)],
                     [(-400, -400, 30), (400, -400, 30), (400, 400, 30), (-400, 400, 30)]])
    shape.register("test/st_tree.nif", np.vstack([tv, cv]), np.vstack([tt, ct + len(tv)]))
    shape.register("solid/test/st_tree.nif", tv, tt)
    tree = piece("tree", "tree", "tree", 0, 0, 0, (400, 400), 400)
    cloth = piece("cloth", "net", "clutter", 250, 0, 150, (1, 40), 40)
    assert settle.cut(cloth, [tree]) == (0.0, None)
    through = piece("cloth2", "net", "clutter", 0, 0, 150, (1, 40), 40)
    assert settle.cut(through, [tree])[1] == "tree"


def test_a_partition_through_a_beds_hollow_frame_cuts_the_bed():
    """Gideon's BathInn bed was seated across a timber partition: the wall ran through the air under its mattress, so
    the solid test never saw it. A standing face of the shell inside the bed's plan, under its top, cuts it."""
    shape.register("test/st_frame.nif", *_lifted(90, 50, 15, 45))
    shape.register("test/st_part.nif", *_solid(4, 300, H))
    part = piece("part", "part", "static", 0, 0, 0, (4, 300), H, "XanmeerIntHall")
    bed = piece("bed", "frame", "furniture", 0, 0, 0, (90, 50), 60)
    d, by = settle.cut(bed, [hall(), part])
    assert by == "part" and d > 30
    beside = piece("bed", "frame", "furniture", 100, 0, 0, (90, 50), 60)
    assert settle.cut(beside, [hall(), part])[0] <= settle.CLEAR


def test_a_loose_takeable_thing_is_seated_never_left_as_part_of_the_room():
    """A placed ingredient or misc item (kind from its record type) is settled like clutter: never 'let in by design'."""
    for kind in ("ingredient", "misc"):
        p = {"id": "x", "kind": kind, "edid": "SwampFungalPod01", "model": "test/st_bowl.nif", "m": np.eye(4).tolist()}
        assert settle.fixed_why(p) is None


def test_a_scenes_ground_object_serves_the_outdoor_cut_as_its_height():
    """The outdoor finder passed the scene's Ground (not a function) and every placing near a neighbour failed
    'Ground object is not callable' (Giovesse's torchbug jars on their poles). Either form gives one answer."""
    shape.register("test/st_post.nif", *_solid(10, 10, 300))
    post = piece("post", "post", "static", 0, 0, 0, (10, 10), 300)
    jar = piece("jar", "post", "clutter", 5, 0, 100, (10, 10), 300)

    class Ground:
        def height(self, x, y):
            return 0.0
    assert settle.cut(jar, [post], Ground()) == settle.cut(jar, [post], lambda x, y: 0.0)
