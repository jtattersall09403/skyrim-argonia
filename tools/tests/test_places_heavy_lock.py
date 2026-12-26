"""Heavy jobs are admitted by measured memory: one starts when its kind's expected peak fits in the memory free now,
else waits in arrival order (a priority job first) saying what it waits for; an unmeasured kind runs alone; each run's
peak becomes the kind's estimate; the lock is re-entrant within a process."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CODE = ("import sys,time\nfrom tools.places.heavy_lock import heavy_lock\n"
        "with heavy_lock(sys.argv[2]):\n    print('got',sys.argv[2],time.time(),flush=True)\n    time.sleep(float(sys.argv[1]))\n")



"""Heavy jobs are admitted by measured memory: one starts when its kind's expected peak fits in the memory free now,
else waits in arrival order (a priority job first) saying what it waits for; an unmeasured kind runs alone; each run's
peak becomes the kind's estimate; the lock is re-entrant within a process."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ("import sys,time\nfrom tools.places.heavy_lock import heavy_lock\n"
        "with heavy_lock(sys.argv[2]):\n    print('got',sys.argv[2],time.time(),flush=True)\n    time.sleep(float(sys.argv[1]))\n")


@pytest.fixture(autouse=True)
def _nothing_in_swap(monkeypatch):
    """The jobs of these states stand under made-up pids: none has anything of this machine's in swap."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "tree_swap", lambda pid: 0.0)


def _env(lock, mem, prio=False):
    env = {**os.environ, "ARGONIA_PLACES_LOCK_FILE": str(lock), "ARGONIA_HEAVY_MEM_GB": str(mem),
           "ARGONIA_HEAVY_RESERVE_GB": "1", "ARGONIA_HEAVY_PRIORITY": "1" if prio else "0",
           "ARGONIA_HEAVY_TEST": "1"}   # this checkout's rule under test, never the main tree's copy
    env.pop("ARGONIA_PLACES_NO_LOCK", None)
    return env


def _run(lock, secs, kind, mem, prio=False):
    return subprocess.Popen([sys.executable, "-c", CODE, str(secs), kind], cwd=ROOT, env=_env(lock, mem, prio),
                            stdout=subprocess.PIPE, text=True)


def _got(out):
    return float(next(x for x in out.splitlines() if x.startswith("got")).split()[-1])




def test_an_unmeasured_kind_is_admitted_at_a_default_never_alone(tmp_path):
    lock = tmp_path / "locks" / "y.lock"
    a = _run(lock, 1.5, "small kind", 100)
    assert a.stdout.readline().startswith("got")
    out = _run(lock, 0, "other kind", 100).communicate(timeout=120)[0]   # 100 GB "free": both fit side by side
    assert "runs alone" not in out and "has no measured run yet" not in out
    assert _got(out) >= time.time() - 30
    a.communicate(timeout=120)
    from tools.places import heavy_lock as HL
    HL.record(lock.parent / "y.pool", "small kind", 3 * HL.GB)
    assert HL.estimate(lock.parent / "y.pool", "small kind") == 3 * HL.GB


def test_a_job_started_inside_an_admitted_job_never_queues_behind_it(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "h.lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    monkeypatch.setenv("ARGONIA_HEAVY_HELD", "1")
    from tools.places import heavy_lock as HL
    with HL.heavy_lock("inner"):
        assert not list((HL.lock_dir() / "queue").glob("*")) if (HL.lock_dir() / "queue").is_dir() else True


def test_reentrant(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "r.lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock():
        with heavy_lock():
            pass


def test_a_job_larger_than_the_machine_can_ever_give_fails_at_once(tmp_path):
    lock = tmp_path / "locks" / "z.lock"
    d = lock.parent / "z.pool"
    d.mkdir(parents=True)
    (d / "estimates.json").write_text(json.dumps({"huge": [50.0]}))
    pr = subprocess.Popen([sys.executable, "-c", CODE, "0", "huge"], cwd=ROOT, env=_env(lock, 4),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out, err = pr.communicate(timeout=120)
    # more than this machine can ever give: it fails at once with that sentence, never queues
    assert not out.startswith("got huge") and "more than this machine can ever give it" in (out + (err or ""))


def test_a_stuck_job_ahead_never_holds_up_the_machine(tmp_path):
    lock = tmp_path / "locks" / "s.lock"
    d = lock.parent / "s.pool"
    (d / "queue").mkdir(parents=True)
    old = time.time_ns() - 60 * 10**9                       # a lane on older code, waiting for a minute, never admitted
    (d / "queue" / f"0-{old:020d}-{os.getpid()}").write_text(json.dumps({"kind": "big", "pid": os.getpid(), "cwd": "/"}))
    os.utime(d / "queue" / f"0-{old:020d}-{os.getpid()}", (old / 1e9, old / 1e9))   # never touched since: older code
    env = {**_env(lock, 100), "ARGONIA_HEAVY_STUCK_S": "1"}
    p = subprocess.Popen([sys.executable, "-c", CODE, "0", "small"], cwd=ROOT, env=env, stdout=subprocess.PIPE, text=True)
    assert p.communicate(timeout=120)[0].startswith("got small")


def test_a_charge_is_the_largest_peak_of_the_kind_by_the_running_program(tmp_path):
    """2026-12-07 23:12: Helstrom's draft was charged 0.8 GB (a median over camps' runs) while it held 2.5 GB."""
    from tools.places import heavy_lock as HL
    for gb in (3.7, 0.8, 0.9, 0.8, 0.9):
        HL.record(tmp_path, "places draft check helstrom", gb * HL.GB)
    assert abs(HL.estimate(tmp_path, "places draft check helstrom") / HL.GB - 3.7) < 0.01


def test_a_kind_whose_memory_was_cut_is_charged_from_its_last_runs_alone(tmp_path):
    from tools.places import heavy_lock as HL
    for gb in (3.4, 3.5, 3.5, 0.75):
        HL.record(tmp_path, "pages.py owed", gb * HL.GB)
    assert HL.admit_estimate(tmp_path, "pages.py owed") / HL.GB > 3
    assert HL.cured(tmp_path, "pages.py owed") == [0.75]
    assert abs(HL.admit_estimate(tmp_path, "pages.py owed") / HL.GB - 0.75) < 0.01


def test_every_heavy_entry_point_takes_the_lock():
    """A verb of tools.places that runs our dotnet tools or opens a scene goes through the admission, whoever calls
    it (23:12: the shared test's bundle extract, 5.1 GB, and a footing check ran outside it)."""
    import re
    root = ROOT / "tools/places"
    from tools.places import __main__ as M
    missing = []
    for f in sorted(root.glob("*.py")):
        src = f.read_text()
        code = re.sub(r"#[^\n]*", "", src)   # what the module runs, not what its comments say of other tools
        if "\ndef main(" not in src or not re.search(r"ArgoniaPlaces|Scene\(|dotnet", code):
            continue
        if "heavy_lock" not in src and f.stem not in M.HEAVY_VERBS:
            missing.append(f.stem)
    assert not missing, missing

def test_an_estimate_is_always_measured_never_a_hand_figure(tmp_path):
    """2026-12-07: peaks keyed to the builder's hash sent 173 of 336 admissions in at a guessed 5.5 GB (9,150 s of
    waiting) for steps that peak at 2.2 GB; a new builder keeps its kind's peaks."""
    from tools.places import heavy_lock as HL
    assert HL.estimate(tmp_path, "questform-read ArgoniaQuests") is None          # nothing measured on the machine
    HL.record(tmp_path, "questform-read ArgoniaScenes", 2.1 * HL.GB)
    HL.record(tmp_path, "seed-forms ArgoniaQuests", 4.6 * HL.GB)
    # a kind with no run of its own is never charged another kind's: it runs its first time as a measuring run
    assert HL.estimate(tmp_path, "questform-read ArgoniaQuests") is None
    assert HL.estimate(tmp_path, "placecheck ArgoniaQuests") is None
    HL.record(tmp_path, "questform-read ArgoniaQuests", 2.0 * HL.GB)
    assert abs(HL.estimate(tmp_path, "questform-read ArgoniaQuests") / HL.GB - 2.0) < 0.01   # never above its largest run


def test_a_kinds_heap_bound_is_its_measured_estimate_and_a_quarter_never_a_round_number(tmp_path):
    lock = tmp_path / "lock"
    env = {**_env(lock, 16), "ARGONIA_HEAVY_TEST": "1"}
    from tools.places import heavy_lock as hl
    out = lambda k: subprocess.run([sys.executable, "-m", "tools.places.heavy_lock", "bound", "--kind", k], cwd=ROOT, env=env,
                                   capture_output=True, text=True).stdout.strip()
    assert out("seed-forms Probe") == ""   # nothing measured: no bound (plugin.sh keeps its default)
    old = os.environ.get("ARGONIA_PLACES_LOCK_FILE")
    os.environ["ARGONIA_PLACES_LOCK_FILE"] = str(lock)
    try:
        d = hl.lock_dir(); d.mkdir(parents=True, exist_ok=True)
        hl.record(d, "seed-forms ArgoniaProvingGround", 2.0 * hl.GB)
    finally:
        os.environ.pop("ARGONIA_PLACES_LOCK_FILE") if old is None else os.environ.__setitem__("ARGONIA_PLACES_LOCK_FILE", old)
    assert out("seed-forms ArgoniaProvingGround") == hex(int(2.0 * hl.GB * hl.HEAP_HEADROOM))


def test_a_kinds_measured_floor_beats_its_peak_for_the_heap_bound(tmp_path):
    """A kind whose run was tried under smaller heaps has its floor (heap_floor.json) and a quarter: a peak reached under a
    bound would only ever grow the bound."""
    lock = tmp_path / "lock"
    floors = tmp_path / "heap_floor.json"
    floors.write_text(json.dumps({"seed-forms Floored": 2560}))
    env = {**_env(lock, 16), "ARGONIA_HEAVY_TEST": "1", "ARGONIA_HEAP_FLOORS": str(floors)}
    from tools.places import heavy_lock as hl
    out = lambda k: subprocess.run([sys.executable, "-m", "tools.places.heavy_lock", "bound", "--kind", k], cwd=ROOT, env=env,
                                   capture_output=True, text=True).stdout.strip()
    assert out("seed-forms Floored") == hex(int(2560 * 1024 * 1024 * hl.HEAP_HEADROOM))
    assert out("seed-forms Other") == ""
    real = json.loads((ROOT / "tools/ArgoniaPlugin/heap_floor.json").read_text())
    assert real and all(isinstance(v, int) and v >= 1024 for v in real.values())




def _q(d, prio, age_s, kind, pid):
    import time as _t
    f = d / "queue" / f"{prio}-{int((_t.time() - age_s) * 1e9):020d}-{pid}"
    f.write_text(json.dumps({"kind": kind, "pid": pid, "cwd": "/x"}))
    return f




def test_admission_is_memory_alone_swap_traffic_never_holds_work(tmp_path, monkeypatch):
    """2026-12-07 22:52: seven jobs waited 15 to 29 minutes with 10.2 GB available because three refreshes read
    their own pages back from swap; a swap-in rate guard read that recovery as pressure. Admission is available
    memory less what running jobs are still owed less the reserve, nothing else."""
    from tools.places import heavy_lock as HL
    d = tmp_path
    for s in ("queue", "running"):
        (d / s).mkdir()
    (d / "estimates.json").write_text(json.dumps({"build_db": [1.0], "place build": [2.0]}))
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 1.0 * HL.GB if pid == 7 else 0.0)
    monkeypatch.setattr(HL, "mem_available", lambda: 4.0 * HL.GB)
    monkeypatch.setattr(HL, "RESERVE", 1.0 * HL.GB)
    (d / "running" / "1-0-1").write_text(json.dumps({"kind": "place build", "pid": 1, "cwd": "/x", "est": 2.0 * HL.GB}))
    assert not hasattr(HL, "swap_in_rate")
    assert HL._fits(d, "build_db")[0]                      # 4.0 - 1.0 owed - 1.0 reserve = 2.0 free
    monkeypatch.setattr(HL, "mem_available", lambda: 2.5 * HL.GB)
    monkeypatch.setenv("ARGONIA_HEAVY_SWAP_GB", "0")        # no swap behind the owed growth: a small job waits too
    assert not HL._fits(d, "build_db")[0]                  # 0.5 free

def test_a_draft_runs_inside_the_lock():
    from tools.places import __main__ as M
    assert "draft" in M.HEAVY_VERBS
    assert "build" in M.HEAVY_VERBS   # a build plans a whole place in its own process (Gideon 1.8 GB, 2026-12-20)


def test_the_lowest_class_never_runs_while_what_the_play_machine_waits_on_waits_or_runs(tmp_path, monkeypatch):
    from tools.places import heavy_lock as HL
    d = tmp_path
    for s in ("queue", "running"):
        (d / s).mkdir()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    me = os.getpid()
    low = _q(d, "2", 5, "places draft", me + 2)
    assert HL.may_run(d, low, "places draft", HL._entries(d, "queue"), True, time.time())
    (d / "running" / "0-1-9").write_text(json.dumps({"kind": "seed-forms ArgoniaQuests", "pid": 9, "cwd": "/x", "est": 1}))
    assert not HL.may_run(d, low, "places draft", HL._entries(d, "queue"), True, time.time())


def test_a_waiter_follows_the_rule_as_it_stands_on_disk(tmp_path):
    """2026-12-07 20:31: waiters started under an older rule kept it for half an hour after it changed."""
    from tools.places import heavy_lock as HL
    m = HL._rules()
    assert hasattr(m, "_fits") and hasattr(m, "may_run") and HL._rules() is m   # reloaded only when the file changes


def test_each_place_and_step_is_charged_its_own_peak(tmp_path):
    """2026-12-08 00:09: one generic "place check" charged 8.9 GB (its largest ever) for every place, so everything
    ran one at a time; a place's own step is charged that place's own peak."""
    from tools.places import heavy_lock as HL
    from tools.places import build as B
    HL.record(tmp_path, "place build plan helstrom", 6.0 * HL.GB)
    HL.record(tmp_path, "place build plan outpost-m6-m66", 0.9 * HL.GB)
    HL.record(tmp_path, "place check helstrom", 8.9 * HL.GB)
    assert abs(HL.estimate(tmp_path, "place build plan outpost-m6-m66") / HL.GB - 0.9) < 0.01
    assert HL.estimate(tmp_path, "place build plan jal-veesa") is None   # unmeasured: measured by its first run
    assert B.tool_kind(("plan", "helstrom", "--fast")) == "place build plan helstrom"
    assert B.tool_kind(("write", "out/places/shards/helstrom/plan.json")) == "place build write"


def test_a_job_that_must_not_wait_is_refused_at_once(tmp_path, monkeypatch):
    """A caller holding another lock (the world rebuild holding the world) asks once and is told at once."""
    import pytest
    from tools.places import heavy_lock as HL
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "h.lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    monkeypatch.setattr(HL, "mem_available", lambda: 4.0 * HL.GB)
    monkeypatch.setattr(HL, "_rules", lambda: HL)   # the rule read from disk is a fresh module: it would read the real memory
    (tmp_path / "h.pool" / "running").mkdir(parents=True)
    (tmp_path / "h.pool" / "running" / "1-0-1").write_text(json.dumps({"kind": "place build", "pid": os.getpid(), "cwd": ".", "est": 9 * HL.GB}))
    HL.record(tmp_path / "h.pool", "world rebuild", 3.0 * HL.GB)   # measured: a never-measured kind runs its first time
    t = time.time()
    with pytest.raises(BlockingIOError):
        HL.acquire("world rebuild", wait=False)
    assert time.time() - t < 5


# ---- one admission for memory and the world: tonight's five cycles (2026-12-07/08) cannot form -----------------------

