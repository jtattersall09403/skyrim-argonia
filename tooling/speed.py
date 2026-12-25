#!/usr/bin/env python3
"""Where the machine's hours and the lanes' waiting went, by pattern: the tick's speed reading (tooling/tick.md).

    python3 tooling/speed.py [hours]       (default 6)

Each line is a pattern that makes work slower than it could be, never one job: a family of runs (its runs, processor
hours, one run's cost, the time its runs stood in the queue, the share that was the same command on the same files), one
step written again by several lanes, a lane's repeated round. Families are ranked by processor and queue hours together.
From the admission's logs (runs.jsonl, one row a run; waits.jsonl, one row an admission), the job logs, and the line
`Round: <step>: <minutes> min, <n> times: <what is the same each time>` of each lane's state file.
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
HEAVY = Path.home() / ".argonia" / "locks" / "heavy"
JOBS = Path.home() / ".argonia" / "jobs"
HOURS = 6.0
TOP, SHARED, ROUNDS = 6, 3, 4       # the families, shared steps and rounds printed
PART = 0.04                         # a family under this part of both the processor and the queue is none of the top


def places() -> set[str]:
    return {p.name for p in (REPO / "newworld" / "places").glob("*/")}


def family(kind: str, known: set[str]) -> str:
    """What a run is a run of, whatever place, lane or switches it was given."""
    w = kind.split()
    if not w:
        return kind
    if name := next((x for x in w[:3] if x.endswith((".py", ".sh"))), ""):
        return "pytest" if name.startswith("test_") else name
    if w[0] in ("look", "pytest"):
        return " ".join(w[:2]) if w[0] == "look" else w[0]
    w = " ".join([{"tools.places": "places", "place": "places"}.get(w[0], w[0].removeprefix("tools.").replace(".", " ") if w[0].startswith("tools.places.") else w[0]), *w[1:]]).split()
    words = []
    for x in w[1:]:
        if x.startswith("-") or x in known or not re.fullmatch(r"[a-z][a-z_-]*", x):
            break
        words.append(x)
    return " ".join([w[0], *words[:2]])


def script_lane(kind: str) -> tuple[str, str] | None:
    """(the script, the lane whose scratch folder it lies in)."""
    m = re.match(r"script (\S+) (\S+\.(?:py|sh))\b", kind)
    return (m[2], m[1]) if m else None


def rows_of(f: Path, since: str) -> list[dict]:
    try:
        got = [json.loads(x) for x in f.read_text().splitlines() if x.startswith("{") and x.endswith("}")]
    except (OSError, ValueError):
        return []
    return [r for r in got if str(r.get("at", "")) >= since]


def usual(estimates: dict, kind: str) -> float:
    """The processor seconds of a kind's middle measured run."""
    cpu, dur = ((estimates.get(k) or {}).get(kind) or [] for k in ("_cpu", "_dur"))
    got = [c * s for c, s in zip(cpu[-len(dur):], dur[-len(cpu):])] if cpu and dur else []
    return statistics.median(got) if got else 0.0


def families(runs: list[dict], waits: list[dict], estimates: dict, known: set[str]) -> tuple[list[dict], float, float]:
    """([{name, runs, cpu, wait, again, of, guessed}] ranked, every processor second, every second waited). An admission
    from before the first row of `runs` counts as its kind's usual run."""
    got: dict[str, dict] = defaultdict(lambda: {"runs": 0, "cpu": 0.0, "wait": 0.0, "again": 0.0, "of": 0.0, "guessed": 0})
    first, seen = min((r["at"] for r in runs), default="9"), Counter()
    for r in waits:
        g = got[family(r["kind"], known)]
        g["wait"] += r.get("wait_s", 0.0)
        if r["at"] < first:
            g["runs"] += 1
            g["guessed"] += 1
            g["cpu"] += usual(estimates, r["kind"])
    for r in sorted(runs, key=lambda r: r["at"]):
        g = got[family(r["kind"], known)]
        g["runs"] += 1
        g["cpu"] += r.get("cpu_s", 0.0)
        if r.get("files") and not r["kind"].startswith(("look", "script")):     # a script's own files are not in the tree
            k = (r["kind"], r.get("cwd"), r["files"])
            g["of"] += r.get("cpu_s", 0.0)
            g["again"] += r.get("cpu_s", 0.0) if seen[k] else 0.0
            seen[k] += 1
    cpu, wait = sum(g["cpu"] for g in got.values()), sum(g["wait"] for g in got.values())
    ranked = sorted(({"name": n, **g} for n, g in got.items()), key=lambda g: -(g["cpu"] + g["wait"]))
    return [g for g in ranked if g["cpu"] >= PART * cpu or g["wait"] >= PART * wait], cpu, wait


