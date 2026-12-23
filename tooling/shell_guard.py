#!/usr/bin/env python3
"""Claude Code PreToolUse hook for Bash: refuse a few commands that waste time or destroy work.

Reads the tool-call JSON on stdin; exit 2 with a one-line reason refuses, exit 0 allows.
"""
import json
import re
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


# the session's shared scratchpad: every agent of the session is handed the one folder, so a sweep of it (its root, a
# glob in it, a folder in it removed whole) deletes the others' work; a lane's scratch is its own folder outside it
SCRATCHPAD = r"(?:/tmp/claude-\d+/s/\d+/scratchpad|\$\{?CLAUDE_SCRATCHPAD\}?|\$\{?SCRATCHPAD\}?)"
SWEEPS = (START + r"rm\b(?=[^;&|\n]*(?:\s-[a-zA-Z]*[rR]|\s--recursive|\*))[^;&|\n]*" + SCRATCHPAD,
          START + r"find\b[^;&|\n]*" + SCRATCHPAD + r"[^;&|\n]*\s-delete\b",
          START + r"rsync\b[^;&|\n]*--delete[^;&|\n]*" + SCRATCHPAD)
SWEEP_WHY = ("the session's scratchpad is shared by every agent of the session: a recursive or globbed delete there removes "
             "their work. Keep a lane's scratch in ~/.argonia/scratch/<lane>/ and delete that folder at the lane's end "
             "(`disk.sh tidy` sweeps what is left); in the scratchpad, delete only a file you named yourself")


PULL = START + r"git\s+(?:-C\s+(\S+)\s+)?pull\b"
PULL_WHY = ("the main tree is moved by its one leveller, never by git pull: a landing levels it at the same moment and the "
            "two race (2026-12-23: a pull found its branch moved under it and reported its files as local changes). "
            "Run tooling/level_main.sh")


def pulls_main(cmd, cwd):
    """A git pull that would run in the main tree: no worktree named by -C, by a cd before it, or by the folder the
    command starts in."""
    for m in re.finditer(PULL, cmd, re.M):
        g = m.start() + re.search(r"git\s", cmd[m.start():]).start()
        if in_worktree(cmd, g) or (not m.group(1) and re.search(r"(?:" + WT + r")(?:/|$)", cwd)
                                   and not re.search(r"\bcd\s", cmd[:g])):
            continue
        at = m.group(1) or (re.findall(r"\bcd\s+[\"']?([^\s\"';&|]+)", cmd[:g]) or [cwd])[-1]
        if re.search(r"(?:^|/)skyrim-argonia/?$", at) or at in (".", ""):
            return True
    return False


def reason(cmd, cwd=""):
    """Why a command is refused, or ''."""
    if pulls_main(cmd, cwd):
        return PULL_WHY
    if any(re.search(p, cmd, re.M) for p in SWEEPS):
        return SWEEP_WHY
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


def main():
    try:
        call = json.load(sys.stdin)
        cmd, cwd = (call.get("tool_input") or {}).get("command") or "", call.get("cwd") or ""
    except ValueError:
        return 0
    why = reason(cmd, cwd)
    if why:
        print("shell_guard: " + why, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