def _pool(tmp_path, monkeypatch, mem_gb=16.0):
    from tools.places import heavy_lock as HL
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "h.lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    monkeypatch.setattr(HL, "mem_available", lambda: mem_gb * HL.GB)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    d = HL.lock_dir()
    for sub in ("queue", "running"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    return HL, d


def _running(d, name, kind, world, gb):
    from tools.places import heavy_lock as HL
    (d / "running" / name).write_text(json.dumps({"kind": kind, "pid": os.getpid(), "cwd": ".", "world": world, "est": gb * HL.GB}))


def _waiting(d, name, kind, world, gb=None):
    e = {"kind": kind, "pid": os.getpid(), "cwd": ".", "world": world}
    if gb is not None:
        from tools.places import heavy_lock as HL
        e["fixed"] = gb * HL.GB
    (d / "queue" / name).write_text(json.dumps(e))
    return d / "queue" / name, e


def _queue(HL, d):
    return HL._entries(d, "queue")


def test_cycle_1_a_writer_waits_for_running_readers_holding_nothing(tmp_path, monkeypatch):
    """20:58: the rebuild held the world and waited for place checks that waited on the world. Now the rebuild waits
    in the queue holding nothing, and the readers running finish."""
    HL, d = _pool(tmp_path, monkeypatch)
    _running(d, "1-0001-1", "places draft check helstrom", "read", 1.0)
    t, e = _waiting(d, "0-0002-2", "world rebuild", "write", 6.5)
    assert not HL.world_free(d, t, e, _queue(HL, d))[0]
    assert not HL.may_run(d, t, "world rebuild", _queue(HL, d), True, time.time())
    assert not list((d / "running").glob("0-0002-2"))          # it holds nothing while it waits


def test_cycle_2_a_reader_after_an_older_writer_waits_and_holds_nothing(tmp_path, monkeypatch):
    """21:51: a database build waited on the world the rebuild held. Now a reader queued behind an older writer that
    fits waits in the queue, holding no memory; once the writer runs alone, it follows."""
    HL, d = _pool(tmp_path, monkeypatch)
    w, we = _waiting(d, "1-0001-1", "world rebuild", "write", 6.5)
    r, re_ = _waiting(d, "1-0002-2", "build_db", "read")
    assert HL.world_free(d, w, we, _queue(HL, d))[0]                # nothing reads: the writer's world is free
    assert not HL.world_free(d, r, re_, _queue(HL, d))[0]           # the reader waits for the older writer
    (d / "queue" / "1-0001-1").unlink()
    _running(d, "1-0001-1", "world rebuild", "write", 6.5)
    assert not HL.world_free(d, r, re_, _queue(HL, d))[0]           # and while it writes


def test_cycle_3_the_rebuild_never_waits_for_its_turn_while_it_holds_the_world():
    """23:29: the rebuild held the world and waited for the main tree. Its turn is taken before its admission."""
    from tools.newworld import rebuild as R
    R.WORLD_HELD[0] = True
    try:
        with __import__("pytest").raises(AssertionError):
            R.wait_turn(type("T", (), {"repo": Path(".")})(), poll=0.0)
    finally:
        R.WORLD_HELD[0] = False


def test_cycle_4_memory_and_the_world_are_granted_together(tmp_path, monkeypatch):
    """00:52: the rebuild held memory and waited for the world; readers held the world and waited for memory. Now a
    waiter is granted both at once or neither: a writer whose world is busy takes no memory, a reader whose memory
    does not fit takes no world."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=9.0)
    _running(d, "1-0001-1", "place check helstrom", "read", 0.5)
    w, we = _waiting(d, "0-0002-2", "world rebuild", "write", 6.5)
    assert HL._fits_entry(d, we)[0] and not HL._admissible(d, w, we, _queue(HL, d))
    big, be = _waiting(d, "0-0003-3", "place check jal-veesa", "read", 8.9)
    assert not HL._fits_entry(d, be)[0] and not HL._admissible(d, big, be, _queue(HL, d))
    assert sorted(p.name for p in (d / "running").iterdir()) == ["1-0001-1"]   # neither took anything


def test_cycle_5_a_parents_children_wait_for_memory_alone_and_no_writer_bars_them(tmp_path, monkeypatch):
    """01:50: the shared test held the world and its child waited for memory charged to jobs asleep on the world. Now
    the parent is admitted once for the world, its children declare none (its grant covers them) and wait for memory
    alone; every running job already holds what it needs, so none sleeps on the world."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=12.0)
    _running(d, "0-0001-1", "shared test", "read", 0.0)
    w, we = _waiting(d, "0-0002-2", "world rebuild", "write", 6.5)
    c, ce = _waiting(d, "0-0003-3", "place check helstrom", "none", 3.0)
    assert HL.world_free(d, c, ce, _queue(HL, d))[0]                 # an older writer waits, yet the child is not barred
    assert not HL.world_free(d, w, we, _queue(HL, d))[0]             # the writer waits for the parent, holding nothing
    monkeypatch.setenv(HL.GRANT, "read")
    with HL.heavy_lock("place check helstrom", fixed_gb=0.1):     # a child inside the grant declares no world
        mine = [json.loads(p.read_text()) for p in (d / "running").iterdir() if p.name.endswith(f"-{os.getpid()}")]
        assert any(e.get("world") == "none" for e in mine)


def test_a_writer_short_of_memory_bars_no_reader(tmp_path, monkeypatch):
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=4.0)
    _running(d, "1-0001-1", "look daemon", "none", 1.0)
    _waiting(d, "0-0002-2", "world rebuild", "write", 6.5)
    r, re_ = _waiting(d, "1-0003-3", "place build", "read")
    assert HL.world_free(d, r, re_, _queue(HL, d))[0]


def test_cycle_6_a_readers_child_runs_past_a_writer_waiting_for_that_reader(tmp_path, monkeypatch):
    """02:49: the shared test read the world; a rebuild waited for it at the head of the queue, passed for more than
    two minutes, so memory was kept for it; the shared test's own extract waited behind the rebuild, and the reader could
    not finish. A head that waits for the world keeps no memory: the child runs as it fits."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=12.0)
    _running(d, "0-0001-1", "shared test", "read", 0.0)
    old = f"{time.time_ns() - int(1200e9):020d}"
    w, we = _waiting(d, f"0-{old}-2", "world rebuild", "write", 6.5)
    c, ce = _waiting(d, f"0-{time.time_ns():020d}-3", "places extract jal-veesa", "none", 6.0)
    q = _queue(HL, d)
    assert not HL.may_run(d, w, "world rebuild", q, True, time.time())     # it waits for the reader
    assert HL.may_run(d, c, "places extract jal-veesa", q, True, time.time())   # the reader's child goes past it


def test_cycle_7_a_waiter_started_under_one_admission_follows_the_one_installed_since(tmp_path):
    """03:10: a waiter kept the admission code it had loaded and waited by the old rule after a fix landed. Every
    process now runs the one installed copy, and a waiter re-reads it at each poll: a waiter started on version A (which
    admits nothing) is admitted once version B is installed."""
    lib = tmp_path / "lib"
    good = (ROOT / "tools/places/heavy_lock.py").read_text()
    bad = good.replace("def may_run(d: Path, ticket: Path, kind: str, q: list, fits: bool, now: float) -> bool:",
                       "def may_run(d: Path, ticket: Path, kind: str, q: list, fits: bool, now: float) -> bool:\n    return False\n\n\ndef _may_run_unused(d, ticket, kind, q, fits, now):")
    assert bad != good
    lib.mkdir()
    (lib / "heavy_lock.py").write_text(bad)                     # version A
    env = {**_env(tmp_path / "h.lock", 16), "ARGONIA_HEAVY_LIB": str(lib)}
    env.pop("ARGONIA_HEAVY_TEST")                                 # a real process: it runs the installed copy
    w = subprocess.Popen([sys.executable, "-c", CODE, "0.1", "place build"], cwd=ROOT, env=env, stdout=subprocess.PIPE, text=True)
    time.sleep(4)
    assert w.poll() is None                                       # A admits nothing: it waits
    tmp = lib / ".next"
    tmp.write_text(good)
    os.replace(tmp, lib / "heavy_lock.py")                        # version B installed
    out = w.communicate(timeout=30)[0]
    assert "got place build" in out

def test_runs_of_an_earlier_memory_program_never_count_and_a_place_takes_its_own_class(tmp_path, monkeypatch):
    """2026-12-08 03:50: Helstrom's draft was still charged 6.0 GB by two runs of the program before the cloud
    change; an unmeasured outpost was charged Helstrom's."""
    import tools.places
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(tools.places, "MEMORY_VERSION", 1, raising=False)
    HL.record(tmp_path, "places draft check helstrom", 6.0 * HL.GB)
    HL.record(tmp_path, "places draft check outpost-m6-m66", 0.9 * HL.GB)
    monkeypatch.setattr(tools.places, "MEMORY_VERSION", 2)
    assert abs(HL.estimate(tmp_path, "places draft check helstrom") / HL.GB - 6.0) < 0.01   # nothing newer yet
    HL.record(tmp_path, "places draft check helstrom", 3.0 * HL.GB)
    assert abs(HL.estimate(tmp_path, "places draft check helstrom") / HL.GB - 3.0) < 0.01   # the old 6.0 no longer counts
    assert HL.estimate(tmp_path, "places draft check outpost-m11-m63") is None  # never measured: its own first run
    assert HL.place_class("tribal-camp-m2-m68") == "tribal-camp" and HL.place_class("helstrom") == "helstrom"


def test_a_measurement_waiting_long_is_served_as_work(tmp_path):
    """2026-12-08: main_check's draft warm (class 2) waited 2.8 hours behind class-1 work."""
    lock = tmp_path / "locks" / "a.lock"
    d = lock.parent / "a.pool"
    d.mkdir(parents=True)
    (d / "estimates.json").write_text(json.dumps({"big": [6.0], "small": [1.0]}))
    env = {**_env(lock, 7), "ARGONIA_HEAVY_PRIORITY": "2", "ARGONIA_HEAVY_AGE_S": "1"}
    holder = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\nimport time\n"
                               "with heavy_lock('big'):\n    time.sleep(15)"], cwd=ROOT, env=_env(lock, 7))
    time.sleep(1.5)
    low = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\n"
                            "with heavy_lock('small'):\n    pass"], cwd=ROOT, env=env)
    end = time.time() + 12      # until its ticket has aged, however slowly a loaded machine starts it
    names = ["2-"]
    while time.time() < end and (len(names) < 2 or any(n.startswith("2-") for n in names)):
        time.sleep(0.5)
        names = [p.name for p in (d / "queue").glob("*")] + [p.name for p in (d / "running").glob("*")]
    holder.wait(30); low.wait(30)
    assert low.returncode == 0 and not any(n.startswith("2-") for n in names), names


def test_a_look_daemon_is_charged_and_measured_as_the_place_it_opens(tmp_path, monkeypatch):
    """2026-12-08: every look daemon was charged 6.0 GB, the largest any daemon ever held, whatever its place."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "lock_dir", lambda: tmp_path)
    (tmp_path / "queue").mkdir(); (tmp_path / "running").mkdir()
    HL.record(tmp_path, "look daemon outpost-m6-m66", 1.1 * HL.GB)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.5 * HL.GB)
    run = tmp_path / "running" / "1-0-1"
    run.write_text(json.dumps({"kind": "look daemon", "pid": os.getpid(), "cwd": "/x", "est": 6.0 * HL.GB}))
    monkeypatch.setattr(HL, "_held", run)
    HL.relabel("look daemon outpost-m6-m66")
    e = json.loads(run.read_text())
    assert e["kind"] == "look daemon outpost-m6-m66" and abs(e["est"] / HL.GB - 1.1) < 0.01


def test_a_look_daemon_that_opened_no_page_measures_nothing(tmp_path):
    """2026-12-25: nenria's daemon, 1.9 GB, was charged from two runs of 0.05 that were asked to quit before a draw."""
    from tools.places import heavy_lock as HL
    kind = "look daemon nenria"
    for gb in (1.9, 0.05, 0.05):
        HL.record(tmp_path, kind, gb * HL.GB)
    assert HL.estimates(tmp_path)[kind] == [1.9]
    v = HL.memory_version()
    assert HL.runs_of({kind: [1.9, 0.05, 0.05], "_ver": {kind: [v] * 3}}, kind) == [1.9]    # those already on record
    assert HL.runs_of({kind: [0.05]}, kind) == []                                            # charged as never measured
    HL.record(tmp_path, "places rulings", 0.05 * HL.GB)
    assert HL.estimates(tmp_path)["places rulings"] == [0.05]


def test_the_status_of_05_30_clears(tmp_path, monkeypatch):
    """2026-12-08 05:30: only the shared test (charged 0.0) ran; the head, a place check of an outpost and a camp
    charged 9.1 GB (Helstrom's), waited forever with six fitting jobs behind it, while the waiters held the memory."""
    from tools.places import heavy_lock as HL
    for s in ("queue", "running"):
        (tmp_path / s).mkdir()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "mem_available", lambda: 9.7 * HL.GB)
    monkeypatch.setattr(HL, "RESERVE", 1.0 * HL.GB)
    monkeypatch.setattr(HL, "known_places", lambda: {"helstrom", "outpost-m13-m65", "tribal-camp-m2-m68"})
    HL.record(tmp_path, "place check helstrom", 9.1 * HL.GB)
    HL.record(tmp_path, "place check outpost-m13-m65", 0.9 * HL.GB)
    HL.record(tmp_path, "place check tribal-camp-m2-m68", 0.8 * HL.GB)
    # the charge of a check of two places is theirs, not Helstrom's
    assert HL.estimate(tmp_path, "place check outpost-m13-m65 tribal-camp-m2-m68") is None   # its own runs only
    (tmp_path / "running" / "0-1-9").write_text(json.dumps({"kind": "shared test", "pid": 9, "cwd": "/r", "est": 0.0}))
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    assert HL._fits(tmp_path, "place check helstrom")[0]          # nothing charged is running: the head runs
    (tmp_path / "running" / "1-2-8").write_text(json.dumps({"kind": "place build", "pid": 8, "cwd": "/r", "est": 3.0 * HL.GB}))
    assert not HL._fits(tmp_path, "place check helstrom")[0]      # 9.7 - 3.0 - 1.0 = 5.7 free
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 4.0 * HL.GB if pid == 77 else 0.0)
    assert HL._fits(tmp_path, "place check helstrom", pid=77)[0]   # it holds 4.0 already: 5.1 more fits


def test_an_unmeasured_small_place_is_never_charged_the_largest_towns_step(tmp_path, monkeypatch):
    """2026-12-08 05:40: a place check of an outpost and a camp was still charged 9.1 GB: the class fallback ran only
    for kinds of more than three words, and a camp with no camp measured took Helstrom's."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "known_places", lambda: {"helstrom", "jal-veesa", "outpost-m6-m66", "outpost-m13-m65",
                                                     "tribal-camp-m2-m68"})
    HL.record(tmp_path, "place check helstrom", 7.5 * HL.GB)
    HL.record(tmp_path, "place check jal-veesa", 1.7 * HL.GB)
    HL.record(tmp_path, "place check outpost-m6-m66", 1.2 * HL.GB)
    assert HL.estimate(tmp_path, "place check outpost-m13-m65") is None        # never another place's charge
    assert HL.estimate(tmp_path, "place check tribal-camp-m2-m68") is None
    assert abs(HL.estimate(tmp_path, "place check outpost-m6-m66") / HL.GB - 1.2) < 0.01


def test_a_look_daemon_never_passes_a_waiting_first_class_head(tmp_path, monkeypatch):
    """2026-12-08 07:14: a door lane's daemon passed the shared test's waiting Helstrom check, and started after the
    check's ask for memory, so it held its 4.3 GB charge while the check waited."""
    from tools.places import heavy_lock as HL
    for s in ("queue", "running"):
        (tmp_path / s).mkdir()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    _q(tmp_path, "0", 60, "place check helstrom jal-veesa", 11)
    daemon = _q(tmp_path, "1", 30, "look daemon", 12)
    monkeypatch.setattr(HL, "_admissible", lambda d, f, e, q: False)
    monkeypatch.setattr(HL, "world_free", lambda d, t, e, q: (True, ""))
    assert not HL.may_run(tmp_path, daemon, "look daemon", HL._entries(tmp_path, "queue"), True, time.time())


def test_a_loaded_look_daemon_is_charged_what_it_holds_relabelled_or_not(tmp_path, monkeypatch):
    """2026-12-08 08:49: the proving ground's daemon held 0.7 GB and was charged 5.3 (the plain kind's largest run),
    and a relabelled daemon ("look daemon helstrom") was never counted as long-lived; two daemons waited 27 minutes."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "lock_dir", lambda: tmp_path)
    run = tmp_path / "running" / "1-0-1"
    run.parent.mkdir()
    run.write_text(json.dumps({"kind": "look daemon proving-ground", "pid": os.getpid(), "cwd": "/x",
                               "est": 5.3 * HL.GB, "t0": time.time()}))
    monkeypatch.setattr(HL, "_held", run)
    assert HL.charge(json.loads(run.read_text())) == 5.3 * HL.GB   # loading: its estimate
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.7 * HL.GB)
    HL.settle()   # its first call answered: the scene is loaded
    e = json.loads(run.read_text())
    assert e["settled"] and abs(HL.charge(e) / HL.GB - 0.7 * HL.MARGIN) < 0.01
    assert HL.long_lived("look daemon helstrom") and HL.long_lived("look daemon") and not HL.long_lived("look daemonx")


def test_the_machine_copy_is_registered_so_its_jobs_find_their_own_entry():
    src = (ROOT / "tools/places/heavy_lock.py").read_text()
    assert "sys.modules[_spec.name] = _m" in src
    assert 'relabel = getattr(_m, "relabel", relabel)' in src and 'settle = getattr(_m, "settle", settle)' in src




def test_the_shared_test_queues_in_the_ordinary_class_and_first_when_the_update_waits_on_it():
    s = (ROOT / "tooling/ready_build.sh").read_text()
    assert 'unset ARGONIA_HEAVY_PRIORITY; cls=ordinary' in s and "READY_FINAL" in s
    assert "export ARGONIA_HEAVY_PRIORITY=${ARGONIA_HEAVY_PRIORITY:-1}" in (ROOT / "infra/gpu-box/places_deploy.sh").read_text()
    u = (ROOT / "tooling/update_play_machine.sh").read_text()
    assert 'READY_FINAL=1 READY_PIN=$tip "$repo/tooling/ready_build.sh"' in u and '[ "$ready" != "$tip" ]' in u


def test_a_step_lowered_by_a_new_memory_program_is_charged_from_its_new_runs(tmp_path, monkeypatch):
    """2026-12-08 09:49: an outpost's place check was still charged 9.1 GB from runs before its memory was cut."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "known_places", lambda: {"outpost-m6-m66", "outpost-m11-m63", "helstrom", "jal-veesa"})
    monkeypatch.setattr(HL, "memory_version", lambda: 3)
    (tmp_path / "estimates.json").write_text(json.dumps({
        "_ver": {"place check outpost-m6-m66": [2, 2], "place check outpost-m11-m63": [3], "place check helstrom": [2],
                 "place check jal-veesa": [2]},
        "place check outpost-m6-m66": [9.1, 8.9], "place check outpost-m11-m63": [1.2], "place check helstrom": [6.0],
        "place check jal-veesa": [2.0]}))
    # an outpost measured only by the old program: its own older runs, never its class's
    assert abs(HL.estimate(tmp_path, "place check outpost-m6-m66") / HL.GB - 9.1) < 0.01
    # a place with no new run of its class keeps its own older runs, never a smaller place's new one
    assert abs(HL.estimate(tmp_path, "place check helstrom") / HL.GB - 6.0) < 0.01


