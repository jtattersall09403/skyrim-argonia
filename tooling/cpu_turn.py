"""Gates and test runs take turns for the machine's processors, admitted by measured processor room, never a count:
a run starts when it is first in the order and either nothing is running or the busy cores now (tools/cpu_room.py,
two reads of /proc/stat 0.3 s apart), plus 1 core for each run admitted in the last SETTLE (5) seconds whose use does
not yet show in that reading, plus the 1 core it needs, are within the machine's cores (four on the build machine).
A run alone always starts. For a run at the normal priority, cores spent on low-priority work (a compile or a batch job
started with nice) count as free, because the machine gives it the processors first.

    with cpu_turn.turn("gate ..."):   # the old gate.py run, and every pytest run through conftest.py

A waiting run prints one line saying what it waits behind. The longest waiting goes first, but a landing's gate
(LANE_LANDING=1) goes ahead of a lane's own rehearsal: a landing
unblocks others. A run inside a run that holds a turn (CPU_TURN_HELD in its environment: a test that starts pytest,
a gate's own pytest) takes none. The state is ~/.argonia/locks/cpu.* (each file locked by its owner; a dead
owner's file is cleared), the same folder heavy uses."""
from __future__ import annotations

import contextlib
import fcntl
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # the repo root, for tools.cpu_room
from tools import cpu_room  # noqa: E402

SETTLE = 5.0   # seconds a newly admitted run is counted as one core not yet in the processor reading
D = os.environ.get("CPU_TURN_DIR") or os.path.expanduser("~/.argonia/locks")


def _held(prefix: str) -> list[dict]:
    out = []
    for n in os.listdir(D):
        if not n.startswith(prefix):
            continue
        p = os.path.join(D, n)
        try:
            with open(p, "r+") as f:
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)   # nobody holds it: its owner is gone
                    os.unlink(p)
                except OSError:
                    out.append(json.loads(f.read() or "{}"))
        except (OSError, ValueError):
            pass
    return out


def _file(kind: str, rec: dict):
    f = open(os.path.join(D, f"cpu.{kind}.{os.getpid()}"), "w+")
    fcntl.flock(f, fcntl.LOCK_EX)
    f.write(json.dumps(rec))
    f.flush()
    return f


def _drop(f) -> None:
    try:
        os.unlink(f.name)
    except OSError:
        pass
    f.close()


def order(w: dict) -> tuple:
    """Who goes first among the waiting: a landing's gate, then the longest waiting."""
    return (0 if w.get("landing") else 1, w.get("t0", 0), w.get("pid", 0))


@contextlib.contextmanager
def turn(what: str, poll: float = 2.0):
    if os.environ.get("CPU_TURN_HELD") or os.environ.get("CPU_TURN_OFF"):
        yield
        return
    os.makedirs(D, exist_ok=True)
    me = {"t0": time.time(), "pid": os.getpid(), "landing": os.environ.get("LANE_LANDING") == "1", "what": what[:120]}
    wait = _file("wait", me)
    run, said = None, False
    try:
        while run is None:
            with open(os.path.join(D, "cpu.admit"), "w") as gate:
                fcntl.flock(gate, fcntl.LOCK_EX)
                running, waiting = _held("cpu.run."), _held("cpu.wait.")
                first = min(waiting, key=order, default=me)
                now = time.time()
                if order(first) >= order(me) and (
                        not running or cpu_room.fits(
                            sum(1 for r in running if now - r.get("at", 0) < SETTLE), nice_free=os.nice(0) == 0)):
                    _drop(wait)
                    wait = None
                    run = _file("run", {**me, "at": time.time()})
            if run is None:
                if not said:
                    ahead = sum(1 for w in waiting if order(w) < order(me))
                    print(f"cpu turn: {what[:60]} waits behind {len(running)} running "
                          f"({'; '.join(r.get('what', '?')[:50] for r in running)}) and {ahead} ahead of it",
                          file=sys.stderr, flush=True)
                    said = True
                time.sleep(poll)
        if said:
            print(f"cpu turn: {what[:60]} admitted after {time.time() - me['t0']:.0f} s", file=sys.stderr, flush=True)
        os.environ["CPU_TURN_HELD"] = "1"
        yield
    finally:
        os.environ.pop("CPU_TURN_HELD", None)
        for f in (wait, run):
            if f is not None:
                _drop(f)