def way(g: dict) -> str:
    """The cheaper way, where the figures alone say it."""
    unit = g["cpu"] / max(g["runs"], 1)
    if g["of"] and g["again"] >= 0.2 * g["of"]:
        return "hold its result by what it read (tools/places/draft/rowcache.py, tooling/same_inputs.sh)"
    if g["wait"] > 3 * g["cpu"] and unit < 60:
        return "it waits longer than it works: cut its peak or its charge (heavy --estimates, heavy --cured) so it passes at once"
    if g["runs"] >= 20 and unit >= 120:
        return "one run does much for a change: judge or place only what the change reached, and hold the rest"
    return ""


def shared(waits: list[dict]) -> list[tuple[str, list[str], int]]:
    """The scripts two or more lanes wrote for themselves under one name: [(name, lanes, runs)]."""
    who, n = defaultdict(set), Counter()
    for r in waits:
        if got := script_lane(r["kind"]):
            who[got[0]].add(got[1])
            n[got[0]] += 1
    return sorted(((s, sorted(v), n[s]) for s, v in who.items() if len(v) > 1), key=lambda x: (-len(x[1]), -x[2]))


def rounds(since: float, jobs: Path = JOBS) -> list[tuple[str, str, int, float]]:
    """Each lane's job run again and again: [(lane, job without its number, times, minutes in all)], the dearest first."""
    got: dict[tuple, list[float]] = defaultdict(list)
    for e in os.scandir(jobs) if jobs.is_dir() else ():
        if not e.name.endswith(".rc") or e.stat().st_mtime < since:
            continue
        n = e.name[:-3]
        try:
            lane = Path((jobs / f"{n}.cwd").read_text().strip()).name
            took = e.stat().st_mtime - (jobs / f"{n}.cmd").stat().st_mtime
        except OSError:
            continue
        got[(lane, re.sub(r"[-_]?\d+[a-z]?$", "", n))].append(took / 60)
    return sorted(((la, j, len(v), sum(v)) for (la, j), v in got.items() if len(v) >= 3), key=lambda x: -x[3])


ROUND = re.compile(r"^\W*Round: (?P<step>.+?): (?P<min>[\d.]+) min(?:utes)?, (?P<n>\d+) times?\b:? ?(?P<same>.*)$", re.M)


def told(since: float, state: Path = STATE) -> list[tuple[str, str, int, float, str]]:
    """What each lane says of its own rounds in its state file: [(lane, step, times, minutes in all, what is the same)]."""
    out = []
    for f in state.glob("*.md"):
        try:
            if f.is_symlink() or f.stat().st_mtime < since:
                continue
            for m in ROUND.finditer(f.read_text(errors="replace")):
                out.append((f.stem, m["step"], int(m["n"]), int(m["n"]) * float(m["min"]), m["same"].strip()))
        except OSError:
            continue
    return sorted(out, key=lambda x: -x[3])


def reading(hours: float = HOURS, now: float | None = None, heavy: Path = HEAVY, jobs: Path = JOBS, state: Path = STATE) -> list[str]:
    now = now or time.time()
    since = now - hours * 3600
    cut = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(since))
    try:
        est = json.loads((heavy / "estimates.json").read_text())
    except (OSError, ValueError):
        est = {}
    waits = rows_of(heavy / "waits.jsonl", cut)
    top, cpu, wait = families(rows_of(heavy / "runs.jsonl", cut), waits, est, places())
    out = []
    for g in top[:TOP]:
        s = (f"speed: {g['name']}: {g['runs']} runs in {hours:g} h, {g['cpu'] / 3600:.1f} processor hours "
             f"({100 * g['cpu'] / max(cpu, 1):.0f}% of all), {g['cpu'] / max(g['runs'], 1):.0f} s a run; stood {g['wait'] / 3600:.1f} h in the queue "
             f"({100 * g['wait'] / max(wait, 1):.0f}%)")
        s += f"; {100 * g['again'] / g['of']:.0f}% was the same command on the same files" if g["of"] else ""
        s += f"; {g['guessed']} runs counted at their usual cost" if g["guessed"] else ""
        out.append(s + (f". Cheaper: {w}" if (w := way(g)) else ""))
    out += [f"speed: {s} by {len(v)} lanes: each wrote its own ({', '.join(v)}; {n} runs): one tool of the repository for all"
            for s, v, n in shared(waits)[:SHARED]]
    own = told(since, state)
    out += [f"speed: round {la}/{step}: {n} times, {m:.0f} min in all, the lane's own figure" + (f": {same}" if same else "")
            for la, step, n, m, same in own[:ROUNDS]]
    out += [f"speed: round {la}/{j}: the job run {n} times, {m:.0f} min in all, {m / n:.0f} min each with its queue"
            for la, j, n, m in rounds(since, jobs)[:max(0, ROUNDS - len(own))]]
    return out


if __name__ == "__main__":
    print("\n".join(reading(float(sys.argv[1]) if len(sys.argv) > 1 else HOURS)) or "speed: no run in these hours")
