"""The two-hourly projection runs from origin/main as it is, whatever the main tree holds (tooling/projection_run.sh)."""
import os
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null"}


def g(cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True, env=ENV).stdout


def test_runs_the_projection_of_origin_main_not_of_a_stale_main_tree(tmp_path):
    origin, main, other = tmp_path / "o.git", tmp_path / "main", tmp_path / "other"
    g(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    g(tmp_path, "clone", "-q", str(origin), str(main))
    (main / "tooling").mkdir()
    shutil.copy(HERE / "projection_run.sh", main / "tooling")
    (main / "tooling/projection.py").write_text("print('old')\n")
    g(main, "add", "-A"), g(main, "commit", "-qm", "a"), g(main, "push", "-q", "origin", "HEAD:main")
    g(tmp_path, "clone", "-q", str(origin), str(other))   # a lane lands a newer projection; main stays as it was
    (other / "tooling/projection.py").write_text("import sys; print('new', *sys.argv[1:])\n")
    g(other, "commit", "-qam", "b"), g(other, "push", "-q", "origin", "HEAD:main")
    r = subprocess.run(["bash", str(main / "tooling/projection_run.sh"), "--dry-run"], capture_output=True, text=True,
                       env={**ENV, "PROJECTION_TREE": str(tmp_path / "pt")})
    assert r.returncode == 0, r.stderr
    assert r.stdout.split()[:2] == ["new", "--dry-run"] and (main / "tooling/projection.py").read_text() == "print('old')\n"
