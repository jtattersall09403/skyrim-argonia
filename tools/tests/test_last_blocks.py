"""The last seven blocks (blocks.md: a place that changes, an ending scene with speakers, a called ally, the first
theft, a visitor who wakes the player, a defence with an hour to prepare, a potion the player made): each station's
form passes the form check and plays on paper as it will in game."""
import json
from pathlib import Path

import pytest

from tools.playtest import game as G
from tools.questform import proven, rules

REPO = Path(__file__).resolve().parents[2]
FORMS = REPO / "tools/questform/provingground/forms"


def station(sid):
    return json.loads((FORMS / f"{sid}.json").read_text())


def play(f, at):
    from tools.questform.provingground.stations import ITEM_NAMES
    names = dict(ITEM_NAMES) | dict(f.get("names") or {})
    for r in f["refs"]:
        names.setdefault(r["id"], r.get("name") or r["id"].rsplit(".", 1)[-1].title())
    g = G.Game([f], {"names": names, "places": {}, "talkers": [], "doors": {}})
    g.begin(at=at)
    return g


def say(g, who, prompt):
    g.do(f"talk #{who}")
    return g.do(f"say {prompt}")


def done(g, f):
    return g.s["quests"][f["quest"]["id"]]["done"]


def ref(f, part):
    return next(r["id"] for r in f["refs"] if r["id"].endswith(part))


@pytest.mark.parametrize("sid", ["pg25", "pg26", "pg27", "pg28", "pg29", "pg30"])
def test_each_station_passes_its_rules(sid):
    assert [x for x in rules.check(station(sid)) if x[0] != "not-placed"] == []


def test_a_place_changes_by_its_markers_in_two_steps():
    f = station("pg25")
    k = ref(f, "keeper")
    g = play(f, k)
    old, a, t = ref(f, "old-crate"), ref(f, "crate-a"), ref(f, "trader")
    say(g, k, "1")
    assert g._on(old) and not g._on(a) and not g._on(t)
    out = say(g, k, "1")
    assert "fades to black" in out
    assert not g._on(old) and g._on(a) and not g._on(t)
    say(g, k, "1")
    assert g._on(t) and 30 in done(g, f)
    assert "ref.enable_set" in proven.form_shapes(f)


def test_a_scene_speaks_its_lines_in_turn_and_its_last_line_ends_it():
    f = station("pg26")
    k = ref(f, "keeper")
    g = play(f, k)
    say(g, k, "1")
    out = say(g, k, "1")
    said = [ln for ln in out.splitlines() if ln.startswith(("Keeper 29: \"", "Elder 29: \""))]
    assert [s.split(":")[0] for s in said[-3:]] == ["Elder 29", "Keeper 29", "Elder 29"]
    assert 30 in done(g, f)
    assert "result.play_scene" in proven.form_shapes(f)


def test_an_ally_is_called_follows_and_is_sent_home_and_a_dead_one_cannot_come():
    f = station("pg27")
    k, al = ref(f, "keeper"), ref(f, "ally")
    g = play(f, k)
    say(g, k, "1")
    say(g, k, "1")
    assert "Call Ally 30" in g.s["spells"] and 20 in done(g, f)
    g.s["pos"] = {**g.s["pos"], "x": g.s["pos"]["x"] + 5000}
    assert "follows you" in g.do("cast Call Ally 30")
    assert g._pos(al) == g.s["pos"]
    assert "goes home" in g.do("cast Send Ally 30 Home")
    assert g._pos(al) != g.s["pos"]
    g.s["dead"].append(al)
    assert "is dead" in g.do("cast Call Ally 30")


def test_the_first_theft_starts_the_quest_and_sleep_brings_the_visitor_who_speaks_first():
    f = station("pg28")
    k, v = ref(f, "keeper"), ref(f, "visitor")
    g = play(f, k)
    assert 10 not in done(g, f)
    g.do(f"take #{ref(f, 'salt')} unseen")
    assert 10 in done(g, f) and not g._on(v)
    out = g.do("sleep")
    # the visitor's opening moves no stage and leads into its answer, which closes the station (a280fe53c)
    assert g._on(v) and "speaks" in out and 20 in done(g, f) and 40 not in done(g, f)
    g.do("say 1")                     # the menu is open on the opening: its answer is picked there
    assert 40 in done(g, f)


def test_a_defence_comes_when_its_hour_has_passed():
    f = station("pg29")
    k, lead = ref(f, "keeper"), ref(f, "raider")
    g = play(f, k)
    say(g, k, "1")
    say(g, k, "1")
    assert 20 in done(g, f) and not g._on(lead)
    g.do("wait")
    assert 30 in done(g, f) and g._on(lead)
    g.s["pos"] = dict(g._pos(lead))
    g.do(f"fight #{lead} win")
    assert 40 in done(g, f)


def test_only_a_potion_the_player_made_is_handed_in():
    f = station("pg30")
    k = ref(f, "keeper")
    g = play(f, k)
    say(g, k, "1")
    g.do(f"use #{ref(f, 'chest')}")
    for item in ("Blue Mountain Flower", "Wheat", "Potion of Minor Healing"):
        g.do(f"take {item}")
    assert g.s["items"].get("03EADD:Skyrim.esm") == 1        # the bought potion
    out = say(g, k, "1")
    assert "no potion you made" in out and 20 not in done(g, f)
    g.do("brew 03EB15:Skyrim.esm")
    say(g, k, "1")
    assert 20 in done(g, f) and g.s["items"].get("03EADD:Skyrim.esm") == 1


def test_a_raider_and_his_camp_stand_together():
    f = station("pg31")
    assert [x for x in rules.check(f) if x[0] != "not-placed"] == []
    # its people (the station's arrival box, a marker, stands with no one)
    assert {r["id"]: r.get("allies") for r in f["refs"] if r["kind"] == "person"} == {"person.pg31.keeper": ["pg31.camp"],
                                                            "person.pg31.raider": ["pg31.camp"]}
    assert "ref.allies" in proven.form_shapes(f)
    bad = json.loads(json.dumps(f))
    bad["refs"][0]["placement"] = {"existing": "000014:Skyrim.esm"}
    assert any(x[0] == "hostile" for x in rules.check(bad))


def test_a_person_placed_in_a_hostile_held_place_stands_with_its_people():
    from tools.questform import compile as qc
    assert qc._hostile_held("tribal-camp-m2-m68") and not qc._hostile_held("outpost-m6-m66")
    assert qc._place_faction("tribal-camp-m2-m68", "town").endswith(":ArgoniaNWPlaces.esp")


def test_a_new_person_keeps_the_law_of_the_place_it_stands_in():
    from tools.questform import compile as qc
    assert qc._place_faction("outpost-m6-m66", "crime").endswith(":ArgoniaNWPlaces.esp")
    assert qc._place_faction("proving-ground", "crime") is None   # no people of its own: no law of its own
    f = station("pg31")
    bad = json.loads(json.dumps(f))
    keeper = next(r for r in bad["refs"] if r["id"] == "person.pg31.keeper")
    keeper["crime_faction"] = "000D01:ArgoniaNWPlaces.esp"
    keeper["placement"] = {"existing": "000014:Skyrim.esm"}
    assert any(x[0] == "hostile" and "crime_faction" in x[1] for x in rules.check(bad))
