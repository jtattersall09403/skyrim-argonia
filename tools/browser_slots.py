"""Software-rendered headless browsers (the look daemon's renders, the studio's browser tests, the art look tools) are
admitted by the machine's measured processor room, never a count. A software-rendered render is processor-bound: ten
at once on four cores made a 30-second still take fifteen minutes. A render is admitted when the busy cores now
(tools/cpu_room.py), plus 1 core for each render admitted in the last SETTLE (5) seconds whose use does not yet show,
plus the 1 core it needs, are within the machine's cores; a render alone always is. A caller not admitted waits in the
foreground, saying so once and saying when it is admitted. ARGONIA_BROWSER_SLOTS=0 means no admission at all (tests).

Waiters are served in arrival order: each holds a flock'd ticket (browser-wait-<ns>-<pid>.lock) in the same folder, and
is admitted only when no older live ticket of its class is ahead of it (an interactive render, which counts niced work
as room, queues only behind older interactive renders; batch work queues behind every older waiter), so a newcomer
that polls at a lucky moment never jumps one that has waited. A dead waiter's ticket is cleared by the flock test.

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


def _live(p: Path) -> int | None:
    """An open fd on a held claim file, or None (its owner is gone: the file is removed)."""
    try:
        fd = os.open(p, os.O_RDWR)
    except OSError:
        return None
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)   # nobody holds it: its owner is gone
        os.close(fd)
        p.unlink(missing_ok=True)
        return None
    except BlockingIOError:
        return fd


def _ticket(interactive: bool) -> tuple[int, str]:
    """Take a place in the queue: a held file named by arrival time."""
    d = slot_dir()
    d.mkdir(parents=True, exist_ok=True)
    name = f"browser-wait-{time.time_ns():020d}-{os.getpid()}-{'i' if interactive else 'b'}.lock"
    fd = os.open(d / name, os.O_RDWR | os.O_CREAT, 0o644)
    fcntl.flock(fd, fcntl.LOCK_EX)
    return fd, name


def _ahead(d: Path, interactive: bool, mine: str | None) -> bool:
    """Whether a live older waiter of this caller's class stands ahead of it (a newcomer has none older than it only
    when nobody of its class waits)."""
    for p in sorted(d.glob("browser-wait-*.lock")):
        if p.name == mine:
            return False
        if interactive and not p.name.endswith("-i.lock"):
            continue
        fd = _live(p)
        if fd is not None:
            os.close(fd)
            return True
    return False


def _try(what: str, interactive: bool = False, ticket: str | None = None) -> int | None:
    """Claim a holder file if no older waiter is ahead and the processor room allows, else None."""
    d = slot_dir()
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "browser-admit.lock", "w") as gate:
        fcntl.flock(gate, fcntl.LOCK_EX)
        if _ahead(d, interactive, ticket):
            return None
        now, running, recent = time.time(), 0, 0
        for p in d.glob("browser-run-*.lock"):
            fd = _live(p)
            if fd is None:
                continue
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
            fd = _try(what, interactive)
            if fd is None:
                tfd, ticket = _ticket(interactive)
                t0 = time.time()
                print(f"waiting for a browser slot (no processor room machine-wide, or an older waiter first): {what}",
                      flush=True)
                try:
                    while fd is None:
                        threading.Event().wait(0.5)
                        fd = _try(what, interactive, ticket)
                finally:
                    os.close(tfd)
                    (slot_dir() / ticket).unlink(missing_ok=True)
                print(f"browser slot admitted after {time.time() - t0:.0f} s: {what}", flush=True)
            _held["fd"] = fd
        _held["depth"] += 1
        try:
            yield
        finally:
            _held["depth"] -= 1
            if _held["depth"] == 0:
                os.close(_held["fd"])
                _held["fd"] = None
