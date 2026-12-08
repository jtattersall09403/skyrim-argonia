#!/usr/bin/env python3
"""One line a shared-test run, kept beside the run logs and never rotated (the logs keep the newest eight): its commit,
start, seconds, seconds waiting for memory, each step remade and the inputs that moved, and its verdict. The
projection tick measures from it.

    run_summary.py LOG COMMIT START_EPOCH VERDICT     appends to $ARGONIA_STATE/shared-test-runs.jsonl
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path


def summary(log: Path, commit: str, start: float, verdict: str) -> dict:
    text = log.read_text(errors="replace") if log.exists() else ""
    waits = sum(int(m) for m in re.findall(r"of them (\d+) s waiting for memory", text))
    remade = []
    m = re.search(r"refreshing first: (.+)", text)
    if m:
        remade.append({"step": "places", "why": m.group(1).strip()[:200]})
    for step, n, what in re.findall(r"^(\w+): stale: (\d+) input\(s\) moved: (.+)$", text, re.M):
        remade.append({"step": step, "why": f"{n} inputs moved: {what.strip()[:200]}"})
    return {"commit": commit[:9], "start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)),
            "seconds": int(time.time() - start), "waited_s": waits, "remade": remade, "verdict": verdict}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 4:
        print(__doc__)
        return 2
    row = summary(Path(argv[0]), argv[1], float(argv[2]), argv[3])
    f = Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia" / "state") / "shared-test-runs.jsonl"
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a") as h:
        h.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
