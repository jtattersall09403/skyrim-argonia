"""Gates and test runs take turns for the processors (tooling/cpu_turn.py)."""
import os
import subprocess
import sys
import time
from pathlib import Path

TOOLING = Path(__file__).resolve().parents[1]
FULL = str(os.cpu_count() or 4)   # every core measured busy
HOLD = ("import sys, time; sys.path.insert(0, sys.argv[1]); import cpu_turn\n"
        "with cpu_turn.turn(sys.argv[2], poll=0.1):\n"
        "    open(sys.argv[3], 'a').write(sys.argv[2] + '\\n')\n"
        "    while sys.argv[4] == 'hold' and not __import__('os').path.exists(sys.argv[3] + '.go'): time.sleep(0.05)\n")


def _start(tmp, name, hold, landing=False, busy="0"):
    env = {k: v for k, v in os.environ.items() if k not in ("CPU_TURN_HELD", "CPU_TURN_OFF", "LANE_LANDING")}
    env |= {"CPU_TURN_DIR": str(tmp / "locks"), "ARGONIA_BUSY_CORES": busy, **({"LANE_LANDING": "1"} if landing else {})}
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


def _order(tmp):
    return (tmp / "order").read_text().split() if (tmp / "order").exists() else []


def test_a_run_alone_always_starts_even_when_every_core_is_busy(tmp_path):
    p = _start(tmp_path, "alone", "nohold", busy=FULL)
    assert p.wait(20) == 0 and _order(tmp_path) == ["alone"]


def test_a_second_run_waits_for_room_and_runs_when_cores_are_free(tmp_path):
    a = _start(tmp_path, "a", "hold", busy="0")
    _until(tmp_path, 1)
    b = _start(tmp_path, "b", "nohold", busy="0")     # room measured: starts beside a
    assert b.wait(20) == 0
    c = _start(tmp_path, "c", "nohold", busy=FULL)     # no room: waits behind a
    time.sleep(1.5)
    assert c.poll() is None and _order(tmp_path) == ["a", "b"]
    (tmp_path / "order.go").write_text("")            # a ends: c is then alone and starts
    assert c.wait(20) == 0 and a.wait(20) == 0
    assert _order(tmp_path) == ["a", "b", "c"]


def test_a_landing_goes_first_and_nobody_starves(tmp_path):
    a = _start(tmp_path, "a", "hold", busy=FULL)
    _until(tmp_path, 1)
    lane = _start(tmp_path, "lane", "nohold", busy=FULL)
    time.sleep(0.5)
    landing = _start(tmp_path, "landing", "nohold", landing=True, busy=FULL)
    time.sleep(1.0)
    (tmp_path / "order.go").write_text("")
    for p in (a, landing, lane):
        assert p.wait(30) == 0
    assert _order(tmp_path) == ["a", "landing", "lane"]


def test_low_priority_work_does_not_make_a_normal_run_wait(tmp_path, monkeypatch):
    sys.path.insert(0, str(TOOLING))
    import cpu_turn
    asked = []
    monkeypatch.delenv("CPU_TURN_HELD", raising=False)
    monkeypatch.delenv("CPU_TURN_OFF", raising=False)
    monkeypatch.setattr(cpu_turn, "D", str(tmp_path))
    monkeypatch.setattr(cpu_turn.cpu_room, "fits", lambda reserved, nice_free=False: asked.append(nice_free) or True)
    other = cpu_turn._held
    monkeypatch.setattr(cpu_turn, "_held", lambda kind: [{"at": 0, "what": "x"}] if kind == "cpu.run." else other(kind))
    for nice in (0, 10):
        monkeypatch.setattr(cpu_turn.os, "nice", lambda _by, n=nice: n)
        with cpu_turn.turn("a test"):
            pass
    assert asked == [True, False]
