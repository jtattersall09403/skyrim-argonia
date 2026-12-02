"""tools/ingame/hand.sh: one action per call, parameter names passed bare and values quoted for PowerShell, and a
refusal while a person is connected to the play machine (a stream client, not the traffic test)."""
import os
import stat
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HAND = REPO / "tools/ingame/hand.sh"


def fake_run(tmp_path, clients=""):
    log = tmp_path / "calls.log"
    run = tmp_path / "run.sh"
    run.write_text(f"""#!/usr/bin/env bash
echo "$*" >> {log}
case "$1" in
  ps) printf '%s\\r\\n' "{clients}" ;;
  get) touch "$3" ;;
esac
""")
    run.chmod(run.stat().st_mode | stat.S_IEXEC)
    return run, log


def call(tmp_path, run, *args):
    env = dict(os.environ, HAND_RUN=str(run), HAND_DIR=str(tmp_path / "shots"))
    return subprocess.run(["bash", str(HAND), *args], env=env, capture_output=True, text=True)


def test_names_bare_values_quoted_and_still_numbered(tmp_path):
    run, log = fake_run(tmp_path)
    r = call(tmp_path, run, "gate", "-Keys", "DOWN,ENTER", "-Console", "player.setpos x -75985|tcl", "-Settle", "2")
    assert r.returncode == 0, r.stderr
    desktop = [l for l in log.read_text().splitlines() if l.startswith("desktop")][0]
    assert "hand.ps1 -Keys 'DOWN,ENTER' -Console 'player.setpos x -75985|tcl' -Settle '2'" in desktop
    assert r.stdout.strip().endswith("001-gate.jpg")
    r2 = call(tmp_path, run, "next", "-Keys", "W")
    assert r2.stdout.strip().endswith("002-next.jpg")


def test_quote_in_value_is_doubled(tmp_path):
    run, log = fake_run(tmp_path)
    call(tmp_path, run, "say", "-Type", "it's")
    assert "-Type 'it''s'" in log.read_text()


def test_refuses_when_a_client_is_connected(tmp_path):
    run, log = fake_run(tmp_path, clients="moonlight-web")
    r = call(tmp_path, run, "x", "-Keys", "ENTER")
    assert r.returncode == 3 and "refused" in r.stderr
    assert "desktop" not in log.read_text()
