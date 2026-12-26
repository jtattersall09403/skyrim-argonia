"""What a room's placing follows from beyond its builder's own files, so that a room is placed again only when something it is
laid by has changed, and is otherwise passed over whatever the run was asked:

    round_about(place, folder)   -> the shell it stands in, who lives there, what else stands in it, the kit's own code and
                                    rows of the pieces it asks for, the city's shares, and the code of ours that lays rooms
    laid(place, room)            -> the rows of ours that stand in it now, each by what it is and where
    stands(place, room, out)     -> whether what the last run left in `out` is still true of the place files

A change to the placing code that lays every room as before is proved by one room's `ops.json` before and after and said by `placing same-rooms
[<file> ...]` (again after a rebase, before landing), so that no city is placed again for it; the rooms a cure does reach are taken by name (`placing rooms
<place> --rooms A,B --again`). The run's measure is processor seconds a room, in each room's `taken.json` (`parts`): one far over the others is asked why.
"""
from __future__ import annotations

import functools
import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
# read on the way to a room and laying none of it: how it is run, drawn and kept, and what an outdoor space alone is laid by
ASIDE = ("rooms.py", "roomkey.py", "picture.py", "kept.py", "lamps.py", "loose.py")
OUTDOORS = ("outdoors.py", "growth.py", "street_life.py", "stretches.py", "goods.py", "openable.py", "fronts.py", "drafted.py",
            "fronts.json", "palettes_outdoors.json", "sets_outdoors.json")
BESIDE = ("interiors.py", "layout.py", "seat.py", "use_space.py", "shape.py", "serves.py", "whose.py", "programme.py")       # of tools/places


def _sha(*said) -> str:
    h = hashlib.sha1()
    for s in said:
        h.update(s if isinstance(s, bytes) else json.dumps(s, sort_keys=True, default=str).encode())
        h.update(b"\0")
    return h.hexdigest()


def laid_by(first: str = "furnish.py") -> list:
    """The files of this folder a room's placing reaches, by what each says it reads: a module made since for the streets, or for
    a drawing, places no room again."""
    here = {f.name for f in HERE.iterdir() if f.suffix in (".py", ".c", ".json")} - {*ASIDE, *OUTDOORS, "as_before.json"}
    got, todo = set(), [first]
    while todo:
        n = todo.pop()
        if n in got or n not in here:
            continue
        got.add(n)
        if n.endswith(".py"):
            said = (HERE / n).read_text()
            words = {w for a, b in re.findall(r"^\s*from (?:\.|tools\.places\.placing)(\w*) import ([^\n]+)", said, re.M) for w in ([a] if a else re.findall(r"\w+", b))}
            words |= set(re.findall(r"^\s*from tools\.places\.placing\.(\w+) import", said, re.M))
            todo += [f"{w}.py" for w in words] + re.findall(r"[\"'](\w+\.(?:json|c))[\"']", said)
    return sorted(got)


@functools.lru_cache(maxsize=None)
def _code() -> str:
    """The code and the lists that lay a room, those of `rooms.CODE` apart, which a stamp has already."""
    from tools.newworld.codekey import code_digest

    from . import rooms
    files = [HERE / n for n in laid_by() if n not in rooms.CODE] + [HERE.parent / n for n in BESIDE]
    return _sha(*(f"{f.name} {code_digest(rooms._code(f), f.name)}" for f in files))


def same_rooms(only: list) -> int:
    """`placing same-rooms [<file> ...]`: the changed files that lay rooms (all of them, or those told) are said to lay every room
    as main's do, in as_before.json, so no city is placed again for them. Said after one room's ops.json came out the same, and
    again after a rebase: a file main has changed meanwhile is another file."""
    def git(*a):
        return subprocess.run(["git", "-C", str(HERE), *a], capture_output=True, text=True, check=True).stdout.strip()
    base = git("merge-base", "HEAD", "origin/main")
    f = HERE / "as_before.json"
    said = json.loads(git("show", f"{base}:./as_before.json"))
    files = {q.name: q for q in [*(HERE / n for n in laid_by()), *(HERE.parent / n for n in BESIDE)]}
    if odd := sorted(set(only) - set(files)):
        print(f"no room is laid by {', '.join(odd)}: nothing to say of it")
        return 1
    for n in only or sorted(files):
        q = files[n]
        now, was = git("hash-object", str(q)), git("ls-tree", "--object-only", base, str(q))
        if was and now != was:
            o = said.get(n)
            said[n] = [now, o[1] if o and o[0] == was else was]
            print(f"{n}: lays every room as main's does")
    f.write_text(json.dumps(said, indent=1) + "\n")
    return 0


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


def rows(place: str, room: str) -> str:
    """All that stands in it now, by its file: a figure taken of the room is true while this is the same."""
    from .household import ROOT
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    return hashlib.sha1(f.read_bytes()).hexdigest()[:16] if f.exists() else "-"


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
