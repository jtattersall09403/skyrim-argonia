"""Admission of heavy jobs by measured memory, machine-wide across every worktree.

A heavy job of a kind starts when the kind's expected peak fits in the memory free now: MemAvailable, less what the
running heavy jobs have in swap (swap_debt: they read it back), less what they are still owed (each one's charge less
what its process tree holds, swap included), less RESERVE; and nothing starts while the machine thrashes (brake). A running
job is charged its expected peak; a settled long-lived one (a look daemon, its scene loaded) its largest resident size
of the last ten minutes and the margin. Waiters go by class (what the play machine waits on first), then arrival;
when the head cannot fit, a job behind it that fits runs, the smallest first, until the head has been passed
PASS_HEAD_S, after which freed memory is kept for it (while every core is in use, the longest waiter's from every job that is not brief); for what the play machine waits on, and for a landing (a lane
check or a push of SMALL_GB at most), it is kept from the first second. A first-class
job that waits asks every look daemon to finish its call and quit (tools/places/look/daemon.py). Each run's peak
memory (its whole process tree, what of it is in swap included, sampled every two seconds) is written to the kind's record when it ends.

The world (out/newworld: the world file and what is built on it) is granted in the same decision as memory. A job
declares what it does to the world: `read` (a place build or check, the shared test's pass: the default), `write` (a
world rebuild) or `none` (a studio's look daemon); it is admitted only when its memory fits and its world is free for
it, both at once, and never holds one while it waits for the other. A writer runs alone among readers and writers; a
reader is not admitted while a writer runs, nor after an older writer that waits and fits for memory (a writer short
of memory bars no reader). A job started inside a world grant (`ARGONIA_WORLD_GRANT`, set for the holder's children)
declares no world of its own: its parent's covers it, and it waits for memory alone.

The processors are admitted as memory is, by measured charges (cpu_fits): each running job is charged what its own
process tree would have kept busy of them over the last CPU_WINDOW_S with none to share, every worker counted (cpu_now: a
job that sits waiting on a child or on disk holds no core), its kind's measure until it has run that long; what runs
outside the admission is charged as the machine's busy cores less the admitted jobs' (outside_cores); a job's pools open
as many workers as cores were free when it started (worker_room); a job
starts when its kind's cores fit beside them within the machine's. Never the load or the runnable tasks of the moment:
those count disk waits and passing work, and a gate on them held every job for an hour (2026-12-15). A job that has
waited its own bound (cpu_wait: ten minutes, or four times its own measured work where that is more) starts when memory holds it, so a long one is never passed for ever by those that wait for no core, and a short one goes first. Six wait for no
core: a lane check or a push (a landing waits on it), a job nothing measured says anything of (memory admits it, and it is
charged what it uses as it runs), what the play machine waits on and the first lanes' jobs (class 0), a step of a running holder, a look
daemon (an agent waits on its every answer), which is charged the cores of a draw while it draws (drawing), and a
brief job (a measured core-minute at most). A light one (brief, and 0.5 GB at most: `light`) waits for memory neither:
the admission is for jobs over half a gigabyte. Every admission's wait and its reason is a row of waits.jsonl.

The class is the processor priority too (cpu_class): a class 0 job runs in a control group of its own whose share of a
busy core is PLAY_WEIGHT (what the play machine waits on) or FIRST_WEIGHT (a first lane) to everything else's 100 and is never niced; it takes the cores it can use and leaves the
rest. A measurement or the background (classes 2 and 3) runs niced below work. The first lanes are named in
~/.argonia/state/first-lanes.json (`first add`, `first drop`, `first`), each by a piece of its worktree's or scratch
folder's name. No count of lanes or jobs decides.

RESERVE (1.0 GB) is the growth of what runs outside the lock: a studio scene load doubles its server (0.8 GB,
measured 2026-12-05); MemAvailable already leaves out what every process holds now, so the reserve is that growth
alone, not the 2.4 GB those processes hold.

    with heavy_lock("place build"):            # in Python; re-entrant within one process
    python3 -m tools.places.heavy_lock run --kind seed-forms -- <command...>    # from a script (plugin.sh)
    python3 -m tools.places.heavy_lock bound --kind K   # the heap bound plugin.sh gives a kind: its estimate and a quarter
    python3 -m tools.places.heavy_lock first add agent-a562d4 --why "the bakery's proof"   # a lane whose jobs go first
    python3 -m tools.places.heavy_lock status   # running and waiting, each with its charges and its reason
    python3 -m tools.places.heavy_lock estimates [words]   # each kind's measured peaks
    python3 -m tools.places.heavy_lock cured "<kind>" --keep 1   # its tool holds less now: only its last runs speak for it
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from contextlib import contextmanager, nullcontext
from pathlib import Path

GB = 2**30
RESERVE = float(os.environ.get("ARGONIA_HEAVY_RESERVE_GB", "1.0")) * GB
# a job that lives on after its work is loaded (a look daemon holds its scene between looks) is charged, once settled,
# what it measurably holds (its largest resident size of the last ten minutes and the margin), never its lifetime peak
LONG_LIVED = ("look daemon", "studio")
SETTLE_S = 300.0
# when the head of the queue cannot fit, a job behind it that fits now runs, the smallest first; the head is passed
# only this long (a first-class head: what the play machine waits on) before memory freed is kept for it alone
AGE_S = float(os.environ.get("ARGONIA_HEAVY_AGE_S", "1200"))   # a measurement waiting this long is served as work
# a background step waiting this long waits as work: ten minutes, about the mean wait of the fixing jobs measured on
# 2026-12-08 (1,422 minutes over 144 waits), so a background step never waits much longer than work does
BG_AGE_S = float(os.environ.get("ARGONIA_HEAVY_BG_AGE_S", "600"))
PASS_HEAD_S = {"0": 120.0, "1": 600.0, "2": 600.0}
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



# a job of this size or less always passes a head that drains the machine for itself (_admissible); it is still
# admitted only against what is truly free (_fits)
SMALL_GB = float(os.environ.get("ARGONIA_HEAVY_SMALL_GB", "1.5"))


def proc_mem(p: int) -> tuple[int, int]:
    """A process's proportional share in bytes of what is in memory and of what stands in swap (smaps_rollup's Pss and
    SwapPss: a page forked workers share is one page in either), its whole sizes where that is not readable."""
    try:
        with open(f"/proc/{p}/smaps_rollup") as f:
            kb = {ln.split(":")[0]: int(ln.split()[1]) for ln in f if ln.startswith(("Pss:", "SwapPss:"))}
        if "Pss" in kb:
            return kb["Pss"] * 1024, kb.get("SwapPss", 0) * 1024
    except (OSError, ValueError, IndexError):
        pass
    with open(f"/proc/{p}/status") as f:
        kb = {ln.split(":")[0]: int(ln.split()[1]) for ln in f if ln.startswith(("VmRSS:", "VmSwap:"))}
    return kb.get("VmRSS", 0) * 1024, kb.get("VmSwap", 0) * 1024


_LOOK: dict | None = None


@contextmanager
def one_look(d: Path):
    """Each running job's memory read once for the length of one decision, and once for every waiter on the machine in
    STRAY_EVERY_S (held.json): a large process takes 40 ms to read, and sixteen waiters each reading every running job
    every two seconds took 5.6% of the machine (2026-12-24). A job admitted since is read when it is asked for."""
    global _LOOK
    if _LOOK is not None:
        yield
        return
    f, now = d / "held.json", time.time()
    kept = _read(f) or {}
    if not 0 <= now - kept.get("at", 0) < STRAY_EVERY_S:
        kept = {"at": now, "held": {}}
    _LOOK = {int(p): tuple(v) for p, v in kept["held"].items()}
    known = len(_LOOK)
    try:
        yield
    finally:
        look, _LOOK = _LOOK, None
        if len(look) > known:
            try:
                tmp = d / f"held.json.{os.getpid()}"
                tmp.write_text(json.dumps({"at": kept["at"], "held": look}))
                tmp.replace(f)
            except OSError:
                pass


def tree_mem(pid: int) -> tuple[float, float]:
    """What a process and all its descendants hold in memory and in swap: the tree walked by each thread's children
    list, never every process on the machine (the sampler read /proc whole every two seconds: 26 to 42 s of a Helstrom
    check's time, 2026-12-08). Each process counts its proportional share: a page a forked worker shares with its parent
    is counted once over the tree (2026-12-20: four forked row workers read 10.6 GB as resident sums while the tree held
    4.2; 2026-12-24: five forked bed walks read 4.1 GB in swap that were 0.8)."""
    if (look := _LOOK) is not None and pid in look:
        return look[pid]
    held, swapped, todo, seen = 0, 0, [pid], set()
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            h, s = proc_mem(p)
            tasks = os.listdir(f"/proc/{p}/task")
        except (OSError, ValueError, IndexError):
            continue
        held, swapped = held + h, swapped + s
        for t in tasks:
            try:
                with open(f"/proc/{p}/task/{t}/children") as f:
                    todo += [int(x) for x in f.read().split()]
            except (OSError, ValueError):
                continue
    if look is not None:
        look[pid] = (float(held), float(swapped))
    return float(held), float(swapped)


def tree_rss(pid: int) -> float:
    """What a process and its descendants hold in memory (tree_mem)."""
    return tree_mem(pid)[0]


def tree_swap(pid: int) -> float:
    """What a process and its descendants have in swap: pages the job reads back as it runs on (tree_mem)."""
    return tree_mem(pid)[1]


def own_rss(pid: int) -> float:
    """What a job holds itself in memory (own_held without its swap)."""
    return _own(pid, tree_rss)


def own_held(pid: int) -> float:
    """What a job takes, its peak's measure and its charge's: what it holds in memory and what of it was pushed out to
    swap. A peak read in memory alone falls as the machine runs short, so the next run was charged less just when there
    was least room (2026-12-24)."""
    return _own(pid, lambda p: sum(tree_mem(p)))


def _own(pid: int, size) -> float:
    """A tree's size less every descendant admitted as a job of its own (a place build's source,
    dump and write steps), which records its own peak. Counting them twice made a place build's parent 6.2 GB when
    its own planning held 2 GB (2026-12-15)."""
    try:
        others = frozenset(int(e["pid"]) for _, e in _entries(lock_dir(), "running") if int(e.get("pid") or 0) != pid)
    except (OSError, ValueError):
        others = frozenset()
    mine = _descendants(pid) & others
    # an admitted descendant's own tree is left out once (a nested one lies inside an outer one already left out)
    tops = {o for o in mine if not any(o in _descendants(t) - {t} for t in mine)}
    return max(0.0, size(pid) - sum(size(o) for o in tops))


def _descendants(pid: int) -> set:
    """The pids of a process's tree, itself among them."""
    seen, todo = set(), [pid]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            for t in os.listdir(f"/proc/{p}/task"):
                with open(f"/proc/{p}/task/{t}/children") as f:
                    todo += [int(x) for x in f.read().split()]
        except (OSError, ValueError):
            continue
    return seen


# Every .NET tool an admitted job starts keeps its heap close to what is live: conserving memory (compacts the large
# object heap rather than growing) and no background collection (its heap grows beside the work). Measured on a
# ground extract (tribal-camp-m2-m68): 2.14 GB to 1.55 GB, the bundle's files byte-identical (2026-12-15). A setting
# already in the environment (plugin.sh's seed bound) wins.
DOTNET_GC = {"DOTNET_GCConserveMemory": "7", "DOTNET_gcConcurrent": "0"}


def _alive(pid: int) -> bool:
    """Whether a process runs: one that ended and waits only for its parent to read its result holds nothing (the
    refresh's side-by-side plans, read in order, kept 2.4 GB of charges for three ended ones, 2026-12-23)."""
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] not in ("Z", "X")
    except (OSError, IndexError):
        return True


