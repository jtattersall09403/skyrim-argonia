"""The narrow check's proof: a place's real changes replayed from git, each built, then checked narrowly (only the
checks whose recorded reads moved) and whole, and the two compared finding by finding.

    python -m tools.places.check_replay <place> --commits N --tree <scratch worktree> --out <scratch out>

The scratch worktree is a git worktree of this branch (its tools are the ones proven); at each commit the place's
files and talk are checked out there from that commit, the place is built into the scratch out (a copy of the
places out), the narrow line's last check.json is put back in the shard, the narrow check runs, then the whole
check (--whole). Any finding the one has and the other lacks is printed and fails the replay. Seconds of each are
written to <out>/replay.jsonl."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


HEAVY = str(Path.home() / ".argonia" / "bin" / "heavy")   # the build is admitted by memory (the checks admit themselves)


def sh(*a, cwd=None, check=True) -> str:
    r = subprocess.run(list(a), cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"{' '.join(a)}: {r.stderr[-2000:]}")
    return r.stdout


def findings(shard: Path) -> dict:
    """{check: (failures, accepted)} from the check.json and the full lists."""
    rep = json.loads((shard / "check.json").read_text())
    out = {}
    for k, v in rep["results"].items():
        f = shard / "check_failures" / f"{k}.txt"
        fails = sorted(f.read_text().splitlines()) if f.exists() else sorted(v["failures"])
        out[k] = (fails, sorted(v.get("accepted") or []))
    return out


def commits(tree: Path, place: str, n: int, before: str) -> list[str]:
    """The last n+1 commits up to `before` that changed a file of the place the build or the checks read."""
    from tools.places import build as B
    got = []
    for c in sh("git", "log", "--format=%H", before, "--", f"newworld/places/{place}", cwd=tree).split():
        names = sh("git", "show", "--name-only", "--format=", c, "--", f"newworld/places/{place}", cwd=tree).split()
        rel = [x.split(f"newworld/places/{place}/", 1)[1] for x in names]
        if any(B.built_name(r) or r in B.CHECKED_TOO for r in rel):
            got.append(c)
        if len(got) > n:
            break
    return list(reversed(got))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.check_replay")
    ap.add_argument("place")
    ap.add_argument("--commits", type=int, default=10)
    ap.add_argument("--before", default="HEAD")
    ap.add_argument("--tree", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--verify-plan", action="store_true", help="build each commit with every kept step made again and "
                    "compared (ARGONIA_ROWCACHE_VERIFY): a kept result unlike the fresh one is a red in <out>/plan-reds.txt")
    a = ap.parse_args(argv)
    tree, out, pid = Path(a.tree), Path(a.out), a.place
    cs = commits(tree, pid, a.commits, a.before)
    if a.list:
        print("\n".join(cs))
        return 0
    shard = out / "shards" / pid
    line = out / "replay-narrow"
    log = out / "replay.jsonl"
    py = sys.executable
    bad = 0
    done = {json.loads(ln)["commit"] for ln in log.read_text().splitlines() if ln.strip()} if log.exists() else set()
    for i, c in enumerate(cs):
        if c[:9] in done and line.exists():
            continue      # resumed: this commit's row is written and its whole result is the narrow line
        sh("git", "checkout", c, "--", f"newworld/places/{pid}", cwd=tree)
        talk = f"newworld/story/talk/{pid}"
        if sh("git", "ls-tree", c, talk, cwd=tree).strip():
            sh("git", "checkout", c, "--", talk, cwd=tree)
        t0 = time.time()
        env = dict(os.environ)
        reds = out / "plan-reds.txt"
        nred = len(reds.read_text().splitlines()) if reds.exists() else 0
        if a.verify_plan:
            env.update(ARGONIA_ROWCACHE_VERIFY="1", ARGONIA_ROWCACHE_REDS=str(reds))
        b = subprocess.run([HEAVY, py, "-m", "tools.places", "build", pid, "--keep-going", "--out", str(out)], cwd=tree,
                           capture_output=True, text=True, env=env)
        tb = round(time.time() - t0, 1)
        if b.returncode:
            print(f"{c[:9]}: build failed: {b.stdout[-600:]}{b.stderr[-600:]}", flush=True)
            sh("git", "checkout", "HEAD", "--", f"newworld/places/{pid}", cwd=tree)
            return 1
        row = {"commit": c[:9], "build_s": tb,
               "build_said": [ln for ln in b.stdout.splitlines() + b.stderr.splitlines()
                              if ln.startswith(("build ", "write"))][:6]}
        if a.verify_plan:
            row["plan_reds"] = (reds.read_text().splitlines() if reds.exists() else [])[nred:]
            bad += bool(row["plan_reds"])
        times = shard / "plan_times.json"
        row["plan_steps"] = json.loads(times.read_text()) if times.exists() else None
        keep = out / "replay-plans" / f"{i:02d}-{c[:9]}"
        keep.mkdir(parents=True, exist_ok=True)
        shutil.copy2(shard / "plan.json", keep / "plan.json")
        if i > 0:   # the narrow check, from the narrow line's last state
            for n in ("check.json",):
                shutil.copy2(line / n, shard / n)
            shutil.rmtree(shard / "check_failures", ignore_errors=True)
            shutil.copytree(line / "check_failures", shard / "check_failures")
            t1 = time.time()
            r = subprocess.run([py, "-m", "tools.places", "check", pid, "--out", str(out)], cwd=tree,
                               capture_output=True, text=True)
            row["narrow_s"] = round(time.time() - t1, 1)
            row["narrow_ran"] = json.loads((shard / "check.json").read_text()).get("ran")
            row["narrow_said"] = [ln for ln in r.stdout.splitlines() if " checks read what moved" in ln][:1]
            narrow = findings(shard)
            if r.returncode not in (0, 1):
                print(f"{c[:9]}: narrow check crashed: {r.stderr[-1500:]}", flush=True)
                return 1
        line.mkdir(parents=True, exist_ok=True)
        t2 = time.time()
        w = subprocess.run([py, "-m", "tools.places", "check", pid, "--whole", "--out", str(out)], cwd=tree,
                           capture_output=True, text=True)
        row["whole_s"] = round(time.time() - t2, 1)
        if w.returncode not in (0, 1):
            print(f"{c[:9]}: whole check crashed: {w.stderr[-1500:]}", flush=True)
            return 1
        whole = findings(shard)
        if i > 0:
            diff = {k: {"narrow_only": sorted(set(narrow.get(k, ([], []))[0]) - set(whole.get(k, ([], []))[0]))[:10],
                        "whole_only": sorted(set(whole.get(k, ([], []))[0]) - set(narrow.get(k, ([], []))[0]))[:10],
                        "accepted_differ": narrow.get(k, ([], []))[1] != whole.get(k, ([], []))[1]}
                    for k in set(narrow) | set(whole)}
            diff = {k: d for k, d in diff.items() if d["narrow_only"] or d["whole_only"] or d["accepted_differ"]}
            row["differ"] = diff
            bad += bool(diff)
        # the next narrow run starts from this commit's whole check (identical when the replay passes; a whole
        # stamp so one difference does not carry on)
        shutil.rmtree(line, ignore_errors=True)
        line.mkdir(parents=True)
        shutil.copy2(shard / "check.json", line / "check.json")
        shutil.copytree(shard / "check_failures", line / "check_failures")
        with open(log, "a") as h:
            h.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
    sh("git", "checkout", "HEAD", "--", f"newworld/places/{pid}", cwd=tree)
    print(f"replay {pid}: {len(cs) - 1} changes, {bad} with differing findings")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
