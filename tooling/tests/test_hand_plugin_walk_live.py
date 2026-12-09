"""A restart inside an open walk session starts the game with what the update put on the play machine: nothing is
built or sent (2026-12-09: walk_ready built the hand plugin from main mid-walk, main's C++ did not compile, and the
walk stopped)."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SH = ROOT / "infra" / "gpu-box" / "hand_plugin.sh"


def _run(tmp_path, live, allow=False):
    st = tmp_path / "state"
    (st / "walk-session").mkdir(parents=True, exist_ok=True)
    (st / "walk-session" / "record.json").write_text(json.dumps({"steps": [{"card": "a", "state": "todo" if live else "seen"}]}))
    fake = tmp_path / "run.sh"
    fake.write_text("#!/bin/bash\n[ \"$1\" = ps ] && echo old-stamp\n")
    fake.chmod(0o755)
    build = tmp_path / "build.sh"
    build.write_text("#!/bin/bash\necho BUILT >> " + str(tmp_path / "built") + "\nexit 1\n")
    build.chmod(0o755)
    env = {**os.environ, "ARGONIA_STATE": str(st), "HAND_RUN": str(fake), "HAND_BUILD": str(build),
           "ARGONIA_SKSE_PACK_SHA": "x" * 64}
    if allow:
        env["HAND_ALLOW_BUILD"] = "1"
    return subprocess.run(["bash", str(SH)], capture_output=True, text=True, env=env, timeout=60)


def test_a_live_walk_keeps_the_staged_plugin_and_builds_nothing(tmp_path):
    r = _run(tmp_path, live=True)
    assert r.returncode == 0 and "a walk is live" in r.stdout and not (tmp_path / "built").exists()


def test_outside_a_walk_or_for_the_update_it_builds(tmp_path):
    r = _run(tmp_path, live=False)
    assert (tmp_path / "built").exists() and r.returncode == 1
    (tmp_path / "built").unlink()
    _run(tmp_path, live=True, allow=True)
    assert (tmp_path / "built").exists()


def test_a_plugins_own_cpp_lands_only_compiled_by_the_games_toolchain(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(ROOT / "tooling"))
    import land_gate as G
    assert G.plugin_cpp("skse/ArgoniaHandState/src/main.cpp") and G.plugin_cpp("skse/CMakeLists.txt")
    assert not G.plugin_cpp("skse/ArgoniaHandState/core/handstate.h") and not G.plugin_cpp("skse/check.sh")
    monkeypatch.setenv("HOME", str(tmp_path))
    assert not G.skse_compiled()
    tree = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD:skse"], capture_output=True, text=True).stdout.strip()
    (tmp_path / ".argonia" / "state").mkdir(parents=True)
    (tmp_path / ".argonia" / "state" / "skse-compiled.jsonl").write_text(json.dumps({"skse": tree}) + "\n")
    assert G.skse_compiled()


def test_the_skse_build_sends_nothing_while_a_walk_is_live(tmp_path):
    st = tmp_path / "state"
    (st / "walk-session").mkdir(parents=True)
    (st / "walk-session" / "record.json").write_text(json.dumps({"steps": [{"card": "a", "state": "todo"}]}))
    r = subprocess.run(["bash", str(ROOT / "infra" / "gpu-box" / "skse_build.sh"), "build"], capture_output=True, text=True,
                       env={**os.environ, "ARGONIA_STATE": str(st), "SKSE_RUN": "/bin/false"}, timeout=60)
    assert r.returncode == 5 and "a walk is live" in r.stderr
