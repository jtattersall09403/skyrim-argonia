"""Admission of heavy jobs by measured memory, machine-wide across every worktree.

A heavy job of a kind starts when the kind's expected peak fits in the memory free now: MemAvailable, less what the
running heavy jobs are still owed (each one's charge less what its process tree holds now), less RESERVE. A running
job is charged its expected peak; a settled long-lived one (a look daemon, its scene loaded) its largest resident size
of the last ten minutes and the margin. Waiters go by class (what the play machine waits on first), then arrival;
when the head cannot fit, a job behind it that fits runs, the smallest first, until the head has been passed
PASS_HEAD_S (two minutes for what the play machine waits on), after which freed memory is kept for it. A first-class
job that waits asks every look daemon to finish its call and quit (tools/places/look/daemon.py). Each run's peak
resident memory (its whole process tree, sampled every two seconds) is written to the kind's record when it ends.

The world (out/newworld: the world file and what is built on it) is granted in the same decision as memory. A job
declares what it does to the world: `read` (a place build or check, the shared test's pass: the default), `write` (a
world rebuild) or `none` (a studio's look daemon); it is admitted only when its memory fits and its world is free for
it, both at once, and never holds one while it waits for the other. A writer runs alone among readers and writers; a
reader is not admitted while a writer runs, nor after an older writer that waits and fits for memory (a writer short
of memory bars no reader). A job started inside a world grant (`ARGONIA_WORLD_GRANT`, set for the holder's children)
declares no world of its own: its parent's covers it, and it waits for memory alone.

RESERVE (1.0 GB) is the growth of what runs outside the lock: a studio scene load doubles its server (0.8 GB,
measured 2026-12-05); MemAvailable already leaves out what every process holds now, so the reserve is that growth
alone, not the 2.4 GB those processes hold.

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
RESERVE = float(os.environ.get("ARGONIA_HEAVY_RESERVE_GB", "1.0")) * GB
# a job that lives on after its work is loaded (a look daemon holds its scene between looks) is charged, once settled,
# what it measurably holds (its largest resident size of the last ten minutes and the margin), never its lifetime peak
LONG_LIVED = ("look daemon",)
SETTLE_S = 300.0
# when the head of the queue cannot fit, a job behind it that fits now runs, the smallest first; the head is passed
# only this long (a first-class head: what the play machine waits on) before memory freed is kept for it alone
AGE_S = float(os.environ.get("ARGONIA_HEAVY_AGE_S", "1200"))   # a measurement waiting this long is served as work
# a background step waiting this long waits as work: ten minutes, about the mean wait of the fixing jobs measured on
# 2026-12-08 (1,422 minutes over 144 waits), so a background step never waits much longer than work does
BG_AGE_S = float(os.environ.get("ARGONIA_HEAVY_BG_AGE_S", "600"))
PASS_HEAD_S = {"0": 120.0, "1": 600.0, "2": 600.0}
UNMEASURED_GB = 5.5   # only when nothing at all has been measured on this machine yet
MARGIN = 1.15         # over the median of a kind's last three measured peaks
HEAP_HEADROOM = 1.25   # a seed's GC heap bound is its kind's measured floor (else its measured peak) and a quarter (plugin.sh), never a round number
HEAP_FLOORS = Path(os.environ.get("ARGONIA_HEAP_FLOORS", "tools/ArgoniaPlugin/heap_floor.json"))   # (read from the tree plugin.sh runs in) kind -> the smallest GC heap (MB) its run completes under, measured by trying it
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



def tree_swap(pid: int) -> float:
    """Swapped-out bytes of a process and all its descendants: pages it will fault back into memory."""
    kids: dict[int, list[int]] = {}
    sw: dict[int, int] = {}
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            ppid = int((d / "stat").read_text().rsplit(")", 1)[1].split()[1])
            line = next((ln for ln in (d / "status").read_text().splitlines() if ln.startswith("VmSwap:")), "")
            sw[int(d.name)] = int(line.split()[1]) * 1024 if line else 0
        except (OSError, ValueError, IndexError, StopIteration):
            continue
        kids.setdefault(ppid, []).append(int(d.name))
    total, todo = 0, [pid]
    while todo:
        p = todo.pop()
        total += sw.get(p, 0)
        todo += kids.get(p, [])
    return float(total)


def tree_rss(pid: int) -> float:
    """Resident bytes of a process and all its descendants: the tree walked by each thread's children list, never every
    process on the machine (the sampler read /proc whole every two seconds: 26 to 42 s of a Helstrom check's time,
    2026-12-08)."""
    page = os.sysconf("SC_PAGE_SIZE")
    total, todo, seen = 0, [pid], set()
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            with open(f"/proc/{p}/statm") as f:
                total += int(f.read().split()[1]) * page
            tasks = os.listdir(f"/proc/{p}/task")
        except (OSError, ValueError, IndexError):
            continue
        for t in tasks:
            try:
                with open(f"/proc/{p}/task/{t}/children") as f:
                    todo += [int(x) for x in f.read().split()]
            except (OSError, ValueError):
                continue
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
UNMEASURED: dict = {}   # kind -> a light sub-command's measured peak (GB), charged until the kind measures its own


def estimate(d: Path, kind: str) -> float | None:
    """The kind's expected peak in bytes: the median of its last three measured runs and 15 %, never above the largest of the last five; else today's seed, else None.
    A caller that knows this run's own measured peak (a world rebuild: its largest stale stage's) gives it, and the larger
    of the two stands."""
    if kind in UNMEASURED and not current_runs(estimates(d), strict=True).get(kind):
        return UNMEASURED[kind] * GB
    if kind in EXPECT:
        own = _estimate(d, kind)
        return max(own or 0.0, EXPECT[kind] * GB)
    return _estimate(d, kind)


def heap_bound(d: Path, kind: str) -> str:
    """The GC heap bound plugin.sh gives a kind, in hex bytes: its measured floor (the smallest heap its run completed under,
    heap_floor.json) and a quarter, else its measured peak and a quarter (a peak that is itself reached under a bound
    would only ever grow it), else nothing."""
    try:
        floor = json.loads(HEAP_FLOORS.read_text()).get(kind)
    except (OSError, ValueError):
        floor = None
    if floor:
        return hex(int(floor * 1024 * 1024 * HEAP_HEADROOM))
    e = estimate(d, kind)
    return hex(int(e * HEAP_HEADROOM)) if e else ""


def memory_version() -> int:
    """The place tools' memory program of the job measuring or asking (tools/places MEMORY_VERSION; 1 before it)."""
    m = sys.modules.get("tools.places")
    return int(getattr(m, "MEMORY_VERSION", 1)) if m is not None else 1


