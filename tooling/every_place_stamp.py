#!/usr/bin/env python3
"""The places a change's own check is owed for: every place whose own files it changed, and, when it edits the built checks'
own code, the proving places (PROVING: one large, one small), checked in the lane by the code as changed. No other code
owes a place anything: what is built of a place stays as it was made (tools/places/built.py).

    python3 tooling/every_place_stamp.py check [path ...]   exit 1 naming each proving place a change of the checks' code
                                                            leaves with a check of the old code (tools/places/handover.py)
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
# the shared test, after the landing, checks every place (the lane is never made to wait for all of them)
PROVING = ("helstrom", "outpost-m6-m66")
CHECK_CODE = ("tools/places/check.py", "tools/places/footing.py", "tools/places/footing_calibration.json")
# a place folder's notes: the walk's ledgers and trials, the time log, the owner's saves, prose; no check reads
# them, so a change to them owes no place's check (their data is parsed by the lane check all the same)
NOTES = re.compile(r"^(edits/|timelog|walk-faults\.jsonl$|walks\.jsonl$|walk-trials-|STATE|ledger\.jsonl$)|\.md$")


def changes_check_code(paths: list[str]) -> bool:
    return any(p in CHECK_CODE for p in paths)


def place_reads(path: str) -> bool:
    """Whether a file under newworld/places/<place>/ is part of the place (not one of its notes)."""
    parts = path.split("/")
    return len(parts) > 3 and not NOTES.search("/".join(parts[3:]))


def owed_places(paths: list[str], root: Path = REPO) -> list[str]:
    """The places a change's own check is owed for (tooling/check_my_place.sh takes them from here through place_set.py)."""
    own = {p.split("/")[2] for p in paths if p.startswith("newworld/places/") and p.count("/") >= 3 and place_reads(p)}
    own = {p for p in own if (root / "newworld/places" / p).is_dir()}
    return sorted(own | set(PROVING if changes_check_code(paths) else ()))


def stale(root: Path = REPO, ready: Path | None = None, paths: list[str] | None = None) -> list[str]:
    """The owed places whose newest check, the lane's own or the shared test's, is of the checks' code as it was."""
    from tools.places import check as C, handover
    if paths is not None and not changes_check_code(paths):
        return []
    ready = ready or Path(os.environ.get("READY_TREE", Path.home() / ".argonia/wt/ready"))
    bad = []
    for pid in owed_places(paths, root) if paths is not None else PROVING:
        out = next((o for o in (root / "out", ready / "out") if (o / "places/shards" / pid / "check.json").exists()), None)
        if out is None or not (root / "newworld/places" / pid).is_dir():
            continue
        _, ok, line = handover.current_check(root, out, pid)
        if not ok and C.CHECK_CODE_CHANGED in line:
            bad.append(f"{pid}: {line}")
    return bad


def main(argv: list[str]) -> int:
    if argv[:1] != ["check"]:
        print(__doc__)
        return 2
    bad = stale(paths=argv[1:] or None)
    for b in bad:
        print(f"every place's check: {b}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.path.insert(0, str(REPO))
    sys.exit(main(sys.argv[1:]))