def test_tree_rss_walks_only_the_tree_and_counts_the_children():
    """2026-12-08: the sampler read every process's stat on the machine every two seconds (26 to 42 s of a check)."""
    import subprocess as sp
    from tools.places import heavy_lock as HL
    kid = sp.Popen(["cat"], stdin=sp.PIPE)
    try:
        own, kids = HL.proc_mem(os.getpid())[0], HL.proc_mem(kid.pid)[0]
        got = HL.tree_rss(os.getpid())
        assert got >= own + kids - 2 ** 20
    finally:
        kid.kill()


def test_the_installed_copy_knows_the_places_of_the_checkout_asking(tmp_path, monkeypatch):
    """2026-12-08: the machine's copy of the admission, installed outside any checkout, found no places, and an
    outpost's place check was charged the family's largest run, 9.1 GB."""
    import importlib.util
    lib = tmp_path / "lib" / "heavy_lock.py"
    lib.parent.mkdir()
    lib.write_text((ROOT / "tools/places/heavy_lock.py").read_text())
    spec = importlib.util.spec_from_file_location("hl_installed_copy", lib)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    import tools.places  # noqa: F401  the asking checkout's package
    assert "helstrom" in m.known_places()




def test_a_background_step_waits_as_work_after_its_bound(tmp_path):
    """2026-12-08: a background run of the shared test had not ended after 140 minutes (a step 1,678 s waiting)."""
    lock = tmp_path / "locks" / "a.lock"
    d = lock.parent / "a.pool"
    d.mkdir(parents=True)
    (d / "estimates.json").write_text(json.dumps({"big": [6.0], "small": [1.0]}))
    env = {**_env(lock, 7), "ARGONIA_HEAVY_PRIORITY": "3", "ARGONIA_HEAVY_BG_AGE_S": "1"}
    holder = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\nimport time\n"
                               "with heavy_lock('big'):\n    time.sleep(6)"], cwd=ROOT, env=_env(lock, 7))
    time.sleep(1.5)
    bg = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\n"
                           "with heavy_lock('small'):\n    pass"], cwd=ROOT, env=env)
    time.sleep(4)
    names = [p.name for p in (d / "queue").glob("*")] + [p.name for p in (d / "running").glob("*")]
    holder.wait(30); bg.wait(30)
    assert bg.returncode == 0 and not any(n.startswith("3-") for n in names), names





def test_a_ticket_gone_between_listing_and_reading_waits_for_nothing(tmp_path):
    """A waiter removes its own ticket outside the admission lock when it is admitted or ends: another waiter that
    listed it a moment before reads it as gone, never as a crash (a place check of the shared test died so, 2026-12-09)."""
    import time as _t
    from tools.places import heavy_lock as H
    t = tmp_path / "1-0001-42"
    t.write_text("{}")
    assert H._fresh(t, _t.time())
    t.unlink()
    assert not H._fresh(t, _t.time())


def test_a_holders_own_step_runs_past_a_writer_that_waits_for_that_holder(tmp_path, monkeypatch):
    """2026-12-10 11:09: the world patch (a writer) queued behind the shared test (a reader holding the world for its
    children); the test's own step (seed-forms ArgoniaScenes) then queued behind the writer: neither could go on, and
    every lane's check waited behind the writer, 25 minutes. A holder's step is the holder: it runs when it fits."""
    HL, d = _pool(tmp_path, monkeypatch)
    (d / "running" / "3-0001-100").write_text(json.dumps({"kind": "shared test", "pid": os.getpid(), "cwd": ".", "world": "read",
                                                          "est": 0.0, "holds_children": True}))
    w, we = _waiting(d, "1-0002-200", "world rebuild", "write", 2.0)
    (d / "queue" / "3-0003-300").write_text(json.dumps({"kind": "seed-forms ArgoniaScenes", "pid": os.getpid(), "cwd": ".",
                                                        "world": "none", "ancestors": [299, os.getpid(), 1]}))
    q = _queue(HL, d)
    child = d / "queue" / "3-0003-300"
    assert not HL.may_run(d, w, "world rebuild", q, True, time.time())          # the writer waits for the reader
    assert HL.may_run(d, child, "seed-forms ArgoniaScenes", q, True, time.time())   # the reader's step goes on
    assert not HL.may_run(d, child, "seed-forms ArgoniaScenes", q, False, time.time())   # memory still rules it
    # a lane's place check is not barred by the writer while the long holder reads: it would wait the whole pass
    lane, le = _waiting(d, "1-0004-400", "place check helstrom", "read")
    assert HL.world_free(d, lane, le, _queue(HL, d))[0]
    # once the holder has ended, the writer bars new readers and runs when the readers running end
    (d / "running" / "3-0001-100").unlink()
    assert not HL.world_free(d, lane, le, _queue(HL, d))[0]


def test_the_cycle_is_said_and_a_stalled_queue_is_seen(tmp_path, monkeypatch):
    HL, d = _pool(tmp_path, monkeypatch)
    (d / "running" / "3-0001-100").write_text(json.dumps({"kind": "shared test", "pid": os.getpid(), "cwd": ".", "world": "read",
                                                          "est": 0.0, "holds_children": True}))
    _waiting(d, "1-0002-200", "world rebuild", "write", 2.0)
    old = int((time.time() - 900) * 1e9)
    (d / "queue" / f"3-{old:020d}-300").write_text(json.dumps({"kind": "seed-forms ArgoniaScenes", "pid": os.getpid(),
                                                                "cwd": ".", "world": "none", "ancestors": [os.getpid()]}))
    got = HL.cycles(d, _queue(HL, d), time.time())
    assert got and f"waits for the world that shared test pid {os.getpid()} reads" in got[0]
    assert HL.stalled(d, load=2.0, cores=4).startswith("queue stalled")
    assert HL.stalled(d, load=6.0, cores=4) == ""          # the machine is busy: waiting is not stalling


def test_the_queue_of_1122_moves_with_the_shared_test_registered_by_the_old_format(tmp_path, monkeypatch):
    """2026-12-10 11:22: the shared test of 10:20 was registered before the holder flag existed; the patch run (a writer)
    waited for it and every lane's check waited "an older writer of the world waits and fits"."""
    HL, d = _pool(tmp_path, monkeypatch)
    me = os.getpid()
    (d / "running" / "3-01796898076819867804-1").write_text(json.dumps(
        {"kind": "shared test", "pid": me, "cwd": "/w/ready", "world": "read", "admission": "a82c3d60b555",
         "fixed": 0.0, "est": 0.0, "t0": time.time() - 4000}))
    (d / "running" / "1-01796901126689422655-2").write_text(json.dumps(
        {"kind": "places draft check helstrom", "pid": me, "cwd": "/w/h", "world": "read", "est": 5.5 * HL.GB}))
    w, we = _waiting(d, "1-01796902000000000000-3", "world rebuild", "write", 2.0)
    for n, kind in (("1-01796902084290244889-4", "places draft check outpost-m13-m65"),
                    ("1-01796902133690916834-5", "places draft check helstrom")):
        t, e = _waiting(d, n, kind, "read")
        q = _queue(HL, d)
        assert HL.world_free(d, t, e, q)[0], kind
    assert not HL.world_free(d, w, we, _queue(HL, d))[0]        # the writer still waits for the readers running


def test_a_short_run_that_ended_well_is_measured(tmp_path, monkeypatch):
    """`places rulings` runs a fraction of a second and was never recorded, so every run was charged all free memory."""
    from tools.places import heavy_lock as HL
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "h.lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    monkeypatch.delenv("ARGONIA_HEAVY_HELD", raising=False)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    with HL.heavy_lock("places rulings tiny"):
        pass
    assert HL.estimate(HL.lock_dir(), "places rulings tiny") is not None


def test_the_pass_gives_way_to_a_waiting_writer_at_a_step_boundary(tmp_path, monkeypatch):
    """2026-12-10: a patch run of the world waited behind a pass of the shared test that had run 254 minutes. At its
    next step the pass gives way: the writer runs, the step waits, the pass is asked to judge again."""
    HL, d = _pool(tmp_path, monkeypatch)
    me = os.getpid()
    hold = d / "running" / "3-0001-1"
    hold.write_text(json.dumps({"kind": "shared test", "pid": os.getppid(), "cwd": ".", "world": "read",
                                "fixed": 0.0, "est": 0.0, "holds_children": True}))
    monkeypatch.setattr(HL, "ancestors", lambda pid: [os.getppid(), 1] if pid == me else [])
    w, we = _waiting(d, "1-0002-2", "world rebuild", "write", 2.0)
    assert not HL.world_free(d, w, we, _queue(HL, d))[0]          # the pass reads
    again = tmp_path / "again"
    monkeypatch.setenv("ARGONIA_HEAVY_YIELD_AGAIN", str(again))
    seen = []

    def wait(_s):   # while the step waits: the pass is paused, the writer's world free, new lane readers barred
        seen.append(HL.world_free(d, w, we, _queue(HL, d))[0])
        lane, le = _waiting(d, "1-0003-3", "place check x", "read")
        seen.append(HL.world_free(d, lane, le, _queue(HL, d))[0])
        lane.unlink()
        w.unlink()   # the writer ran and ended
    assert HL.give_way(d, wait=wait)
    assert seen == [True, False] and again.exists()
    assert not json.loads(hold.read_text()).get("paused")          # resumed
    assert not HL.give_way(d, wait=wait)                          # no writer: nothing to give way to


def test_a_light_kind_never_measured_is_charged_what_it_declares(tmp_path, monkeypatch):
    """2026-12-10: `places rulings` (a fraction of a second) waited 21 minutes in landing 85 for its family's 7.6 GB."""
    from tools.places import heavy_lock as HL
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "h.lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    monkeypatch.delenv("ARGONIA_HEAVY_HELD", raising=False)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    d = HL.lock_dir()
    (d / "running").mkdir(parents=True, exist_ok=True)
    (d / "running" / "1-0-1").write_text(json.dumps({"kind": "places draft check helstrom", "pid": os.getpid(),
                                                      "cwd": ".", "est": 1.0 * HL.GB}))
    HL.record(d, "places rulings big", 64.0 * HL.GB)   # its family's largest: more than any machine has free
    import pytest
    with pytest.raises(BlockingIOError):
        HL.acquire("places rulings x", wait=False)                 # undeclared: waits for the family's peak
    run = HL.acquire("places rulings x", wait=False, declared=0.2 * HL.GB)
    assert json.loads(run.read_text())["est"] == 0.2 * HL.GB
    run.unlink()


def test_a_writer_short_of_memory_bars_new_readers_once_it_has_waited_its_pass_time(tmp_path, monkeypatch):
    """2026-12-10 13:50: the ecology patch waited for 6.5 GB while lane checks came and went: it never fitted, so it
    barred nobody, and the readers took the memory each one freed."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=8.0)
    _running(d, "1-0000-9", "place check helstrom", "read", 3.0)   # a reader holding what the writer lacks
    old = int((time.time() - 300) * 1e9)
    w, we = _waiting(d, f"0-{old:020d}-1", "world rebuild", "write", 6.5)
    r, re_ = _waiting(d, f"1-{int(time.time() * 1e9):020d}-2", "place check x", "read")
    assert not HL._fits_entry(d, we)[0]                       # short of memory
    assert not HL.world_free(d, r, re_, _queue(HL, d))[0]     # passed its time: the reader waits for it
    young = int((time.time() - 10) * 1e9)
    (d / "queue" / f"0-{old:020d}-1").rename(d / "queue" / f"0-{young:020d}-1")
    assert HL.world_free(d, r, re_, _queue(HL, d))[0]         # a writer just come bars no one it cannot serve yet


def test_a_small_job_is_admitted_only_against_what_is_truly_free(tmp_path, monkeypatch):
    """2026-12-15 21:52: small jobs admitted against what was held, past what running jobs would grow to, took the
    machine to eight jobs with under 1 GB available and 1.2 GB in swap. A small job waits like any other."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=4.0)
    _running(d, "1-0001-1", "place check helstrom", "read", 4.4)     # charged 4.4, holding nothing yet (tree_rss 0)
    HL.record(d, "small step", 1.0 * HL.GB)
    assert not HL._fits(d, "small step")[0]                           # 4.0 - 4.4 owed - 1.0 reserve
    (d / "running" / "1-0001-1").unlink()
    assert HL._fits(d, "small step")[0]
    _running(d, "1-0002-1", "other", "read", 0.5)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.5 * HL.GB)
    ok, why = HL._fits(d, "small step")
    assert ok, why                                                     # 4.0 - 0 owed - 1.0 >= 1.0
    monkeypatch.setattr(HL, "tree_swap", lambda pid: 2.5 * HL.GB)      # the running job reads it back
    ok, why = HL._fits(d, "small step")
    assert not ok and "own in swap 2.5" in why                         # 4.0 - 2.5 - 1.0 < 1.0


def test_a_waiter_declaring_its_peak_sorts_and_shows_by_it(tmp_path, monkeypatch):
    """2026-12-10 20:06: the shared test, queued with its declared 0 GB, sorted as needing the whole machine and the
    status said "shared test was never measured ... its family's largest measured peak (9.1 GB)"."""
    from tools.places import heavy_lock as HL
    for s in ("queue", "running"):
        (tmp_path / s).mkdir()
    HL.record(tmp_path, "shared test helstrom", 9.1 * HL.GB)
    assert HL._need(tmp_path, {"kind": "shared test", "fixed": 0.0}) == 0.0
    assert abs(HL._need(tmp_path, {"kind": "shared test"}) / HL.GB - 9.1) < 0.01   # its family's typical peak
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    monkeypatch.setattr(HL, "mem_available", lambda: 9.7 * HL.GB)
    ok, why = HL._fits_entry(tmp_path, {"kind": "shared test", "fixed": 0.0, "pid": 5})
    assert ok and "never measured" not in why
    src = (ROOT / "tools/places/heavy_lock.py").read_text()
    i = src.index('if a.cmd == "status":')
    assert "_fits_entry(d, e)" in src[i:i + 1200]