def place_class(pid: str) -> str:
    """A place's class for a charge it has not measured: the generated places by their kind (outpost-m11-m63 is an
    outpost, tribal-camp-m2-m68 a tribal camp), a named place by itself."""
    import re
    return re.sub(r"-m\d+-m\d+$", "", pid)


def current_runs(raw: dict, strict: bool = False) -> dict[str, list[float]]:
    """Each kind's measured peaks of the program running now: a run of an earlier memory program never counts (its
    program held what this one no longer does); a kind with none of this program keeps its older runs (strict: is
    left out)."""
    ver, now = raw.get("_ver") or {}, memory_version()
    out = {}
    for k, v in raw.items():
        if k.startswith("_") or not v:
            continue
        vs = ver.get(k) or []
        vs = [1] * (len(v) - len(vs)) + vs
        mine = [x for x, n in zip(v, vs) if n == now]
        if mine or not strict:
            out[k] = mine or v
    return out


def known_places() -> set[str]:
    """The places a kind's words can name: from the asking checkout (its tools.places), else this file's, else the
    main tree's. The machine's installed copy lives outside any checkout: read from its own folder it found no place,
    so every place step took its family's largest run (an outpost's check charged 9.1 GB, 2026-12-08)."""
    roots = []
    m = sys.modules.get("tools.places")
    if m is not None and getattr(m, "__file__", None):
        roots.append(Path(m.__file__).resolve().parents[2])
    roots += [Path(__file__).resolve().parents[2], Path(os.environ.get("ARGONIA_MAIN") or Path.home() / "skyrim-argonia")]
    for r in roots:
        d = r / "newworld" / "places"
        if d.is_dir():
            return {p.name for p in d.iterdir() if p.is_dir() and (p / "place.json").exists()}
    return set()


