"""The place character check (tools/places/character.py): its floors pass Skyrim's own settlements, and each fault fires."""
import json

from tools.places import character as ch

NAMES = ["Vosh-Leera", "Weeltul", "Mizeera", "Okazhu", "Luxeela", "Tikaasi", "Hokaxu", "Sheeluxa"]
NOTES = {"idea": "A market town.", "conflict": "Mizeera quarrels with Okazhu.",
         "arrival": "Vosh-Leera turns a Stormhold buyer away at the pool from nine to noon."}


def test_skyrim_passes_every_floor():
    doc = json.loads(ch.SKYRIM.read_text())
    assert {k: v for k, v in ch.skyrim_faults(doc).items() if v} == {}
    assert len([s for s in doc["settlements"].values() if "LocTypeCity" in s["kind"]]) == 5


def test_whole_notes_pass():
    assert ch.check_notes(NOTES, "town", NAMES, tellers=2) == []


def test_missing_note_and_unnamed_arrival():
    notes = dict(NOTES, arrival="A buyer argues.")
    del notes["idea"]
    faults = ch.check_notes(notes, "town", NAMES, tellers=2)
    assert any("'idea'" in f for f in faults) and any("arrival names none" in f for f in faults)
    assert ch.check_notes(dict(NOTES, arrival="A buyer argues."), "small", NAMES[:5], tellers=0) == []


def test_news_tellers_by_size():
    assert ch.check_notes(NOTES, "small", NAMES, tellers=1) == ["news: 1 of 8 people tell news, under 2"]
    assert ch.check_notes(NOTES, "city", NAMES * 4, tellers=2) == []


def test_a_hyphenated_name_is_not_found_inside_another():
    assert ch.named("Sells-Dry-Fish-Seller came", ["Sells-Dry-Fish"]) == []
    assert ch.named("Sells-Dry-Fish came", ["Sells-Dry-Fish"]) == ["Sells-Dry-Fish"]


def test_services_by_size():
    assert ch.check_services("town", 22, {"trader-general"}) == ["services: a town of 22 people carries no inn"]
    assert ch.check_services("town", 12, set()) == []
    assert len(ch.check_services("city", 110, {"trader-innkeeper", "trader-general"})) == 4


def test_ties_floor():
    kin = [("a", "parent-of", "b")] * 6
    assert ch.check_ties("town", 22, kin) == ["ties: 0 not of kin for 22 people, under 0.08 a person"]
    assert ch.check_ties("town", 22, kin + [("a", "friend-of", "c"), ("d", "owes", "e")]) == []
    assert ch.check_ties("small", 8, []) == []
