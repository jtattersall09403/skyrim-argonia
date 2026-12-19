#!/usr/bin/env python3
"""The second-red ledger: every red lane check of a lane (tooling/land_gate.py) is a row, with its cause class; a lane's
second red of a day is owed, and the tick readings print it as OWED until the lead accepts it with what stops a repeat.

    python3 tooling/lane_reds.py owed                 the lanes red twice or more today, unaccepted (exit 1 if any)
    python3 tooling/lane_reds.py accept <lane> --why "<what in a tool or skill now stops this class>"

Cause classes: `main moved` (a rebase or a world run the branch lacks), `tool` (a step stopped at its budget or
crashed), `own work found late` (a check found the lane's own fault only at the lane check: the narrow command after
each hand change, tools/places/lanecheck.py, should have shown it at once).
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state"))
LEDGER = "lane-reds.jsonl"


def cause(steps: list[str]) -> str:
    if any(s.startswith("rebase first") for s in steps):
        return "main moved"
    if any("stopped at its budget" in s for s in steps) or not steps:
        return "tool"
    return "own work found late"


def rows(state: Path = STATE) -> list[dict]:
    f = state / LEDGER
    out = []
    for ln in f.read_text().splitlines() if f.exists() else []:
        try:
            out.append(json.loads(ln))
        except ValueError:
            continue
    return out


def record(lane: str, steps: list[str], state: Path = STATE, now: float | None = None) -> dict:
    now = time.time() if now is None else now
    day = time.strftime("%Y-%m-%d", time.localtime(now))
    n = 1 + sum(1 for r in rows(state) if r.get("lane") == lane and r.get("day") == day and r.get("kind") != "accept")
    row = {"lane": lane, "day": day, "at": time.strftime("%H:%M", time.localtime(now)), "steps": list(steps),
           "cause": cause(list(steps)), "n": n}
    state.mkdir(parents=True, exist_ok=True)
    with (state / LEDGER).open("a") as fh:
        fh.write(json.dumps(row) + "\n")
    if n >= 2:
        print(f"lane reds: {lane}: red lane check number {n} today ({row['cause']}): written as owed for the tick; "
              "the cure is the change that stops this class, not another attempt", flush=True)
    return row


def owed(state: Path = STATE, now: float | None = None) -> list[str]:
    now = time.time() if now is None else now
    day = time.strftime("%Y-%m-%d", time.localtime(now))
    rs = [r for r in rows(state) if r.get("day") == day]
    accepted = {r["lane"] for r in rs if r.get("kind") == "accept"}
    out = []
    for lane in sorted({r["lane"] for r in rs if r.get("kind") != "accept" and r.get("n", 1) >= 2} - accepted):
        mine = [r for r in rs if r.get("lane") == lane and r.get("kind") != "accept"]
        causes = ", ".join(f"{r['at']} {r['cause']}: {'; '.join(r['steps'])[:80]}" for r in mine)
        out.append(f"{lane}: {len(mine)} red lane checks today ({causes}): find what let each through and change the "
                   f"tool or skill (lane_reds.py accept {lane} --why ...)")
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["owed"]:
        o = owed()
        print("\n".join(o) if o else "lane reds: no lane red twice today")
        return 1 if o else 0
    if argv[:1] == ["accept"] and len(argv) >= 4 and argv[2] == "--why":
        with (STATE / LEDGER).open("a") as fh:
            fh.write(json.dumps({"lane": argv[1], "day": time.strftime("%Y-%m-%d"), "kind": "accept",
                                 "why": " ".join(argv[3:])}) + "\n")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
