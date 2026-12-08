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