def test_a_holders_step_short_of_memory_beside_a_waiting_writer_is_no_cycle_and_runs_as_memory_frees(tmp_path, monkeypatch):
    """2026-12-10: the shared test read the world, a patch run waited for it, and two of the pass's place checks waited
    for memory the pass's five running checks held; status said "queue cycle". It is none: the steps are admitted past
    the writer as soon as their memory fits."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=12.0)
    me = os.getpid()
    (d / "running" / "3-0001-100").write_text(json.dumps({"kind": "shared test", "pid": me, "cwd": ".", "world": "read",
                                                          "est": 0.0, "holds_children": True}))
    (d / "running" / "3-0002-101").write_text(json.dumps({"kind": "place check jal-veesa", "pid": me, "cwd": ".",
                                                          "world": "none", "est": 9.0 * HL.GB, "ancestors": [me]}))
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    w, we = _waiting(d, "0-0003-200", "world rebuild", "write", 6.4)
    old = int((time.time() - 900) * 1e9)
    step = d / "queue" / f"3-{old:020d}-300"
    step.write_text(json.dumps({"kind": "place check helstrom", "pid": me, "cwd": ".", "world": "none",
                                "fixed": 4.3 * HL.GB, "ancestors": [me]}))
    q = _queue(HL, d)
    assert not HL._fits_entry(d, json.loads(step.read_text()))[0]
    assert HL.cycles(d, q, time.time()) == []                          # waiting for memory, not a cycle
    (d / "running" / "3-0002-101").unlink()                              # the running check ends: memory frees
    q = _queue(HL, d)
    assert HL.may_run(d, step, "place check helstrom", q, HL._fits_entry(d, json.loads(step.read_text()))[0], time.time())
    assert not HL.may_run(d, w, "world rebuild", q, True, time.time())  # the writer still waits for the pass


def test_a_run_past_its_peak_is_owed_nothing(tmp_path, monkeypatch):
    """A running job is owed its growth to its charge for its whole run (21:50:
    jobs admitted on early readings grew to their peaks and the machine thrashed), and nothing once it has reached it."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.5 * HL.GB)
    monkeypatch.setattr(HL, "mem_available", lambda: 11.0 * HL.GB)
    HL.record(tmp_path, "seed-forms ArgoniaQuests", 7.6 * HL.GB, cores=1.0, to_peak=60.0)
    HL.record(tmp_path, "maps.py", 2.4 * HL.GB, cores=1.0, to_peak=20.0)
    old = {"kind": "maps.py", "pid": 9, "cwd": "/x", "est": 2.4 * HL.GB, "t0": time.time() - 600}
    new = {"kind": "never seen", "pid": 8, "cwd": "/x", "est": 2.3 * HL.GB, "t0": time.time() - 10}
    assert abs(HL.owed(old, tmp_path) / HL.GB - 1.9) < 0.05                    # old, not yet at its peak: 2.4 - 0.5
    assert HL.owed({**old, "held_peak": 2.4 * HL.GB}, tmp_path) == 0.0          # it reached its peak and fell
    assert abs(HL.owed(new, tmp_path) / HL.GB - 1.8) < 0.05                    # 2.3 - 0.5
    (tmp_path / "running" / "1-0-9").write_text(json.dumps({**old, "held_peak": 2.4 * HL.GB}))
    (tmp_path / "running" / "1-0-8").write_text(json.dumps(new))
    ok, why = HL._fits(tmp_path, "seed-forms ArgoniaQuests")
    assert ok, why                                                             # 11 - 1.8 - 1.0 >= 7.6 * margin


def test_a_commands_switches_and_a_scratch_script_are_part_of_its_kind():
    """2026-12-15: `interiors helstrom check --all` (4.8 GB) was charged the plain check's 0.76 GB."""
    from tools.places import heavy_lock as HL
    assert HL.flags_of(["helstrom", "check", "--all", "--only", "x", "--room=A"]) == ["--all", "--room"]
    home = str(Path.home())
    assert HL.command_kind(["/home/u/.argonia/venv/bin/python", f"{home}/.argonia/scratch/relief/proto.py", "--n", "3"]) \
        == "script relief proto.py --n 3"
    assert HL.command_kind(["python3", "-m", "tools.places", "interiors", "helstrom", "check", "--all"]) \
        == "tools.places interiors helstrom check --all"
    assert HL.command_kind(["make", "land", "GATE_BASE=origin/main"]) == "make land GATE_BASE=origin/main"


def _queue_state(tmp_path, monkeypatch, avail_gb):
    """The queue of 2026-12-15 13:00 as `status` showed it: a never-measured lane script at the head, build_db (1.0 GB),
    a 0 GB background pass, a helstrom draft check behind it; a settled helstrom look daemon charged 5.3 GB holding 3.7."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    holds = {9: 3.7}
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: holds.get(pid, 0.0) * HL.GB)
    monkeypatch.setattr(HL, "mem_available", lambda: avail_gb * HL.GB)
    monkeypatch.setattr(HL, "world_free", lambda d, t, e, q: (True, ""))
    monkeypatch.setenv("ARGONIA_HEAVY_LOAD", "3.6")
    HL.record(tmp_path, "seed-forms ArgoniaQuests", 9.55 * HL.GB)
    HL.record(tmp_path, "build_db", 1.0 * HL.GB)
    HL.record(tmp_path, "places draft check helstrom", 3.95 * HL.GB)
    HL.record(tmp_path, "script ecology-128 other.py", 0.6 * HL.GB)
    (tmp_path / "running" / "1-0-9").write_text(json.dumps({"kind": "look daemon helstrom", "pid": 9, "cwd": "/x",
                                                             "est": 5.3 * HL.GB, "recent": 4.6 * HL.GB, "settled": True,
                                                             "t0": time.time() - 9999}))
    t = time.time_ns() - 1_800 * 10**9
    q = {}
    for i, (cls, kind, extra) in enumerate([("1", "script ecology-128 trial.py", {}), ("1", "build_db", {}),
                                            ("3", "shared test", {"fixed": 0.0}),
                                            ("1", "places draft check helstrom", {})]):
        f = tmp_path / "queue" / f"{cls}-{t + i:020d}-{100 + i}"
        f.write_text(json.dumps({"kind": kind, "pid": 100 + i, "cwd": "/x", **extra}))
        q[kind] = f
    return HL, q


def test_from_the_stalled_queue_every_waiter_that_fits_starts_whatever_is_ahead(tmp_path, monkeypatch):
    """2026-12-15 13:00: stalled 1,826 s, 15 waiting, load 3.6, 8.2 GB available, behind a never-measured script
    waiting for 9.6 GB."""
    HL, q = _queue_state(tmp_path, monkeypatch, 8.2)
    entries = HL._entries(tmp_path, "queue")
    now = time.time()
    # the never-measured script is charged its lane's scripts' typical peak, never the machine's largest
    assert abs(HL.first_charge(tmp_path, "script ecology-128 trial.py") / HL.GB - 0.6) < 0.01
    for kind in ("script ecology-128 trial.py", "build_db", "places draft check helstrom"):
        ok = HL._fits(tmp_path, kind)[0]
        assert ok and HL.may_run(tmp_path, q[kind], kind, entries, ok, now), kind
    # the 0 GB background pass runs while nobody waiting is short of memory
    assert HL.may_run(tmp_path, q["shared test"], "shared test", entries, True, now)


def test_the_state_of_14_55_the_background_seed_that_fits_starts_behind_a_head_that_does_not(tmp_path, monkeypatch):
    """14:55: the shared test's seed (class 3, holding 4 GB of its 7.6, so needing 3.6 with 7.0 free) waited 1,463 s
    behind seed-forms ArgoniaQuests (class 1, 7.6 GB, waited 3,338 s, no drain due). The 14:37 fixture had no
    background waiter behind a work waiter short of memory, so the class rule was never exercised."""
    HL, q = _queue_state(tmp_path, monkeypatch, 3.0)
    big = tmp_path / "queue" / f"1-{time.time_ns() - 3338 * 10**9:020d}-200"
    big.write_text(json.dumps({"kind": "seed-forms ArgoniaQuests", "pid": 200, "cwd": "/x"}))
    entries = HL._entries(tmp_path, "queue")
    assert not HL._fits(tmp_path, "seed-forms ArgoniaQuests")[0]
    assert HL.may_run(tmp_path, q["shared test"], "shared test", entries, True, time.time())
    assert HL.may_run(tmp_path, q["build_db"], "build_db", entries, True, time.time())


def test_a_settled_daemon_is_charged_what_it_holds_now(tmp_path, monkeypatch):
    HL, _ = _queue_state(tmp_path, monkeypatch, 8.2)
    e = json.loads((tmp_path / "running" / "1-0-9").read_text())
    assert abs(HL.charge(e) / HL.GB - 3.7 * HL.MARGIN) < 0.01


def test_one_outlying_run_never_charges_every_later_run(tmp_path):
    """2026-12-15 13:32: `interiors helstrom check --all` charged 8.2 GB (one run of 7.98 among 0.6) holding 1.1."""
    from tools.places import heavy_lock as HL
    for gb in (0.59, 0.57, 0.59, 0.76, 7.98):
        HL.record(tmp_path, "places interiors helstrom check", gb * HL.GB)
    assert abs(HL.admit_estimate(tmp_path, "places interiors helstrom check") / HL.GB - 0.76 * HL.MARGIN) < 0.01
    assert abs(HL.estimate(tmp_path, "places interiors helstrom check") / HL.GB - 7.98) < 0.01   # the heap bound's


def test_a_head_short_only_of_growth_still_owed_goes_next_once_passed(tmp_path, monkeypatch):
    HL, q = _queue_state(tmp_path, monkeypatch, 9.0)
    monkeypatch.setattr(HL, "admit_estimate", lambda d, k: 7.6 * HL.GB if k.startswith("seed") else 2.0 * HL.GB)
    monkeypatch.setattr(HL, "estimate", lambda d, k: 7.6 * HL.GB if k.startswith("seed") else 2.0 * HL.GB)
    HL.record(tmp_path, "fresh", 3.0 * HL.GB, run_s=30.0)    # it ends within the head's pass time: worth draining for
    (tmp_path / "running" / "1-0-7").write_text(json.dumps({"kind": "fresh", "pid": 7, "cwd": "/x", "est": 3.0 * HL.GB,
                                                             "t0": time.time()}))
    big = tmp_path / "queue" / f"1-{time.time_ns() - 3600 * 10**9:020d}-200"
    big.write_text(json.dumps({"kind": "seed-forms ArgoniaQuests", "pid": 200, "cwd": "/x"}))
    entries = HL._entries(tmp_path, "queue")
    assert not HL._fits(tmp_path, "seed-forms ArgoniaQuests")[0]       # short by the fresh job's growth
    assert not HL.may_run(tmp_path, q["build_db"], "build_db", entries, True, time.time())


def test_a_daemon_at_the_head_and_a_small_job_never_wait_for_a_drain(tmp_path, monkeypatch):
    """14:05: kit_trials, an interiors check of one space and `places rulings` waited behind a 4.5 GB daemon head."""
    HL, q = _queue_state(tmp_path, monkeypatch, 3.0)
    d = tmp_path / "queue" / f"1-{time.time_ns() - 3600 * 10**9:020d}-300"
    d.write_text(json.dumps({"kind": "look daemon helstrom", "pid": 300, "cwd": "/x", "fixed": 4.5 * HL.GB}))
    entries = HL._entries(tmp_path, "queue")
    assert HL.may_run(tmp_path, q["build_db"], "build_db", entries, True, time.time())


def test_no_small_job_takes_the_memory_a_waited_head_lacks_while_every_core_is_in_use(tmp_path, monkeypatch):
    """25 December 2026, 21:37: `draft check outpost-m13-m65` (2.2 GB) at the head for 58 minutes, 1.7 GB free, 8.2 of 4
    cores in use; a 0.7 GB job had just been let in."""
    HL, q = _queue_state(tmp_path, monkeypatch, 6.5)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 2.5 * HL.GB if pid == 7 else 0.0)
    HL.record(tmp_path, "long", 2.5 * HL.GB, run_s=7200.0)      # not due for two hours: no drain of the head's own is
    (tmp_path / "running" / "1-0-7").write_text(json.dumps({"kind": "long", "pid": 7, "cwd": "/x", "est": 2.5 * HL.GB, "t0": time.time() - 60}))
    f = tmp_path / "queue" / f"1-{time.time_ns() - 3500 * 10**9:020d}-200"
    f.write_text(json.dumps({"kind": "places draft check x", "pid": 200, "cwd": "/x", "fixed": 7.0 * HL.GB}))
    small, entries, now = q["build_db"], HL._entries(tmp_path, "queue"), time.time()
    monkeypatch.setattr(HL, "cpu_charged", lambda d: (8.2, []))
    assert not HL.may_run(tmp_path, small, "build_db", entries, True, now)
    monkeypatch.setattr(HL, "cpu_charged", lambda d: (1.0, []))
    assert HL.may_run(tmp_path, small, "build_db", entries, True, now)           # a core would stand idle: it passes
    monkeypatch.setattr(HL, "cpu_charged", lambda d: (8.2, []))
    monkeypatch.setattr(HL, "light", lambda d, k: False)
    monkeypatch.setattr(HL, "brief", lambda d, k, raw=None: k == "build_db")
    assert HL.may_run(tmp_path, small, "build_db", entries, True, now)           # a brief one is gone before room is made


def test_a_waited_job_that_fits_and_has_yet_to_look_keeps_its_room_from_a_daemon(tmp_path, monkeypatch):
    """25 December 2026, 21:53: the check at the head fitted; the look daemons of two places that fitted too looked first
    and took it, and it stood on."""
    HL, q = _queue_state(tmp_path, monkeypatch, 6.5)
    old, new = (tmp_path / "queue" / f"1-{time.time_ns() - s * 10**9:020d}-{p}" for s, p in ((3500, 200), (1700, 201)))
    old.write_text(json.dumps({"kind": "places draft check x", "pid": 200, "cwd": "/x", "fixed": 3.0 * HL.GB}))
    new.write_text(json.dumps({"kind": "look daemon ysan", "pid": 201, "cwd": "/x", "fixed": 3.0 * HL.GB}))
    monkeypatch.setattr(HL, "cpu_charged", lambda d: (8.2, []))
    entries, now = HL._entries(tmp_path, "queue"), time.time()
    free = HL.free_now(tmp_path, HL._entries(tmp_path, "running"))[0] / HL.GB
    assert 3.0 < free < 6.0
    assert HL.may_run(tmp_path, old, "places draft check x", entries, True, now)
    assert not HL.may_run(tmp_path, new, "look daemon ysan", entries, True, now)
    monkeypatch.setattr(HL, "mem_available", lambda: 11.0 * HL.GB)
    assert HL.may_run(tmp_path, new, "look daemon ysan", entries, True, now)     # room for both


def test_a_small_job_never_waits_for_memory_owed_to_others(tmp_path, monkeypatch):
    """25 December 2026, 21:36: `projection.py --out`, 0.1 GB and two minutes of processor, waited 20 minutes: 5.4 GB
    available, 8.1 owed to the running jobs."""
    HL, q = _queue_state(tmp_path, monkeypatch, 5.4)
    for _ in range(2):
        HL.record(tmp_path, "projection.py --out", 0.1 * HL.GB, cores=1.0, run_s=130.0)
    (tmp_path / "running" / "1-0-7").write_text(json.dumps({"kind": "big", "pid": 7, "cwd": "/x", "est": 8.1 * HL.GB, "t0": time.time() - 5}))
    assert not HL.brief(tmp_path, "projection.py --out")
    assert HL._fits(tmp_path, "projection.py --out")[0] and not HL._fits(tmp_path, "build_db")[0]
    f = tmp_path / "queue" / f"1-{time.time_ns():020d}-300"
    f.write_text(json.dumps({"kind": "projection.py --out", "pid": 300, "cwd": "/x"}))
    monkeypatch.setattr(HL, "cpu_charged", lambda d: (8.2, []))
    assert HL.may_run(tmp_path, f, "projection.py --out", HL._entries(tmp_path, "queue"), True, time.time())


def test_what_delivers_a_place_goes_before_a_trial_and_a_trial_still_gets_its_turn(tmp_path, monkeypatch):
    """The lead, 25 December 2026, for the owner's "prioritising delivery": a place's build or check before a profile, a
    comparison or a still."""
    HL, _ = _queue_state(tmp_path, monkeypatch, 12.0)
    for f in (tmp_path / "queue").iterdir():
        f.unlink()

    def ask(kind, pid, ago, **extra):
        f = tmp_path / "queue" / f"1-{time.time_ns() - ago * 10**9:020d}-{pid}"
        f.write_text(json.dumps({"kind": kind, "pid": pid, "cwd": "/x", **extra}))
        HL.record(tmp_path, kind, 1.0 * HL.GB, cores=1.0, run_s=400.0)
        return f
    ask("cProfile script x p.py", 201, 900)
    ask("places build thorn", 202, 60)
    ask("script lane batch.py", 203, 30, delivers=True)
    ask("places draft check ysan", 204, 1200, delivers=False)
    q = HL.in_order(HL._entries(tmp_path, "queue"))
    assert [e["pid"] for _, e in q] == [202, 203, 204, 201]
    fresh = ask("script lane other.py", 205, 5)
    q = HL.in_order(HL._entries(tmp_path, "queue"))
    ok, why = HL.cpu_turn(tmp_path, json.loads(fresh.read_text()), q, 5.0)
    assert not ok and ("delivers" in why or "next core is for" in why)
    ask("cProfile script x old.py", 206, 2000)
    assert HL.in_order(HL._entries(tmp_path, "queue"))[0][1]["pid"] == 206       # half an hour: ahead of what delivers


def test_a_job_long_at_its_peak_is_owed_no_margin(tmp_path, monkeypatch):
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 2.0 * HL.GB)
    monkeypatch.setattr(HL, "tree_swap", lambda pid: 0.0)
    e = {"kind": "x", "pid": 1, "est": 2.0 * HL.MARGIN * HL.GB, "held_peak": 2.0 * HL.GB, "t0": time.time() - 3000}
    assert HL.owed({**e, "peak_at": time.time() - 60}, tmp_path) > 0.2 * HL.GB
    assert HL.owed({**e, "peak_at": time.time() - 1200}, tmp_path) == 0.0
    assert HL.owed({**e, "est": 5.0 * HL.GB, "peak_at": time.time() - 1200}, tmp_path) > 2.9 * HL.GB   # its kind grows further


def test_a_never_measured_small_script_passes_a_draining_head(tmp_path, monkeypatch):
    """14:40: a 1.1 GB never-measured script waited 13 minutes behind a draining seed-forms head (its need read as
    infinite)."""
    HL, q = _queue_state(tmp_path, monkeypatch, 9.0)
    big = tmp_path / "queue" / f"1-{time.time_ns() - 3600 * 10**9:020d}-200"
    big.write_text(json.dumps({"kind": "seed-forms ArgoniaQuests", "pid": 200, "cwd": "/x", "fixed": 7.6 * HL.GB}))
    (tmp_path / "running" / "1-0-7").write_text(json.dumps({"kind": "x", "pid": 7, "cwd": "/x", "est": 3.0 * HL.GB,
                                                             "t0": time.time()}))
    entries = HL._entries(tmp_path, "queue")
    me = q["script ecology-128 trial.py"]
    assert HL._need(tmp_path, {"kind": "script ecology-128 trial.py"}) < HL.SMALL_GB * HL.GB
    assert HL.may_run(tmp_path, me, "script ecology-128 trial.py", entries, True, time.time())


def test_the_state_of_14_37_the_seed_and_the_daemon_both_start(tmp_path, monkeypatch):
    """14:37: 11.1 GB available; five running jobs holding 3.0 GB charged 15.6 (shared test 4.9/0.1, draft check
    helstrom 3.7/0.9, runvoxel 3.8/1.1, blender 2.0/0.4, prof_room 1.2/0.5), all past a minute; seed-forms ArgoniaQuests
    (7.6) waited 2,058 s and a look daemon 1,066 s. Each running job is owed its growth to its measured peak (21:50:
    jobs admitted on early readings grew and the machine thrashed): the seed waits; the daemon fits."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    holds = {1: 0.1, 2: 0.9, 3: 1.1, 4: 0.4, 5: 0.5}
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: holds.get(pid, 0.0) * HL.GB)
    monkeypatch.setattr(HL, "mem_available", lambda: 11.1 * HL.GB)
    monkeypatch.setattr(HL, "world_free", lambda d, t, e, q: (True, ""))
    for pid, (k, c) in enumerate([("shared test", 4.9), ("places draft check helstrom", 3.7), ("runvoxel.py", 3.8),
                                  ("blender", 2.0), ("script admission-128 prof_room.py", 1.2)], 1):
        (tmp_path / "running" / f"1-0-{pid}").write_text(json.dumps({"kind": k, "pid": pid, "cwd": "/x",
                                                                     "est": c * HL.GB, "t0": time.time() - 300}))
    HL.record(tmp_path, "seed-forms ArgoniaQuests", 6.6 * HL.GB)
    HL.record(tmp_path, "look daemon helstrom", 1.0 * HL.GB)
    assert not HL._fits(tmp_path, "seed-forms ArgoniaQuests")[0]     # 11.1 - 7.8 owed - 1.0 = 2.3 free
    assert HL._fits(tmp_path, "look daemon helstrom")[0]
    monkeypatch.setenv("ARGONIA_HEAVY_PSI", "60")
    ok, why = HL._fits(tmp_path, "look daemon helstrom")
    assert not ok and "memory pressure" in why


