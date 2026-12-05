#!/usr/bin/env python3
"""Main is checked after landing, never before: the lane check over every commit since main's last green check.

    python3 tooling/main_check.py            # check now (in a throwaway worktree of origin/main's head)
    tooling/main_check.sh --start            # the same as a background job, unless one runs (land.sh starts it)

Green: the head becomes the last green (state/main-check.json). Red: each commit of the range is checked alone, by
its own changed files over the head, and the first red one is named in a notice (state/notices.jsonl, read by the
tick) with its lane (the commit's subject), its sha and the failing check's lines. It blocks nothing: the fix goes
forward as a new small lane. Nothing here builds a place, a plugin or world data. Last it runs each place's draft
check on the head, so the place rows it keeps are current for the next lane (tools/places/draft/rowcache.py).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
MARK = STATE / "main-check.json"


def git(*a: str, cwd: Path = REPO) -> str:
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True).stdout.strip()


def gate(tree: Path, args: list[str]) -> tuple[bool, str]:
    r = subprocess.run([sys.executable, "tooling/land_gate.py", *args], cwd=tree, capture_output=True, text=True,
                       env={**os.environ, "PAGES_DEFERRED": "1"})
    return r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def notice(what: str) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "notices.jsonl", "a") as w:
        w.write(json.dumps({"at": f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", "by": "main_check", "what": what}) + "\n")


def main() -> int:
    git("fetch", "-q", "origin")
    head = git("rev-parse", "origin/main")
    try:
        last = json.loads(MARK.read_text())["green"]
    except (OSError, ValueError, KeyError):
        last = git("rev-parse", "origin/main~1")
    if last == head:
        print(f"main_check: {head[:9]} already green")
        return 0
    with tempfile.TemporaryDirectory(prefix="main-check-") as td:
        tree = Path(td) / "main"
        git("worktree", "add", "-q", "--detach", str(tree), head)
        try:
            ok, out = gate(tree, ["--base", last])
            if ok:
                MARK.parent.mkdir(parents=True, exist_ok=True)
                MARK.write_text(json.dumps({"green": head, "at": f"{datetime.now(timezone.utc):%H:%M:%SZ}"}))
                print(f"main_check: green at {head[:9]}")
                return 0
            commits = git("rev-list", "--reverse", f"{last}..{head}").split()
            for c in commits:
                paths = [p for p in git("diff-tree", "--no-commit-id", "--name-only", "-r", "--diff-filter=d", c).split("\n")
                         if p and (tree / p).is_file()]
                ok1, out1 = gate(tree, paths) if paths else (True, "")
                if not ok1:
                    notice(f"main is red since {c[:9]} ({git('log', '-1', '--format=%s', c)[:90]}): "
                           f"{[ln for ln in out1.splitlines() if 'RED' in ln or 'cure' in ln][:3]}; a new small lane fixes it")
                    print(f"main_check: red at {c[:9]}")
                    return 1
            notice(f"main is red at {head[:9]} but no one commit alone: {out[-400:]}")
            return 1
        finally:
            warm(tree)
            git("worktree", "remove", "--force", str(tree))


def warm(tree: Path) -> None:
    """Each place's draft check on main's head, its result ignored: the place rows it keeps (rowcache, by what they
    read) are then current for every lane cut from main, so a lane's check of a place reruns only what it changed."""
    py = Path.home() / ".argonia" / "venv" / "bin" / "python"
    for pdir in sorted((tree / "newworld" / "places").glob("*/place.json")):
        subprocess.run(["nice", "-n", "10", str(py if py.exists() else sys.executable), "-m", "tools.places", "draft",
                        "check", pdir.parent.name, "--no-build"], cwd=tree, capture_output=True,
                       env={**os.environ, "ARGONIA_HEAVY_PRIORITY": "2"})


if __name__ == "__main__":
    sys.exit(main())
