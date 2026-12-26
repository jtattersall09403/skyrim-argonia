"""A room's list brought up to its count, after its author has written what the room is known by: the rest of its stores, stands and hangings.

    python -m tools.places furnish <place> --fill --rooms A,B

What the last run of the room refused is taken out of the list (never what must stand), and rows are written for the floor and the wall that are still short.
Each is a thing such a household or trade has (fuller.json: its trade's own first, then its kind of room's by whose house it is), put `against` a length of wall
the kit's own finder says is free, clear of all that stands: where the last run stood it, else where the list puts it. The kit's own check then reads the room with them in, and one that stands
on a stair well, before a door or in somebody's way goes to the next free length. The run finds the exact spot, so this needs no game file. Nothing here says who a room belongs to: that is the author's, and a list with no such rows is refused by `lists` first."""
from __future__ import annotations

import json
import math
import re
import zlib
from collections import Counter
from functools import partial
from pathlib import Path

import numpy as np

from . import enough, fuller

CLEAR = 0.12         # m between a new thing and what stands
BEFORE = 0.6         # m of ground a person has before a stand or a shelf
PAST = 1.25          # of the shortfall: a row or two of any list finds no place
SHARES = (0.5, 0.2, 0.8, 0.35, 0.65, 0.05, 0.95)
SIDES = "nesw"
GOES = 4             # times the kit's check is asked, each with what it refused tried elsewhere
WANTS = ("a container wants", "nothing lies on it", "it is bare")      # said of a row before its goods and its owner are written


def refused(furnish: dict, taken: dict) -> set:
    """The rows the last run left out that need not stand, with what they were to carry."""
    rows = {r["id"]: r for r in furnish["things"]}
    out = {i for i in taken.get("back") or {} if i in rows and not rows[i].get("must")}
    while more := {r["id"] for r in furnish["things"] if r["id"] not in out and not r.get("must") and {(r.get("put") or {}).get(k) for k in ("on", "at", "over", "beside")} & out}:
        out |= more
    return out


def shortfall(kind: str, floor: float, wall: float, furnish: dict, pieces: dict, taken: dict) -> tuple[float, float]:
    """(square metres of floor, metres of wall) still to be written: by the room as its last run left it, else by the list's own words."""
    want, no = enough.counts(kind, floor, wall), furnish.get("without") or {}
    if much := taken.get("much"):
        f, w = enough.MARK * want["covered"] - (1 - much["floor_bare"]) * much["floor_m2"], enough.MARK * want["walls"] - much["wall_used"] * much["wall_m"]
    else:
        has = enough.written(furnish, pieces)
        f, w = enough.OVER * want["covered"] - has["covered"], enough.WALLS * enough.OVER * want["walls"] - has["walls"]
    return (0.0 if "floor" in no else max(f, 0.0) * PAST), (0.0 if "walls" in no else max(w, 0.0) * PAST)


def flat(thing):
    """(its plan, the room before it, its foot, its head)."""
    import shapely as sh
    import shapely.affinity
    layers = thing.layers()
    plan = sh.unary_union([sh.Polygon(o).buffer(0) for _a, _b, outs in layers for o in outs])
    way = thing.way(thing.piece["front"]) if thing.piece.get("front") else None
    before = sh.unary_union([sh.affinity.translate(plan, *(way * BEFORE * k / 3)) for k in range(4)]) if way is not None else plan
    return plan, before, min(q[0] for q in layers), max(q[1] for q in layers)


def fits(new, stood: list, hung: bool) -> bool:
    """Whether a thing stands clear of what stands, with room before both of them."""
    plan, before, lo, hi = new
    for p, b, a, z, *_who in stood:
        if p.distance(plan) < CLEAR and a < hi + 0.1 and z > lo - 0.1:
            return False
        if not hung and a < 1.0 and (before.intersects(p) or lo < 1.0 and b.intersects(plan)):
            return False
    return True


def rows(room, stood: list, words: dict, need: tuple[float, float], most, had: dict, seed: str, unput=ValueError, tried: set | None = None, first: int = 1) -> list:
    """The rows that make up `need`, each on a free length of wall. `room`: the kit's own Room; `words`: {stand, hang}; `most`: how many of a word a room may have."""
    out, got, start = [], [0.0, 0.0], zlib.crc32(seed.encode())
    zones = [z for z in room.parts if z.startswith("zone:")]
    spots = [(z, s, a) for a in SHARES for z in zones for s in SIDES]
    tried = set() if tried is None else tried
    for how, of, k in (("against", words["stand"], 0), ("hung", words["hang"], 1), ("against", words["stand"], 1)):      # the floor, then the wall by what hangs, then by more that stands
        of = [w for w in of if (room.pieces.get(w) or {}).get("layers")]
        n = start % len(of) if of else 0
        for z, s, a in spots:
            if not of or got[k] >= need[k]:
                break
            if (z, s, a) in tried:
                continue
            for w in (of[(n + j) % len(of)] for j in range(min(4, len(of)))):
                if had.get(w, 0) >= most(w):
                    continue
                piece = room.pieces[w]
                put = {how: s, "in": z, "along": a, **({"height": round(max(1.5, 1.0 + piece["size"][2] / 2), 2)} if how == "hung" else {})}
                i = f"fill-{first + len(out)}"
                try:
                    thing = room.put(dict(id=i, piece=w, put=put))
                except unput:
                    continue
                new = flat(thing)
                if not fits(new, stood, how == "hung"):
                    room.things.pop(i, None)
                    continue
                stood.append((*new, i))
                tried.add((z, s, a))
                had[w] = had.get(w, 0) + 1
                wide, deep = piece["size"][:2]
                got[0] += wide * deep * (how == "against")
                got[1] += max(wide, deep) if how == "hung" else wide
                out.append(dict(id=i, piece=w, role="container" if piece["kind"] == "container" else "store", why="what such a household has more of", put=put, fill=True))
                n += 1
                break
    return out


