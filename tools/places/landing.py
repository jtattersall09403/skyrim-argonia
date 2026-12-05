"""Which places a place landing must build and check, and which it must refuse (tooling/place_land.sh).

    python -m tools.places.landing stale <base>       the places to build and check before landing on <base>
    python -m tools.places.landing unproven <base>    the places the landing changes whose built check is not current

A place the landing changes (any file under newworld/places/<pid> differs from <base>) lands only with a built check
that is current for its files and for the code it is checked with: the landing moves that check into the main tree's
out/ (tools/places/publish.py moves only a current check), and without it main keeps an older check of other place
files, which main's consistency stage fails. So for such a place a check stale only because code or shared records
changed is stale too. A place the landing does not change keeps the looser rule: a check stale only by code is owed a
refresh, not failed; a landing never builds a place it does not change (docs/design/gate.md)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def built_path(rel: str) -> bool:
    """Whether the build reads this file of a place folder (build.built_files' rule): a file only the checks read (the
    promise list, a draft-check row's ratchet of owed things, `*_owed.json[l]`), the time log, the owner's edits and
    prose never make a landing build the place; the gate's draft check judges them."""
    from tools.places import build as B
    parts = Path(rel).parts
    name = parts[-1]
    return not (name in B.NOT_BUILT or name.startswith("timelog") or B.formids_part(name) or "edits" in parts
                or name.endswith(".md") or name.endswith(("_owed.json", "_owed.jsonl")))


def changed_places(root: Path, base: str) -> set[str]:
    """The places whose built files (those the build reads) differ between <base> and this tree's HEAD."""
    out = subprocess.run(["git", "-C", str(root), "diff", "--name-only", f"{base}...HEAD", "--", "newworld/places"],
                         check=True, capture_output=True, text=True).stdout
    return {p.split("/")[2] for p in out.split() if p.count("/") >= 3 and built_path("/".join(p.split("/")[3:]))}


def to_build(pid: str, current: bool, code_only: bool, changed: bool) -> bool:
    """A place is built before landing only when the landing changes its files and its check is not current. A place
    the landing does not change is never built here, whatever code changed: the deploy check owns every built check."""
    return changed and not current


def _verdicts(root: Path, base: str):
    from tools.places import handover, variant
    out = handover.out_root(root)
    changed = changed_places(root, base)
    for pid in variant.game_places(root / "newworld/places"):
        chk, ok, line = handover.current_check(root, out, pid)
        yield pid, ok, handover.code_only_stale(chk, root, out, pid), pid in changed, line


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("stale", "unproven"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    root = Path.cwd()
    bad = 0
    for pid, ok, code_only, changed, line in _verdicts(root, argv[1]):
        if argv[0] == "stale" and to_build(pid, ok, code_only, changed):
            print(pid)
        elif argv[0] == "unproven" and changed and not ok:
            print(f"{pid}: {line}")
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
