"""A machine-wide cap on software-rendered headless browsers working at once (the look daemon's renders, the studio's
browser tests, the art look tools). Each holds one of N slots (ARGONIA_BROWSER_SLOTS, default 3) while it renders; a
caller beyond N waits in the foreground for a slot, saying so once. Ten at once on four cores made a 30-second still
take fifteen minutes; three at once keep each near its idle time.

The slots are flock'd files in ~/.argonia/locks (ARGONIA_BROWSER_SLOT_DIR overrides): the kernel drops a slot when its
holder exits, so a crash never leaves one held. Re-entrant within one process.
"""
from __future__ import annotations

import fcntl
import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path

_held: dict = {"fd": None, "depth": 0}
_mutex = threading.RLock()


def slots() -> int:
    try:
        return max(1, int(os.environ.get("ARGONIA_BROWSER_SLOTS") or 3))
    except ValueError:
        return 3


def slot_dir() -> Path:
    return Path(os.environ.get("ARGONIA_BROWSER_SLOT_DIR") or Path.home() / ".argonia" / "locks")


def _try(n: int, what: str) -> int | None:
    d = slot_dir()
    d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        fd = os.open(d / f"browser-slot-{i}.lock", os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            continue
        os.ftruncate(fd, 0)
        os.pwrite(fd, f"pid {os.getpid()} {what} since {time.strftime('%H:%M:%S')}".encode(), 0)
        return fd
    return None


@contextmanager
def browser_slot(what: str = "a headless browser"):
    """Hold one of the machine's browser slots for the body; waits (in the foreground) while all are taken."""
    if os.environ.get("ARGONIA_BROWSER_SLOTS") == "0":
        yield
        return
    with _mutex:
        if _held["depth"] == 0:
            n, said = slots(), False
            fd = _try(n, what)
            while fd is None:
                if not said:
                    print(f"waiting for a browser slot ({n} in use machine-wide): {what}", flush=True)
                    said = True
                threading.Event().wait(0.5)
                fd = _try(n, what)
            _held["fd"] = fd
        _held["depth"] += 1
        try:
            yield
        finally:
            _held["depth"] -= 1
            if _held["depth"] == 0:
                os.close(_held["fd"])
                _held["fd"] = None
