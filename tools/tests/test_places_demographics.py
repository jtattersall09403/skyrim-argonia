"""Demographics: the region plan parses and is whole, every drafted place's entry is true of its people, a place's
starting counts come from its region and kind, and the draft check holds a cast to its plan within a whole person."""
import json
from pathlib import Path

import pytest

from tools.places import demographics as dg

ROOT = Path(__file__).resolve().parents[2]


def test_the_region_plan_covers_every_region_with_ten_shares_that_sum_to_one():
    plan = dg.regions()
    have = {json.loads(x)["id"] for x in (ROOT / "newworld/story/data/db/region.jsonl").read_text().splitlines() if x}
    assert set(plan) == have
    tiers = {json.loads(x)["id"] for x in (ROOT / "newworld/story/data/db/statement_tier.jsonl").read_text().splitlines()
             if x}
    for rid, r in plan.items():
        assert set(r["shares"]) == set(dg.RACES), rid
        assert abs(sum(r["shares"].values()) - 1) < 1e-9, rid
        assert all(0 <= v <= 1 for v in r["shares"].values()), rid
        assert r["tier"] in tiers and r["reasoning"].strip(), rid
        for k in dg.RACES:
            assert r["shares"][k] == 0 or (r["why"][k].strip() and r["cites"][k]), (rid, k)


def test_every_race_lives_somewhere_in_the_plan():
    plan = dg.regions()
    assert all(any(r["shares"][k] > 0 for r in plan.values()) for k in dg.RACES)


def test_the_priors_give_every_place_kind_a_weight():
    kinds = {json.loads(x)["id"] for x in (ROOT / "newworld/story/data/db/place_kind.jsonl").read_text().splitlines() if x}
    assert kinds <= set(dg.kinds())


def test_every_entry_is_well_formed_and_every_as_built_entry_counts_its_people():
    pl = dg.places()
    for pid, e in dg.entries().items():
        assert not dg.entry_faults(pid, e, pl[pid].get("population")), pid
        if e["basis"] == "as-built":
            assert not dg.faults(pid), pid


def test_apportion_gives_whole_people_that_sum_to_the_total():
    assert dg.apportion(10, {"ArgonianRace": 0.85, "DarkElfRace": 0.1, "NordRace": 0.05}) == \
        {"ArgonianRace": 9, "DarkElfRace": 1}
    assert sum(dg.apportion(31, {"ArgonianRace": 0.7, "KhajiitRace": 0.2, "ImperialRace": 0.1}).values()) == 31


def _world(tmp_path, entry, cast):
    """A place `p1` of region `r1` with its record, its region and its people source."""
    db = tmp_path / "db"
    db.mkdir(parents=True)
    (db / "place.jsonl").write_text(json.dumps({"id": "p1", "region_id": "r1", "place_kind_id": "town",
                                                "population": 10}) + "\n")
    research = tmp_path / "research"
    research.mkdir()
    rec = {"id": "p1"} | ({"demographics": entry} if entry else {})
    (research / "batch.json").write_text(json.dumps({"records": [rec]}))
    places = tmp_path / "newworld" / "places"
    (places / "p1").mkdir(parents=True)
    people = tmp_path / "newworld" / "sources" / "people"
    people.mkdir(parents=True)
    rows = [{"id": f"p1.{i}", "race": r} for i, r in enumerate(cast)]
    (people / "p1.json").write_text(json.dumps({"people": rows}))
    return places, research, db


PLAN = {"basis": "planned", "reasoning": "A river town with a Dunmer trading house.",
        "counts": {"ArgonianRace": 7, "DarkElfRace": 3}, "why": {"DarkElfRace": "The trading house's family."}}


def test_a_cast_within_a_whole_person_of_the_plan_passes(tmp_path):
    places, research, db = _world(tmp_path, PLAN, ["ArgonianRace"] * 6 + ["DarkElfRace"] * 2)
    assert dg.faults("p1", places, research, db) == []      # 8 cast: plan 5.6 and 2.4