def test_a_wrapper_holding_almost_nothing_is_owed_nothing(tmp_path, monkeypatch):
    """14:50: the shared test charged 4.9 GB holding 0.1 kept a 7.6 GB seed waiting with 8.7 GB available."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.1 * HL.GB)
    HL.record(tmp_path, "shared test", 4.9 * HL.GB, to_peak=3000.0)
    e = {"kind": "shared test", "pid": 1, "est": 4.9 * HL.GB, "t0": time.time() - 120}
    assert HL.owed(e, tmp_path) == 0.0


def test_a_head_waiting_past_three_pass_times_drains_even_for_jobs_of_no_measured_duration(tmp_path, monkeypatch):
    """15:00: seed-forms ArgoniaQuests (7.6 GB) had waited 3,791 s; the jobs holding the memory had no measured run
    time, so no drain was ever due."""
    HL, q = _queue_state(tmp_path, monkeypatch, 6.5)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 2.5 * HL.GB if pid == 7 else 0.0)
    (tmp_path / "running" / "1-0-7").write_text(json.dumps({"kind": "unmeasured", "pid": 7, "cwd": "/x",
                                                             "est": 2.5 * HL.GB, "t0": time.time() - 900}))
    big = tmp_path / "queue" / f"1-{time.time_ns() - 3791 * 10**9:020d}-200"
    big.write_text(json.dumps({"kind": "seed-forms ArgoniaQuests", "pid": 200, "cwd": "/x", "fixed": 7.6 * HL.GB}))
    HL.record(tmp_path, "places draft check helstrom", 3.95 * HL.GB)
    entries = HL._entries(tmp_path, "queue")
    assert not HL.may_run(tmp_path, q["places draft check helstrom"], "places draft check helstrom", entries, True,
                          time.time())


def test_own_rss_leaves_out_a_child_admitted_on_its_own(tmp_path, monkeypatch):
    """A job's measured peak is its own: a descendant with its own running entry records its own peak and is never
    counted again in its parent's (2026-12-15: a place build's parent recorded 6.2 GB with its steps inside)."""
    import subprocess
    import sys
    import time
    from tools.places import heavy_lock as H
    child = subprocess.Popen([sys.executable, "-c", "b = bytearray(200 << 20); import time; time.sleep(30)"])
    try:
        for _ in range(100):
            if H.tree_rss(child.pid) > 150 << 20:
                break
            time.sleep(0.05)
        monkeypatch.setattr(H, "_entries", lambda d, sub: [(None, {"pid": child.pid, "kind": "x"})])
        import os
        assert H.tree_rss(os.getpid()) - H.own_rss(os.getpid()) > 150 << 20
    finally:
        child.kill()


def test_admitted_job_gives_its_dotnet_tools_the_lean_heap(monkeypatch):
    """A .NET tool started by an admitted job conserves memory with no background collection (a ground extract 2.14
    to 1.55 GB, the same bundle); a setting already given wins."""
    from tools.places import heavy_lock as H
    monkeypatch.delenv("DOTNET_gcConcurrent", raising=False)
    monkeypatch.setenv("DOTNET_GCConserveMemory", "5")
    monkeypatch.setenv("ARGONIA_PLACES_NO_LOCK", "1")
    with H.heavy_lock("probe"):
        import os
        assert os.environ["DOTNET_gcConcurrent"] == "0"
        assert os.environ["DOTNET_GCConserveMemory"] == "5"


def test_the_e5624c8cf_queue_a_fitting_check_starts_and_mild_pressure_never_holds_it(tmp_path, monkeypatch):
    """2026-12-15, the shared test's pass of e5624c8cf: 1.6 GB place checks waited up to 1,584 s behind a place check
    helstrom owed its growth for its whole 20-minute climb (available 5.5 GB, owed 4.2), and 10-25% memory pressure with
    5-10 GB available stopped every start. Replayed: the fitting check starts now; only a swap storm stops starts."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    holds = {11: 1.6, 12: 0.4}
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: holds.get(pid, 0.0) * HL.GB)
    monkeypatch.setattr(HL, "mem_available", lambda: 5.5 * HL.GB)
    monkeypatch.setattr(HL, "world_free", lambda d, t, e, q: (True, ""))
    monkeypatch.setenv("ARGONIA_HEAVY_LOAD", "3.0")
    HL.record(tmp_path, "place check helstrom", 5.5 * HL.GB, to_peak=1232.8)
    HL.record(tmp_path, "place check tribal-camp-m2-m68", 1.6 * HL.GB, to_peak=60.0)
    HL.record(tmp_path, "place build source", 2.4 * HL.GB, to_peak=396.6)
    (tmp_path / "running" / "1-0-11").write_text(json.dumps({"kind": "place check helstrom", "pid": 11, "cwd": "/x",
                                                              "est": 5.5 * HL.GB, "t0": time.time() - 300}))
    (tmp_path / "running" / "1-0-12").write_text(json.dumps({"kind": "place build source", "pid": 12, "cwd": "/x",
                                                              "est": 2.4 * HL.GB, "t0": time.time() - 200}))
    # a head waiting for more than is free, arrived first; the small check behind it
    t = time.time_ns()
    head = tmp_path / "queue" / f"1-{t - 10**9:020d}-21"
    head.write_text(json.dumps({"kind": "place check jal-veesa big", "pid": 21, "cwd": "/x"}))
    me = tmp_path / "queue" / f"1-{t:020d}-22"
    me.write_text(json.dumps({"kind": "place check tribal-camp-m2-m68", "pid": 22, "cwd": "/x"}))
    HL.record(tmp_path, "place check jal-veesa big", 9.1 * HL.GB)
    for f in ("1-0-11", "1-0-12"):   # both have reached their measured peaks
        e = json.loads((tmp_path / "running" / f).read_text())
        (tmp_path / "running" / f).write_text(json.dumps({**e, "held_peak": e["est"]}))
    assert HL.owed(json.loads((tmp_path / "running" / "1-0-11").read_text()), tmp_path) == 0.0
    q = HL._entries(tmp_path, "queue")
    ok, why = HL._fits(tmp_path, "place check tribal-camp-m2-m68")
    assert ok, why
    assert HL.may_run(tmp_path, me, "place check tribal-camp-m2-m68", q, ok, time.time())
    monkeypatch.setenv("ARGONIA_HEAVY_PSI", "23")
    assert HL._fits(tmp_path, "place check tribal-camp-m2-m68")[0]                              # mild pressure
    monkeypatch.setenv("ARGONIA_HEAVY_PSI", "85")
    assert not HL._fits(tmp_path, "place check tribal-camp-m2-m68")[0]                          # the swap storm
    monkeypatch.setenv("ARGONIA_HEAVY_PSI", "23")
    monkeypatch.setenv("ARGONIA_HEAVY_PSI_FULL", "12")
    ok, why = HL._fits(tmp_path, "place check tribal-camp-m2-m68")
    assert not ok and "full 12%" in why                                     # tasks all stalled: wall past processor


def test_the_state_of_21_50_thrashing_nothing_new_starts(tmp_path, monkeypatch):
    """2026-12-15 21:50Z: memory pressure full 62% over ten minutes (sar), the processors 36% busy; available 0.9 GB with
    1.2 GB in swap; the shared test charged 7.2 GB holding 2.9 and eight admitted jobs running, place check jal-veesa at
    the queue's head. Replayed: nothing new starts, by the full-pressure brake and, with it eased, by memory: swap in use
    and the growth still owed to the running jobs' measured peaks count against free."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    jobs = [("seed-forms ArgoniaScenes", 3.2, 1.4), ("place check outpost-m6-m66", 1.6, 0.6),
            ("places draft check helstrom --no-build", 3.0, 0.8), ("places draft check helstrom --no-build", 3.0, 1.2),
            ("tools.newworld.world.texcheck --out", 3.1, 2.0), ("script mem3 prof.py", 2.4, 1.0),
            ("shared test replay", 1.5, 0.7), ("shared test", 7.2, 2.9)]
    holds = {}
    for pid, (k, c, h) in enumerate(jobs, 1):
        holds[pid] = h * HL.GB
        (tmp_path / "running" / f"1-0-{pid}").write_text(json.dumps({"kind": k, "pid": pid, "cwd": "/x",
                                                                     "est": c * HL.GB, "t0": time.time() - 400}))
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: holds.get(pid, 0.0))
    monkeypatch.setattr(HL, "mem_available", lambda: 0.9 * HL.GB)
    monkeypatch.setattr(HL, "tree_swap", lambda pid: 0.15 * HL.GB if pid in holds else 0.0)
    HL.record(tmp_path, "place check jal-veesa", 1.6 * HL.GB)
    HL.record(tmp_path, "build_db", 0.6 * HL.GB)
    monkeypatch.setenv("ARGONIA_HEAVY_PSI_FULL", "62")
    ok, why = HL._fits(tmp_path, "build_db")
    assert not ok and "full 62%" in why
    monkeypatch.setenv("ARGONIA_HEAVY_PSI_FULL", "0")
    for k in ("place check jal-veesa", "build_db"):
        ok, why = HL._fits(tmp_path, k)
        assert not ok and "own in swap 1.2" in why, why
    # memory frees: the jobs end, swap drains; a fitting job starts
    for f in (tmp_path / "running").iterdir():
        f.unlink()
    _running(tmp_path, "1-0-9", "shared test", "read", 7.2)
    holds[os.getpid()] = 6.5 * HL.GB
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 6.5 * HL.GB)
    monkeypatch.setattr(HL, "mem_available", lambda: 5.0 * HL.GB)
    monkeypatch.setattr(HL, "tree_swap", lambda pid: 0.0)
    assert HL._fits(tmp_path, "place check jal-veesa")[0]                 # 5.0 - 0.7 owed - 1.0 >= 1.84


def test_what_a_running_job_has_in_swap_is_owed_back_and_a_light_job_still_starts(tmp_path, monkeypatch):
    """2026-12-16 03:30Z: available 4.9 GB, 4.9 GB of the running jobs' own in swap. Swap was left out of the sum that
    day on the word that pressure was under 10%; sar has it full 42% and 60% over the two ten-minute rows. Replayed: a
    check of 0.8 GB waits until the job has its pages back; a measured light one (0.4 GB, a core-minute) starts."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    (tmp_path / "running" / "1-0-1").write_text(json.dumps({"kind": "script mem6 trial.sh", "pid": 1, "cwd": "/x",
                                                            "est": 5.2 * HL.GB, "t0": time.time() - 400}))
    swap = [4.9]
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 2.1 * HL.GB if pid == 1 else 0.0)
    monkeypatch.setattr(HL, "tree_swap", lambda pid: swap[0] * HL.GB if pid == 1 else 0.0)
    monkeypatch.setattr(HL, "mem_available", lambda: 4.9 * HL.GB)
    HL.record(tmp_path, "places check helstrom", 0.8 * HL.GB)
    HL.record(tmp_path, "places interiors helstrom check --space", 0.4 * HL.GB, cores=0.5, run_s=40.0)
    ok, why = HL._fits(tmp_path, "places check helstrom")
    assert not ok and "own in swap 4.9" in why
    assert HL._fits(tmp_path, "places interiors helstrom check --space")[0]
    swap[0] = 0.0
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 5.0 * HL.GB if pid == 1 else 0.0)
    assert HL._fits(tmp_path, "places check helstrom")[0]


def test_the_state_of_21_36_nothing_more_goes_into_the_room_swap_made(tmp_path, monkeypatch):
    """2026-12-24 21:36Z: 4.6 GB read as available, the running jobs' own 3.2 GB in swap (each tree's proportional share),
    all of them at the peaks they were charged for in memory alone, and between two waves of the storm full avg10 stood
    under 10% with avg60 past it. Before: 3.6 GB free, so a 2 GB build started. A job inside another is counted once."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    jobs = {1: (1.1, 0.8, 1.93), 2: (1.1, 0.6, 1.97), 3: (1.3, 0.0, 1.7), 4: (1.2, 0.3, 1.5), 5: (0.6, 0.8, 1.64),
            6: (0.8, 0.15, 1.1), 7: (0.7, 0.15, 1.09), 8: (0.3, 0.4, 0.8)}
    for pid, (_, _, c) in jobs.items():
        (tmp_path / "running" / f"1-0-{pid}").write_text(json.dumps({
            "kind": f"k{pid}", "pid": pid, "cwd": "/x", "est": c * HL.GB, "held_peak": c / HL.MARGIN * HL.GB, "t0": 0}))
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: jobs.get(pid, (0,))[0] * HL.GB)
    monkeypatch.setattr(HL, "tree_swap", lambda pid: jobs[pid][1] * HL.GB if pid in jobs else 0.0)
    monkeypatch.setattr(HL, "mem_available", lambda: 4.6 * HL.GB)
    HL.record(tmp_path, "places build thorn", 1.7 * HL.GB)
    ok, why = HL._fits(tmp_path, "places build thorn")
    assert not ok and "own in swap 3.2" in why, why
    run = [(None, {"pid": 1}), (None, {"pid": 8, "ancestors": [5, 1]})]
    assert abs(HL.swap_debt(run) / HL.GB - 0.8) < 0.01
    monkeypatch.setattr(HL, "tree_swap", lambda pid: 0.0)
    monkeypatch.setattr(HL, "mem_available", lambda: 9.0 * HL.GB)
    monkeypatch.setenv("ARGONIA_HEAVY_PSI_FULL", "4")
    monkeypatch.setenv("ARGONIA_HEAVY_PSI_FULL60", "33")
    ok, why = HL._fits(tmp_path, "places build thorn")
    assert not ok and "full 33% (avg60)" in why
    monkeypatch.setenv("ARGONIA_HEAVY_PSI_FULL60", "6")
    assert HL._fits(tmp_path, "places build thorn")[0]


def test_a_jobs_measure_counts_what_was_pushed_out(monkeypatch, tmp_path):
    """A peak read in memory alone falls as the machine runs short, and the next run is charged less."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "_entries", lambda d, sub: [])
    monkeypatch.setattr(HL, "tree_mem", lambda pid: (1.1 * HL.GB, 0.8 * HL.GB))
    assert abs(HL.own_held(5) / HL.GB - 1.9) < 0.01
    HL.record(tmp_path, "k", 0.5 * HL.GB)
    HL.record(tmp_path, "k", 0.8 * HL.GB)
    HL.record(tmp_path, "k", 2.7 * HL.GB, again=True)          # the same run, grown
    assert HL.estimates(tmp_path)["k"] == [0.5, 2.7]