def _read(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return None


_RECORD: dict = {}


def estimates(d: Path) -> dict:
    """Every kind's record, for reading: parsed again only when the file has changed (1.2 MB, asked many times a poll)."""
    f = d / "estimates.json"
    try:
        st = f.stat()
    except OSError:
        return {}
    key = (str(f), st.st_mtime_ns, st.st_ino, st.st_size)
    if _RECORD.get("key") != key:
        _RECORD.update(key=key, raw=_read(f) or {})
    return _RECORD["raw"]




def estimate(d: Path, kind: str) -> float | None:
    """The kind's charge in bytes: the largest peak measured for this very kind (by the memory program running now,
    else its own older runs); None when the kind was never measured. Never a guess from another kind."""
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


NO_SCENE_GB = 0.3      # a look daemon that peaked under this opened no page (its browser alone holds more): it measures nothing


def _opened(kind: str, gb: float) -> bool:
    """A run that says what its kind holds. A look daemon asked for its memory before it had drawn ended at 0.05 GB, and
    the median of its last three runs then charged the next one, which held 2 GB, next to nothing (2026-12-25)."""
    return gb >= NO_SCENE_GB or not kind.startswith("look daemon ")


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
        said = [(x, n) for x, n in zip(v, vs) if _opened(k, x)]
        if not said:
            continue
        v, mine = [x for x, _ in said], [x for x, n in said if n == now]
        if mine or not strict:
            out[k] = mine or v
    return out


def runs_of(raw: dict, kind: str) -> list[float]:
    """One kind's measured peaks of the program running now, else its older ones (current_runs, for that kind alone:
    1,300 kinds gone through for each kind asked made one `status` take 20 s of processor, 80 s under load)."""
    return current_runs({kind: raw.get(kind), "_ver": raw.get("_ver") or {}}).get(kind) or []


def _place_roots() -> list[Path]:
    roots = []
    m = sys.modules.get("tools.places")
    if m is not None and getattr(m, "__file__", None):
        roots.append(Path(m.__file__).resolve().parents[2])
    return roots + [Path(__file__).resolve().parents[2],
                    Path(os.environ.get("ARGONIA_MAIN") or Path.home() / "skyrim-argonia")]


def known_places() -> set[str]:
    """The places a kind's words can name: from the asking checkout (its tools.places), else this file's, else the
    main tree's. The machine's installed copy lives outside any checkout: read from its own folder it found no place,
    so every place step took its family's largest run (an outpost's check charged 9.1 GB, 2026-12-08)."""
    for r in _place_roots():
        d = r / "newworld" / "places"
        if d.is_dir():
            return {p.name for p in d.iterdir() if p.is_dir() and (p / "place.json").exists()}
    return set()


def _estimate(d: Path, kind: str) -> float | None:
    """Only this kind's own measured runs (2026-12-08: 243 of 1,390 jobs in a week were charged over twice their peak,
    most from another kind's runs: an outpost's check at Helstrom's 9.1 GB, `places footing` 7.6 for 0.3, `reach` 8.3
    for 0.7). A kind never measured runs its first time as a measuring run (acquire)."""
    raw = estimates(d)
    runs = runs_of(raw, kind)
    return max(runs) * GB if runs else None


def admit_estimate(d: Path, kind: str) -> float | None:
    """What a kind is charged to start: the median of its last three runs and the margin, at most its largest run. One
    outlying run (an `interiors check` of 7.98 GB among runs of 0.6) charged every later run 8.2 GB and held the
    machine (2026-12-15 13:32); a run that grows past its charge is charged what it holds as it runs (the sampler).
    The heap bound a seed is given stays its largest run (heap_bound)."""
    import statistics
    raw = estimates(d)
    runs = runs_of(raw, kind)
    return min(max(runs), statistics.median(runs[-3:]) * MARGIN) * GB if runs else None


def _fresh(f: Path, now: float) -> bool:
    """A waiter's ticket touched within STUCK_S. Another waiter removes its own ticket outside the admission lock (it was
    admitted, or it ended), so a ticket listed a moment ago may be gone: a gone ticket waits for nothing."""
    try:
        return now - f.stat().st_mtime < STUCK_S
    except FileNotFoundError:
        return False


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
        held = tree_rss(e["pid"]) * MARGIN if e.get("settled") and e.get("pid") else e["recent"] * MARGIN   # settled: what it holds now
        if e.get("settled") or time.time() - e.get("t0", time.time()) >= SETTLE_S:
            return held               # loaded: what it holds, whatever its estimate said
        return max(e["est"], held)    # loading: its estimate, or more once it holds more (13:29: 1.1 charged, 2.8 held)
    return e["est"]


def long_lived(kind) -> bool:
    """A look daemon, plain or relabelled as the place it opens ("look daemon helstrom")."""
    return any(str(kind or "") == k or str(kind or "").startswith(k + " ") for k in LONG_LIVED)


def _need(d: Path, e: dict) -> float:
    """A waiter's need for the queue's order: the peak it declared (the shared test's 0 GB holder of the world, a
    rebuild's largest stage), else its kind's measure; a kind never measured, declaring none, sorts as needing the whole
    machine (2026-12-10: the shared test, declaring 0 GB, sorted and showed as never measured)."""
    if e.get("fixed") is not None:
        return float(e["fixed"])
    est = admit_estimate(d, e.get("kind", ""))
    return est if est is not None else first_charge(d, e.get("kind", ""))   # a never-measured kind: what it starts on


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


def ancestors(pid: int) -> list[int]:
    """The pids above a process up to init (read once, when it asks to be admitted)."""
    out = []
    while pid > 1 and len(out) < 64:
        try:
            with open(f"/proc/{pid}/stat") as f:
                pid = int(f.read().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
        out.append(pid)
    return out


def holder_of(d: Path, e: dict) -> dict | None:
    """The running job this waiter was started inside (a --children holder's step): part of that holder."""
    up = set(e.get("ancestors") or [])
    return next((r for _, r in _entries(d, "running") if r.get("pid") in up and not r.get("booked")), None) if up else None


UPDATE_LAYS = "update-lays"     # <state>/update-lays: the pid of an update of the play machine with mods still to lay


def update_lays() -> int:
    """The pid of the running update of the play machine that has mods still to lay (tooling/update_play_machine.sh
    writes the file at its start and takes it away once they are laid), else 0; a dead update's file counts for nothing."""
    try:
        pid = int((Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia/state") / UPDATE_LAYS).read_text().split()[0])
        os.kill(pid, 0)
    except PermissionError:
        return pid
    except (OSError, ValueError, IndexError):
        return 0
    return pid


LOUD_S = 180.0   # an update of the play machine held this long by a reader says so out loud, and again each time as long


def loud_wait(ticket: str, kind: str, why: str, waited: float) -> str:
    """The line a step of a running update of the play machine says, its machine up and paid for, when a reader of the
    world holds it past LOUD_S; empty otherwise. `job_guard.sh status` shows it beside the job."""
    state = Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia/state")
    if waited < LOUD_S or not ticket.startswith("0-") or not why.startswith("the world is read by") or not (state / "play-machine-updating").exists():
        return ""
    return f"heavy: LOUD: the play machine is up and idle: {kind} has waited {waited / 60:.0f} minutes, {why.split('; ')[0]}"


def world_free(d: Path, ticket: Path, e: dict, q: list) -> tuple[bool, str]:
    """Whether the world is free for this waiter now: a writer when no reader or writer runs; a reader when no writer
    runs and no older writer waits that fits for memory, unless a holder of many steps (the shared test's pass, a
    --children run) reads the world: the writer waits for that holder to end whatever arrives, so lanes' readers go on
    meanwhile; once it has ended, the writer bars new readers and runs when the readers running end. Neither side
    starves: the writer waits for at most that holder and the readers running after it; a reader waits for at most one
    writer's run."""
    mode = world_mode(e)
    if mode == "none":
        return True, ""
    running = [(world_mode(r), r) for f, r in _entries(d, "running")]
    if mode == "write":
        # a holder that has given way (paused, none of its own steps running) reads nothing now
        busy = [r for m, r in running if m in ("read", "write") and not paused_idle(r, [x for _, x in running])]
        return (not busy, "" if not busy else f"the world is read by {busy[0]['kind']} pid {busy[0]['pid']}")
    up = update_lays()
    if up and not ticket.name.startswith("0-") and up not in (e.get("ancestors") or []):
        return False, f"an update of the play machine (pid {up}) has mods to lay: readers wait until they are laid"
    w = next((r for m, r in running if m == "write"), None)
    if w:
        return False, f"the world is being written by {w['kind']} pid {w['pid']}"
    if any(m == "read" and holds_children(r) and not r.get("paused") for m, r in running):
        return True, ""   # (a holder that has given way bars new readers like any reader's end would: the writer is next)
    for f2, e2 in q:
        if f2 == ticket:
            break
        if world_mode(e2) == "write" and _fits_entry(d, e2)[0]:
            return False, f"an older writer of the world waits and fits: {e2['kind']} pid {e2['pid']}"
        # a writer short of memory that has waited past its pass time bars new readers too: the readers running hold
        # the memory it needs, and new ones would take what they free (2026-12-10 13:50: the patch run waited for
        # 6.5 GB while lane checks came and went, the world never free and the memory never enough)
        waited = time.time() - int(f2.name.split("-")[1]) / 1e9
        if world_mode(e2) == "write" and waited > PASS_HEAD_S.get(f2.name[0], 600.0) and fits_once_readers_end(d, e2):
            return False, (f"an older writer of the world has waited {waited:.0f} s for memory: {e2['kind']} pid "
                           f"{e2['pid']}; readers wait until it has run")
    return True, ""


def paused_idle(r: dict, running: list[dict]) -> bool:
    """A holder that gave way to a writer at a step boundary, with none of its own steps running."""
    return bool(r.get("paused")) and not any(r.get("pid") in (x.get("ancestors") or []) for x in running)


def _set_paused(f: Path, on: bool) -> None:
    try:
        e = json.loads(f.read_text())
    except (OSError, ValueError):
        return
    if bool(e.get("paused")) == on:
        return
    e["paused"] = on
    tmp = f.parent.parent / f"tmp-{f.name}"
    tmp.write_text(json.dumps(e))
    tmp.replace(f)


def give_way(d: Path, wait=time.sleep) -> bool:
    """At a step boundary of a holder of many steps (the shared test's pass): when a writer of the world waits and
    fits for memory, the holder gives way: it is marked paused, so the writer runs once none of the holder's steps
    run, and this step waits until the writer has ended, then unpauses. Returns whether it gave way: the pass then
    judges again (ARGONIA_HEAVY_YIELD_AGAIN names the file that asks it), as what it read may have changed."""
    up = set(ancestors(os.getpid()))
    hf = next((f for f, r in _entries(d, "running") if r.get("pid") in up and holds_children(r)), None)
    if hf is None:
        return False
    gave = False
    while True:
        with open(d / "admit.lock", "w") as m:
            fcntl.flock(m, fcntl.LOCK_EX)
            writers = [e for _, e in _entries(d, "queue") if world_mode(e) == "write" and _fits_entry(d, e)[0]] + \
                      [e for _, e in _entries(d, "running") if world_mode(e) == "write"]
            if not writers:
                _set_paused(hf, False)
                break
            if not gave:
                print(f"heavy: the pass gives way to {writers[0]['kind']} pid {writers[0]['pid']} at a step boundary",
                      file=sys.stderr, flush=True)
            _set_paused(hf, True)
            gave = True
        wait(2.0)
    if gave and os.environ.get("ARGONIA_HEAVY_YIELD_AGAIN"):
        try:
            Path(os.environ["ARGONIA_HEAVY_YIELD_AGAIN"]).touch()
        except OSError:
            pass
    return gave


def holds_children(r: dict) -> bool:
    """A running holder of many steps (`run --children`: the shared test's pass), by its flag, or, for an entry
    written before the flag (2026-12-10 11:22: the pass of 10:20 lacked it), by holding the world with no memory of
    its own (declared 0 GB: its steps queue for memory themselves)."""
    return bool(r.get("holds_children")) or (r.get("fixed") is not None and float(r.get("fixed") or 0.0) == 0.0
                                             and world_mode(r) == "read")


CYCLE_S = 120.0   # a holder's own step waiting this long while a writer waits for that holder: a cycle, said loudly


def cycles(d: Path, q: list, now: float) -> list[str]:
    """A writer waits for the world a running holder reads while that holder's own step waits in the queue, fitting for
    memory and still not admitted: neither can go on. Each such shape, one line. A step short of memory is no cycle:
    a holder's step is admitted past the waiting writer as soon as its memory fits (may_run), which the running steps
    free as they end (2026-12-10 20:4x: two such steps of the shared test read "queue cycle" while they waited only
    for the memory five running checks held)."""
    out = []
    readers = [r for _, r in _entries(d, "running") if world_mode(r) == "read"]   # a holder among them is read by pid
    writers = [e for _, e in q if world_mode(e) == "write"]
    for f, e in q:
        h = holder_of(d, e)
        waited = now - int(f.name.split("-")[1]) / 1e9
        if h and h in readers and writers and waited > CYCLE_S and _fits_entry(d, e)[0]:
            out.append(f"queue cycle: {writers[0]['kind']} pid {writers[0]['pid']} waits for the world that "
                       f"{h['kind']} pid {h['pid']} reads, and its own step {e['kind']} pid {e['pid']} has waited "
                       f"{waited:.0f} s in the queue")
    return out


STALL_S = 600.0   # the oldest waiter this long while the processor is idle: the queue is stalled, not the machine full


def stalled(d: Path, now: float | None = None, load: float | None = None, cores: int | None = None) -> str:
    """'queue stalled N s' when the oldest waiter has waited past STALL_S with the load under the cores, else ''."""
    now = now or time.time()
    q = _entries(d, "queue") if (d / "queue").is_dir() else []
    if not q:
        return ""
    oldest = max(now - int(f.name.split("-")[1]) / 1e9 for f, _ in q)
    load = os.getloadavg()[0] if load is None else load
    cores = cores or os.cpu_count() or 1
    if oldest > STALL_S and load < cores:
        return (f"queue stalled {oldest:.0f} s: {len(q)} waiting, load {load:.1f} on {cores} cores "
                f"(python3 -m tools.places.heavy_lock status)")
    return ""


def fits_once_readers_end(d: Path, e: dict) -> bool:
    """Whether a writer would fit for memory once the readers of the world running now have ended (what anything else
    holds, a look daemon's scene, stays held): only then is barring new readers any use to it."""
    running = _entries(d, "running")
    need = float(e.get("fixed") or estimate(d, e.get("kind", "")) or 0.0)
    freed = sum(charge(r) for _, r in running if world_mode(r) == "read")
    return need <= _free(running, d) + freed


def _admissible(d: Path, f: Path, e: dict, q: list) -> bool:
    return _fits_entry(d, e)[0] and world_free(d, f, e, q)[0]


def may_run(d: Path, ticket: Path, kind: str, q: list, fits: bool, now: float) -> bool:
    """Whether this waiter runs now: the head of the queue when it fits; one behind it when it fits and the head may
    still be passed, and no smaller waiter ahead of it fits too."""
    if not fits or not q:
        return False
    q = in_order(q)
    me = next((e for f, e in q if f == ticket), {"kind": kind})
    if holder_of(d, me):
        return True   # a running holder's own step is that holder: it runs when its memory fits, never queued behind
                      # a writer that waits for the holder to end (2026-12-10: 25 minutes stalled in that shape)
    if not world_free(d, ticket, me, q)[0]:
        return False   # the world is not free for it: memory and the world are granted together or not at all
    if me.get("fixed") is None and light(d, kind):
        return True    # seconds of one core and under the admission's half gigabyte: it never waits its turn
    if me.get("fixed") is None and brief(d, kind) and not any(f.name.startswith("0-") or landing(e) for f, e in q):
        return True    # a core-minute at most: it is gone before a longer waiter's room could be made
    if me.get("fixed") is None and small(d, kind) and not any(f.name.startswith("0-") or landing(e) for f, e in q):
        return True    # it waits for a core alone (cpu_turn)
    if ticket.name.startswith("2-") and any(f.name.startswith("0-") for f, _ in q + _entries(d, "running")):
        return False   # the lowest class never runs beside, or ahead of, what the play machine waits on
    # the background never waits for a class: under pressure the brake pauses it (brake_step), never a standing yield
    # (2026-12-15 14:55: the shared test's seed, needing 3.6 GB with 7.0 free, waited 1,463 s behind a 7.6 GB head)
    if q[0][0] == ticket:
        return True
    # while the running jobs already use every core, a start kept back idles nothing: the job that has waited its ten minutes
    # longest has its room kept, whether it lacks memory or fits and has yet to look or to get its core. Whatever is behind it,
    # small or a daemon, starts only in what it leaves (25 December 2026: a 2.2 GB check stood 73 minutes at the head with 1.5
    # to 2.1 GB free; jobs under 1.5 GB passed it, and each time it fitted a daemon that fitted too was in first)
    if not ticket.name.startswith("0-") and first_rank(me) is None and cpu_charged(d)[0] >= _cores():
        running = _entries(d, "running")
        ends = sum(tree_rss(e["pid"]) for _, e in running if not long_lived(e.get("kind")) and not holds_children(e))
        for f, e in sorted(q, key=turn):
            if turn((f, e)) >= turn((ticket, me)):
                break
            if f.name[0] not in "12" or now - int(f.name.split("-")[1]) / 1e9 <= PASS_HEAD_S["1"] or long_lived(e.get("kind")) \
                    or e.get("fixed") is None and brief(d, e["kind"]) or twin(d, e) or not world_free(d, f, e, q)[0]:
                continue
            want = max(0.0, _need(d, e) - tree_rss(int(e["pid"])))
            if want <= mem_available() + ends - RESERVE:      # one that could never fit is not waited for
                if max(0.0, _need(d, me) - tree_rss(int(me.get("pid") or 0))) + want > free_now(d, running)[0]:
                    return False
                break
    hp, ht = q[0][0].name.split("-")[:2]
    ranked = first_rank(q[0][1]) if not long_lived(q[0][1].get("kind")) else None
    hp = "0" if ranked is not None else hp
    if hp == "0" and kind.split()[0:2] == ["look", "daemon"]:
        return False   # a daemon holds its memory for hours: it never passes what the play machine waits on (07:14)
    # a waiter that fits runs now, whatever its place in the queue: turn order never idles the machine (2026-12-15: a
    # 0 GB pass waited 711 s "in turn"). Only a head short of memory and passed past its time has freed memory kept
    # for it, and only when this waiter would take what the head lacks.
    # a head short of memory and passed past its time goes next: nothing new starts until it has, so a stream of
    # small jobs never starves it (2026-12-15: seed-forms waited 70 minutes); it also asks idle look daemons to leave
    # (acquire).
    head = q[0][1]
    # a daemon at the head never stops others (it holds its memory for hours); a small job (SMALL_GB) always passes
    # among the first lanes the order is what was asked for: no job, small or not, takes the room an earlier lane's
    # job lacks (2026-12-23: 1.4 GB placing runs passed the 3.6 GB build the update waited on, one after another)
    mine = first_rank(me)
    after = ranked is not None and mine is not None and mine > ranked
    # nor does any later job, small or not, take the room that a step the play machine waits on lacks, from its first
    # second (2026-12-25: the update's 1.9 GB plan waited 837 s with 1.0 to 1.9 GB free while jobs under 1.5 GB passed
    # it), or that a landing lacks, where the landing is small itself: a large one waits its turn as other work does
    if ranked is None and not ticket.name.startswith("0-"):
        after = hp == "0" or hp == "1" and landing(head) and not landing(me) and _need(d, head) <= SMALL_GB * GB
    if not long_lived(head.get("kind")) and (after or (_need(d, me) > SMALL_GB * GB
                                                       and now - int(ht) / 1e9 > PASS_HEAD_S.get(hp, 600.0))) and world_free(d, q[0][0], head, q)[0] \
            and not _admissible(d, q[0][0], head, q):
        # it fits once the running jobs that end (all but long-lived daemons) have ended: new starts wait for it; a
        # head that could never fit (a daemon holds too much) is not waited for
        ending = [e for _, e in _entries(d, "running") if not long_lived(e.get("kind")) and not holds_children(e)]
        durs = estimates(d).get("_dur") or {}
        pass_s = PASS_HEAD_S.get(hp, 600.0)
        long_wait = now - int(ht) / 1e9 > 3 * pass_s   # past three pass times a job of no measured duration counts as due
        soon = all(max(durs[e["kind"]]) - (now - float(e.get("t0") or now)) <= pass_s if durs.get(e.get("kind", ""))
                   else long_wait for e in ending)
        if (soon or after) and _need(d, head) <= mem_available() + sum(tree_rss(e["pid"]) for e in ending) - RESERVE:
            return False
    return True


FELL = 0.9       # holding under this share of its own peak, a job has fallen from it
PLATEAU_S = 600.0   # a job that has set no new peak for this long has no growth to come: the pass time of the head it would keep waiting
YOUNG_S = 60.0   # a job of a kind with no measured time to peak counts as still growing this long


def owed(e: dict, d: Path | None = None) -> float:
    """What a running job may still take: its charge less what it holds, in memory and in swap (MemAvailable already
    leaves out the first, swap_debt takes off the second), for its whole run until it has reached its kind's measured
    peak. A daemon is what it holds."""
    if long_lived(e.get("kind")):
        return 0.0
    held = tree_rss(e["pid"]) + tree_swap(e["pid"])
    ran = time.time() - float(e.get("t0") or time.time())
    due = charge(e)
    if e.get("stray") and e.get("measuring") and ran > YOUNG_S:
        return 0.0   # a script nothing measured: no measure says it will grow, and what it holds is counted as it does
    if holds_children(e) or (ran > YOUNG_S and held < 0.1 * due):
        return 0.0   # a wrapper whose work runs in children admitted on their own (the shared test): owed nothing
    # owed for its whole run until it has reached its kind's measured peak (its charge): a job admitted on a small early
    # reading grows to its known peak later (2026-12-15 21:50: eight jobs admitted with under 1 GB available, memory
    # pressure full 62% over ten minutes, the processors 36% busy); a job that peaked and fell is owed nothing more
    top = float(e.get("held_peak") or 0.0)
    if due <= top * MARGIN * 1.01 and (held < FELL * top or time.time() - float(e.get("peak_at") or time.time()) > PLATEAU_S):
        return 0.0   # it peaked within the margin of its charge and let go of it: the margin is no growth to come (2026-12-23:
                     # a kit shot that had peaked at 5.5 GB and held 2.9 was owed 1.1 GB); or it has stood at its peak for
                     # PLATEAU_S (2026-12-25: three jobs, each half an hour at its peak, were owed 0.8 GB of margin)
    return max(0.0, due - max(held, top))


def swap_debt(running: list) -> float:
    """What the running jobs have in swap: they read it back as they run on, into memory that MemAvailable shows as free
    because it was pushed out. A job inside another's tree is counted with it."""
    pids = {e["pid"] for _, e in running}
    return sum(tree_swap(e["pid"]) for _, e in running if not pids & set(e.get("ancestors") or []))


def mem_pressure() -> float:
    """/proc/pressure/memory `some avg10`: the share of the last ten seconds some task waited for memory (ARGONIA_HEAVY_PSI
    under a test; 0 inside pytest)."""
    if os.environ.get("ARGONIA_HEAVY_PSI") not in (None, ""):
        return float(os.environ["ARGONIA_HEAVY_PSI"])
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return 0.0
    try:
        return float(Path("/proc/pressure/memory").read_text().split()[1].split("=")[1])
    except (OSError, IndexError, ValueError):
        return 0.0


def mem_pressure_full(over: int = 10) -> float:
    """/proc/pressure/memory `full avg10` (or avg60): the share of the last ten (sixty) seconds every runnable task
    waited for memory (ARGONIA_HEAVY_PSI_FULL, ARGONIA_HEAVY_PSI_FULL60 under a test; 0 inside pytest)."""
    said = os.environ.get("ARGONIA_HEAVY_PSI_FULL" + ("60" if over == 60 else ""))
    if said not in (None, ""):
        return float(said)
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return 0.0
    try:
        full = next(ln for ln in Path("/proc/pressure/memory").read_text().splitlines() if ln.startswith("full"))
        return float(dict(x.split("=") for x in full.split()[1:])[f"avg{over}"])
    except (OSError, KeyError, ValueError, StopIteration):
        return 0.0


# new starts stop at this "full" pressure, measured (sar, 14 and 15 Dec, ten-minute rows with 4 or more runnable): at
# full 0-10% the processors were 86-93% busy, at 10-15% 77% (iowait 14%), 30-35% 64%, 60-75% 26-36%: past 10% wall
# time measurably exceeds processor time (again 16 to 24 Dec, 603 rows: busy 90% at full 5-10%, 72% at 10-20%, 65% at
# 20-40%). It is read over ten seconds and over sixty: a storm comes in waves, and of the 19 rows whose minute stood
# past 10%, ten led to ten more minutes past it; of the 571 under 5%, 2 in a hundred
BRAKE_START_FULL = float(os.environ.get("ARGONIA_HEAVY_BRAKE_START_FULL", "10"))
BRAKE_PSI = float(os.environ.get("ARGONIA_HEAVY_BRAKE_PSI", "10"))   # some avg10, %: tasks stalled on memory a tenth of the time
# new starts stop only at this pressure: in the shared test's pass of e5624c8cf, 10 to 49% came with 3 to 10 GB
# available and held jobs that fitted (most lines 10-25%); 50 to 98% was the swap storm (available 3.0 GB at 85-98%)
BRAKE_START_PSI = float(os.environ.get("ARGONIA_HEAVY_BRAKE_START_PSI", "50"))


def brake_step(d: Path, since: list) -> None:
    """Under memory pressure past BRAKE_PSI for BRAKE_HOLD_S, the youngest running job of the lowest class (2: a
    measurement, 3: the background) is paused (SIGSTOP); every paused job goes on (SIGCONT) once pressure is under half
    the line. Never a kill, never work (class 0 or 1)."""
    import signal
    p = mem_pressure()
    run = _entries(d, "running")
    if p < BRAKE_PSI / 2:
        since[0] = 0.0
        for f, e in run:
            if e.get("braked"):
                try:
                    os.kill(int(e["pid"]), signal.SIGCONT)
                except OSError:
                    pass
                e.pop("braked", None)
                f.write_text(json.dumps(e))
        return
    if p < BRAKE_PSI:
        return
    since[0] = since[0] or time.time()
    if time.time() - since[0] < BRAKE_HOLD_S:
        return
    low = [(f, e) for f, e in run if f.name[0] in "23" and not e.get("braked")]
    if low:
        f, e = max(low, key=lambda fe: (fe[0].name[0], float(fe[1].get("t0") or 0)))
        try:
            os.kill(int(e["pid"]), signal.SIGSTOP)
            e["braked"] = time.time()
            f.write_text(json.dumps(e))
            print(f"heavy: memory pressure {p:.0f}%: paused {e['kind']} pid {e['pid']} until it eases",
                  file=sys.stderr, flush=True)
        except OSError:
            pass
        since[0] = time.time()


BRAKE_HOLD_S = 60.0


def brake() -> str:
    """Why nothing new starts now, or '': memory pressure past BRAKE_PSI. The brake, not a reservation, is what stops
    the machine swapping."""
    p = mem_pressure()
    for over in (10, 60):
        if (f := mem_pressure_full(over)) >= BRAKE_START_FULL:
            return f"memory pressure full {f:.0f}% (avg{over}) past {BRAKE_START_FULL:.0f}%: nothing new starts until it eases"
    return (f"memory pressure {p:.0f}% (some avg10) past {BRAKE_START_PSI:.0f}%: nothing new starts until it eases"
            if p >= BRAKE_START_PSI else "")


def _free(running, d: Path | None = None) -> float:
    """Available memory less what running jobs are still owed, what they have in swap, and the reserve."""
    return mem_available() - swap_debt(running) - sum(owed(e, d) for _, e in running) - RESERVE


def first_run_floor(d: Path, kind: str) -> float:
    """What a never-measured kind waits for before its first run: the largest peak measured of its family (the kinds
    sharing its first words, three, then two, then one), else of any kind; nothing measured on the machine at all, 0.
    It is a wait, never its charge: the run is charged all the free memory there is (acquire)."""
    top = {k: max(v) for k, v in current_runs(estimates(d)).items()}
    words = kind.split()
    if (roomed := by_room(top, words)) is not None:
        return roomed
    alone = "alone" in words      # an alone run is never charged the merged plugin's runs of its family
    for n in (3, 2, 1):
        fam = [m for k, m in top.items() if k.split()[:n] == words[:n] and ("alone" in k.split()) == alone]
        if fam:
            return max(fam) * GB
    return max(top.values(), default=0.0) * GB


LEAST_CORES = 0.5   # a kind's charge never falls under this: its runs were measured beside others that took its cores


def cpu_need(d: Path, kind: str) -> float:
    """The cores a kind keeps busy, measured: what its runs would have kept busy with none to share (wanted), at least
    their processor seconds over their wall seconds; largest of the last five, up to the machine's; a kind never
    measured, one core."""
    runs = (estimates(d).get("_cpu") or {}).get(kind) or []
    return min(max(LEAST_CORES, *runs), _cores()) if runs else 1.0


CPU_WINDOW_S = 30.0   # what a running job is charged is its use over this long: six looks, STRAY_EVERY_S apart


def _tree_use(pid: int, leave: set) -> tuple[float, dict]:
    """The processor seconds a job's tree has had, its ended children's among them, less every tree in `leave` (jobs
    admitted on their own); and each live thread's seconds run and seconds it stood ready with no core."""
    total, threads, seen, todo = 0.0, {}, set(leave), [pid]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            with open(f"/proc/{p}/stat") as f:
                total += sum(int(x) for x in f.read().rsplit(")", 1)[1].split()[11:15]) / os.sysconf("SC_CLK_TCK")
            tasks = os.listdir(f"/proc/{p}/task")
        except (OSError, IndexError, ValueError):
            continue
        for t in tasks:
            try:
                with open(f"/proc/{p}/task/{t}/schedstat") as f:
                    run, ready = f.read().split()[:2]
                threads[t] = [int(run) / 1e9, int(ready) / 1e9]
                with open(f"/proc/{p}/task/{t}/children") as f:
                    todo += [int(x) for x in f.read().split()]
            except (OSError, ValueError):
                continue
    return total, threads


def use_between(was: dict, now: dict) -> tuple[float, float]:
    """Two looks at a job -> the cores it used between them, and the cores it would have kept busy with none to share: a
    thread that ran r seconds of dt and stood ready for w of them does the same work alone in dt - w."""
    dt = max(now["at"] - was["at"], 0.001)
    # a job admitted on its own that ended since passes its seconds to its parent's account: not this job's use
    gone = sum(t for p, t in was["inner"].items() if p not in now["inner"])
    used = max(0.0, now["total"] - was["total"] - gone) / dt
    alone = 0.0
    for t, (run, ready) in now["threads"].items():
        r0, w0 = was["threads"].get(t, (0.0, 0.0))
        r, w = max(run - r0, 0.0), max(ready - w0, 0.0)
        alone += min(1.0, r / max(dt - w, r, 0.001))
    return used, max(used, alone)


def sample_cpu(d: Path, now: float | None = None) -> None:
    """One look at every running job's processor use, kept in cpu.json: every running and waiting job looks, by the rule
    installed now (catch), so one admitted by older code is measured too."""
    now = now or time.time()
    old, new, inside = _read(d / "cpu.json") or {}, {}, 0.0
    entries = [e for _, e in _entries(d, "running")]
    pids = {int(e["pid"]) for e in entries}
    for e in entries:
        pid = int(e["pid"])
        inner = (_descendants(pid) & pids) - {pid}
        total, threads = _tree_use(pid, inner)
        look = {"at": now, "total": total, "threads": threads, "inner": {str(p): _tree_use(p, set())[0] for p in inner}}
        row = old.get(str(pid)) or {}
        same = row.get("t0") == e.get("t0")
        uses = [u for u in row.get("uses", []) if now - u[0] < CPU_WINDOW_S] if same else []
        secs, wants = row.get("wants", (0.0, 0.0)) if same else (0.0, 0.0)
        if same and now > row["look"]["at"]:
            dt, (used, alone) = now - row["look"]["at"], use_between(row["look"], look)
            uses.append([row["look"]["at"], now, used, alone, bool(e.get("draws"))])
            secs, wants, inside = secs + dt, wants + dt * alone, inside + used
        new[str(pid)] = {"t0": e.get("t0"), "look": look, "uses": uses, "wants": [secs, wants]}
    was, busy = old.get("machine") or {}, _busy_s()
    rest = [u for u in was.get("uses", []) if now - u[0] < CPU_WINDOW_S]
    if was and now > was["at"]:
        rest.append([was["at"], now, max(0.0, (busy - was["busy"]) / (now - was["at"]) - inside)])
    new["machine"] = {"at": now, "busy": busy, "uses": rest}
    tmp = d / f"cpu.json.{os.getpid()}"
    tmp.write_text(json.dumps(new))
    tmp.replace(d / "cpu.json")


def _busy_s() -> float:
    """The processor seconds the whole machine has spent on work since it started, every core together."""
    with open("/proc/stat") as f:
        t = [int(x) for x in f.readline().split()[1:8]]
    return (t[0] + t[1] + t[2] + t[5] + t[6]) / os.sysconf("SC_CLK_TCK")


def outside_cores(samples: dict, now: float | None = None) -> float:
    """The cores kept busy by what no admitted job is (landings' git and builds, tests, the session itself): the
    machine's own reading less the admitted jobs' use, over the window. Nothing has to ask to be counted."""
    uses = (samples.get("machine") or {}).get("uses") or []
    if not uses or (now or time.time()) - uses[-1][1] > CPU_WINDOW_S / 2:
        return 0.0
    return sum((b - a) * n for a, b, n in uses) / sum(b - a for a, b, _ in uses)


def wanted(d: Path, pid: int, t0) -> float:
    """The cores a run would have kept busy with none to share, over its whole length so far (sample_cpu): four workers
    that got a third of a core each want four. 0 when it was never looked at."""
    row = (_read(d / "cpu.json") or {}).get(str(pid)) or {}
    secs, wants = row.get("wants", (0.0, 0.0)) if row.get("t0") == t0 else (0.0, 0.0)
    return min(wants / secs, _cores()) if secs else 0.0


def _cores() -> float:
    return float(os.environ.get("ARGONIA_HEAVY_CORES") or os.cpu_count() or 1)


def cpu_now(e: dict, samples: dict, need: float, now: float | None = None) -> float:
    """The cores a running job is charged: what it would have kept busy over the window with none to share, each worker
    process it started counted (a job that forks four is charged four), up to the machine's. Until it has been looked at over half the window (or when
    nobody has looked since), its kind's measure."""
    now = now or time.time()
    row = samples.get(str(e.get("pid"))) or {}
    if row.get("t0") != e.get("t0"):
        return need
    uses = []
    for u in reversed(row.get("uses", [])):
        if u[4] != bool(e.get("draws")):
            break                               # a daemon's draw is measured by its draw alone
        uses.append(u)
    span = sum(u[1] - u[0] for u in uses)
    if span < CPU_WINDOW_S / 2 or now - uses[0][1] > CPU_WINDOW_S / 2:
        return need
    used, alone = (sum((u[1] - u[0]) * u[i] for u in uses) / span for i in (2, 3))
    return max(used, min(alone, _cores()))


def cpu_charged(d: Path) -> tuple[float, list[str]]:
    """The cores the running jobs are charged and who holds them: each what it uses (cpu_now); a look daemon nothing
    between its draws; nothing for a holder whose steps are admitted themselves, or a job that is stopped; and one for
    each test run that holds a turn of its own (tooling/cpu_turn.py)."""
    total, who, samples = 0.0, [], _read(d / "cpu.json") or {}
    for _, e in _entries(d, "running"):
        if long_lived(e.get("kind")) and not e.get("draws") or holds_children(e) or e.get("braked") or stopped(int(e["pid"])):
            continue
        n = cpu_now(e, samples, cpu_need(d, DRAW if long_lived(e["kind"]) else e["kind"]))
        total += n
        who.append(f"{e['kind'][:60]} {n:.1f}")
    tests = d.parent.glob("cpu.run.*") if d == lock_dir() else ()
    n = sum(1 for f in tests if f.name.rsplit(".", 1)[-1].isdigit() and _alive(int(f.name.rsplit(".", 1)[-1])))
    rest = max(float(n), outside_cores(samples))     # a test run that holds a turn wants its core even while it gets none
    return total + rest, who + ([f"outside the admission {rest:.1f}"] if rest else [])


def stopped(pid: int) -> bool:
    """Whether a job's work stands stopped (SIGSTOP): the job itself, or everything it started."""
    def state(p: int) -> str:
        try:
            with open(f"/proc/{p}/stat") as f:
                return f.read().rsplit(")", 1)[1].split()[0]
        except (OSError, IndexError):
            return ""
    if state(pid) == "T":
        return True
    kids = [state(p) for p in _descendants(pid) - {pid}]
    return bool(kids) and all(k in ("T", "Z", "") for k in kids)


def cpu_fits(d: Path, kind: str, waited: float = 0.0, most: float = 99.0) -> tuple[bool, str]:
    """Processor room by charges, as memory: the cores the running jobs are charged and this kind's own are within the
    machine's (`most`: what one that opens only the workers there is room for asks for). With nothing charged it runs, whatever it needs, and past its bound (cpu_wait) whatever is charged: jobs that wait for no
    core can hold the charge over the cores without end (2026-12-24: 6.9 of 4, a build waiting)."""
    cores = _cores()
    (held, who), need = cpu_charged(d), min(cpu_need(d, kind), most)
    ok = not held or held + need <= cores + 0.05 or waited >= cpu_wait(d, kind)
    return ok, ("" if ok else f"the processors are spoken for: {held:.1f} of {cores:.0f} cores ({'; '.join(who)}), "
                f"{kind} keeps {need:.1f} busy")


def worker_room(d: Path, first: bool) -> int:
    """How many workers a job admitted now may open (tooling/worker_cap.py): the cores nobody is charged for, one at the
    least; every core for what goes first."""
    return max(1, int(_cores() - (0.0 if first else cpu_charged(d)[0])))


PLAY_WEIGHT = 5000    # what the play machine waits on, ahead of the first lanes too (job_guard starts the update with it)
FIRST_WEIGHT = 1000   # a first lane's job against 100 for the group every other process of ours is in (cpu.weight's default)
CPU_WAIT_S = BG_AGE_S   # past this wait, or CPU_WAIT_WORKS times its own work, a job waits for memory alone
# With ten minutes for every job, 372 of a day's 596 waits for the cores ended by the bound and not by room, and 9.5 of 4 cores
# were charged. The day's 3,506 admissions replayed (25 December 2026): a job over a core-minute ended after 26.7 minutes on
# average by that rule and 17.4 by this (the middle one 15.9 and 8.4, the slowest twentieth 94 and 79); eight works 16.1, none 16.5.
CPU_WAIT_WORKS = 4.0


def cpu_wait(d: Path, kind: str) -> float:
    """How long a job waits for the cores before it starts whatever they are charged: long work waits longer than short."""
    import statistics
    return max(CPU_WAIT_S, CPU_WAIT_WORKS * statistics.median(_core_s(estimates(d), kind) or [0.0]))


def first_lanes() -> list[dict]:
    """The lanes whose jobs go first, in the order they go: rows {match, why, until?} of ~/.argonia/state/first-lanes.json
    (`heavy first add <lane> --why ... [--at N] [--until <UTC time>]`); a row past its `until` no longer counts."""
    f = Path(os.environ.get("ARGONIA_FIRST_LANES") or Path.home() / ".argonia" / "state" / "first-lanes.json")
    try:
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        return [r for r in json.loads(f.read_text()) if r.get("match") and (r.get("until") or "9") > now]
    except (OSError, ValueError):
        return []


def is_first(e: dict) -> bool:
    """Whether a job is a first lane's: the lane's name stands in the folder it runs in or in its kind (a scratch
    script's kind says its lane)."""
    return first_rank(e) is not None


def first_rank(e: dict, rows: list[dict] | None = None) -> int | None:
    """The place of a job's lane among the first lanes (0 goes first), None for any other job."""
    if e.get("play"):
        return None      # what the play machine waits on goes ahead of the first lanes, whatever folder it runs in
    where = f"{e.get('cwd') or ''} {e.get('kind') or ''}"
    return next((i for i, r in enumerate(first_lanes() if rows is None else rows) if r["match"] in where), None)


def landing(e: dict) -> bool:
    """A lane's step that lands its work, its lane check or its push: a minute or so, and the lane is free."""
    w = (e.get("kind") or "").split()
    return w[1:2] == ["lanecheck"] or w[:2] == ["git", "push"]


# the steps that bring a place onto main or to its bar by what they are: its build, its one check, its placing, the plugin
DELIVERY = re.compile(r"(tools\.)?places (build|check|draft check|lanecheck)\b|tools\.places\.placing (batch|streets)\b|many |seed-forms")
HEAD_START_S = 1800.0    # how much earlier than it asked such a job stands in the queue: of the 2,036 waits of 25 December 2026
                         # ten passed half an hour, so it goes before nearly all else that waits, and nothing waits behind it for ever


def delivers(e: dict) -> bool:
    """Whether a job brings a place onto main or to its bar: its asker's word (HEAVY_DELIVERS=1, or 0 for a trial, a
    profile, a comparison), else by what it is."""
    return bool(e["delivers"]) if "delivers" in e else bool(DELIVERY.match(e.get("kind") or ""))


def turn(fe: tuple) -> tuple:
    """Where a waiter of its class stands: by arrival, a job that delivers HEAD_START_S before its own."""
    f, e = fe
    cls, at = f.name.split("-")[:2]
    return cls, int(at) - (int(HEAD_START_S * 1e9) if cls == "1" and delivers(e) else 0), f.name


def in_order(q: list) -> list:
    """The queue as it is served: what the play machine waits on, the first lanes' jobs in their rows' order (a job that
    asked before its lane was made first among them; a daemon keeps its place), then by class, landings first in theirs,
    and each in its turn (turn): what delivers a place before a trial, a profile, a comparison or a still."""
    rows = first_lanes()

    def key(fe):
        f, e = fe
        cls, rest = f.name.split("-", 1)
        rank = None if long_lived(e.get("kind")) else first_rank(e, rows)
        return ("0", rank, 0, rest) if rank is not None else (cls, -2 if cls == "1" and landing(e) else -1, *turn(fe)[1:])
    return sorted(q, key=key)


def poll_s(q: list, ticket: Path) -> float:
    """How long a waiter sleeps before it asks again: the three the queue serves next every two seconds, those behind them every
    six. Each asking reads every running job and the queue: eighteen waiters took 0.4 of a core between them (25 December 2026)."""
    return 2.0 if any(f == ticket for f, _ in in_order(q)[:3]) else 6.0


BRIEF_CORE_S = 60.0   # a job of at most a core-minute, measured, never waits for cores. Of the 4,332 kinds
                      # measured by 2026-12-25, 3,271 are of this size (middle run 5 s; nine in ten never took over
                      # 42 s; memory 0.24 GB in the middle, 1.29 GB at nine in ten) and do 10.4% of the processor
                      # work, which is the most their passing can cost the rest; at 120 s it is 19%, at 240 s 33%.
                      # The minute lets no memory by: over STRAY a brief job takes only what is there (light, brief_peak)


def _core_s(raw: dict, kind: str) -> list[float]:
    """The processor seconds of a kind's measured runs (its cores by its seconds)."""
    cpu, dur = ((raw.get(k) or {}).get(kind) or [] for k in ("_cpu", "_dur"))
    return [c * s for c, s in zip(cpu[-len(dur):], dur[-len(cpu):])] if cpu and dur else []


def _step(kind: str, places: set[str]) -> tuple:
    """The place step a kind is a run of, whatever place it names (`places extract`, `places kit_intake changed`), under
    any of its names; () for any other command: only a place step's runs say what another place's will take (of 218
    kinds so foretold brief from the machine's record of 2026-12-24, 207 were; of 543 when scripts and commands foretold
    each other, 480)."""
    w = kind.split()
    if w and w[0].startswith("tools.places."):
        w = ["places", w[0][len("tools.places."):], *w[1:]]
    if len(w) < 3 or w[0] not in ("places", "tools.places", "place"):
        return ()
    more = next((x for x in w[2:] if x.startswith("--") or x not in places and x.replace("-", "_").isidentifier()), "")
    return ("place" if w[0] == "place" else "places", w[1].replace("-", "_"), more)


def _only(kind: str) -> frozenset:
    """The rules a check was asked for (`places draft check thorn only seat,life`), or none."""
    m = re.search(r"(?:^| )(?:--)?only[ =]([\w,-]+)", kind)
    return frozenset(m[1].split(",")) if m else frozenset()


def _script(kind: str) -> str:
    """The name of the script a kind runs (`script kits shot.py Bath`: shot.py), or ''."""
    return next((w for w in kind.split()[:3] if w.endswith((".py", ".sh"))), "")


def _script_verb(kind: str) -> str:
    """What a script is asked to do, the word after its name (`pages.py mark atlas --version 1798..`: mark), or ''."""
    w = kind.split()
    i = w.index(_script(kind))
    return w[i + 1] if len(w) > i + 1 else ""


def _measured_like(raw: dict, kind: str) -> list[str]:
    """The kinds whose runs say what this one takes: itself once measured; a script, every run of a script of its name
    asked the same thing (_script_verb), whatever lane ran it and on what, else its every run (of the 1,338 script kinds the
    machine had measured on 25 December 2026, 599 were so foretold light against 496, and 13 wrongly: `pages.py mark`, 17 s
    and 0.3 GB, waited 16 minutes for `pages.py owed`'s seven); a place step, its measured runs of the same place, else every measured run of it (of the verb whole where its second word
    was never seen, a place not yet drafted or a new sub-command, and every run of the verb was brief). None: nothing measured says anything of it."""
    if _core_s(raw, kind):
        return [kind]
    if name := _script(kind):
        runs = [k for k in raw.get("_cpu") or {} if _script(k) == name and _core_s(raw, k)]
        return [k for k in runs if _script_verb(k) == _script_verb(kind)] or runs
    places = known_places()
    step = _step(kind, places)
    if not step:
        return []
    runs = [(k, s) for k in raw.get("_cpu") or {} if (s := _step(k, places)) and s[:2] == step[:2] and _core_s(raw, k)]
    if asked := _only(kind):      # a check of some rules: the runs of those rules, else of parts that make them up
        part = [k for k, _ in runs if _only(k) and _only(k) <= asked]
        if part and frozenset().union(*map(_only, part)) == asked:
            return [k for k in part if _only(k) == asked] or part
        return [k for k, _ in runs if _only(k) >= asked]
    if same := [k for k, s in runs if s == step]:
        here = places & set(kind.split())      # the same step of the same place says it before another place's does
        return [k for k in same if here and here <= set(k.split())] or same
    every = [k for k, _ in runs]      # a new sub-command: its verb's runs say it is brief when all were, else nothing
    return every if all(max(_core_s(raw, k)) <= BRIEF_CORE_S for k in every) else []


def _at(xs, part: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(part * len(xs)))]


def brief(d: Path, kind: str, raw: dict | None = None) -> bool:
    """Whether the kind's middle measured run took at most BRIEF_CORE_S of processor; for a kind never measured, whether the
    middle of the runs that say what it takes did (_measured_like)."""
    raw = estimates(d) if raw is None else raw
    like = _measured_like(raw, kind)
    return bool(like) and _at([_at(_core_s(raw, k), 0.5) for k in like], 0.5) <= BRIEF_CORE_S


def brief_peak(d: Path, kind: str, raw: dict | None = None) -> float | None:
    """The memory of a brief kind in bytes: its own largest run, or for one never measured what three in four of the kinds
    that say it take. None for any other kind."""
    raw = estimates(d) if raw is None else raw
    if not brief(d, kind, raw):
        return None
    return _at([max(runs_of(raw, k), default=1.0) for k in _measured_like(raw, kind)], 0.75) * GB


def small(d: Path, kind: str) -> bool:
    """A kind whose measured runs hold at most STRAY: too little to keep another job's memory from it, however long it runs."""
    est = admit_estimate(d, kind)
    return est is not None and est <= STRAY


def light(d: Path, kind: str) -> bool:
    """A brief job that holds at most STRAY, the line over which a job is the admission's: it passes at once, for it takes
    seconds of one core and less memory than what never asks."""
    peak = brief_peak(d, kind)
    return peak is not None and peak <= STRAY


def first_share(pid: int) -> bool:
    """Put a class 0 job in a control group of its own with its weight of a busy core to the others' 100, by the
    user's systemd (what it starts is in the group with it). A nice level cannot do this: it can only be raised, so
    every other process of the machine would have to be slowed for good to let this one through."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return False
    try:
        with open(f"/proc/{pid}/cgroup") as f:
            unit = f.read().strip().rsplit("/", 1)[-1]
        return subprocess.run(share_call(pid, unit), capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def share_call(pid: int, unit: str, weight: int | None = None) -> list[str]:
    """The call that gives a job its share. A job_guard job has a control group already: its weight is raised where it
    is, so `job_guard.sh stop` still ends the whole job; any other process moves into a group of its own."""
    weight = str(weight or (PLAY_WEIGHT if os.environ.get("ARGONIA_HEAVY_PRIORITY") == "1" else FIRST_WEIGHT))
    call = ["busctl", "--user", "call", "org.freedesktop.systemd1", "/org/freedesktop/systemd1",
            "org.freedesktop.systemd1.Manager"]
    if unit.startswith("jg-") and unit.endswith(".service"):
        return [*call, "SetUnitProperties", "sba(sv)", unit, "true", "1", "CPUWeight", "t", weight]
    return [*call, "StartTransientUnit", "ssa(sv)a(sa(sv))", f"argonia-first-{pid}-{time.time_ns()}.scope", "fail", "2",
            "PIDs", "au", "1", str(pid), "CPUWeight", "t", weight, "0"]


def oldest(d: Path, q: list, now: float) -> tuple[Path, dict] | None:
    """The first in line of the jobs that wait for the cores alone and have waited BG_AGE_S: the next core is its own."""
    for f, e in sorted(q, key=turn):
        if f.name[0] in "12" and now - int(f.name.split("-")[1]) / 1e9 > BG_AGE_S and not long_lived(e.get("kind")) and not twin(d, e) \
                and may_run(d, f, e["kind"], q, _fits_entry(d, e)[0], now):
            return f, e
    return None


def _due(d: Path, f: Path, e: dict, now: float) -> bool:
    """Whether a waiter has waited its bound (cpu_wait), counted afresh from a start its wait gave to one ahead of it."""
    return now - max(int(f.name.split("-")[1]) / 1e9, float(e.get("given") or 0.0)) >= cpu_wait(d, e["kind"])


def cpu_turn(d: Path, me: dict, q: list, waited: float, cls: str = "") -> tuple[bool, str]:
    """Whether the processors have room for this waiter now (cpu_fits); always for class 0, a first lane's job, a step
    of a running holder, a landing's step, a brief job and one nothing measured says anything of. A look daemon asks for no
    core, but neither it nor any other job passes the one that has waited BG_AGE_S longest (oldest), which needs one free core
    and no more; a job whose own bound is up behind it gives it that start, and a daemon passes it after BG_AGE_S of its own."""
    ticket = next((f for f, e in q if e.get("pid") == me.get("pid")), None)
    cls = cls or (ticket.name[0] if ticket else "1")
    daemon = long_lived(me["kind"])
    if cls == "0" or is_first(me) or holds_children(me) or holder_of(d, me) or landing(me) or not daemon and (
            brief(d, me["kind"]) or not ((estimates(d).get("_cpu") or {}).get(me["kind"]) or _measured_like(estimates(d), me["kind"]))):
        return True, ""
    if daemon and waited >= BG_AGE_S:
        return True, ""
    now = time.time()
    old = oldest(d, q, now)
    if old and old[1].get("pid") != me.get("pid") and (ticket is None or turn(old) < turn((ticket, me))):
        return False, f"the next core is for {old[1]['kind']} pid {old[1]['pid']}, which has waited {now - int(old[0].name.split('-')[1]) / 1e9:.0f} s"
    if daemon:
        return True, ""
    if old and old[1].get("pid") == me.get("pid"):
        ok, why = cpu_fits(d, me["kind"], waited, 1.0)
        behind = [] if ok else [(f, e) for f, e in q if f != ticket and f.name[0] in "12" and not long_lived(e.get("kind"))
                                and not brief(d, e["kind"]) and _due(d, f, e, now)]
        if behind:
            f, e = behind[0]
            f.write_text(json.dumps({**e, "given": now}))
            return True, ""
        return ok, why
    ok, why = cpu_fits(d, me["kind"], waited)
    if ok and waited < BG_AGE_S and not delivers(me) and (o := next((e for f, e in q if delivers(e) and e.get("pid") != me.get("pid") and not twin(d, e)
                                                                   and may_run(d, f, e["kind"], q, _fits_entry(d, e)[0], now)), None)):
        return False, f"the cores free now go first to what delivers a place: {o['kind']} pid {o['pid']}"
    if ok and waited < BG_AGE_S and (o := shorter(d, me, q)):
        return False, f"the cores free now go first to the shorter {o['kind']} pid {o['pid']}"
    return ok, why


def shorter(d: Path, me: dict, q: list) -> dict | None:
    """The waiter that starts before this one though both fit alone: its kind's measured work is less, the cores free
    now do not hold both, and it could start now (memory, the world, its turn). None once this one has waited its bound (cpu_wait)."""
    raw, held = estimates(d), cpu_charged(d)[0]
    cores = _cores() + 0.05
    work = lambda k: max(_core_s(raw, k), default=float("inf"))   # noqa: E731
    mine, need = work(me["kind"]), cpu_need(d, me["kind"])
    for f, e in q:
        if delivers(e) != delivers(me):
            continue        # a shorter trial never goes before what delivers, nor is it held for one (cpu_turn)
        theirs = cpu_need(d, e["kind"])
        if e.get("pid") != me.get("pid") and not long_lived(e["kind"]) and not twin(d, e) and work(e["kind"]) < mine \
                and held + theirs <= cores < held + theirs + need \
                and may_run(d, f, e["kind"], q, _fits_entry(d, e)[0], time.time()):
            return e
    return None


def cpu_class(cls: str, kind: str) -> None:
    """The admission's class made the job's processor priority: class 0 a share of its own, never niced; classes 2 and
    3 niced below work. Work and look daemons run as they were started."""
    if long_lived(kind):
        return
    if cls == "0":
        first_share(os.getpid())
    elif cls in ("2", "3"):
        try:
            os.setpriority(os.PRIO_PROCESS, 0, min(19, os.getpriority(os.PRIO_PROCESS, 0) + 10))
        except OSError:
            pass


def place_size(pid: str) -> int | None:
    """A place's size for a charge: its rows of things (every space's refs) and its land cells, from the asking
    checkout's place files (known_places' roots); None when it has no files."""
    for root in _place_roots():
        pd = root / "newworld" / "places" / pid
        if (pd / "place.json").exists():
            n = 0
            for f in pd.glob("spaces/*/refs.jsonl"):
                with open(f, "rb") as h:
                    n += sum(1 for _ in h)
            return n
    return None


def by_place_size(top: dict[str, float], words: list[str]) -> float | None:
    """A place step never measured for this place (`places check <place> ...`, `--only` a subset among them): the
    same step's measured peak for the place nearest in size, scaled by the two places' sizes, never above the largest
    nor below the smallest of the step's measured places (2026-12-19: South Watch's `check --only streets,kitsigns`,
    40 things, was charged 3.9 GB, every place's median check; it held 0.7). The step's runs under the very same
    switches come first, then its bare runs; where one place alone was measured the scale is not held up at its peak
    (2026-12-23: four outposts' plans were each charged Helstrom's 6.2 GB, the one bare build measured, and queued 13
    minutes with 10 GB available; they held 1.3 to 2.5). None for any other kind."""
    if len(words) < 3 or words[0] not in ("places", "tools.places") or words[2] not in known_places():
        return None
    alone = "alone" in words
    if any(k.split()[:3] == words[:3] and ("alone" in k.split()) == alone for k in top):
        return None       # the place's own runs of the step (its whole check for an `--only`) say it: first_charge
    mine = place_size(words[2])
    if mine is None:
        return None
    known, seen = known_places(), []
    for tail in (words[3:], ["alone"] if alone else []):
        for k, m in top.items():
            w = k.split()
            if len(w) >= 3 and w[:2] == words[:2] and w[2] != words[2] and w[2] in known and w[3:] == tail \
                    and (n := place_size(w[2])):
                seen.append((n, m))
        if seen:
            break
    if not seen:
        return None
    n, m = min(seen, key=lambda x: abs(x[0] - mine))
    peaks = [x[1] for x in seen]
    least = min(peaks) if len(peaks) > 1 else min(peaks[0], SMALL_GB)
    return min(max(m * mine / n, least), max(peaks)) * GB


def by_room(top: dict[str, float], words: list[str]) -> float | None:
    """A look daemon opened in one room never measured (`look daemon <place> room <space>`): the median newest peak of
    the same place's other rooms, else of every place's rooms; never the place's whole daemon, which holds its outdoor
    scene (2026-12-20: Gideon's BathInn, never measured, was charged 3.8 GB from the town's 3.4 GB daemon, waited 173 s
    for it, and held 0.5). None for any other kind."""
    import statistics
    if words[:2] != ["look", "daemon"] or len(words) < 5 or words[3] != "room":
        return None
    rooms = {k: m for k, m in top.items() if k.split()[:2] == ["look", "daemon"] and len(k.split()) >= 5
             and k.split()[3] == "room"}
    mine = [m for k, m in rooms.items() if k.split()[2] == words[2]]
    pick = mine or list(rooms.values())
    return statistics.median(pick) * GB if pick else None


def first_charge(d: Path, kind: str) -> float:
    """What a never-measured kind is charged to start: the median newest peak of its family (the kinds sharing its
    first three, two, then one words), else of every kind measured; its running entry then grows with what it
    holds (heavy_lock's sampler), so a larger run is charged what it is. Never the largest peak on the machine
    (2026-12-15: lane scripts charged 9.6 GB each held the shared test's 0 GB pass for twelve minutes with 10 GB
    free)."""
    import statistics
    top = {k: v[-1] for k, v in current_runs(estimates(d)).items() if v}
    words = kind.split()
    if (sized := by_place_size(top, words)) is not None:
        return sized
    if (roomed := by_room(top, words)) is not None:
        return roomed
    if (peak := brief_peak(d, kind)) is not None:
        return peak
    alone = "alone" in words      # an alone run is never charged the merged plugin's runs of its family
    for n in (3, 2, 1):
        fam = [m for k, m in top.items() if k.split()[:n] == words[:n] and ("alone" in k.split()) == alone]
        if fam:
            return statistics.median(fam) * GB
    return (statistics.median(top.values()) if top else 0.5) * GB


def free_now(d: Path, running: list) -> tuple[float, float, float, float]:
    """(what a new job may take, the available memory, the running jobs' own in swap, what is still owed to them)."""
    with one_look(d):
        owe, debt, avail = sum(owed(e, d) for _, e in running), swap_debt(running), mem_available()
    return avail - debt - owe - RESERVE, avail, debt, owe


def _fits(d: Path, kind: str, fixed: float | None = None, pid: int | None = None) -> tuple[bool, str]:
    if fixed is None and light(d, kind):
        return True, f"{kind} is light"
    running = _entries(d, "running")
    names = "; ".join(f"{e['kind']} pid {e['pid']} in {e['cwd']}" for _, e in running) or "none"
    est = admit_estimate(d, kind) if fixed is None else fixed
    if est is None:   # never measured: charged the typical measured peak of the machine's kinds, grown as it runs
        est = first_charge(d, kind)
    # what the waiter already holds (a refresh loads its place before it asks) is part of its need, not memory missing
    if pid:
        est = max(0.0, est - tree_rss(int(pid)))
    # alone on the machine it runs, whatever its estimate: waiting could never make more room. Running jobs charged
    # nothing (a holder whose work runs in its children: the shared test) never free anything either (2026-12-08 05:30:
    # a 9.1 GB head behind a 0.0 GB holder waited forever, six fitting jobs behind it)
    # (a browser or another program that stays open is no job that ends)
    if not [e for _, e in running if float(e.get("est") or 0.0) > 0.2 * GB and not e.get("resident")]:
        return True, f"{kind} runs alone (nothing charged is running)"
    if (why := brake()):
        return False, f"{why}; running: {names}"
    # a brief job takes what is there now: it has ended before the running jobs grow to their peaks (25 December 2026: 27 of
    # them waited 4.9 hours in six for memory still owed to others). Only what the brief jobs beside it have still to take is kept.
    # So does a small one: `projection.py`, 0.1 GB, waited 20 minutes with 5.4 GB available for the 8.1 GB owed to others.
    peak = brief_peak(d, kind) if fixed is None else None
    if peak is not None or fixed is None and small(d, kind):
        with one_look(d):
            beside = sum(owed(e, d) for _, e in running if not long_lived(e.get("kind")) and (brief(d, e["kind"]) or small(d, e["kind"])))
            if max(est, peak or 0.0) <= mem_available() - RESERVE - beside:
                return True, f"{kind} is {'small' if peak is None else 'brief'}"

    # free: available, less what the running jobs have in swap, less their growth to their measured peaks, less the
    # reserve. MemAvailable grows by every page pushed out, and the job it belongs to reads it back: of the 24 ten-minute
    # rows of 16 to 24 Dec with more in swap than available, 10 led to ten minutes of full pressure past 10%; of the 573
    # others, 14. (The state of 2026-12-16 03:30, for which swap was once left out of this sum, was itself a storm: sar
    # has full 42% and 60% over its two ten-minute rows.) A light job never comes here
    free, avail, debt, owe = free_now(d, running)
    return est <= free, (f"{kind} needs {est / GB:.1f} GB, free {free / GB:.1f} GB (available {avail / GB:.1f}, running "
                         f"jobs' own in swap {debt / GB:.1f}, still owed to them {owe / GB:.1f}, reserve {RESERVE / GB:.1f}); "
                         f"running: {names}")


RELEASE = "release-idle-daemons"   # in the lock folder: a first-class job short of memory asks idle look daemons to quit

DAEMON_PAUSE_S = 60.0    # what it is asked after, whatever its own code honours: a lane's daemon runs its lane's copy of the look


def ask_release(kind: str, every: bool = True) -> None:
    """Ask for look daemons' memory, only when memory is what the waiter lacks: of every daemon for what the play machine
    waits on; else of one, the longest without a call, a minute at least (`DAEMON_PAUSE_S`: its lane calls again within it nine times in
    ten), and not asked these five minutes. (Asked by a job that waited for
    cores, each daemon left within a minute of its call and its lane's next picture opened the place again: 189 lives for 479
    calls in six hours, 25 December 2026.)"""
    f, now = lock_dir() / RELEASE, time.time()
    row = _read(f) or {}
    asked = {p: t for p, t in (row.get("asked") or {}).items() if now - t < 300.0}
    if every:
        asked = None
    else:
        idle = [e for _, e in _entries(lock_dir(), "running") if long_lived(e.get("kind")) and not e.get("draws") and str(e["pid"]) not in asked
                and now - float(e.get("last") or e.get("t0") or 0.0) >= DAEMON_PAUSE_S]
        if not idle:
            return
        asked[str(min(idle, key=lambda e: float(e.get("last") or e.get("t0") or 0.0))["pid"])] = now
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"by": kind, "asked": asked}))


