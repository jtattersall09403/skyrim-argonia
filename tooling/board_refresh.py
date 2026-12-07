#!/usr/bin/env python3
"""Keep the dashboard's board true by itself: every event that moves a card or the play machine calls `poke`, which
makes the board's data again at once (tooling/projection.py --board-only: the board alone, no history row) into the
page's folder and, when it changed, wakes the lead to send that one file to the page.

    python3 tooling/board_refresh.py poke [why]   from a hook: never fails, never waits (a runner does the work)
    python3 tooling/board_refresh.py run          the runner: makes the board until nothing new has come in
    python3 tooling/board_refresh.py status       the folder, the last wake and whether the board is newer

Callers: walkfilm start, checking and stop; walk_queue next and done; faults (every ledger write); work_status
(every mark); update_play_machine.sh at its start and end (~/.argonia/state/play-machine-updating while it runs).

The page reads board.json beside it (and again every minute while open), so the lead publishes only that file:
publish_files with mode patch and the list in pp-board.json. A walk's many marks make one wake at most every
WAKE_EVERY seconds (the coordinator's limit for the lead's wakes, 2026-12-07); the last change of a burst always
gets its wake, after the wait.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
OUT = Path(os.environ.get("BOARD_OUT", Path.home() / ".argonia" / "projection"))
WAKE_EVERY = float(os.environ.get("BOARD_WAKE_EVERY", "60"))
LOCK = STATE / "board-refresh.lock"
DIRTY = STATE / "board-refresh.dirty"
LAST = STATE / "board-refresh.last.json"      # {"hash": the board last woken for, "at": when}
SLUG = "6e2b67f7-82be-4394-b96e-06113fae2e48"


def make() -> Path:
    """The board's data, made from origin/main's ledgers and this machine's walk state (projection_run.sh, the
    projection's own checkout), written to OUT/board.json; BOARD_CMD replaces the command (tests)."""
    cmd = os.environ.get("BOARD_CMD")
    args = cmd.split() if cmd else [str(ROOT / "tooling" / "projection_run.sh"), "--board-only", "--out", str(OUT)]
    subprocess.run(args, check=True, capture_output=True, text=True, timeout=600)
    return OUT / "board.json"


def digest(p: Path) -> str:
    d = json.loads(p.read_text())
    d.pop("as_of", None)                       # the time alone is no change
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]


def wake(line: str) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "agent-wake-pending").open("a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} job board: {line}\n")


def run() -> int:
    STATE.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "w") as lk:
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0                           # a runner is at work: it reads the dirty mark before it ends
        while True:
            DIRTY.unlink(missing_ok=True)
            try:
                h = digest(make())
            except (subprocess.SubprocessError, OSError, ValueError) as e:
                print(f"board_refresh: the board could not be made: {e}", file=sys.stderr)
                return 1
            last = json.loads(LAST.read_text()) if LAST.exists() else {}
            if h != last.get("hash"):
                wait = WAKE_EVERY - (time.time() - last.get("at", 0))
                if wait > 0 and not DIRTY.exists():
                    time.sleep(wait)          # one wake for the burst; what came in meanwhile is made again first
                    DIRTY.touch()
                    continue
                if wait <= 0:
                    wake(f"board changed: republish board.json (publish_files slug={SLUG} mode=patch, the files in "
                         f"{OUT / 'pp-board.json'})")
                    LAST.write_text(json.dumps({"hash": h, "at": time.time()}))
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
        last = json.loads(LAST.read_text()) if LAST.exists() else {}
        b = OUT / "board.json"
        print(f"folder {OUT}; board made {json.loads(b.read_text()).get('as_of') if b.exists() else 'never'}; "
              f"last wake {time.strftime('%H:%M:%S', time.gmtime(last['at'])) + ' UTC' if last else 'none'}; "
              f"{'a refresh is owed' if DIRTY.exists() else 'nothing owed'}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
