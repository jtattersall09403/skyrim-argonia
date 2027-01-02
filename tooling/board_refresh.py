#!/usr/bin/env python3
"""Keep the dashboard's board true by itself: every event that moves a card or the play machine calls `poke`, which
marks the board stale and returns at once; one detached runner makes the board's data again once the marks stop
coming (QUIET), by origin/main's code from origin/main's ledgers (tooling/projection.py --board-only: the board
alone, no history row), into ~/.argonia/scratch/board. It wakes nobody: the tick clerk publishes the board at each
run.

    python3 tooling/board_refresh.py poke [why]   from a hook: never fails, never waits (a runner does the work)
    python3 tooling/board_refresh.py run          the runner: makes the board until nothing new has come in
    python3 tooling/board_refresh.py status       the folder, when the board was made and whether one is owed

Callers: walkfilm start, mark and stop; faults (every ledger write); work_status
(every mark); update_play_machine.sh at its start and end (~/.argonia/state/play-machine-updating while it runs).
"""
from __future__ import annotations

import fcntl
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
DEFAULT_OUT = Path.home() / ".argonia" / "scratch" / "board"
# a burst of marks (ten starts in a row, a walk's seen marks) is remade once, after this long with no new mark
QUIET = float(os.environ.get("BOARD_QUIET", "10"))
LOCK = STATE / "board-refresh.lock"
DIRTY = STATE / "board-refresh.dirty"


def out_dir() -> Path:
    """Where board.json and pp-board.json go: BOARD_OUT, else the one folder no session owns (DEFAULT_OUT)."""
    return Path(os.environ.get("BOARD_OUT") or DEFAULT_OUT)


def make(out: Path) -> Path:
    """The board's data, made by origin/main's own code from origin/main's ledgers (projection_run.sh levels the
    projection's own checkout with origin/main first) and this machine's walk state, written to out/board.json;
    BOARD_CMD replaces the command (tests)."""
    cmd = os.environ.get("BOARD_CMD")
    args = cmd.split() if cmd else [str(ROOT / "tooling" / "projection_run.sh"), "--board-only", "--out", str(out)]
    subprocess.run(args, check=True, capture_output=True, text=True, timeout=600)
    return out / "board.json"


def quiet() -> None:
    """Wait until no mark has come for QUIET seconds, so a burst is made once, after it."""
    while DIRTY.exists() and time.time() - DIRTY.stat().st_mtime < QUIET:
        time.sleep(max(0.05, QUIET - (time.time() - DIRTY.stat().st_mtime)))


def run() -> int:
    STATE.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "w") as lk:
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0                           # a runner is at work: it reads the dirty mark before it ends
        while True:
            try:
                quiet()
            except FileNotFoundError:
                pass
            DIRTY.unlink(missing_ok=True)
            try:
                make(out_dir())
            except (subprocess.SubprocessError, OSError, ValueError) as e:
                print(f"board_refresh: the board could not be made: {e}", file=sys.stderr)
                return 1
            if not DIRTY.exists():
                return 0


def poke(why: str = "") -> int:
    """Mark the board stale and start a runner when none is at work. Never fails its caller; does nothing inside a
    test run unless the test asks (BOARD_REFRESH_TEST=1)."""
    if os.environ.get("PYTEST_CURRENT_TEST") and os.environ.get("BOARD_REFRESH_TEST") != "1":
        return 0
    try:
        STATE.mkdir(parents=True, exist_ok=True)
        DIRTY.write_text(why[:200])
        if os.environ.get("BOARD_REFRESH_OFF") == "1":
            return 0
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "run"], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=open(STATE / "board-refresh.log", "a"),
                         start_new_session=True, cwd=str(ROOT))
    except OSError:
        pass
    return 0


def poke_quietly(why: str) -> None:
    """For the hooks in other tools: poke, swallowing anything."""
    try:
        poke(why)
    except Exception:   # noqa: BLE001  a hook never fails the tool it sits in
        pass


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["poke"]:
        return poke(" ".join(argv[1:]))
    if argv[:1] == ["run"]:
        return run()
    if argv[:1] == ["status"]:
        b = out_dir() / "board.json"
        print(f"folder {out_dir()}; board made {json.loads(b.read_text()).get('as_of') if b.exists() else 'never'}; "
              f"{'a refresh is owed' if DIRTY.exists() else 'nothing owed'}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
