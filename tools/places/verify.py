"""python -m tools.places verify [place ...]: the game file written from what is built, and every named place's checks run on it
(default: every place of the game; in a lane, those its change touches).

Nothing of a place is made here. The plugin is written once from the stored parts (tools/places/build.py), then one check run
checks every named place whose check does not stand for it, sharing one read of the plugin; a check stands while what is
built of the place, its files, the world under it and the checks' own versions are as they were. A rerun after an
interrupt goes on from there. The heavy steps take the machine-wide admission; run it under tooling/job_guard.sh.

    python -m tools.places verify                  # every place of the game
    python -m tools.places verify helstrom jal-veesa
    python -m tools.places verify --dry-run        # list whose checks are owed, run nothing
    python -m tools.places verify helstrom --checks doors,plugin,parity   # those checks alone

A place whose files say what is not built stops it, with the edit that builds it (python -m tools.places built edit).
"""
from __future__ import annotations

import argparse
import os
import hashlib
from tools.places import plugin_places as PP
import json
import sys
from pathlib import Path

from tools.places import build as B


def esp_sha(out: Path) -> str | None:
    esp = out / "plugin" / B.PLUGIN
    return hashlib.sha256(esp.read_bytes()).hexdigest() if esp.exists() else None


def check_of(out: Path, pid: str) -> dict:
    c = out / "shards" / pid / "check.json"
    try:
        return json.loads(c.read_text())
    except (OSError, ValueError):
        return {}


def exact(out: Path, pid: str, sha: str | None) -> bool:
    """The place's check read this very plugin (what the deploy demands)."""
    return bool(sha) and check_of(out, pid).get("esp_sha256") == sha


def green(out: Path, pid: str) -> bool:
    """The place's stored check has no red result."""
    r = check_of(out, pid).get("results") or {}
    return bool(r) and all((v or {}).get("ok", True) for v in r.values())


def current(root: Path, out: Path, pid: str, sha: str | None) -> tuple[bool, str]:
    """(the place's check stands, or why not): it stands for the place's own inputs by content (handover.current_check).
    Another place's change rewrites the one plugin but not this place's records in it, so a green check stands on a newer
    plugin; a red one is judged again on the plugin in hand (a check reads the whole plugin: its walking mesh, the records
    round the place)."""
    if sha and check_of(out, pid) and not exact(out, pid, sha) and not green(out, pid):
        return False, f"its check read other game files ({(check_of(out, pid).get('esp_sha256') or '')[:8]}) and has reds"
    from tools.places import handover
    return handover.current_check(root, out.parent, pid)[1:]


def owed(pdir: Path, out: Path, pid: str, why: str) -> str:
    """What a run would do for a place whose check does not stand."""
    from tools.places import built, check as C
    if left := built.unbuilt(pid, pdir):
        return f"its files say {len(left)} things that are not built: {built.command(pid, left)}"
    names = C.rechecks(check_of(out, pid).get("stamp"), pdir / pid)
    return f"checks {', '.join(names)} alone ({why})" if names else f"its checks ({why})"


def stands(out: Path, pid: str) -> bool:
    """A place's check stands for the game files when its own inputs are as checked (current)."""
    b = json.loads((out / "plugin" / "build.json").read_text())
    return current(B.ROOT, out, pid, b.get("esp_sha256"))[0]


def deploy_faults(out: Path) -> list[str]:
    """The deploy's rule: each place the plugin's build holds has a check that stands for it (stands())."""
    b = json.loads((out / "plugin" / "build.json").read_text())
    return [f"{pid}: its check does not stand for its inputs: python -m tools.places verify {pid}"
            for pid in PP.all_places(b) if not stands(out, pid)]


def after_write():
    """The shared test's scenes and quests started beside the place checks once the plugin is written
    (ARGONIA_VERIFY_AFTER_WRITE, places_deploy.sh), their output to ARGONIA_EARLY_LOG; this process waits for them
    as it exits, whatever path it leaves by. None when not asked."""
    cmd = os.environ.pop("ARGONIA_VERIFY_AFTER_WRITE", "")
    if not cmd:
        return None
    import subprocess
    log = open(os.environ.get("ARGONIA_EARLY_LOG", os.devnull), "w")
    print("verify: the plugin is written: the scenes and quests start beside the checks", flush=True)
    import atexit
    proc = subprocess.Popen(cmd, shell=True, stdout=log, stderr=subprocess.STDOUT)
    atexit.register(wait_early, proc)
    return proc


def wait_early(early) -> None:
    """The early scenes and quests waited for, their step lines shown."""
    if early is None:
        return
    early.wait()
    try:
        for ln in open(os.environ.get("ARGONIA_EARLY_LOG", os.devnull)):
            if ln.startswith(("-- ", "early:", "RED")) or ": stale:" in ln or "inputs unchanged" in ln:
                print(f"early: {ln.rstrip()}", flush=True)
    except OSError:
        pass


def lane_places(every: list[str]) -> list[str]:
    """The places a run with no names takes: in a lane's own worktree only the places its change touches (every
    other place is the shared test's, checked in its own tree); in the main tree and the shared test's tree, every place.
    Every place checked for a change to one held the memory the play machine waited on."""
    import subprocess
    g = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
    if os.environ.get("READY_IN_TREE") or g("rev-parse", "--git-dir") == g("rev-parse", "--git-common-dir"):
        return every
    changed = set(g("diff", "--name-only", "origin/main...HEAD").splitlines()) | \
        {ln[3:] for ln in subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.splitlines()}
    mine = sorted({p.split("/")[2] for p in changed if p.startswith("newworld/places/") and p.count("/") >= 3} & set(every))
    print(f"verify: this lane's change touches {', '.join(mine) or 'no place'}; every other place is the shared "
          "test's (name places to verify them here)", flush=True)
    return mine

