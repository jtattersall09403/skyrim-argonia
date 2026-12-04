"""Gates and test runs take turns for the processors (tooling/cpu_turn.py)."""
import os
import subprocess
import sys
import time
from pathlib import Path

TOOLING = Path(__file__).resolve().parents[1]
HOLD = ("import sys, time; sys.path.insert(0, sys.argv[1]); import cpu_turn\n"
        "with cpu_turn.turn(sys.argv[2], poll=0.1):\n"
        "    open(sys.argv[3], 'a').write(sys.argv[2] + '\\n')\n"
        "    while sys.argv[4] == 'hold' and not __import__('os').path.exists(sys.argv[3] + '.go'): time.sleep(0.05)\n")


def _start(tmp, name, hold, landing=False):
    env = {k: v for k, v in os.environ.items() if k not in ("CPU_TURN_HELD", "LANE_LANDING")}
    env |= {"CPU_TURN_DIR": str(tmp / "locks"), "CPU_TURN_SLOTS": "2", **({"LANE_LANDING": "1"} if landing else {})}
    return subprocess.Popen([sys.executable, "-c", HOLD, str(TOOLING), name, str(tmp / "order"), str(hold)],
                            env=env, stderr=subprocess.PIPE, text=True)


def _until(tmp, n):
    for _ in range(200):
        if (tmp / "order").exists() and len((tmp / "order").read_text().split()) >= n:
            return
        time.sleep(0.05)


def test_a_run_inside_a_turn_takes_none(tmp_path, monkeypatch):
    sys.path.insert(0, str(TOOLING))
    import cpu_turn
    monkeypatch.setenv("CPU_TURN_HELD", "1")
    monkeypatch.setattr(cpu_turn, "D", str(tmp_path / "none"))
    with cpu_turn.turn("nested"):
        pass
    assert not (tmp_path / "none").exists()
