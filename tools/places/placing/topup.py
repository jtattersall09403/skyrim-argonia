"""A room's list brought up to its count, after its author has written what the room is known by: the rest of its stores, stands and hangings.

    python -m tools.places furnish <place> --fill --rooms A,B
    python -m tools.places furnish <place> --spot "<piece>" --rooms A       where such a piece can still stand, as `put`s to write
    python -m tools.places furnish <place> --spot free --rooms A            all the floor and wall still free in the room, as `put`s that fit together

What the last run of the room refused is taken out of the list (never what must stand), and rows are written for the floor and the wall that are still short.
Each is a thing such a household or trade has (fuller.json: its trade's own first, then its kind of room's by whose house it is), put `against` a length of wall
the kit's own finder says is free, clear of all that stands: where the last run stood it, else where the list puts it. The kit's own check then reads the room with them in, and one that stands
on a stair well, before a door or in somebody's way goes to the next free length. The run finds the exact spot, so this needs no game file. Nothing here says who a room belongs to: that is the author's, and a list with no such rows is refused by `lists` first."""
from __future__ import annotations

import json
import math
import re
import statistics
import zlib
from collections import Counter
from functools import partial
from pathlib import Path

import numpy as np

from . import enough, fuller, known

CLEAR = 0.12         # m between a new thing and what stands
BEFORE = 0.6         # m of ground a person has before a stand or a shelf
PAST = 1.25          # of the shortfall: a row or two of any list finds no place
SHARES = (0.5, 0.2, 0.8, 0.35, 0.65, 0.05, 0.95, 0.12, 0.28, 0.42, 0.58, 0.72, 0.88)       # along a wall: its middle, its ends, then what is left between
SIDES = "nesw"
MANY = 4             # things taken out for one that must stand
GOES = 4             # times the kit's check is asked, each with what it refused tried elsewhere
WANTS = ("a container wants", "nothing lies on it", "it is bare")      # said of a row before its goods and its owner are written


def refused(furnish: dict, taken: dict) -> set:
    """The rows the last run left out that need not stand, with what they were to carry."""
    rows = {r["id"]: r for r in furnish["things"]}
    out = {i for i in taken.get("back") or {} if i in rows and not rows[i].get("must")}
    while more := {r["id"] for r in furnish["things"] if r["id"] not in out and not r.get("must") and {(r.get("put") or {}).get(k) for k in ("on", "at", "over", "beside")} & out}:
        out |= more
    return out


def make_way(furnish: dict, taken: dict) -> dict:
    """{a row that need not stand: the one it keeps out}: where what must stand found no place for what the run says stood at it, met it or wanted a way past it.
    A must-stand kept out by more than MANY is itself what is in the way, and its author's to move."""
    rows, said, out = {r["id"]: r for r in furnish["things"]}, taken.get("back") or {}, {}
    for i in taken.get("owed") or []:
        why = str(said.get(i) or "")
        to = [q.split(" user ")[0].strip() for q in re.findall(r"(?:reach|body)/([^,;(]*)", why)]
        if any(q not in rows for q in to):        # it would shut a door or a stair off: what it shuts off with them is not in its way, and taking that out opens nothing
            why = re.sub(r"(?:reach|body)/[^,;(]*", "", why)
        named = [j for j in rows if j != i and re.search(rf"(?<![\w-]){re.escape(j)}(?![\w-])", why)]
        free = [j for j in named if not rows[j].get("must") and rows[j].get("role") != "goods" and j not in said]
        if free and len(free) <= MANY:
            out.update({j: i for j in free})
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


def uses(room) -> list:
    """The parts of the room its builder gave a use. From one in a wing built aslant its walls are seen, which no share of the whole floor's sides comes to."""
    return [n for n, p in room.parts.items() if not n.startswith("zone:") and not p.get("door") and not p.get("role")]


