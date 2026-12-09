"""No compile reaches the play machine while a walk is live (2026-12-09 17:35: Papyrus compiled there mid-walk): the
compile is refused, nothing sent, and the lane check says it is owed without failing the lane."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SH = ROOT / "infra" / "gpu-box" / "records_jobs.sh"


def _run(tmp_path, live, check_only):
    st = tmp_path / "state"
    (st / "walk-session").mkdir(parents=True, exist_ok=True)
    steps = [{"card": "ask:a", "state": "todo" if live else "seen"}]
    (st / "walk-session" / "record.json").write_text(json.dumps({"steps": steps}))
    env = {**os.environ, "ARGONIA_STATE": str(st), "HOME": os.environ.get("HOME", "")}
    if check_only:
        env["PAPYRUS_CHECK_ONLY"] = "1"
    # one script of our own so the stamp is never the compiled one's
    src = tmp_path / "x.psc"
    src.write_text("Scriptname X\n")
    return subprocess.run(["bash", str(SH), "papyrus", str(src)], capture_output=True, text=True, env=env, timeout=60)


def test_the_lane_checks_view_while_a_walk_is_live_is_owed_not_red(tmp_path):
    r = _run(tmp_path, live=True, check_only=True)
    assert r.returncode == 5 and "a walk is live: compile after it ends" in r.stdout
    r = _run(tmp_path, live=False, check_only=True)
    assert r.returncode == 1 and "owed" in r.stdout


def test_the_compile_itself_sends_nothing_while_a_walk_is_live(tmp_path):
    r = _run(tmp_path, live=True, check_only=False)
    assert r.returncode == 5 and "nothing sent" in r.stderr


def test_the_land_gate_reads_the_refusal_as_owed():
    s = (ROOT / "tooling" / "land_gate.py").read_text()
    assert "PAPYRUS_WALK_LIVE = 5" in s and "r.returncode == PAPYRUS_WALK_LIVE" in s
