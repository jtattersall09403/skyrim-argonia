"""No compile reaches the play machine while a walk is live (2026-12-09 17:35: Papyrus compiled there mid-walk): the
compile is refused, nothing sent, and the lane check says it is owed without failing the lane. Live is the rule of
tooling/projection.py walk_state: an open step, and the record written within WALK_IDLE_MIN or the play machine up;
an open record hours old with the machine stopped is a walk that ended unended, not live (red-be2414)."""
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SH = ROOT / "infra" / "gpu-box" / "records_jobs.sh"


def _run(tmp_path, live, check_only, updated=None):
    st = tmp_path / "state"
    (st / "walk-session").mkdir(parents=True, exist_ok=True)
    steps = [{"n": 1, "card": "ask:a", "state": "todo" if live else "seen"}]
    updated = updated or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (st / "walk-session" / "record.json").write_text(json.dumps({"session": "s", "steps": steps, "updated": updated}))
    # the play machine read as stopped, never asked
    bin_ = tmp_path / "bin"
    bin_.mkdir(exist_ok=True)
    (bin_ / "aws").write_text("#!/bin/sh\necho stopped\n")
    (bin_ / "aws").chmod(0o755)
    env = {**os.environ, "ARGONIA_STATE": str(st), "HOME": os.environ.get("HOME", ""),
           "PATH": f"{bin_}:{os.environ['PATH']}"}
    if check_only:
        env["PAPYRUS_CHECK_ONLY"] = "1"
    # one script of our own, its text unique, so the stamp is never a compiled one's (out/gpu is shared)
    src = tmp_path / "x.psc"
    src.write_text(f"Scriptname X\n; {time.time_ns()}\n")
    return subprocess.run(["bash", str(SH), "papyrus", str(src)], capture_output=True, text=True, env=env, timeout=60)


def test_the_lane_checks_view_while_a_walk_is_live_is_owed_not_red(tmp_path):
    r = _run(tmp_path, live=True, check_only=True)
    assert r.returncode == 5 and "a walk is live: compile after it ends" in r.stdout
    r = _run(tmp_path, live=False, check_only=True)
    assert r.returncode == 1 and "owed" in r.stdout


def test_an_open_record_hours_old_with_the_machine_stopped_is_not_live(tmp_path):
    r = _run(tmp_path, live=True, check_only=True, updated="2026-12-12T05:09:17Z")
    assert r.returncode == 1 and "walklist end" in r.stderr


def test_the_compile_itself_sends_nothing_while_a_walk_is_live(tmp_path):
    r = _run(tmp_path, live=True, check_only=False)
    assert r.returncode == 5 and "nothing sent" in r.stderr


def test_the_land_gate_reads_the_refusal_as_owed():
    s = (ROOT / "tooling" / "land_gate.py").read_text()
    assert "PAPYRUS_WALK_LIVE = 5" in s and "r.returncode == PAPYRUS_WALK_LIVE" in s
