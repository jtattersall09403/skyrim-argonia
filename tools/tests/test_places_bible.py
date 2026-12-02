"""The place bible check (tools/places/bible.py): its floors pass Skyrim's own settlements, and each fault fires."""
import json

from tools.places import bible

NAMES = ["Vosh-Leera", "Weeltul", "Mizeera", "Okazhu", "Luxeela", "Tikaasi", "Hokaxu", "Sheeluxa"]


def _bible(**over):
    secs = {s: "Words, after place_note:jal-veesa/faith." for s in bible.SECTIONS}
    secs["The first five minutes"] = "Vosh-Leera turns a Stormhold buyer away at the pool."
    secs["What people talk about"] = "Weeltul says Mizeera smokes the best fish."
    secs.update(over)
    return "# X\n\n" + "\n".join(f"## {k}\n\n{v}\n" for k, v in secs.items())


def test_skyrim_passes_every_floor():
    doc = json.loads(bible.SKYRIM.read_text())
    assert {k: v for k, v in bible.skyrim_faults(doc).items() if v} == {}
    assert len([s for s in doc["settlements"].values() if "LocTypeCity" in s["kind"]]) == 5


def test_a_whole_bible_passes():
    assert bible.check_bible(_bible(), "town", NAMES) == []


def test_missing_section_and_cites():
    text = _bible().replace("## The secret", "## Something else").replace("place_note:jal-veesa/faith", "x")
    faults = bible.check_bible(text, "town", NAMES)
    assert any("The secret" in f for f in faults) and any("cites" in f for f in faults)


def test_arrival_and_talk_must_name_people():
    faults = bible.check_bible(_bible(**{"The first five minutes": "A buyer argues.",
                                         "What people talk about": "Fish."}), "town", NAMES)
    assert len(faults) == 2
    assert bible.check_bible(_bible(**{"The first five minutes": "A buyer argues."}), "small", NAMES[:5]) == []


def test_services_by_size():
    assert bible.check_services("town", 22, {"trader-general"}) == ["services: a town of 22 people carries no inn"]
    assert bible.check_services("town", 12, set()) == []
    assert len(bible.check_services("city", 110, {"trader-innkeeper", "trader-general"})) == 4


def test_ties_floor():
    kin = [("a", "parent-of", "b")] * 6
    assert bible.check_ties("town", 22, kin) == ["ties: 0 not of kin for 22 people, under 0.08 a person"]
    assert bible.check_ties("town", 22, kin + [("a", "friend-of", "c"), ("d", "owes", "e")]) == []
    assert bible.check_ties("small", 8, []) == []


def test_restating_the_record_fails_but_news_may_retell():
    note = "The town is quiet and its own wardens patrol the road by night."
    text = _bible(**{"The made place": "The town is quiet and its own wardens patrol the road (place_note:x/dangers)."})
    assert any("restates" in f for f in bible.check_bible(text, "town", NAMES, [note]))
    told = _bible(**{"What people talk about": "- Weeltul: the town is quiet and its own wardens patrol the road.\n"
                                               "- Mizeera: fish."})
    assert not any("restates" in f for f in bible.check_bible(told, "town", NAMES, [note]))
