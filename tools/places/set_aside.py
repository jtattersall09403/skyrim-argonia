"""A place's draft check beside a neighbour whose own build fails on main.

The check plans the named place and the places it must be written with: those of its walking mesh group and ground group
(navgroup, neighbour_land) and those that write one of its cells. When one of those others fails, the failure is main's if
this branch did not change that place's files and the same place fails with the same error on the merge base's own place
files, planned by the main tree's code where the branch changed any of ours. It is then said apart (`main's: ...`), written to the main's-findings ledger for its owner,
and set aside: the named place is built and judged without it. Any other failure reddens the check, naming the place and
its error, since the branch's own rows can break a neighbour (its land is summed into theirs).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tarfile
import tempfile
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_ENV = "ARGONIA_LANE_BASE"   # the lane check's base (tooling/land_gate.py)


def failed_plan(text: str) -> tuple[str, str] | None:
    """(place, its error) of the build's `PLAN FAILED` line."""
    from tools.places.build import PLAN_FAILED
    m = re.search(rf"^{PLAN_FAILED}(\S+): (.*)$", text, re.M)
    return (m[1], m[2].strip()) if m else None


def base_failure(q: str, mb: str, aside: list[str], repo: Path = ROOT, code: Path | None = None) -> tuple[str, str] | None:
    """How `q` fails to plan on the merge base's place files (from git), under `code`'s tools (this tree's); None when
    it plans."""
    from tools.places import variant
    (repo / "out" / "places" / "tmp").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="setaside-", dir=repo / "out" / "places" / "tmp") as tmp:
        blob = subprocess.run(["git", "-C", str(repo), "archive", mb, "--", "newworld/places"], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=BytesIO(blob)) as t:
            t.extractall(tmp, filter="data")
        r = subprocess.run([sys.executable, "-m", "tools.places", "build", q, "--keep-going", "--no-write", "--places-dir",
                            f"{tmp}/newworld/places", "--out", f"{tmp}/out"], cwd=code or repo, capture_output=True, text=True,
                           env={**os.environ, "PLACES_MAPS": f"{tmp}/maps", variant.SET_ASIDE_ENV: ",".join(aside)})
        return failed_plan(r.stdout + r.stderr) if r.returncode else None


def whose(q: str, why: str, aside: list[str], repo: Path = ROOT, base: str | None = None, at_base=base_failure) -> tuple[bool, str]:
    """(whether the failure of `q` is main's, the reason in words)."""
    from tools.places import lanecheck as L, outlink
    mb = L.merge_base(base or os.environ.get(BASE_ENV) or "origin/main", repo)
    if not mb:
        return False, "no merge base to compare with"
    if files := L.changed_files(q, mb, repo):
        return False, f"this branch changed {q}'s {', '.join(files[:3])}"
    code = repo
    if moved := [f for f in L.git("diff", "--name-only", mb, "--", "tools", repo=repo).split() if not f.startswith("tools/tests/")]:
        code = outlink.main_tree(repo)   # the branch's own code could be what breaks it: main's judges
        if code is None:
            return False, f"this branch changed our tools ({', '.join(moved[:3])}) and no main tree stands to compare with"
    was = at_base(q, mb, aside, repo, code)
    if was is None:
        return False, f"{q} plans on main's files at {mb[:9]}: this branch's rows break it"
    if was[0] != q or L.norm(was[1]) != L.norm(why):
        return False, f"{q}'s build fails otherwise at {mb[:9]}: {was[0]}: {was[1]}"
    return True, mb


def build_beside_main(place_id: str, run, real: bool) -> tuple[subprocess.CompletedProcess, list[str]]:
    """`run({env})` builds the place; each neighbour that fails as it does on main is set aside and the place built
    again. Returns the last build and the red lines for a neighbour this branch breaks. `real`: the repository's own
    places (a scratch copy has no main to compare with)."""
    from tools.places import build as B, lanecheck as L, variant
    aside: list[str] = []
    while True:
        p = run({variant.SET_ASIDE_ENV: ",".join(aside)} if aside else {})
        got = failed_plan(p.stdout + p.stderr) if p.returncode == B.NEIGHBOUR_RC else None
        if got is None or got[0] in aside:
            if p.returncode == 0 and real:   # the place's own build stands: a build failure written of it is cured
                L.cure_mains(place_id, {"build"}, set(), [])
            return p, []
        q, why = got
        mains, reason = whose(q, why, aside) if real else (False, "a scratch copy of the places")
        if not mains:
            return p, [f"build failed: its neighbour {q}: {why} ({reason})"]
        commit, kind = L.owner_of("build", q, reason)
        L.record_mains(q, [f"its build fails: {why}"], commit, kind=kind, rule="build")
        print(f"main's: {q}'s own build fails on main at {reason[:9]} too: {why}; owed by {commit[:70]}. {place_id} is built "
              f"and judged without {q}, never red for it", flush=True)
        aside.append(q)
