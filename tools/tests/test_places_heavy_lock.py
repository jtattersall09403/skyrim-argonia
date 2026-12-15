"""Heavy jobs are admitted by measured memory: one starts when its kind's expected peak fits in the memory free now,
else waits in arrival order (a priority job first) saying what it waits for; an unmeasured kind runs alone; each run's
peak becomes the kind's estimate; the lock is re-entrant within a process."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ("import sys,time\nfrom tools.places.heavy_lock import heavy_lock\n"
        "with heavy_lock(sys.argv[2]):\n    print('got',sys.argv[2],time.time(),flush=True)\n    time.sleep(float(sys.argv[1]))\n")


def test_a_never_measured_kind_runs_beside_a_daemon_that_never_exits_charged_all_the_free_memory(tmp_path, monkeypatch):
    """2026-12-08 22:01: `places rulings`, never measured, waited to run alone while a look daemon held by an agent's
    session (which may never end) ran: it starved, and later jobs were admitted past it. A never-measured kind runs as
    soon as the free memory reaches its family's largest measured peak, charged all the free memory for that run, and
    holds its turn: nothing after it passes it."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 3.0 * HL.GB if pid == 9 else 0.0)
    monkeypatch.setattr(HL, "mem_available", lambda: 8.0 * HL.GB)
    monkeypatch.setattr(HL, "world_free", lambda d, t, e, q: (True, ""))
    HL.record(tmp_path, "look daemon helstrom", 3.0 * HL.GB)
    HL.record(tmp_path, "places rulings jal-veesa", 1.2 * HL.GB)    # its family measured: the floor it waits for
    HL.record(tmp_path, "place check helstrom", 2.0 * HL.GB)
    # a look daemon that never exits, settled, holding 3 GB
    (tmp_path / "running" / "1-0-9").write_text(json.dumps({"kind": "look daemon helstrom", "pid": 9, "cwd": "/x",
                                                             "est": 3.0 * HL.GB, "recent": 3.0 * HL.GB, "settled": True,
                                                             "t0": time.time() - 9999}))
    ok, why = HL._fits(tmp_path, "places rulings helstrom")
    assert ok and "never measured" in why                     # 8.0 available - 0.45 owed - 1.0 reserve >= 1.2
    assert abs(HL.first_run_floor(tmp_path, "places rulings helstrom") / HL.GB - 1.2) < 0.01
    # it holds its turn: a later, measured, fitting waiter never passes it
    first = tmp_path / "queue" / "1-00000000000000000001-11"
    later = tmp_path / "queue" / "1-00000000000000000002-12"
    first.write_text(json.dumps({"kind": "places rulings helstrom", "pid": 11, "cwd": "/x"}))
    later.write_text(json.dumps({"kind": "place check helstrom", "pid": 12, "cwd": "/x"}))
    q = HL._entries(tmp_path, "queue")
    assert not HL.may_run(tmp_path, later, "place check helstrom", q, True, time.time())
    assert HL.may_run(tmp_path, first, "places rulings helstrom", q, True, time.time())
    # too little free for its family's peak: it waits, but never for "alone"
    monkeypatch.setattr(HL, "mem_available", lambda: 2.0 * HL.GB)
    assert not HL._fits(tmp_path, "places rulings helstrom")[0]

