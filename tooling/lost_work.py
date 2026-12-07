#!/usr/bin/env python3
"""Work whose result was not used, by cause, with counts and seconds lost: the tick's "Lost work" (tooling/tick.md).

    python3 tooling/tick_jobs.py --lost        since the last tick and over the last 24 hours

A job (~/.argonia/jobs/<name>.{cmd,cwd,rc,log}) is lost when it was
  voided            thrown away after it ran ("the tree moved under ...")
  refused           stopped before it judged anything (a refusal, an unlevel or unclean tree)
  tool's own state  failed with no red row of the change under test (a missing file, an empty table): the tool's
                    fault, not the change's
  run again         the same command in the same tree on the same commit as an earlier run
and an update of the play machine is lost when it copied the same game files (places plugin, world, commit) as the
update before it (~/.argonia/state/places-deploys.jsonl).
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import time
from pathlib import Path

JOBS = Path(os.environ.get("JOBS_DIR", Path.home() / ".argonia/jobs"))
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state"))

VOID = re.compile(r"moved under the (run|game files)|thrown away|nothing is ready", re.I)
# a tool refusing to judge (the tree, a lock), never a change refused for its own fault (QuestForm+Refused: ...)
REFUSED = re.compile(r"(?:preflight|check|ready-build|deploy) refused|not level with origin|is not its commit|"
                     r"could not be levelled|already running", re.I)
TOOL = re.compile(r"can't open file|table it was judged from is not all green", re.I)
# the shared test and the agents' own commands for it: the jobs whose verdicts this reads
CHECKS = re.compile(r"ready_build|places_deploy|check_my_place|check_my_quests|plugin\.sh|pg-test")


def jobs(since: float, now: float) -> list[dict]:
    out = []
    for cmdf in glob.glob(str(JOBS / "*.cmd")):
        n = Path(cmdf).stem
        start = os.path.getmtime(cmdf)
        rcf = JOBS / f"{n}.rc"
        if start < since or not rcf.exists():
            continue
        rd = lambda x: (JOBS / f"{n}.{x}").read_text(errors="ignore") if (JOBS / f"{n}.{x}").exists() else ""
        out.append({"name": n, "start": start, "secs": int(os.path.getmtime(rcf) - start), "rc": rd("rc").strip(),
                    "cmd": rd("cmd").replace("\0", " ").strip(), "cwd": rd("cwd").strip(), "log": rd("log")})
    return out


def cause(j: dict) -> str | None:
    log = j["log"]
    if re.search(r"update_play_machine", j["cmd"]) or re.match(r"(upm|update-play)", j["name"]):
        return "play machine update failed" if j["rc"] != "0" else None
    if not CHECKS.search(j["cmd"]):
        return None
    if VOID.search(log):
        return "voided"
    if j["rc"] == "0":
        return None
    red = re.search(r"^\s*NO\s+(?!form ids)|^\s*FAIL|its checks failed|differ \(above\)|failed \(above\)", log, re.M)
    if REFUSED.search(log) and not red:
        return "refused before judging"
    table = re.search(r"What your change was checked on|the table it was judged on", log)
    if TOOL.search(log) or (table and not red and "NO  form ids" not in log):
        return "failed for the tool's own state"
    return None



OUTSIDE = (("rows checked against other game files", r"checked against other game files"),
           ("an earlier run's remembered failure", r"stopped on the same faults as last time"),
           ("a mod pack it fetches", r"refused: stack\.py fetch"),
           ("the tree moved under it", r"moved under the (run|game files)"),
           ("the world file changed under it", r"under its (build|ground bundle) the world changed"))


def outside(log: str) -> str:
    """Why a shared-test run went red for something other than the commit it judged, or ''."""
    for why, pat in OUTSIDE:
        if re.search(pat, log):
            return why
    return ""

def judged(j: dict) -> str:
    """What a run judged: its inputs' key where the command prints one (tooling/same_inputs.sh: the commit and every
    change not committed), else the commit it names."""
    k = re.findall(r"^inputs ([0-9a-f]{16})$", j["log"], re.M)
    if k:
        return k[-1]
    m = re.findall(r"judged main at ([0-9a-f]{7,})|making main at ([0-9a-f]{7,})", j["log"])
    return "".join(m[-1]) if m else ""


def lost(since: float, now: float | None = None) -> dict[str, list[tuple[str, int]]]:
    now = now or time.time()
    out: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    js = sorted(jobs(since, now), key=lambda j: j["start"])
    seen = set()
    for j in js:
        c = cause(j)
        if c:
            out[c].append((j["name"], j["secs"]))
        k = (j["cmd"], j["cwd"], judged(j))
        if k[2] and k in seen:
            out["run again on the same commit"].append((j["name"], j["secs"]))
        seen.add(k)
    # the shared test's own runs (one log a commit): red for a cause outside the commit it judged
    runs = Path(os.environ.get("READY_RUNS", JOBS / "ready-build-runs"))
    for f in sorted(runs.glob("ready-build-*.log")) if runs.is_dir() else []:
        if f.stat().st_mtime < since:
            continue
        if why := outside(f.read_text(errors="ignore")):
            out[f"shared test red for a cause outside its commit: {why}"].append((f.stem[len("ready-build-"):], 0))
    dep = STATE / "places-deploys.jsonl"
    prev = None
    for ln in (dep.read_text().splitlines() if dep.exists() else []):
        try:
            d = json.loads(ln)
        except ValueError:
            continue
        k = (d.get("esp_sha256"), d.get("world_sha256"), d.get("commit"))
        at = time.mktime(time.strptime(d["at"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
        if k == prev and at >= since:
            out["play machine updated with the same game files"].append((d["at"], 0))
        prev = k
    return out


def report(hours: float = 24.0) -> str:
    now = time.time()
    mark = STATE / "tick-lost.last"
    last = float(mark.read_text()) if mark.exists() else now - hours * 3600
    lines = []
    for title, since in ((f"since the last tick ({time.strftime('%H:%M', time.gmtime(last))} UTC)", last),
                         (f"over {hours:g} hours", now - hours * 3600)):
        got = lost(since, now)
        lines.append(f"lost work {title}: " + ("none" if not got else ""))
        for c, items in sorted(got.items(), key=lambda kv: -sum(s for _, s in kv[1])):
            lines.append(f"  {c}: {len(items)}, {sum(s for _, s in items)} s ({', '.join(n for n, _ in items[:6])}"
                         f"{', ...' if len(items) > 6 else ''})")
    STATE.mkdir(parents=True, exist_ok=True)
    mark.write_text(str(now))
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
