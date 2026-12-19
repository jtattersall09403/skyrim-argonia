"""tools/places/localmap.py: named buildings from a place map, and the map's short names."""
from tools.places import localmap


def test_short_drops_the_article():
    assert localmap.short("The Market Cave") == "Market Cave"
    assert localmap.short("Sithis Hut") == "Sithis Hut"


def test_named_places_finds_halls_and_homes():
    M = {"refs": [{"id": "s1", "kind": "building", "base": "b", "pos": [100.0, 200.0], "rot": [0, 0, 0], "scale": 1.0}],
         "models": {"m.nif": {"rings": [[[-10, -10], [10, -10], [10, 10], [-10, 10]]]}},
         "base_models": {"b": "m.nif"},
         "doors": [{"to": "Inn", "pos": [0, 0, 0], "structure": "s1"}, {"to": "Home", "pos": [50, 60, 0], "structure": None}],
         "rooms": {"Inn": {"name": "The Stew Pot"}, "Home": {"name": "Kuxeesh's House"}},
         "services": [{"word": "Food and drink", "space": "Inn", "pos": [0, 0, 0]}]}
    got = {n["name"]: n for n in localmap.named_places(M)}
    assert got["The Stew Pot"]["glyphs"] == ["bowl"] and not got["The Stew Pot"]["home"]
    assert got["The Stew Pot"]["at"] == [100.0, 200.0]
    assert got["Kuxeesh's House"]["home"] and got["Kuxeesh's House"]["at"] == [50, 60]