"""Heavy jobs are admitted by measured memory: one starts when its kind's expected peak fits in the memory free now,
else waits in arrival order (a priority job first) saying what it waits for; an unmeasured kind runs alone; each run's
peak becomes the kind's estimate; the lock is re-entrant within a process."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ("import sys,time\nfrom tools.places.heavy_lock import heavy_lock\n"
        "with heavy_lock(sys.argv[2]):\n    print('got',sys.argv[2],time.time(),flush=True)\n    time.sleep(float(sys.argv[1]))\n")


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


def test_jobs_start_as_their_memory_fits_in_turn_with_priority_first(tmp_path):
    lock = tmp_path / "locks" / "x.lock"
    d = lock.parent / "x.pool"
    d.mkdir(parents=True)
    (d / "estimates.json").write_text(json.dumps({"big": [6.0], "small": [1.0]}))
    # 10 GB available, 1 reserve: a 6 GB job runs; a second 6 GB job does not fit (its estimate is still owed)
    a = _run(lock, 15, "big", 10)
    assert a.stdout.readline().startswith("got big")
    s = _run(lock, 0, "small", 10)                     # 1 GB fits beside it at once
    assert s.communicate(timeout=120)[0].startswith("got small")
    c = _run(lock, 0, "big", 10)
    time.sleep(0.5)
    p = _run(lock, 0, "big", 10, prio=True)           # asked after c; the landing queue waits on it
    out_c, out_p = c.communicate(timeout=120)[0], p.communicate(timeout=120)[0]
    assert "heavy: waiting: big needs 6.0 GB, free" in out_c and "running: big pid" in out_c
    assert _got(out_p) <= _got(out_c)
    a.communicate(timeout=120)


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


def test_a_first_class_job_short_of_memory_asks_idle_look_daemons_to_quit(tmp_path):
    lock = tmp_path / "lock"
    from tools.places import heavy_lock as HL
    holder = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\nimport time\n"
                               "with heavy_lock('big'):\n    time.sleep(8)"], cwd=ROOT, env={**_env(lock, 6), "ARGONIA_HEAVY_TEST": "1"})
    time.sleep(2)
    first = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\n"
                              "with heavy_lock('big'):\n    pass"], cwd=ROOT,
                             env={**_env(lock, 6, prio=True), "ARGONIA_HEAVY_TEST": "1"})
    time.sleep(3)
    d = Path(str(lock)).parent / (Path(str(lock)).stem + ".pool")
    assert (d / HL.RELEASE).exists()
    holder.wait(30); first.wait(30)


def _q(d, prio, age_s, kind, pid):
    import time as _t
    f = d / "queue" / f"{prio}-{int((_t.time() - age_s) * 1e9):020d}-{pid}"
    f.write_text(json.dumps({"kind": kind, "pid": pid, "cwd": "/x"}))
    return f


def test_a_settled_daemon_is_charged_what_it_holds_and_small_jobs_pass_a_head_that_cannot_fit(tmp_path, monkeypatch):
    """2026-12-07 18:48: one look daemon holding 1.0 GB was charged its 4.9 GB peak; twelve jobs waited behind a head
    that could not fit, two 1 GB build_db among them."""
    from tools.places import heavy_lock as HL
    d = tmp_path
    for s in ("queue", "running"):
        (d / s).mkdir()
    (d / "estimates.json").write_text(json.dumps({"look daemon": [4.9], "seed-forms ArgoniaQuests": [4.6],
                                                  "build_db": [1.0]}))
    me = os.getpid()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 1.0 * HL.GB if pid == 1 else 0.0)   # the daemon holds 1 GB
    monkeypatch.setattr(HL, "mem_available", lambda: 5.6 * HL.GB)
    monkeypatch.setattr(HL, "tree_swap", lambda pid: 0.0)
    monkeypatch.setattr(HL, "RESERVE", 1.0 * HL.GB)
    run = d / "running" / "1-0-1"
    run.write_text(json.dumps({"kind": "look daemon", "pid": 1, "cwd": "/x", "est": 4.9 * HL.GB,
                               "t0": time.time() - 1800, "recent": 1.0 * HL.GB}))
    assert abs(HL.charge(json.loads(run.read_text())) / HL.GB - 1.15) < 0.01
    head = _q(d, "0", 30, "seed-forms ArgoniaQuests", me + 1)
    small = _q(d, "1", 20, "build_db", me + 2)
    q = HL._entries(d, "queue")
    # free 5.6 - 0.15 - 1.0 = 4.45: the 4.6 GB head cannot fit; the 1 GB build_db behind it runs
    assert not HL._fits(d, "seed-forms ArgoniaQuests")[0]
    assert HL.may_run(d, small, "build_db", q, HL._fits(d, "build_db")[0], time.time())
    # a first-class head passed for longer than its bound keeps the memory freed for itself
    head.unlink(); head = _q(d, "0", 200, "seed-forms ArgoniaQuests", me + 1)
    q = HL._entries(d, "queue")
    assert not HL.may_run(d, small, "build_db", q, True, time.time())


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
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 1.0 * HL.GB)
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
                               "with heavy_lock('big'):\n    time.sleep(6)"], cwd=ROOT, env=_env(lock, 7))
    time.sleep(1.5)
    low = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\n"
                            "with heavy_lock('small'):\n    pass"], cwd=ROOT, env=env)
    time.sleep(4)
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


def test_the_background_class_never_passes_a_waiting_job(tmp_path, monkeypatch):
    """2026-12-08: the shared test's jobs ran at the top class while fixing agents queued 18 to 27 minutes to look.
    While cards are being fixed the test runs at class 3: memory only when no other job waits."""
    from tools.places import heavy_lock as HL
    for s in ("queue", "running"):
        (tmp_path / s).mkdir()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "world_free", lambda d, t, e, q: (True, ""))
    monkeypatch.setattr(HL, "_admissible", lambda d, f, e, q: False)
    bg = tmp_path / "queue" / "3-00000000000000000002-2"
    fix = tmp_path / "queue" / "1-00000000000000000001-1"
    for f, k in ((bg, "questcheck ArgoniaQuests"), (fix, "look daemon helstrom")):
        f.write_text(json.dumps({"kind": k, "pid": int(f.name.split("-")[-1]), "cwd": "/x"}))
    q = HL._entries(tmp_path, "queue")
    assert not HL.may_run(tmp_path, bg, "questcheck ArgoniaQuests", q, True, time.time())
    fix.unlink()
    assert HL.may_run(tmp_path, bg, "questcheck ArgoniaQuests", HL._entries(tmp_path, "queue"), True, time.time())


def test_the_shared_test_takes_the_background_class_unless_the_update_waits_on_it():
    s = (ROOT / "tooling/ready_build.sh").read_text()
    assert 'export ARGONIA_HEAVY_PRIORITY=3' in s and "READY_FINAL" in s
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
        page = os.sysconf("SC_PAGE_SIZE")
        own = int(open(f"/proc/{os.getpid()}/statm").read().split()[1]) * page
        kids = int(open(f"/proc/{kid.pid}/statm").read().split()[1]) * page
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


def test_a_daemons_charge_is_never_under_what_it_holds():
    """2026-12-08 13:29: jal-veesa's daemon charged 1.1 GB held 2.8, Helstrom's charged 3.5 held 4.1 (the charge took
    the smaller of its estimate and its holding); the machine went into swap."""
    from tools.places import heavy_lock as HL
    g = HL.GB
    e = {"kind": "look daemon jal-veesa", "est": 1.1 * g, "recent": 2.8 * g, "t0": time.time()}
    assert HL.charge(e) >= 2.8 * g                      # loading, and holding more than its estimate
    e["settled"] = True
    assert abs(HL.charge(e) - 2.8 * g * HL.MARGIN) < 1  # loaded: what it holds and the margin
    e2 = {"kind": "look daemon helstrom", "est": 3.5 * g, "recent": 4.1 * g, "t0": time.time() - 9999}
    assert HL.charge(e2) >= 4.1 * g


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
    assert HL.LIGHT_GB["rulings"] == 0.2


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


def test_a_small_job_is_admitted_against_what_is_held_with_swap_behind_it(tmp_path, monkeypatch):
    """2026-12-10 14:50: 3.7 GB promised to running jobs' peaks lay idle while small steps waited, 8 GB of swap free."""
    HL, d = _pool(tmp_path, monkeypatch, mem_gb=4.0)
    _running(d, "1-0001-1", "place check helstrom", "read", 4.4)     # charged 4.4, holding nothing yet (tree_rss 0)
    HL.record(d, "small step", 1.0 * HL.GB)
    HL.record(d, "big step", 2.5 * HL.GB)
    monkeypatch.setenv("ARGONIA_HEAVY_SWAP_GB", "8")
    ok, why = HL._fits(d, "small step")
    assert ok and "small, admitted against what is held" in why    # 4.0 available - 1.0 reserve >= 1.15
    assert not HL._fits(d, "big step")[0]                            # a large one still waits for the owed growth
    monkeypatch.setenv("ARGONIA_HEAVY_SWAP_GB", "4")                  # too little swap behind the growth: it waits
    assert not HL._fits(d, "small step")[0]


