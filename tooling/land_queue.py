#!/usr/bin/env python3
"""One landing at a time, in order: main never moves under a running landing's gate.

    tooling/land_queue.sh add [--place] <worktree>   queue a lane (--place: a place lane, landed by place_land.sh)
    tooling/land_queue.sh status                     the queue and the last results
    tooling/land_queue.sh wait <worktree>            block until that lane's landing has a result; exit as it did

`add` starts the one runner job (`land-queue` under tooling/job_guard.sh) unless it runs already; the runner lands
each queued lane in turn (tooling/lane_land.sh, or place_land.sh for a place lane) and goes on until the queue is
empty. A lane already queued is not queued twice. A refusal is logged with its line and the queue goes on.
"""
from __future__ import annotations

import fcntl
import json
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
QUEUE = STATE / "land-queue.json"      # {"queue": [{"wt", "place", "at"}], "running": {...}|None, "results": [...]}
JOB = "land-queue"


@contextmanager
def locked(write: bool = True):
    """The queue under its lock; a reader (`write=False`: wait, status) never rewrites it."""
    STATE.mkdir(parents=True, exist_ok=True)
    with open(STATE / "land-queue.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        d = json.loads(QUEUE.read_text()) if QUEUE.exists() else {}
        d.setdefault("queue", []), d.setdefault("results", [])
        yield d
        if write:
            tmp = QUEUE.with_suffix(".tmp")
            tmp.write_text(json.dumps(d, indent=1) + "\n")
            tmp.replace(QUEUE)


def main_tooling() -> Path:
    """The main tree's tooling/: the runner and the landings run from it, never from a lane's worktree, which its own
    landing removes."""
    r = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                       capture_output=True, text=True)
    main = Path(r.stdout.strip()).parent / "tooling" if r.returncode == 0 and r.stdout.strip() else HERE
    return main if (main / "land_queue.py").exists() else HERE


def _runner_alive(d: dict) -> bool:
    pid = (d.get("runner") or {}).get("pid")
    if not pid:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def add(wt: str, place: bool, start=None) -> str:
    wt = str(Path(wt).resolve())
    with locked() as d:
        if any(e["wt"] == wt for e in d["queue"]) or (d.get("running") or {}).get("wt") == wt:
            msg = f"already queued: {wt}"
        else:
            d["queue"].append({"wt": wt, "place": place, "at": time.strftime("%H:%M:%S")})
            msg = f"queued {wt} ({len(d['queue'])} in the queue)"
        alive = _runner_alive(d)
    if not alive:
        (start or _start)()
    return msg


def _start() -> None:
    t = main_tooling()
    subprocess.run(["bash", str(t / "job_guard.sh"), "run", JOB, "--", sys.executable, str(t / "land_queue.py"), "run"],
                   cwd=str(Path.home()), check=False, stdout=subprocess.DEVNULL)


def _land(e: dict) -> tuple[int, str]:
    t = main_tooling()
    if e["place"]:
        cmd, env = [str(t / "place_land.sh"), e["wt"]], {**os.environ, "PLACE_LAND_IN_JOB": "1"}
    else:
        cmd, env = [str(t / "lane_land.sh"), e["wt"]], dict(os.environ)
    env["ARGONIA_HEAVY_PRIORITY"] = "1"   # a heavy step of a landing goes ahead of every waiting job (heavy_lock.py)
    if os.environ.get("LAND_QUEUE_CMD"):   # tests: a stand-in for the landing
        cmd = [*os.environ["LAND_QUEUE_CMD"].split(), e["wt"]]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    sys.stdout.write(r.stdout), sys.stderr.write(r.stderr)
    last = [ln for ln in (r.stderr or r.stdout).splitlines() if ln.strip()]
    return r.returncode, (last[-1] if last else "")


def run() -> int:
    with locked() as d:
        if _runner_alive(d) and d["runner"]["pid"] != os.getpid():
            return 0
        d["runner"] = {"pid": os.getpid()}
        if d.get("running"):   # a runner died mid-landing: that lane goes first again (lane_land resumes)
            d["queue"].insert(0, d.pop("running"))
    while True:
        with locked() as d:
            if not d["queue"]:
                d["runner"], d["running"] = None, None
                return 0
            e = d["queue"].pop(0)
            d["running"] = e
        rc, line = _land(e)
        with locked() as d:
            d["running"] = None
            d["results"] = (d["results"] + [{**e, "rc": rc, "line": line, "done": time.strftime("%H:%M:%S")}])[-30:]


def _doing(pid: int) -> str:
    """What the runner is running now: its deepest child's command line, cut short."""
    cur = pid
    for _ in range(12):
        try:
            kids = Path(f"/proc/{cur}/task/{cur}/children").read_text().split()
        except OSError:
            break
        if not kids:
            break
        cur = int(kids[-1])
    try:
        cmd = Path(f"/proc/{cur}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
    except OSError:
        return "?"
    return (cmd[:100] or "?") if cur != pid else "between steps"


def status() -> int:
    dead = False
    with locked(write=False) as d:
        if d.get("running"):
            r = d["running"]
            if _runner_alive(d):
                print(f"landing: {r['wt']} since {r.get('at', '?')} (runner {d['runner']['pid']}: {_doing(d['runner']['pid'])})")
            else:   # a dead runner's stale line: the next add (or this) starts a runner, which lands it first again
                print(f"landing: {r['wt']} since {r.get('at', '?')}: its runner is DEAD; a runner is started again now")
                dead = True
        for e in d["queue"]:
            print(f"queued: {e['wt']}{' (place)' if e['place'] else ''} since {e['at']}")
        for r in d["results"][-10:]:
            print(f"{'landed' if r['rc'] == 0 else 'REFUSED'} {r['done']}: {r['wt']}  {r['line']}")
    if dead:
        _start()
    return 0


def wait(wt: str, poll=None, every: float = 2.0) -> int:
    """Block until wt's landing has a result (landed or refused), then print its line and exit as it did. The queue
    itself is read every few seconds, never the runner's job: the runner a lane's `add` started need not be the one
    job_guard last named, and a finished job's wait returns at once (a waiter then spun on the lock and starved the
    runner of it)."""
    wt = str(Path(wt).resolve())
    while True:
        with locked(write=False) as d:
            pending = any(e["wt"] == wt for e in d["queue"]) or (d.get("running") or {}).get("wt") == wt
            res = [r for r in d["results"] if r["wt"] == wt]
            dead = pending and not _runner_alive(d)
        if dead:
            _start()
        if not pending:
            if not res:
                print(f"not queued: {wt}")
                return 2
            print(("landed: " if res[-1]["rc"] == 0 else "REFUSED: ") + res[-1]["line"])
            return res[-1]["rc"]
        (poll or (lambda: time.sleep(every)))()


def main(argv: list[str]) -> int:
    if argv[:1] == ["add"] and len(argv) in (2, 3):
        place = "--place" in argv
        print(add([a for a in argv[1:] if a != "--place"][0], place))
        return 0
    if argv[:1] == ["run"]:
        return run()
    if argv[:1] == ["status"]:
        return status()
    if argv[:1] == ["wait"] and len(argv) == 2:
        return wait(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
