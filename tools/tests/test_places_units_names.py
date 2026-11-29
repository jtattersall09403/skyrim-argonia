"""A carried house is named by the place's own room its kept door leads to, never by its source's."""
from types import SimpleNamespace

from tools.places import units


def test_a_carried_house_takes_the_name_of_the_room_its_door_leads_to():
    pl = units.Place.__new__(units.Place)
    pl.sc = SimpleNamespace(refs={"pg.door": {"door": {"to_space": "hall"}}, "pg.gate": {"door": {"to_space": "exterior"}}})
    pl.units = [{"id": "house.KeebaHouseElder", "kind": "house", "doors": ["pg.door"], "joins": []},
                {"id": "walkway.01", "kind": "walkway", "doors": [], "joins": [{"unit": "house.KeebaHouseElder", "piece": "w"}]},
                {"id": "house.02", "kind": "house", "doors": ["pg.gate"], "joins": []}]
    pl._own_house_names()
    assert [u["id"] for u in pl.units] == ["house.hall", "walkway.01", "house.02"]
    assert pl.units[0]["interior"] == "hall" and pl.units[1]["joins"][0]["unit"] == "house.hall"
