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
           "ARGONIA_HEAVY_RESERVE_GB": "1", "ARGONIA_HEAVY_PRIORITY": "1" if prio else "0"}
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


def test_an_estimate_follows_a_cure_within_three_runs(tmp_path):
    from tools.places import heavy_lock as HL
    d = tmp_path
    (d / "estimates.json").write_text(json.dumps({"seed": [7.7, 4.7, 4.9, 4.6]}))
    assert abs(HL.estimate(d, "seed") / HL.GB - 4.7 * 1.15) < 0.01


def test_a_new_builder_starts_its_estimate_afresh(tmp_path, monkeypatch):
    from tools.places import heavy_lock as HL
    monkeypatch.setenv("ARGONIA_HEAVY_CODE", "old")
    HL.record(tmp_path, "seed-forms X", 7.7 * HL.GB)
    monkeypatch.setenv("ARGONIA_HEAVY_CODE", "new")
    assert HL.estimate(tmp_path, "seed-forms X") is None            # no seed estimate: the first run of it runs alone
    HL.record(tmp_path, "seed-forms X", 2.0 * HL.GB)
    assert abs(HL.estimate(tmp_path, "seed-forms X") / HL.GB - 2.0) < 0.01   # never above its largest run


def test_a_kinds_heap_bound_is_its_measured_estimate_and_a_quarter_never_a_round_number(tmp_path):
    lock = tmp_path / "lock"
    env = {**_env(lock, 16), "ARGONIA_HEAVY_OWN": "1"}
    from tools.places import heavy_lock as hl
    kind = "seed-forms Probe"
    out = lambda k: subprocess.run([sys.executable, "-m", "tools.places.heavy_lock", "bound", "--kind", k], cwd=ROOT, env=env,
                                   capture_output=True, text=True).stdout.strip()
    assert out(kind) == ""   # never measured, no seed: no bound (plugin.sh keeps its default)
    assert out("seed-forms ArgoniaScenes") == hex(int(hl.SEED_GB["seed-forms ArgoniaScenes"] * hl.GB * hl.HEAP_HEADROOM))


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
