"""A room's description from its records, and the tables it draws on (tools/places/placing: homes, sets, palettes)."""
import json

from tools.places.placing import compose, household
from tools.tests.placing_kit import needs_kit
from tools.tests.test_placing_solve import run

HOMES = json.loads((household.HERE / "homes.json").read_text())
KIT = {"built": {"for": "Net-House: home", "by": "Saxhleel", "sleeps": 2}, "reserves": [{"role": "firstMat"}]}


def people(**k):
    return {"households": [{"id": "h", "home_space": "R"}], "people": [
        dict({"name": "Ja", "race": "ArgonianRace", "trade": "fisher", "wealth": "W1", "household": {"id": "h", "role": "head"},
              "notes": [{"text": "mends nets"}]}, **k)]}


def test_who_lives_there_decides_the_palette_and_the_sets_and_no_distance_is_written():
    poor = household.describe("p", "R", KIT, people())
    well = household.describe("p", "R", KIT, people(wealth="W3", trade="scribe", notes=[]))
    assert poor["palette"] != well["palette"] and poor["things"] != well["things"]
    assert poor["household"]["sleepers"] == 2
    for t in poor["things"]:
        assert isinstance(t, str) or set(t) <= {"set", "stands", "optional"}, t


def test_a_room_nobody_lives_in_is_described_from_what_it_was_built_for():
    d = household.describe("tsonac", "Shop", {"built": {"for": "Sap-Seller: Apothecary", "by": "Saxhleel", "sleeps": 0},
                                              "uses": [{"use": "sell"}]}, {"people": []})
    assert d["household"]["sleepers"] == 0 and "sleeping place" not in json.dumps(d["things"])
    assert "jar shelf" in json.dumps(d["things"])


def test_what_is_done_in_a_room_may_be_said_in_plain_sentences():
    said = household._from_room("R", {"lives": ["The calves sleep here.", {"who": "Ja", "use": "mends nets"}]})["notes"][0]["text"]
    assert "The calves sleep here. Ja mends nets" in said


def test_every_set_a_home_asks_for_is_written_and_every_role_of_it_has_a_piece():
    sets = compose.sets()
    names = [r["set"] for r in HOMES["sets"]]
    assert not [n for n in names if n not in sets]
    for p in HOMES["palettes"]:
        roles = compose.palette(p["palette"])
        roles = roles.get("roles", roles)
        assert roles, p


def test_the_words_a_row_is_chosen_by():
    f = {"trade": "Fish smoker", "wealth": 1, "uses": "sleep cook"}
    assert household.holds({"trade": "~fish", "wealth": "<2"}, f) and household.holds({"uses": "!teach"}, f)
    assert not household.holds({"wealth": ">1"}, f) and not household.holds({"uses": "~teach"}, f)


@needs_kit
def test_a_thing_told_only_how_it_stands_finds_its_wall_and_a_free_thing_leaves_the_way_clear(tmp_path):
    res, by = run(tmp_path, [{"id": "chest", "extent": [1.0, 0.6, 0.5], "stands": {"as": "wall", "like": {"door": -1}}},
                             {"id": "table", "extent": [1.0, 1.0, 0.75], "stands": {"as": "free", "like": {"middle": 1}}}])
    assert [t["result"] for t in res["things"]] == ["PLACED"] * 2, res["things"]
    b = by["chest"]["box"]
    assert min(3 - b[1][0], 3 + b[0][0], 2.5 - b[1][1], 2.5 + b[0][1]) < 0.01, b     # flush to a wall
    t = by["table"]["box"]
    assert t[0][1] > -1.5 + 0.2 or t[1][1] < -1.5 - 0.2 or abs(by["table"]["at"][0]) > 0.7, t


def test_a_furnished_room_keeps_what_its_place_promises(monkeypatch):
    from tools.places.placing import household, open_air
    monkeypatch.setattr(open_air, "promised", lambda place: {"p.LOOK015XCPLACE"})
    rows = [dict(id="p.LOOK015XCPLACE"), dict(id="p.LOOK015XCPLACEL"), dict(id="p.LOOK001PNPLACE", why="the kit's iron fire basket, lit"), dict(id="p.LOOK001PNPLACEL"),
            dict(id="p.LOOK007PLACE", why="a stool"), dict(id="p.HAND")]
    assert household.stand_ins("p", "Room", rows, law={}) == ["p.LOOK007PLACE"]
