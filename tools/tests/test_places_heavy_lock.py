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


def _env(lock, mem, prio=False):
    env = {**os.environ, "ARGONIA_PLACES_LOCK_FILE": str(lock), "ARGONIA_HEAVY_MEM_GB": str(mem),
           "ARGONIA_HEAVY_RESERVE_GB": "1", "ARGONIA_HEAVY_PRIORITY": "1" if prio else "0",
           "ARGONIA_HEAVY_OWN": "1"}   # this checkout's rule under test, never the main tree's copy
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


def test_a_job_larger_than_the_free_memory_runs_when_it_is_alone(tmp_path):
    lock = tmp_path / "locks" / "z.lock"
    d = lock.parent / "z.pool"
    d.mkdir(parents=True)
    (d / "estimates.json").write_text(json.dumps({"huge": [50.0]}))
    out = _run(lock, 0, "huge", 4).communicate(timeout=120)[0]
    assert out.startswith("got huge")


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


def test_a_charge_is_the_largest_peak_ever_seen_for_the_kind(tmp_path):
    """2026-12-07 23:12: Helstrom's draft was charged 0.8 GB (a median over camps' runs) while it held 2.5 GB."""
    from tools.places import heavy_lock as HL
    for gb in (3.7, 0.8, 0.9, 0.8, 0.8, 0.9):
        HL.record(tmp_path, "places draft check helstrom", gb * HL.GB)
    assert abs(HL.estimate(tmp_path, "places draft check helstrom") / HL.GB - 3.7) < 0.01   # never lowered
    assert abs(HL.estimate(tmp_path, "places draft check jal-veesa") / HL.GB - 3.7) < 0.01  # a new place: its verb's largest


def test_every_heavy_entry_point_takes_the_lock():
    """A verb of tools.places that runs our dotnet tools or opens a scene goes through the admission, whoever calls
    it (23:12: the shared test's bundle extract, 5.1 GB, and a footing check ran outside it)."""
    import re
    root = ROOT / "tools/places"
    from tools.places import __main__ as M
    missing = []
    for f in sorted(root.glob("*.py")):
        src = f.read_text()
        if "\ndef main(" not in src or not re.search(r"ArgoniaPlaces|Scene\(|dotnet", src):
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
    # a kind with no run takes the largest measured of its family, else of any kind
    assert abs(HL.estimate(tmp_path, "questform-read ArgoniaQuests") / HL.GB - 2.1) < 0.01
    assert abs(HL.estimate(tmp_path, "placecheck ArgoniaQuests") / HL.GB - 4.6) < 0.01
    HL.record(tmp_path, "questform-read ArgoniaQuests", 2.0 * HL.GB)
    assert abs(HL.estimate(tmp_path, "questform-read ArgoniaQuests") / HL.GB - 2.0) < 0.01   # never above its largest run


def test_a_kinds_heap_bound_is_its_measured_estimate_and_a_quarter_never_a_round_number(tmp_path):
    lock = tmp_path / "lock"
    env = {**_env(lock, 16), "ARGONIA_HEAVY_OWN": "1"}
    from tools.places import heavy_lock as hl
    out = lambda k: subprocess.run([sys.executable, "-m", "tools.places.heavy_lock", "bound", "--kind", k], cwd=ROOT, env=env,
                                   capture_output=True, text=True).stdout.strip()
    assert out("seed-forms Probe") == ""   # nothing measured: no bound (plugin.sh keeps its default)
    old = os.environ.get("ARGONIA_PLACES_LOCK_FILE")
    os.environ["ARGONIA_PLACES_LOCK_FILE"] = str(lock)
    try:
        d = hl.lock_dir(); d.mkdir(parents=True, exist_ok=True)
        hl.record(d, "seed-forms ArgoniaScenes", 2.0 * hl.GB)
    finally:
        os.environ.pop("ARGONIA_PLACES_LOCK_FILE") if old is None else os.environ.__setitem__("ARGONIA_PLACES_LOCK_FILE", old)
    assert out("seed-forms ArgoniaScenes") == hex(int(2.0 * hl.GB * hl.HEAP_HEADROOM))


def test_a_caller_that_knows_its_runs_peak_is_admitted_for_the_larger(tmp_path, monkeypatch):
    """A world rebuild gives its largest stale stage's measured peak; a smaller earlier run's peak never under-admits it."""
    from tools.places import heavy_lock as HL
    monkeypatch.setattr(HL, "EXPECT", {})
    (tmp_path / "estimates.json").write_text(json.dumps({"world rebuild": [1.0, 1.0, 1.0]}))
    assert abs(HL.estimate(tmp_path, "world rebuild") / HL.GB - 1.0) < 0.01
    HL.EXPECT["world rebuild"] = 6.5
    assert abs(HL.estimate(tmp_path, "world rebuild") / HL.GB - 6.5) < 0.01
    HL.EXPECT["world rebuild"] = 0.5
    assert abs(HL.estimate(tmp_path, "world rebuild") / HL.GB - 1.0) < 0.01


def test_a_first_class_job_short_of_memory_asks_idle_look_daemons_to_quit(tmp_path):
    lock = tmp_path / "lock"
    from tools.places import heavy_lock as HL
    holder = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\nimport time\n"
                               "with heavy_lock('big'):\n    time.sleep(8)"], cwd=ROOT, env={**_env(lock, 6), "ARGONIA_HEAVY_OWN": "1"})
    time.sleep(2)
    first = subprocess.Popen([sys.executable, "-c", "from tools.places.heavy_lock import heavy_lock\n"
                              "with heavy_lock('big'):\n    pass"], cwd=ROOT,
                             env={**_env(lock, 6, prio=True), "ARGONIA_HEAVY_OWN": "1"})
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
    monkeypatch.setattr(HL, "tree_rss", lambda pid: 1.0 * HL.GB)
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
    assert abs(HL.estimate(tmp_path, "place build plan jal-veesa") / HL.GB - 6.0) < 0.01   # unmeasured: the step's largest
    assert B.tool_kind(("plan", "helstrom", "--fast")) == "place build plan helstrom"
    assert B.tool_kind(("write", "out/places/shards/helstrom/plan.json")) == "place build write"


def test_a_job_that_must_not_wait_is_refused_at_once(tmp_path, monkeypatch):
    """A caller holding another lock (the world rebuild holding the world) asks once and is told at once."""
    import pytest
    from tools.places import heavy_lock as HL
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "h.lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    monkeypatch.setattr(HL, "mem_available", lambda: 0.5 * HL.GB)
    (tmp_path / "h.pool" / "running").mkdir(parents=True)
    (tmp_path / "h.pool" / "running" / "1-0-1").write_text(json.dumps({"kind": "place build", "pid": os.getpid(), "cwd": ".", "est": 9 * HL.GB}))
    t = time.time()
    with pytest.raises(BlockingIOError):
        HL.acquire("world rebuild", wait=False)
    assert time.time() - t < 5
