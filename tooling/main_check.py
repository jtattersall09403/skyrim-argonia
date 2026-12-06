#!/usr/bin/env python3
"""Main is checked after landing, never before: the lane check over every commit since main's last green check.

    python3 tooling/main_check.py            # check now (in a throwaway worktree of origin/main's head)
    tooling/main_check.sh --start            # the same as a background job, unless one runs (land.sh starts it)

Green: the head becomes the last green (state/main-check.json). Red: each commit of the range is checked alone, by
its own changed files over the head, and the first red one is named in a notice (state/notices.jsonl, read by the
tick) with its lane (the commit's subject), its sha and the failing check's lines. It blocks nothing: the fix goes
forward as a new small lane. Nothing here builds a place, a plugin or world data. Last it runs each place's draft
check on the head, so the place rows it keeps are current for the next lane (tools/places/draft/rowcache.py).

After the lane check it also looks for faults that otherwise show only when a place is built for the play machine:
every drafted place's promise list against the quests' current words (about 3 seconds in all), and, for a place whose
people or streets files changed since the last green check, `tools.places check <place> --only people,streets` on the
place as last built (about 2 minutes). Each failing place gets one notice; a clean run says nothing.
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


PEOPLE_STREETS = ("people.jsonl", "paths.jsonl", "streets.md")
IGNORED = ("timelog", "STATE", "edits/", "agent-edits/")


def changed_places(last: str, head: str) -> dict[str, list[str]]:
    """Place id -> its changed files under newworld/places/<id>/ between two commits, bookkeeping files left out."""
    out: dict[str, list[str]] = {}
    for f in git("diff", "--name-only", last, head).split("\n"):
        parts = f.split("/")
        if len(parts) >= 4 and parts[:2] == ["newworld", "places"] and not any(i in f for i in IGNORED):
            out.setdefault(parts[2], []).append("/".join(parts[3:]))
    return out


def commits_touching(last: str, head: str, pid: str) -> str:
    log = git("log", "--format=%h %s", f"{last}..{head}", "--", f"newworld/places/{pid}", "newworld/story")
    return "; ".join(ln[:80] for ln in log.splitlines()[:4]) or "none found"


def venv_python() -> str:
    py = Path.home() / ".argonia" / "venv" / "bin" / "python"
    return str(py if py.exists() else sys.executable)


def run_json(tree: Path, code: str, *args: str) -> list[str]:
    r = subprocess.run([venv_python(), "-c", code, *args], cwd=tree, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return [f"the check itself failed to run: {(r.stderr or r.stdout)[-200:]}"]


PROMISES = ("import json,sys\nfrom tools.places import promises\n"
            "print(json.dumps(promises.faults(sys.argv[1])))")


def place_checks(tree: Path, last: str, head: str, run=subprocess.run, now=None) -> int:
    """Promise lists of every drafted place and people/streets of the places whose rows changed; one notice each
    failing place. Returns the number of failing places. Never raises: it must not hold a landing's check."""
    import time
    now = now or time.time
    t0, bad = now(), 0
    try:
        changed = changed_places(last, head)
        allf = run_json(tree, "import json\nfrom tools.places import promises_all\nprint(json.dumps(promises_all.all_faults()))", "-")
        if isinstance(allf, dict):   # main's own faults: a landing is held only for faults it brings (land_gate.py)
            STATE.mkdir(parents=True, exist_ok=True)
            (STATE / "main-promise-faults.json").write_text(json.dumps(allf))
        for pdir in sorted((tree / "newworld" / "places").glob("*/place.json")):
            pid = pdir.parent.name
            if not (pdir.parent / "promises.jsonl").exists():
                continue
            faults = run_json(tree, PROMISES, pid)
            if faults:
                bad += 1
                notice(f"place {pid}: its promise list no longer matches what the quests and place say "
                       f"({len(faults)} faults; first: {' | '.join(f[:160] for f in faults[:3])}); touched since the "
                       f"last green check by: {commits_touching(last, head, pid)}; a new small lane fixes it "
                       f"[{now() - t0:.0f} s]")
        for pid, files in sorted(changed.items()):
            if not any(f in PEOPLE_STREETS for f in files):
                continue
            t1 = now()
            r = run(["nice", "-n", "10", venv_python(), "-m", "tools.places", "check", pid, "--only",
                     "people,streets"], cwd=REPO, capture_output=True, text=True)
            if r.returncode != 0:
                bad += 1
                lines = [ln.strip() for ln in (r.stdout + r.stderr).splitlines()
                         if ln.strip() and ("RED" in ln or "FAIL" in ln or "off" in ln)][:4]
                notice(f"place {pid}: the people or streets check fails on the place as last built "
                       f"({' | '.join(l[:160] for l in lines) or (r.stdout + r.stderr)[-300:]}); touched since the "
                       f"last green check by: {commits_touching(last, head, pid)}; a new small lane fixes it "
                       f"[{now() - t1:.0f} s]")
    except Exception as e:  # never blocks
        print(f"main_check: place checks stopped: {e}")
    print(f"main_check: place checks {bad} failing, {now() - t0:.0f} s")
    return bad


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
                place_checks(tree, last, head)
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
