"""A place's owed lists (doors_owed, footing_owed, edges_owed, doorplants_owed, scales_owed, owners_owed ...): a row is
owed while a finding names it; once no finding does, the row is stale and fails the check that reads it, with the one
command that deletes it. 2026-12-08: Helstrom's doors_owed.jsonl held 69 rows while the door check found 32 findings
on 15 doors, and footing_owed 32 stale rows: cures had not deleted their rows.

    python -m tools.places.owedlist drop <place> <list file> <key>   delete the row(s) the key names
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

FIELDS = ("key", "door", "id")   # the field a list keys its rows by, in the order looked for


def stale(place: str, name: str, keys: list[str]) -> list[str]:
    """One failing line a stale row: the list, the key, and the command that deletes it."""
    return [f"{name}: owed row {k} names no finding now: delete it "
            f"(python -m tools.places.owedlist drop {place} {name} {json.dumps(k) if ' ' in k else k})" for k in keys]


def drop(pdir: Path, name: str, key: str) -> int:
    """Delete every row of the list whose key field is `key`; returns how many went."""
    f = pdir / name
    if not f.exists():
        return 0
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    if "|" in key:   # a list keyed by a ref and its fault (footing_owed): both must match
        rid, fault = key.split("|", 1)
        keep = [r for r in rows if not (str(r.get("id")) == rid and str(r.get("fault")) == fault)]
    else:
        keep = [r for r in rows if str(next((r.get(k) for k in FIELDS if k in r), "")) != key]
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep))
    return len(rows) - len(keep)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 4 or argv[0] != "drop":
        print(__doc__)
        return 2
    from tools.places.draft import io
    n = drop(io.PLACES / argv[1], argv[2], argv[3])
    print(f"{argv[2]}: {n} row(s) deleted for {argv[3]}")
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())
