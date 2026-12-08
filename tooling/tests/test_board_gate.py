"""The play machine's update refuses while the board has open cards (tooling/board_gate.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import board_gate as G  # noqa: E402

CARDS = [{"id": "a", "title": "Alpha", "state": "not started"}, {"id": "b", "title": "Beta", "state": "doing"},
         {"id": "c", "title": "Gamma", "state": "done"}, {"id": "d", "title": "Delta", "state": "queued"}]


def test_open_cards_refuse_and_list(tmp_path):
    out = []
    assert G.check(CARDS, log=tmp_path / "l", out=out.append) == 1
    text = "\n".join(out)
    assert "a  Alpha" in text and "b  Beta" in text and "Gamma" not in text and "Delta" not in text
    assert "THEN AFTER THAT" in text and not (tmp_path / "l").exists()


def test_no_open_cards_pass(tmp_path):
    assert G.check(CARDS[2:], log=tmp_path / "l", out=lambda s: None) == 0


def test_owner_said_passes_and_is_logged(tmp_path):
    out = []
    assert G.check(CARDS, "go now", log=tmp_path / "l", today="2026-12-08", out=out.append) == 0
    assert "2026-12-08" in (tmp_path / "l").read_text() and "go now" in out[0]
    assert G.check(CARDS, "  ", log=tmp_path / "l", out=lambda s: None) == 1