def rows(room, stood: list, words: dict, need: tuple[float, float], most, had: dict, seed: str, unput=ValueError, tried: set | None = None, first: int = 1) -> list:
    """The rows that make up `need`, each on a free length of wall. `room`: the kit's own Room; `words`: {stand, hang}; `most`: how many of a word a room may have."""
    out, got, start = [], [0.0, 0.0], zlib.crc32(seed.encode())
    zones = [z for z in room.parts if z.startswith("zone:")]
    spots = [(z, s, a) for a in SHARES for z in zones for s in SIDES] + [(n, s, a) for a in (0.5, 0.15, 0.85) for n in uses(room) for s in SIDES]
    tried = set() if tried is None else tried
    for how, of, k in (("against", words["stand"], 0), ("hung", words["hang"], 1), ("against", words["stand"], 1)):      # the floor, then the wall by what hangs, then by more that stands
        of = [w for w in of if (room.pieces.get(w) or {}).get("layers")]
        n = start % len(of) if of else 0
        size = {w: math.prod(room.pieces[w]["size"][:2]) for w in of}
        big = {w for w in of if size[w] >= statistics.median(size.values())} if of else set()
        for z, s, a in spots:
            if not of or got[k] >= need[k]:
                break
            if (z, s, a) in tried:
                continue
            turn = [of[(n + j) % len(of)] for j in range(len(of))]
            if k == 0:          # square metres are what is wanted: a jar on the middle of a wall left no room there for a shelf, and a room a third full
                turn = [*(w for w in turn if w in big and had.get(w, 0) < most(w)), *(w for w in turn if w not in big)]
            for w in turn if k == 0 else turn[:4]:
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


class Open:
    """A builder's room with its list standing in it: where the last run stood each thing, else where the list puts it."""

    def __init__(self, place: str, src: Path, name: str, pieces: dict, runs: Path | None = None):
        from . import furnish
        self.name, self.folder, self.pieces = name, src / name, pieces
        self.file = self.folder / "furnish.json"
        self.his = json.loads(self.file.read_text()) if self.file.exists() else {}
        self.record = known.record(place, name, json.loads((self.folder / "room.json").read_text()))
        ran = (runs or Path.home() / ".argonia/scratch/furnish") / place / name
        new = self.his and (ran / "taken.json").exists() and (ran / "taken.json").stat().st_mtime > self.file.stat().st_mtime
        self.taken, self.solved = ((json.loads((ran / q).read_text()) if new and (ran / q).exists() else {}) for q in ("taken.json", "solved.json"))
        self.check = furnish.kit_check
        self.measure()

    def measure(self) -> None:
        """A word of ours the kit's table has no shape for is measured from its model, as the run measures it; with no model here its rows are not read."""
        from . import table
        ours, gone = table.words(), set()
        for w in {t.get("piece") for t in self.his.get("things") or []}:
            if w and not (self.pieces.get(w) or {}).get("layers") and not w.startswith("ware:"):
                try:
                    self.pieces[w] = table.kept(w, ours[w])
                except (Exception, SystemExit):  # noqa: BLE001 - whatever the reader of models says of one that is not here
                    gone.add(w)
        if gone:
            print(f"{self.name}: no shape here for {', '.join(sorted(gone))}: where they stand is not known to this reading")
        self.unread = [t["id"] for t in self.his.get("things") or [] if t.get("piece") in gone]

    def read(self, *more) -> dict:
        """The list with these rows added, less what has no shape here: what is asked about, never what is written."""
        return {**self.his, "things": [*(t for t in self.his["things"] if t["id"] not in self.unread), *more]}

    def stand(self) -> None:
        from . import furnish
        self.kit = kit = furnish.kit_put(self.folder)
        self.solids = [(q[:3], q[3:6], np.reshape(q[6:], (3, 3))) for q in json.loads((self.folder / "solids.json").read_text())]
        self.drawn = np.load(self.folder / "shell.npy") if (self.folder / "shell.npy").exists() else None
        self.room = kit.Room(self.record, kit.Boxes(self.solids) if self.drawn is None else kit.Drawn(self.drawn, self.solids), self.pieces)
        self.before, posed = self.check(self.folder, self.record, self.read(), self.solids, self.pieces, self.drawn)
        at = {t["id"]: t["pose"] for t in posed["things"] if t.get("pose")}
        at |= {t["id"]: t["position"] for t in self.solved.get("things") or [] if t["result"] == "PLACED" and t.get("position")}
        for t in self.his["things"]:
            if t["id"] in at and t.get("piece") in self.pieces:
                self.room.things[t["id"]] = kit.Thing(t, self.pieces[t["piece"]], at[t["id"]])
        self.stood = [flat(t) for t in self.room.things.values() if t.piece.get("layers") and t.piece["kind"] != "rug"]

    def grow(self, more, goes: int = GOES) -> list:
        """The rows `more(what stands already of them)` gives, less each one the kit's check refuses with all of them in: asked again until none is."""
        got: list = []
        for go in range(2 * goes):         # the later goes add nothing: a row taken out may move what was slid along beside it
            new = more(got) if go < goes else []
            trial = self.read(*got, *new)
            faults = [q for q in self.check(self.folder, self.record, trial, self.solids, self.pieces, self.drawn)[0] if q not in self.before and not q[1].startswith(WANTS)] if got or new else []
            bad = {q["id"] for q in [*got, *new] if any(i == q["id"] or re.search(rf"(?<![\w-]){re.escape(q['id'])}(?![\w-])", w) for i, w in faults)}
            for i in bad:
                self.room.things.pop(i, None)
            self.stood = [q for q in self.stood if q[-1] not in bad]
            got = [q for q in [*got, *new] if q["id"] not in bad]
            if not bad and (not new or go >= goes - 1):
                break
        return got


