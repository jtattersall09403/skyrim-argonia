"""infra/gpu-box/carry_plugin.sh with the play machine and the build stood in for: what it sends, where, and that
his own Saves folder is never a destination."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SH = REPO / "infra/gpu-box/carry_plugin.sh"


def fake(tmp_path, state=None):
    log = tmp_path / "calls.txt"
    run = tmp_path / "run.sh"
    run.write_text(f"""#!/usr/bin/env bash
echo "$*" >> {log}
case "$1" in
  ps) case "$2" in *Get-ChildItem*apply*) echo ArgoniaCarry-apply-1.log ;; *Get-ChildItem*) echo ArgoniaCarry-20261215T000000Z.json ;; esac ;;
  get) case "$2" in *.json) cp {tmp_path}/state-src.json "$3" ;; *.log) printf 'PASS a\\nPASS b\\nFAIL c\\n' > "$3" ;; esac ;;
esac
""")
    build = tmp_path / "build.sh"
    build.write_text(f"#!/usr/bin/env bash\necho \"build $SKSE_TARGET $*\" >> {log}\n")
    for f in (run, build):
        f.chmod(0o755)
    home = tmp_path / "carry"
    (home / "saves").mkdir(parents=True)
    (home / "saves/Autosave1_x_20261213164328_5_1.ess").write_bytes(b"ess")
    (home / "saves/Autosave1_x_20261213164328_5_1.skse").write_bytes(b"co")
    if state:
        (tmp_path / "state-src.json").write_text(json.dumps(state))
    env = {**os.environ, "CARRY_RUN": str(run), "CARRY_BUILD": str(build), "CARRY_HOME": str(home)}
    return env, log, home


def go(env, *a):
    return subprocess.run(["bash", str(SH), *a], capture_output=True, text=True, env=env)


def test_capture_builds_alone_and_puts_the_copy_in_the_machines_folder(tmp_path):
    env, log, _ = fake(tmp_path)
    r = go(env, "capture")
    assert r.returncode == 0, r.stderr
    calls = log.read_text()
    assert "build ArgoniaCarry build" in calls
    assert "ArgoniaMachineSaves/" in calls and "derived-hand" in calls
    assert "Skyrim Special Edition/Saves" not in calls and "Edition\\Saves" not in calls


def test_fetch_apply_and_log(tmp_path):
    from tools.tests.test_savecarry import sample_state
    env, log, home = fake(tmp_path, state=sample_state(tmp_path))
    assert go(env, "fetch").returncode == 0
    r = go(env, "apply")
    assert r.returncode == 0, r.stderr + r.stdout
    assert (home / "apply.txt").read_text().splitlines()[-1] == "save ArgoniaCarry-replayed"
    assert "ArgoniaCarry/" in log.read_text()
    r = go(env, "log")
    assert "2 read back as captured, 1 not" in r.stdout


def test_capture_without_a_copy_says_so(tmp_path):
    env, _, home = fake(tmp_path)
    for f in (home / "saves").iterdir():
        f.unlink()
    r = go(env, "capture")
    assert r.returncode == 1 and "no copy of his save" in r.stderr
