"""The board makes itself again on every event and wakes the lead once a burst (tooling/board_refresh.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import board_refresh as B  # noqa: E402


def _setup(tmp_path, monkeypatch, every="0"):
    out, state = tmp_path / "out", tmp_path / "state"
    out.mkdir()
    src = tmp_path / "board-src.json"
    monkeypatch.setattr(B, "OUT", out)
    monkeypatch.setattr(B, "STATE", state)
    monkeypatch.setattr(B, "LOCK", state / "lock")
    monkeypatch.setattr(B, "DIRTY", state / "dirty")
    monkeypatch.setattr(B, "LAST", state / "last.json")
    monkeypatch.setattr(B, "WAKE_EVERY", float(every))
    monkeypatch.setenv("BOARD_CMD", f"cp {src} {out / 'board.json'}")
    return src, state


def _wakes(state):
    p = state / "agent-wake-pending"
    return [x for x in p.read_text().splitlines() if "board changed" in x] if p.exists() else []


def test_a_change_wakes_once_and_the_same_board_wakes_no_one(tmp_path, monkeypatch):
    src, state = _setup(tmp_path, monkeypatch)
    src.write_text(json.dumps({"as_of": "2026-12-07T20:00:00Z", "headline": "1 not started"}))
    assert B.run() == 0 and len(_wakes(state)) == 1
    src.write_text(json.dumps({"as_of": "2026-12-07T20:05:00Z", "headline": "1 not started"}))   # time alone
    assert B.run() == 0 and len(_wakes(state)) == 1
    src.write_text(json.dumps({"as_of": "2026-12-07T20:06:00Z", "headline": "0 not started"}))
    assert B.run() == 0 and len(_wakes(state)) == 2
    assert "pp-board.json" in _wakes(state)[-1]


def test_a_burst_waits_and_ends_in_one_wake_for_its_last_board(tmp_path, monkeypatch):
    src, state = _setup(tmp_path, monkeypatch, every="0.3")
    src.write_text(json.dumps({"headline": "a"}))
    B.run()
    src.write_text(json.dumps({"headline": "b"}))      # within the wait: the runner waits it out, then wakes
    assert B.run() == 0
    assert len(_wakes(state)) == 2
    assert json.loads((tmp_path / "out" / "board.json").read_text())["headline"] == "b"


def test_a_poke_inside_a_test_run_does_nothing(tmp_path, monkeypatch):
    _, state = _setup(tmp_path, monkeypatch)
    assert B.poke("x") == 0 and not state.exists()
