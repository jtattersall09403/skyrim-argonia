#!/usr/bin/env python3
"""The build machine's memory as the tick reads it (tooling/tick_readings.py, duties "bypass" and "memory").

    python3 tooling/machine_memory.py bypass    every process over 0.5 GB running outside the admission, with its lane
    python3 tooling/machine_memory.py memory    each command family ranked by measured peak times runs, its newest peak
                                                and trend, whether it is optimised yet, and what grew since last read

The admission (tools/places/heavy_lock.py) books each admitted job in ~/.argonia/locks/heavy/running/ and records each
kind's peaks in estimates.json; a process is inside it when it or an ancestor is an admitted job. A tool counts as
optimised when tools/places/memory_optimised.json has a row for its family (what was done, peak and time before and
after, measured)."""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LOCKS = Path(os.environ.get("ARGONIA_HEAVY_DIR") or Path.home() / ".argonia" / "locks" / "heavy")
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
OPTIMISED = REPO / "tools" / "places" / "memory_optimised.json"
GB = 2**30
OVER = 0.5 * GB          # the lane rules' line: a job over half a gigabyte runs through the admission
# A kind has grown when its two newest peaks are over every earlier one it holds by both: against the one reading before, a kind
# that measures 0.05 GB when it ends early and 2 GB when it does not grew at every tick (24 ticks of 25 December 2026). And only a
# kind with three earlier peaks or more has a size to grow from, a command counted as one kind however it was started (KIND).
GROWTH, GROWTH_GB, EARLIER = 1.3, 0.3, 3
KIND = re.compile(r"^tools\.|^time python (?:tools\.)?")
ONE_OFF = re.compile(r"^(script |[\w-]+\.(py|sh)\b)|\bscript \S+ \S+\.(py|sh)\b|^PYTHONPATH=|^time |^(stdin|heavy)$")      # a lane's own trial, no tool
OWNER_STUDIO = "tools.places studio --port 8765"   # the owner's own studio (systemd): never queued for him
EXEMPT = re.compile(r"(^|/)(claude|node|sshd|systemd|containerd|dockerd|amazon-ssm-agent)( |$)")


