"""The machine's measured processor room: how many cores are busy now, and whether one more job fits.

Every limit on how many jobs run at once is this measurement, never a fixed count (owner, 2026-12-07).

    busy_cores()  two reads of the `cpu` line of /proc/stat a moment apart: (busy delta / total delta) * cpu count,
                  busy being total less idle and iowait. ARGONIA_BUSY_CORES overrides it (tests).
    fits(reserved, need)  busy now, plus `reserved` (cores promised to jobs admitted a moment ago whose use does not
                  yet show in the sample), plus `need`, is within the cores the machine has.
"""
from __future__ import annotations

import os
import time


def _read() -> tuple[int, int]:
    f = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    idle = f[3] + (f[4] if len(f) > 4 else 0)   # idle and iowait
    return sum(f[:8]), idle


def busy_cores(sample_s: float = 0.3) -> float:
    if os.environ.get("ARGONIA_BUSY_CORES") not in (None, ""):
        return float(os.environ["ARGONIA_BUSY_CORES"])
    t0, i0 = _read()
    time.sleep(sample_s)
    t1, i1 = _read()
    dt = t1 - t0
    return 0.0 if dt <= 0 else max(0.0, (dt - (i1 - i0)) / dt) * (os.cpu_count() or 1)


def fits(reserved: float, need: float = 1.0) -> bool:
    return busy_cores() + reserved + need <= (os.cpu_count() or 1)
