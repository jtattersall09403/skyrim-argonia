import json
import subprocess
import sys
from pathlib import Path

import pytest

GUARD = str(Path(__file__).resolve().parents[1] / "shell_guard.py")


def run(cmd):
    p = subprocess.run([sys.executable, GUARD], input=json.dumps({"tool_input": {"command": cmd}}),
                       capture_output=True, text=True)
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



@pytest.mark.parametrize("cmd", [
    "rm -rf /tmp/claude-1000/s/690317789151/scratchpad/*", "rm -rf /tmp/claude-1000/s/690317789151/scratchpad",
    "cd x && rm -r /tmp/claude-1000/s/690317789151/scratchpad/page", "rm /tmp/claude-1000/s/690317789151/scratchpad/*.png",
    "find /tmp/claude-1000/s/690317789151/scratchpad -name '*.json' -delete",
    "rsync -a --delete out/ /tmp/claude-1000/s/690317789151/scratchpad/", 'rm -rf "$CLAUDE_SCRATCHPAD"/*'])
def test_a_sweep_of_the_shared_scratchpad_is_refused(cmd):
    """2026-12-10: an agent's rm of everything in the session's scratchpad removed the others' files twice."""
    code, err = run(cmd)
    assert code == 2 and "~/.argonia/scratch/<lane>/" in err


@pytest.mark.parametrize("cmd", [
    "rm /tmp/claude-1000/s/690317789151/scratchpad/my-notes.txt", "rm -rf ~/.argonia/scratch/lane-proc"])
def test_a_named_file_in_the_scratchpad_or_a_lanes_own_scratch_may_go(cmd):
    assert run(cmd)[0] == 0


@pytest.mark.parametrize("cmd,cwd,refused", [
    ("git pull --ff-only", "/home/ubuntu/skyrim-argonia", True),
    ("cd /home/ubuntu/skyrim-argonia && git pull --ff-only 2>&1 | tail -3", "/home/ubuntu/x", True),
    ("git -C /home/ubuntu/skyrim-argonia pull", "/home/ubuntu/x", True),
    ("git pull --rebase", "/home/ubuntu/skyrim-argonia/.claude/worktrees/agent-a1", False),
    ("cd /home/ubuntu/skyrim-argonia/.claude/worktrees/agent-a1 && git pull --rebase", "/home/ubuntu/skyrim-argonia", False),
    ("git -C ~/codex-kit pull", "/home/ubuntu/skyrim-argonia", False),
    ("cd ~/codex-kit && git pull", "/home/ubuntu/skyrim-argonia", False)])
def test_the_main_tree_is_never_pulled(cmd, cwd, refused):
    """2026-12-23: the lead's pull and a landing's leveller moved the main tree at once: git said its branch moved under
    it and named the landing's files as local changes. The leveller, under its lock, is the one mover."""
    p = subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / "shell_guard.py")],
                       input=json.dumps({"tool_input": {"command": cmd}, "cwd": cwd}), capture_output=True, text=True)
    assert (p.returncode == 2) is refused, p.stderr
    assert not refused or "tooling/level_main.sh" in p.stderr
