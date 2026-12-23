"""The services match: a person's service refers to the record's give by seq, never copying its words; --fix re-derives."""
import json

from tools.places import services_match as S


def _place(tmp_path, detail=None):
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    (tmp_path / "newworld/story/data/db").mkdir(parents=True)
    (tmp_path / "newworld/story/data/db/place_give.jsonl").write_text(json.dumps(
        {"place_id": "p", "seq": 3, "give_kind_id": "communion", "detail": "the Hist's communion of Cleanse"}) + "\n")
    (tmp_path / "newworld/places/p/people.jsonl").write_text(json.dumps(
        {"id": "p.a", "role": "tree-minder", "services": [{"seq": 3, "kind": "communion", **({"detail": detail} if detail else {})}]}) + "\n")


def test_a_copy_of_the_gives_words_is_a_problem_and_fix_reduces_it_to_the_reference(tmp_path, monkeypatch):
    _place(tmp_path, "the Hist's communion: Cleanse")
    bad = S.problems(root=tmp_path)
    assert len(bad) == 1 and "p.a" in bad[0] and "seq, never copied" in bad[0], bad
    monkeypatch.setattr("tools.places.draft.people.routes_of", lambda pid: {})
    assert S.fix(root=tmp_path) == ["newworld/places/p/people.jsonl"]
    row = json.loads((tmp_path / "newworld/places/p/people.jsonl").read_text())
    assert row["services"] == [{"seq": 3, "kind": "communion"}] and S.problems(root=tmp_path) == []


def test_a_reworded_give_leaves_the_reference_standing(tmp_path):
    _place(tmp_path)
    assert S.problems(root=tmp_path) == []
    (tmp_path / "newworld/story/data/db/place_give.jsonl").write_text(json.dumps(
        {"place_id": "p", "seq": 3, "give_kind_id": "communion", "detail": "the Hist's communion, newly worded"}) + "\n")
    assert S.problems(root=tmp_path) == []


def _trader(tmp_path, said):
    (tmp_path / "newworld/places/q").mkdir(parents=True, exist_ok=True)
    (tmp_path / "newworld/story/data/db").mkdir(parents=True, exist_ok=True)
    (tmp_path / "newworld/story/data/db/place_give.jsonl").write_text(json.dumps(
        {"place_id": "q", "seq": 0, "give_kind_id": "trader-blacksmith", "detail": "smith"}) + "\n", encoding="utf-8")
    smith = {"id": "q.SMITH", "name": "Meshu-Ka", "services": [{"seq": 0, "kind": "trader-blacksmith"}],
             "routine": [{"start": 8, "hours": 12, "kind": "work", "at": {"space": "Smithy"}},
                         {"start": 20, "hours": 1, "kind": "work", "at": {"space": "exterior"}}]}
    (tmp_path / "newworld/places/q/people.jsonl").write_text(json.dumps(smith) + "\n", encoding="utf-8")
    (tmp_path / "newworld/story/talk/q").mkdir(parents=True, exist_ok=True)
    (tmp_path / "newworld/story/talk/q/q.SMITH.tsv").write_text(f"talk.services\t{said}\n", encoding="utf-8")


def test_a_trader_who_says_other_hours_than_their_day_fails(tmp_path):
    # F136's landing red: the shop's day is 8 to 20 (the yard forge after it is no trading), the line said until nine
    _trader(tmp_path, "I sell blades at the Market Smithy from eight in the morning until nine at night.")
    bad = S.problems(root=tmp_path)
    assert len(bad) == 1 and "8 to 21" in bad[0] and "8 to 20" in bad[0], bad


def test_a_trader_who_says_their_days_hours_passes(tmp_path):
    _trader(tmp_path, "I sell blades at the Market Smithy from eight in the morning until eight at night.")
    assert S.problems(root=tmp_path) == []


def test_a_travel_operator_with_no_fare_short_line_fails(tmp_path):
    # Tsonac's people landed with a rootworm caller before the line for a player short of the fare was written
    (tmp_path / "newworld/places/r").mkdir(parents=True)
    (tmp_path / "newworld/story/data/db").mkdir(parents=True)
    (tmp_path / "newworld/sources/travel").mkdir(parents=True)
    (tmp_path / "newworld/story/data/db/place_give.jsonl").write_text(json.dumps(
        {"place_id": "r", "seq": 0, "give_kind_id": "rootworm-stop", "detail": "the root landing"}) + "\n")
    (tmp_path / "newworld/places/r/people.jsonl").write_text(json.dumps(
        {"id": "r.A", "name": "Uta-Xeel", "services": [{"seq": 0, "kind": "rootworm-stop"}]}) + "\n")
    f = tmp_path / "newworld/sources/travel/fare_short.json"
    f.write_text(json.dumps({"lines": {}}))
    bad = S.fare_short_missing(json.loads("[" + (tmp_path / "newworld/places/r/people.jsonl").read_text() + "]"), tmp_path)
    assert len(bad) == 1 and "Uta-Xeel" in bad[0], bad
    assert any("no fare-short line" in b for b in S.problems(root=tmp_path))
    f.write_text(json.dumps({"lines": {"r.A": "{fare} gold, or the worm stays down."}}))
    assert not any("fare-short" in b for b in S.problems(root=tmp_path))
