"""A walk is ended only with every step judged or skipped, and an open record left hours old with no game running
never reads as a live walk (red-be2414: two steps left todo blocked every Papyrus compile for nine hours)."""
import sys
import time
from pathlib import Path

import pytest

from tools.ingame import walklist as W
from tools.ingame import walkrecord as R

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tooling"))
import projection as P  # noqa: E402


def _card(cid):
    return {"card": cid, "kind": "ask", "place": "helstrom", "title": cid, "look": "", "stand": None, "fresh": False}


def _rec(tmp_path, monkeypatch, judged=("ask:a",)):
    monkeypatch.setattr(R, "HOME", tmp_path)
    monkeypatch.setattr(W, "STATE", tmp_path / "state")   # ending a session must never touch the machine's real ask
    rec = R.new("s1", [_card("ask:a"), _card("ask:b")], tmp_path, "abc")
    for s in rec["steps"]:
        if s["card"] in judged:
            s["state"] = "not judgeable"
    R.write(rec)
    return rec


def test_end_refuses_while_a_step_is_todo_and_lists_it(tmp_path, monkeypatch):
    _rec(tmp_path, monkeypatch)
    with pytest.raises(SystemExit) as e:
        W.end()
    assert "1 todo" in str(e.value) and "step 2 ask:b" in str(e.value)
    assert "ended" not in R.read()


def test_end_marks_a_fully_judged_record_ended(tmp_path, monkeypatch):
    _rec(tmp_path, monkeypatch, judged=("ask:a", "ask:b"))
    assert "0 todo" in W.end()
    assert R.read()["ended"]


def test_walk_state_reads_fresh_stale_and_closed():
    t0 = time.time()
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0))
    open_ = {"steps": [{"state": "todo"}], "updated": stamp}
    assert P.walk_state(open_, t0 + 60) == "fresh"
    assert P.walk_state(open_, t0 + (P.WALK_IDLE_MIN + 1) * 60) == "stale"
    assert P.walk_state({"steps": [{"state": "seen"}], "updated": stamp}, t0) == "closed"


def test_end_keeps_an_ask_made_after_the_session_began(tmp_path, monkeypatch):
    """2026-12-19: ending the 16 December session would have wiped his ask of 19 December."""
    state = tmp_path / "state"
    rec = _rec(tmp_path, monkeypatch, judged=("ask:a", "ask:b"))
    W.ask("a later walk")
    a = W.asked()
    a["at"] = "2999-01-01T00:00:00Z"
    (state / "walk-asked.json").write_text(__import__("json").dumps(a))
    W.end()
    assert W.asked() is not None
    a["at"] = rec["started"]
    (state / "walk-asked.json").write_text(__import__("json").dumps(a))
    _rec(tmp_path, monkeypatch, judged=("ask:a", "ask:b"))
    W.end()
    assert W.asked() is None
