#!/usr/bin/env python3
"""Keep the build VM's CPU above the owner's idle-stop alarm (at or under 3% for 30 minutes) while a job_guard job is
alive, so a long wait (an AWS snapshot, a game-machine job) is never cut off. With no live job it uses no CPU and the
alarm stops the VM as the owner set it. It spins only when the machine's own measured use over the last half minute
is under twice the alarm's line: a machine already busy needs no help to stay awake (2026-12-15: it took 27% of a
core all day while 13 lanes kept the load at 28 to 45, because some job_guard job was always alive). A job alive more than MAX_HOURS no longer counts, so a hung job cannot keep
the VM up for ever. Run by argonia-keep-busy.service; the alarm itself is never touched (owner, 2026-11-07)."""
import os, time
from pathlib import Path

JOBS = Path(os.environ.get("JOBS_DIR", Path.home() / ".argonia/jobs"))
MAX_HOURS = float(os.environ.get("KEEP_BUSY_MAX_HOURS", "6"))
DUTY = 0.3  # busy share of one core: 30% of one of 4 vCPUs is about 7.5% of the machine
ALARM_PCT = 3.0   # the owner's idle-stop alarm: average CPU at or under 3% for 30 minutes (never touched here)


def _stat() -> tuple[int, int]:
    f = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    return sum(f[:8]), f[3] + (f[4] if len(f) > 4 else 0)


def machine_pct(a: tuple[int, int], b: tuple[int, int]) -> float:
    """The whole machine's busy share between two /proc/stat reads, in percent."""
    dt = b[0] - a[0]
    return 0.0 if dt <= 0 else 100.0 * (dt - (b[1] - a[1])) / dt


def live_job() -> bool:
    now = time.time()
    for pid_file in JOBS.glob("*.pid"):
        try:
            pid = int(pid_file.read_text().strip())
            os.kill(pid, 0)
        except (ValueError, OSError):
            continue
        if now - pid_file.stat().st_mtime < MAX_HOURS * 3600:
            return True
    return False


def main() -> None:
    """Window by window (30 s): spin through the next window when the last one's use by everything else was under
    twice the alarm's line and a job is alive; else sleep through it."""
    prev, mine, quiet = _stat(), time.process_time(), False
    while True:
        end = time.time() + 30
        if quiet and live_job():
            while time.time() < end:
                t = time.time() + DUTY
                while time.time() < t:
                    pass
                time.sleep(1 - DUTY)
        else:
            time.sleep(30)
        now = _stat()
        own = time.process_time() - mine   # its own spin is no other work: left out of the machine's use
        span = max((now[0] - prev[0]) / os.sysconf("SC_CLK_TCK"), 1.0)   # cpu-seconds of every core in the window
        quiet = machine_pct(prev, now) - 100.0 * own / span < 2 * ALARM_PCT
        prev, mine = now, time.process_time()


if __name__ == "__main__":
    main()