def release_asked(anyone: bool = False) -> float:
    """When this look daemon was last asked for its memory (seconds since the epoch), or 0; with `anyone`, when any was."""
    f = lock_dir() / RELEASE
    try:
        at = f.stat().st_mtime
    except OSError:
        return 0.0
    asked = (_read(f) or {}).get("asked")
    return at if anyone or asked is None else float(asked.get(str(os.getpid())) or 0.0)


def release_by() -> str:
    try:
        return json.loads((lock_dir() / RELEASE).read_text())["by"]
    except (OSError, ValueError, KeyError, TypeError):
        return "?"


_RULES: dict = {}


STRAY = 0.5 * GB        # the lane rules' line: a job over half a gigabyte runs through the admission
STRAY_EVERY_S = 5.0
LEAVES_S = 30.0         # a job that ended its turn is given this long to end: a python lets go of a city's gigabyte in seconds


def leaving(d: Path, pid: int, said: bool = False) -> bool:
    """Whether a program's turn ended within LEAVES_S; `said`: it ends now. One that goes on past it and still holds
    memory (a refresh between two steps) is a stray like any other."""
    f = d / "leaving" / str(pid)
    try:
        if said:
            f.parent.mkdir(exist_ok=True)
            for old in f.parent.iterdir():
                if time.time() - old.stat().st_mtime > LEAVES_S:
                    old.unlink(missing_ok=True)
            f.touch()
        return time.time() - f.stat().st_mtime <= LEAVES_S
    except OSError:
        return False


