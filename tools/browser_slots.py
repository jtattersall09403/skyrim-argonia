"""Software-rendered headless browsers (the look daemon's renders, the studio's browser tests, the art look tools) are
admitted by the machine's measured processor room, never a count. A software-rendered render is processor-bound: ten
at once on four cores made a 30-second still take fifteen minutes. A render is admitted when the busy cores now
(tools/cpu_room.py), plus 1 core for each render admitted in the last SETTLE (5) seconds whose use does not yet show,
plus the 1 core it needs, are within the machine's cores; a render alone always is. A caller not admitted waits in the
foreground, saying so once. ARGONIA_BROWSER_SLOTS=0 means no admission at all (tests).

Each holder owns a flock'd file in ~/.argonia/locks (ARGONIA_BROWSER_SLOT_DIR overrides) holding its start time: the
kernel drops the claim when its holder exits, so a crash never leaves one. Re-entrant within one process.
"""
from __future__ import annotations

import fcntl
import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from tools import cpu_room

SETTLE = 5.0

_held: dict = {"fd": None, "depth": 0}
_mutex = threading.RLock()


def slot_dir() -> Path:
    return Path(os.environ.get("ARGONIA_BROWSER_SLOT_DIR") or Path.home() / ".argonia" / "locks")


def _try(what: str, interactive: bool = False) -> int | None:
    """Claim a holder file if the processor room allows, else None."""
    d = slot_dir()
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "browser-admit.lock", "w") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        now, running, recent = time.time(), 0, 0
        for p in d.glob("browser-run-*.lock"):
            try:
                fd = os.open(p, os.O_RDWR)
            except OSError:
                continue
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)   # nobody holds it: its owner is gone
                os.close(fd)
                p.unlink(missing_ok=True)
                continue
            except BlockingIOError:
                pass
            running += 1
            try:
                if now - float(os.pread(fd, 40, 0).split()[0]) < SETTLE:
                    recent += 1
            except (ValueError, IndexError):
                pass
            os.close(fd)
        if running and not cpu_room.fits(recent, nice_free=interactive):
            return None
        fd = os.open(d / f"browser-run-{os.getpid()}-{time.time_ns()}.lock", os.O_RDWR | os.O_CREAT, 0o644)
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.ftruncate(fd, 0)
        os.pwrite(fd, f"{now:.3f} pid {os.getpid()} {what} since {time.strftime('%H:%M:%S')}".encode(), 0)
        return fd


@contextmanager
def browser_slot(what: str = "a headless browser", interactive: bool = False):
    """Be admitted by the machine's processor room for the body; waits (in the foreground) until there is room.
    `interactive`: a render an agent waits on at the normal priority (the look daemon): niced batch work counts as
    room, since the scheduler gives the processors to the render first."""
    if os.environ.get("ARGONIA_BROWSER_SLOTS") == "0":
        yield
        return
    with _mutex:
        if _held["depth"] == 0:
            said = False
            fd = _try(what, interactive)
            while fd is None:
                if not said:
                    print(f"waiting for a browser slot (no processor room machine-wide): {what}", flush=True)
                    said = True
                threading.Event().wait(0.5)
                fd = _try(what, interactive)
            _held["fd"] = fd
        _held["depth"] += 1
        try:
            yield
        finally:
            _held["depth"] -= 1
            if _held["depth"] == 0:
                os.close(_held["fd"])
                _held["fd"] = None
