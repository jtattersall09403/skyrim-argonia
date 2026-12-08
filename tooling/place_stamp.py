#!/usr/bin/env python3
"""A change the lane check cannot judge (a place's door rows, units' positions, land or people rows) lands only when
the place's own built check, `tooling/check_my_place.sh <place>`, has passed on exactly these place files.

check_my_place.sh writes, on a green run, a stamp of the place's files as the build and its checks read them (by
content: build.checked_files); `make land` reads the stamp for each place the change touches in that way, and asks in
one line for the run when it is missing or of other files. Nothing is built or run at the landing: a stamp is read.
2026-12-08: three reds reached main because nothing held this (the door restores, the hearing chests' owners, the
raise's footing).

    place_stamp.py write <place>...      check_my_place.sh, on green
    place_stamp.py check BASE            the lane check: exit 1 with one line a place
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RISKY = re.compile(r"^newworld/places/([^/]+)/(spaces/[^/]+/refs\.jsonl|land\.jsonl|people\.jsonl|units\.jsonl)$")


def store() -> Path:
    return Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia" / "state") / "place-checked"


def files_hash(place: str, root: Path = ROOT) -> str:
    sys.path.insert(0, str(root))
    from tools.places import build as B
    files = B.checked_files(root / "newworld" / "places" / place)
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:20]


def write(places: list[str], root: Path = ROOT) -> None:
    store().mkdir(parents=True, exist_ok=True)
    for p in places:
        (store() / f"{p}.{files_hash(p, root)}").write_text(json.dumps({"place": p, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}))


def risky(base: str, root: Path = ROOT) -> list[str]:
    out = subprocess.run(["git", "-C", str(root), "diff", "--name-only", f"{base}...HEAD"], capture_output=True, text=True).stdout
    return sorted({m.group(1) for m in map(RISKY.match, out.split()) if m})


def check(base: str, root: Path = ROOT) -> list[str]:
    return [f"{p}: this change touches its doors, units, land or people: run `tooling/job_guard.sh run chk-{p} -- "
            f"tooling/check_my_place.sh {p}` on these files, then make land again"
            for p in risky(base, root) if not (store() / f"{p}.{files_hash(p, root)}").exists()]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) >= 2 and argv[0] == "write":
        write(argv[1:])
        return 0
    if len(argv) == 2 and argv[0] == "check":
        bad = check(argv[1])
        for b in bad:
            print(f"place check owed: {b}")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
