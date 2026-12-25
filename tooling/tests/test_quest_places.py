"""The quest check builds only the places a quest change reaches (tooling/quest_places.py)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("qp", Path(__file__).resolve().parents[1] / "quest_places.py")
qp = importlib.util.module_from_spec(spec); spec.loader.exec_module(qp)


def test_a_changed_record_reaches_only_the_places_its_placements_point_at(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for p in ("gideon", "helstrom"):   # drafted: a record's placement at a place with no draft counts for nothing
        (tmp_path / "newworld/places" / p).mkdir(parents=True)
        (tmp_path / "newworld/places" / p / "place.json").write_text("{}")
    rec = tmp_path / "newworld/story/quests/main/q.yaml"; rec.parent.mkdir(parents=True)
    rec.write_text("placements:\n- ref: a\n  anchor: {place: gideon, rule: navmesh}\n"
                   "- ref: b\n  formKey: 'helstrom:ref:X/King of the Murkmire.esp:84072C'\n"
                   "- ref: c\n  formKey: 0C3C9F:Skyrim.esm\n")
    got = qp.quest_places(["newworld/story/quests/main/q.yaml\n", "newworld/places/p1/quests.jsonl\n",
                           "newworld/places/p2/land.jsonl\n", "tools/x.py\n"])
    assert got == ["gideon", "helstrom", "p1"]


def test_the_places_of_a_quest_not_built_yet_count_once_all_are_drafted(tmp_path, monkeypatch):
    """`used`: a quest with form ids, or one whose every place is drafted; never one that waits on a place."""
    monkeypatch.chdir(tmp_path)
    recs = tmp_path / "newworld/story/quests/main"; recs.mkdir(parents=True)
    for q, at in (("built", ["old"]), ("next", ["thorn", "ysan"]), ("waits", ["thorn", "toklea"])):
        (recs / f"{q}.yaml").write_text(f"id: quest.main.{q}\nplacements:\n" + "".join(
            f"- ref: r{i}\n  anchor: {{place: {p}}}\n" for i, p in enumerate(at)))
    for p in ("old", "thorn", "ysan", "farm"):
        (tmp_path / "newworld/places" / p).mkdir(parents=True)
        (tmp_path / "newworld/places" / p / "place.json").write_text("{}")
    assert qp.used("quest.main.built/x") == ["old", "thorn", "ysan"]
