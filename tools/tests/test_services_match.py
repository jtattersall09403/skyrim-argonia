"""The services match: a person's service detail must read word for word as the record's give at its seq."""
import json

from tools.places import services_match as S


def _place(tmp_path, detail):
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    (tmp_path / "newworld/story/data/db").mkdir(parents=True)
    (tmp_path / "newworld/story/data/db/place_give.jsonl").write_text(json.dumps(
        {"place_id": "p", "seq": 3, "give_kind_id": "communion", "detail": "the Hist's communion of Cleanse"}) + "\n")
    (tmp_path / "newworld/places/p/people.jsonl").write_text(json.dumps(
        {"id": "p.a", "role": "tree-minder", "services": [{"seq": 3, "kind": "communion", "detail": detail}]}) + "\n")


def test_a_reworded_give_left_behind_is_a_problem(tmp_path):
    _place(tmp_path, "the Hist's communion: Cleanse")
    assert len(S.problems(root=tmp_path)) == 1


def test_the_same_words_pass(tmp_path):
    _place(tmp_path, "the Hist's communion of Cleanse")
    assert S.problems(root=tmp_path) == []


def _trader(tmp_path, said):
    (tmp_path / "newworld/places/q").mkdir(parents=True, exist_ok=True)
    (tmp_path / "newworld/story/data/db").mkdir(parents=True, exist_ok=True)
    (tmp_path / "newworld/story/data/db/place_give.jsonl").write_text(json.dumps(
        {"place_id": "q", "seq": 0, "give_kind_id": "trader-blacksmith", "detail": "smith"}) + "\n", encoding="utf-8")
    smith = {"id": "q.SMITH", "name": "Meshu-Ka", "services": [{"seq": 0, "kind": "trader-blacksmith", "detail": "smith"}],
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