ROLE = dict(container="container", table="table", seat="seat", bed="bed", light="light")


def wheres(room, piece: dict):
    """Each relation a piece might stand by, the likeliest first: on or against a wall by its kind, then free on the floor about the middle of a part of the room."""
    zones = [z for z in room.parts if z.startswith("zone:")]
    parts = [n for n, p in room.parts.items() if not p.get("door") and not p.get("role")]
    if piece["kind"] == "over":         # it hangs from what is over it, a beam or a joist, and never from a wall
        yield from ({"over": n, "where": list(at)} for at in ((0.5, 0.5), (0.25, 0.5), (0.75, 0.5), (0.5, 0.25), (0.5, 0.75)) for n in parts)
        return
    how = "hung" if piece["kind"] == "hung" else "against"
    high = {"height": round(max(1.5, 1.0 + piece["size"][2] / 2), 2)} if how == "hung" else {}
    yield from ({how: s, "in": z, "along": a, **high} for a in SHARES for z in zones for s in SIDES)
    yield from ({how: s, "in": n, "along": 0.5, **high} for n in uses(room) for s in SIDES)
    if how == "against":
        steps = sorted(((x / 2, y / 2) for x in range(-2, 3) for y in range(-2, 3)), key=lambda q: abs(q[0]) + abs(q[1]))
        yield from ({"middle": n, "faces": s, "by": list(by)} for by in steps for n in [*parts, *([a, b] for i, a in enumerate(zones) for b in zones[i + 1:])] for s in "sn" + "ew")


def probe(kind: str, w: float, d: float, h: float) -> dict:
    """A plain piece of a size, to ask a room with."""
    box = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]]
    return dict(form="probe", kind=kind, size=[w, d, h], middle=[0.0, 0.0], front="-y", tops=[], layers=[dict(z=[0.0, h], outlines=[box])])


PROBES = {"0.9 m wide on the floor": ("store", 0.9, 0.45, 1.0), "0.5 m wide on the floor": ("store", 0.5, 0.45, 0.8), "0.6 m wide on the wall": ("hung", 0.6, 0.05, 0.6)}


def spot(place: str, src: Path, names: list, word: str, most: int = 6) -> int:
    """Where a piece can stand in each room with all its list in it, as `put`s ready to write, each proved by the kit's check beside the others."""
    pieces = enough.table(src)
    asked = [word]
    if word == "free":
        pieces, asked, most = {**pieces, **{w: probe(*q) for w, q in PROBES.items()}}, list(PROBES), 10 ** 6
    elif not (pieces.get(word) or {}).get("layers"):
        print(f"no piece is called '{word}'")
        return 1
    for r in names:
        o = Open(place, src, r, pieces)
        o.his = o.his or dict(things=[])
        o.stand()
        ways, n = ((w, put) for w in asked for put in wheres(o.room, pieces[w])), 0

        def more(got, o=o, ways=ways):
            nonlocal n
            new = []
            for word, put in ways:
                if len(got) + len(new) >= most:
                    break
                row = dict(id=f"spot-{n}", piece=word, role=ROLE.get(pieces[word]["kind"], "store"), why="asked", put=put)
                try:
                    seen = flat(o.room.put(row))
                except o.kit.Unput:
                    continue
                if not fits(seen, o.stood, "hung" in put):
                    o.room.things.pop(row["id"], None)
                    continue
                n += 1
                o.stood.append((*seen, row["id"]))
                new.append(row)
            return new
        got = o.grow(more, 2 * GOES)
        for w in asked:
            wide, deep, high = pieces[w]["size"]
            its = [q["put"] for q in got if q["piece"] == w]
            print(f"{r}: '{w}' ({wide:.2f} by {deep:.2f}, {high:.2f} high) can stand " + (f"at {len(its)}:" if its else "nowhere " + ("else " if len(asked) > 1 else "") + "with all of its list in it"))
            print("".join(f"  {json.dumps(q)}\n" for q in its), end="")
    return 0