def limit(floor: float, word: str) -> int:
    """How many of one word a room of this floor may have."""
    from .walls import MORE, SAME, STORES
    return (1 if word in fuller.said()["one"] else SAME + (word in STORES)) + int(floor // (2 * MORE))


def main(place: str, src: Path, names: list, runs: Path | None = None) -> int:
    from . import furnish, household
    pieces, rc = enough.table(src), 0
    for r in names:
        f = src / r / "furnish.json"
        if not f.exists() or not (his := json.loads(f.read_text())).get("things"):
            print(f"{r}: no list to add to: its author writes what the room is known by first")
            rc = 1
            continue
        record = json.loads((src / r / "room.json").read_text())
        ran = (runs or Path.home() / ".argonia/scratch/furnish") / place / r
        new = (ran / "taken.json").exists() and (ran / "taken.json").stat().st_mtime > f.stat().st_mtime
        taken, solved = ((json.loads((ran / q).read_text()) if new and (ran / q).exists() else {}) for q in ("taken.json", "solved.json"))
        gone = refused(his, taken)
        his["things"] = [t for t in his["things"] if t["id"] not in gone]
        kind, (floor, wall) = enough.like(place, r, record, his), enough.size(place, r, record)
        need = shortfall(kind, floor, wall, his, pieces, taken)
        if not any(need):
            print(f"{r}: nothing to add")
            continue
        who = household.facts(place, r, record)
        ours = fuller.of_kind(his.get("kind") or "home", int(who.get("wealth") or 2), f"{record.get('title') or ''} {who.get('trade') or ''}".lower())[0]
        stand, hang, _over = fuller.words(ours, str(who.get("culture") or ""), int(who.get("wealth") or 2), str(who.get("trade") or "").lower())
        kit = furnish.kit_put(src / r)
        solids = [(q[:3], q[3:6], np.reshape(q[6:], (3, 3))) for q in json.loads((src / r / "solids.json").read_text())]
        drawn = np.load(src / r / "shell.npy") if (src / r / "shell.npy").exists() else None
        room = kit.Room(record, kit.Boxes(solids) if drawn is None else kit.Drawn(drawn, solids), pieces)
        at = {t["id"]: t["position"] for t in solved.get("things") or [] if t["result"] == "PLACED" and t.get("position")}
        before, posed = furnish.kit_check(src / r, record, his, solids, pieces, drawn)
        at = {t["id"]: t["pose"] for t in posed["things"] if t.get("pose")} | at
        stood = [flat(kit.Thing(t, pieces[t["piece"]], at[t["id"]])) for t in his["things"] if t["id"] in at and (pieces.get(t.get("piece")) or {}).get("layers") and pieces[t["piece"]]["kind"] != "rug"]
        owner = next((t["owner"] for t in his["things"] if t.get("owner")), None)
        had = Counter(t.get("piece") for t in his["things"])
        most = partial(limit, floor)
        got, tried, first = [], set(), 1 + max((int(m[1]) for t in his["things"] if (m := re.match(r"fill-(\d+)", t["id"]))), default=0)
        for go in range(2 * GOES):         # the later goes add nothing: a row taken out may move what was slid along beside it
            left = need[0] - sum(math.prod(pieces[q["piece"]]["size"][:2]) for q in got if "against" in q["put"]), need[1] - sum(max(pieces[q["piece"]]["size"][:2]) for q in got)
            new = rows(room, stood, dict(stand=stand, hang=hang), left, most, had, r, kit.Unput, tried, first) if go < GOES and max(left) > 0 else []
            first += len(new)
            trial = {**his, "things": [*his["things"], *got, *new]}
            faults = [q for q in furnish.kit_check(src / r, record, trial, solids, pieces, drawn)[0] if q not in before and not q[1].startswith(WANTS)]
            bad = {q["id"] for q in [*got, *new] if any(i == q["id"] or re.search(rf"\b{q['id']}\b", w) for i, w in faults)}
            for q in [*got, *new]:
                if q["id"] in bad:
                    room.things.pop(q["id"], None)
                    had[q["piece"]] -= 1
            stood = [q for q in stood if q[-1] not in bad]
            got = [q for q in [*got, *new] if q["id"] not in bad]
            if not bad and (not new or go >= GOES - 1):
                break
        what = fuller.said()["goods"].get(ours, "household")
        for q in list(got) if owner else []:
            if q["role"] == "container":
                q.update(owner=owner, contents="stores")
            elif pieces[q["piece"]]["kind"] in ("table", "shelf") and pieces[q["piece"]].get("tops"):
                got.append(dict(id=f"{q['id']}-holds", goods=what, role="goods", owner=owner, put={"on": q["id"]}, why="", fill=True))
        his["things"] += got
        f.write_text(json.dumps(his, indent=1 if "\n" in f.read_text().strip() else None, ensure_ascii=False) + "\n")
        print(f"{r}: {len(gone)} refused rows taken out, {sum('piece' in q for q in got)} written for {need[0]:.1f} m2 of floor and {need[1]:.1f} m of wall: {', '.join(q['piece'] for q in got if q.get('piece')) or 'no free wall for any'}")
    return rc
