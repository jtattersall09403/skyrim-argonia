import json
"""Talk for a drafted place of the new world (talk-write): Teel-Fen Weir's talkers and speaker briefs."""
import re

from tools.argonia_world import talk_check, talk_place

PID = "outpost-m6-m66"


def _place():
    return talk_place.Place(PID)


def test_every_person_of_the_place_is_a_talker_with_a_brief():
    pl = _place()
    assert pl.people
    for p in pl.people:
        text = talk_place.brief(pl, p)
        assert text.startswith(f"# Talk brief: {p['name']} of Teel-Fen Weir")
        for head in ("## Who you are", "## The place", "## Facts you hold", "## Where you stand",
                     "## Routes you can tell", "## The story here", "## Topics you answer",
                     "## Already said near you"):
            assert head in text, (p["name"], head)
        assert not re.search(r"\d+ ?(m|metres|paces)\b", text.split("## Where you stand")[1]), "a count reached the writer"


def test_each_place_fact_has_one_holder_and_is_spread():
    pl = _place()
    hold = pl.holders()
    assert set(hold) == {a for a in talk_place.TOLD_ASPECTS}
    assert max(list(hold.values()).count(p["id"]) for p in pl.people) <= -(-len(hold) // len(pl.people)) + 1
    heem = next(p for p in pl.people if p["name"] == "Heem-Jasa")
    other = next(p for p in pl.people if p["name"] != "Heem-Jasa" and p["id"] != hold["overview"])
    assert "place.overview: ask" in talk_place.brief(pl, other) or hold["overview"] == other["id"]
    assert hold["overview"] in {p["id"] for p in pl.people} and heem


def test_quest_cast_and_quest_people():
    pl = _place()
    heem = next(p for p in pl.people if p["name"] == "Heem-Jasa")
    assert any(q["code"] == "MN03" for q, _ in pl.quest_roles(heem))
    assert "you are in MN03" in talk_place.brief(pl, heem)
    assert {q["ref"] for q in pl.quest_people()} >= {"npc.mn03.sap-taker-1"}


def test_names_rules_pass_on_the_place():
    assert talk_check.check_place_names(PID) == 0


def test_a_person_who_works_indoors_is_found_at_the_buildings_door():
    pl = talk_place.Place("outpost-m13-m65")
    okeeh = "outpost-m13-m65.RP1ZWTTMYJ5QZ7EKY4SZEHE05S"     # cooks in the Barge Hold
    room = pl.indoors(okeeh)
    door_id = json.loads((talk_place.PLACES / "outpost-m13-m65" / "spaces" / room / "space.json").read_text())["door_from"]
    door = next(r for r in pl.refs if r["id"] == door_id)
    assert not pl.outdoors(okeeh) and pl.spot(okeeh) == (door["pos"][0], door["pos"][1])


def test_a_building_named_with_its_own_article_is_never_the_the():
    """Helstrom's briefs read "the The Feather Exchange": a door's name that begins "The " keeps its own article."""
    pl = talk_place.Place("helstrom")
    phrases = [o["phrase"] for o in pl.landmarks if o["kind"] == "door"]
    assert "the Feather Exchange" in phrases and not any(p.startswith(("the The ", "The ")) for p in phrases)
    assert talk_place.the("Nolu-Jeel's House") == "Nolu-Jeel's House" and talk_place.the("other hut") == "the other hut"
