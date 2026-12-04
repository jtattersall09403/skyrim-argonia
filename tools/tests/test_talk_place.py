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
                     "## Directions you can give", "## The story here", "## Topics you answer",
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
