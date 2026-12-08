"""The world's outputs change only while nobody reads them: one machine-wide reader-writer lock on out/newworld.

A world rebuild that writes (tools/newworld/rebuild.py `run`) is the writer: it takes the lock before its first stage
and holds it to its end, so its outputs (the world file, the creatures, the ground) switch in together, never under a
reader. A reader holds it shared for as long as it reads the world: the shared test's pass (tooling/ready_build.sh,
by `python3 -m tools.newworld.worldlock read -- <command>`) and every place build or check (tools/places/heavy_lock.py,
admitted kinds other than the rebuild's). Readers run side by side.

The writer goes first once it asks: it takes the gate, so no new reader starts, then waits for the readers already
reading to end. A reader takes the gate only for the moment it joins. A reader inside a reader (a place build inside
the shared test's pass) is the same reader: ARGONIA_WORLD_READ marks it, so it never waits on a writer that waits on its
parent. The locks live in ~/.argonia/locks (ARGONIA_WORLD_LOCK_DIR for tests).

    python3 -m tools.newworld.worldlock read -- <command...>     run a command as a reader
    python3 -m tools.newworld.worldlock status                    who holds or waits
"""
from __future__ import annotations

import fcntl
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

MARK = "ARGONIA_WORLD_READ"


def lock_dir() -> Path:
    d = Path(os.environ.get("ARGONIA_WORLD_LOCK_DIR") or Path.home() / ".argonia" / "locks")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _say(what: str) -> None:
    print(f"world lock: {what} at {time.strftime('%H:%M:%S')}", file=sys.stderr, flush=True)


@contextmanager
def read(who: str = "reader"):
    """Hold the world shared while reading it; nested readers are the outer one."""
    if os.environ.get(MARK) == "1":
        yield
        return
    d = lock_dir()
    gate = open(d / "world.gate", "a+")
    world = open(d / "world.lock", "a+")
    try:
        try:
            fcntl.flock(gate, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            _say(f"{who} waits: the world is being rebuilt")
            fcntl.flock(gate, fcntl.LOCK_SH)
        fcntl.flock(world, fcntl.LOCK_SH)
        fcntl.flock(gate, fcntl.LOCK_UN)
        os.environ[MARK] = "1"
        try:
            yield
        finally:
            os.environ.pop(MARK, None)
    finally:
        world.close()
        gate.close()


@contextmanager
def write(who: str = "world rebuild", timeout: float | None = None):
    """Hold the world alone: no new reader joins, the readers reading finish first. With `timeout`, give up (raise
    TimeoutError, the gate let go) when the readers have not ended within that many seconds."""
    d = lock_dir()
    gate = open(d / "world.gate", "a+")
    world = open(d / "world.lock", "a+")
    try:
        fcntl.flock(gate, fcntl.LOCK_EX)
        try:
            fcntl.flock(world, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            _say(f"{who} waits for the readers reading the world to end (the shared test, place builds and checks)")
            end = None if timeout is None else time.time() + timeout
            while True:
                try:
                    fcntl.flock(world, fcntl.LOCK_EX | (fcntl.LOCK_NB if end else 0))
                    break
                except BlockingIOError:
                    if time.time() >= end:
                        _say(f"{who} gives the world back: its readers did not end within {timeout:.0f} s")
                        raise TimeoutError("the world's readers did not end") from None
                    time.sleep(1.0)
        (d / "world.writer").write_text(f"{os.getpid()} {who} {time.strftime('%H:%M:%S')}\n")
        _say(f"{who} holds the world")
        try:
            yield
        finally:
            (d / "world.writer").unlink(missing_ok=True)
            _say(f"{who} let the world go")
    finally:
        world.close()
        gate.close()


def main(argv: list[str]) -> int:
    if argv[:1] == ["status"]:
        w = lock_dir() / "world.writer"
        print(f"writer: {w.read_text().strip()}" if w.exists() else "writer: none")
        return 0
    if argv[:1] == ["read"] and "--" in argv:
        cmd = argv[argv.index("--") + 1:]
        with read(" ".join(cmd)[:60]):
            return subprocess.call(cmd)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
