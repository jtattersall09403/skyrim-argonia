import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("quest_places", Path(__file__).parents[2] / "tooling/quest_places.py")
qp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qp)


def test_only_files_a_quest_reads_make_a_place_count():
    paths = ["newworld/places/helstrom/walk.jsonl", "newworld/places/helstrom/place.json",
             "newworld/places/outpost-m13-m65/spaces/AshgateHut/refs.jsonl", "newworld/story/quests/main/mn01.yaml",
             "newworld/places/jal-veesa/quests.jsonl"]
    assert qp.quest_places(paths) == ["jal-veesa", "outpost-m13-m65"]


def test_no_place_file_no_place():
    assert qp.quest_places(["tools/questform/compile.py"]) == []


def test_a_record_placing_into_a_place_with_no_draft_counts_only_the_drafted_places(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rec = Path("newworld/story/quests/main/mn99.yaml")
    rec.parent.mkdir(parents=True)
    rec.write_text("placements:\n- anchor: {place: drafted}\n- anchor: {place: undrafted-ruin}\n")
    Path("newworld/places/drafted").mkdir(parents=True)
    Path("newworld/places/drafted/place.json").write_text("{}")
    assert qp.quest_places([str(rec)]) == ["drafted"]