def test_a_place_step_never_measured_for_its_place_is_charged_by_the_places_size(monkeypatch):
    """South Watch's `check --only streets,kitsigns` (40 things) was charged 3.9 GB, the median of every place's check;
    it held 0.7. Charged now by the measured place nearest in size, scaled; a subset of a measured place by its own."""
    from tools.places import heavy_lock as H
    sizes = {"helstrom": 12900, "outpost-m6-m66": 300, "south-watch": 40}
    monkeypatch.setattr(H, "known_places", lambda: set(sizes))
    monkeypatch.setattr(H, "place_size", lambda pid: sizes.get(pid))
    top = {"places check helstrom": 7.0, "places check outpost-m6-m66": 0.9}
    got = H.by_place_size(top, "places check south-watch only=kitsigns,streets".split())
    assert got == 0.9 * H.GB                     # the outpost's 0.9 scaled to 40 things, floored at the smallest seen
    assert H.by_place_size(top, "places check helstrom only=streets".split()) is None   # its own runs decide
    assert H.by_place_size(top, "seed forms x".split()) is None
    # 2026-12-23: Helstrom's bare build alone was measured, and every outpost's plan was charged its whole peak
    one = {"places build helstrom": 6.15}
    assert H.by_place_size(one, "places build outpost-m6-m66 --no-write --out".split()) == H.SMALL_GB * H.GB
    # a run of the step under the very same switches says more than a bare one
    one["places build south-watch --no-write --out"] = 1.3
    assert H.by_place_size(one, "places build outpost-m6-m66 --no-write --out".split()) == 1.3 * H.GB


def test_a_process_that_ended_unread_by_its_parent_holds_nothing():
    """2026-12-23: three finished plans, their results not yet read by the refresh, kept 2.4 GB of charges."""
    import subprocess
    import sys as _s
    from tools.places import heavy_lock as H
    pr = subprocess.Popen([_s.executable, "-c", "pass"], stdout=subprocess.PIPE)
    pr.stdout.read()                              # it closed its output: it is ending
    import time as _t
    end = _t.time() + 10
    while H._alive(pr.pid) and _t.time() < end:
        pass
    try:
        assert not H._alive(pr.pid)
    finally:
        pr.wait()


def test_an_only_subset_is_its_own_kind_and_its_value_is_no_place(monkeypatch):
    from tools.places import heavy_lock as H
    monkeypatch.setenv("ARGONIA_PLACES_WHOLE", "1")
    seen = []

    class L:
        def __init__(self, kind, **k):
            seen.append(kind)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False
    monkeypatch.setattr(H, "heavy_lock", L)
    H.heavy_main("check")(lambda argv: 0)(["south-watch", "--only", "streets,kitsigns", "--out", "o"])
    assert seen == ["places check south-watch only=kitsigns,streets --out"]


def test_a_lanes_place_run_is_its_own_kind_never_charged_the_merged_runs(monkeypatch, tmp_path):
    """South Watch's lane refresh was charged 5.0 GB from merged-plugin runs; alone it holds 1.3 to 1.5."""
    from tools.places import heavy_lock as H
    monkeypatch.delenv("ARGONIA_PLACES_WHOLE", raising=False)
    monkeypatch.setenv("ARGONIA_PLACES_ALONE", "1")
    assert H.alone_word("tools.places refresh sw") == "tools.places refresh sw alone"
    assert H.alone_word("tools.places look sw") == "tools.places look sw"
    monkeypatch.setattr(H, "current_runs", lambda raw, strict=False: {"tools.places refresh sw": [5.0],
                                                                       "other": [0.7]})
    monkeypatch.setattr(H, "estimates", lambda d: {})
    monkeypatch.setattr(H, "known_places", lambda: set())
    assert H.first_charge(tmp_path, "tools.places refresh sw alone") < 5.0 * H.GB


def test_a_room_never_measured_is_charged_as_rooms_are_never_as_its_town():
    """Gideon's BathInn, never measured, was charged 3.8 GB from the town's 3.4 GB daemon and waited 173 s; it held
    0.5. A room is charged its place's other rooms, else every place's rooms."""
    from tools.places import heavy_lock as H
    top = {"look daemon gideon": 3.4, "look daemon helstrom room Inn": 0.6, "look daemon helstrom room Hut": 0.4}
    assert H.by_room(top, "look daemon gideon room BathInn".split()) == 0.5 * H.GB
    top["look daemon gideon room Gaol"] = 0.3
    assert H.by_room(top, "look daemon gideon room BathInn".split()) == 0.3 * H.GB
    assert H.by_room(top, "look daemon gideon".split()) is None


def test_a_room_check_asks_for_no_world_so_a_world_rebuild_never_holds_it(monkeypatch):
    import contextlib
    import inspect
    from tools.places import heavy_lock as HL, interiors
    seen = {}

    @contextlib.contextmanager
    def lock(kind, **k):
        seen.update(k)
        yield
    monkeypatch.setattr(HL, "heavy_lock", lock)
    assert HL.heavy_main("interiors", world="none")(lambda argv: 0)(["gideon", "check", "--space", "Lodge1"]) == 0
    assert seen["world"] == "none"
    assert 'heavy_main("interiors", world="none")' in inspect.getsource(interiors)

def test_tree_counts_a_forked_childs_shared_pages_once():
    """A forked child shares its parent's pages: the tree's measure (Pss) grows by far less than the parent's size."""
    import os
    import time
    import numpy as np
    from tools.places import heavy_lock
    big = np.ones(200 * 1024 * 1024 // 8)   # 200 MB held by the parent
    before = heavy_lock.tree_rss(os.getpid())
    pid = os.fork()
    if pid == 0:
        time.sleep(3)
        os._exit(0)
    try:
        time.sleep(0.5)
        after = heavy_lock.tree_rss(os.getpid())
    finally:
        os.waitpid(pid, 0)
    assert big.sum() > 0
    assert after - before < 100 * 1024 * 1024, (before, after)


def _first(tmp_path, monkeypatch):
    from tools.places import heavy_lock as HL
    f = tmp_path / "first.json"
    f.write_text(json.dumps([{"match": "agent-bakery", "why": "the proof"}]))
    monkeypatch.setenv("ARGONIA_FIRST_LANES", str(f))
    monkeypatch.setenv("ARGONIA_HEAVY_CORES", "4")
    d = tmp_path / "pool"
    (d / "running").mkdir(parents=True)
    (d / "queue").mkdir()
    return HL, d


def test_the_processors_are_admitted_by_the_cores_running_jobs_are_charged(tmp_path, monkeypatch):
    """2026-12-23: nine lanes ran 18 runnable jobs on 4 cores (load 17.9, processor pressure 80%) while the owner's
    fast update crawled. A job starts when its kind's measured cores fit beside what is running."""
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "stopped", lambda pid: pid == 99)
    for k, c in {"places build gideon": 1.0, "patch apply": 2.7, "audit": 0.1}.items():
        HL.record(d, k, 0.5 * HL.GB, cores=c)
    row = lambda k, pid, **kw: {"kind": k, "pid": pid, "cwd": "/w/agent-roads", "est": HL.GB, "t0": 0, **kw}   # noqa: E731
    build, patch = row("places build gideon", 5), row("patch apply", 6)
    assert HL.cpu_turn(d, patch, [], 0, "1") == (True, "")                 # nothing is charged: it runs
    (d / "running" / "1-1-10").write_text(json.dumps(row("patch apply", 10)))
    assert HL.cpu_turn(d, build, [], 0, "1")[0]                            # 2.7 + 1.0 of 4
    (d / "running" / "1-2-11").write_text(json.dumps(row("places build gideon", 11)))
    ok, why = HL.cpu_turn(d, build, [], 0, "1")
    assert not ok and "3.7 of 4 cores" in why and "patch apply 2.7" in why
    assert HL.cpu_turn(d, build, [], HL.CPU_WAIT_S, "1")[0]                # past its wait it waits for memory alone
    # what the play machine waits on, a first lane, a daemon an agent waits on and a running holder's own step start at once
    assert HL.cpu_turn(d, build, [], 0, "0")[0]
    assert HL.cpu_turn(d, {**build, "cwd": "/w/agent-bakery1"}, [], 0, "1")[0]
    assert HL.cpu_turn(d, row("look daemon gideon", 7), [], 0, "1")[0]
    (d / "running" / "1-3-12").write_text(json.dumps(row("shared test", 12, holds_children=True)))
    assert HL.cpu_turn(d, {**build, "ancestors": [12]}, [], 0, "1")[0]
    # nothing is charged for a daemon between its draws, a holder of steps or a stopped job
    for f, r in (("1-4-13", row("look daemon helstrom", 13)), ("1-5-99", row("patch apply", 99))):
        (d / "running" / f).write_text(json.dumps(r))
    assert abs(HL.cpu_charged(d)[0] - 3.7) < 1e-6
    # a daemon that draws is charged what a draw was measured to take, and the next job waits for it (2026-12-24: two
    # furnishing batches with a software renderer each at load 15, the admission charging the renderers nothing)
    held = d / "running" / "1-4-13"
    monkeypatch.setattr(HL, "_held", held)
    monkeypatch.setattr(HL, "lock_dir", lambda: d)
    (d / "running" / "1-1-10").unlink()
    HL.record(d, HL.DRAW, HL.GB, cores=1.3)
    with HL.drawing():
        assert abs(HL.cpu_charged(d)[0] - 2.3) < 1e-6 and not HL.cpu_turn(d, patch, [], 0, "1")[0]
    assert abs(HL.cpu_charged(d)[0] - 1.0) < 1e-6 and HL.cpu_turn(d, patch, [], 0, "1")[0]
    assert HL.cpu_need(d, "audit") == HL.LEAST_CORES and HL.cpu_need(d, "never seen") == 1.0


def test_the_admissions_class_is_the_processor_priority_too(monkeypatch):
    """2026-12-23: the update's own builds were niced by 10 at a full machine beside a lane's experiment."""
    from tools.places import heavy_lock as HL
    did = []
    monkeypatch.setattr(HL, "first_share", lambda pid: did.append("share"))
    monkeypatch.setattr(HL.os, "setpriority", lambda w, p, n: did.append("nice"))
    for cls, kind in (("0", "places build x"), ("1", "places build x"), ("2", "bench"), ("3", "shared"), ("2", "look daemon x")):
        did.append(cls)
        HL.cpu_class(cls, kind)
    assert did == ["0", "share", "1", "2", "nice", "3", "nice", "2"]
    # a job_guard job keeps its own control group, so stopping the job still ends all of it
    assert "SetUnitProperties" in HL.share_call(5, "jg-update-play-1.service")
    assert "StartTransientUnit" in HL.share_call(5, "tmux-spawn-1.scope")
    # the play machine's update goes ahead of the first lanes, from its start and at each of its steps
    monkeypatch.delenv("ARGONIA_HEAVY_PRIORITY", raising=False)
    assert "1000" in HL.share_call(5, "x.scope")
    monkeypatch.setenv("ARGONIA_HEAVY_PRIORITY", "1")
    assert str(HL.PLAY_WEIGHT) in HL.share_call(5, "jg-update-play-1.service")
    assert f"low=(--property=CPUWeight={HL.PLAY_WEIGHT})" in (ROOT / "tooling/job_guard.sh").read_text()


def test_a_status_reads_each_kinds_record_once(tmp_path):
    from tools.places import heavy_lock as HL
    raw = {"a": [1.0, 2.0], "b": [3.0], "_ver": {"a": [1, 2]}}
    for k in ("a", "b", "none"):
        assert HL.runs_of(raw, k) == (HL.current_runs(raw, strict=True).get(k) or HL.current_runs(raw).get(k) or [])


def test_a_first_lanes_job_stands_at_the_head_of_the_queue(tmp_path, monkeypatch):
    HL, _ = _first(tmp_path, monkeypatch)
    lane = tmp_path / "agent-bakery1"
    lane.mkdir()
    env = {**_env(tmp_path / "h.lock", 100), "PYTHONPATH": str(ROOT), "PYTEST_CURRENT_TEST": "x"}
    code = "import os\nfrom tools.places import heavy_lock as H\nwith H.heavy_lock('k'):\n    print(H._held.name[:2])\n"
    out = [subprocess.run([sys.executable, "-c", code], cwd=c, env=env, capture_output=True, text=True).stdout.split()[-1]
           for c in (lane, tmp_path)]
    assert out == ["0-", "1-"]


def test_the_first_lanes_are_served_in_their_rows_order(tmp_path, monkeypatch):
    """2026-12-23 19:05: the build the update waited on (3.6 GB) stood behind 1.4 GB placing runs of another first lane."""
    HL, d = _first(tmp_path, monkeypatch)
    f = tmp_path / "first.json"
    f.write_text(json.dumps([{"match": "paint", "why": "1", "until": "2999-01-01T00:00:00Z"}, {"match": "placing", "why": "2"},
                             {"match": "old", "why": "3", "until": "2026-01-01T00:00:00Z"}]))
    assert [r["match"] for r in HL.first_lanes()] == ["paint", "placing"]
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 2.0 * HL.GB if pid == 9 else 0.0)
    monkeypatch.setattr(HL, "mem_available", lambda: 3.5 * HL.GB)
    monkeypatch.setattr(HL, "brake", lambda: "")
    HL.record(d, "build", 3.6 * HL.GB)
    HL.record(d, "run", 1.4 * HL.GB)
    (d / "running" / "1-1-9").write_text(json.dumps({"kind": "run", "pid": 9, "cwd": "/w/placing", "est": 2.0 * HL.GB, "t0": 0}))
    t = time.time_ns()
    for name, k, cwd in ((f"0-{t:020d}-1", "run", "/w/placing"), (f"1-{t:020d}-3", "run", "/w/other"), (f"1-{t:020d}-2", "build", "/w/paint")):
        (d / "queue" / name).write_text(json.dumps({"kind": k, "pid": int(name[-1]), "cwd": cwd}))
    q = HL._entries(d, "queue")
    assert [e["cwd"][3:] for _, e in HL.in_order(q)] == ["paint", "placing", "other"]
    run = next(x for x, e in q if e["cwd"] == "/w/placing")
    assert HL._fits(d, "run")[0] and not HL.may_run(d, run, "run", q, True, time.time())   # it would take the build's room
    monkeypatch.setattr(HL, "mem_available", lambda: 9.0 * HL.GB)
    assert HL.may_run(d, run, "run", q, True, time.time())                                 # room for both


def test_a_brief_job_never_waits_for_cores_and_a_fallen_job_is_owed_no_margin(tmp_path, monkeypatch):
    """2026-12-23 19:05: the walker's ledger write (0.6 of a core for a minute) waited behind 4.9 of 4 cores; two kit
    shots past their peaks were owed 1.9 GB of margin."""
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    HL.record(d, "faults add", 0.4 * HL.GB, cores=0.6, run_s=75.0)
    HL.record(d, "long", 0.4 * HL.GB, cores=0.6, run_s=750.0)
    for i in range(5):
        (d / "running" / f"1-{i}-1{i}").write_text(json.dumps({"kind": f"x{i}", "pid": 10 + i, "cwd": "/w", "est": HL.GB, "t0": 0}))
    row = lambda k: {"kind": k, "pid": 5, "cwd": "/w"}   # noqa: E731
    assert HL.cpu_turn(d, row("faults add"), [], 0, "1") == (True, "")
    assert not HL.cpu_turn(d, row("long"), [], 0, "1")[0] and HL.cpu_turn(d, row("never seen"), [], 0, "1")[0]
    shot = {"kind": "shot", "pid": 7, "est": 5.5 * HL.MARGIN * HL.GB, "held_peak": 5.5 * HL.GB, "t0": 0}
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 2.9 * HL.GB)
    swap = {7: 1.0}
    monkeypatch.setattr(HL, "tree_swap", lambda pid: swap[pid] * HL.GB)
    assert HL.owed(shot) == 0.0
    swap[7] = 2.6
    assert HL.owed(shot) > 0.8 * HL.GB                                     # pushed out to swap, not let go of
    swap[7] = 0.0
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 5.5 * HL.GB)
    assert HL.owed(shot) > 0.8 * HL.GB                                     # still at its peak: it may grow yet
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 2.9 * HL.GB)
    assert HL.owed({**shot, "est": 8.0 * HL.GB}) > 2.4 * HL.GB             # its kind's peak is not reached


