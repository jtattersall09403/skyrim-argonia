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


def test_an_ask_enters_the_pile_with_its_steps_and_is_counted(tmp_path):
    (tmp_path / "docs").mkdir()
    W.add_ask("ask:homes", "homes open by day", ["landed", "deployed", "seen"], "chat 2026-12-06", tmp_path,
              at="2026-12-06T08:00:00Z")
    W.add_ask("tidy", "a small ask", ["landed"], "issue #1 item 2", tmp_path)
    try:
        W.add_ask("homes", "again", ["landed"], "x", tmp_path)
        raise AssertionError("a repeated slug must be refused")
    except SystemExit:
        pass
    its = {i["id"]: i for i in W.P.ask_items(tmp_path)}
    assert list(its) == ["ask:homes:landed", "ask:homes:deployed", "ask:homes:seen", "ask:tidy:landed"]
    assert [its[k]["like"] for k in list(its)[:3]] == [None, "with_deploy", "per_check"]   # landing has no measured kind
    assert all(i["category"] == "ask" for i in its.values()) and its["ask:homes:landed"]["added"] > 0
