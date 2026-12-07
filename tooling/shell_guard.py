#!/usr/bin/env python3
"""Claude Code PreToolUse hook for Bash: refuse a few commands that waste time or destroy work.

Reads the tool-call JSON on stdin; exit 2 with a one-line reason refuses, exit 0 allows.
"""
import json
import os
import re
from pathlib import Path
import sys

START = r"(?:^|[;&|(]\s*|\bdo\s+|\bthen\s+)(?:rtk\s+)?"
RULES = [
    (START + r"sleep\b", "no sleep: run long jobs under job_guard.sh and wait with it"),
    (r"\buntil\b[^\n]*;\s*do\b", "no poll loops: use job_guard.sh wait"),
    (r"\bwhile\b[^\n]*\bkill\s+-0\b", "no poll loops: use job_guard.sh wait"),
    (r"\bread\b[^\n;|&]*<\s*/dev/zero", "read < /dev/zero never meets a newline and spins a whole core for the timeout: use job_guard.sh wait"),
    (r"\bwhile\b[^\n]*\bpgrep\b", "no poll loops: use job_guard.sh wait"),
    (START + r"tail\b[^|;&\n]*\s(-[a-zA-Z]*f\b|--follow|--pid)", "no tail -f or --pid: use job_guard.sh wait"),
    (START + r"git\s+checkout\s+--(\s|$)", "git checkout -- discards work: use the Edit tool (to bring the main tree level with origin/main: tooling/level_main.sh, which clears only stale copies)"),
    (START + r"git\s+checkout\s+(?!-b\b|-B\b|--detach\b|-q\s+--detach\b|-\s)[^\s;&|]*[./][^\s;&|]*", "git checkout <path> discards other lanes' edits (formid.jsonl is append-only, 2026-10-31): leave it, or commit your own paths (to bring the main tree level with origin/main: tooling/level_main.sh, which clears only stale copies)"),
    (START + r"git\s+restore\b", "git restore discards work: use the Edit tool (to bring the main tree level with origin/main: tooling/level_main.sh, which clears only stale copies)"),
    (START + r"git\s+stash\b", "git stash hides work from other lanes: commit or leave it (to bring the main tree level with origin/main: tooling/level_main.sh, which clears only stale copies)"),
    (r"--autostash\b|rebase\.autoStash|merge\.autoStash", "autostash is a git stash of other lanes' work (2026-10-30): pull only on a clean tree, or commit by pathspec without pulling"),
    (START + r"git\s+(?:-C\s+\S+\s+)?reset\s+--hard\b", "git reset --hard discards work in the main tree (2026-12-06: a chained `cd <removed worktree> && ...; git reset --hard` ran in the main tree and discarded two uncommitted work-status lines). Safe form in a worktree: `git -C ~/.argonia/wt/<lane> reset --hard ...`; to level the main tree with origin/main: tooling/level_main.sh; a deliberate revert: LANE_ALLOW_REVERT=1"),
    (START + r"git\s+(?:-C\s+\S+\s+)?clean\s+-[a-zA-Z]*f", "git clean -f deletes other lanes' untracked files in the main tree: in a worktree use `git -C ~/.argonia/wt/<lane> clean ...`; a deliberate one: LANE_ALLOW_REVERT=1"),
    (START + r"git\s+update-ref\b", "git update-ref can drop other lanes' commits (2026-10-30): commit by pathspec"),
    (r"\bGIT_INDEX_FILE=", "a temporary git index commits a stale view of shared files (2026-10-30, twice): git add + git commit -- <paths>"),
    (START + r"(pkill|killall)\b", "pkill/killall can hit other lanes: kill one pid you started"),
    (START + r"kill\s+-9\s+-1\b", "kill -9 -1 kills every process"),
    (START + r"git\s+commit\b[^;&|\n]*\s--(\s*$|\s*[;&|])", "git commit with an empty pathspec commits everything staged"),
    (START + r"(cat|less|head|more|tail)\b[^;&|\n]*secrets\.env", "never read ~/.argonia/secrets.env"),
]


