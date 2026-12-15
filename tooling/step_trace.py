#!/usr/bin/env python3
"""Where a pass's wall seconds went, command by command.

places_deploy.sh writes one line a shell command when ARGONIA_STEP_TRACE names a file (bash's own trace: the time
the command started, its script line, its text); the shared test sets it for every pass, beside the run's log.

    step_trace.py TRACE [N]     the N (default 25) script lines that took the most wall time, with how often each ran
    step_trace.py --json TRACE [N]   the same as a JSON list (tooling/run_summary.py keeps it in the run's row)

A command's time is the time until the next command starts, so a line that starts a child script is charged the
whole child. Wall seconds stretch with the machine's load: read them beside the part's processor seconds.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

LINE = re.compile(r"^\++ (\d+\.\d+) (\S+:\d+) (.*)")


def slowest(trace: Path, n: int = 25) -> list[dict]:
    rows = []
    for ln in trace.read_text(errors="replace").splitlines():
        m = LINE.match(ln)
        if m:
            rows.append((float(m.group(1)), m.group(2), m.group(3)))
    took: dict[str, float] = defaultdict(float)
    runs: dict[str, int] = defaultdict(int)
    text: dict[str, str] = {}
    for (t, at, cmd), nxt in zip(rows, rows[1:]):
        d = nxt[0] - t
        took[at] += d
        runs[at] += 1
        if at not in text or d > text[at][0]:
            text[at] = (d, cmd)
    out = [{"at": at, "wall": round(s, 1), "runs": runs[at], "cmd": text[at][1][:120]}
           for at, s in sorted(took.items(), key=lambda kv: -kv[1])[:n]]
    return [r for r in out if r["wall"] >= 0.5]


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = argv[:1] == ["--json"]
    argv = argv[1:] if as_json else argv
    if not argv:
        print(__doc__)
        return 2
    rows = slowest(Path(argv[0]), int(argv[1]) if len(argv) > 1 else 25)
    if as_json:
        print(json.dumps(rows))
    else:
        for r in rows:
            print(f"{r['wall']:8.1f} s  {r['runs']:4d}x  {r['at']:28s} {r['cmd']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
