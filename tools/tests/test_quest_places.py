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
