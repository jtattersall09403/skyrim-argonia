"""What a room's placing follows from beyond its builder's own files, so that a room is placed again only when something it is
laid by has changed, and is otherwise passed over whatever the run was asked:

    round_about(place, folder)   -> the shell it stands in, who lives there, what else stands in it, the kit's own code and
                                    rows of the pieces it asks for, the city's shares, and the code of ours that lays rooms
    laid(place, room)            -> the rows of ours that stand in it now, each by what it is and where
    stands(place, room, out)     -> whether what the last run left in `out` is still true of the place files
"""
from __future__ import annotations

import functools
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
# run and drawn by, never laid by: a change of these places no room again
ASIDE = ("__main__.py", "rooms.py", "roomkey.py", "picture.py", "draw.py", "kit_stills.py", "check_words.py", "fleet.py", "kept.py", "queries.py", "enough.py", "contents.py", "measure_room.py", "wallread.py",
         "held.py", "loose.py", "lamps.py", "stall.py", "streets.py", "dressing.py", "as_before.json")
BESIDE = ("interiors.py", "layout.py", "seat.py", "use_space.py", "shape.py", "serves.py", "whose.py", "programme.py")       # of tools/places


def _sha(*said) -> str:
    h = hashlib.sha1()
    for s in said:
        h.update(s if isinstance(s, bytes) else json.dumps(s, sort_keys=True, default=str).encode())
        h.update(b"\0")
    return h.hexdigest()


@functools.lru_cache(maxsize=None)
def _code() -> str:
    """The code and the lists that lay a room, those of `rooms.CODE` apart, which a stamp has already."""
    from tools.newworld.codekey import code_digest

    from .rooms import CODE
    files = [f for f in sorted(HERE.iterdir()) if f.suffix in (".py", ".c", ".json") and f.name not in (*ASIDE, *CODE)] + [HERE.parent / n for n in BESIDE]
    return _sha(*(code_digest(f.read_bytes(), f.name) for f in files))


@functools.lru_cache(maxsize=None)
def _file(f: Path, _size: int, _at: int) -> str:
    return _sha(f.read_bytes())


def _of(f: Path) -> str:
    return _file(f, f.stat().st_size, f.stat().st_mtime_ns) if f.exists() else "-"


def _refs(place: str, room: str) -> list:
    from .household import ROOT
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def _row(r: dict) -> str:
    return _sha([r.get(k) for k in ("id", "base", "pos", "rot", "scale")])[:12]


def laid(place: str, room: str) -> list:
    return sorted(_row(r) for r in _refs(place, room) if r.get("layout") == room)


def round_about(place: str, folder: Path) -> str:
    from tools.places import kit_intake, serves, whose

    from . import furnish, gives, household
    room, rd = folder.name, kit_intake.room_dir(place, folder.name)
    if rd is None:
        return "-"
    kits = next((p / "kits/core/furnish" for p in folder.resolve().parents if (p / "kits/core/furnish/put.py").exists()), None)
    rows = json.loads((folder / "furnish.json").read_text())["things"]
    house = household.describe(place, room, json.loads((rd / "room.json").read_text()))
    gone = {i.split(".")[-1] for i in house.pop("replaces")}        # taken away when the room is written: no part of what it follows from
    who = house["household"]
    rows = furnish.shared_out(rows, room, folder, "saxhleel" if who["race"] == "Argonian" else "", who["wealth"])
    table = _table(kits) if kits else {}
    use = next((r for r in serves.rows(place) or [] if r["room"] == room), {})
    work = rd.parents[2] / "src"
    return _sha(
        [_of(rd / "atlas" / n) for n in ("city.json", "city0.bin")], [_of(work / n) for n in ("clearance.py", "roomcheck.py")],
        [_of(kits / n) for n in ("put.py", "check.py")] if kits else None,
        house, gives.sold(place, room), [use.get("whose"), use.get("side"), whose.owners().get(use.get("whose"))],
        [[r["id"], r.get("piece")] for r in rows], {w: table[w] for w in {r.get("piece") for r in rows} if w in table},
        sorted(_row(r) for r in _refs(place, room) if r.get("layout") != room and r["id"].split(".")[-1] not in gone), _code())[:16]


@functools.lru_cache(maxsize=None)
def _table(kits: Path) -> dict:
    got = json.loads((kits / "table.json").read_text())["pieces"]
    for f in sorted((kits / "made").glob("*.json")):
        got.update(json.loads(f.read_text())["pieces"])
    return got


def stands(place: str, room: str, last: dict, out: Path) -> bool:
    """A room not written yet is written by its strokes only onto the rows they were made against; one written has most of its
    rows standing (a hand may have moved some since: they are left as it put them)."""
    f = out / "laid.json"
    if not (out / "taken.json").exists():
        return False
    if not f.exists():
        return True         # placed before this was told: as its stamp says
    was, now = json.loads(f.read_text()), laid(place, room)
    return 2 * len(set(was) & set(now)) >= len(was) if last.get("written") else was == now
