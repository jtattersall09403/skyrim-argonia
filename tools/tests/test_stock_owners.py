"""Whose a stock row's thing is: one rule for the build and the lane (tools/places/stock/owners.py)."""
import inspect
import json

from tools.places.placing import loose
from tools.places.stock import owners, plan, rules
from tools.tests.test_stock_rules import BONE, W, place


def test_an_owner_is_a_person_a_household_a_faction_of_the_place_or_a_form():
    def ask(person=None, household=None, faction=None):
        return owners.find("p", person, household, faction, {"p.a"}, {"p.household.H"}, {"town"}.__contains__)
    assert ask("p.a") == ("person", "p.a", None) and ask() == (None, None, None)
    assert ask(household="p.household.H") == ask(faction="p.household.H") == ("household", "p.household.H", None)
    assert ask(faction="p.town") == ("faction", "town", None) and ask(faction="Skyrim.esm:01") == ("form", "Skyrim.esm:01", None)
    assert ask(faction="p.household.Hut")[2] == "owner faction p.household.Hut is not a faction of p's people"
    assert "no person" in ask("p.b")[2] and "no household" in ask(household="p.household.Hut")[2]


def test_the_build_and_the_lane_ask_the_one_rule():
    assert "owners.find(" in inspect.getsource(plan) and "owners.find(" in inspect.getsource(rules)
    assert "is not a faction of" not in inspect.getsource(plan)


def test_the_places_people_make_its_factions():
    ranks = [{"faction": f} for f in ("p.guard", "p.crime", "p.vendor.x", "A.esp:1")]
    assert owners.factions("p", [{"faction_ranks": ranks}]) == {"guard"}
    assert owners.factions("p", [{"fights": False}]) == {"town"}


def test_a_household_only_the_room_is_called_by_stops_in_the_lane(tmp_path):
    """Two hide piles owned by a house no table has stopped a play machine update that the lane had called clean."""
    d, b = place(tmp_path, loose=[{"id": "L", "space": "Hut", "item": BONE, "why": "w", "owner_faction": "p.household.Hut"},
                                  {"id": "M", "space": "Hut", "item": BONE, "why": "w", "owner_person": "p.a"}])
    got = rules.judge(rules.Place("p", tmp_path / "newworld/places", W(), d, b), {"owned"})
    assert [f[1] for f in got] == ["loose L in Hut"] and "the build stops on it" in got[0][3]


def test_a_laid_thing_goes_to_the_household_the_tables_have(tmp_path):
    nw = tmp_path / "newworld"
    (nw / "places/p/spaces/Hut").mkdir(parents=True)
    (nw / "story/data/db").mkdir(parents=True)
    (nw / "places/p/spaces/Hut/refs.jsonl").write_text(json.dumps({"id": "p.LAY1", "base": "A.esp:000001", "layout": "Hut", "pos": [0, 0, 0]}) + "\n")
    folk = [{"id": i, "name": i, "home": "Hut", "household": {"id": "p.household.Hut"}} for i in ("p.a", "p.b")]
    (nw / "places/p/people.jsonl").write_text("".join(json.dumps(p) + "\n" for p in folk))
    (nw / "story/data/db/person.jsonl").write_text("".join(json.dumps({"id": p["id"], "household_id": "p.household.Real"}) + "\n" for p in folk))
    assert loose.rows("p", nw / "places", significant=lambda b: True)[0]["owner_faction"] == "p.household.Real"