# Work-discarding commands that stay allowed inside a lane's worktree, or with LANE_ALLOW_REVERT=1.
WT = r"(?:~|\$HOME|\$\{HOME\}|/home/ubuntu)/\.argonia/wt/[\w.-]+|(?:\S*/)?\.claude/worktrees/[\w.-]+"
EXEMPT = (r"git\s+(?:-C\s+\S+\s+)?reset\s+--hard", r"git\s+(?:-C\s+\S+\s+)?clean\s+-[a-zA-Z]*f",
          r"git\s+checkout\s+--(\s|$)", r"git\s+checkout\s+[^-\s;&|][^\s;&|]*[./]|git\s+checkout\s+\.")


def in_worktree(cmd, start):
    """True when the command at `start` surely runs in a worktree: `git -C <worktree>`, or a `cd <worktree> &&`
    earlier in the same && chain (after a `;`, `||`, `|` or newline a failed cd would leave the main tree)."""
    if re.match(r"git\s+-C\s+[\"']?(?:" + WT + r")(?=[\s/\"']|$)", cmd[start:]):
        return True
    chain = re.split(r";|\|\||\||\n", cmd[:start])[-1]
    return any(re.match(r"\s*\(?\s*cd\s+[\"']?(?:" + WT + r")(?=[\s/\"']|$)[^;&|]*$", seg)
               for seg in chain.split("&&")[:-1])


def reason(cmd):
    """Why a command is refused, or ''."""
    for pat, why in RULES:
        for m in re.finditer(pat, cmd, re.M):
            if any(re.search(e, m.group(0)) for e in EXEMPT):
                if re.search(r"\bLANE_ALLOW_REVERT=1\b", cmd[:m.end()]):
                    continue
                g = re.search(r"git\s", cmd[m.start():])
                if g and in_worktree(cmd, m.start() + g.start()):
                    continue
            return why
    return ""


MAIN = os.environ.get("ARGONIA_MAIN", "/home/ubuntu/skyrim-argonia")
MOVE = START + r"git\s+(?:-C\s+(\S+)\s+)?(pull|merge(?!-)|rebase|switch|checkout\s+(?:-q\s+)?(?:main|origin/main)\b)"


def held() -> str:
    """The background run's hold on the main tree (tooling/ready_build.sh), while its process lives, or ''."""
    f = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "ready-build.hold"
    try:
        pid, head = f.read_text().split()[:2]
        os.kill(int(pid), 0)
        return head[:9]
    except (OSError, ValueError):
        return ""


def moves_held_main(cmd: str, cwd: str) -> str:
    """A raw pull, merge, rebase or switch of the main tree while a run holds it: the run judges one commit and a
    move voids it (2026-12-07: a walker's `git pull -q --ff-only` in the main tree voided a run). Only
    tooling/level_main.sh moves the main tree; it waits for the run."""
    head = held()
    if not head:
        return ""
    for m in re.finditer(MOVE, cmd, re.M):
        target = m.group(1)
        if target:
            if os.path.realpath(os.path.expanduser(target)) != os.path.realpath(MAIN):
                continue
        else:
            at = m.start() + cmd[m.start():].index("git")
            cds = re.findall(r"cd\s+[\"']?([^\s;&|\"']+)", re.split(r";|\|\||\||\n", cmd[:at])[-1])
            where = os.path.expanduser(cds[-1]) if cds else (cwd or MAIN)
            if in_worktree(cmd, at) or os.path.realpath(where) != os.path.realpath(MAIN):
                continue
        return (f"the background run holds the main tree at {head} (tooling/ready_build.sh): it is not moved by hand; "
                "it is levelled by tooling/level_main.sh when the run ends. Work in a worktree (tooling/worktree.sh)")
    return ""


def main():
    try:
        data = json.load(sys.stdin)
        cmd = (data.get("tool_input") or {}).get("command") or ""
    except ValueError:
        return 0
    why = reason(cmd) or moves_held_main(cmd, data.get("cwd") or "")
    if why:
        print("shell_guard: " + why, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