def test_a_waiter_declaring_its_peak_sorts_and_shows_by_it(tmp_path, monkeypatch):
    """2026-12-10 20:06: the shared test, queued with its declared 0 GB, sorted as needing the whole machine and the
    status said "shared test was never measured ... its family's largest measured peak (9.1 GB)"."""
    from tools.places import heavy_lock as HL
    for s in ("queue", "running"):
        (tmp_path / s).mkdir()
    HL.record(tmp_path, "shared test helstrom", 9.1 * HL.GB)
    assert HL._need(tmp_path, {"kind": "shared test", "fixed": 0.0}) == 0.0
    assert HL._need(tmp_path, {"kind": "shared test"}) == float("inf")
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


def test_a_full_processor_holds_a_job_that_fits_for_memory_and_a_lone_job_still_runs(tmp_path, monkeypatch):
    """2026-12-15: load 28 to 45 on 4 cores for an hour while every job was admitted for memory. A job waits while the
    runnable tasks and the cores its kind keeps busy pass two per core; alone on the machine it runs."""
    from tools.places import heavy_lock as HL
    for sub in ("queue", "running"):
        (tmp_path / sub).mkdir()
    monkeypatch.setattr(HL, "_alive", lambda pid: True)
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 1.0 * HL.GB)
    monkeypatch.setattr(HL, "mem_available", lambda: 12.0 * HL.GB)
    monkeypatch.setattr(HL.os, "cpu_count", lambda: 4)
    HL.record(tmp_path, "places draft check helstrom", 2.0 * HL.GB, cores=1.5)
    assert HL.cpu_need(tmp_path, "places draft check helstrom") == 1.5
    assert HL.cpu_need(tmp_path, "never seen") == 1.0
    monkeypatch.setenv("ARGONIA_HEAVY_LOAD", "7.0")
    ok, why = HL._fits(tmp_path, "places draft check helstrom")
    assert ok and "alone" in why                                 # nothing charged runs: waiting makes no room
    (tmp_path / "running" / "1-0-9").write_text(json.dumps({"kind": "x", "pid": 9, "cwd": "/x", "est": 1.0 * HL.GB}))
    ok, why = HL._fits(tmp_path, "places draft check helstrom")
    assert not ok and "processors are full" in why              # 7 + 1.5 > 8
    monkeypatch.setenv("ARGONIA_HEAVY_LOAD", "6.0")
    assert HL._fits(tmp_path, "places draft check helstrom")[0]   # 6 + 1.5 <= 8
    e = json.loads((tmp_path / "estimates.json").read_text())
    assert e["_n"]["places draft check helstrom"] == 1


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
