#!/usr/bin/env python3
"""Replay the shared test's game files check on a scratch tree, to measure what a kind of change costs without
touching main's stamps (the test's own tree, its keys and ~/.argonia/state are never written).

    shared_test_replay.py setup DIR             DIR/tree: a worktree at the test tree's commit, with a copy of its
                                                out/ (its built places, plugins and step keys); DIR/state: its own
    shared_test_replay.py pass DIR LABEL        one game files check there (places_deploy.sh --preflight, admitted as
                                                the shared test is); a row in DIR/replays.jsonl: label, wall and
                                                processor seconds, each step that ran and why, the slowest lines
    shared_test_replay.py table DIR             the rows as a table
    shared_test_replay.py drop DIR              removes the worktree and DIR

Between passes, change the scratch tree as the kind of commit would (edit and `git commit` in DIR/tree): the pass
judges that tree. The heavy caches, the world file and the made files' folders are the shared ones, read as a pass
reads them; a replay that would give new form ids leaves them uncommitted (PREFLIGHT_REPLAY).
"""
from __future__ import annotations

import json
import os
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
READY = Path(os.environ.get("READY_TREE") or Path.home() / ".argonia/wt/ready")


def setup(d: Path) -> int:
    d.mkdir(parents=True, exist_ok=True)
    tree = d / "tree"
    head = subprocess.run(["git", "-C", str(READY), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    subprocess.run(["git", "worktree", "add", "-q", "--detach", str(tree), head], cwd=REPO, check=True)
    # the test tree's out/ as it stands: links stay links (the shared caches), its own files are copied
    subprocess.run(["cp", "-a", str(READY / "out"), str(tree / "out")], check=True)
    (d / "state").mkdir(exist_ok=True)
    print(f"replay tree at {head[:9]}: {tree}")
    return 0


def one_pass(d: Path, label: str) -> int:
    tree, state = d / "tree", d / "state"
    steps, trace, log = d / "steps.jsonl", d / f"{label}.trace", d / f"{label}.log"
    for f in (steps, trace):
        f.write_text("")
    env = dict(os.environ, ARGONIA_STATE=str(state), DEPLOY_KEY_DIR=str(tree / "out/deploy-keys"),
               ARGONIA_STEPS_LOG=str(steps), ARGONIA_STEP_TRACE=str(trace), PREFLIGHT_REPLAY="1",
               READY_IN_TREE="1")   # the refresh makes every stale place, as in the test's own tree (refresh.lane_places)
    env.pop("ARGONIA_HEAVY_PRIORITY", None)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.time()
    with log.open("w") as out:
        rc = subprocess.run([sys.executable, "-m", "tools.places.heavy_lock", "run", "--kind", "shared test replay",
                             "--world", "read", "--gb", "0", "--children", "--",
                             "bash", "infra/gpu-box/places_deploy.sh", "--preflight"],
                            cwd=tree, env=env, stdout=out, stderr=subprocess.STDOUT).returncode
    wall = time.time() - t0
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (after.ru_utime + after.ru_stime) - (before.ru_utime + before.ru_stime)
    rows = [json.loads(ln) for ln in steps.read_text().splitlines() if ln.strip()]
    sys.path.insert(0, str(REPO / "tooling"))
    import step_trace
    text = log.read_text(errors="replace")
    import re
    row = {"label": label, "commit": subprocess.run(["git", "rev-parse", "--short=9", "HEAD"], cwd=tree, capture_output=True, text=True).stdout.strip(),
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)), "wall": round(wall), "cpu": round(cpu),
           "waited": sum(int(m) for m in re.findall(r"of them (\d+) s waiting for memory", text)),
           "load": round(os.getloadavg()[0], 1), "rc": rc,
           "ran": [{k: r[k] for k in ("step", "wall", "cpu", "why") if k in r} for r in rows if r.get("ran")],
           "kept": sum(1 for r in rows if not r.get("ran")),
           "places": re.findall(r"^check ([a-z0-9-]+): \d+/\d+ green", text, re.M),
           "slowest": step_trace.slowest(trace, 12)}
    with (d / "replays.jsonl").open("a") as h:
        h.write(json.dumps(row) + "\n")
    print(json.dumps({k: row[k] for k in ("label", "wall", "cpu", "waited", "load", "rc", "kept")}),
          "ran:", ", ".join(r["step"] for r in row["ran"]) or "nothing", "places checked:", " ".join(row["places"]) or "none")
    return 0


def table(d: Path) -> int:
    for ln in (d / "replays.jsonl").read_text().splitlines():
        r = json.loads(ln)
        print(f"{r['label']:32s} wall {r['wall']:5d} s  processor {r['cpu']:5d} s  waited {r['waited']:4d} s  load {r['load']:5.1f}  rc {r['rc']}  "
              f"ran: {', '.join(x['step'] for x in r['ran']) or 'nothing'}; places checked: {' '.join(r['places']) or 'none'}")
    return 0


def drop(d: Path) -> int:
    subprocess.run(["git", "worktree", "remove", "--force", str(d / "tree")], cwd=REPO)
    shutil.rmtree(d, ignore_errors=True)
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) >= 2 and argv[0] in ("setup", "table", "drop"):
        return {"setup": setup, "table": table, "drop": drop}[argv[0]](Path(argv[1]).resolve())
    if len(argv) == 3 and argv[0] == "pass":
        return one_pass(Path(argv[1]).resolve(), argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