def _procs(proc: Path = Path("/proc")) -> dict[int, dict]:
    page = os.sysconf("SC_PAGE_SIZE")
    out = {}
    for d in proc.iterdir():
        if not d.name.isdigit():
            continue
        try:
            ppid = int((d / "stat").read_text().rsplit(")", 1)[1].split()[1])
            rss = int((d / "statm").read_text().split()[1]) * page
            args = (d / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
            try:
                cwd = os.readlink(d / "cwd")
            except OSError:
                cwd = ""
        except (OSError, ValueError, IndexError):
            continue
        out[int(d.name)] = {"ppid": ppid, "rss": rss, "args": args, "cwd": cwd}
    return out


def admitted(locks: Path = LOCKS) -> set[int]:
    out = set()
    for f in (locks / "running").glob("*"):
        try:
            e = json.loads(f.read_text())
            if not e.get("booked"):      # caught outside and only then written down: still owed by its lane
                out.add(int(e["pid"]))
        except (OSError, ValueError, KeyError):
            continue
    return out


def lane_of(p: dict) -> str:
    """The lane a process belongs to: a scratch folder in its words, else the worktree it runs in, else its folder."""
    m = re.search(r"/\.argonia/scratch/([^/ ]+)", p["args"] + " " + p["cwd"] + "/")
    if m:
        return f"scratch {m.group(1)}"
    for pat in (r"/worktrees/([^/]+)", r"/\.argonia/wt/([^/]+)"):
        if m := re.search(pat, p["cwd"]):
            return f"worktree {m.group(1)}"
    return p["cwd"] or "?"


def bypass(procs: dict[int, dict] | None = None, inside: set[int] | None = None) -> list[str]:
    procs = _procs() if procs is None else procs
    inside = admitted() if inside is None else inside
    out = []
    for pid, p in sorted(procs.items(), key=lambda kv: -kv[1]["rss"]):
        if p["rss"] < OVER or EXEMPT.search(p["args"].split(" ")[0]) or OWNER_STUDIO in p["args"]:
            continue
        up, q, seen = False, pid, set()
        while q > 1 and q in procs and q not in seen:
            if q in inside:
                up = True
                break
            seen.add(q)
            q = procs[q]["ppid"]
        if not up:
            out.append(f"outside the admission: pid {pid} {p['rss'] / GB:.1f} GB, {lane_of(p)}: {p['args'][:140]}")
    return out


def family(kind: str) -> str:
    w = kind.split()
    return " ".join(w[:2]) if w and w[0] in ("places", "place", "look", "script") else w[0] if w else kind


def memory(est: dict | None = None, optimised: dict | None = None, last: dict | None = None) -> tuple[list[str], list[str], dict]:
    """(lines, grown, newest by kind). Families ranked by the sum over their kinds of newest peak times runs."""
    if est is None:
        try:
            est = json.loads((LOCKS / "estimates.json").read_text())
        except (OSError, ValueError):
            est = {}
    if optimised is None:
        try:
            optimised = json.loads(OPTIMISED.read_text())
        except (OSError, ValueError):
            optimised = {}
    n = est.get("_n") or {}
    fams: dict[str, dict] = {}
    newest = {}
    for k, v in est.items():
        if k.startswith("_") or not v:
            continue
        newest[k] = v[-1]
        f = fams.setdefault(family(k), {"score": 0.0, "top": (0.0, ""), "runs": 0})
        runs = int(n.get(k, len(v)))
        f["score"] += v[-1] * runs
        f["runs"] += runs
        if v[-1] >= f["top"][0]:
            prev = statistics.median(v[:-1]) if len(v) > 1 else v[-1]
            f["top"] = (v[-1], f"{k}: newest {v[-1]:.2f} GB, before {prev:.2f}")
    lines = []
    for rank, (name, f) in enumerate(sorted(fams.items(), key=lambda kv: -kv[1]["score"]), 1):
        done = optimised.get(name)
        # a row with "cut": false was measured and no cut found (its "what" says why): never called optimised
        state = ("NOT YET OPTIMISED" if not done else f"measured, no cut found {done.get('date', '')}"
                 if done.get("cut") is False else f"optimised {done.get('date', '')}")
        lines.append(f"{rank:2d}. {name}: {f['score']:.1f} GB-runs over {f['runs']} runs, {state}; largest {f['top'][1]}")
    grown, same = [], {}
    for k in newest:
        same.setdefault(KIND.sub("", k), []).append(k)
    for k, v in sorted(newest.items()):
        early = est[k][:-2] + [x for o in same[KIND.sub("", k)] if o != k for x in est[o]]
        if len(early) < EARLIER:
            continue
        before, two = max(early), min(est[k][-2:])      # both of its last two runs: one alone is what it had to make afresh
        if last and k in last and time.time() - (est.get("_at") or {}).get(k, time.time()) < 6 * 3600 and before > 0.1 and two > before * GROWTH and two - before > GROWTH_GB and not ONE_OFF.search(k):
            grown.append(f"grew since the last reading: {k} {before:.2f} -> {v:.2f} GB")
    return lines, grown, newest


def memory_reading(state: Path = STATE) -> tuple[list[str], list[str]]:
    f = state / "memory-reading.json"
    try:
        last = json.loads(f.read_text())
    except (OSError, ValueError):
        last = {}
    lines, grown, newest = memory(last=last)
    try:
        f.write_text(json.dumps(newest))
    except OSError:
        pass
    return lines, grown


def main(argv=None) -> int:
    a = (argv if argv is not None else sys.argv[1:]) or ["bypass"]
    if a[0] == "bypass":
        print("\n".join(bypass()) or "nothing over 0.5 GB outside the admission")
    else:
        lines, grown = memory()[:2]
        print("\n".join(grown + lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
