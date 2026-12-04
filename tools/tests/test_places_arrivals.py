"""One stepping through a door faces away from it: out of a house down its lane, into a room with the door behind."""
import json
import math

from tools.places.draft import arrivals


def _place(tmp_path, out_heading: float, in_heading: float):
    """A house door at the origin of the yard whose arrival lands 120 north of it; the room's door at the origin of
    the room, its arrival 100 east of it."""
    pdir = tmp_path / "p"
    for sp in ("exterior", "room"):
        (pdir / "spaces" / sp).mkdir(parents=True)
    house = {"id": "p.HOUSE", "kind": "door", "pos": [0, 0, 0], "rot": [0, 0, 0],
             "door": {"to_space": "room", "to_ref": "p.INNER", "to_pos": [100, 0, 0], "to_rot": [0, 0, in_heading]}}
    inner = {"id": "p.INNER", "kind": "door", "pos": [0, 0, 0], "rot": [0, 0, 0],
             "door": {"to_space": "exterior", "to_ref": "p.HOUSE", "to_pos": [0, 120, 0], "to_rot": [0, 0, out_heading]}}
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(house) + "\n")
    (pdir / "spaces" / "room" / "refs.jsonl").write_text(json.dumps(inner) + "\n")
    return pdir


def test_an_arrival_facing_away_from_its_door_passes(tmp_path):
    # north (0) is out of the house; east (pi/2) is into the room
    assert arrivals.faults(arrivals.rows_of(_place(tmp_path, 0.3, math.pi / 2))) == []


def test_an_arrival_facing_back_at_its_door_fails(tmp_path):
    bad = arrivals.faults(arrivals.rows_of(_place(tmp_path, math.pi, 3 * math.pi / 2)))
    assert len(bad) == 2
    assert any("p.INNER" in b and "out of exterior" in b and "180 degrees" in b for b in bad)
    assert any("p.HOUSE" in b and "into room" in b for b in bad)


def test_an_arrival_on_its_door_has_no_way_out_to_measure():
    assert arrivals.off([0, 0, 0], [5, 5, 0], math.pi) is None
    assert round(arrivals.off([0, 0, 0], [0, 100, 0], math.pi / 2)) == 90
