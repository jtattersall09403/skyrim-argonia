import json
import subprocess
import sys
import pytest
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


def test_a_mark_commits_in_the_main_tree_and_leaves_a_worktree_to_the_lane(tmp_path, monkeypatch, capsys):
    runs = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: runs.append(cmd) or subprocess.CompletedProcess(cmd, 0, "", ""))
    main_tree, wt = tmp_path / "main", tmp_path / "wt"
    (main_tree / ".git").mkdir(parents=True)
    wt.mkdir()
    (wt / ".git").write_text("gitdir: elsewhere")          # a worktree's .git is a file
    assert W.commit_mark("x start", ["docs/work-status.jsonl"], main_tree) is True
    assert runs[0][0].endswith("tooling/lane_commit.sh") and runs[0][-1] == "docs/work-status.jsonl"
    assert runs[0][2] == "work status: x start"
    assert W.commit_mark("x start", ["docs/work-status.jsonl"], wt) is False
    assert len(runs) == 1 and "commit it with the lane" in capsys.readouterr().out


def test_a_failed_commit_prints_the_cure_and_does_not_raise(tmp_path, monkeypatch, capsys):
    (tmp_path / ".git").mkdir()
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(cmd, 1, "", "dirty"))
    assert W.commit_mark("x done", ["docs/work-status.jsonl"], tmp_path) is False
    out = capsys.readouterr().out
    assert "not committed" in out and "lane_commit.sh -m" in out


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


def test_a_film_ask_has_filmed_and_published_steps(tmp_path):
    (tmp_path / "docs").mkdir()
    W.add_ask("ask:film", "the next film", ["filmed", "published"], "chat 2026-12-11", tmp_path)
    its = {i["id"]: i for i in W.P.ask_items(tmp_path)}
    assert list(its) == ["ask:film:filmed", "ask:film:published"]
    assert not any(i["check"] or i["needs"] for i in its.values())   # no game check, no landing step to wait on


def test_a_dropped_item_leaves_the_pile_and_needs_a_reason(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "tooling").mkdir()
    (tmp_path / "tooling" / "work_pile.json").write_text(json.dumps({"categories": [], "groups": [
        {"category": "quest", "each": ["pg01", "pg02"], "steps": [{"id": "station:{x}", "what": "proof {x}"}]}]}))
    assert [i["id"] for i in W.P.load_pile(tmp_path)["items"]] == ["station:pg01", "station:pg02"]
    try:
        W.drop("station:pg01", " ", tmp_path)
        assert False
    except SystemExit:
        pass
    W.drop("station:pg01", "owner, chat 2026-12-07: quest walk is the proof", tmp_path)
    assert [i["id"] for i in W.P.load_pile(tmp_path)["items"]] == ["station:pg02"]


def test_start_takes_a_card_of_the_board_with_who_has_it(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "tooling").mkdir()
    (tmp_path / "tooling" / "work_pile.json").write_text(json.dumps({"categories": [], "groups": []}))
    W.add_ask("homes", "homes open by day", ["landed", "seen"], "chat", tmp_path)
    (tmp_path / "docs" / "owner-items.jsonl").write_text(json.dumps(
        {"kind": "item", "issue": W.P.ISSUE, "k": 31, "item": "doors", "state": "doing"}) + "\n")
    pl = tmp_path / "newworld" / "places" / "pl"
    pl.mkdir(parents=True)
    (pl / "walk-faults.jsonl").write_text(json.dumps({"id": "F039", "state": "open", "log": []}) + "\n")
    for card in ("ask:homes", "118.31", "fault:pl:F039", "ask:homes:landed"):
        row = W.mark(card, "start", "", tmp_path, by="the Helstrom agent")
        assert row["by"] == "the Helstrom agent" and row["state"] == "start"
    assert row["item"] == "ask:homes:landed"
    assert json.loads((tmp_path / "docs" / "work-status.jsonl").read_text().splitlines()[1])["item"] == "item:118.31"
    with pytest.raises(SystemExit):
        W.mark("fault:pl:F999", "start", "", tmp_path, by="x")
    with pytest.raises(SystemExit):
        W.mark("ask:homes", "start", "", tmp_path)


def test_an_owner_item_reopened_by_hand_is_a_walk_reopening(tmp_path, monkeypatch):
    """2026-12-10: `reopen item:118.8` said "no step to open again", so a reopened item stayed "being looked at"."""
    import json as _j
    import work_status as W
    j = tmp_path / "judged.jsonl"
    monkeypatch.setenv("WALK_JUDGED", str(j))
    assert W.reopen("item:118.8", "one way in of nine") == ["item:118.8"]
    row = _j.loads(j.read_text())
    assert row["card"] == "item:118.8" and row["verdict"] == "reopen"
