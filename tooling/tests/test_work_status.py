import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import work_status as W  # noqa: E402


def test_tools_mark_each_quest_once_and_pass_unknown_ones(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    pile = {"items": [{"id": "quest:MN01:built"}, {"id": "quest:MN02:built"}, {"id": "quest:MN01:deployed"}]}
    monkeypatch.setattr(W.P, "load_pile", lambda repo: pile)
    monkeypatch.setattr(W.P, "pile_done", lambda repo, p: {"quest:MN02:built": 1.0})
    runs = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: runs.append(cmd))
    got = W.mark_quests("built", ["quest.main.mn01", "quest.main.mn02", "quest.main.mn99"], "plugin.sh quests", tmp_path)
    assert got == ["quest:MN01:built"]
    rows = [json.loads(x) for x in (tmp_path / "docs" / "work-status.jsonl").read_text().splitlines()]
    assert [(r["item"], r["state"]) for r in rows] == [("quest:MN01:built", "done")]
    assert len(runs) == 1 and runs[0][-1] == "docs/work-status.jsonl"
