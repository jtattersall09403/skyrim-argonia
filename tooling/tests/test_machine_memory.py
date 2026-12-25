"""The build machine's memory as the tick reads it, the lane check's budget under load, and keep-busy's quiet test."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tooling"))
import machine_memory as MM  # noqa: E402
import land_gate  # noqa: E402

GB = 2**30


def test_a_big_process_outside_the_admission_is_listed_with_its_lane_and_one_inside_is_not():
    """2026-12-15: scratch scripts of 1.2 to 1.9 GB ran with the venv python outside any admission, unseen."""
    procs = {
        10: {"ppid": 1, "rss": 2 * GB, "args": "/v/bin/python proto.py", "cwd": "/home/u/.argonia/scratch/relief"},
        20: {"ppid": 1, "rss": 1 * GB, "args": "python3 heavy_lock.py run -- x", "cwd": "/w"},
        21: {"ppid": 20, "rss": 3 * GB, "args": "dotnet tool.dll", "cwd": "/x/.claude/worktrees/lane-a"},
        30: {"ppid": 1, "rss": 1 * GB, "args": "python -m tools.places interiors helstrom check", "cwd": "/x/.claude/worktrees/lane-b"},
        40: {"ppid": 1, "rss": 0.2 * GB, "args": "small", "cwd": "/"},
        50: {"ppid": 1, "rss": 1 * GB, "args": "python -m tools.places studio --port 8765", "cwd": "/home/u/skyrim-argonia"},
    }
    out = MM.bypass(procs, inside={20})
    assert len(out) == 2
    assert "pid 10" in out[0] and "scratch relief" in out[0]
    assert "pid 30" in out[1] and "worktree lane-b" in out[1]


def test_the_memory_reading_ranks_families_by_peak_times_runs_and_says_what_grew():
    est = {"look daemon helstrom": [4.0, 4.1], "look daemon jal-veesa": [3.0], "places rulings": [0.05] * 5,
           "places interiors helstrom check": [0.6, 0.6, 0.6, 8.1, 8.0], "cold once": [0.6, 0.6, 0.95], "_n": {"places rulings": 400, "look daemon helstrom": 10}}
    lines, grown, newest = MM.memory(est, {"look daemon": {"date": "2026-12-15"}}, {"places interiors helstrom check": 0.6, "cold once": 0.6})
    assert lines[0].startswith(" 1. look daemon") and "optimised 2026-12-15" in lines[0]
    assert "places interiors" in lines[1] and "places rulings" in lines[2] and "NOT YET OPTIMISED" in lines[2]   # 24 > 20
    assert grown == ["grew since the last reading: places interiors helstrom check 0.60 -> 8.00 GB"]


def test_a_steps_budget_is_processor_seconds_and_a_step_that_only_waits_is_stopped_as_hung():
    """2026-12-15: the lane check's tests missed their 120 s of wall time at 189 s under load 28 to 45 on 4 cores, and
    again at load 3 on a test file that waits 78 s on 2 s of processor."""
    wait = [sys.executable, "-c", "import time; time.sleep(3)"]
    burn = [sys.executable, "-c", "import time; t = time.time()\nwhile time.time() - t < 6: pass"]
    assert land_gate.step("t", wait, "cure", budget=1, share=lambda: 1.0)         # 3 s of waiting is no processor
    assert not land_gate.step("t", burn, "cure", budget=1, share=lambda: 0.1)     # over 1 s of processor, whatever the load
    assert not land_gate.step("t", wait, "cure", budget=1, share=lambda: 2.0)     # hung: 4 budgets of fair wall time
    assert land_gate.fair_share(load=40.0, cores=4) == 0.1 and land_gate.fair_share(load=2.0, cores=4) == 1.0


def test_keep_busy_reads_the_machines_use_between_two_reads():
    spec = importlib.util.spec_from_file_location("keep_busy", ROOT / "infra" / "build-vm" / "keep-busy.py")
    kb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kb)
    assert kb.machine_pct((1000, 900), (2000, 1850)) == 5.0
    assert kb.machine_pct((1000, 900), (1000, 900)) == 0.0


def test_a_family_measured_with_no_cut_is_never_called_optimised(tmp_path, monkeypatch):
    import json
    import machine_memory as M
    src = open(M.__file__).read()
    assert '"cut") is False' in src and "measured, no cut found" in src
    rows = json.loads((M.OPTIMISED).read_text())
    assert rows["many"].get("cut") is False