SHELLS = ("bash", "sh", "dash", "tmux", "timeout", "nice", "env", "time", "setsid", "sudo", "xargs")
RESIDENT = ("claude", "sshd", "systemd", "cloudflared", "dbus-daemon", "(sd-pam)")   # the session and the machine's own


def _programs() -> list[dict]:
    """Every program of ours on the machine, whatever it is written in: the topmost process under a shell or the session,
    with what its whole tree takes (a browser is a dozen processes, none large): {pid, argv, cwd, rss, inside}, `inside`
    its descendants. Sizes are whole ones, the cheap reading; _catch reads the shares of a large one."""
    procs, page = {}, os.sysconf("SC_PAGE_SIZE")
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            if p.stat().st_uid != os.getuid():
                continue
            argv = [a for a in (p / "cmdline").read_bytes().decode(errors="replace").split("\0") if a]
            up = int((p / "stat").read_text().rsplit(")", 1)[1].split()[1])
            procs[int(p.name)] = {"pid": int(p.name), "argv": argv, "up": up, "cwd": os.readlink(p / "cwd"),
                                  "rss": int((p / "statm").read_text().split()[1]) * page}
        except (OSError, ValueError, IndexError):
            continue
    ours = {p for p, r in procs.items() if r["argv"] and Path(r["argv"][0].split()[0].rstrip(":")).name not in SHELLS + RESIDENT}
    out: dict[int, dict] = {}
    for p in ours:
        top, at = p, procs[p]["up"]
        while at in procs:
            top, at = (at if at in ours else top), procs[at]["up"]
        out.setdefault(top, {**procs[top], "rss": 0, "inside": set()})["inside"].add(p)
        out[top]["rss"] += procs[p]["rss"]
    return list(out.values())


