"""A load door's arrival: one using a door lands where that door's own way out (`to_pos`, `to_rot`) says, turned as it
says: the one value every check judges. The outside door's `arrival` (where its walk starts) is written from that way
out by `arrivals sync`, and the build reads it only for a door with no way out of its own."""
import math

from tools.places import build
from tools.places.draft import arrivals


def _pair(arrival, way=([-30.0, 70.0, 870.6], [0.0, 0.0, 5.9])):
    out = {"id": "p.out", "fk": "P:000001", "space": "exterior", "pos": [0.0, 0.0, 655.0], "rot": [0.0, 0.0, 0.0],
           "door": {"to_space": "Hut", "to_ref": "p.in", "to_pos": [10.0, 0.0, 0.0], "to_rot": [0.0, 0.0, 0.0],
                    **({"arrival": arrival} if arrival else {})}}
    door = {"to_space": "exterior", "to_ref": "p.out"}
    if way:
        door.update(to_pos=way[0], to_rot=way[1])
    inn = {"id": "p.in", "fk": "P:000002", "space": "Hut", "pos": [10.0, 0.0, 0.0], "rot": [0.0, 0.0, 0.0], "door": door}
    build.pair_doors({"refs": [out, inn], "by_id": {"p.out": out, "p.in": inn}})
    return out, inn


def test_the_game_lands_one_at_the_rooms_way_out_turned_as_it_says():
    _, inn = _pair([100.0, 0.0, 655.0])        # a stale arrival on the outside door changes nothing
    assert inn["teleport"]["pos"] == [-30.0, 70.0, 870.6]
    assert inn["teleport"]["rot"] == [0.0, 0.0, 5.9]


def test_with_no_way_out_of_its_own_the_outside_doors_arrival_stands_facing_away():
    _, inn = _pair([100.0, 0.0, 655.0], way=None)
    assert inn["teleport"]["pos"] == [100.0, 0.0, 655.0]
    assert inn["teleport"]["rot"] == [0.0, 0.0, round(math.pi / 2, 5)]


def test_an_outside_doors_arrival_that_is_not_its_room_doors_way_out_fails_until_synced():
    rows = {"p.out": {"id": "p.out", "space": "exterior", "pos": [0, 0, 0],
                      "door": {"to_ref": "p.in", "arrival": [100.0, 0.0, 0.0]}},
            "p.in": {"id": "p.in", "space": "Hut", "pos": [0, 0, 0],
                     "door": {"to_ref": "p.out", "to_pos": [-30.0, 70.0, 0.0]}}}
    assert arrivals.derived_faults(rows)
    rows["p.out"]["door"]["arrival"] = [-30.0, 70.0, 0.0]
    assert not arrivals.derived_faults(rows)
