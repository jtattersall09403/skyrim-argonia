"""Every place's promise faults at once (open rows only once the place is drafted) (about 3 s): `python -m tools.places.promises_all [--new-against F]`.

Prints {place: [fault, ...]} as JSON. With --new-against, a file of the same shape (main's faults, written by
tooling/ready_build.sh), prints only faults not in it and exits 1 if there are any: a landing is held for the faults
it brings, never for those already on main.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from tools.places import promises
from tools.places.promises import PLACES

OPEN = re.compile(r"^promise \S+ \(.*\): open: ")


def all_faults(places: Path = PLACES) -> dict[str, list[str]]:
    """Each place's promise faults. A place not yet drafted (no place.json) has its list from plan time, every row
    open until built, so only its other faults count (a row whose words went, a sentence no row says)."""
    out = {}
    for pj in sorted(places.glob("*/promises.jsonl")):
        f = promises.faults(pj.parent.name, pj.parent)
        if not (pj.parent / "place.json").exists():
            f = [x for x in f if not OPEN.search(x)]
        if f:
            out[pj.parent.name] = f
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--new-against")
    a = ap.parse_args(argv)
    now = all_faults()
    if not a.new_against:
        print(json.dumps(now)); return 0
    p = Path(a.new_against)
    old = json.loads(p.read_text()) if p.exists() else {}
    new = {k: [f for f in v if f not in set(old.get(k, []))] for k, v in now.items()}
    new = {k: v for k, v in new.items() if v}
    for k, v in new.items():
        for f in v[:5]:
            print(f"{k}: {f[:240]}")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
