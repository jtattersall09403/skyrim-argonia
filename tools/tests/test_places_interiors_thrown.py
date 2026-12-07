"""The interiors check sees a picked-up thing sunk into a table's collision, which the game throws to the floor at cell
load (the Stew Pot's ladle, 5.9 units into the table top), and judges it at the size the game simulates it."""
from tools.places import interiors


def _box_tris(lo, hi):
    import numpy as np
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    top = [[[x0, y0, z1], [x1, y0, z1], [x1, y1, z1]], [[x0, y0, z1], [x1, y1, z1], [x0, y1, z1]]]
    bot = [[[x0, y0, z0], [x1, y1, z0], [x1, y0, z0]], [[x0, y0, z0], [x0, y1, z0], [x1, y1, z0]]]
    return np.asarray(top + bot, float)


MODELS = {"table.nif": _box_tris((-40, -40, 0), (40, 40, 70)), "cup.nif": _box_tris((-3, -3, 0), (3, 3, 8))}
TYPES = {"t": "Static", "c": "MiscItem"}


def _piece(pid, base, model, kind, z, s=1.0):
    return {"id": pid, "base": base, "model": model, "kind": kind, "edid": model,
            "m": [[s, 0, 0, 0], [0, s, 0, 0], [0, 0, s, z], [0, 0, 0, 1]]}


def _check(cup):
    return interiors.thrown([_piece("table", "t", "table.nif", "static", 0), cup], TYPES, coll=MODELS.get)


def test_a_cup_sunk_into_the_table_top_is_thrown():
    got = _check(_piece("cup", "c", "cup.nif", "clutter", 64))
    assert [(x["id"], x["into"], x["depth"]) for x in got] == [("cup", "table", 6.0)]


def test_a_cup_resting_on_the_table_top_stays():
    assert _check(_piece("cup", "c", "cup.nif", "clutter", 69)) == []


def test_a_scaled_cup_is_judged_at_its_game_size():
    # drawn at 0.5 its foot is at the top; the game holds it at full size, its centre where the ref puts it
    assert _check(_piece("cup", "c", "cup.nif", "clutter", 70, s=0.5)) == []
    got = _check(_piece("cup", "c", "cup.nif", "clutter", 65, s=0.5))
    assert got and got[0]["depth"] == 5.0
