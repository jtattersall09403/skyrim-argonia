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
    monkeypatch.setenv("BOARD_OUT", str(out))
    monkeypatch.setattr(B, "QUIET", 0.0)
    monkeypatch.setattr(B, "STATE", state)
    monkeypatch.setattr(B, "LOCK", state / "lock")
    monkeypatch.setattr(B, "DIRTY", state / "dirty")
    monkeypatch.setattr(B, "LAST", state / "last.json")
    monkeypatch.setattr(B, "PENDING", state / "pending")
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


def test_every_verdict_makes_the_board_and_the_lead_is_woken_at_most_once_in_ten_minutes(tmp_path, monkeypatch):
    """2026-12-09: the board woke the lead at every walk verdict, four wakes in twelve minutes."""
    src, state = _setup(tmp_path, monkeypatch, every="600")
    spawned = []
    monkeypatch.setattr(B, "spawn_waker", lambda: spawned.append(1))
    src.write_text(json.dumps({"headline": "a"}))
    B.run()
    assert len(_wakes(state)) == 1                     # the first change wakes at once
    for h in ("b", "c", "d"):                          # three verdicts inside the ten minutes
        src.write_text(json.dumps({"headline": h}))
        assert B.run() == 0
        assert json.loads((tmp_path / "out" / "board.json").read_text())["headline"] == h   # made each time
    assert len(_wakes(state)) == 1 and len(spawned) == 3
    B.waker(wait=False)                                # the wait is out: one wake, for the newest board
    assert len(_wakes(state)) == 2 and not (state / "pending").exists()
    B.waker(wait=False)
    assert len(_wakes(state)) == 2                     # the same board wakes no one


def test_one_pending_waker_never_a_queue(tmp_path, monkeypatch):
    _, state = _setup(tmp_path, monkeypatch, every="600")
    state.mkdir()
    import os
    (state / "pending").write_text(str(os.getpid()))   # a live waker
    started = []
    monkeypatch.setattr(B.subprocess, "Popen", lambda *a, **k: started.append(a))
    B.spawn_waker()
    assert started == []


def test_a_poke_inside_a_test_run_does_nothing(tmp_path, monkeypatch):
    _, state = _setup(tmp_path, monkeypatch)
    assert B.poke("x") == 0 and not state.exists()


def test_the_board_goes_to_a_folder_no_session_owns(tmp_path, monkeypatch):
    """2026-12-23: the wake pointed at a past session's scratchpad, which the next lead could not publish from."""
    monkeypatch.delenv("BOARD_OUT", raising=False)
    monkeypatch.setattr(B, "STATE", tmp_path)
    (tmp_path / "board-publish-dir").write_text("/tmp/x/projection-page\n")
    assert B.out_dir() == Path.home() / ".argonia/scratch/board"


def test_a_burst_of_marks_is_made_once_after_it(tmp_path, monkeypatch):
    src, state = _setup(tmp_path, monkeypatch)
    src.write_text(json.dumps({"headline": "a"}))
    made = []
    real = B.make
    monkeypatch.setattr(B, "make", lambda out: made.append(1) or real(out))
    monkeypatch.setattr(B, "QUIET", 0.3)
    state.mkdir()
    B.DIRTY.write_text("mark")                     # a mark just now: the runner waits for quiet, then makes once
    assert B.run() == 0 and made == [1] and len(_wakes(state)) == 1
    assert "made from origin/main at" in _wakes(state)[0]