def stray_kind(argv: list[str], cwd: str) -> str:
    """The kind a stray is booked under: the one the same command has through `heavy`; code read from stdin, its lane's."""
    scratch = str(Path.home() / ".argonia" / "scratch") + "/"
    if len(argv) < 2 or argv[1] == "-":
        lane = cwd[len(scratch):].split("/")[0] if (cwd + "/").startswith(scratch) else Path(cwd).name
        return f"script {lane} stdin"
    at = next((i for i, a in enumerate(argv[1:], 1) if not a.startswith("-")), None)
    if at is not None and "-m" not in argv[1:at] and "-c" not in argv[1:at]:
        argv = [*argv[:at], os.path.normpath(os.path.join(cwd, argv[at])), *argv[at + 1:]]
    return command_kind(argv)


def _look(d: Path) -> None:
    """A running or waiting job's look for strays, by the rule installed now; never one that ends the job that looks."""
    if _testing() or "PYTEST_CURRENT_TEST" in os.environ:
        return
    try:
        if hasattr(_rules(), "catch"):
            _rules().catch(d)
    except Exception:   # noqa: BLE001
        pass


def catch(d: Path | None = None, programs=None, say=None) -> list[str]:
    """Book every program (a python, a browser, Blender) that holds over STRAY and never came through the admission: it is
    charged there from now on, more as it grows (regrow), its kind is known from then, and it is told so on its own stderr and in
    ~/.argonia/state/heavy-bypass.log. Looked for by every running and waiting job, STRAY_EVERY_S apart. -> the kinds."""
    d = d or lock_dir()
    if not (d / "running").is_dir():
        return []
    mark = d / "stray-look"
    try:
        if programs is None and time.time() - mark.stat().st_mtime < STRAY_EVERY_S:
            return []
    except OSError:
        pass
    with open(mark, "w") as m:
        try:
            fcntl.flock(m, fcntl.LOCK_EX | fcntl.LOCK_NB)      # one look at a time: a program is booked once
        except OSError:
            return []
        os.utime(mark)
        if programs is None:
            try:
                regrow(d)
                sample_cpu(d)
            except (OSError, ValueError, KeyError, TypeError):   # a look lost: the next takes it
                pass
        return _catch(d, _programs() if programs is None else programs, say or _tell)


