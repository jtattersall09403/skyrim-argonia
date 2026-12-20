"""The quest check builds only the places a quest change reaches (tooling/quest_places.py)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("qp", Path(__file__).resolve().parents[1] / "quest_places.py")
qp = importlib.util.module_from_spec(spec); spec.loader.exec_module(qp)


def test_a_changed_record_reaches_only_the_places_its_placements_point_at(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rec = tmp_path / "newworld/story/quests/main/q.yaml"; rec.parent.mkdir(parents=True)
    rec.write_text("placements:\n- ref: a\n  anchor: {place: gideon, rule: navmesh}\n"
                   "- ref: b\n  formKey: 'helstrom:ref:X/King of the Murkmire.esp:84072C'\n"
                   "- ref: c\n  formKey: 0C3C9F:Skyrim.esm\n")
    got = qp.quest_places(["newworld/story/quests/main/q.yaml\n", "newworld/places/p1/quests.jsonl\n",
                           "newworld/places/p2/land.jsonl\n", "tools/x.py\n"])
    assert got == ["gideon", "helstrom", "p1"]
