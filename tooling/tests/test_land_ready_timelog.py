"""land_ready: a place's time log written while a lane waits never refuses its landing; it is committed."""
import os
import shutil
import subprocess
from pathlib import Path

TOOLING = Path(__file__).resolve().parents[1]


def g(env, cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True, env=env).stdout.strip()


def test_a_dirty_time_log_is_committed_not_refused(tmp_path):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
           "LAND_READY_SKIP_BUILD": "1"}
    origin, wt = tmp_path / "o.git", tmp_path / "wt"
    g(env, tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    g(env, tmp_path, "clone", "-q", str(origin), str(wt))
    g(env, wt, "checkout", "-q", "-B", "main")
    (wt / "tooling").mkdir()
    shutil.copy(TOOLING / "land_ready.sh", wt / "tooling")
    log = wt / "newworld/places/p1/timelog.jsonl"
    log.parent.mkdir(parents=True)
    log.write_text('{"a": 1}\n')
    g(env, wt, "add", "-A"); g(env, wt, "commit", "-qm", "base"); g(env, wt, "push", "-q", "origin", "main")
    g(env, wt, "checkout", "-q", "-b", "lane")
    log.write_text('{"a": 1}\n{"pass": 2}\n')
    r = subprocess.run(["bash", str(wt / "tooling/land_ready.sh"), str(wt)], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "time log rows committed" in r.stdout and g(env, wt, "status", "--porcelain") == ""
    (wt / "other.txt").write_text("x")
    r = subprocess.run(["bash", str(wt / "tooling/land_ready.sh"), str(wt)], capture_output=True, text=True, env=env)
    assert r.returncode != 0 and "uncommitted" in r.stderr
