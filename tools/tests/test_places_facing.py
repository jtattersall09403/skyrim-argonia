"""A board set upright against a room's wall is its facing, not an overlap: thin, its face within 8 units of the
shell's wall and parallel over at least 80% of it, crossing no doorway. Two facings on one wall plane are no overlap
either. A board through a doorway, or standing off the wall, stays a finding."""
import math

import pytest

from tools.places import facing, outline_overlap as OO, shape
from tools.tests.test_places_room_new import _quads, _solid

R = 400.0   # the room: walls at x = +-R, y = +-R, 300 high


@pytest.fixture(scope="module", autouse=True)
def meshes():
    walls = [[(R, -R, 0), (R, R, 0), (R, R, 300), (R, -R, 300)], [(-R, R, 0), (-R, -R, 0), (-R, -R, 300), (-R, R, 300)],
             [(R, R, 0), (-R, R, 0), (-R, R, 300), (R, R, 300)], [(-R, -R, 0), (R, -R, 0), (R, -R, 300), (-R, -R, 300)],
             [(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)]]
    shape.register("test/fc_room.nif", *_quads(walls))
    shape.register("test/fc_board.nif", *_solid(125, 130, 8))      # a plank wall lying flat in its own frame
    shape.register("test/fc_door.nif", *_solid(10, 50, 220))


def row(i, model, kind, pos, rot, bounds, edid):
    return {"id": i, "model": f"test/fc_{model}.nif", "kind": kind, "space": "room", "pos": list(pos), "rot": list(rot),
            "scale": 1.0, "bounds": bounds, "edid": edid}


def room_row():
    return row("room", "room", "building", (0, 0, 0), (0, 0, 0), [-R, -R, 0, R, R, 300], "MurkmireHouse01intYellow")


def board(i, x, y=0.0, z=140.0):
    # stood up against the wall at x: its flat face turned to face along x (rot about y by 90 degrees)
    return row(i, "board", "static", (x, y, z), (0, math.pi / 2, 0), [-125, -130, 0, 125, 130, 16], "MurkmirePlankWall01")


def test_a_board_against_the_wall_is_a_facing_and_no_overlap_with_the_shell():
    rows = [room_row(), board("b1", R - 2)]
    faced, shells = facing.room(rows)
    assert "b1" in faced and "room" in shells
    assert facing.exempt("b1", "room", faced, shells)


def test_two_facings_edge_to_edge_on_one_wall_are_no_overlap():
    rows = [room_row(), board("b1", R - 2, -120), board("b2", R - 2, 120)]
    faced, shells = facing.room(rows)
    assert {"b1", "b2"} <= set(faced) and facing.exempt("b1", "b2", faced, shells)


def test_a_board_through_a_doorway_or_off_the_wall_stays_a_finding():
    door = row("door", "door", "door", (R - 5, 0, 0), (0, 0, 0), [-10, -50, 0, 10, 50, 220], "Door")
    rows = [room_row(), board("b1", R - 2), door, board("b2", R - 60, 0)]
    faced, shells = facing.room(rows)
    assert "b1" not in faced                 # it crosses the door's opening
    assert "b2" not in faced                 # it stands 50 off the wall: a partition, not a facing
    assert not facing.exempt("b1", "room", faced, shells)


def test_the_outline_rule_drops_facings_and_keeps_the_board_in_the_doorway():
    door = row("door", "door", "door", (-R + 5, 0, 0), (0, 0, 0), [-10, -50, 0, 10, 50, 220], "Door")
    rows = [room_row(), board("face", R - 2), board("indoor", -R + 10), door]
    found = OO.pairs(rows, lambda r: r.get("model"))
    ids = {frozenset((a["id"], b["id"])) for a, b, _ in found}
    assert frozenset(("face", "room")) not in ids
    assert frozenset(("indoor", "room")) in ids


def test_the_real_plank_wall_against_a_wall_is_a_facing():
    """Helstrom's MurkmirePlankWall01 (King of the Murkmire 0158D7), as the Balm House sets it on its walls."""
    m = "argonia/stockades/stockadescaffoldtop0sided01.nif"
    if not shape.model(m).mesh:
        pytest.skip("the converted model is not on this machine")
    r = {"id": "plank", "model": m, "kind": "static", "space": "room", "pos": [R - 2, 0, 140],
         "rot": [0, math.pi / 2, 0], "scale": 1.0, "bounds": [-125, -131, -15, 123, 131, 4], "edid": "MurkmirePlankWall01"}
    faced, shells = facing.room([room_row(), r])
    assert "plank" in faced and facing.exempt("plank", "room", faced, shells)


def test_a_shut_leaf_on_a_wall_is_no_doorway_a_facing_crosses():
    """Helstrom's Stew Pot: the maker's leaf set shut in an empty doorway frame on the wall the facing covers."""
    door = row("door", "door", "door", (-R + 5, 0, 0), (0, 0, 0), [-10, -50, 0, 10, 50, 220], "Door")
    shut = dict(door, lock={"level": "RequiresKey", "key": None, "flags": "0"})
    rows = [room_row(), board("indoor", -R + 10), shut]
    ids = {frozenset((a["id"], b["id"])) for a, b, _ in OO.pairs(rows, lambda r: r.get("model"))}
    assert frozenset(("indoor", "room")) not in ids
    led = dict(shut, door={"to_space": "exterior"})
    ids = {frozenset((a["id"], b["id"])) for a, b, _ in OO.pairs([room_row(), board("indoor", -R + 10), led], lambda r: r.get("model"))}
    assert frozenset(("indoor", "room")) in ids
