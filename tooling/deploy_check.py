#!/usr/bin/env python3
"""The deploy check: what guards a deploy from harm a player or the owner would meet, once, before a deploy.

    python3 tooling/deploy_check.py [--fresh]        (make check-all WHY=deploy|phase-close)

Each stage is here for one fault and has a time budget (docs/design/gate.md). Every stage runs, red or not, and the
run ends with every red and its one-line cure, so one red never hides another. A stage green for this very tree is
not run again (the state is keyed on the tree's content: a rerun after a fix runs only what was red; --fresh runs
all). Generated files are refreshed before the record checks.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state")) / "deploy-check.json"
PY = str(Path.home() / ".argonia/venv/bin/python") if (Path.home() / ".argonia/venv/bin/python").exists() else sys.executable

# (name, command, the fault it exists for, cure)
STAGES = [
    ("assets", ["python3", "tooling/guards/no_assets.py", "--tree"],
     "a game or mod file shipped in our repository (decision 0003)",
     "git rm --cached the file it names"),
    ("slow tests", [PY, "-m", "pytest", "-q", "-m", "deploy", "tooling/tests", "tools/tests"],
     "a tool whose tests are too slow for the lane check broken (tests marked deploy)",
     "the pytest line above names the test"),
    ("skse", ["bash", "skse/check.sh"],
     "our SKSE plugin's tested C++ broken",
     "bash skse/check.sh names the test"),
    ("output versions", [PY, "-m", "tools.output_versions", "--since-deploy"],
     "a tool change since the last deploy that changes a step's output with its version not bumped: the shared test "
     "judged that step's old output (tools/output_versions.json)",
     "bump the step's version with the reason in tools/output_versions.json (the shared test then remakes it), or "
     "commit `Output: none - <why>` if it changes no output"),
    ("refresh", [PY, "-m", "tools.newworld.refresh"],
     "tables, wealth or the story digest behind their sources (cured here: it rewrites them)",
     "commit by path the files it names (python -m tools.newworld.refresh)"),
    ("records", [PY, "-m", "tools.newworld.consistency", "--summary"],
     "two world records that contradict each other (a place, a person, a quest)",
     "python -m tools.newworld.consistency for each finding with its evidence; fix the cheaper side"),
    ("adaptation", [PY, "-m", "tools.argonia_world.adaptation_check"],
     "a protected person killable, a quest's prerequisite or capacity broken",
     "python -m tools.argonia_world.adaptation_check names the quest and the rule"),
    ("questform", [PY, "-m", "tools.questform", "gate"],
     "a quest record that does not compile to the quest form",
     "python -m tools.questform gate names the record and the field"),
    ("questtext", [PY, "-m", "tools.argonia_world.quest_text_check", "check"],
     "player-visible quest text missing or broken",
     "python -m tools.argonia_world.quest_text_check check names the line"),
    ("sickhist", [PY, "-m", "tools.places.sick_hist"],
     "a line naming a village's sick Hist before that tree is sick in the game, or a scheduled tree with no sick state",
     "python -m tools.places.sick_hist names the line or village; fix the line's stage or build the state"),
    ("reach", [PY, "-m", "tools.playtest", "reach", "--compiled", "--gate"],
     "a quest no player can finish from a new game",
     "python -m tools.playtest reach --compiled names the quest and the stage it stops at"),
    ("staged mods", [PY, "tooling/stack_record.py", "check"],
     "a file of the installed mods missing from the disk (a cut thinned them, 2026-11-30 and 2026-12-09)",
     "python3 infra/gpu-box/stack.py stage --again <the mods it names> (under tooling/job_guard.sh)"),
    ("pages", [PY, "tooling/pages.py", "status"],
     "the owner's Atlas or story explorer not showing what is deployed",
     "python3 tooling/pages.py owed, publish what it names, python3 tooling/pages.py mark <page>"),
]

GENERATED = ("newworld/story/data/db/", "newworld/sources/stock/place_wealth.json", "story/design/world/")   # what refresh writes
BESIDE = {"slow tests"}   # work on data of their own, so they run while the other stages do: 408 s of 850 on 2026-12-26
MACHINE = {"staged mods", "records", "output versions"}   # read the machine's state (the kept checks, plans and pages) beside the tree's: run every time


def tree() -> str:
    return subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD^{tree}"], capture_output=True,
                          text=True).stdout.strip()


def main(argv: list[str], stages: list | None = None) -> int:
    stages = STAGES if stages is None else stages
    t0, key = time.time(), tree()
    st = json.loads(STATE.read_text()) if STATE.exists() else {}
    green = set(st.get("green", [])) if st.get("tree") == key and "--fresh" not in argv else set()
    env = {**os.environ, "CPU_TURN_OFF": "1"}
    env.pop("PAGES_DEFERRED", None)
    if subprocess.run([PY, "tooling/pages.py", "owe"], cwd=REPO, env=env, capture_output=True).returncode:
        print("deploy check: could not judge the pages")
    reds = []
    beside: dict[str, tuple] = {}
    for name, cmd, _, _ in stages:            # begun first, and waited for in its turn
        if name in BESIDE and name not in green:
            log = tempfile.TemporaryFile("w+")
            beside[name] = (subprocess.Popen(cmd, cwd=REPO, env=env, stdout=log, stderr=subprocess.STDOUT), log, time.time())
    for name, cmd, fault, cure in [*(s for s in stages if s[0] not in beside), *(s for s in stages if s[0] in beside)]:
        if name in green and name not in MACHINE:
            print(f"deploy check: {name} green for this tree (kept)")
            continue
        t = time.time()
        if name in beside:
            proc, log, t = beside[name]
            rc = proc.wait()
            log.seek(0)
            print(log.read(), end="")
        else:
            rc = subprocess.run(cmd, cwd=REPO, env=env).returncode
        if name == "refresh" and rc == 0:   # it rewrote generated files: the deploy commits them, then reruns
            dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "-uno"], capture_output=True,
                                   text=True).stdout.split("\n")
            files = [ln[3:] for ln in dirty if ln[3:].startswith(GENERATED)]      # a log another job appends to is not its
            if files:
                rc, cure = 1, f"tooling/lane_commit.sh -m 'generated files refreshed' -- {' '.join(files)}; run again"
        print(f"deploy check: {name} {'ok' if rc == 0 else 'RED'} ({time.time() - t:.0f}s)", flush=True)
        if rc:
            reds.append((name, fault, cure))
            green.discard(name)
        else:
            green.add(name)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"tree": key, "green": sorted(green)}) + "\n")
    for name, fault, cure in reds:
        print(f"deploy check: {name} RED: guards against {fault}\ndeploy check:   cure: {cure}")
    if reds:
        print(f"DEPLOY CHECK RED ({len(reds)}: {', '.join(n for n, _, _ in reds)}; {time.time() - t0:.0f}s)")
        return 1
    print(f"DEPLOY CHECK GREEN ({time.time() - t0:.0f}s)")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