def test_a_python_outside_the_admission_is_booked_once_and_told(tmp_path):
    """2026-12-23: scratch scripts held 1 GB each beside admitted jobs, unknown to the admission that filled their room."""
    from tools.places import heavy_lock as HL
    d = tmp_path / "pool"
    (d / "running").mkdir(parents=True)
    (d / "queue").mkdir()
    me, told = os.getpid(), []
    lane = str(Path.home() / ".argonia/scratch/lane-x")
    py = [{"pid": me, "argv": ["python3", "sh.py", "a"], "cwd": lane, "rss": 1.0 * HL.GB}]
    kinds = HL.catch(d, py, lambda p, k: told.append(k))
    assert kinds == told == ["script lane-x sh.py a"]
    assert HL.catch(d, py, lambda p, k: told.append(k)) == [] and len(told) == 1       # booked once
    e = HL._entries(d, "running")[0][1]
    assert e["stray"] and HL.charge(e) >= 1.0 * HL.GB and HL.estimate(d, kinds[0]) == HL.GB
    for small in ({**py[0], "rss": 0.4 * HL.GB},
                  {**py[0], "argv": ["python", "-m", "tools.places", "studio", "--host", "127.0.0.1", "--port", "8765"]}):
        for f, _ in HL._entries(d, "running"):
            f.unlink()
        assert HL.catch(d, [small], lambda p, k: told.append(k)) == []


def test_a_program_outside_the_admission_is_charged_what_it_grows_to_and_no_step_runs_under_it(tmp_path, monkeypatch):
    """2026-12-24: the map page, booked at 0.8 GB as it passed the line, reached 2.7 and was charged 0.9 throughout; a
    browser of a dozen small processes was never seen."""
    from tools.places import heavy_lock as HL
    d = tmp_path / "pool"
    for sub in ("running", "queue"):
        (d / sub).mkdir(parents=True)
    held = [0.8]
    monkeypatch.setattr(HL, "own_held", lambda pid: held[0] * HL.GB)
    browser = {"pid": os.getpid(), "argv": ["/opt/chrome/chrome", "--headless"], "cwd": "/x", "rss": 1.4 * HL.GB, "inside": set()}
    assert HL.catch(d, [browser], lambda p, k: None) == ["chrome --headless"]
    held[0] = 2.7
    HL.regrow(d)
    e = HL._entries(d, "running")[0][1]
    assert abs(e["est"] / HL.GB - 2.7 * HL.MARGIN) < 0.01 and HL.estimates(d)["chrome --headless"] == [2.7]
    assert HL.holder_of(d, {"ancestors": [os.getpid()]}) is None          # what it starts asks for itself
    monkeypatch.setattr(HL, "mem_available", lambda: 2.0 * HL.GB)
    HL.record(d, "big", 6.0 * HL.GB)
    assert HL._fits(d, "big")[0]                                          # a browser left open is no job that ends


def test_every_program_is_seen_as_its_whole_tree():
    from tools.places import heavy_lock as HL
    kid = subprocess.Popen(["cat"], stdin=subprocess.PIPE)
    try:
        mine = [p for p in HL._programs() if os.getpid() in p["inside"]]
        assert len(mine) == 1 and mine[0]["rss"] > 0 and kid.pid in mine[0]["inside"]
    finally:
        kid.kill()


def test_asking_the_piece_index_is_one_kind():
    """Every query was a kind of its own, 0.5 to 0.8 GB each, so none was ever measured before it ran."""
    from tools.places import heavy_lock as HL
    assert HL.command_kind(["python", "-m", "tools.places", "search", "query", "fish bones"]) == "tools.places search query"


def test_what_an_admitted_job_starts_is_never_a_stray(tmp_path):
    from tools.places import heavy_lock as HL
    d = tmp_path / "pool"
    (d / "running").mkdir(parents=True)
    (d / "running" / f"1-1-{os.getppid()}").write_text(json.dumps({"kind": "k", "pid": os.getppid(), "est": 1.0}))
    assert HL.catch(d, [{"pid": os.getpid(), "argv": ["python3", "x.py"], "cwd": "/", "rss": 2 * HL.GB}], print) == []


def test_heavy_without_a_command_says_how_and_never_a_traceback(tmp_path):
    env = {**_env(tmp_path / "h.lock", 100), "PYTHONPATH": str(ROOT)}
    p = subprocess.run([sys.executable, str(ROOT / "tools/places/heavy_lock.py"), "run", "--", "--nonsense"], env=env,
                       capture_output=True, text=True)
    assert p.returncode == 127 and "no such command" in p.stderr and "Traceback" not in p.stderr
    p = subprocess.run([sys.executable, str(ROOT / "tooling/heavy"), "--list"], capture_output=True, text=True,
                       env={**env, "ARGONIA_HEAVY_LIB": str(ROOT / "tools/places")})
    assert p.returncode == 0 and "admission " in p.stdout and "Traceback" not in p.stderr


def test_a_waiting_line_is_said_again_for_another_job_never_for_a_moved_figure():
    from tools.places import heavy_lock as HL
    a = "4 runnable, passes in 31 s; running: place check gideon 3.1 GB pid 12"
    assert HL._gist(a) == HL._gist("9 runnable, passes in 7 s; running: place check gideon 3.4 GB pid 12")
    assert HL._gist(a) != HL._gist("4 runnable; running: build_db 3.1 GB pid 12")
    assert HL._gist("5 runnable, 3 s left") == HL._gist("8 runnable, 1 s left")


def test_readers_wait_for_an_update_with_mods_to_lay_and_the_update_for_none_of_them(tmp_path, monkeypatch):
    """2026-12-23: the owner's update waited four minutes behind a lane's reader of the staged mods."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=12.0)
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    lane, le = _waiting(d, "1-0001-1", "place layout", "read", 0.5)
    own, oe = _waiting(d, "0-0002-2", "place build", "read", 0.5)
    none, ne = _waiting(d, "1-0003-3", "kit bake", "none", 0.5)
    assert HL.world_free(d, lane, le, _queue(HL, d))[0]
    (tmp_path / HL.UPDATE_LAYS).write_text(f"{os.getpid()}\n")
    ok, why = HL.world_free(d, lane, le, _queue(HL, d))
    assert not ok and "mods to lay" in why
    assert HL.world_free(d, own, oe, _queue(HL, d))[0] and HL.world_free(d, none, ne, _queue(HL, d))[0]
    assert HL.world_free(d, lane, dict(le, ancestors=[os.getpid()]), _queue(HL, d))[0]      # its own step
    (tmp_path / HL.UPDATE_LAYS).write_text("999999999\n")                                  # an update that died
    assert HL.world_free(d, lane, le, _queue(HL, d))[0]


def _held(d, n, est=1.0):
    for i in range(n):
        (d / "running" / f"1-{i}-1{i}").write_text(json.dumps({"kind": f"never seen {i}", "pid": 10 + i, "cwd": "/w",
                                                              "est": est * 2**30, "t0": 0}))


def test_a_light_job_passes_at_once_whatever_the_machine_holds(tmp_path, monkeypatch):
    """2026-12-24 09:58: `places rulings <place>`, a ledger read never run for that place, waited 497 s and `places extract
    ysan` 442 s for cores: a place step's runs for the other places say what it takes."""
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "stopped", lambda pid: False)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "0.5")                      # less than the reserve
    _held(d, 5)
    HL.record(d, "places rest gideon", 0.05 * HL.GB, cores=0.1, run_s=1.0)
    HL.record(d, "tools.places rest helstrom", 0.4 * HL.GB, cores=0.9, run_s=20.0)
    HL.record(d, "places extract gideon --ground", 1.5 * HL.GB, cores=0.9, run_s=9.0)
    HL.record(d, "places draft gideon", 0.1 * HL.GB, cores=0.9, run_s=9.0)
    HL.record(d, "places draft helstrom", 0.1 * HL.GB, cores=0.9, run_s=900.0)
    HL.record(d, "script a x.py", 0.1 * HL.GB, cores=0.9, run_s=9.0)
    row = lambda k: {"kind": k, "pid": 5, "cwd": "/w", "world": "none"}   # noqa: E731

    def runs(kind):
        t, head = d / "queue" / "1-2-5", (d / "queue" / "1-1-4", row("never seen 9"))
        me = row(kind)
        ok = HL._fits(d, kind)[0]
        return ok and HL.may_run(d, t, kind, [head, (t, me)], ok, time.time()) and HL.cpu_turn(d, me, [], 0, "1")[0]
    assert runs("places rest ysan")
    assert not runs("places extract ysan") and HL.cpu_turn(d, row("places extract ysan"), [], 0, "1")[0]   # brief: memory alone
    assert not HL.brief(d, "places draft ysan")                            # one place's run was long
    assert not HL.brief(d, "script a y.py")                                # a script says nothing of another
    assert HL.brief(d, "script b x.py --more")                             # and its own runs by name, wherever it ran


def test_a_running_job_is_charged_the_cores_it_uses_never_its_kinds_guess(tmp_path, monkeypatch):
    """2026-12-24 10:02: jobs charged 5.2 of 4 cores used 2.4: each never measured was charged a whole core."""
    HL, d = _first(tmp_path, monkeypatch)
    e = {"kind": "x", "pid": 7, "t0": 1.0}
    use = lambda used, alone, draws=False, t0=1.0: {"7": {"t0": t0, "uses": [   # noqa: E731
        [100.0 + 5 * i, 105.0 + 5 * i, used, alone, draws] for i in range(6)]}}
    assert HL.cpu_now(e, use(0.0, 0.05), 1.0, 131.0) == 0.05               # it waits on a disk or a child: next to nothing
    assert HL.cpu_now(e, use(0.3, 0.9), 1.0, 131.0) == 0.9                 # it stood short of cores: what it would keep busy
    assert HL.cpu_now(e, use(0.3, 4.0), 1.0, 131.0) == 4.0                 # four workers with a tenth of a core each want four
    assert HL.cpu_now(e, use(0.3, 9.0), 1.0, 131.0) == 4.0                 # and never more than there are
    assert HL.cpu_now(e, use(2.5, 2.5), 1.0, 131.0) == 2.5                 # and all it truly takes
    assert HL.cpu_now(e, {}, 1.0, 131.0) == 1.0 == HL.cpu_now(e, use(0.0, 0.0), 1.0, 200.0)   # no look, or an old one
    assert HL.cpu_now(e, use(0.0, 0.0, t0=2.0), 1.0, 131.0) == 1.0         # another job's looks
    assert HL.cpu_now({**e, "draws": True}, use(0.0, 0.0), 1.3, 131.0) == 1.3   # a draw begun since: a draw's measure


def test_no_job_passes_the_one_that_has_waited_ten_minutes_for_the_cores(tmp_path, monkeypatch):
    """2026-12-25 20:32: two placing batches waited 3,507 s at the head while look daemons and later jobs were let in."""
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "stopped", lambda pid: False)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "12")
    HL.record(d, "batch", HL.GB, cores=4.0, run_s=2000.0)
    HL.record(d, "later", HL.GB, cores=1.0, run_s=100.0)
    HL.record(d, "seconds", HL.GB, cores=1.0, run_s=10.0)
    row = lambda k, pid: {"kind": k, "pid": pid, "cwd": "/w", "world": "none"}   # noqa: E731
    now = time.time()
    t = lambda age, pid: d / "queue" / f"1-{int((now - age) * 1e9):020d}-{pid}"   # noqa: E731
    q = [(t(700, 5), row("batch", 5)), (t(5, 6), row("later", 6)), (t(5, 7), row("look daemon thorn", 7)), (t(5, 8), row("seconds", 8))]
    for f, e in q:
        f.write_text(json.dumps(e))
    turn = lambda i, waited=5: HL.cpu_turn(d, q[i][1], q, waited)   # noqa: E731
    _held(d, 4, 0.1)
    assert not turn(0, 700)[0] and "for batch pid 5" in turn(1)[1] and not turn(2)[0] and turn(3)[0]
    assert turn(2, 601)[0]                                                 # a daemon waits ten minutes and no more
    (d / "running" / "1-3-13").unlink()
    assert turn(0, 700)[0] and not turn(1)[0]                              # one free core is enough, though it measures four
    _held(d, 4, 0.1)
    q[1] = (t(601, 6), q[1][1])                                            # its own bound is up: the start goes to the one ahead
    q[1][0].write_text(json.dumps(q[1][1]))
    assert not turn(1, 601)[0] and turn(0, 700)[0]
    q[1] = (q[1][0], json.loads(q[1][0].read_text()))
    assert q[1][1]["given"] >= now and not turn(0, 700)[0]                 # once


def test_a_brief_job_takes_the_memory_that_is_there(tmp_path, monkeypatch):
    """2026-12-25: 89 jobs of under a minute waited 14.2 hours in six, on memory owed to others and on kinds never measured."""
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "stopped", lambda pid: False)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    monkeypatch.setattr(HL, "known_places", lambda: {"thorn", "gideon", "ysan"})
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "4")
    _held(d, 1, 6.0)                                                       # a job still owed six
    for s in (20.0, 25.0, 90.0):
        HL.record(d, "place build dump", 1.5 * HL.GB, cores=1.0, run_s=s)
    HL.record(d, "long", 1.5 * HL.GB, cores=1.0, run_s=300.0)
    assert HL._fits(d, "place build dump")[0] and not HL._fits(d, "long")[0]
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "2")
    assert not HL._fits(d, "place build dump")[0]                          # it is not there
    HL.record(d, "places draft check thorn only seat", 0.1 * HL.GB, cores=1.0, run_s=2.0)
    HL.record(d, "places draft check thorn only ways", 0.8 * HL.GB, cores=1.0, run_s=200.0)
    assert HL.light(d, "places draft check gideon only seat") and not HL.light(d, "places draft check gideon only seat,ways")
    assert HL.first_charge(d, "places draft check gideon only seat") == 0.1 * HL.GB


def test_a_daemon_is_asked_for_its_memory_one_at_a_time_the_longest_idle_first(tmp_path, monkeypatch):
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "lock_dir", lambda: d)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    for pid, last, draws in ((os.getpid(), 200.0, False), (7, 300.0, False), (8, 1.0, True)):
        (d / "running" / f"1-1-{pid}").write_text(json.dumps({"kind": "look daemon thorn", "pid": pid, "cwd": "/w", "est": 1.0, "t0": 1.0,
                                                              "last": last, "draws": draws}))
    asked = lambda: set((HL._read(d / HL.RELEASE) or {}).get("asked") or {})   # noqa: E731
    HL.ask_release("batch", every=False)
    assert asked() == {str(os.getpid())} and HL.release_asked() > 0 and HL.release_by() == "batch"
    HL.ask_release("batch", every=False)
    assert asked() == {str(os.getpid()), "7"}
    (d / "running" / "1-1-7").unlink()
    (d / HL.RELEASE).unlink()
    (d / "running" / f"1-1-{os.getpid()}").write_text(json.dumps({"kind": "look daemon thorn", "pid": os.getpid(), "cwd": "/w", "est": 1.0, "t0": 1.0,
                                                                  "last": HL.time.time() - HL.DAEMON_PAUSE_S / 2}))
    HL.ask_release("batch", every=False)          # its lane may call again within the minute
    assert not asked()
    HL.ask_release("the update")
    assert HL.release_asked() == HL.release_asked(True) > 0


def test_of_two_waiters_the_shorter_takes_the_cores_that_hold_one(tmp_path, monkeypatch):
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "stopped", lambda pid: False)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "12")
    _held(d, 3, 0.3)
    HL.record(d, "long", HL.GB, cores=1.0, run_s=2000.0)
    HL.record(d, "short", HL.GB, cores=1.0, run_s=100.0)
    row = lambda k, pid: {"kind": k, "pid": pid, "cwd": "/w", "world": "none"}   # noqa: E731
    now = time.time_ns()
    q = [(d / "queue" / f"1-{now}-5", row("long", 5)), (d / "queue" / f"1-{now + 1}-6", row("short", 6))]
    ok, why = HL.cpu_turn(d, q[0][1], q, 0, "1")
    assert not ok and "shorter short pid 6" in why
    assert HL.cpu_turn(d, q[1][1], q, 0, "1")[0]
    assert HL.cpu_turn(d, q[0][1], q, HL.cpu_wait(d, "long"), "1")[0]               # passed for its wait, never for ever
    f = d / "running" / "1-2-12"
    f.write_text(json.dumps({**json.loads(f.read_text()), "call": "c"}))
    q[1][1]["call"] = "c"
    assert HL.cpu_turn(d, q[0][1], q, 0, "1")[0]                           # the shorter waits for its own twin to end
    del q[1][1]["call"]
    f.unlink()
    assert HL.cpu_turn(d, q[0][1], q, 0, "1")[0]                           # room for both: neither waits


