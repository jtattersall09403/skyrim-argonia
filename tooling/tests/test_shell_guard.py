import json
import subprocess
import sys
from pathlib import Path

import pytest

GUARD = str(Path(__file__).resolve().parents[1] / "shell_guard.py")


def run(cmd):
    import os
    p = subprocess.run([sys.executable, GUARD], input=json.dumps({"tool_input": {"command": cmd}}),
                       capture_output=True, text=True, env={**os.environ, "ARGONIA_STATE": "/nonexistent"})
    return p.returncode, p.stderr


@pytest.mark.parametrize("cmd", [
    "sleep 5", "rtk sleep 5", "make && sleep 1",
    "until test -f x; do echo; done", "while kill -0 123; do :; done", "tail -f log", "tail -n5 --pid=3 log",
    "git checkout -- file", "git checkout world/db/formid.jsonl && make plugin", "git restore file", "git stash", "git pull --rebase --autostash -q", "git -c rebase.autoStash=true pull --rebase", "git reset --hard HEAD~1", "git update-ref refs/heads/main abc123", "GIT_INDEX_FILE=/tmp/i git commit -m x",
    "pkill python", "killall node", "kill -9 -1", "git commit -m x --", "git commit -m x -- ; ls",
    "read -t 5 < /dev/zero || true", "while pgrep -f shot.py >/dev/null; do :; done",
    "cat ~/.argonia/secrets.env", "head -3 ~/.argonia/secrets.env", "rtk less ~/.argonia/secrets.env"])
def test_refused(cmd):
    code, err = run(cmd)
    assert code == 2 and err.startswith("shell_guard:")


@pytest.mark.parametrize("cmd", [
    "ls", "git status", "git commit -m x -- a.py", "git checkout main", "tail -n 20 log", "rtk git diff",
    "kill 123", "echo sleeping", "head -c 10 /dev/zero > f", "read -r -t 5 <> fifo", "grep secrets docs/x.md", "make check"])
def test_allowed(cmd):
    assert run(cmd)[0] == 0


@pytest.mark.parametrize("cmd", [
    "git reset --hard origin/main", "cd /removed/wt && ls; git reset --hard origin/main",
    "cd ~/.argonia/wt/a || true; git reset --hard", "cd ~/.argonia/wt/a && ls; git reset --hard",
    "git -C /home/ubuntu/skyrim-argonia reset --hard", "git checkout .", "git checkout -- .", "git clean -fd",
    "git clean -f", "cd /home/ubuntu/skyrim-argonia && git reset --hard"])
def test_main_tree_discards_refused(cmd):
    code, err = run(cmd)
    assert code == 2 and err.startswith("shell_guard:")


def test_the_reset_refusal_names_why_and_the_safe_form():
    err = run("cd /gone && x; git reset --hard origin/main")[1]
    assert "2026-12-06" in err and "git -C ~/.argonia/wt/<lane> reset --hard" in err


@pytest.mark.parametrize("cmd", [
    "git -C ~/.argonia/wt/a reset --hard origin/main", "git -C /home/ubuntu/.argonia/wt/a clean -fd",
    "cd ~/.argonia/wt/a && git reset --hard origin/main", "cd ~/.argonia/wt/a && git status && git checkout -- .",
    "(cd /home/ubuntu/.argonia/wt/a && git reset --hard)", "cd .claude/worktrees/x && git clean -fdx",
    "LANE_ALLOW_REVERT=1 git reset --hard HEAD", "git clean -n"])
def test_worktree_or_override_allowed(cmd):
    assert run(cmd)[0] == 0


def test_a_raw_pull_of_the_held_main_tree_is_refused(tmp_path):
    """2026-12-07: a walker's `git pull -q --ff-only` in the main tree voided a run holding it."""
    import os
    (tmp_path / "ready-build.hold").write_text(f"{os.getpid()} 6ad103d4b0000")
    env = {**os.environ, "ARGONIA_STATE": str(tmp_path), "ARGONIA_MAIN": "/home/ubuntu/skyrim-argonia"}

    def go(cmd, cwd):
        p = subprocess.run([sys.executable, GUARD], input=json.dumps({"tool_input": {"command": cmd}, "cwd": cwd}),
                           capture_output=True, text=True, env=env)
        return p.returncode
    main = "/home/ubuntu/skyrim-argonia"
    assert go("git pull -q --ff-only 2>/dev/null; ls", main) == 2
    assert go("cd /home/ubuntu/skyrim-argonia && git merge origin/main", "/tmp") == 2
    assert go("git -C /home/ubuntu/skyrim-argonia pull", "/tmp") == 2
    assert go("git merge-base --is-ancestor a b", main) == 0
    assert go("cd ~/.argonia/wt/lane && git pull -q", main) == 0
    assert go("git pull -q", "/home/ubuntu/.argonia/wt/lane") == 0
    (tmp_path / "ready-build.hold").write_text("999999999 6ad103d4b0000")
    assert go("git pull -q --ff-only", main) == 0
