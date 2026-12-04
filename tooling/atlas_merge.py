"""Git's merge of tools/newworld/atlas.json, the Atlas page's publish record (.gitattributes: merge=atlas-record).

    git -c merge.atlas-record.driver="python3 tooling/atlas_merge.py %O %A %B" rebase origin/main

Two lanes that each republished the Atlas change the same two lines (the published sources hash and when). The
record is one fact, the page's last publish, so the later publish wins whole; whether the page serves the merged
tree's places is then judged by the gate (tools/newworld/atlas_state.py check), as for any tree. Writes the result
over %A; exits 1 (a conflict left to the person) when either side is not a record it can read."""
from __future__ import annotations

import json
import sys
from pathlib import Path


def merged(ours: dict, theirs: dict) -> dict:
    if ours.get("url") != theirs.get("url"):
        raise ValueError("the two records name different pages")
    return max((ours, theirs), key=lambda r: r.get("published") or "")


def main(argv: list[str]) -> int:
    _, a, b = argv
    try:
        rec = merged(json.loads(Path(a).read_text()), json.loads(Path(b).read_text()))
    except (OSError, ValueError):
        return 1
    Path(a).write_text(json.dumps(rec, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
