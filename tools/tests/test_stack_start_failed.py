"""A start that never began fails at once, with its reason, instead of a bare 'main menu not reached'."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "infra" / "gpu-box"))
import stack  # noqa: E402


def test_empty_output_names_the_desktop_session():
    with pytest.raises(SystemExit, match="wrote nothing back .desktop session not running"):
        stack.check_start_output("  \n")


def test_no_process_line_raises_with_log_tail():
    out = "START FAILED: the game process never started (no SkyrimSE after 90 s)\n--- C:\\argonia\\logs\\desktop-x.log\nboom\n"
    with pytest.raises(SystemExit) as e:
        stack.check_start_output(out)
    assert "never started" in str(e.value) and "boom" in str(e.value)


def test_passing_output_unchanged():
    stack.check_start_output("card play-newworld; data loaded after 100 s: True; running: True\nMAIN-MENU OK\n")
