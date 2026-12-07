"""Owed across places, into the new world's database (tables place_tie, place_tie_person; schema.sql "Owed across
places"). A tie is a person's or a group's link to a place other than their home, with what each end must author,
design and build for it when that place is drafted; the promise list of either place gathers it.

Source (committed, the single truth): `newworld/sources/ties/ties.jsonl`, one tie a line:

  {"id": "jal-veesa.ruin-wardens.loriasel", "who": "...", "home": "jal-veesa", "other": "loriasel", "kind": "guards",
   "people": ["<person id>", ...], "tie": "...", "home_owed": "...", "other_owed": "...", "open": "..." | null,
   "said": ["place_note:jal-veesa/economy", "person:<person id>", ...]}

    python3 -m tools.newworld.tiesdb load       # rewrite these tables alone (build_db does it with the rest)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from tools.argonia_world import db
from tools.newworld import frame as f

TIES = f.ROOT / "sources" / "ties" / "ties.jsonl"
TABLES = ("place_tie", "place_tie_person")


def rows(path: Path = TIES) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def load(w, path: Path = TIES) -> None:
    for t in rows(path):
        w.insert("place_tie", id=t["id"], who=t["who"], home_place_id=t["home"], other_place_id=t["other"],
                 kind=t["kind"], tie=t["tie"], home_owed=t["home_owed"], other_owed=t["other_owed"],
                 open=t.get("open"), said=", ".join(t["said"]))
        for pid in dict.fromkeys(t.get("people") or []):
            w.insert("place_tie_person", tie_id=t["id"], person_id=pid)


def clear(w) -> None:
    w._begin()
    for t in reversed(TABLES):
        w.con.execute(f'DELETE FROM "{t}"')
        w.dirty.add(t)


def reload() -> db.World:
    """Rewrite these tables alone, from their source."""
    w = db.open(f.ROOT, cache=False)
    clear(w)
    load(w)
    w.save()
    return w


def main(argv: list[str]) -> int:
    if argv[:1] == ["load"]:
        w = reload()
        print({t: len(w.rows(t)) for t in TABLES})
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