def regrow(d: Path) -> None:
    """Each program booked outside its own asking is charged what it has grown to and the margin, and its kind's measure
    follows: it was booked the moment it passed half a gigabyte, and that is no peak (2026-12-24: the map page, booked
    at 0.8 GB, reached 2.7, and its next run was charged 0.9)."""
    for f, e in _entries(d, "running"):
        if e.get("booked") and (held := own_held(e["pid"])) > float(e.get("held_peak") or 0.0) * 1.05 + 0.02 * GB:
            e.update(held_peak=held, peak_at=time.time(), est=held * MARGIN)
            tmp = d / f"tmp-{f.name}"
            tmp.write_text(json.dumps(e))
            tmp.replace(f)
            record(d, e["kind"], held, again=True)


def _catch(d: Path, programs: list[dict], say) -> list[str]:
    known = {e["pid"] for sub in ("running", "queue") for _, e in _entries(d, sub)}
    out = []
    for p in sorted(programs, key=lambda p: p["pid"]):      # a parent before what it started
        words = " ".join(p["argv"])
        if p["rss"] <= STRAY or "studio --port 8765" in words or "studio --host 127.0.0.1 --port 8765" in words:
            continue                                      # the owner's own studio is never queued for him
        if known & {p["pid"], *ancestors(p["pid"])} or leaving(d, p["pid"]):
            continue
        if "inside" in p:      # a whole tree: its shares, less the jobs in it that asked for themselves
            p = {**p, "rss": own_held(p["pid"])}
            if p["rss"] <= STRAY:
                continue
        kind = stray_kind(p["argv"], p["cwd"])
        python = p["argv"][0].rsplit("/", 1)[-1].startswith("python")
        (d / "running" / f"1-{time.time_ns():020d}-{p['pid']}").write_text(json.dumps(
            {"kind": kind, "pid": p["pid"], "cwd": p["cwd"], "world": "none", "admission": VERSION, "stray": True,
             "booked": True, **({} if python else {"resident": True}), "ancestors": ancestors(p["pid"]),
             "est": p["rss"] * MARGIN, "held_peak": p["rss"], "t0": time.time(), "since": time.strftime("%H:%M:%S")}))
        record(d, kind, p["rss"])
        out.append(kind)
        known.add(p["pid"])
        say(p, kind)
    return out


def _tell(p: dict, kind: str) -> None:
    words = " ".join(p["argv"])
    try:
        with open(f"/proc/{p['pid']}/fd/2", "a") as h:    # the lane reads it where it reads its own errors
            h.write(f"\nheavy: this program holds {p['rss'] / GB:.1f} GB and did not come through the machine's admission. "
                    f"It is booked there now as `{kind}`; run it as `~/.argonia/bin/heavy {words[:300]}`\n\n")
    except OSError:
        pass
    try:
        with open(Path.home() / ".argonia" / "state" / "heavy-bypass.log", "a") as h:
            h.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} pid {p['pid']} {p['rss'] / GB:.1f} GB outside the admission in "
                    f"{p['cwd']}: {words[:160]}\n")
    except OSError:
        pass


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

def _root(cwd: str) -> str:
    """The checkout a folder lies in, or ''."""
    p = Path(cwd)
    return next((str(x) for x in (p, *p.parents) if (x / ".git").exists()), "")


def call_of(argv, cwd: str) -> str:
    """What makes two runs of a script the same work: the script, its arguments (a file by its whole path) and the
    checkout it is run in; '' for a command that is no script."""
    argv = _bare(list(map(str, argv)))
    at = next((i for i, a in enumerate(argv) if a.endswith((".py", ".sh")) and "=" not in a), None)
    if at is None or at > 1 and any(not a.startswith("-") or a in ("-m", "-c") for a in argv[1:at]):
        return ""
    whole = [os.path.normpath(os.path.join(cwd, a)) for a in argv[at:]]
    return "\0".join([_root(cwd), whole[0], *(w if os.path.exists(w) else a for w, a in zip(whole[1:], argv[at + 1:]))])


def twin(d: Path, me: dict) -> dict | None:
    """The running job that is this very call (call_of): this one starts when it has ended. Never a job this one was
    started inside."""
    if not me.get("call"):
        return None
    up = {me.get("pid"), *(me.get("ancestors") or [])}
    return next((e for _, e in _entries(d, "running") if e.get("call") == me["call"] and e["pid"] not in up), None)


def for_admission(d: Path, kind: str) -> bool:
    """Whether what is measured of a command says it is the admission's: a run over half a gigabyte or a core-minute."""
    raw = estimates(d)
    like = _measured_like(raw, kind)
    return (estimate(d, kind) or 0.0) > STRAY or any(max(runs_of(raw, k), default=0.0) * GB > STRAY for k in like) or any(max(_core_s(raw, k)) > BRIEF_CORE_S for k in like)


