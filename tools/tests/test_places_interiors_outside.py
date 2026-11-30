"""The interiors check sees a thing laid outside the room's walls (in the void past its shell), which a room with no
floor of its own and the flat-floor fallback could not."""
from tools.places import interiors


def _piece(pid, kind, edid, x, y, lo=(-50, -50, 0), hi=(50, 50, 10)):
    return {"id": pid, "kind": kind, "edid": edid, "lo": list(lo), "hi": list(hi),
            "m": [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, 0], [0, 0, 0, 1]]}


def test_a_mat_past_the_walls_is_outside():
    shell = [_piece("w1", "static", "HutWallStraight", 0, 0, (-500, -20, 0), (500, 20, 300)),
             _piece("w2", "static", "HutWallStraight", 0, 800, (-500, -20, 0), (500, 20, 300)),
             _piece("f", "static", "HutFloor01", 0, 400, (-500, -400, -10), (500, 400, 0))]
    inside = _piece("p.LOOK1PLACE", "furniture", "BedrollMat", 100, 400)
    past = _piece("p.LOOK2PLACE", "furniture", "BedrollMat", 900, 400)
    got = interiors.outside(shell + [inside, past])
    assert [x["id"] for x in got] == ["p.LOOK2PLACE"]
    assert interiors.outside(shell + [inside, past], mine={"p.LOOK1PLACE"}) == []


def test_a_kit_halls_pieces_are_its_shell():
    # a room grown from a kit: its corridor and stair pieces hold the room as its walls do; a light down the hall is in
    room = [_piece("w", "building", "XanmeerIntWall01A", 0, 0, (-500, -20, 0), (500, 20, 300)),
            _piece("f", "building", "XanmeerIntRoomFloor01", 0, 400, (-500, -400, -10), (500, 400, 0)),
            _piece("h", "building", "XanmeerIntHall2way01", 0, 1100, (-128, -300, 0), (128, 300, 300)),
            _piece("s", "building", "XanmeerIntHallStairs01", 0, 1600, (-128, -200, -200), (128, 200, 100))]
    light = _piece("p.LOOK9PLACE", "light", "XanmeerLightGold", 0, 1500)
    assert interiors.outside(room + [light]) == []


def test_a_room_with_no_shell_is_not_judged():
    assert interiors.outside([_piece("m", "furniture", "Bed", 0, 0)]) == []
