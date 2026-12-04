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
    assert camp["Jeeta-Sakka"] == camp["Mazh-Teel"] == "aggressive" and camp["Sileeth"] is None and camp["Druuz"] is None


def test_the_build_carries_aggression_to_the_record():
    assert '"aggression": p["aggression"]' in (REPO / "tools/places/people.py").read_text()
    assert "Aggression.VeryAggressive" in (REPO / "tools/ArgoniaPlaces/Build/People.cs").read_text()   # as Skyrim's bandits