def main(place: str, src: Path, names: list, runs: Path | None = None) -> int:
    from . import household
    pieces, rc = enough.table(src), 0
    for r in names:
        o = Open(place, src, r, pieces, runs)
        his, record = o.his, o.record
        if not his.get("things"):
            print(f"{r}: no list to add to: its author writes what the room is known by first")
            rc = 1
            continue
        way = make_way(his, o.taken)
        if way:
            print(f"{r}: taken out for what must stand: {', '.join(f'{j} for {i}' for j, i in way.items())}")
        gone = refused(dict(his, things=his["things"]), dict(o.taken, back={**(o.taken.get("back") or {}), **way}))
        stood_on = [pieces[t["piece"]]["size"] for t in his["things"] if t["id"] in way and t.get("piece") in pieces]
        his["things"] = [t for t in his["things"] if t["id"] not in gone]
        kind, (floor, wall) = enough.like(place, r, record, his), enough.size(place, r, record)
        need = shortfall(kind, floor, wall, his, pieces, o.taken)
        need = need[0] + sum(math.prod(s[:2]) for s in stood_on), need[1]
        if not any(q > 0 for q in need):
            if way:
                o.file.write_text(json.dumps(his, indent=1, ensure_ascii=False) + "\n")
            print(f"{r}: nothing to add")
            continue
        who = household.facts(place, r, record)
        ours = fuller.of_kind(his.get("kind") or "home", int(who.get("wealth") or 2), f"{record.get('title') or ''} {who.get('trade') or ''}".lower())[0]
        stand, hang, _over = fuller.words(ours, str(who.get("culture") or ""), int(who.get("wealth") or 2), str(who.get("trade") or "").lower())
        o.stand()
        owner = next((t["owner"] for t in his["things"] if t.get("owner")), None)
        tried, first = set(), 1 + max((int(m[1]) for t in his["things"] if (m := re.match(r"fill-(\d+)", t["id"]))), default=0)

        def more(got, o=o, need=need, words=dict(stand=stand, hang=hang), floor=floor, tried=tried):
            nonlocal first
            left = need[0] - sum(math.prod(pieces[q["piece"]]["size"][:2]) for q in got if "against" in q["put"]), need[1] - sum(max(pieces[q["piece"]]["size"][:2]) for q in got)
            had = Counter(t.get("piece") for t in [*o.his["things"], *got])
            new = rows(o.room, o.stood, words, left, partial(limit, floor), had, o.name, o.kit.Unput, tried, first) if max(left) > 0 else []
            first += len(new)
            return new
        got = o.grow(more)
        floor_, wall_ = (sum(v) for v in zip(*((math.prod(s[:2]) if "against" in q["put"] else 0.0, max(s[:2])) for q in got for s in [pieces[q["piece"]]["size"]]), strict=True)) if got else (0.0, 0.0)
        what = fuller.said()["goods"].get(ours, "household")
        for q in list(got) if owner else []:
            if q["role"] == "container":
                q.update(owner=owner, contents="stores")
            elif pieces[q["piece"]]["kind"] in ("table", "shelf") and pieces[q["piece"]].get("tops"):
                got.append(dict(id=f"{q['id']}-holds", goods=what, role="goods", owner=owner, put={"on": q["id"]}, why="", fill=True))
        his["things"] += got
        o.file.write_text(json.dumps(his, indent=1 if "\n" in o.file.read_text().strip() else None, ensure_ascii=False) + "\n")
        print(f"{r}: {len(gone)} refused rows taken out, {sum('piece' in q for q in got)} written, {floor_:.1f} m2 of floor and {wall_:.1f} m of wall, of the {max(need[0], 0):.1f} m2 and {max(need[1], 0):.1f} m wanted: {', '.join(q['piece'] for q in got if q.get('piece')) or 'no free wall for any'}")
    return rc
