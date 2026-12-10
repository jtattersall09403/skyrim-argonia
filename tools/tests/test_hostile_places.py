"""A built place the record calls hostile (place_danger disposition "hostile") attacks the player: every person of it
whose record calls them hostile (its guards) is Aggressive, as Skyrim's bandits are; a captive, a worker or a quest
speaker stays calm (owner #118 item 27, Karsh-Naal Camp)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def rows(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def test_the_guards_of_a_hostile_built_place_are_aggressive():
    hostile = {r["place_id"] for r in rows(REPO / "newworld/story/data/db/place_danger.jsonl")
               if r.get("disposition_id") == "hostile"}
    built = [d for d in (REPO / "newworld/places").iterdir() if (d / "people.jsonl").exists() and "@" not in d.name]
    checked = [d.name for d in built if d.name in hostile]
    assert "tribal-camp-m2-m68" in checked
    for d in built:
        if d.name in hostile:
            ppl = rows(d / "people.jsonl")
            assert all(p.get("aggression") == "aggressive" for p in ppl if p.get("role") == "guard"), d.name
    camp = {p["name"]: p.get("aggression") for p in rows(REPO / "newworld/places/tribal-camp-m2-m68/people.jsonl")}
    assert camp["Jeeta-Sakka"] == camp["Mazh-Teel"] == "aggressive"
    # Karsh-Naal is hostile all through (owner, chat, 2026-12-08): its workers Hesseth and Vuxalt fight with their
    # knives as every member of Skyrim's bandit camps does, and nobody there stays out of the fight
    assert camp["Hesseth"] == camp["Vuxalt"] == "aggressive"
    assert not [p["name"] for p in rows(REPO / "newworld/places/tribal-camp-m2-m68/people.jsonl") if p.get("fights") is False]


def test_the_build_carries_aggression_to_the_record():
    assert '"aggression": p["aggression"]' in (REPO / "tools/places/people.py").read_text()
    cs = (REPO / "tools/ArgoniaPlaces/Build/People.cs").read_text()
    assert "Aggression.VeryAggressive" in cs   # as Skyrim's bandits
    # a camp's watch challenges at range; its workers who do not fight flee (owner, 2026-12-04)
    assert "AggroRadiusBehavior = true" in cs and "Confidence.Cowardly" in cs and "Assistance.HelpsNobody" in cs
    assert '"fights": False' in (REPO / "tools/places/people.py").read_text()


def test_a_hostile_places_loot_is_no_ones():
    """The stock check never asks an owner of a hostile place's chest, whatever its security: Skyrim's bandit lairs
    keep their loot owned by nobody, so taking it is no theft."""
    from tools.places.stock import verify
    assert verify._hostile("tribal-camp-m2-m68") and not verify._hostile("jal-veesa")
    assert 'not X.get("hostile")' in (REPO / "tools/places/stock/verify.py").read_text()