def _estimate(d: Path, kind: str) -> float | None:
    words = kind.split()
    places = known_places()
    named = [w for w in words if w in places]
    if len(named) > 1:   # a step over several places: the sum of each place's own charge (never another place's)
        prefix = [w for w in words if w not in places]
        parts = [_estimate(d, " ".join(prefix + [pid])) for pid in named]
        if all(x is not None for x in parts):
            return sum(parts)
    raw = estimates(d)
    e = current_runs(raw)
    cur = current_runs(raw, strict=True)
    runs = cur.get(kind)
    if runs:
        # the largest peak measured for the kind by the program running now (its process tree, children included): a
        # charge below what the kind holds lets the machine into swap (2026-12-07 23:12)
        return max(runs) * GB
    # measured only by an earlier memory program: the same step at a place of its class measured now goes first (a
    # change that lowered a step's memory is charged from its own measurement at once: 2026-12-08, an outpost's check
    # still charged 9.1 GB from runs before the cut), then its own older runs, never a smaller place's for a larger one
    stale = e.get(kind) if kind not in cur else None
    top = {k: max(v) for k, v in e.items()}
    words = kind.split()
    # a kind not yet measured: the same step at a place of the same class first (outposts by outposts), then the same
    # step anywhere, then its verb, then its family
    places = known_places()
    if words and words[-1] in places:
        step = words[:-1]
        # the same step at single places (never a step over several, nor one named with an option's path)
        single = {k.split()[-1]: max(v) for k, v in cur.items() if k.split()[:-1] == step and k.split()[-1] in places}
        same_class = [m for pid, m in single.items() if place_class(pid) == place_class(words[-1])]
        if same_class:
            return max(same_class) * GB
        if stale:
            return max(stale) * GB
        single = {k.split()[-1]: m for k, m in top.items() if k.split()[:-1] == step and k.split()[-1] in places}
        same_class = [m for pid, m in single.items() if place_class(pid) == place_class(words[-1])]
        if same_class:   # its class measured only by an earlier program
            return max(same_class) * GB
        if single:   # no place of its class measured yet: the step's middle place, never the largest town's
            vals = sorted(single.values())
            return vals[len(vals) // 2] * GB
    if stale:
        return max(stale) * GB
    family = next(([m for k, m in top.items() if k.split()[:n] == words[:n]] for n in (3, 2, 1)
                   if any(k.split()[:n] == words[:n] for k in top)), [])
    if family or top:
        return max(family or top.values()) * GB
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



def charge(e: dict) -> float:
    """What a running job is charged: its expected peak; a settled long-lived job, its recent resident size and the
    margin (heavy_lock's sampler writes "recent", the largest resident size of the last ten minutes)."""
    if long_lived(e.get("kind")) and e.get("recent"):
        held = e["recent"] * MARGIN   # never under what it measurably holds: a charge below it lets the machine swap
        if e.get("settled") or time.time() - e.get("t0", time.time()) >= SETTLE_S:
            return held               # loaded: what it holds, whatever its estimate said
        return max(e["est"], held)    # loading: its estimate, or more once it holds more (13:29: 1.1 charged, 2.8 held)
    return e["est"]


def long_lived(kind) -> bool:
    """A look daemon, plain or relabelled as the place it opens ("look daemon helstrom")."""
    return any(str(kind or "") == k or str(kind or "").startswith(k + " ") for k in LONG_LIVED)


def _need(d: Path, kind: str) -> float:
    return estimate(d, kind) or UNMEASURED_GB * GB


WORLD_MODES = ("none", "read", "write")


def world_mode(e: dict) -> str:
    """What a waiting or running job does to the world: as it declared, else by its kind (an entry written before the
    world was granted here: a rebuild writes, a look daemon touches none, every other heavy job reads)."""
    m = e.get("world")
    if m in WORLD_MODES:
        return m
    return "write" if e.get("kind") == "world rebuild" else "none" if long_lived(e.get("kind")) else "read"


def _fits_entry(d: Path, e: dict) -> tuple[bool, str]:
    """_fits for a waiter, by the peak it declared when it gave one (a world rebuild's largest stale stage, a parent
    that holds only the world), else by its kind's measure; what the waiter already holds counts toward it."""
    if e.get("fixed") is None:
        return _fits(d, e["kind"], pid=e.get("pid"))
    return _fits(d, e["kind"], float(e["fixed"]), pid=e.get("pid"))


def world_free(d: Path, ticket: Path, e: dict, q: list) -> tuple[bool, str]:
    """Whether the world is free for this waiter now: a writer when no reader or writer runs; a reader when no writer
    runs and no older writer waits that fits for memory."""
    mode = world_mode(e)
    if mode == "none":
        return True, ""
    running = [(world_mode(r), r) for f, r in _entries(d, "running")]
    if mode == "write":
        busy = [r for m, r in running if m in ("read", "write")]
        return (not busy, "" if not busy else f"the world is read by {busy[0]['kind']} pid {busy[0]['pid']}")
    w = next((r for m, r in running if m == "write"), None)
    if w:
        return False, f"the world is being written by {w['kind']} pid {w['pid']}"
    for f2, e2 in q:
        if f2 == ticket:
            break
        if world_mode(e2) == "write" and _fits_entry(d, e2)[0]:
            return False, f"an older writer of the world waits and fits: {e2['kind']} pid {e2['pid']}"
    return True, ""


def _admissible(d: Path, f: Path, e: dict, q: list) -> bool:
    return _fits_entry(d, e)[0] and world_free(d, f, e, q)[0]


def may_run(d: Path, ticket: Path, kind: str, q: list, fits: bool, now: float) -> bool:
    """Whether this waiter runs now: the head of the queue when it fits; one behind it when it fits and the head may
    still be passed, and no smaller waiter ahead of it fits too."""
    if not fits or not q:
        return False
    me = next((e for f, e in q if f == ticket), {"kind": kind})
    if not world_free(d, ticket, me, q)[0]:
        return False   # the world is not free for it: memory and the world are granted together or not at all
    if ticket.name.startswith("2-") and any(f.name.startswith("0-") for f, _ in q + _entries(d, "running")):
        return False   # the lowest class never runs beside, or ahead of, what the play machine waits on
    if ticket.name.startswith("3-") and any(not f.name.startswith("3-") for f, _ in q):
        return False   # the background takes memory only when no other job waits: a fixing job is never passed by it
    if q[0][0] == ticket:
        return True
    hp, ht = q[0][0].name.split("-")[:2]
    if hp == "0" and kind.split()[0:2] == ["look", "daemon"]:
        return False   # a daemon holds its memory for hours: it never passes what the play machine waits on (07:14)
    if _admissible(d, q[0][0], q[0][1], q):
        return False   # the head can run: it goes first
    # memory freed is kept for a head short of memory once it has been passed long enough; a head that waits for the
    # world (a rebuild while the shared test reads) keeps nothing: the jobs behind it, the reader's own children among
    # them, run as they fit, or the reader could never finish
    if world_free(d, q[0][0], q[0][1], q)[0] and now - int(ht) / 1e9 > PASS_HEAD_S.get(hp, 600.0):
        return False   # the head has been passed long enough: memory freed now waits for it
    mine = _need(d, kind)
    for f, e in q[1:]:
        if f == ticket:
            return True
        if _need(d, e["kind"]) <= mine and _admissible(d, f, e, q):
            return False   # a smaller (or as small) waiter ahead runs first
    return True

def _fits(d: Path, kind: str, fixed: float | None = None, pid: int | None = None) -> tuple[bool, str]:
    running = _entries(d, "running")
    names = "; ".join(f"{e['kind']} pid {e['pid']} in {e['cwd']}" for _, e in running) or "none"
    est = estimate(d, kind) if fixed is None else fixed
    if est is None:
        est = UNMEASURED_GB * GB   # no measured run yet: admitted as the largest kind measured, never alone
    # what the waiter already holds (a refresh loads its place before it asks) is part of its need, not memory missing
    if pid:
        est = max(0.0, est - tree_rss(int(pid)))
    # alone on the machine it runs, whatever its estimate: waiting could never make more room. Running jobs charged
    # nothing (a holder whose work runs in its children: the shared test) never free anything either (2026-12-08 05:30:
    # a 9.1 GB head behind a 0.0 GB holder waited forever, six fitting jobs behind it)
    if not [e for _, e in running if float(e.get("est") or 0.0) > 0.2 * GB]:
        return True, f"{kind} runs alone (nothing charged is running)"
    # a running job is owed its growth; pages it left in swap cost nothing while they stay there (2026-12-07: 3.5 GB of
    # an idle daemon's stale swap held three waiters for half an hour); pages coming back in gate by the swap-in rate
    owed = sum(max(0.0, charge(e) - tree_rss(e["pid"])) for _, e in running)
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


_RULES: dict = {}


def installed() -> Path:
    """The one copy of the admission every process on the machine runs, whatever tree it runs from: written from
    origin/main by `install` (tooling/level_main.sh and tooling/land.sh), outside every worktree."""
    return Path(os.environ.get("ARGONIA_HEAVY_LIB") or Path.home() / ".argonia" / "lib" / "heavy_lock") / "heavy_lock.py"


def _testing() -> bool:
    """A test of this checkout's admission: it runs this file, never the installed one."""
    return os.environ.get("ARGONIA_HEAVY_TEST") == "1"


def _rules():
    """The admission rule as the installed copy stands now (reloaded when it changes; this file's under a test), so
    every waiter's poll follows the rule installed now, never the one it started under: a fix reaches the waiting."""
    import importlib.util
    f = Path(__file__) if _testing() or not installed().is_file() else installed()
    try:
        st = f.stat().st_mtime_ns
    except OSError:
        return sys.modules[__name__]
    if _RULES.get("mtime") != st:
        try:
            spec = importlib.util.spec_from_file_location("argonia_heavy_lock_rules", f)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            _RULES.update(mtime=st, mod=m)
        except Exception:   # a half-written file mid-landing: keep the last good rule
            return _RULES.get("mod") or sys.modules[__name__]
    return _RULES["mod"]

def acquire(kind: str, wait: bool = True, world: str = "read", fixed: float | None = None) -> Path:
    """Wait to be admitted, memory and the world together; return the running entry (the job counts as running while it
    exists). With wait False, admitted now or BlockingIOError."""
    global WAITED
    d = lock_dir()
    for sub in ("queue", "running"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    # 0: what the play machine or the landing waits on; 1: work; 2: a measurement, which never goes ahead of work;
    # 3: the background (the shared test while cards are being fixed): memory only when no other job waits, never aged
    prio = {"1": "0", "2": "2", "3": "3"}.get(os.environ.get("ARGONIA_HEAVY_PRIORITY", ""), "1")
    name = f"{prio}-{time.time_ns():020d}-{os.getpid()}"
    me = {"kind": kind, "pid": os.getpid(), "cwd": os.getcwd(), "world": world, "admission": VERSION,
          **({"fixed": fixed} if fixed is not None else {})}
    ticket = d / "queue" / name
    ticket.write_text(json.dumps(me))
    t0, said = time.time(), ""
    try:
        while True:
            with open(d / "admit.lock", "w") as m:
                fcntl.flock(m, fcntl.LOCK_EX)
                ticket.touch()   # this waiter is alive and runs this code: its ticket is fresh
                # a measurement waiting longer than AGE_S is served as work, in its arrival order (main's own check
                # after a landing waited 2.8 hours behind lanes' work, 2026-12-08)
                # the background (the shared test while cards are being fixed) waits at most BG_AGE_S a step, then
                # waits as work: a run beside the work still ends in a known time and finds its reds while the lanes
                # are on them (2026-12-08: a run of 412b2ff30 had not ended after 140 minutes, a step 1,678 s waiting)
                if ticket.name.startswith("3-") and time.time() - t0 > BG_AGE_S:
                    aged = ticket.with_name("1-" + ticket.name[2:])
                    ticket.rename(aged)
                    ticket, name = aged, aged.name
                if ticket.name.startswith("2-") and time.time() - t0 > AGE_S:
                    aged = ticket.with_name("1-" + ticket.name[2:])
                    ticket.rename(aged)
                    ticket, name = aged, aged.name
                # the head of the queue by class then arrival, among the waiters that keep their tickets fresh: a ticket
                # untouched for STUCK_S belongs to older admission code (a lane's own worktree) that never admits it,
                # and never holds up the machine; a later ticket never goes ahead of a fresh one
                now = time.time()
                q = [(f, e) for f, e in _entries(d, "queue") if f == ticket or now - f.stat().st_mtime < STUCK_S]
                first = bool(q) and q[0][0] == ticket
                rules = _rules()   # the rule as it stands on disk now: a waiter started under an older one follows it
                ok, why = rules._fits(d, kind, pid=os.getpid()) if fixed is None else rules._fits(d, kind, fixed, pid=os.getpid())
                why = (rules.world_free(d, ticket, me, q)[1] if hasattr(rules, "world_free") else "") or why
                if rules.may_run(d, ticket, kind, q, ok, now):
                    est = (estimate(d, kind) or UNMEASURED_GB * GB) if fixed is None else fixed
                    run = d / "running" / name
                    run.write_text(json.dumps({**me, "est": est, "t0": time.time(),
                                               "since": time.strftime("%H:%M:%S")}))
                    WAITED += time.time() - t0
                    print(f"heavy: admitted {kind} at {time.strftime('%H:%M:%S')} after {time.time() - t0:.0f} s waiting (admission {VERSION}, expects {(est or 0) / GB:.1f} GB)", file=sys.stderr, flush=True)
                    return run
            if not wait:
                raise BlockingIOError(why)
            if prio == "0" and first and time.time() - release_asked() > 60:
                ask_release(kind)   # what the play machine waits on: every look daemon finishes its call and quits
            line = why if first else f"waiting in turn behind {q[0][1]['kind']} pid {q[0][1]['pid']}; {why}"
            head = line.split(": running:")[-1] if "running:" in line else line   # said again only when the jobs change
            if head != said:
                print(f"heavy: waiting: {line}", flush=True)
                said = head
            time.sleep(2.0)
    finally:
        ticket.unlink(missing_ok=True)


def fits_now(kind: str) -> tuple[bool, str]:
    """Whether the kind would be admitted by memory now (nothing taken)."""
    return _rules()._fits(lock_dir(), kind)


def record(d: Path, kind: str, peak: float) -> None:
    with open(d / "admit.lock", "w") as m:
        fcntl.flock(m, fcntl.LOCK_EX)
        e = estimates(d)
        e.pop("_code", None)
        e.pop("_max", None)   # the largest ever seen is no longer kept: a lighter program's runs replace a heavier's
        old = e.get(kind) or []
        ver = e.setdefault("_ver", {})
        vs = ver.get(kind) or []
        vs = [1] * (len(old) - len(vs)) + vs
        e[kind] = old[-4:] + [round(peak / GB, 2)]
        ver[kind] = vs[-4:] + [memory_version()]
        tmp = d / "estimates.json.tmp"
        tmp.write_text(json.dumps(e, indent=1, sort_keys=True) + "\n")
        tmp.replace(d / "estimates.json")


GRANT = "ARGONIA_WORLD_GRANT"   # set for the children of a job holding the world: their parent's grant covers them



def relabel(kind: str) -> None:
    """A running job that learns what it works on (a look daemon opening a place) takes that kind: its charge becomes
    the larger of what it holds now and that kind's measured peak, and its peak is recorded under it when it ends."""
    # the running entry of whichever copy of this module admitted the job (a worktree's import runs the main tree's)
    held = getattr(sys.modules.get(heavy_lock.__module__), "_held", None) or _held
    if held is None:
        return
    try:
        e = json.loads(held.read_text())
    except (OSError, ValueError):
        return
    if e.get("kind") == kind:
        return
    est = estimate(lock_dir(), kind)
    e.update(kind=kind, est=max(tree_rss(os.getpid()), est if est else e.get("est", 0.0)))
    tmp = held.parent.parent / f"tmp-{held.name}"
    tmp.write_text(json.dumps(e))
    tmp.replace(held)

def settle() -> None:
    """A long-lived job whose work is loaded (a look daemon after a call: its scene open) is charged from now on what
    it holds and the margin, never its load-time estimate (charge)."""
    held = getattr(sys.modules.get(heavy_lock.__module__), "_held", None) or _held
    if held is None:
        return
    try:
        e = json.loads(held.read_text())
    except (OSError, ValueError):
        return
    now = tree_rss(os.getpid())
    if e.get("settled") and e.get("recent", 0) >= now:
        return
    e.update(settled=True, recent=max(now, e.get("recent", 0.0) if e.get("settled") else now))
    tmp = held.parent.parent / f"tmp-{held.name}"
    tmp.write_text(json.dumps(e))
    tmp.replace(held)


@contextmanager
def heavy_lock(kind: str = "place build", expect_gb: float | None = None, wait: bool = True, world: str | None = None,
               fixed_gb: float | None = None):
    """Admitted for memory and the world together. `world`: what the job does to the world (none, read, write; by default
    by its kind, world_mode); `fixed_gb`: the peak it declares instead of its kind's measure (never recorded)."""
    global _depth, _held
    if expect_gb is not None:
        EXPECT[kind] = expect_gb
    if os.environ.get("ARGONIA_PLACES_NO_LOCK") == "1" or os.environ.get("ARGONIA_HEAVY_HELD") == "1":
        yield      # a job started inside an admitted job is that job: it never queues behind its own parent
        return
    mode = world or world_mode({"kind": kind})
    if os.environ.get(GRANT) in ("read", "write"):
        mode = "none"     # inside a job that holds the world: its grant covers this one
    with _mutex:
        peak, stop = [0.0], threading.Event()
        granted = False
        if _depth == 0:
            t_ask = time.time()
            _held = acquire(kind, wait, mode, None if fixed_gb is None else fixed_gb * GB)
            waited_s = time.time() - t_ask
            if mode in ("read", "write"):
                os.environ[GRANT] = mode
                granted = True
            t_run = time.time()

            def sample():
                window, last_w = [], 0.0
                while not stop.wait(2.0):
                    now_rss = tree_rss(os.getpid())
                    peak[0] = max(peak[0], now_rss)
                    window = [(t, r) for t, r in window if time.time() - t < 600] + [(time.time(), now_rss)]
                    if long_lived(kind) and time.time() - last_w >= 30 and _held is not None:
                        last_w = time.time()
                        try:   # what it holds lately: the lock charges a settled long-lived job this
                            e = json.loads(_held.read_text())
                            e["recent"] = max(r for _, r in window)
                            tmp = _held.parent.parent / f"tmp-{_held.name}"
                            tmp.write_text(json.dumps(e)); tmp.replace(_held)
                        except (OSError, ValueError):
                            pass
            threading.Thread(target=sample, daemon=True).start()
        _depth += 1
        try:
            yield
        finally:
            _depth -= 1
            if granted:
                os.environ.pop(GRANT, None)
            if _depth == 0:
                stop.set()
                peak[0] = max(peak[0], tree_rss(os.getpid()))
                charged = 0.0
                try:   # the kind it ends as (relabel): a daemon's peak is its place's
                    ent = json.loads(_held.read_text())
                    kind, charged = ent.get("kind", kind), float(ent.get("est") or 0.0)
                except (OSError, ValueError):
                    pass
                if os.environ.get("ARGONIA_HEAVY_STEPLOG"):   # a run's steps: waiting, work, peak and charge apart
                    try:
                        with open(os.environ["ARGONIA_HEAVY_STEPLOG"], "a") as h:
                            h.write(json.dumps({"kind": kind, "wait_s": round(waited_s), "run_s": round(time.time() - t_run),
                                                "peak_gb": round(peak[0] / GB, 2), "charge_gb": round(charged / GB, 2)}) + "\n")
                    except OSError:
                        pass
                _held.unlink(missing_ok=True)
                _held = None
                print(f"heavy: done {kind} at {time.strftime('%H:%M:%S')} in {time.time() - t_run:.0f} s, peak "
                      f"{peak[0] / GB:.1f} GB", file=sys.stderr, flush=True)   # each heavy step's seconds in the log
                if peak[0] > 0.2 * GB and fixed_gb is None:      # a run that stopped at once measures nothing
                    record(lock_dir(), kind, peak[0])



def heavy_main(verb: str, expect: dict | None = None):
    """A heavy `python -m tools.places <verb>` entry point runs inside the admission whoever calls it (its command line,
    or another tool calling its main in process): its kind is the verb and the places it names, so each place keeps
    its own measured peak (Helstrom's draft is not a camp's). `expect`: a sub-command's measured peak in GB, charged
    until the kind has its own measures (a light sub-command of a heavy verb is never charged the verb's peak)."""
    def deco(f):
        def main(argv=None, *a, **k):
            args = [x for x in (sys.argv[1:] if argv is None else argv) if not str(x).startswith("-") and "/" not in str(x)]
            kind = " ".join(["places", verb, *map(str, args[:2])])
            sub = args[1] if len(args) > 1 else None
            if expect and sub in expect:
                UNMEASURED[kind] = expect[sub]
            with heavy_lock(kind):
                return f(argv, *a, **k)
        main.__wrapped__ = f
        main.__doc__ = f.__doc__
        return main
    return deco

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.places.heavy_lock")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run a command once admitted")
    r.add_argument("--kind", default="heavy")
    r.add_argument("--world", choices=WORLD_MODES, help="what the command does to the world (by its kind if not given)")
    r.add_argument("--gb", type=float, help="the peak it declares, instead of its kind's measure (never recorded)")
    r.add_argument("--children", action="store_true",
                   help="its children queue for memory themselves, covered by its world grant (a parent that only "
                        "holds the world: the shared test's pass); else they are the command and never queue")
    r.add_argument("command", nargs=argparse.REMAINDER)
    sub.add_parser("status", help="running and waiting jobs, and each kind's estimate")
    ins = sub.add_parser("install", help="write this checkout's file (or --from FILE) over the machine's installed copy")
    ins.add_argument("--from", dest="src")
    b = sub.add_parser("bound", help="the kind's heap bound in hex bytes (its measured estimate and a quarter), or nothing")
    b.add_argument("--kind", required=True)
    a = ap.parse_args(argv)
    d = lock_dir()
    if a.cmd == "status":
        print(f"admission {VERSION} ({__file__}); available {mem_available() / GB:.1f} GB, reserve {RESERVE / GB:.1f} GB")
        for _, e in _entries(d, "running") if (d / "running").is_dir() else []:
            print(f"running: {e['kind']} pid {e['pid']} in {e['cwd']}: charged {charge(e) / GB:.1f} GB, holds "
                  f"{tree_rss(e['pid']) / GB:.1f} GB, {tree_swap(e['pid']) / GB:.1f} GB in swap")
        q = _entries(d, "queue") if (d / "queue").is_dir() else []
        now = time.time()
        for f, e in q:
            ok, why = _fits(d, e["kind"])
            waited = now - int(f.name.split("-")[1]) / 1e9
            wok, wwhy = world_free(d, f, e, q)
            state = "runs at its next poll" if may_run(d, f, e["kind"], q, ok, now) else (
                why if not ok else wwhy if not wok else f"fits, but waits its turn behind {q[0][1]['kind']} pid {q[0][1]['pid']}")
            print(f"queue: {e['kind']} pid {e['pid']} (class {f.name[0]}, waited {waited:.0f} s): {state.split('; running:')[0]}")
        for k in sorted(k for k in estimates(d) if not k.startswith("_")):
            print(f"estimate {k}: {(estimate(d, k) or 0) / GB:.1f} GB (measured runs {estimates(d).get(k, [])})")
        return 0
    if a.cmd == "install":
        changed = install(Path(a.src) if a.src else None)
        print(f"heavy lock: {'installed' if changed else 'already installed'} at {installed()}")
        return 0
    if a.cmd == "bound":
        print(heap_bound(d, a.kind))
        return 0
    cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
    with heavy_lock(a.kind, world=a.world, fixed_gb=a.gb):
        env = dict(os.environ) if a.children else {**os.environ, "ARGONIA_HEAVY_HELD": "1"}
        return subprocess.run(cmd, env=env).returncode


# One program for the machine: every process, from whatever tree, runs the installed copy of this file (installed()),
# written from origin/main when it changes; a checkout's own copy runs only under its tests (ARGONIA_HEAVY_TEST=1)
VERSION = __import__("hashlib").sha256(Path(__file__).read_bytes()).hexdigest()[:12]


def install(src: Path | None = None) -> bool:
    """Write `src` (this checkout's file) over the installed copy, atomically, when it differs. -> whether it changed."""
    src = Path(src or __file__)
    dst = installed()
    data = src.read_bytes()
    if dst.is_file() and dst.read_bytes() == data:
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(f".{dst.name}.{os.getpid()}")
    tmp.write_bytes(data)
    os.replace(tmp, dst)
    return True


def _machine_copy() -> Path | None:
    if _testing():
        return None
    f = installed()
    return f if f.is_file() and f.resolve() != Path(__file__).resolve() else None


if (_mc := _machine_copy()) is not None:
    import importlib.util as _iu
    _spec = _iu.spec_from_file_location("argonia_heavy_lock_machine", _mc)
    _m = _iu.module_from_spec(_spec)
    sys.modules[_spec.name] = _m   # its jobs find their own running entry by module name (relabel, settle)
    _spec.loader.exec_module(_m)
    heavy_lock, acquire, record, estimate, estimates, lock_dir, mem_available, tree_rss, VERSION = (
        _m.heavy_lock, _m.acquire, _m.record, _m.estimate, _m.estimates, _m.lock_dir, _m.mem_available, _m.tree_rss,
        getattr(_m, "VERSION", "main-before-versions"))
    _entries, _holders_of, main = _m._entries, getattr(_m, "_holders", None), _m.main
    # a running job's own entry is the machine copy's: relabel and settle act on it there (the copy's own functions)
    relabel = getattr(_m, "relabel", relabel)
    settle = getattr(_m, "settle", settle)
    globals().update({k: getattr(_m, k) for k in ("SLOTS", "RESERVE", "SEED_GB") if hasattr(_m, k)})
    del WAITED   # read through the machine copy (module __getattr__ below), which counts it

    def __getattr__(name):
        return getattr(_m, name)

if __name__ == "__main__":
    sys.exit(main())
