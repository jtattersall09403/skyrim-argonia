"""How well each town-like place suits a wave function collapse block generator, into the world database
(table wfc_suitability; schema.sql) and read back.

Source (committed, the single truth): `newworld/sources/wfc/wfc_suitability.jsonl`, one row a place. The score
rests on the side lane's trials (owner, chat, 2026-12-15; card ask:wfc-city-side-lane): out of the box the
generator makes a dense, multi-level "city as one big building"; with a kit made for it, it fills a bounded area
with repeated buildings and the ways between them; with a hand plan (landmarks, a wall ring, a main street, a quay)
it fills the quarters round them. A score is about suitability only: a carried place stays carried (decision 0041).
It changes no record's prose.

    python3 -m tools.newworld.wfcdb load                    # rewrite the table alone (build_db does it with the rest)
    python3 -m tools.newworld.wfcdb check                   # every town-like place has one row; scores and variants valid
    python3 -m tools.newworld.wfcdb list [--min N] [--variant V]   # the places by score, best first
    python3 -m tools.newworld.wfcdb show <place>            # one place's score, variant and reason
    python3 -m tools.newworld.wfcdb places                  # the town-like places the scores cover (the filter)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from tools.argonia_world import db
from tools.newworld import frame as f
from tools.newworld import stylesdb

SOURCE = f.ROOT / "sources" / "wfc" / "wfc_suitability.jsonl"
TABLE = "wfc_suitability"
COLUMNS = ("score", "variant", "reason")
VARIANTS = ("labyrinth", "custom kit", "plan and fill", "not suited")
# the place kinds that are town-like: every settlement kind with more than one household, stilt villages abandoned
# or not, tribal camps, and forts and keeps that house people (place_kind.jsonl)
TOWN_KINDS = ("city", "town", "village", "hamlet", "outpost", "abandoned-village", "tribal-camp", "fort", "keep")


def rows(path: Path = SOURCE) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def load(w, path: Path = SOURCE) -> None:
    for r in rows(path):
        w.insert(TABLE, place_id=r["id"], **{c: r.get(c) for c in COLUMNS})


def reload() -> db.World:
    w = db.open(f.ROOT, cache=False)
    w._begin()
    w.con.execute(f'DELETE FROM "{TABLE}"')
    w.dirty.add(TABLE)
    load(w)
    w.save()
    return w


def world_rows(w, table: str) -> list[dict]:
    return [dict(r) for r in w.query(f'SELECT * FROM "{table}"')]


def town_places(w=None) -> list[dict]:
    w = w or db.open(f.ROOT)
    return [p for p in world_rows(w, "place") if p["place_kind_id"] in TOWN_KINDS]


def check(w=None, src: list[dict] | None = None) -> list[str]:
    w = w or db.open(f.ROOT)
    src = rows() if src is None else src
    errs = []
    ids = [r["id"] for r in src]
    places = {p["id"] for p in world_rows(w, "place")}
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        errs.append(f"{i}: more than one row")
    for r in src:
        if r["id"] not in places:
            errs.append(f"{r['id']}: no such place")
        if not isinstance(r.get("score"), int) or not 0 <= r["score"] <= 5:
            errs.append(f"{r['id']}: score must be a whole number 0 to 5")
        if r.get("variant") not in VARIANTS:
            errs.append(f"{r['id']}: variant must be one of {', '.join(VARIANTS)}")
        if not (r.get("reason") or "").strip():
            errs.append(f"{r['id']}: reason is empty")
        if "form" in r:
            errs.append(f"{r['id']}: form is stored here; what a place is built as is its building style (stylesdb)")
    for p in town_places(w):
        if p["id"] not in ids:
            errs.append(f"place {p['id']} ({p['place_kind_id']}): town-like and not scored")
    return errs


def listing(min_score: int = 0, variant: str | None = None, w=None) -> list[dict]:
    w = w or db.open(f.ROOT)
    places = {p["id"]: p for p in world_rows(w, "place")}
    names = {i: (p["name"], p["place_kind_id"]) for i, p in places.items()}
    idx = stylesdb.index(stylesdb.rows())
    out = []
    for r in world_rows(w, TABLE):
        if r["score"] >= min_score and (variant is None or r["variant"] == variant):
            st = stylesdb.resolve(places[r["place_id"]], idx)[0] if r["place_id"] in places else None
            out.append(r | {"name": names.get(r["place_id"], ("?", "?"))[0], "kind": names.get(r["place_id"], ("?", "?"))[1],
                            "form": (st or {}).get("form", "-")})
    return sorted(out, key=lambda r: (-r["score"], r["name"]))


def main(argv: list[str]) -> int:
    if argv[:1] == ["load"]:
        w = reload()
        print({TABLE: len(w.rows(TABLE))})
        return 0
    if argv[:1] == ["check"]:
        errs = check()
        print("\n".join(errs) or f"wfc suitability: {len(rows())} rows, every town-like place scored")
        return 1 if errs else 0
    if argv[:1] == ["places"]:
        ps = town_places()
        for p in sorted(ps, key=lambda p: (p["place_kind_id"], p["id"])):
            print(f"{p['id']}\t{p['place_kind_id']}\t{p['name']}")
        print(f"{len(ps)} town-like places (kinds: {', '.join(TOWN_KINDS)})")
        return 0
    if argv[:1] == ["list"]:
        mn = int(argv[argv.index("--min") + 1]) if "--min" in argv else 0
        var = argv[argv.index("--variant") + 1] if "--variant" in argv else None
        for r in listing(mn, var):
            print(f"{r['score']}  {r['variant']:<14} {r['name']} ({r['kind']}): {r['reason']}")
        return 0
    if argv[:1] == ["show"] and len(argv) > 1:
        r = next((r for r in listing() if r["place_id"] == argv[1]), None)
        print(f"{argv[1]}: not scored" if r is None else
              f"{r['name']} ({r['kind']}): {r['score']} of 5, {r['variant']}. Built as: {r['form'].rstrip('.')}. {r['reason']}")
        return 0 if r else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
