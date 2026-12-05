"""A green landing gate stands for its lane while the lane's own change is the same and main changed nothing it read;
the queue then lands without running it again."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_gate as G  # noqa: E402


def git(root, *a):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin", "HOME": str(root)}
    return subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True, text=True, env=env).stdout


def test_a_green_gate_stands_until_main_changes_what_it_read(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "REPO", tmp_path)
    (tmp_path / "tools").mkdir()
    for f in ("a.py", "other.py"):
        (tmp_path / "tools" / f).write_text("x = 1\n\n\n\nz = 1\n")
    git(tmp_path, "init", "-q", "-b", "main"); git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "b")
    git(tmp_path, "branch", "base"); git(tmp_path, "checkout", "-qb", "lane")
    (tmp_path / "tools/a.py").write_text("x = 2\n\n\n\nz = 1\n"); git(tmp_path, "commit", "-qam", "lane")
    G.stamp_path().write_text(json.dumps({"patch": G.patch_id("base"), "main": git(tmp_path, "rev-parse", "base").strip(),
                                          "inputs": G.inputs_of(["tools/a.py"], []), "at": "now"}))
    assert G.holds("base")
    git(tmp_path, "checkout", "-q", "base"); (tmp_path / "tools/other.py").write_text("x = 3\n")
    git(tmp_path, "commit", "-qam", "main moved elsewhere"); git(tmp_path, "checkout", "-q", "lane")
    git(tmp_path, "rebase", "-q", "base")
    assert G.holds("base")                                  # rebased, its own change the same, main touched nothing read
    git(tmp_path, "checkout", "-q", "base"); (tmp_path / "tools/a.py").write_text("x = 1\n\n\n\nz = 2\n")
    git(tmp_path, "commit", "-qam", "main changed the lane's file"); git(tmp_path, "checkout", "-q", "lane")
    git(tmp_path, "rebase", "-q", "base")
    assert G.holds("base") is None
