#!/usr/bin/env python3
"""The tick's evidence: every job of the last hours with its result, how long it ran, how long it waited for a heavy
slot, and what the kernel killed. A lane that committed lately may still be losing most of its time here.

    python3 tooling/tick_jobs.py [hours]      (default 3)
    python3 tooling/tick_jobs.py --lost       work whose result was not used, by cause (tooling/lost_work.py)

Read it for: the same step failing again and again (a family with several non-zero results); a job with no result
that is not alive (killed: see the kernel lines); long waits against short runs (the queue is too tight) or kills
(it is too loose, or a step needs too much memory); one step run many times where one batch would do.
"""
import collections
from pathlib import Path
import glob
import os
import re
import subprocess
import sys
import time

JOBS = os.path.expanduser("~/.argonia/jobs")
if sys.argv[1:2] == ["--lost"]:   # the tick's "Lost work": runs and updates whose result was not used, by cause
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import lost_work
    print(lost_work.report())
    sys.exit(0)
hours = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
now = time.time()
rows = {}
for cmdf in glob.glob(f"{JOBS}/*.cmd"):
    n = os.path.basename(cmdf)[:-4]
    start = os.path.getmtime(cmdf)
    if now - start > hours * 3600:
        continue
    rcf, logf, pidf = (f"{JOBS}/{n}.{x}" for x in ("rc", "log", "pid"))
    rc = open(rcf).read().strip() if os.path.exists(rcf) else None
    pid = open(pidf).read().strip() if os.path.exists(pidf) else ""
    alive = bool(pid) and os.path.exists(f"/proc/{pid}")
    end = os.path.getmtime(rcf) if rc is not None else (now if alive else os.path.getmtime(logf) if os.path.exists(logf) else start)
    text = open(logf, errors="ignore").read() if os.path.exists(logf) else ""
    wait = sum(int(x) for x in re.findall(r"heavy: (?:slot \d+|the one big-memory slot) after (\d+)s", text))
    cmd = open(cmdf, "rb").read().replace(b"\0", b" ").decode(errors="ignore")
    rows[n] = (start, rc if rc is not None else ("run" if alive else "KILLED?"), int(end - start), wait, cmd[:64])
print(f"{'job':24}{'result':>8}{'secs':>7}{'wait':>6}  command")
for n, (st, rc, secs, wait, cmd) in sorted(rows.items(), key=lambda kv: kv[1][0]):
    print(f"{n[:24]:24}{rc:>8}{secs:>7}{wait:>6}  {cmd}")
bad = collections.Counter(re.sub(r"[-_]?\d+[a-z]?$", "", n) for n, r in rows.items() if r[1] not in ("0", "run"))
print("\nnot green, by family:", dict(bad) or "none")
print(f"waiting for a slot: {sum(r[3] for r in rows.values())} s; running: {sum(r[2] for r in rows.values())} s")
# the reds whose lesson a skill still owes (tooling/red_lesson.py owed lists them)
_rl = Path(__file__).resolve().parents[1] / "docs/red-lessons.jsonl"
sys.path.insert(0, str(_rl.parents[1] / "tooling"))
import ledgers  # noqa: E402
_owed = [ln for ln in (ledgers.single(str(_rl), _rl.read_text().splitlines()) if _rl.exists() else []) if '"state": "owed"' in ln]
print(f"red lessons owed: {len(_owed)} ({sum(1 for ln in _owed if '\"green_sha\": null' not in ln)} cured without their lesson)")
try:
    k = subprocess.run("sudo -n dmesg -T | grep -i 'Killed process' | tail -5", shell=True, capture_output=True, text=True).stdout
    print("\nkilled by the kernel for memory (latest):\n" + (k.strip() or "none"))
except Exception:
    pass
m = open("/proc/meminfo").read()
g = lambda k: int(re.search(rf"{k}:\s+(\d+)", m).group(1)) // 1024
print(f"\nmemory available {g('MemAvailable')} MB, swap free {g('SwapFree')} of {g('SwapTotal')} MB, load {os.getloadavg()[0]:.1f}")
try:   # the heavy queue: stalled (the oldest waiter past ten minutes with the processor idle) or in a cycle, said here
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from tools.places import heavy_lock as _HL
    _d = _HL.lock_dir()
    _q = _HL._entries(_d, "queue") if (_d / "queue").is_dir() else []
    for _ln in [_HL.stalled(_d)] + (_HL.cycles(_d, _q, time.time()) if hasattr(_HL, "cycles") else []):
        if _ln:
            print(_ln.upper() if _ln.startswith("queue cycle") else _ln)
except Exception as _e:   # the tick's other readings never wait on this one
    print(f"heavy queue: not read ({_e})")
vm = {k: int(v) for k, v in (ln.split() for ln in open("/proc/vmstat")) if k in ("pswpin", "pswpout")}
time.sleep(1)
vm2 = {k: int(v) for k, v in (ln.split() for ln in open("/proc/vmstat")) if k in ("pswpin", "pswpout")}
print(f"swap in use {g('SwapTotal') - g('SwapFree')} of {g('SwapTotal')} MB; swapping {vm2['pswpin'] - vm['pswpin']} pages "
      f"in and {vm2['pswpout'] - vm['pswpout']} out a second (healthy: 0); load {os.getloadavg()[0]:.1f} on {os.cpu_count()} cores")
# the notices that wake no one (level_main, finalise, landings): the tick reads the ones of these hours
NOTICES = os.path.expanduser("~/.argonia/state/notices.jsonl")
if os.path.exists(NOTICES):
    import json
    cut = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - hours * 3600))
    got = []
    for ln in open(NOTICES, errors="ignore"):
        try:
            d = json.loads(ln)
        except ValueError:
            continue
        if d.get("at", "") >= cut:
            got.append(f"{d['at']} {d.get('by', '?')}: {d.get('what', '')}")
    print("\nnotices (they wake no one; act on each):\n" + ("\n".join(got[-20:]) or "none"))
