"""Admission of heavy jobs by measured memory, machine-wide across every worktree.

A heavy job of a kind starts when the kind's expected peak fits in the memory available now: MemAvailable, less the
growth still owed by the heavy jobs already running (each one's expected peak less what its process tree holds now),
less RESERVE. Otherwise it waits, in arrival order, a job the play machine or the landing queue waits on first
(ARGONIA_HEAVY_PRIORITY=1), printing what it waits for. Each run's peak resident memory (its whole process tree,
sampled every two seconds) is written to the kind's record when it ends, and the kind's expected peak is always
measured: the median of its last three peaks and a 15 % margin, never above the largest of its last five. A kind with
no run yet expects the largest peak measured in its family (the kind's first word: questcheck, seed-forms, ...), else
the largest of any kind; never a figure written by hand. A new builder keeps its kind's peaks: a build's memory
moves with what it builds, not with each change to its code (2026-12-07: keying peaks to the builder's hash sent half
of all admissions, 173 of 336 in a day, in at a guessed 5.5 GB, with 9,150 s of waiting, for steps that peak at 2.2).

RESERVE (2.0 GB, measured 2026-12-05): the studio server 0.83 GB, the look daemon 0.65 GB and every Claude session
0.92 GB hold 2.4 GB that MemAvailable already leaves out; the reserve is their growth (a studio scene load doubles
the server) and the page cache the builds read through. Seed estimates are today's measured peaks.

    with heavy_lock("place build"):            # in Python; re-entrant within one process
    python3 -m tools.places.heavy_lock run --kind seed-forms -- <command...>    # from a script (plugin.sh)
    python3 -m tools.places.heavy_lock bound --kind K   # the heap bound plugin.sh gives a kind: its estimate and a quarter
    python3 -m tools.places.heavy_lock status   # running, waiting, and each kind's estimate
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path

GB = 2**30
RESERVE = float(os.environ.get("ARGONIA_HEAVY_RESERVE_GB", "2.0")) * GB
UNMEASURED_GB = 5.5   # only when nothing at all has been measured on this machine yet
MARGIN = 1.15         # over the median of a kind's last three measured peaks
HEAP_HEADROOM = 1.25   # a seed's GC heap bound is its kind's measured peak and a quarter (plugin.sh), never a round number
STUCK_S = float(os.environ.get("ARGONIA_HEAVY_STUCK_S", "30"))
_depth = 0
_held = None
WAITED = 0.0   # seconds this process has waited to be admitted: a build's report subtracts it from its own time
_mutex = threading.RLock()


def lock_dir() -> Path:
    f = os.environ.get("ARGONIA_PLACES_LOCK_FILE")
    return Path(f).parent / (Path(f).stem + ".pool") if f else Path.home() / ".argonia" / "locks" / "heavy"


def mem_available() -> float:
    if os.environ.get("ARGONIA_HEAVY_MEM_GB"):                       # tests
        return float(os.environ["ARGONIA_HEAVY_MEM_GB"]) * GB
    for ln in Path("/proc/meminfo").read_text().splitlines():
        if ln.startswith("MemAvailable:"):
            return int(ln.split()[1]) * 1024
    return 0.0


def tree_rss(pid: int) -> float:
    """Resident bytes of a process and all its descendants."""
    kids: dict[int, list[int]] = {}
    rss: dict[int, int] = {}
    page = os.sysconf("SC_PAGE_SIZE")
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            ppid = int((d / "stat").read_text().rsplit(")", 1)[1].split()[1])
            rss[int(d.name)] = int((d / "statm").read_text().split()[1]) * page
        except (OSError, ValueError, IndexError):
            continue
        kids.setdefault(ppid, []).append(int(d.name))
    total, todo = 0, [pid]
    while todo:
        p = todo.pop()
        total += rss.get(p, 0)
        todo += kids.get(p, [])
    return float(total)


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _read(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


def estimates(d: Path) -> dict:
    return _read(d / "estimates.json") or {}


EXPECT: dict = {}   # kind -> the peak its caller expects of this run (GB), from the caller's own measures


def estimate(d: Path, kind: str) -> float | None:
    """The kind's expected peak in bytes: the median of its last three measured runs and 15 %, never above the largest of the last five; else today's seed, else None.
    A caller that knows this run's own measured peak (a world rebuild: its largest stale stage's) gives it, and the larger
    of the two stands."""
    if kind in EXPECT:
        own = _estimate(d, kind)
        return max(own or 0.0, EXPECT[kind] * GB)
    return _estimate(d, kind)


def _estimate(d: Path, kind: str) -> float | None:
    e = {k: v for k, v in estimates(d).items() if not k.startswith("_") and v}
    runs = e.get(kind)
    if runs:
        last = sorted(runs[-3:])
        return min(max(runs[-5:]), last[len(last) // 2] * MARGIN) * GB   # a cure counts at once
    family = [max(v[-5:]) for k, v in e.items() if k.split()[0] == kind.split()[0]]
    if family or e:
        return max(family or [max(v[-5:]) for v in e.values()]) * GB
    return None


def _entries(d: Path, sub: str) -> list[tuple[Path, dict]]:
    out = []
    for f in sorted((d / sub).glob("*")):
        e = _read(f)
        if e and _alive(e["pid"]):
            out.append((f, e))
        elif e is not None or not f.exists():
            f.unlink(missing_ok=True)
    return out


def _fits(d: Path, kind: str) -> tuple[bool, str]:
    running = _entries(d, "running")
    names = "; ".join(f"{e['kind']} pid {e['pid']} in {e['cwd']}" for _, e in running) or "none"
    est = estimate(d, kind)
    if est is None:
        est = UNMEASURED_GB * GB   # no measured run yet: admitted as the largest kind measured, never alone
    if not running:   # alone on the machine it runs, whatever its estimate: waiting could never make more room
        return True, f"{kind} runs alone"
    owed = sum(max(0.0, e["est"] - tree_rss(e["pid"])) for _, e in running)
    avail = mem_available()
    free = avail - owed - RESERVE
    return est <= free, (f"{kind} needs {est / GB:.1f} GB, free {free / GB:.1f} GB (available {avail / GB:.1f}, still "
                         f"owed to running jobs {owed / GB:.1f}, reserve {RESERVE / GB:.1f}); running: {names}")



RELEASE = "release-idle-daemons"   # in the lock folder: a first-class job short of memory asks idle look daemons to quit


def ask_release(kind: str) -> None:
    f = lock_dir() / RELEASE
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(kind + "\n")


def release_asked() -> float:
    """When a first-class job last asked idle look daemons for their memory (seconds since the epoch), or 0."""
    try:
        return (lock_dir() / RELEASE).stat().st_mtime
    except OSError:
        return 0.0


def release_by() -> str:
    try:
        return (lock_dir() / RELEASE).read_text().strip()
    except OSError:
        return "?"

def acquire(kind: str) -> Path:
    """Wait to be admitted; return the running entry (the job counts as running while it exists)."""
    global WAITED
    d = lock_dir()
    for sub in ("queue", "running"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    # 0: what the play machine or the landing waits on; 1: work; 2: a measurement, which never goes ahead of work
    prio = {"1": "0", "2": "2"}.get(os.environ.get("ARGONIA_HEAVY_PRIORITY", ""), "1")
    name = f"{prio}-{time.time_ns():020d}-{os.getpid()}"
    me = {"kind": kind, "pid": os.getpid(), "cwd": os.getcwd()}
    ticket = d / "queue" / name
    ticket.write_text(json.dumps(me))
    t0, said = time.time(), ""
    try:
        while True:
            with open(d / "admit.lock", "w") as m:
                fcntl.flock(m, fcntl.LOCK_EX)
                ticket.touch()   # this waiter is alive and runs this code: its ticket is fresh
                # the head of the queue by class then arrival, among the waiters that keep their tickets fresh: a ticket
                # untouched for STUCK_S belongs to older admission code (a lane's own worktree) that never admits it,
                # and never holds up the machine; a later ticket never goes ahead of a fresh one
                now = time.time()
                q = [(f, e) for f, e in _entries(d, "queue") if f == ticket or now - f.stat().st_mtime < STUCK_S]
                first = bool(q) and q[0][0] == ticket
                ok, why = _fits(d, kind)
                if first and ok:
                    est = estimate(d, kind) or UNMEASURED_GB * GB
                    run = d / "running" / name
                    run.write_text(json.dumps({**me, "est": est,
                                               "since": time.strftime("%H:%M:%S")}))
                    WAITED += time.time() - t0
                    print(f"heavy: admitted {kind} at {time.strftime('%H:%M:%S')} after {time.time() - t0:.0f} s waiting (admission {VERSION}, expects {(est or 0) / GB:.1f} GB)", file=sys.stderr, flush=True)
                    return run
            if prio == "0" and first and time.time() - release_asked() > 60:
                ask_release(kind)   # what the play machine waits on: idle look daemons give their memory back now
            line = why if first else f"waiting in turn behind {q[0][1]['kind']} pid {q[0][1]['pid']}; {why}"
            head = line.split(": running:")[-1] if "running:" in line else line   # said again only when the jobs change
            if head != said:
                print(f"heavy: waiting: {line}", flush=True)
                said = head
            time.sleep(2.0)
    finally:
        ticket.unlink(missing_ok=True)


def record(d: Path, kind: str, peak: float) -> None:
    with open(d / "admit.lock", "w") as m:
        fcntl.flock(m, fcntl.LOCK_EX)
        e = estimates(d)
        e.pop("_code", None)
        e[kind] = (e.get(kind) or [])[-4:] + [round(peak / GB, 2)]
        tmp = d / "estimates.json.tmp"
        tmp.write_text(json.dumps(e, indent=1, sort_keys=True) + "\n")
        tmp.replace(d / "estimates.json")


def _world(kind: str):
    """A heavy job other than the world rebuild reads the world: it holds the world lock shared, so no world stage
    changes the world under it (tools/newworld/worldlock.py)."""
    if kind == "world rebuild" or _depth:
        from contextlib import nullcontext
        return nullcontext()
    from tools.newworld import worldlock
    return worldlock.read(kind)


@contextmanager
def heavy_lock(kind: str = "place build", expect_gb: float | None = None):
    global _depth, _held
    if expect_gb is not None:
        EXPECT[kind] = expect_gb
    if os.environ.get("ARGONIA_PLACES_NO_LOCK") == "1" or os.environ.get("ARGONIA_HEAVY_HELD") == "1":
        yield      # a job started inside an admitted job is that job: it never queues behind its own parent
        return
    with _mutex, _world(kind):
        peak, stop = [0.0], threading.Event()
        if _depth == 0:
            _held = acquire(kind)
            t_run = time.time()

            def sample():
                while not stop.wait(2.0):
                    peak[0] = max(peak[0], tree_rss(os.getpid()))
            threading.Thread(target=sample, daemon=True).start()
        _depth += 1
        try:
            yield
        finally:
            _depth -= 1
            if _depth == 0:
                stop.set()
                peak[0] = max(peak[0], tree_rss(os.getpid()))
                _held.unlink(missing_ok=True)
                _held = None
                print(f"heavy: done {kind} at {time.strftime('%H:%M:%S')} in {time.time() - t_run:.0f} s, peak "
                      f"{peak[0] / GB:.1f} GB", file=sys.stderr, flush=True)   # each heavy step's seconds in the log
                if peak[0] > 0.2 * GB:      # a run that stopped at once measures nothing
                    record(lock_dir(), kind, peak[0])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.places.heavy_lock")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run a command once admitted")
    r.add_argument("--kind", default="heavy")
    r.add_argument("command", nargs=argparse.REMAINDER)
    sub.add_parser("status", help="running and waiting jobs, and each kind's estimate")
    b = sub.add_parser("bound", help="the kind's heap bound in hex bytes (its measured estimate and a quarter), or nothing")
    b.add_argument("--kind", required=True)
    a = ap.parse_args(argv)
    d = lock_dir()
    if a.cmd == "status":
        print(f"admission {VERSION} ({__file__}); available {mem_available() / GB:.1f} GB, reserve {RESERVE / GB:.1f} GB")
        for s in ("running", "queue"):
            for _, e in _entries(d, s) if (d / s).is_dir() else []:
                print(f"{s}: {e['kind']} pid {e['pid']} in {e['cwd']}")
        for k in sorted(set(estimates(d)) - {"_code"}):
            print(f"estimate {k}: {(estimate(d, k) or 0) / GB:.1f} GB (measured runs {estimates(d).get(k, [])})")
        return 0
    if a.cmd == "bound":
        e = estimate(d, a.kind)
        print(hex(int(e * HEAP_HEADROOM)) if e else "")
        return 0
    cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
    with heavy_lock(a.kind):
        return subprocess.run(cmd, env={**os.environ, "ARGONIA_HEAVY_HELD": "1"}).returncode


# One program for the machine: a lane's worktree runs the main tree's copy of this file, so a rule change reaches every
# lane at once, without a rebase (ARGONIA_HEAVY_OWN=1 runs this copy: tests, and the main tree itself)
VERSION = __import__("hashlib").sha256(Path(__file__).read_bytes()).hexdigest()[:12]


def _machine_copy() -> Path | None:
    if os.environ.get("ARGONIA_HEAVY_OWN") == "1":
        return None
    try:
        common = subprocess.run(["git", "-C", str(Path(__file__).parent), "rev-parse", "--path-format=absolute",
                                 "--git-common-dir"], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    main_copy = Path(common).parent / "tools" / "places" / "heavy_lock.py"
    return main_copy if common and main_copy.is_file() and main_copy.resolve() != Path(__file__).resolve() else None


if (_mc := _machine_copy()) is not None:
    import importlib.util as _iu
    _spec = _iu.spec_from_file_location("argonia_heavy_lock_machine", _mc)
    _m = _iu.module_from_spec(_spec)
    os.environ["ARGONIA_HEAVY_OWN"] = "1"      # the machine copy runs as itself
    _spec.loader.exec_module(_m)
    heavy_lock, acquire, record, estimate, estimates, lock_dir, mem_available, tree_rss, VERSION = (
        _m.heavy_lock, _m.acquire, _m.record, _m.estimate, _m.estimates, _m.lock_dir, _m.mem_available, _m.tree_rss,
        getattr(_m, "VERSION", "main-before-versions"))
    _entries, _holders_of, main = _m._entries, getattr(_m, "_holders", None), _m.main
    globals().update({k: getattr(_m, k) for k in ("SLOTS", "RESERVE", "SEED_GB") if hasattr(_m, k)})
    del WAITED   # read through the machine copy (module __getattr__ below), which counts it

    def __getattr__(name):
        return getattr(_m, name)

if __name__ == "__main__":
    sys.exit(main())