def test_a_cast_that_strays_fails_unless_the_stray_is_recorded(tmp_path):
    cast = ["ArgonianRace"] * 8 + ["NordRace"] * 2
    places, research, db = _world(tmp_path, PLAN, cast)
    bad = dg.faults("p1", places, research, db)
    assert any("Dunmer" in b for b in bad) and any("Nord" in b for b in bad)
    strayed = PLAN | {"strays": {"DarkElfRace": "the trading house is shut this year", "NordRace": "a quest's sailor"}}
    places, research, db = _world(tmp_path / "b", strayed, cast)
    assert dg.faults("p1", places, research, db) == []


def test_a_cast_place_with_no_entry_fails_and_one_with_no_people_is_not_judged(tmp_path):
    places, research, db = _world(tmp_path, None, ["ArgonianRace"] * 10)
    assert "no demographics entry" in dg.faults("p1", places, research, db)[0]
    (places.parent / "sources" / "people" / "p1.json").unlink()
    assert dg.faults("p1", places, research, db) == []


def test_an_as_built_entry_must_match_its_people_exactly(tmp_path):
    built = {"basis": "as-built", "reasoning": "As drafted.", "counts": {"ArgonianRace": 10}}
    places, research, db = _world(tmp_path, built, ["ArgonianRace"] * 9 + ["DarkElfRace"])
    assert "recount" in dg.faults("p1", places, research, db)[0]


def test_a_planned_entry_sums_to_the_population_and_says_why_each_outsider_lives_there():
    bad = dg.entry_faults("p1", {"basis": "planned", "reasoning": "x", "counts": {"ArgonianRace": 8,
                                                                                    "KhajiitRace": 1}}, 10)
    assert any("sum to 9" in b for b in bad) and any("Khajiit" in b for b in bad)


def test_suggest_scales_the_regions_outsiders_by_the_kind():
    pl = {"c": {"id": "c", "region_id": "r", "place_kind_id": "city", "population": 50},
          "v": {"id": "v", "region_id": "r", "place_kind_id": "tribal-camp", "population": 50}}
    rg = {"r": {"shares": {"ArgonianRace": 0.8, "DarkElfRace": 0.2}}}
    kw = {"city": 1.0, "tribal-camp": 0.1}
    city, camp = dg.suggest("c", pl, rg, kw), dg.suggest("v", pl, rg, kw)
    assert city["counts"]["DarkElfRace"] > camp["counts"].get("DarkElfRace", 0)
    assert city["counts"].get("DarkElfRace", 0) + camp["counts"].get("DarkElfRace", 0) == 20   # the region's share


@pytest.mark.parametrize("race", ["NordRace"])
def test_a_nord_actor_serves_only_a_person_cast_as_a_nord(race):
    from tools.places.draft import people
    nord = {"key": "n1", "edid": "Townsman", "sex": "male", "race_edid": race, "factions": [], "type": "NPC_"}
    assert not people.usable(nord, {})
    assert people.usable(nord, {}, race_wanted=race)


def test_an_as_built_place_fails_until_its_record_population_follows_the_cast(tmp_path):
    built = {"basis": "as-built", "reasoning": "As designed.", "counts": {"ArgonianRace": 8}}
    places, research, db = _world(tmp_path, built, ["ArgonianRace"] * 8)
    assert any("record follows the cast" in b for b in dg.faults("p1", places, research, db))
    (db / "place.jsonl").write_text(json.dumps({"id": "p1", "region_id": "r1", "place_kind_id": "town",
                                                "population": 8}) + "\n")
    assert dg.faults("p1", places, research, db) == []


def test_the_race_split_is_an_approximate_target_not_an_exact_one(tmp_path):
    plan = PLAN
    places, research, db = _world(tmp_path, plan, ["ArgonianRace"] * 32 + ["DarkElfRace"] * 8)
    assert dg.faults("p1", places, research, db) == []      # plan 12 of 40, cast 8: within a tenth
    places, research, db = _world(tmp_path / "b", plan, ["ArgonianRace"] * 38 + ["DarkElfRace"] * 2)
    assert any("Dunmer" in b for b in dg.faults("p1", places, research, db))