def check_all(todo: list[str], out: Path, pdir: Path) -> int:
    """Every named place's check: each its own process, admitted by the machine's memory as that place's check, so
    as many run at once as memory allows (the outposts beside Helstrom, not after it); each one's lines printed whole,
    in the order named. Inside a job already admitted for its children's memory (ARGONIA_HEAVY_HELD) they run one
    after another in this process, as before."""
    from tools.places import check as C
    if len(todo) < 2 or os.environ.get("ARGONIA_HEAVY_HELD") == "1" or os.environ.get("ARGONIA_PLACES_NO_LOCK") == "1":
        return C.main([*todo, "--keep-going", "--out", str(out), "--places-dir", str(pdir)])
    import subprocess
    procs = [(pid, subprocess.Popen([sys.executable, "-m", "tools.places", "check", pid, "--out", str(out),
                                     "--places-dir", str(pdir)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True)) for pid in todo]
    rc = 0
    for pid, pr in procs:
        text, _ = pr.communicate()
        print(text, end="", flush=True)
        rc = rc or pr.returncode
    return rc


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places verify")
    ap.add_argument("places", nargs="*", metavar="place_id")
    ap.add_argument("--places-dir", default=str(B.PLACES))
    ap.add_argument("--out", default=str(B.OUT))
    ap.add_argument("--dry-run", action="store_true", help="list whose checks are owed; write and check nothing")
    ap.add_argument("--checks", default="", help="comma list: only these checks, run again on the built plugin for the "
                    "named places (the fast update); each place's check is left of its earlier plugin, so the next full "
                    "pass checks it whole")
    a = ap.parse_args(argv)
    from tools.places import check as C, variant
    pdir, out = Path(a.places_dir), Path(a.out)
    root = pdir.parent.parent
    every = variant.game_places(pdir)
    ids = a.places or (lane_places(every) if Path(a.places_dir) == Path(B.PLACES) else every)
    if a.dry_run:
        sha = esp_sha(out)
        for pid in ids:
            ok, why = current(root, out, pid, sha)
            print(f"{pid}: {'its check stands' if ok else 'owed: ' + owed(pdir, out, pid, why)}")
        return 0
    from tools.places import built
    never = [pid for pid in ids if built.record(pid, pdir) is None]
    if never:
        print(f"verify: never made: {' '.join(never)}: python -m tools.places build {' '.join(never)}", file=sys.stderr)
        return 1
    try:
        rc = B.main([*ids, "--places-dir", str(pdir), "--out", str(out)])   # one write of the plugin
        if not rc:
            after_write()
    except SystemExit as e:   # ArgoniaPlacesBuild write failed (two records with one FormKey): never a pass
        print(e.code if isinstance(e.code, str) else "", file=sys.stderr)
        rc = e.code if isinstance(e.code, int) and e.code else 1
    if rc:
        print(f"verify: the game file was not written (rc {rc}); nothing checked", file=sys.stderr)
        return rc
    if os.environ.get("ARGONIA_VERIFY_NO_CHECKS"):   # the blackout trial's update, the quest check: built, not checked
        print(f"verify: the game file holds {len(ids)} places as they are built; their own checks not run", flush=True)
        return 0
    if a.checks:
        names = tuple(n for n in a.checks.split(",") if n)
        unknown = [n for n in names if n not in C.CHECKS]
        if unknown or not a.places:
            print(f"verify --checks: unknown checks {unknown} or no place named", file=sys.stderr)
            return 2
        for pid in ids:
            if not check_of(out, pid):
                print(f"verify --checks: {pid} was never checked whole: run the full check first", file=sys.stderr)
                rc = 1
                continue
            rc = C.recheck(pid, out, pdir, names) or rc
            rr = check_of(out, pid).get("results", {})
            red = [n for n in names if not rr.get(n, {}).get("ok")]
            if red:
                print(f"verify --checks: {pid} red: {', '.join(red)}", file=sys.stderr)
                rc = 1
        return rc
    sha = esp_sha(out)
    todo = [pid for pid in ids if not current(root, out, pid, sha)[0]]
    # a check stale only by files the checks alone read (a promise list's edit): those checks alone, on this plugin
    # ...and the same for a green check of another plugin: it stands on a newer plugin while the place's own inputs are
    # unchanged (current()), so a check whose code alone moved, or a new check, runs alone on the plugin in hand
    # (2026-12-15: one new check ran all twenty-five of five places, Helstrom's 1,068 s, 1,147 s of processor)
    for pid in list(todo):
        if exact(out, pid, sha) or green(out, pid):
            names = C.rechecks(check_of(out, pid).get("stamp"), pdir / pid)
            if names:
                print(f"verify {pid}: only {', '.join(names)} read what changed: run again alone", flush=True)
                rc = C.recheck(pid, out, pdir, names) or rc
                todo.remove(pid)
    if todo:
        print(f"verify: checking {len(todo)} of {len(ids)}: {' '.join(todo)}", flush=True)
        rc = check_all(todo, out, pdir) or rc
    else:
        print(f"verify: every check of {len(ids)} reads this plugin and stands", flush=True)
    behind = [pid for pid in every if pid not in ids and not current(root, out, pid, sha)[0]]
    if behind:
        print("verify: these checks read an earlier plugin; the deploy refuses them until checked: "
              f"python -m tools.places verify {' '.join(behind)}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
