"""`python -m tools.places.draft.whole <place> [--base origin/main]`: the whole draft check of a place as a landing asks it
(a place that takes in a new cell, tooling/land_gate.py), judging what this branch changed.

The check is the draft check's own two phases. When it finds something, the same phase is run over the place as the merge
base has it, in a worktree of that commit (its files, its sources and its code), and each finding is attributed by the
changed rows' rule (tools/places/lanecheck.py): one that names a row this branch changed, or that the merge base does not
have, is the lane's own and blocks; one the merge base has too is main's, printed apart and written to the
main's-findings ledger. Main's findings alone in the first phase never keep the build from being checked. The merge base's
findings are kept by the place's files there, so a landing tried again asks them once.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def findings(pid: str, phase: str) -> list[str]:
    from tools.places.draft import check as D
    return D.phases(pid, no_build=True)[0] if phase == "fast" else D.build_check(pid)


def at_base(pid: str, mb: str, phase: str, repo: Path = ROOT) -> list[str]:
    """The phase's findings over the place at the merge base, from a worktree of that commit."""
    from tools.places import lanecheck as L
    kept_f = Path(L.git("rev-parse", "--absolute-git-dir", repo=repo).strip()) / "whole-base.json"
    key = f"{L.git('rev-parse', f'{mb}:newworld/places/{pid}', repo=repo).strip()} {phase}"
    try:
        kept = json.loads(kept_f.read_text())
    except (OSError, ValueError):
        kept = {}
    if key in kept:
        return kept[key]
    home = Path.home() / ".argonia" / "wt"
    home.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="whole-base-", dir=home) as tmp:
        tree, out = Path(tmp) / "t", Path(tmp) / "found.json"
        subprocess.run(["git", "-C", str(repo), "worktree", "add", "-q", "--detach", str(tree), mb], check=True, capture_output=True)
        try:
            r = subprocess.run([sys.executable, "-m", "tools.places.draft.whole", pid, "--findings", phase, str(out)], cwd=tree,
                               capture_output=True, text=True)
        finally:
            subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(tree)], capture_output=True)
        if not out.exists():
            print(f"whole draft check {pid}: the merge base could not be asked ({(r.stdout + r.stderr).strip()[-200:]}): "
                  "every finding is judged as this branch's", flush=True)
            return []
        got = json.loads(out.read_text())
    if not any(f.startswith("build failed") for f in got):   # an unfinished build says nothing to keep
        kept_f.write_text(json.dumps({key: got, **dict(list(kept.items())[-3:])}))
    return got


def split(found: list[str], ids: set[str], base) -> tuple[list[str], list[str]]:
    """(this branch's, main's): `base()` gives the merge base's findings, asked only when some could be main's."""
    from tools.places import lanecheck as L
    word = re.compile(r"[\w.]+")
    ours = [f for f in found if ids & set(word.findall(f)) or f.startswith("build failed")]   # a neighbour's own failure is set aside before this
    rest = [f for f in found if f not in ours]
    mine, mains = L.attribute(rest, base()) if rest else ([], [])
    return ours + mine, mains


def run(pid: str, base: str = "origin/main", repo: Path = ROOT, found=findings, asked=at_base) -> int:
    from tools.places import lanecheck as L
    mb = L.merge_base(base, repo)
    files = L.changed_files(pid, mb, repo)
    ids = L.changed_ids(pid, mb, files, repo)
    if "land.jsonl" in files:
        ids |= L.land_refs(pid, mb, repo)
    held: list[str] = []
    for phase in ("fast", "build"):
        mine, mains = split(found(pid, phase), ids, lambda phase=phase: asked(pid, mb, phase, repo))
        if mains:
            commit, kind = L.owner_of("whole", pid, mb, repo)
            L.record_mains(pid, mains, commit, kind=kind, rule="whole")
            print(f"main's, not this branch's ({len(mains)}; on main at {mb[:9]}; owed by {commit[:70]}):")
            for f in mains:
                print(f"  main's: {f}")
            held += mains
        if mine:
            for f in mine:
                print(f"FAIL {f}")
            print(f"whole draft check {pid} ({phase} phase): {len(mine)} of this branch, {len(held)} of main's")
            return 1
    L.cure_mains(pid, {"whole"}, set(), held)   # what an earlier landing wrote of main's and both phases no longer find
    print(f"whole draft check {pid}: PASS, {len(held)} of main's")
    return 0


def main(argv: list[str]) -> int:
    if "--findings" in argv:
        pid, _, phase, out = argv
        Path(out).write_text(json.dumps(findings(pid, phase)))
        return 0
    base = "origin/main"
    if "--base" in argv:
        i = argv.index("--base")
        base, argv = argv[i + 1], argv[:i] + argv[i + 2:]
    if len(argv) != 1:
        print(__doc__)
        return 2
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock(f"places draft check {argv[0]}"):
        return run(argv[0], base)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
