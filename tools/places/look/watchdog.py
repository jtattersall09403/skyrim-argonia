"""A look call is never silent past what its verb has ever taken: the daemon times each render against its own
history and, past the deadline, fails it with what it was doing, so the agent retries or reports a cause.

    deadline(key, rows)  MULT times the longest that verb has taken in this checkout's session log (`at`, or `in at`
                         for a call inside a room), never under FLOOR_S; DEFAULT_S before MIN_ROWS rows exist.
                         Measured over every checkout's session logs on 2026-12-19: `at` 506 calls, median 44 s, p99
                         448 s, max 875 s; `in at` 408, p99 342 s, max 675 s; `in overview` max 364 s. The longest is
                         about twice the p99, so twice the longest is a render no load seen yet explains.
    Watch(key, ...)      a timer around one call (a call of numbers or hands, interrupt=True: a TimeoutError is
                         raised in its thread, so a move that cannot finish fails with the report and the daemon
                         serves on; 2026-12-20: a move blocked every later verb past ten minutes until a reset);
                         around one render: at the deadline it writes the report (the daemon's own stack, the
                         page's last errors and console lines, its renderer processes and their processor use) to the
                         daemon log, then kills the page's renderer processes, so the blocked page call raises and the
                         browser slot is freed; `report` is then the render's error, and the daemon opens a fresh page
                         on the next call. A call still blocked GRACE_S after that (Playwright leaves a call on a killed
                         renderer's page pending for ever: measured 2026-12-20, a daemon blocked 2 h in its event loop)
                         is `wedged`: the daemon's own `wedged` hook ends it, so the next caller starts a fresh one; its
                         sessions are files and nothing of them is lost.
"""
from __future__ import annotations

import json
import os
import signal
import sys
import threading
import time
import traceback
from pathlib import Path

MULT = 2.0
FLOOR_S = 300.0
DEFAULT_S = 1800.0   # twice the longest `at` measured over every checkout (875 s)
GRACE_S = 60.0       # after a render's renderer is killed: its blocked page call raises within this, or never
MIN_ROWS = 20


def key_of(verb: str, args: list) -> str:
    return f"in {args[1]}" if verb == "in" and len(args) > 1 else verb


def history(log: Path) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    try:
        lines = log.read_text().splitlines()
    except OSError:
        return out
    for ln in lines:
        try:
            r = json.loads(ln)
            out.setdefault(key_of(r["verb"], list(r.get("args") or [])), []).append(r["ms"] / 1000)
        except (ValueError, KeyError, TypeError):
            continue
    return out


def deadline(key: str, rows: dict[str, list[float]]) -> float:
    xs = rows.get(key) or []
    if len(xs) < MIN_ROWS:
        return DEFAULT_S
    return max(FLOOR_S, MULT * max(xs))


def renderers(root: int) -> list[int]:
    """The browser renderer processes under `root` (the daemon), by /proc."""
    kids: dict[int, list[int]] = {}
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            ppid = int((p / "stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, IndexError, ValueError):
            continue
        kids.setdefault(ppid, []).append(int(p.name))
    out, todo = [], [root]
    while todo:
        for c in kids.get(todo.pop(), []):
            todo.append(c)
            try:
                if b"--type=renderer" in Path(f"/proc/{c}/cmdline").read_bytes():
                    out.append(c)
            except OSError:
                pass
    return out


def cpu_s(pid: int) -> float:
    try:
        f = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return (int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK")
    except (OSError, IndexError, ValueError):
        return 0.0


class Watch:
    def __init__(self, key: str, limit_s: float, thread_id: int, page_errors: list | None = None,
                 root: int | None = None, log=print, kill=True, interrupt=False, wedged=None, grace_s: float = GRACE_S):
        self.key, self.limit, self.tid, self.errors = key, limit_s, thread_id, page_errors
        self.interrupt = interrupt
        self.root, self.log, self.kill = root or os.getpid(), log, kill
        self.report: str | None = None
        self.t0 = time.time()
        self._timer = threading.Timer(limit_s, self._fire)
        self._timer.daemon = True
        self._grace = threading.Timer(grace_s, self._wedged) if wedged else None
        if self._grace:
            self._grace.daemon = True
        self.wedged = wedged

    def __enter__(self):
        self._timer.start()
        return self

    def __exit__(self, *exc):
        self._timer.cancel()
        if self._grace:
            self._grace.cancel()
        return False

    def _wedged(self):
        self.log(f"look daemon: the look call `{self.key}` is still blocked {time.time() - self.t0:.0f} s in, its renderer "
                 "killed: wedged, the daemon ends so the next call starts a fresh one")
        self.wedged()

    def _fire(self):
        frame = sys._current_frames().get(self.tid)
        stack = "".join(traceback.format_stack(frame)[-8:]) if frame else "(no stack)"
        rs = renderers(self.root)
        procs = ", ".join(f"pid {p} {cpu_s(p):.0f} s of processor" for p in rs) or "none"
        self.report = (f"the look call `{self.key}` ran {time.time() - self.t0:.0f} s, past its deadline of "
                       f"{self.limit:.0f} s (twice the longest it has taken here); its renderer processes: {procs}; "
                       f"the page's last errors and console lines: {(self.errors or [])[-8:] or 'none'}; "
                       f"the daemon was at:\n{stack}")
        self.log(f"look daemon: {self.report}")
        if self.interrupt:   # a call of numbers or hands (no page): a TimeoutError raised in its thread at its next
            import ctypes     # Python step ends it, so the daemon answers with this report and serves the next call
            ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(self.tid), ctypes.py_object(TimeoutError))
        if self.kill:   # the blocked page call raises once its renderer is gone, and the browser slot is freed
            for p in rs:
                try:
                    os.kill(p, signal.SIGKILL)
                except OSError:
                    pass
        if self._grace:
            self._grace.start()
