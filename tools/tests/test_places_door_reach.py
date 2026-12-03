"""tools/places/door_reach: an outer door's arrival stands at the door's foot (read from its model's bounds), a step
in front of it, and a door on a building leads to a room of the place."""
from tools.places import door_reach

HUT = {"K:HUT": {"type": "DOOR", "bounds": [[-53, -14, -75], [56, 12, 73]]}}
ROOMS = {"Hut"}


def door(arrival, pos=(0.0, 0.0, 1275.0), to="Hut"):
    return {"id": "p.HUTDOOR0001", "kind": "door", "base": "K:HUT", "scale": 1.1, "pos": list(pos),
            "door": {"to_space": to, "to_ref": "R", "arrival": list(arrival)}}


def test_a_mid_origin_door_with_its_arrival_at_its_foot_passes():
    assert door_reach.problems([door([70, 0, 1195])], HUT, ROOMS) == []


def test_an_arrival_a_storey_below_or_far_away_fails():
    assert "from the door's foot" in door_reach.problems([door([70, 0, 1000])], HUT, ROOMS)[0]
    assert "in plan" in door_reach.problems([door([500, 0, 1195])], HUT, ROOMS)[0]


def test_a_door_leading_nowhere_or_to_no_room_fails():
    r = door([70, 0, 1195]); del r["door"]
    assert "leads nowhere" in door_reach.problems([r], HUT, ROOMS)[0]
    assert "no room" in door_reach.problems([door([70, 0, 1195], to="Other")], HUT, ROOMS)[0]


def test_a_travel_door_outside_is_not_judged():
    assert door_reach.problems([door([9000, 0, 0], to="exterior")], HUT, ROOMS) == []


def test_a_door_sunk_in_its_arch_is_used_from_the_ground_over_its_foot():
    sunk = door([70, 0, 1260], pos=(0.0, 0.0, 1275.0))   # the model's foot at 1200, the ground at 1250
    assert door_reach.problems([sunk], HUT, ROOMS)
    assert door_reach.problems([sunk], HUT, ROOMS, ground=lambda x, y: 1250.0) == []


def test_the_distance_is_from_the_leaf_not_an_origin_held_off_it():
    off = {"K:OFF": {"type": "DOOR", "bounds": [[-50, 250, 0], [50, 300, 290]]}}
    r = door([0, 400, 1275], pos=(0.0, 0.0, 1275.0)); r["base"] = "K:OFF"; r["scale"] = 1.0
    assert door_reach.problems([r], off, ROOMS) == []      # 125 from the leaf, 400 from the origin
