"""The board makes itself again on every event and wakes nobody (tooling/board_refresh.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import board_refresh as B  # noqa: E402


def _setup(tmp_path, monkeypatch):
    out, state = tmp_path / "out", tmp_path / "state"
    out.mkdir()
    src = tmp_path / "board-src.json"
    monkeypatch.setenv("BOARD_OUT", str(out))
    monkeypatch.setattr(B, "QUIET", 0.0)
    monkeypatch.setattr(B, "STATE", state)
    monkeypatch.setattr(B, "LOCK", state / "lock")
    monkeypatch.setattr(B, "DIRTY", state / "dirty")
    monkeypatch.setenv("BOARD_CMD", f"cp {src} {out / 'board.json'}")
    return src, state


def test_the_board_is_made_at_a_mark_and_the_lead_is_never_woken(tmp_path, monkeypatch):
    """The tick clerk publishes the board at each run; a wake named a folder the lead cannot attach files from."""
    src, state = _setup(tmp_path, monkeypatch)
    for h in ("a", "b"):
        src.write_text(json.dumps({"headline": h}))
        assert B.run() == 0
        assert json.loads((tmp_path / "out" / "board.json").read_text())["headline"] == h
    assert not (state / "agent-wake-pending").exists()


def test_a_poke_inside_a_test_run_does_nothing(tmp_path, monkeypatch):
    _, state = _setup(tmp_path, monkeypatch)
    assert B.poke("x") == 0 and not state.exists()


def test_the_board_goes_to_a_folder_no_session_owns(tmp_path, monkeypatch):
    """A past session's scratchpad is nobody's folder: the board is written where no session owns."""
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
    assert B.run() == 0 and made == [1]