def acquire(kind: str, wait: bool = True, world: str = "read", fixed: float | None = None,
            declared: float | None = None, call: str = "", stray: bool = False) -> Path:
    """Wait to be admitted, memory and the world together; return the running entry (the job counts as running while it
    exists). With wait False, admitted now or BlockingIOError."""
    global WAITED
    d = lock_dir()
    for sub in ("queue", "running"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    # 0: what the play machine or the landing waits on; 1: work; 2: a measurement, which never goes ahead of work;
    # 3: the background (the shared test while cards are being fixed): memory only when no other job waits, never aged
    prio = {"1": "0", "2": "2", "3": "3"}.get(os.environ.get("ARGONIA_HEAVY_PRIORITY", ""), "1")
    if fixed is None and declared is not None and estimate(d, kind) is None:
        # a light kind never measured is charged what its caller declares, never its family's largest peak (a
        # fraction-of-a-second audit waited 21 minutes for 7.6 GB); its run is measured all the same
        fixed = declared
    for f, e in _entries(d, "running"):   # booked as a stray before it asked: from here its own entry stands for it
        if e.get("stray") and e["pid"] == os.getpid():
            call = call or e.get("call", "")
            f.unlink(missing_ok=True)
    rules = _rules()
    first_lane = hasattr(rules, "is_first") and rules.is_first({"kind": kind, "cwd": os.getcwd()})
    # a first lane's job stands at the head of the queue; a daemon of its keeps its place (it holds memory for hours)
    asked = "0" if first_lane and not long_lived(kind) else prio
    name = f"{asked}-{time.time_ns():020d}-{os.getpid()}"
    me = {"kind": kind, "pid": os.getpid(), "cwd": os.getcwd(), "world": world, "admission": VERSION,
          "ancestors": ancestors(os.getpid()), **({"holds_children": True} if os.environ.get(CHILDREN) == "1" else {}),
          **({"fixed": fixed} if fixed is not None else {}), **({"call": call} if call else {}),
          **({"delivers": os.environ["HEAVY_DELIVERS"] != "0"} if os.environ.get("HEAVY_DELIVERS") else {}),
          **({"stray": True} if stray else {}), **({"play": True} if prio == "0" else {})}
    ticket = d / "queue" / name
    ticket.write_text(json.dumps(me))
    t0, said, cycled, waited_for, loud_at = time.time(), "", False, "", 0.0
    _brake_since = [0.0]
    need = estimate(d, kind) if fixed is None else fixed
    if need is not None and need > mem_available() - RESERVE:   # (each running job's memory read only where it can matter)
        # what the machine could give with every admitted job ended: a need above it would wait for ever
        held = sum(tree_rss(e["pid"]) for _, e in _entries(d, "running"))
        ceiling = mem_available() + held - RESERVE
        if need > ceiling:
            ticket.unlink(missing_ok=True)
            raise SystemExit(f"heavy: {kind} needs {need / GB:.1f} GB, more than this machine can ever give it "
                             f"({ceiling / GB:.1f} GB with every admitted job ended): nothing queued")
    try:
        while True:
            with open(d / "admit.lock", "w") as m:
                fcntl.flock(m, fcntl.LOCK_EX)
                ticket.touch()   # this waiter is alive and runs this code: its ticket is fresh
                if hasattr(_rules(), "brake_step"):
                    _rules().brake_step(d, _brake_since)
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
                q = [(f, e) for f, e in _entries(d, "queue") if f == ticket or _fresh(f, now)]
                first = bool(q) and q[0][0] == ticket
                rules = _rules()   # the rule as it stands on disk now: a waiter started under an older one follows it
                look = rules.one_look(d) if hasattr(rules, "one_look") else nullcontext()
                look.__enter__()
                ok, why = rules._fits(d, kind, pid=os.getpid()) if fixed is None else rules._fits(d, kind, fixed, pid=os.getpid())
                why = (rules.world_free(d, ticket, me, q)[1] if hasattr(rules, "world_free") else "") or why
                if world == "write" and not cycled and hasattr(rules, "cycles") and (cyc := rules.cycles(d, q, now)):
                    cycled = True
                    for c in cyc:
                        print(f"heavy: {c}", file=sys.stderr, flush=True)
                        try:
                            with open(Path.home() / ".argonia" / "state" / "agent-wake-pending", "a") as h:
                                h.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} job heavy_lock: {c}\n")
                        except OSError:
                            pass
                run_now = rules.may_run(d, ticket, kind, q, ok, now)
                if run_now and hasattr(rules, "cpu_turn"):
                    run_now, turn = rules.cpu_turn(d, me, q, time.time() - t0)
                    why = turn or why
                look.__exit__(None, None, None)
                if hasattr(rules, "twin") and (same := rules.twin(d, me)):
                    run_now, why = False, f"the same call runs already, pid {same['pid']}: this one starts when it has ended"
                if run_now:
                    if hasattr(rules, "worker_room") and not long_lived(kind):
                        os.environ["ARGONIA_WORKERS"] = str(rules.worker_room(d, asked == "0"))
                        _cap_pools()
                    est = (rules.admit_estimate(d, kind) if hasattr(rules, "admit_estimate") else estimate(d, kind)) \
                        if fixed is None else fixed
                    first = est is None
                    if first:   # its measuring run: charged its family's typical peak, grown by the sampler as it runs
                        est = rules.first_charge(d, kind) if hasattr(rules, "first_charge") else 0.5 * GB
                    run = d / "running" / name
                    run.write_text(json.dumps({**me, "est": est, "t0": time.time(),
                                               "since": time.strftime("%H:%M:%S"), **({"measuring": True} if first else {})}))
                    WAITED += time.time() - t0
                    note_wait(d, kind, time.time() - t0, waited_for)
                    if hasattr(rules, "cpu_class"):
                        rules.cpu_class(asked, kind)
                    print(f"heavy: admitted {kind} at {time.strftime('%H:%M:%S')} after {time.time() - t0:.0f} s waiting (admission {VERSION}, expects {(est or 0) / GB:.1f} GB)", file=sys.stderr, flush=True)
                    return run
            if not wait:
                raise BlockingIOError(why)
            if first and not ok and (prio == "0" or time.time() - t0 > PASS_HEAD_S.get(prio, 600.0)) \
                    and time.time() - release_asked(True) > 60:
                ask_release(kind, every=prio == "0")
            line = why if first else f"{why}; queue head {q[0][1]['kind']} pid {q[0][1]['pid']}"
            head, waited_for = _gist(line), line.split("; running:")[0][:200]
            if head != said:
                print(f"heavy: waiting: {line}", flush=True)
                said = head
            if hasattr(rules, "loud_wait") and time.time() - loud_at >= LOUD_S and (cry := rules.loud_wait(ticket.name, kind, why, time.time() - t0)):
                loud_at = time.time()
                print(cry, file=sys.stderr, flush=True)
            _look(d)
            time.sleep(rules.poll_s(q, ticket) if hasattr(rules, "poll_s") else 2.0)
    finally:
        ticket.unlink(missing_ok=True)


def _cap_pools() -> None:
    """The pools this very process opens from now on; what it starts reads ARGONIA_WORKERS for itself."""
    try:
        import argonia_worker_cap
        argonia_worker_cap.cap()
    except ImportError:
        pass


def note_wait(d: Path, kind: str, waited: float, why: str) -> None:
    """One row an admission: when, what, the seconds it waited and what for last. Past a megabyte the older half goes."""
    f = d / "waits.jsonl"
    try:
        if f.is_file() and f.stat().st_size > 2**20:
            rows = f.read_text().splitlines(keepends=True)
            tmp = f.with_name("waits.jsonl.tmp")
            tmp.write_text("".join(rows[len(rows) // 2:]))
            tmp.replace(f)
        with open(f, "a") as h:
            h.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": kind,
                                "wait_s": round(waited, 1), **({"why": why} if why else {})}) + "\n")
    except OSError:
        pass


RUNS_KEPT = 2**21    # bytes of runs.jsonl: past it the older half goes


def _files_mark() -> str:
    """The files a job had, in a few letters: the commit its folder stands on and what is changed there since; '' outside a
    repository or where git does not answer in two seconds. It takes no lock: cut off, it would leave the folder's index
    locked and its agent unable to commit."""
    import subprocess
    try:
        r = subprocess.run(["bash", "-c", "export GIT_OPTIONAL_LOCKS=0; git rev-parse HEAD && git -c diff.autoRefreshIndex=false diff HEAD --no-ext-diff | sha1sum && git status --porcelain"],
                           capture_output=True, timeout=2, start_new_session=True)
    except (OSError, subprocess.SubprocessError):
        return ""
    import hashlib
    return hashlib.sha1(r.stdout).hexdigest()[:10] if r.returncode == 0 else ""


def note_run(d: Path, kind: str, cpu_s: float, run_s: float, waited: float, peak: float, files: str = "") -> None:
    """One row a run, when it ends: what the tick's speed reading (tooling/speed.py) adds up by pattern."""
    f = d / "runs.jsonl"
    try:
        if f.is_file() and f.stat().st_size > RUNS_KEPT:
            rows = f.read_text().splitlines(keepends=True)
            tmp = f.with_name(f"runs.jsonl.{os.getpid()}")
            tmp.write_text("".join(rows[len(rows) // 2:]))
            tmp.replace(f)
        with open(f, "a") as h:
            h.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": kind, "cwd": os.getcwd(),
                                "cpu_s": round(cpu_s, 1), "run_s": round(run_s, 1), "wait_s": round(waited, 1),
                                "peak_gb": round(peak / GB, 2), **({"files": files} if files else {})}) + "\n")
    except OSError:
        pass


def _gist(line: str) -> str:
    """What a waiting line says of the jobs it waits for: it is said again when they change, never for a figure that moved."""
    return re.sub(r"[\d.,]+", "", line.split("; running:")[-1])


def fits_now(kind: str) -> tuple[bool, str]:
    """Whether the kind would be admitted by memory now (nothing taken)."""
    return _rules()._fits(lock_dir(), kind)


def record(d: Path, kind: str, peak: float, cores: float | None = None, to_peak: float | None = None,
           run_s: float | None = None, again: bool = False) -> None:
    """A run's measures joined to its kind's; `again`: the last run's peak, higher now."""
    if not _opened(kind, peak / GB):
        return
    with open(d / "admit.lock", "w") as m:
        fcntl.flock(m, fcntl.LOCK_EX)
        e = _read(d / "estimates.json") or {}
        e.pop("_code", None)
        e.pop("_max", None)   # the largest ever seen is no longer kept: a lighter program's runs replace a heavier's
        if again and e.get(kind):
            e[kind][-1] = max(e[kind][-1], round(peak / GB, 2))
            tmp = d / "estimates.json.tmp"
            tmp.write_text(json.dumps(e, sort_keys=True) + "\n")
            tmp.replace(d / "estimates.json")
            return
        old = e.get(kind) or []
        ver = e.setdefault("_ver", {})
        vs = ver.get(kind) or []
        vs = [1] * (len(old) - len(vs)) + vs
        e[kind] = old[-4:] + [round(peak / GB, 2)]
        ver[kind] = vs[-4:] + [memory_version()]
        n = e.setdefault("_n", {})
        n[kind] = int(n.get(kind, 0)) + 1      # runs ever recorded: how often a kind runs, for the memory reading
        e.setdefault("_at", {})[kind] = round(time.time())
        if run_s is not None:     # a run's seconds: how long what is running may yet take (the drain)
            t = e.setdefault("_dur", {})
            t[kind] = (t.get(kind) or [])[-4:] + [round(run_s, 1)]
        if to_peak is not None:   # seconds into the run its peak came: past it, a run of this kind is owed nothing
            t = e.setdefault("_tpk", {})
            t[kind] = (t.get(kind) or [])[-4:] + [round(to_peak, 1)]
        if cores is not None:
            c = e.setdefault("_cpu", {})
            c[kind] = (c.get(kind) or [])[-4:] + [round(max(cores, 0.05), 2)]
        tmp = d / "estimates.json.tmp"
        tmp.write_text(json.dumps(e, sort_keys=True) + "\n")   # no indent: it takes Python's slow writer, 1.2 s at load 20
        tmp.replace(d / "estimates.json")


def cured(d: Path, kind: str, keep: int = 1) -> list[float]:
    """A kind whose memory was cut in its tool: only its last `keep` runs, those of the lighter program, still speak for it.
    `pages.py owed` was charged 3.5 GB and queued 20 minutes on three runs of before its cure, its run since at 0.75 (2026-12-25)."""
    with open(d / "admit.lock", "w") as m:
        fcntl.flock(m, fcntl.LOCK_EX)
        e = _read(d / "estimates.json") or {}
        if not e.get(kind) or keep < 1:
            raise SystemExit(f"heavy: no run of {kind!r} is recorded (heavy --estimates <words>)")
        e[kind] = e[kind][-keep:]
        for part in ("_ver", "_dur", "_tpk", "_cpu"):
            if (e.get(part) or {}).get(kind):
                e[part][kind] = e[part][kind][-keep:]
        tmp = d / "estimates.json.tmp"
        tmp.write_text(json.dumps(e, sort_keys=True) + "\n")
        tmp.replace(d / "estimates.json")
        return e[kind]


GRANT = "ARGONIA_WORLD_GRANT"   # set for the children of a job holding the world: their parent's grant covers them
CHILDREN = "ARGONIA_HEAVY_CHILDREN"   # set by `run --children` for its own admission: a holder of many steps



def _amend(change) -> dict | None:
    """The running entry of this process, changed by `change(entry)` -> the fields to set, or None for none. The entry of
    whichever copy of this module admitted the job (a worktree's import runs the main tree's)."""
    held = getattr(sys.modules.get(heavy_lock.__module__), "_held", None) or _held
    try:
        e = json.loads(held.read_text()) if held is not None else None
    except (OSError, ValueError):
        return None
    new = change(e) if e is not None else None
    if new is None:
        return None
    e.update(new)
    tmp = held.parent.parent / f"tmp-{held.name}"
    tmp.write_text(json.dumps(e))
    tmp.replace(held)
    return e


def relabel(kind: str) -> None:
    """A running job that learns what it works on (a look daemon opening a place) takes that kind: its charge becomes
    the larger of what it holds now and that kind's measured peak, and its peak is recorded under it when it ends."""
    def change(e):
        if e.get("kind") == kind:
            return None
        est = estimate(lock_dir(), kind)
        return dict(kind=kind, est=max(tree_rss(os.getpid()), est if est else e.get("est", 0.0)))
    _amend(change)


DRAW = "look draw"   # what a look daemon's draws are measured as


def tree_cpu(pid: int) -> float:
    """The processor seconds a process and everything it started have had."""
    total = 0.0
    for p in _descendants(pid) | {pid}:
        try:
            with open(f"/proc/{p}/stat") as f:
                total += sum(int(x) for x in f.read().rsplit(")", 1)[1].split()[11:13])
        except (OSError, IndexError, ValueError):
            pass
    return total / os.sysconf("SC_CLK_TCK")


@contextmanager
def drawing():
    """A look daemon's draw: its entry is charged the cores a draw was measured to keep busy (its browser draws in
    software) until it ends, so that the next job waits for them; the draw's own measure joins the record."""
    _amend(lambda e: {"draws": True})
    t0, c0 = time.time(), tree_cpu(os.getpid())
    try:
        yield
    finally:
        _amend(lambda e: {"draws": False, "last": time.time()})
        if (took := time.time() - t0) > 2.0:   # a shorter one says little
            record(lock_dir(), DRAW, tree_rss(os.getpid()), max(tree_cpu(os.getpid()) - c0, 0.0) / took)


def settle() -> None:
    """A long-lived job whose work is loaded (a look daemon after a call: its scene open) is charged from now on what
    it holds and the margin, never its load-time estimate (charge); and when that call was is told with it."""
    def change(e):
        now = tree_rss(os.getpid())
        if e.get("settled") and e.get("recent", 0) >= now:
            return dict(last=time.time())
        return dict(settled=True, last=time.time(), recent=max(now, e.get("recent", 0.0) if e.get("settled") else now))
    _amend(change)


