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
