"""The clearance stage keeps a place's open spaces open: a world plant rooted inside a square is cleared."""
from tools.places.draft import clear


def test_a_plant_in_a_square_is_cleared_and_one_outside_is_kept():
    kind = sorted(clear.CLEARED_KINDS)[0]
    world = [{"id": "w.in", "kind": kind, "base": "x:1", "pos": [100.0, 0.0, 5.0]},
             {"id": "w.out", "kind": kind, "base": "x:1", "pos": [900.0, 0.0, 5.0]},
             {"id": "w.done", "kind": kind, "base": "x:1", "pos": [0.0, 50.0, 5.0]}]
    rows = clear.squares(world, [{"name": "The Square", "at": [0, 0], "r": 500}], {"w.done"})
    assert [r["ref"] for r in rows] == ["w.in"]
    assert rows[0]["why"] == "square" and "square" in clear.STAGE_WHYS
