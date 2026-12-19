"""A refresh on a branch behind a world run says to rebase on it, before any build (tools/places/refresh.world_behind)."""
import json
import subprocess

from tools.places import refresh


def git(repo, *a):
    return subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


def repo_with_run(tmp_path, touch_place=True, landed=True):
    r = tmp_path / "repo"
    (r / "newworld/places/hel").mkdir(parents=True)
    git(r.parent, "init", "-q", str(r))
    git(r, "config", "user.email", "t@t")
    git(r, "config", "user.name", "t")
    (r / "newworld/places/hel/clear.jsonl").write_text("a\n")
    (r / "other.txt").write_text("x\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", "base")
    base = git(r, "rev-parse", "HEAD")
    if touch_place:
        (r / "newworld/places/hel/clear.jsonl").write_text("b\n")   # the world run's re-levelled clear rows
    else:
        (r / "other.txt").write_text("y\n")
    git(r, "commit", "-qam", "world run")
    run = git(r, "rev-parse", "HEAD")
    git(r, "branch", "-f", "main-copy", run if landed else base)
    git(r, "checkout", "-q", base)       # the lane's branch, from before the run
    stamp = tmp_path / "esm.json"
    stamp.write_text(json.dumps({"head": run, "at": "2026-12-19T15:00:00Z"}))
    return r, stamp, run


def test_behind_a_landed_run_says_rebase(tmp_path):
    r, stamp, run = repo_with_run(tmp_path)
    said = refresh.world_behind(r, stamp, "main-copy")
    assert said and run[:9] in said and "rebase" in said.lower()


def test_a_run_not_on_main_yet_lets_the_lane_go_on(tmp_path):
    r, stamp, _ = repo_with_run(tmp_path, landed=False)
    assert refresh.world_behind(r, stamp, "main-copy") is None


def test_a_branch_holding_the_run_is_level(tmp_path):
    r, stamp, run = repo_with_run(tmp_path)
    git(r, "checkout", "-q", run)
    assert refresh.world_behind(r, stamp, "main-copy") is None


def test_an_unknown_run_commit_is_not_judged(tmp_path):
    r, stamp, _ = repo_with_run(tmp_path)
    stamp.write_text(json.dumps({"head": "0" * 40}))
    assert refresh.world_behind(r, stamp, "main-copy") is None