def test_asking_a_step_for_its_help_waits_for_nothing(monkeypatch):
    """2026-12-24: `places build --help` waited 156 s for a core."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "acquire", lambda *a, **k: 1 / 0)
    assert HL.heavy_main("units")(lambda argv: 0)(["--help"]) == 0


def test_two_looks_give_a_jobs_own_use(tmp_path):
    from tools.places import heavy_lock as HL
    was = {"at": 0.0, "total": 10.0, "threads": {"1": [5.0, 5.0]}, "inner": {"9": 40.0}}
    now = {"at": 10.0, "total": 54.0, "threads": {"1": [7.0, 11.0]}, "inner": {}}
    used, alone = HL.use_between(was, now)                                 # the inner job's 40 s joined its parent's account
    assert abs(used - 0.4) < 1e-6 and abs(alone - 0.5) < 1e-6              # 2 s run, 6 of 10 stood ready: 2 of 4 alone


def test_what_runs_outside_is_charged_and_a_job_opens_workers_for_the_cores_left(tmp_path, monkeypatch):
    """2026-12-24 22:25: load 30 on 4 cores, waiting for a core 96% of the time; 3 of 10 processor seconds were used by
    landings, tests and the session, which no job was charged for, and kit builds let in on one core forked four."""
    HL, d = _first(tmp_path, monkeypatch)
    now = time.time()
    look = {"machine": {"uses": [[now - 10, now - 5, 1.0], [now - 5, now, 2.0]]}}
    assert abs(HL.outside_cores(look, now) - 1.5) < 1e-6 and HL.outside_cores(look, now + 60) == 0.0
    (d / "cpu.json").write_text(json.dumps(look))
    assert HL.worker_room(d, False) == 2 and HL.worker_room(d, True) == 4  # 4 - 1.5; what goes first takes them all
    HL.record(d, "wide", HL.GB, cores=9.0, run_s=900.0)
    assert HL.cpu_need(d, "wide") == 4.0                                   # a kind that wants more than there is still runs
    (d / "cpu.json").write_text(json.dumps({"7": {"t0": 1.0, "wants": [100.0, 380.0]}}))
    assert abs(HL.wanted(d, 7, 1.0) - 3.8) < 1e-6 and HL.wanted(d, 7, 2.0) == 0.0


def test_every_waiter_shares_one_reading_of_what_the_jobs_hold(tmp_path, monkeypatch):
    from tools.places import heavy_lock as HL
    read = []
    monkeypatch.setattr(HL, "proc_mem", lambda p: read.append(p) or (5, 3))
    for _ in range(3):                                                     # three waiters' decisions
        with HL.one_look(tmp_path):
            assert HL.tree_mem(os.getpid()) == HL.tree_mem(os.getpid())
    assert read.count(os.getpid()) == 1
    f = tmp_path / "held.json"
    f.write_text(json.dumps({**json.loads(f.read_text()), "at": time.time() - 60}))
    with HL.one_look(tmp_path):
        HL.tree_mem(os.getpid())
    assert read.count(os.getpid()) == 2                                    # an old reading is taken again


def test_a_sleeping_job_and_a_busy_one_are_told_apart(tmp_path, monkeypatch):
    HL, d = _first(tmp_path, monkeypatch)
    busy = subprocess.Popen([sys.executable, "-c", "while True: pass"])
    idle = subprocess.Popen(["sleep", "60"])
    try:
        for n, p in ((1, busy), (2, idle)):
            (d / "running" / f"1-{n}-{p.pid}").write_text(json.dumps({"kind": f"k{n}", "pid": p.pid, "cwd": "/w", "t0": 1.0}))
        HL.sample_cpu(d)
        time.sleep(1.0)
        HL.sample_cpu(d)
        got = json.loads((d / "cpu.json").read_text())
        (_, _, used, alone, _), = got[str(busy.pid)]["uses"]
        assert used > 0 and alone > 0.5                                    # however loaded the machine is
        assert got[str(idle.pid)]["uses"][0][3] < 0.05
    finally:
        busy.kill()
        idle.kill()
        busy.wait()
        idle.wait()


def test_a_command_keeps_its_kind_however_it_is_fronted():
    """2026-12-24: `env PYTHONPATH=<a lane's tree> python ...` and `time -f %e ...` were each a kind of their own, never
    measured before, and charged a whole core."""
    from tools.places import heavy_lock as HL
    plain = HL.command_kind(["python3", "-m", "tools.places", "reach", "gideon"])
    assert plain == "tools.places reach gideon"
    for front in (["env", "PYTHONPATH=/w/a", "X=1"], ["PYTHONPATH=."], ["time", "-f", "%e"], ["nice", "-n", "10"],
                  ["timeout", "-k", "5", "600"], ["/usr/bin/env", "-u", "Y", "nice", "-19"]):
        assert HL.command_kind([*front, "python3", "-m", "tools.places", "reach", "gideon"]) == plain, front
    assert HL.command_kind(["python", "-c", "import sys;exec(open('/w/kits/sh.py').read())", "Bath"]) == "sh.py Bath"


def test_each_admission_leaves_its_wait(tmp_path, monkeypatch):
    from tools.places import heavy_lock as HL
    HL.note_wait(tmp_path, "a", 3.21, "cores")
    (tmp_path / "waits.jsonl").write_text((tmp_path / "waits.jsonl").read_text() + '{"wait_s": 1}\n' * 90000)
    HL.note_wait(tmp_path, "b", 0.0, "")
    rows = [json.loads(x) for x in (tmp_path / "waits.jsonl").read_text().splitlines()]
    assert rows[-1]["kind"] == "b" and len(rows) < 50000
    HL.note_run(tmp_path, "places build x", 41.26, 90.0, 3.0, HL.GB, "f1")        # one row a run, for the tick's speed reading
    [r] = [json.loads(x) for x in (tmp_path / "runs.jsonl").read_text().splitlines()]
    assert (r["kind"], r["cpu_s"], r["wait_s"], r["peak_gb"], r["files"]) == ("places build x", 41.3, 3.0, 1.0, "f1")


def test_a_lane_check_and_a_job_of_no_measure_wait_for_memory_alone(tmp_path, monkeypatch):
    """2026-12-24 10:29: `places lanecheck farm-m6-m64`, never run for that place, waited 372 s for cores: Tsonac's of 244
    core-seconds foretold it. A landing waits on every lane check, and a wait measures nothing."""
    HL, d = _first(tmp_path, monkeypatch)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "stopped", lambda pid: False)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 0.0)
    _held(d, 5)
    HL.record(d, "places lanecheck tsonac", HL.GB, cores=1.0, run_s=244.0)
    HL.record(d, "script a long.py gideon", HL.GB, cores=1.0, run_s=900.0)
    turn = lambda k: HL.cpu_turn(d, {"kind": k, "pid": 5, "cwd": "/w"}, [], 0, "1")[0]   # noqa: E731
    assert turn("places lanecheck farm-m6-m64") and turn("places lanecheck tsonac")
    assert turn("script b new.py")                                         # no run of it anywhere: charged as it runs
    HL.record(d, "places kit_intake planes tsonac", HL.GB, cores=1.0, run_s=300.0)
    assert turn("places kit_intake data tsonac")                           # a sub-command its verb's long runs say nothing of
    HL.record(d, "git push origin HEAD:main", HL.GB, cores=1.0, run_s=387.0)
    assert turn("git push origin HEAD:main")
    assert not turn("places kit_intake planes gideon")
    late = {"kind": "script b long.py thorn", "pid": 5, "cwd": "/w"}
    assert HL.cpu_turn(d, late, [], HL.CPU_WAIT_S, "1")[0]                 # 5 of 4 cores charged: its wait still ends
    assert not turn("script b long.py thorn")                              # its runs elsewhere were long
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "1.2")
    assert not HL._fits(d, "places lanecheck tsonac")[0] and not HL._fits(d, "script b new.py")[0]


def test_an_update_held_by_a_reader_says_so_out_loud(tmp_path, monkeypatch):
    from tools.places import heavy_lock as H
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    ask = lambda t="0-1", why="the world is read by rooms tsonac pid 7; queue head x", s=600: H.loud_wait(t, "mod stage", why, s)  # noqa: E731
    assert ask() == ""                                     # no update runs
    (tmp_path / "play-machine-updating").write_text("")
    assert ask() == "heavy: LOUD: the play machine is up and idle: mod stage has waited 10 minutes, the world is read by rooms tsonac pid 7"
    assert ask(s=60) == ask(t="1-1") == ask(why="memory pressure") == ""


def _short(tmp_path, monkeypatch, head, kind, need, others):
    """A head of `need` GB with 4 GB to spare beside a job of 2.5 GB that has long to run, and who of `others` starts."""
    HL, d = _pool(tmp_path, monkeypatch, 5.0)
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 1.0 * HL.GB if pid == 7 else 0.0)
    HL.record(d, "script a long.py", 2.5 * HL.GB, cores=1.0, run_s=9000.0)
    (d / "running" / "1-0001-7").write_text(json.dumps(
        {"kind": "script a long.py", "pid": 7, "cwd": ".", "world": "read", "est": 2.5 * HL.GB, "t0": time.time()}))
    now = time.time()
    _waiting(d, f"{head}-{int((now - 1) * 1e9):020d}-11", kind, "read", need)
    out = []
    for i, (cls, k, gb) in enumerate(others):
        t, _ = _waiting(d, f"{cls}-{int((now - 60) * 1e9) + i:020d}-{20 + i}", k, "read", gb)
        out.append(HL.may_run(d, t, k, HL._entries(d, "queue"), True, now))
        t.unlink()
    return out


def test_no_later_job_takes_the_room_an_update_of_the_play_machine_lacks(tmp_path, monkeypatch):
    """2026-12-25 01:48: the update's 1.9 GB plan waited 837 s while jobs under 1.5 GB took the room as it came free."""
    waits = [("1", "script b small.py", 1.0), ("1", "places lanecheck thorn", 0.7), ("0", "place build write", 1.0)]
    assert _short(tmp_path, monkeypatch, "0", "tools.places build gideon --plan", 3.0, waits) == [False, False, True]


def test_a_landing_goes_ahead_of_ordinary_work_and_a_large_one_waits_its_turn(tmp_path, monkeypatch):
    waits = [("1", "script b small.py", 1.0), ("1", "places lanecheck thorn", 0.7), ("0", "place build write", 1.0)]
    assert _short(tmp_path / "a", monkeypatch, "1", "places lanecheck gideon", 1.4, waits) == [True, True, True]   # it fits
    HL, d = _pool(tmp_path / "b", monkeypatch, 5.0)
    monkeypatch.setattr(HL, "_admissible", lambda d, f, e, q: False)
    assert _short(tmp_path / "b", monkeypatch, "1", "places lanecheck gideon", 1.4, waits) == [False, True, True]
    assert _short(tmp_path / "c", monkeypatch, "1", "places lanecheck gideon", 3.0, waits) == [True, True, True]
    assert HL.landing({"kind": "git push origin HEAD:main"}) and not HL.landing({"kind": "git log"})


def test_the_update_goes_before_a_first_lane_even_from_that_lanes_folder(tmp_path, monkeypatch):
    HL, d = _first(tmp_path, monkeypatch)
    lane = HL.first_lanes()[0]["match"]
    q = [(d / "queue" / "0-01-1", {"kind": "k", "cwd": f"/w/{lane}"}),
         (d / "queue" / "0-02-2", {"kind": "k", "cwd": f"/w/{lane}", "play": True})]
    assert [e.get("play") for _, e in HL.in_order(q)] == [True, None]


def test_a_script_is_foretold_by_its_runs_asked_the_same_thing():
    """`pages.py mark` waited 16 minutes for want of a run of its own, judged by `pages.py owed` (2026-12-25)."""
    from tools.places import heavy_lock as HL
    raw = {"_cpu": {"pages.py mark atlas --version 1-a": [0.5], "pages.py owed": [0.9]},
           "_dur": {"pages.py mark atlas --version 1-a": [30.0], "pages.py owed": [400.0]}}
    assert HL._measured_like(raw, "pages.py mark explorer --version 2-b") == ["pages.py mark atlas --version 1-a"]
    assert len(HL._measured_like(raw, "pages.py open")) == 2


def test_a_new_answer_file_or_commit_is_no_new_kind_and_a_place_speaks_for_itself(monkeypatch):
    """Seven small places' `placing bare` waited 2.2 h for 0.4 GB on 25 December 2026: each file name after `--out` made
    a kind never measured, foretold by Gideon's 1.9 GB."""
    from tools.places import heavy_lock as HL
    bare = ["python3", "-m", "tools.places.placing", "bare", "outpost-m6-m66"]
    assert HL.command_kind([*bare, "--out", "/x/a.json"]) == HL.command_kind([*bare, "--out", "/y/b.json"]) == "tools.places.placing bare outpost-m6-m66 --out"
    assert HL.command_kind([*bare, "--changed", "a" * 40]) == HL.command_kind([*bare, "--changed", "b" * 40])
    assert HL.command_kind([*bare, "--out", "--ops", "o.json"]).split()[3:] == ["--out", "--ops", "o.json"]
    monkeypatch.setattr(HL, "known_places", lambda: {"gideon", "outpost-m6-m66", "nenria"})
    small, large = "tools.places.placing bare outpost-m6-m66", "tools.places.placing bare gideon"
    raw = {"_cpu": {small: [1.0], large: [1.0]}, "_dur": {small: [7.0], large: [30.0]}}
    assert HL._measured_like(raw, small + " --changed") == [small]
    assert HL._measured_like(raw, "tools.places.placing bare nenria --out") == [small, large]     # its own never measured: every place's


def test_a_long_job_waits_for_the_cores_longer_than_a_short_one(tmp_path, monkeypatch):
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "estimates", lambda d: {"_cpu": {"long": [1.0], "short": [1.0]}, "_dur": {"long": [1000.0], "short": [100.0]}})
    monkeypatch.setattr(HL, "_cores", lambda: 4.0)
    monkeypatch.setattr(HL, "cpu_charged", lambda d: (4.0, ["x"]))
    monkeypatch.setattr(HL, "cpu_need", lambda d, k: 1.0)
    assert HL.cpu_fits(tmp_path, "short", 700)[0] and not HL.cpu_fits(tmp_path, "long", 700)[0] and HL.cpu_fits(tmp_path, "long", 4001)[0]


def test_reading_a_folders_files_never_locks_its_index(tmp_path, monkeypatch):
    """Cut off in the middle, a `git status` that rewrites the index leaves index.lock and its agent cannot commit."""
    import os
    import subprocess
    from tools.places import heavy_lock
    git = ["git", "-C", str(tmp_path), "-c", "user.name=a", "-c", "user.email=a@b"]
    (tmp_path / "f").write_text("x")
    for c in (["init", "-q"], ["add", "f"], ["commit", "-qm", "f"]):
        subprocess.run([*git, *c], check=True)
    os.utime(tmp_path / "f", (1, 1))    # the index's own reading of the file is stale: a plain status writes it anew
    was = (tmp_path / ".git" / "index").read_bytes()
    monkeypatch.chdir(tmp_path)
    assert heavy_lock._files_mark()
    assert (tmp_path / ".git" / "index").read_bytes() == was


def test_the_next_three_ask_often_and_those_behind_them_seldom():
    from tools.places import heavy_lock as HL
    q = [(Path(f"1-0{i}-{i}"), {"kind": f"places check p{i}", "pid": i}) for i in range(5)]
    assert [HL.poll_s(q, f) for f, _ in q] == [2.0, 2.0, 2.0, 6.0, 6.0]


def test_a_job_that_has_ended_its_turn_is_no_stray_while_it_ends(tmp_path):
    """2026-12-26: Fort Thornmoth's draft check, admitted at 1.2 GB, was written down as outside the admission in the second it took to end."""
    from tools.places import heavy_lock as HL
    d = tmp_path / "pool"
    (d / "running").mkdir(parents=True)
    (d / "queue").mkdir()
    p = [{"pid": os.getpid(), "argv": ["python3", "x.py"], "cwd": "/", "rss": 2 * HL.GB}]
    HL.leaving(d, os.getpid(), said=True)
    assert HL.catch(d, p, lambda *a: None) == []
    f = d / "leaving" / str(os.getpid())
    os.utime(f, (time.time() - HL.LEAVES_S - 5,) * 2)
    assert len(HL.catch(d, p, lambda *a: None)) == 1                           # it goes on and still holds it


def test_every_verb_of_the_placing_tool_that_works_in_its_own_process_is_admitted(monkeypatch):
    from contextlib import contextmanager

    from tools.places import heavy_lock as HL
    from tools.places.placing import __main__ as M
    asked = []

    @contextmanager
    def lock(kind, **k):
        asked.append(kind)
        yield
    monkeypatch.setattr(HL, "heavy_lock", lock)
    monkeypatch.setattr(M, "main", lambda argv: 0)
    for v in M.HERE:
        assert M.entry([v, "gideon"]) == 0
    assert asked == [f"tools.places.placing {v} gideon" for v in M.HERE]
    assert M.entry(["rooms", "gideon"]) == 0 and len(asked) == len(M.HERE)     # its placing pass asks by itself
