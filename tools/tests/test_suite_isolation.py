"""A unit test reads nothing of what the machine is doing now (red-c1c530: the blackout switch on the machine made
the rebuild's checks skip inside its tests; the heavy admission the suite runs under made the lock's tests no-ops)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tooling"))
import blackout  # noqa: E402


def test_the_suite_reads_a_blackout_switch_of_its_own_that_never_exists():
    assert not blackout.switch().exists()
    assert blackout.switch() != blackout.state() / "blackout"


def test_the_suite_holds_no_admission_of_the_run_it_is_under():
    assert "ARGONIA_HEAVY_HELD" not in os.environ and "ARGONIA_WORLD_GRANT" not in os.environ