@contextmanager
def heavy_lock(kind: str = "place build", expect_gb: float | None = None, wait: bool = True, world: str | None = None,
               fixed_gb: float | None = None, declared_gb: float | None = None, call: str = "", stray: bool = False):
    """Admitted for memory and the world together. `world`: what the job does to the world (none, read, write; by default
    by its kind, world_mode); `fixed_gb`: the peak it declares instead of its kind's measure (never recorded); `call`: the
    script and arguments it runs (call_of), never run twice at once; `stray`: a script the scratch guard brings in whole:
    a job of its own that it admits by itself takes the entry's place."""
    for k, v in DOTNET_GC.items():   # the .NET tools it starts (an extract, a place build step)
        os.environ.setdefault(k, v)
    global _depth, _held
    if os.environ.get("ARGONIA_PLACES_NO_LOCK") == "1" or os.environ.get("ARGONIA_HEAVY_HELD") == "1":
        yield      # a job started inside an admitted job is that job: it never queues behind its own parent
        return
    mode = world or world_mode({"kind": kind})
    if os.environ.get(GRANT) in ("read", "write"):
        mode = "none"     # inside a job that holds the world: its grant covers this one
        if _depth == 0 and os.environ.get(GRANT) == "read":
            give_way(lock_dir())   # a step boundary: a writer that waits runs first
    with _mutex:
        peak, stop = [0.0], threading.Event()
        granted = False
        if _depth == 0:
            t_ask = time.time()
            _held = acquire(kind, wait, mode, None if fixed_gb is None else fixed_gb * GB,
                            None if declared_gb is None else declared_gb * GB, call, stray)
            waited_s = time.time() - t_ask
            if mode in ("read", "write"):
                os.environ[GRANT] = mode
                granted = True
            t_run = time.time()
            import resource
            _ru0 = [resource.getrusage(w) for w in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]

            grown, tpeak, held_peak = [0.0], [0.0], [0.0]

            def sample():
                window, last_w = [], 0.0
                while not stop.wait(2.0):
                    now_rss = own_held(os.getpid())
                    _look(lock_dir())
                    if now_rss > peak[0]:
                        tpeak[0] = time.time() - t_run
                    peak[0] = max(peak[0], now_rss)
                    window = [(t, r) for t, r in window if time.time() - t < 600] + [(time.time(), now_rss)]
                    if not long_lived(kind) and _held is not None and peak[0] > held_peak[0] * 1.05 + 0.02 * GB:
                        held_peak[0] = peak[0]
                        try:   # the peak it reached so far: what it is owed is its charge less this (owed)
                            e = json.loads(_held.read_text())
                            e["held_peak"], e["peak_at"] = peak[0], time.time()
                            tmp = _held.parent.parent / f"tmp-{_held.name}"
                            tmp.write_text(json.dumps(e)); tmp.replace(_held)
                        except (OSError, ValueError):
                            pass
                    if not long_lived(kind) and _held is not None and now_rss * MARGIN > grown[0]:
                        try:   # a job holding more than it was charged is charged what it holds and the margin
                            e = json.loads(_held.read_text())
                            if now_rss * MARGIN > float(e.get("est") or 0.0):
                                e["est"] = grown[0] = now_rss * MARGIN
                                tmp = _held.parent.parent / f"tmp-{_held.name}"
                                tmp.write_text(json.dumps(e)); tmp.replace(_held)
                            else:
                                grown[0] = float(e.get("est") or 0.0)
                        except (OSError, ValueError):
                            pass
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
        completed = False
        try:
            yield
            completed = True
        finally:
            _depth -= 1
            if granted:
                os.environ.pop(GRANT, None)
            if _depth == 0:
                stop.set()
                peak[0] = max(peak[0], own_held(os.getpid()))
                charged = wants = 0.0
                try:   # the kind it ends as (relabel): a daemon's peak is its place's
                    ent = json.loads(_held.read_text())
                    kind, charged = ent.get("kind", kind), float(ent.get("est") or 0.0)
                    wants = wanted(lock_dir(), os.getpid(), ent.get("t0"))
                except (OSError, ValueError):
                    pass
                if os.environ.get("ARGONIA_HEAVY_STEPLOG"):   # a run's steps: waiting, work, peak and charge apart
                    try:
                        with open(os.environ["ARGONIA_HEAVY_STEPLOG"], "a") as h:
                            h.write(json.dumps({"kind": kind, "wait_s": round(waited_s), "run_s": round(time.time() - t_run),
                                                "peak_gb": round(peak[0] / GB, 2), "charge_gb": round(charged / GB, 2)}) + "\n")
                    except OSError:
                        pass
                leaving(lock_dir(), os.getpid(), said=True)
                _held.unlink(missing_ok=True)
                _held = None
                print(f"heavy: done {kind} at {time.strftime('%H:%M:%S')} in {time.time() - t_run:.0f} s, peak "
                      f"{peak[0] / GB:.1f} GB", file=sys.stderr, flush=True)   # each heavy step's seconds in the log
                # a run that ended well is measured, however small (a run of no measure is charged all the free memory:
                # `places rulings`, a fraction of a second, was charged 7.8 to 8.6 GB each time); one that failed
                # at once measures nothing
                if fixed_gb is None and (peak[0] > 0.2 * GB or completed):
                    import resource
                    _ru1 = [resource.getrusage(w) for w in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
                    cpu_s = sum((b.ru_utime + b.ru_stime) - (a.ru_utime + a.ru_stime) for a, b in zip(_ru0, _ru1))
                    record(lock_dir(), kind, max(peak[0], 0.05 * GB), max(cpu_s / max(time.time() - t_run, 1.0), wants), tpeak[0],
                           time.time() - t_run)
                    took = time.time() - t_run
                    note_run(lock_dir(), kind, cpu_s, took, waited_s, peak[0],
                             _files_mark() if took > 60 and not kind.startswith(("look", "script")) else "")



def flags_of(argv) -> list[str]:
    """The switches a command was given (`--all`, `--no-build`), sorted: they are part of its kind, as a run with
    `--all` is not the run without it (2026-12-15: `interiors helstrom check --all` peaked at 4.8 GB charged 0.76, the
    plain check's measure)."""
    return sorted({str(x).split("=")[0] for x in argv if str(x).startswith("--") and str(x) != "--only"})


FRONTS = {"env": ("-u", "-C", "-S"), "nice": ("-n",), "ionice": ("-c", "-n"), "time": ("-f", "-o"), "timeout": ("-k", "-s"),
          "stdbuf": ("-i", "-o", "-e")}   # a command that only runs another -> its switches that take a value


def _bare(argv: list[str]) -> list[str]:
    """A command without what only fronts it (`env X=1`, `X=1`, `nice -n 10`, `time -f %e`, `timeout 600`): one command
    is one kind however it is fronted, so its next run finds its measure. Inline code that runs a file is that file."""
    while argv:
        front = argv[0].rsplit("/", 1)[-1]
        if re.match(r"[A-Za-z_]\w*=", argv[0]):
            argv = argv[1:]
        elif front in FRONTS and len(argv) > 1:
            argv = argv[1:]
            while argv and argv[0].startswith("-"):
                argv = argv[2 if argv[0] in FRONTS[front] else 1:]
            argv = argv[1:] if front == "timeout" else argv
        else:
            break
    if len(argv) > 2 and argv[1] == "-c" and (m := re.search(r"open\(['\"]([^'\"]+\.py)['\"]\)", argv[2])):
        argv = [argv[0], m.group(1), *argv[3:]]
    return argv


ANSWERS = ("--out",)   # a switch whose value is only where the answer is written


def command_kind(argv) -> str:
    """The kind of any command run through `heavy`: its words, an interpreter dropped, a path by its last part, a
    lane's scratch script as `script <lane> <name>` (its first run waits for the largest
    peak of that lane's scripts, else of every script), never the file its answer goes to nor a commit (`placing bare
    farm-m6-m64 --out a.json` was a new, unmeasured kind for each file name and waited 50 minutes for 0.4 GB), at most six words: each family of command keeps its own measured peak."""
    out = []
    scratch = str(Path.home() / ".argonia" / "scratch") + "/"
    argv = _bare(list(map(str, argv)))
    for before, x in zip(["", *argv], argv):
        base = x.rsplit("/", 1)[-1]
        if before in ANSWERS and not x.startswith("-") or re.fullmatch(r"[0-9a-f]{40}", x):
            continue          # where its answer goes and which commit it reads from are no part of its kind
        if not out and (base.startswith("python") or base in ("env", "nice", "ionice", "bash", "sh")):
            continue
        if x == "-m" or (x.startswith("-") and not x.startswith("--")):
            continue
        if x.startswith(scratch):
            out += ["script", x[len(scratch):].split("/")[0], base]   # its family: the lane's scripts, then all scripts
        elif "/" in x and "=" not in x:
            out.append(base)
        else:
            out.append(x.split("=")[0] if x.startswith("--") else " ".join(x.split())[:80])   # inline code: its first words
        if len(out) >= 6 or out[-3:] == ["tools.places", "search", "query"]:   # what is asked of the index is no kind
            break
    return alone_word(" ".join(out) or "stdin")       # code read from its input: no two runs of it are one kind of work


ALONE_VERBS = ("build", "refresh", "check")


def alone_word(kind: str) -> str:
    """A place build, refresh or check run in a lane's worktree writes and reads its places alone (build.alone_here):
    its own kind, never charged the merged plugin's runs (2026-12-19: South Watch's refresh charged 5.0 GB from merged
    runs; alone its build holds 1.29, its check 1.45)."""
    w = kind.split()
    if len(w) >= 2 and w[0] in ("places", "tools.places") and w[1] in ALONE_VERBS and "alone" not in w \
            and "--whole-plugin" not in w and os.environ.get("ARGONIA_PLACES_WHOLE") != "1" \
            and (os.environ.get("ARGONIA_PLACES_ALONE") == "1" or "/.claude/worktrees/" in os.getcwd() + "/"):
        return kind + " alone"
    return kind




def heavy_main(verb: str, world: str | None = None):
    """A heavy `python -m tools.places <verb>` entry point runs inside the admission whoever calls it (its command line,
    or another tool calling its main in process): its kind is the verb and the places it names, so each place keeps
    its own measured peak (Helstrom's draft is not a camp's); a kind with no runs of its own is measured by its first
    run, alone: a charge is only ever a measured peak of the kind. `world` is what the verb does to the world when that
    is not a place build's read: "none" for a verb that reads only the place's rooms (interiors), so a world rebuild
    never holds it back."""
    def deco(f):
        def main(argv=None, *a, **k):
            av = [str(x) for x in (sys.argv[1:] if argv is None else argv)]
            if {"-h", "--help"} & set(av):      # its words on itself: no work to admit
                return f(argv, *a, **k)
            vals = {i + 1 for i, x in enumerate(av) if x in ("--only", "--out", "--places-dir")}   # a switch's value
            args = [x for i, x in enumerate(av) if i not in vals and not x.startswith("-") and "/" not in x]
            args = args[:2]
            if "--only" in av and av.index("--only") + 1 < len(av):   # a subset is its own kind, after the place
                args.append("only=" + ",".join(sorted(av[av.index("--only") + 1].split(","))))
            kind = alone_word(" ".join(["places", verb, *args, *flags_of(av)]))
            with heavy_lock(kind, world=world):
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
    r.add_argument("--declare", type=float, help="the peak it expects, used only until its kind is measured")
    r.add_argument("--children", action="store_true",
                   help="its children queue for memory themselves, covered by its world grant (a parent that only "
                        "holds the world: the shared test's pass); else they are the command and never queue")
    r.add_argument("command", nargs=argparse.REMAINDER)
    fi = sub.add_parser("first", help="the lanes whose jobs go first; add or drop one")
    fi.add_argument("what", nargs="?", choices=("add", "drop"))
    fi.add_argument("match", nargs="?", help="a piece of its worktree's or scratch folder's name")
    fi.add_argument("--why")
    fi.add_argument("--at", type=int, help="its place in the order (0 goes first; the end by default)")
    fi.add_argument("--until", help="the UTC time it stops counting, 2026-12-23T20:30:00Z")
    sub.add_parser("status", help="running and waiting jobs, each with its charges and why it waits")
    sub.add_parser("estimates", help="each kind's measured peaks").add_argument("words", nargs="*")
    cu = sub.add_parser("cured", help="a kind whose tool holds less now: only its last runs speak for it")
    cu.add_argument("kind")
    cu.add_argument("--keep", type=int, default=1)
    ins = sub.add_parser("install", help="write this checkout's file (or --from FILE) over the machine's installed copy")
    ins.add_argument("--from", dest="src")
    b = sub.add_parser("bound", help="the kind's heap bound in hex bytes (its measured estimate and a quarter), or nothing")
    b.add_argument("--kind", required=True)
    a = ap.parse_args(argv)
    d = lock_dir()
    if a.cmd == "first":
        f = Path(os.environ.get("ARGONIA_FIRST_LANES") or Path.home() / ".argonia" / "state" / "first-lanes.json")
        rows = first_lanes()
        if a.what == "add":
            if not a.match or not a.why:
                raise SystemExit("heavy: first add <a piece of the lane's worktree or scratch name> --why <what waits on it>")
            rows = [x for x in rows if x["match"] != a.match] + []
            rows.insert(len(rows) if a.at is None else a.at, {"match": a.match, "why": a.why, **({"until": a.until} if a.until else {})})
        elif a.what == "drop":
            rows = [x for x in rows if x["match"] != a.match]
        if a.what:
            f.write_text(json.dumps(rows, indent=1) + "\n")
        for x in rows:
            print(f"first: {x['match']} ({x.get('why')})")
        return 0
    if a.cmd == "status":
        for x in first_lanes():
            print(f"first: {x['match']} ({x.get('why')})")
        print(f"admission {VERSION} ({__file__}); available {mem_available() / GB:.1f} GB, reserve {RESERVE / GB:.1f} GB")
        for _, e in _entries(d, "running") if (d / "running").is_dir() else []:
            print(f"running: {e['kind']} pid {e['pid']} in {e['cwd']}: charged {charge(e) / GB:.1f} GB, holds "
                  f"{tree_rss(e['pid']) / GB:.1f} GB, {tree_swap(e['pid']) / GB:.1f} GB in swap")
        q = in_order(_entries(d, "queue")) if (d / "queue").is_dir() else []
        now = time.time()
        for f, e in q:
            ok, why = _fits_entry(d, e)
            waited = now - int(f.name.split("-")[1]) / 1e9
            wok, wwhy = world_free(d, f, e, q)
            tok, twhy = cpu_turn(d, e, q, waited)
            same = twin(d, e)
            state = f"the same call runs already, pid {same['pid']}" if same else twhy if not tok else "runs at its next poll" if may_run(d, f, e["kind"], q, ok, now) else (
                why if not ok else wwhy if not wok else f"fits, but waits its turn behind {q[0][1]['kind']} pid {q[0][1]['pid']}")
            print(f"queue: {e['kind']} pid {e['pid']} (class {f.name[0]}{', delivers' if delivers(e) else ''}, waited {waited:.0f} s): {state.split('; running:')[0]}")
        for line in [stalled(d)] + cycles(d, q, now):
            if line:
                print(line)
        held, who = cpu_charged(d)
        print(f"processors: {held:.1f} of {os.cpu_count()} cores charged ({'; '.join(who) or 'nothing running'})")
        return 0
    if a.cmd == "estimates":
        raw = estimates(d)
        for k in sorted(k for k in raw if not k.startswith("_") and all(w in k for w in a.words)):
            print(f"estimate {k}: {max(runs_of(raw, k), default=0):.1f} GB (measured runs {raw[k]})")
        return 0
    if a.cmd == "cured":
        print(f"{a.kind}: charged from {cured(d, a.kind, a.keep)} GB alone")
        return 0
    if a.cmd == "install":
        changed = install(Path(a.src) if a.src else None)
        print(f"heavy lock: {'installed' if changed else 'already installed'} at {installed()}")
        return 0
    if a.cmd == "bound":
        print(heap_bound(d, a.kind))
        return 0
    cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
    if not cmd or cmd[0].startswith("-") or not (shutil.which(cmd[0]) or Path(cmd[0]).is_file()):
        print(f"heavy: no such command: {' '.join(cmd) or '(none given)'}. `heavy status` (or `heavy --list`) shows what "
              "runs and waits; `heavy <command...>` runs one", file=sys.stderr)
        return 127
    if a.children:
        os.environ[CHILDREN] = "1"
    kind = command_kind(cmd) if a.kind == "heavy" else a.kind
    with heavy_lock(kind, world=a.world, fixed_gb=a.gb, declared_gb=a.declare, call=call_of(cmd, os.getcwd())):
        os.environ.pop(CHILDREN, None)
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
