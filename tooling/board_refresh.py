#!/usr/bin/env python3
"""Keep the dashboard's board true by itself: every event that moves a card or the play machine calls `poke`, which
marks the board stale and returns at once; one detached runner makes the board's data again once the marks stop
coming (QUIET), by origin/main's code from origin/main's ledgers (tooling/projection.py --board-only: the board
alone, no history row), into the folder named in ~/.argonia/state/board-publish-dir (else ~/.argonia/projection),
and, when it changed, wakes the lead to send that one file to the page, saying which commit it was made from and
whether the main tree holds marks not yet on origin.

    python3 tooling/board_refresh.py poke [why]   from a hook: never fails, never waits (a runner does the work)
    python3 tooling/board_refresh.py run          the runner: makes the board until nothing new has come in
    python3 tooling/board_refresh.py status       the folder, the last wake and whether the board is newer

Callers: walkfilm start, mark and stop; faults (every ledger write); work_status
(every mark); update_play_machine.sh at its start and end (~/.argonia/state/play-machine-updating while it runs).

The page reads board.json beside it (and again every minute while open), so the lead publishes only that file:
publish_files with mode patch and the list in pp-board.json. A walk's many marks make one wake at most every
WAKE_EVERY seconds (ten minutes: each wake costs a lead turn); a change inside the wait leaves one pending waker that
wakes for the newest board when the wait is out, so the last change always gets its wake.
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
DEFAULT_OUT = Path.home() / ".argonia" / "projection"
WAKE_EVERY = float(os.environ.get("BOARD_WAKE_EVERY", "600"))   # the lead is woken to republish at most this often
# a burst of marks (ten starts in a row, a walk's seen marks) is remade once, after this long with no new mark
QUIET = float(os.environ.get("BOARD_QUIET", "10"))
LOCK = STATE / "board-refresh.lock"
DIRTY = STATE / "board-refresh.dirty"
LAST = STATE / "board-refresh.last.json"      # {"hash": the board last woken for, "at": when}
PENDING = STATE / "board-refresh.pending"     # one waker waits out the rest of WAKE_EVERY (its pid); never a queue
SLUG = "6e2b67f7-82be-4394-b96e-06113fae2e48"


def out_dir() -> Path:
    """Where board.json and pp-board.json go: BOARD_OUT, else the folder named in state/board-publish-dir (the one
    the lead's session may publish from), else ~/.argonia/projection."""
    if os.environ.get("BOARD_OUT"):
        return Path(os.environ["BOARD_OUT"])
    f = STATE / "board-publish-dir"
    named = f.read_text().strip() if f.exists() else ""
    return Path(named).expanduser() if named else DEFAULT_OUT


def make(out: Path) -> Path:
    """The board's data, made by origin/main's own code from origin/main's ledgers (projection_run.sh levels the
    projection's own checkout with origin/main first) and this machine's walk state, written to out/board.json;
    BOARD_CMD replaces the command (tests)."""
    cmd = os.environ.get("BOARD_CMD")
    args = cmd.split() if cmd else [str(ROOT / "tooling" / "projection_run.sh"), "--board-only", "--out", str(out)]
    subprocess.run(args, check=True, capture_output=True, text=True, timeout=600)
    return out / "board.json"


def lag() -> str:
    """What the board cannot show yet: commits of the main tree not on origin/main (marks made but not pushed)."""
    main = ROOT
    try:
        common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                capture_output=True, text=True, timeout=30).stdout.strip()
        main = Path(common).parent if common else ROOT
        n = subprocess.run(["git", "-C", str(main), "rev-list", "--count", "origin/main..HEAD"],
                           capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    return f"; stale by {n} commit(s) of the main tree not yet on origin" if n.isdigit() and int(n) else ""


def quiet() -> None:
    """Wait until no mark has come for QUIET seconds, so a burst is made once, after it."""
    while DIRTY.exists() and time.time() - DIRTY.stat().st_mtime < QUIET:
        time.sleep(max(0.05, QUIET - (time.time() - DIRTY.stat().st_mtime)))


def digest(p: Path) -> str:
    d = json.loads(p.read_text())
    d.pop("as_of", None)                       # the time alone is no change, nor a commit that moved no card
    d.pop("made_from", None)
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
            try:
                quiet()
            except FileNotFoundError:
                pass
            DIRTY.unlink(missing_ok=True)
            out = out_dir()
            try:
                h = digest(make(out))
            except (subprocess.SubprocessError, OSError, ValueError) as e:
                print(f"board_refresh: the board could not be made: {e}", file=sys.stderr)
                return 1
            # the board file is made at every mark; the lead is woken to republish it at most once in WAKE_EVERY: a
            # change inside the wait leaves one pending waker, which wakes for the newest board when the wait is out
            last = json.loads(LAST.read_text()) if LAST.exists() else {}
            if h != last.get("hash"):
                if WAKE_EVERY - (time.time() - last.get("at", 0)) <= 0:
                    wake_for(out, h)
                else:
                    spawn_waker()
            if not DIRTY.exists():
                return 0


def wake_for(out: Path, h: str) -> None:
    made = json.loads((out / "board.json").read_text()).get("made_from", "?")
    wake(f"board changed: republish board.json (publish_files slug={SLUG} mode=patch, the files in "
         f"{out / 'pp-board.json'}); made from origin/main at {made}{lag()}")
    LAST.write_text(json.dumps({"hash": h, "at": time.time()}))


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def spawn_waker() -> None:
    """One waker at most: a pending one already waits out the rest of the interval."""
    try:
        if PENDING.exists() and _alive(int(PENDING.read_text().strip() or 0)):
            return
    except ValueError:
        pass
    p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "waker"], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=open(STATE / "board-refresh.log", "a"),
                         start_new_session=True, cwd=str(ROOT))
    PENDING.write_text(str(p.pid))


def waker(wait: bool = True) -> int:
    """Wait out the rest of WAKE_EVERY since the last wake, then wake once for the board as it is then (the newest),
    unless it is the board last woken for."""
    try:
        last = json.loads(LAST.read_text()) if LAST.exists() else {}
        left = WAKE_EVERY - (time.time() - last.get("at", 0))
        if wait and left > 0:
            time.sleep(left)
        out = out_dir()
        h = digest(out / "board.json")
        if h != (json.loads(LAST.read_text()) if LAST.exists() else {}).get("hash"):
            wake_for(out, h)
    finally:
        PENDING.unlink(missing_ok=True)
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
    if argv[:1] == ["waker"]:
        return waker()
    if argv[:1] == ["status"]:
        last = json.loads(LAST.read_text()) if LAST.exists() else {}
        b = out_dir() / "board.json"
        print(f"folder {out_dir()}; board made {json.loads(b.read_text()).get('as_of') if b.exists() else 'never'}; "
              f"last wake {time.strftime('%H:%M:%S', time.gmtime(last['at'])) + ' UTC' if last else 'none'}; "
              f"{'a refresh is owed' if DIRTY.exists() else 'nothing owed'}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
