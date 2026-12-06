"""Directions in quests: the bookkeeping check (tools/questform/directions.py) and the walker's facts
(tools/questform/routes.py). Directions prose is checked by agents, never here."""
import pytest

from tools.questform import directions as D

JAL, TEEL, KARSH, HELSTROM = "jal-veesa", "outpost-m6-m66", "tribal-camp-m2-m68", "helstrom"


def stage(sends, journal="I go."):
    return {"id": 10, "sends": sends, "journalText": journal}


def test_a_sending_stage_needs_census_places_a_journal_and_a_teller():
    assert D.check_sends(stage({"from": JAL, "to": TEEL, "back": True}), "MN03") == []
    f = D.check_sends(stage({"from": JAL, "to": "nowhere"}, ""), "MN03")
    assert any("not census places" in x for x in f) and any("no journal" in x for x in f)
    assert any("no `lines`" in x for x in f)
    assert any("not written" in x for x in D.check_sends(stage({"from": JAL, "to": TEEL,
                                                                "lines": ["topic.none"]}), "MN03"))


def test_a_teller_open_where_no_stage_sends_there_fails():
    q = {"id": "q", "code": "T", "stages": [{"id": 10, "place": TEEL, "sends": {"from": JAL, "to": TEEL}},
                                           {"id": 20, "place": KARSH}],
         "topics": [{"id": "topic.t", "person": "p", "stages": [20], "tells": {"to": TEEL}}]}
    assert any("no stage sends the player" in x for x in D.tells_faults(q))


def test_ask_around_picks_the_way_first_and_never_the_cast():
    from tools.questform import askaround as A
    sd = {"from": TEEL, "to": KARSH, "routes": [[{"by": "foot", "way": "marsh"}]]}
    got, _ = A.pick(sd, set(), {JAL})
    assert got and got[0]["place"] == TEEL
    assert len(got) <= A.MOST


def test_a_walk_lists_what_a_walker_meets_in_order():
    R = pytest.importorskip("tools.questform.routes")
    if R.water() is None:
        pytest.skip("the world's water raster is not built here")
    w = R.walk(TEEL, KARSH, "marsh")
    kinds = [m["kind"] for m in w["landmarks"]]
    assert kinds[0] == "leave" and kinds[-1] == "arrive" and kinds.count("crossing") >= 2
    assert [m["at_m"] for m in w["landmarks"]] == sorted(m["at_m"] for m in w["landmarks"])
    road = R.walk(JAL, TEEL, "road")
    assert sum(1 for m in road["landmarks"] if m["kind"] == "signpost") >= 2


def test_the_planner_mixes_travel_and_walking_and_hands_a_minor_place_to_its_major_place():
    R = pytest.importorskip("tools.questform.routes")
    if R.water() is None:
        pytest.skip("the world's water raster is not built here")
    p = R.plan(HELSTROM, "shipwreck-33-m67")
    assert p["hub"] == "ysan" and p["last"] and len(p["ways"]) == 2
    assert {leg["by"] for leg in p["ways"][0]["legs"]} & set(D.SERVICE)
    assert R.plan(JAL, HELSTROM)["ways"][0]["legs"][0]["by"] == "rootworm"
