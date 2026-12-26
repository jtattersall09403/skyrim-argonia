"""A room whose water is a type of ours is written with the place's copy of it, never with the pseudo plugin's key."""
from __future__ import annotations

from tools.places import own_bases


def test_a_rooms_own_water_type_is_swapped_to_the_places_copy():
    rooms = [{"water": {"height": 0, "type": own_bases.BASIN_WATER}}, {"water": {"height": 5, "type": "Skyrim.esm:000018"}}, {"water": None}, {}]
    refs = [{"base": own_bases.BASIN}]
    made: list[str] = []

    def ids(name):
        made.append(name)
        return f"Places.esp:{len(made):06X}"

    rows = own_bases.plan_own(refs, ids, "mine-28-m65", rooms)
    water = [r for r in rows if r["kind"] == "water"]
    assert len(water) == 1   # the basin and the room share the one copy
    assert rooms[0]["water"] == {"height": 0, "type": water[0]["fk"]}
    assert rooms[1]["water"]["type"] == "Skyrim.esm:000018"
    assert not own_bases.is_own(refs[0]["base"])
