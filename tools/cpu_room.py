"""The machine's measured processor room: how many cores are busy now, and whether one more job fits.

Every limit on how many jobs run at once is this measurement, never a fixed count (owner, 2026-12-07).

    busy_cores()  two reads of the `cpu` line of /proc/stat a moment apart: (busy delta / total delta) * cpu count,
                  busy being total less idle and iowait. ARGONIA_BUSY_CORES overrides it (tests).
    busy_cores(nice_free=True)  the same, the time spent in niced work (nice > 0) counted as free: a job at the normal
                  priority is given the processors before niced work (a render an agent waits on beside niced batch jobs)
    fits(reserved, need)  busy now, plus `reserved` (cores promised to jobs admitted a moment ago whose use does not
                  yet show in the sample), plus `need`, is within the cores the machine has.
"""
from __future__ import annotations

import os
import time


def _read(nice_free: bool = False) -> tuple[int, int]:
    f = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    idle = f[3] + (f[4] if len(f) > 4 else 0)   # idle and iowait
    if nice_free:
        idle += f[1]   # niced work yields to a job at the normal priority
    return sum(f[:8]), idle


def busy_cores(sample_s: float = 0.3, nice_free: bool = False) -> float:
    if os.environ.get("ARGONIA_BUSY_CORES") not in (None, ""):
        return float(os.environ["ARGONIA_BUSY_CORES"])
    t0, i0 = _read(nice_free)
    time.sleep(sample_s)
    t1, i1 = _read(nice_free)
    dt = t1 - t0
    return 0.0 if dt <= 0 else max(0.0, (dt - (i1 - i0)) / dt) * (os.cpu_count() or 1)


def fits(reserved: float, need: float = 1.0, nice_free: bool = False) -> bool:
    return busy_cores(nice_free=nice_free) + reserved + need <= (os.cpu_count() or 1)
