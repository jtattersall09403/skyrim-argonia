"""Talk for a drafted place of the new world (talk-write): Teel-Fen Weir's talkers and speaker briefs."""
import json
import re

import pytest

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
    assert not pl.outdoors(okeeh) and pl.spot(okeeh)[:2] == (door["pos"][0], door["pos"][1])


def test_a_building_named_with_its_own_article_is_never_the_the():
    """Helstrom's briefs read "the The Feather Exchange": a door's name that begins "The " keeps its own article."""
    pl = talk_place.Place("helstrom")
    phrases = [o["phrase"] for o in pl.landmarks if o["kind"] == "door"]
    assert "the Feather Exchange" in phrases and not any(p.startswith(("the The ", "The ")) for p in phrases)
    assert talk_place.the("Nolu-Jeel's House") == "Nolu-Jeel's House" and talk_place.the("other hut") == "the other hut"


def _kit_place(tmp_path, monkeypatch, work=None):
    """Teel-Fen Weir's records with a kit-built placement: one person works in a room whose door names it only by
    `door.to_space` (no `door_from`), as Gideon's do."""
    import shutil
    root = tmp_path / "tree"
    src = talk_place.Place(PID)
    for sub in ("sources/people", "story/quests"):
        (root / "newworld" / sub).mkdir(parents=True)
    shutil.copy(src.people_src / f"{PID}.json", root / "newworld/sources/people")
    shutil.copy(src.people_src / "lookups.json", root / "newworld/sources/people")
    pdir = root / "newworld/places" / PID
    (pdir / "spaces/exterior").mkdir(parents=True)
    (pdir / "spaces/Hall").mkdir()
    (pdir / "spaces/Hall/space.json").write_text(json.dumps({"name": "Weir Hall", "kit": {"room": "Hall"}}))
    refs = [{"id": "d1", "kind": "door", "pos": [100.0, 200.0, 5.0], "door": {"to_space": "Hall"}},
            {"id": "c1", "pos": [3000.0, 200.0, 5.0], "kit": {"section": "Ground Fish court"}},
            {"id": "c2", "pos": [3200.0, 260.0, 5.0], "kit": {"section": "Public Fish court"}}]
    (pdir / "spaces/exterior/refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    people = [p["id"] for p in src.people]
    rows = [{"id": people[0], "work": work if work is not None else {"space": "Hall"}}]
    (pdir / "people.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    pl = talk_place.Place(PID, w=src.w, root=root)
    return pl, pl.by_id[people[0]]


def test_a_kit_room_worker_stands_at_the_door_that_leads_in(tmp_path, monkeypatch):
    pl, p = _kit_place(tmp_path, monkeypatch)
    assert pl.spot(p["id"]) == (100.0, 200.0, 5.0)
    text = talk_place.brief(pl, p)
    stand = text.split("## Where you stand")[1].split("##")[0]
    assert "you keep to the Weir Hall" in stand and "the Fish court" in stand


def test_a_brief_with_an_empty_stand_is_refused(tmp_path, monkeypatch):
    pl, p = _kit_place(tmp_path, monkeypatch, work={"space": "NoSuchRoom"})
    with pytest.raises(SystemExit, match="refused"):
        talk_place.brief(pl, p)


def test_a_route_has_landmark_legs_with_sides(tmp_path, monkeypatch):
    pl, p = _kit_place(tmp_path, monkeypatch)
    pl.landmarks = [{"ref": "a", "kind": "door", "phrase": "the Weir Hall", "weight": 9, "x": 1000.0, "y": 300.0},
                    {"ref": "b", "kind": "court", "phrase": "the Fish court", "weight": 7, "x": 3000.0, "y": -300.0},
                    {"ref": "c", "kind": "court", "phrase": "the far yard", "weight": 7, "x": 3000.0, "y": 9000.0}]
    legs = pl.legs([(0.0, 0.0), (2000.0, 0.0), (4000.0, 0.0)])
    assert [(h["phrase"], h["side"]) for h in legs] == [("the Weir Hall", "left"), ("the Fish court", "right")]
    assert round(legs[1]["m"]) == round(2000 / talk_place.UNITS_M)


def test_player_knows_list_and_glosses():
    from tools.argonia_world import talk_knows
    sec = "\n".join(talk_knows.section("The factor rode the rootworm; the Lukiul and the Argonian laughed.",
                                         "Gideon", "Blackwood"))
    assert "Argonian" in sec.split("\n")[1] and "Gideon" in sec.split("\n")[1]
    assert "factor:" in sec and "rootworm:" in sec and "Lukiul:" in sec and "  - Argonian:" not in sec
    assert not talk_knows.terms_in("the company of friends", talk_knows.player_knows("X"))


def test_a_shared_matter_goes_to_the_closest_two_and_the_rest_are_pointed():
    pl = _place()
    p0 = pl.people[0]
    tellers = pl.matter_tellers(f"{p0['name']} quarrels over {p0.get('trade') or 'the weir'}")
    assert len(tellers) == talk_place.MATTER_TELLERS and p0["id"] in tellers


def test_the_shared_answers_have_a_brief():
    pl = _place()
    text = talk_place.place_brief(pl)
    for head in ("## Who says these", "## What a new player knows", "## Ways in and out", "## Services", "## People"):
        assert head in text
    assert all(p["id"] in text for p in pl.people)


def test_a_brief_gives_each_topics_prompt_and_the_speakers_own_checks():
    """W-answer-answers-its-prompt and the writer's own checks reach the writer through the brief: each topic with
    its on-screen prompt, and the lint with this speaker's race and the place's checks."""
    pl = _place()
    prompts = talk_place.topic_prompts()
    for p in pl.people:
        text = talk_place.brief(pl, p)
        assert f"- talk.self: {prompts['talk.self']}" in text
        assert f"- talk.directions: {prompts['talk.directions']}" in text
        race = pl.race_name.get(p.get("race"), p.get("race")).lower()
        assert f"lint.py /dev/stdin --race {race}" in text
        assert f"--phrases . --group {PID}" in text
        assert f"echoes place --place {PID}" in text


def test_a_place_not_taken_in_yet_is_briefed_by_its_rooms_names_without_directions():
    pl = talk_place.Place("tsonac", unplaced={"TreeMindersHall": "the Tree-Minders' Hall"})
    seller = next(p for p in pl.people if p["name"] == "Tsixa-Neel")
    text = talk_place.brief(pl, seller)
    assert "work: the Tree-Minders' Hall (sell)" in text and "write no talk.directions" in text
    assert "trader-spells: Tsixa-Neel" in talk_place.place_brief(pl)
    pl.unplaced = None
    if not pl.spot(seller["id"]):
        with pytest.raises(SystemExit):   # without the names a person with no spot found is still refused
            talk_place.brief(pl, seller)
