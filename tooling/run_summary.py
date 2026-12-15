#!/usr/bin/env python3
"""One line a shared-test run, kept beside the run logs and never rotated (the logs keep the newest eight): its commit,
start, seconds, seconds waiting for memory, its kind of change, each part of the pass with its wall and processor
seconds, each step that ran and the inputs that moved, and its verdict. The projection tick and the 20-minute tick
(tooling/tick_readings.py, duty `shared test`) measure from it.

    run_summary.py LOG COMMIT START_EPOCH VERDICT     appends to $ARGONIA_STATE/shared-test-runs.jsonl
    run_summary.py --over [SINCE_EPOCH]               each run since then over its kind's expected seconds
                                                      (tooling/shared_test_expected.json), with the part that cost most
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

EXPECTED = Path(__file__).with_name("shared_test_expected.json")
OVER = 1.5   # a run is flagged past this many times its kind's expected processor seconds (wall when it has none)


def state() -> Path:
    return Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia" / "state")


def kind(remade: list[dict], verdict: str) -> str:
    """The kind of change a run judged, from what it remade: the heaviest thing names it."""
    if "carried" in verdict:
        return "nothing a pass reads"
    steps = {r["step"] for r in remade}
    places = next((r["why"] for r in remade if r["step"] == "places"), "")
    if len(places.split()) > 2:
        return "every place (a tool's declared version, or the world)"
    if "helstrom" in places.split():
        return "helstrom"
    if places:
        return "one small place"
    if "argonia" in steps:
        return "a plugin record"
    if steps & {"scenes", "quests"}:
        return "a quest"
    return "a tool, nothing remade"


def summary(log: Path, commit: str, start: float, verdict: str, steps_log: Path | None = None) -> dict:
    text = log.read_text(errors="replace") if log.exists() else ""
    waits = sum(int(m) for m in re.findall(r"of them (\d+) s waiting for memory", text))
    remade = []
    m = re.search(r"refreshing first: (.+(?:\n[a-z0-9][a-z0-9-]*$)*)", text, re.M)   # one place a line after the first
    if m:
        remade.append({"step": "places", "why": " ".join(m.group(1).split())[:400]})
    for step, n, what in re.findall(r"^([\w-]+): stale: (\d+) input\(s\) moved: (.+)$", text, re.M):
        remade.append({"step": step, "why": f"{n} inputs moved: {what.strip()[:200]}"})
    # each part of the pass as places_deploy.sh timed it: wall, waiting for memory, processor
    parts = [{"part": n, "wall": int(w), "wait": int(q or 0), **({"cpu": int(c)} if c else {})}
             for n, w, q, c in re.findall(r"^-- (.+?): (\d+) s(?:, of them (\d+) s waiting for memory)?(?:, (\d+) s of processor)?", text, re.M)]
    rows = []
    if steps_log and steps_log.exists():
        for ln in steps_log.read_text().splitlines():
            try:
                rows.append(json.loads(ln))
            except ValueError:
                pass
    ran = [r for r in rows if r.get("ran")]
    cpu = sum(p.get("cpu", 0) for p in parts) or round(sum(r.get("cpu", 0) for r in ran))
    # the script lines that took the most wall time (tooling/step_trace.py over the pass's trace)
    slow = []
    tr = os.environ.get("ARGONIA_STEP_TRACE")
    if tr and Path(tr).exists():
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import step_trace
            slow = step_trace.slowest(Path(tr), 6)
        except Exception:   # a reading, never a reason to lose the run's row
            slow = []
    return {"commit": commit[:9], "start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)),
            "seconds": int(time.time() - start), "waited_s": waits, "cpu_s": cpu, "kind": kind(remade, verdict),
            "remade": remade, "parts": parts, "steps_ran": [{k: r[k] for k in ("step", "wall", "cpu", "why") if k in r} for r in ran],
            "steps_kept": sum(1 for r in rows if not r.get("ran")), "slowest": slow,
            "unmoved": [r["step"] for r in ran if not r.get("why")], "verdict": verdict}


def over(since: float = 0.0, runs: Path | None = None, expected: Path = EXPECTED) -> list[str]:
    """Each run since `since` over its kind's expected time, with the part that cost most; and each step that ran
    though none of its inputs had moved."""
    runs = runs or state() / "shared-test-runs.jsonl"
    try:
        exp = json.loads(expected.read_text())
    except (OSError, ValueError):
        exp = {}
    out = []
    for ln in runs.read_text().splitlines() if runs.exists() else []:
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if time.mktime(time.strptime(r["start"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone < since:
            continue
        for s in r.get("unmoved", []):
            out.append(f"shared test {r['commit']}: step {s} ran though none of its inputs had moved")
        e = exp.get(r.get("kind", ""))
        if not e:
            continue
        got, want, unit = (r["cpu_s"], e["cpu_s"], "processor") if r.get("cpu_s") and e.get("cpu_s") \
            else (r["seconds"] - r.get("waited_s", 0), e["seconds"], "wall")
        if got > want * OVER:
            worst = max(r.get("parts") or [{"part": "?", "wall": 0}], key=lambda p: p.get("cpu", p.get("wall", 0)))
            out.append(f"shared test {r['commit']} ({r['kind']}): {got} s of {unit} against {want} s expected; "
                       f"most in `{worst['part']}` ({worst.get('cpu', worst.get('wall'))} s); "
                       f"{r['seconds']} s in all, {r.get('waited_s', 0)} s waiting for memory")
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--over"]:
        got = over(float(argv[1]) if len(argv) > 1 else 0.0)
        print("\n".join(got) or "shared test: no run over its kind's expected time")
        return 1 if got else 0
    if len(argv) != 4:
        print(__doc__)
        return 2
    sl = os.environ.get("ARGONIA_STEPS_LOG")
    row = summary(Path(argv[0]), argv[1], float(argv[2]), argv[3], Path(sl) if sl else None)
    f = state() / "shared-test-runs.jsonl"
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a") as h:
        h.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
