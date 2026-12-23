"""Owed across places (tools/places/ties.py, tools/newworld/tiesdb.py): a tie names both places, both places'
promise lists gather it, and the check finds a person whose words speak of another place with no tie."""
import json
from pathlib import Path

import pytest

from tools.places import promises as P
from tools.places import ties as T

ROOT = Path(__file__).resolve().parents[2]
TIE = {"id": "town.wardens.ruin", "who": "Two wardens", "home": "town", "other": "ruin", "kind": "guards",
       "people": ["town.A"], "tie": "They take turns watching the ruin.", "home_owed": "Absent on turn days.",
       "other_owed": "A post outside the ruin.", "open": None, "said": ["person:town.A"]}


def jl(p: Path, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))


@pytest.fixture
def world(tmp_path, monkeypatch):
    db, people, src = tmp_path / "db", tmp_path / "people", tmp_path / "ties" / "ties.jsonl"
    jl(db / "place.jsonl", [{"id": "town", "name": "Jal-Town"}, {"id": "ruin", "name": "Loria"},
                            {"id": "far", "name": "Farmouth"}])
    jl(db / "place_alias.jsonl", [])
    jl(db / "person.jsonl", [{"id": "town.A", "name": "Azh", "place_id": "town"},
                             {"id": "town.B", "name": "Bee", "place_id": "town"}])
    for t in ("place_note", "place_give", "place_need", "place_need_sign", "person_note", "trader"):
        jl(db / f"{t}.jsonl", [])
    people.mkdir()
    (people / "town.json").write_text(json.dumps({"place_id": "town", "people": [
        {"id": "town.A", "name": "Azh", "trade": "warden on turn at Loria",
         "notes": [{"aspect": "backstory", "text": "She was born in Jal-Town.", "cites": ["place_note:Farmouth/x"]}]},
        {"id": "town.B", "name": "Bee", "trade": "fisher", "notes": [{"aspect": "news", "text": "Boats go to Farmouth."}]}]}))
    jl(src, [TIE])
    monkeypatch.setattr(T, "TIES", src)
    return db, people, src


def test_a_tie_is_gathered_at_both_ends(world):
    db, _, _ = world
    for place, owed in (("town", "Absent on turn days."), ("ruin", "A post outside the ruin.")):
        got = [c for c in P.gather(place, db, db / "noquests") if c["where"] == "tie town.wardens.ruin"]
        assert len(got) == 1 and owed in got[0]["words"]
    assert not [c for c in P.gather("far", db, db / "noquests") if c["where"].startswith("tie ")]


def test_unrecorded_lists_a_person_speaking_of_another_place_until_tied_or_said_none(world):
    db, people, src = world
    got = T.unrecorded(src, people, db)
    assert len(got) == 1 and "Bee" in got[0] and "far" in got[0]      # Azh's Loria is tied; cites are not words
    assert T.unrecorded(src, people, db, only="town") == got and T.unrecorded(src, people, db, only="far") == []
    jl(src.with_name("not_ties.jsonl"), [{"person": "town.B", "place": "far", "why": "boats, the travel network"}])
    assert T.unrecorded(src, people, db) == []


def test_faults(world):
    db, people, src = world
    assert T.faults(src, db, people) == []
    jl(src, [TIE, dict(TIE, other="town", kind="visits", people=["town.Z"], home_owed="", said=["place_note:town/x"])])
    bad = "\n".join(T.faults(src, db, people))
    for want in ("id twice", "no home_owed", "kind 'visits'", "same place", "town.Z is not in a people source",
                 "said place_note:town/x points to no record"):
        assert want in bad


def test_the_committed_ties_pass():
    assert T.faults() == [] and T.unrecorded() == []


def test_the_loader_writes_both_tables(world):
    from tools.newworld import tiesdb
    rows = []

    class W:
        def insert(self, table, **cols):
            rows.append((table, cols))
    tiesdb.load(W(), world[2])
    assert [t for t, _ in rows] == ["place_tie", "place_tie_person"]
    assert rows[0][1]["said"] == "person:town.A" and rows[1][1] == {"tie_id": TIE["id"], "person_id": "town.A"}


def test_sources_give_the_record_words(world):
    db, people, _ = world
    jl(db / "place_note.jsonl", [{"place_id": "ruin", "aspect_id": "hooks", "text": "A warden's fire at dusk."}])
    assert T.source_text("place_note:ruin/hooks", db, people) == "A warden's fire at dusk."
    assert "warden on turn at Loria" in T.source_text("person:town.A", db, people)
    assert "[backstory] She was born" in T.source_text("person:town.A/backstory", db, people)
    assert T.source_text("place_note:ruin/look", db, people) is None
