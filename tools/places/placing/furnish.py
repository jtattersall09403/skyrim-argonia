"""A room whose builder furnished it: `furnish.json` beside `room.json`, taken in with one run.

    python -m tools.places.placing furnish <place> <room> [--from FOLDER] [--out DIR] [--no-sheet]

The builder said how each main piece stands to the room and to the others (`put`, docs/furnish-while-building.md in
the city kit's repository). His pose is not used: the kit's own put.py works the same relation out again here on the
room's drawn triangles with each piece's real reach. Each is then let down until it touches, the goods are laid on the
real tops, the room is proved whole once, and only the rows that changed are written. What fails is one line for the
builder (`back.txt`): a relation, a piece or the room is his to change, never the pose here.
"""
from __future__ import annotations

import functools
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

from . import fast, quicker
from .lay import number

HERE = Path(__file__).parent
MOVED = 0.05         # a piece that comes to stand this far from where the kit's check had it is said
SOLD = 7             # kinds on a selling top: the middle of Skyrim's own shop counters (newworld/sources/life/skyrim_counters.json)
OWN = 3              # a trade with this many kinds of its own sells those and nothing of the household's
FELL = 0.1           # more of a room's laid goods than this, and more than one, let go for want of a solid shelf is the shelves' fault, and the room is not done
VARIED = 5           # fewer shapes than this on one top read as one thing copied
GROWN = 0.4          # m: a selling top is dressed to its slab's own edge, which its builder's box may stop this far short of
SLAB = 0.16          # m: less than this over a level is no shelf
STEPPED = 1.0        # m: a stand of shelves lower than this is seen from over it and set out as a counter is
OPEN = ("King of the Murkmire.esp:08EADD", "ware:DeepBasket", "ware:OpenCrate")      # what is seen into from above
SHUT_IN = 2.2      # m: how near a bed or a work place a jar stands that shuts it in (a bed's half length and a body's way past)
MUST = ("bed", "station")      # what a room is not written without where its builder said `must`, and any bed; another `must` is owed, and the rest stands


def kit_put(folder: Path):
    """The kit's put.py, of the same checkout the room came from."""
    f = next((p / "kits/core/furnish/put.py" for p in folder.resolve().parents if (p / "kits/core/furnish/put.py").exists()), None)
    if f is None:
        raise SystemExit(f"furnish: no kits/core/furnish/put.py above {folder}: give the room's own folder in the kit's checkout (--from)")
    spec = importlib.util.spec_from_file_location("kit_furnish_put", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return quicker.quicken(m)


def kit_check(folder: Path, record: dict, furnish: dict, solids: list, pieces: dict, drawn=None) -> tuple[list, dict]:
    """([(id, words)], the list with every pose worked out): the kit's own check of the room, from the checkout it came from. Nothing given is changed."""
    import copy
    f = next(p / "kits/core/furnish/check.py" for p in folder.resolve().parents if (p / "kits/core/furnish/check.py").exists())
    sys.path.insert(0, str(f.parents[1]))
    try:
        spec = importlib.util.spec_from_file_location("kit_furnish_check", f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        quicker.quicken(sys.modules[m.Boxes.__module__])
        quicker.quicken_check(m)
        his = copy.deepcopy(furnish)
        faults = m.check(copy.deepcopy(record), his, solids, dict(pieces=pieces, digest=furnish.get("table")), **({} if drawn is None or "drawn" not in m.check.__code__.co_varnames else {"drawn": drawn}))[0]
    finally:
        sys.path.remove(str(f.parents[1]))
    return faults, his


def out_of_reach(folder: Path, record: dict, furnish: dict, solids: list, pieces: dict, drawn=None, posed: dict | None = None) -> dict:
    """{id: words} of the beds, seats and work places nobody can come to and use, by the kit's own check run here again:
    a builder who hands over past his check is told the same thing by the intake. `posed` is told where each thing stood."""
    faults, his = kit_check(folder, record, furnish, solids, pieces, drawn)
    if posed is not None:
        posed.update({r["id"]: r["pose"] for r in his["things"] if r.get("pose")})
    return {i: w for i, w in faults if w.startswith("nobody ")}


class Drawn:
    """The room's drawn triangles, asked the way put.py asks its boxes."""

    def __init__(self, rays, solids):
        self.solid = None      # the game's own solid of the room, asked as `cast` is; none where the room has none
        self.rays, self.solids = rays, solids
        self.reach = np.einsum("nij,nj->ni", np.abs(solids.R), solids.h) + 1e-6 if hasattr(solids, "R") and len(solids.R) else None

    def cast(self, o, d, most=30.0):
        return self.rays.far(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)

    def inside(self, p, skin=0.0):
        """As the solids' own, asked only of those that reach the points: a room has some thousands."""
        if self.reach is None:
            return self.solids.inside(p, skin)
        s = self.solids
        return fast.inside(np.asarray(p, float), s.c, s.h, s.R, self.reach, skin)


def real(words: list, table: dict) -> tuple[dict, list]:
    """The table's rows of the pieces used, their outlines drawn from the real shape instead (table.py), and those
    whose shape is no longer the one the table was measured from."""
    from . import table as shapes
    out, stale = {}, []
    for w in dict.fromkeys(words):
        if w in table and w in shapes.words():
            out[w] = shapes.row(w, shapes.words()[w], exact=True)
            if out[w]["digest"] != table[w].get("digest"):
                stale.append(w)
    return out, stale


def standing_as(rows: list, table: dict, back: dict, fine: dict | None = None) -> tuple[list, dict, list, dict]:
    """(the rows whose piece is at hand, their pieces of the table, those measured from another shape, {word: base}).
    A piece the city's own session made is taken in here; one whose model did not come is told in `back`.
    `fine`: the words that stand as a finer make here (table.fine)."""
    from tools.places.ware import key_of, made

    from . import table as shapes
    pieces, stale = real([r["piece"] for r in rows if r.get("piece")], table)
    ours = {w: table[w] for r in rows if (w := r.get("piece")) in table and made.of(table[w]["form"])}
    own, lost = made.take_in(ours) if ours else ({}, {})
    back.update({r["id"]: lost[r["piece"]] for r in rows if r.get("piece") in lost})
    pieces.update({w: ours[w] for w in own})
    pieces.update({w: shapes.row(w, dict(shapes.words()[w], base=b), exact=True) for w, b in (fine or {}).items() if w in pieces})
    key = {w: own.get(w) or (key_of(p["form"][5:]) if p["form"].startswith("ware:") else p["form"]) for w, p in pieces.items()}
    return [r for r in rows if r["id"] not in back], pieces, stale, key


def stall_kind(row: dict, said: dict) -> dict:
    """What sort of stall a row for sale is, by its own words."""
    return next(k for k in said["kinds"] if re.search(rf"\b({k['of']})", " ".join(str(row.get(w) or "") for w in ("id", "owner", "why"))))


def stall_rows(furnish: dict, record: dict, table: dict) -> list:
    """What each selling counter out of doors has hung over it and stocked at its back and its ends, by relation as a builder
    writes it, up to what Skyrim's own stalls have (goods.json, `stalls`); what its builder wrote there counts first."""
    said = json.loads((HERE / "goods.json").read_text())["stalls"]
    spots, out = {q["id"]: q for q in record.get("reserves") or [] if q.get("id")}, []
    for r in furnish["things"]:
        at = (r.get("put") or {}).get("on")
        if r.get("goods") != "for sale" or at not in spots or at in {q["put"]["over"] for q in out if "over" in q["put"]}:
            continue
        kind = stall_kind(r, said)
        by = [q for q in furnish["things"] if q.get("role") not in ("goods", "seat", "light")]
        hung = [q["put"]["where"] for q in by if (q.get("put") or {}).get("over") == at and q["put"].get("where")]
        near = {at}
        for _ in range(3):              # what stands by what stands by it is its stock too
            near |= {q["id"] for q in by if (q.get("put") or {}).get("at") in near}
        a, (w, d) = spots[at]["position"][3], spots[at]["extent"][:2]
        k = int(abs(w * np.sin(a)) + abs(d * np.cos(a)) > abs(w * np.cos(a)) + abs(d * np.sin(a)))       # it runs north and south
        words = [q for q in kind["hung"] if q in table]
        free = [u for u in (0.5, 0.15, 0.85, 0.32, 0.68) if all(abs(u - h[k]) > 0.14 for h in hung)]
        for n, u in enumerate(free[:max(0, said["hung"] - len(hung))] if words else ()):
            out.append(dict(id=f"{at}-hung-{n + 1}", piece=words[n % len(words)], role="dressing", why="hung from the stall's frame",
                            put=dict(over=at, where=[0.45, u] if k else [u, 0.45])))
        words = [q for q in kind["stock"] if q in table]
        sides = [dict(side="back", slide=1), dict(side="back", slide=-1), dict(side="left", slide=0.6), dict(side="right", slide=-0.6),
                 dict(side="back", slide=1, gap=0.6), dict(side="back", slide=-1, gap=0.6), dict(side="left", slide=-0.6), dict(side="right", slide=0.6)]
        for n, q in enumerate(sides[:max(0, said["stock"] - len(near) + 1)] if words else ()):
            out.append(dict(id=f"{at}-stock-{n + 1}", piece=words[n % len(words)], role="store", why="the stall's stock", sells=r["id"], put={"at": at, "gap": 0.06, **q}))
    return out


def moved_room(his: dict, ours: dict) -> list:
    """The spots of the builder's record that are elsewhere in the room taken in here: he furnished another export of it."""
    near = [q["position"][:3] for q in ours.get("reserves") or []]
    lost = [q.get("id") or q["role"] for q in his.get("reserves") or [] if q["role"] != "light"
            and min((float(np.linalg.norm(np.subtract(q["position"][:3], p))) for p in near), default=9.0) > MOVED]
    if his.get("arrival") and ours.get("arrival") and np.linalg.norm(np.subtract(his["arrival"][:3], ours["arrival"][:3])) > MOVED:
        lost.append("the way in")
    return lost


def said_wrong(rows: list, pieces: dict) -> dict:
    """{id: words} of the rows that are not taken as they are written."""
    bad = {}
    for r in rows:
        if r.get("made") and not r.get("piece"):
            bad[r["id"]] = f"it is asked for and not made yet: {r['made']}"
        elif not r.get("put"):
            bad[r["id"]] = "it has no `put`: a pose with no relation is not taken"
        elif r.get("role") != "goods" and r.get("piece") not in pieces:
            bad[r["id"]] = f"no piece is called '{r.get('piece')}'"
    return bad


def _along(row: dict, t) -> list | None:
    """The way a piece may slide a hand's breadth and still stand as its relation says: along its own back."""
    if t.on is not None or not {"against", "hung", "at", "middle"} & set(row["put"]):
        return None
    v = t.way(t.piece["front"])
    return [round(float(-v[1]), 4), round(float(v[0]), 4)]


GREAT = ("temple", "hall", "guard", "office", "inn", "shop", "works")      # a room about one thing, which its door looks at
SHOPS = ("shop", "inn", "works")


LEDGES = ("ruin", "cave", "mine", "lair", "wreck", "dungeon")       # wild rooms: their level ledges are rock or wreckage, never shelves


def has_shelves(furnish: dict) -> bool:
    """Whether the shell's own level ledges are shelves to fill: never in a wild room, nor where the builder says `"shelves": false`."""
    return furnish.get("kind") not in LEDGES and furnish.get("shelves") is not False


COUNTER = 1.25        # m: a top no higher than this is looked down on
SHELF = 0.45         # m: a top built into the wall no deeper than this is a shelf
STOCKED = 0.3         # m: a ware lower than this is sold off a shelf or a counter, never off the floor
STANDS = 0.12         # m: a thing lower than this is put on a top, not stood on the floor along a wall
OVER_FIRE = 0.45      # m: a pot, a spit or a grate this near a fire's middle is that fire's own
LITTLE_FLAMES = ("candle", "lamp", "lantern", "sconce", "torch")


def _rings(step: float, n: int, over: int = 0) -> list:
    return sorted(((i * step, j * step) for i in range(-n, n + 1) for j in range(-n, n + 1) if max(abs(i), abs(j)) > over), key=lambda q: (round(q[0] ** 2 + q[1] ** 2, 6), q))


EASE = _rings(0.03, 3) + _rings(0.06, 6, 1)       # to 0.36 m: a pier or a sill the plain box did not know stands a hand and more into a berth


OUT = (0.02, 0.04, 0.07, 0.1)        # m: a piece whose back meets what stands proud of the drawn wall is drawn out from it so far


def as_he_stood_them(put, record: dict, rows: list, world, pieces: dict) -> tuple:
    """(the room, {id: why not}, the rows): each piece by its relation, and one the relation now brings elsewhere (more than
    MOVED: the drawn walls are not quite the boxes its builder laid it against) where its builder's own check had it, drawn a
    little off its wall if need be; the relation's place comes behind that. What is said to stand by it or on it goes with it."""
    room, why = put.lay(record, rows, world, pieces)
    his = {r["id"]: r["pose"] for r in rows if r.get("pose") and r["id"] in pieces_on_floor(rows, pieces)
           and (r["id"] not in room.things or np.linalg.norm(np.subtract(room.things[r["id"]].pose[:3], r["pose"][:3])) > MOVED)}
    if not his:
        return room, why, rows
    again, why = put.lay(record, rows, world, pieces, standing=his)
    out = []
    for r in rows:
        a, b = room.things.get(r["id"]), again.things.get(r["id"])
        near = []
        if r["id"] in his:
            f = b.way(b.piece["front"])
            at = stands_at(b)
            near = [[at[0] + d * f[0], at[1] + d * f[1], *at[2:]] for d in OUT]
        if a is not None and b is not None and np.linalg.norm(np.subtract(a.pose[:3], b.pose[:3])) > MOVED:
            near.append(stands_at(a))
        out.append(dict(r, places=[*near, *r.get("places", ())]) if near else r)
    return again, why, out


def pieces_on_floor(rows: list, pieces: dict) -> set:
    """The rows whose piece stands on the floor by a relation to the room or to another piece."""
    return {r["id"] for r in rows if r.get("piece") in pieces and not {"on", "over", "hung"} & set(r.get("put") or {})}


def _eased(row: dict, pose: list) -> list:
    """The other spots of a thing that fills a berth or a niche, the nearest first and none half a metre away: its place
    was given for a plain box, and the real wall may lean in or a blanket hang wider than the frame."""
    return [[pose[0] + dx, pose[1] + dy, *pose[2:]] for dx, dy in EASE] if "fills" in row["put"] else []


def tip(base: str) -> tuple:
    """Where a hung thing is tied: the middle of its highest points, in its own frame."""
    b = _body(base, lies=False)
    q = b.tris.reshape(-1, 3)
    return (*map(float, q[q[:, 2] > b.hi[2] - 0.02][:, :2].mean(0)), float(b.hi[2]))


def let_down(room, t, z: float, top: tuple, foot: bool = True) -> dict:
    """The cord that lets a hung thing down, and its place under it: cords are made in quarters of a metre, so the thing hangs
    as near under the wanted height as one of them reaches, never lower. top: where its own highest point is, over its foot. Without a wanted `foot` it hangs by its shape's nearest beam:
    where its own tie is not at that beam (a sloping roof, a beam beside it) a cord reaches it, and it hangs lower by what the cord is over."""
    from .hung import TIED
    from .proposal import CORDS
    x, y = np.asarray(t.world(top[:2])).reshape(-1)[:2]
    head = z + top[2]
    gap = float(room.world.cast(np.array([[x, y, head - 0.02]]), [0.0, 0.0, 1.0])[0]) - 0.02
    if not foot and gap + 0.02 <= TIED:
        return {}
    cm = max((c for c in CORDS if c / 100 <= gap), default=0) if foot else min((c for c in CORDS if c / 100 >= gap), default=0)
    if not foot and not cm:
        return {}
    up = gap - cm / 100 + 0.006
    pose = [*t.pose[:2], z + up, float(np.degrees(t.pose[3]))]
    return dict(pose=pose, **({"cord": [cm, [float(x), float(y), head + up - 0.006]]} if cm else {}))


def on_frame(row: dict) -> list:
    """What dries on a frame that is modelled bare (goods.json, `frames`): hung along its own rail, each tied to the rail's
    underside where the rail is, at the frame's own pose."""
    said = json.loads((HERE / "goods.json").read_text())["frames"].get(row["word"])
    if not said:
        return []
    b, hung = _body(row["base"], lies=False), _body(said["hung"], lies=False)
    k = int(np.argmax((b.hi - b.lo)[:2]))
    high = b.tris[b.tris[:, :, 2].min(1) > b.hi[2] * 0.8].reshape(-1, 3)      # the rail, over the legs' crossing
    x, y, z, a = row["put_at"]["pose"]
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    out, wide = [], float((hung.hi - hung.lo)[:2].max()) + 0.12
    ends = (np.percentile(high[:, k], 5) + 0.35, np.percentile(high[:, k], 95) - 0.35)
    for n, u in enumerate(np.linspace(*ends, max(1, int((ends[1] - ends[0]) / wide) + 1))):
        q = np.array([0.0, 0.0, 0.5])
        q[k], q[1 - k] = u, np.median(high[:, 1 - k])
        up = _hit_up(b.tris, q)
        if up is None:
            continue
        top = q[2] + up + 0.01
        out.append(dict(id=f"{row['id']}-hung-{n + 1}", base=said["hung"], word=said["word"], role="dressing", front="-y", why=f"hung on {row['word']}", optional=True,
                        put_at=dict(pose=[x + q[0] * c - q[1] * s, y + q[0] * s + q[1] * c, z + top - float(hung.hi[2]), a + (37 * n) % 50 - 25], on=row["id"], air=True)))
    return out


def _hit_up(tris: np.ndarray, at: np.ndarray) -> float | None:
    """How far straight up from a point the lowest of these triangles is."""
    from .geom import Rays
    got = float(Rays(tris).cast(at[None], np.array([0.0, 0.0, 1.0]))[0][0])
    return got if np.isfinite(got) and got < 50 else None


COOKS_IN = r"\b(cooking|great|stew|soup) pot\b"       # a pot of these words is over a fire of the room or is not placed (owner: no pot beside a fire or with none)


def _over_fire(record: dict, x: float, y: float) -> dict | None:
    """The hearth or oven a thing stands over, never the candle a bed stands by."""
    return next((f for f in record.get("fires") or [] if f["kind"] not in LITTLE_FLAMES and np.hypot(f["at"][0] - x, f["at"][1] - y) < OVER_FIRE), None)


def needed(row: dict) -> bool:
    return row.get("role") == "bed" or bool(row.get("must")) and row.get("role") in MUST


def stands_at(t) -> list:
    """[x, y, z, degrees] of a thing as our side places it: by its footprint's middle and its underside. The kit's pose is
    the model's own origin, off the middle of a piece modelled so (a rail about its wall, a bench about its board)."""
    return [*map(float, t.middle()), float(t.pose[2]), float(np.degrees(t.pose[3]))]


def things(record: dict, furnish: dict, room, laid_out: dict) -> list:
    """The layout's things: each piece where its relation put it, with who stands at it."""
    from . import hung
    from . import table as shapes
    room.unhung = {}        # what is made to hang and has nowhere to: {id: why}
    held = list(dict.fromkeys(q["role"] for q in record.get("reserves") or [] if q["role"] != "light"))
    held += [q["was"] for q in record.get("reserves") or [] if q.get("was")]
    held += [i for r in furnish["things"] if (i := (r.get("put") or {}).get("fills"))]      # a sleeper gets up at the bed's own marker
    sat_at = {(r.get("put") or {}).get("at") for r in furnish["things"] if r.get("role") == "seat"}
    at_word, spare = {r["id"]: r.get("piece") or "" for r in furnish["things"]}, set()
    out = []
    for r in furnish["things"]:
        t = room.things.get(r["id"])
        if t is None or t.piece.get("run"):      # what a run of goods is made of is laid out by `goods`
            continue
        w, k = r["put"], t.piece["kind"]
        a = t.pose[3]
        x, y, z, deg = stands_at(t)
        on = t.on if t.on in room.things else None
        row = dict(id=r["id"], base=laid_out[r["piece"]], word=r["piece"], role=r.get("role"), front=t.piece["front"], why=r["why"],
                   put_at=dict(pose=[x, y, z, deg], on=on, air=k in ("hung", "over"), along=_along(r, t)))
        if near := [*_eased(r, row["put_at"]["pose"]), *r.get("places", ())]:
            row["put_at"]["or"] = near
        if (lean := shapes.words().get(r["piece"], {}).get("tip")):      # a flat thing hung up: a map, a tapestry
            row["tip"] = lean
        if row["base"] in hung.frames():        # a pot hangs over its fire from its own frame, or the room has none
            fire = hung.fire_of([*(record.get("fires") or []), *hung.stood(room, laid_out)], x, y)
            his = room.things[on] if on and "frame" in at_word.get(on, "") else None       # the frame its builder made for this fire
            if his and hung.stands(room.world.cast, laid_out[at_word[on]], his.pose):
                got = {"pose": row["put_at"]["pose"], "or": [], "frame": None}
            else:
                got = hung.over(room.world.cast, row["base"], fire, a) if fire else None
                spare.add(on)
            if got is None:
                room.unhung[r["id"]] = f"{r['piece']} is made to hang: " + (
                    "no spit or stand of it fits over the fire at " + ", ".join(f"{v:.2f}" for v in fire["at"][:2]) if fire else "the room has no open fire to hang it over")
                continue
            row["put_at"].update({k: got[k] for k in ("pose", "or", "frame")}, on=None if got["frame"] else on, air=True, along=None, fire=True)
            fire = None
        else:
            fire = _over_fire(record, x, y)
            if fire is None and re.search(COOKS_IN, r["piece"]):
                room.unhung[r["id"]] = f"{r['piece']} is cooked in and stands over no fire: put it on a hearth's fire, or stand a bin or a jar there"
                continue
        if (room.parts.get(t.on) or {}).get("role") == "light" or fire:      # a pot on the fire stands where the fire is
            row["put_at"]["fire"] = True
            if fire and t.on is None and k != "over":        # the same place with its cook on another side of the flame
                fx, fy = fire["at"][:2]
                row["put_at"]["or"] = [*row["put_at"].get("or", []), *([fx + (x - fx) * c - (y - fy) * s, fy + (x - fx) * s + (y - fy) * c, z, float(np.degrees(a)) + n]
                                       for n, c, s in ((180.0, -1, 0), (90.0, 0, 1), (270.0, 0, -1)))]
        if not needed(r):
            row["optional"] = True
        if "use" in t.piece and r["id"] not in sat_at and t.on is None:
            row["users"] = ["reach" if t.piece["kind"] in ("container", "shelf") else "front"]
        if held:             # the reserves are the builder's own notes: his furniture stands where he put it, and the walk is proved
            row["takes"] = held
        if k == "over":      # let down on a cord of its own from what is over it
            row["put_at"].update(let_down(room, t, z, tip(row["base"]), foot=w.get("foot") is not None))
        out += [row, *on_frame(row)]
    return [r for r in out if r["id"] not in spare]


def enough(n: int, selling: bool, roles: list) -> bool:
    """Whether a top has kinds enough: a trade with goods of its own sells those, and its shelf holds no supper."""
    return n >= (SOLD if selling else VARIED) or (selling and n >= OWN and any(r.startswith("trade ") for r in roles))


def spread(room, name: str, much: dict, seed: str, items: list, most=None, vessels=None) -> list:
    """What stands on a top built into the room: each of its boards read as a surface from the drawn triangles
    (lay.Ground.built), then things in twos and threes where there is room for them, as thick as `much` says.
    With `vessels` it is a selling top (lay.show). items: [(base, Body)]. [(base, pose, the way it may slide, None)], and for one in a bowl or
    on a heap [(base, its place from there, None, which of the list that is)]."""
    from . import lay as goods_
    p = room.part(name)
    a = p.get("turn", 0.0)
    w, d, tall = p["extent"] if "extent" in p else (*p["size"], 1.3)
    if d > w and "extent" not in p:       # a part drawn end on: things stand along its long side
        a, w, d = a + np.pi / 2, d, w
    t, f = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    at = np.asarray(p["at"], float)
    cast = room.world.cast
    boards, z = [], at[2] + tall + 0.15
    probe = np.array([at[:2] + t * w * u + f * d * v for u in (-0.3, 0.0, 0.3) for v in (-0.2, 0.0, 0.2)])
    low = at[2] - 0.1 if p.get("role") == "top" else at[2] + 0.25      # a `top` says its board's own height, any other part the floor it stands on
    while z > low + 0.05:        # each level below the last, down to what is no longer a top
        top = z - float(np.median(cast(np.column_stack((probe, np.full(len(probe), z))), [0.0, 0.0, -1.0])))
        if top < low:
            break
        if float(np.median(cast(np.column_stack((probe, np.full(len(probe), top + 0.01))), [0.0, 0.0, 1.0]))) > SLAB:      # else the underside of a thick slab, met from within it
            boards.append(top)
        z = top - 0.12
    out = []
    for b, top in enumerate(boards):
        more = GROWN if vessels is not None else 0.0
        g = goods_.Ground.built(cast, [*at[:2], top], t, f, (w / 2 + more, w / 2 + more, d / 2 + more, d / 2 + more), solid=getattr(room.world, "solid", None))
        if more:
            g.whole()
        area = float(np.isfinite(g.first).sum()) * goods_.CELL ** 2
        got = goods_.show(g, items, vessels, [seed, b], much["metre"]) if vessels is not None else [
            (*q, None) for q in goods_.strew(g, items, [seed, b], max(much["least"], min(30, round(area * much["table"]))), much["cover"], most=most)]
        first = len(out)
        for base, (x, y, zz, yaw), into in got:
            if into is None:
                xy = at[:2] + t * x + f * y
                out.append((base, [float(xy[0]), float(xy[1]), zz, float(np.degrees(a)) + yaw], [float(t[0]), float(t[1])], None))
            else:                # in its bowl or on its heap: said from there, so it goes where that goes
                ox, oy, oz, turn = got[into][1]
                c, s, dx, dy = np.cos(np.radians(turn)), np.sin(np.radians(turn)), x - ox, y - oy
                out.append((base, [float(dx * c + dy * s), float(dy * c - dx * s), float(zz - oz), yaw - turn], None, first + into))
    return out


def opened(row: dict) -> dict:
    """A kit's piece that shuts with a door or a lid (kit_intake.SHUTS), measured by its kit as a store: somebody stands at its
    front to open it, and nothing is over a lid."""
    from tools.places.kit_intake import opens

    from .body import SIDES
    from .table import STAND
    if row.get("kind") != "store" or not (o := opens(dict(sig="STAT", kit=str(row.get("form")).split(":")[-1]))):
        return row
    v = SIDES[row.get("front") or "-y"]
    at = [round(row["middle"][i] + v[i] * (row["size"][i] / 2 + STAND), 3) for i in (0, 1)]
    return {**row, "kind": "container", "use": [dict(side=row.get("front") or "-y", stand=at)], **({"lid": min(row["size"][:2])} if o["name"] == "Chest" else {})}


def known(table: dict, rows: list) -> dict:
    """The city's table of pieces, with the pieces of ours its rows ask for that it was not given yet (words.json)."""
    from . import table as shapes
    ours = shapes.words()
    table = {w: opened(r) for w, r in table.items()}
    return {**table, **{w: shapes.kept(w, ours[w]) for w in {r.get("piece") for r in rows} - set(table) if w in ours}}


def _body(base: str, lies: bool = True):
    """Its shape as it lies when put down (resting.py), or as it is modelled where it is hung."""
    from tools.places.ware import key_of

    from .body import Body
    from .resting import tip as rest
    base = key_of(base[5:]) if base.startswith("ware:") else base
    return Body.of(base, rest(base) if lies else None)[1]


def as_it_lies(row: dict) -> dict:
    """A row of ours for a loose thing put down, with the turn it lies in."""
    from tools.places.ware import key_of

    from .resting import tip as rest
    lean = rest(key_of(row["base"][5:]) if row["base"].startswith("ware:") else row["base"])
    return dict(row, tip=list(lean)) if lean else row


def size(base: str) -> tuple:
    b = _body(base)
    return tuple(float(v) for v in b.hi - b.lo)


def ranged(t, bases: list, fill: float, seed: str) -> list:
    """What a run of goods along a wall is made of: tall things at its back and smaller ones before them, or things hung
    side by side, each at its own real size, together in groups. [(base, pose, the way it may slide, None)], and for one in a bowl or
    on a heap [(base, its place from there, None, which of the list that is)]."""
    wide, deep, tall = t.piece["size"]
    hung = t.piece["kind"] == "hung"
    out_, back = t.way("-y"), t.way("+y")                 # into the room, and to the wall
    way = np.array([out_[1], -out_[0]]) * -1.0            # left to right as one looks at the wall
    foot = np.asarray(t.pose[:2], float) + back * deep / 2
    boxes = {q: _body(q, lies=not hung) for q in dict.fromkeys(bases)}
    out, lanes, last = [], [], None

    def stand(base, u, off, yaw, z):
        b = boxes[base]
        a = np.radians(yaw)
        P = b.tris.reshape(-1, 3)[:, :2] @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        x, y = P @ way, P @ back
        at = foot + way * (u - x.min()) - back * (off + y.max())
        return [float(at[0]), float(at[1]), z, float(yaw)], float(np.ptp(x)), off + float(np.ptp(y))

    for lane in range(1 if hung else 2):
        u, k = -wide / 2, 0
        left = 2 + int(number(seed, lane, "first") * 3)
        while u < wide / 2:
            n = [number(seed, lane, k, q) for q in ("kind", "gap", "yaw", "off", "high", "bare")]
            k += 1
            big = max(float(np.prod((b.hi - b.lo)[:2])) for b in boxes.values())
            fits = [q for q, b in boxes.items() if lane == 0 or (float(np.prod((b.hi - b.lo)[:2])) < 0.75 * big + 0.02 and b.hi[2] - b.lo[2] < 0.65)]
            fits = [q for q in fits if q != last] or fits
            if not fits:
                break
            base = last = fits[int(n[0] * len(fits))]
            w, d, h = boxes[base].hi - boxes[base].lo
            turned = np.degrees(t.pose[3]) + ((n[2] - 0.5) * (4 if hung else 360 if abs(w - d) < 0.04 else 18))
            z = t.pose[2] + (max(0.0, min(tall - h, (tall - h) / 2 + (n[4] - 0.5) * 0.16)) if hung else 0.0)
            behind = max([y for a0, a1, y in lanes if a0 < u + w and a1 > u], default=0.0) if lane else 0.0
            pose, x, reach = stand(base, u, 0.01 if hung else behind + 0.02 + 0.05 * n[3], turned, z)
            if u + x > wide / 2 + 0.04:
                break
            if reach < deep + (0.12 if lane else 9):
                out.append((base, pose, way.tolist(), hung))
                if lane == 0:
                    lanes.append((u, u + x, reach))
            left -= 1
            u += x + 0.02 + 0.06 * n[1] + (0.12 * n[1] if hung else 0)
            if left <= 0:
                left, u = 2 + int(n[1] * 3), u + (1 - fill) / fill * (0.15 + 0.4 * n[5])
        if fill < 0.5:
            break
    return out


def bases_of(roles: dict, words) -> list:
    """The pieces of the first of the roles the palette has, or of every role of a list."""
    for q in words:
        got = [b for w in (q if isinstance(q, list) else [q]) if w in roles for b in (roles[w] if isinstance(roles[w], list) else [roles[w]])]
        if got:
            return [b["base"] if isinstance(b, dict) else b for b in got]
    return []


def settings(room, table: str, seats: list, roles: dict, own: dict) -> list:
    """What is wanted where on a laid table: a dish and a cup before each who sits at it, and what they share in the
    middle. [{"of": roles, "at": [x, y] in the table's own frame, "turn"}]; lay.strew finds each the free place nearest."""
    t = room.things[table]
    q = np.array(t.piece["tops"][-1]["outline"], float)
    mid, out = (q.min(0) + q.max(0)) / 2, []

    def want(what, at, turn=None):
        of = next(([w for w in v if w in roles] for v in ([v] if isinstance(v, str) else v for v in own[what]) if any(w in roles for w in v)), None)
        if of:
            out.append({"of": of, "at": [float(at[0]), float(at[1])], **({} if turn is None else {"turn": turn})})
    for i in seats:
        d = room.things[i].middle() - np.asarray(t.pose[:2], float)
        s = np.array([d @ t.way("+x"), d @ t.way("+y")])               # where he sits, in the table's own frame
        v = max(((1, 0), (-1, 0), (0, 1), (0, -1)), key=lambda d: float(np.dot(d, mid - s)))
        v, across = np.array(v, float), np.array([-v[1], v[0]], float)
        at = s + v * (float((q @ v).min() - s @ v) + 0.17)              # straight in from his side of it
        want("dish", at, 0.0)
        want("cup", at + v * 0.1 - across * 0.2)
    want("shared", mid)
    want("bread", mid + [0.22, 0.0])
    return out


def along_top(t, each: list) -> list:
    """The things a builder's words name, set along a top from end to end, a little off its middle line."""
    q = np.array(t.piece["tops"][-1]["outline"], float)
    mid, half = (q.min(0) + q.max(0)) / 2, np.ptp(q, axis=0) / 2
    k = int(half[1] > half[0])
    out = []
    for n, of in enumerate(each):
        at = mid.copy()
        at[k] += half[k] * (2 * (n + 0.5) / len(each) - 1) * 0.8
        at[1 - k] += half[1 - k] * (0.3 if n % 2 else -0.25)
        out.append({"of": of, "at": [float(at[0]), float(at[1])]})
    return out


def by_bed(room, bed: str, roles: dict, own: dict) -> list:
    """What a sleeper keeps by his bed: a basket or a box of his things at one of its corners, by the wall."""
    t = room.things[bed]
    q = np.concatenate([np.array(o, float) for layer in t.piece["layers"] for o in layer["outlines"]])
    lo, hi = q.min(0), q.max(0)
    out = []

    def tucked(p):       # how near the wall it is: a sleeper's things are at the wall's side of his bed, never out on the floor
        at = np.array([[*map(float, t.world(p)), t.pose[2] + 0.3]])
        return min(float(room.world.cast(at, [np.cos(a), np.sin(a), 0.0])[0]) for a in np.arange(0, 2 * np.pi, np.pi / 4))
    for what, off in (("box", 0.3),):
        of = bases_of(roles, own[what])
        if not of:
            continue
        base = of[int(number(room.record.get("shell", ""), bed, what) * len(of))]
        w = max(size(base)[:2]) / 2 + 0.04
        spots = []
        for x in (lo[0], hi[0]):
            for y in (lo[1], hi[1]):
                sx, sy = (-1 if x == lo[0] else 1), (-1 if y == lo[1] else 1)
                spots += [(x + sx * w, y - sy * w), (x - sx * w, y + sy * w), (x - sx * (w + off), y + sy * w), (x + sx * w, y - sy * (w + off))]
        spots.sort(key=lambda p: round(tucked(p), 1))
        poses = [[*map(float, t.world(p)), t.pose[2], float(np.degrees(t.pose[3]) + (number(bed, what) - 0.5) * 30)] for p in spots]
        out.append(dict(id=f"{bed}-{what}", base=base, role="goods", optional=True, why="what its sleeper keeps by the bed", put_at={"pose": poses[0], "or": poses[1:], "on": None}))
        if base in OPEN and (inside := [w for w in own["keeps"] if w in roles]):
            out[-1]["lay"] = [dict(of=inside, how="heap", on="in", n=4, why="what its sleeper keeps by the bed")]
    return out


def shelves_built(furnish: dict) -> bool:
    """Whether what the room itself has flat is a shelf: its builder says `left_free` at `built` where it is only a pier's cap."""
    return not any(q.get("at") == "built" for q in furnish.get("left_free") or [])


def asked_for(rows: list) -> tuple[dict, list]:
    """The roles of the goods rows that say their own `items` ({"<row> items": [bases]}), and what of them is not taken:
    a thing of ours a player could not carry off, or one nobody holds."""
    roles, odd = {}, []
    for r in rows:
        good = []
        # a plugin's name may have blanks in it, and a list once split at blanks is told by where each id ends
        for b in re.findall(r"\S[^:]*:\w+", " ".join(r.get("items") or [])) if r.get("role") == "goods" else ():
            if b.startswith(("ware:", "ArgoniaOwn.esp:")):
                odd.append(f"{r['id']}: {b} is a piece of ours and no item: goods are the game's own")
                continue
            try:
                size(b)
                good.append(b)
            except Exception:  # noqa: BLE001 - an id with no model is told to its writer, the rest of his list lies there
                odd.append(f"{r['id']}: {b} has no shape to lay")
        if good:
            roles[f"{r['id']} items"] = good
    return roles, odd


def wares(r: dict, sold: list, named: list) -> list:
    """What of its seller's own list stands on a selling place: all of it, or beside what the builder's words name no more kinds
    than those (a shelf of pots is still one of pots); on the floor only what is great enough to be sold from it."""
    of = [b for b in sold if b not in named and ("against" not in r["put"] and "corner" not in r["put"] or size(b)[2] >= STOCKED)]
    most = max(OWN, len(named)) if named else len(of)
    return sorted(of, key=lambda b: (not any(one_sort(b, q) for q in named), number(r["id"], b, "ware")))[:most]


def one_sort(a: str, b: str) -> bool:
    """Whether two things are the same sort of ware: the last word each is called by (Leather Boots, Boots)."""
    def last(k):
        w = re.findall(r"[a-z]+", str(_called(k)).lower())
        return w[-1].rstrip("s") if w else k
    return a == b or last(a) == last(b)


def speaks_of(words: str, sold: list) -> int:
    """How many of a seller's goods a builder's words speak of (spell books: his spell tomes)."""
    said = {w.rstrip("s") for w in re.findall(r"[a-z]{4,}", words.lower())}
    return sum(bool(said & {w.rstrip("s") for w in re.findall(r"[a-z]{4,}", _called(b).lower())}) for b in sold)


@functools.lru_cache(maxsize=4096)
def _called(key: str) -> str:
    from tools.places.draft_bundle import catalogue
    return (catalogue().get(key) or {}).get("name") or ""


def shop_top(rows: list, sold: list, fits: dict, free: list) -> str | None:
    """Where a seller's own goods lie when no selling place of the room's list takes them: the top that takes most of his kinds,
    the first of `free` that takes enough of them. `fits`: {a thing or part: how many of his kinds it is deep enough for}."""
    want = min(OWN, len(sold))
    if not sold or any(r.get("goods") == "for sale" and fits.get((r.get("put") or {}).get("on"), 0) >= want for r in rows):
        return None
    best = next((i for i in free if fits.get(i, 0) >= want), None) or max(free, key=lambda i: fits.get(i, 0), default=None)
    return best if best and fits.get(best, 0) else None


def stood_in_the_way(faults: dict, rows: list) -> dict:
    """{a thing: what of} for what may be left out and stands where people use a piece the room cannot do without. A piece
    with no `pose` was never in its builder's own check: a table written in afterwards gives way as a basket does, and
    nothing of his gives way to it. A piece others are said to stand by or to lie on is no loose end: its chairs and its
    goods would go with it."""
    named = {n for r in rows for v in (r.get("put") or {}).values() for n in (v if isinstance(v, list) else [v]) if isinstance(n, str) and n != r["id"]}
    late = {r["id"] for r in rows if not r.get("must") and not r.get("pose")}
    free = ({r["id"] for r in rows if not r.get("must") and r.get("role") in ("goods", "dressing", "store")} | late) - named
    return {i: at for at, w in faults.items() for i in re.findall(r": ([\w-]+)", w) if i in free and (at not in late or i in late)}


def shuts_in(faults: dict, rows: list, posed: dict, ask) -> dict:
    """{a thing: what of} for the jars, baskets and hangings that shut a bed or a work place in: the kit's check says only "no way"
    and names nothing. `ask` is the check run again without some of them; the nearest one that alone opens the way is left out, or
    else all that stand near. What stands by a thing left out goes with it."""
    out: dict = {}
    small = {r["id"] for r in rows if not needed(r) and not r.get("must") and r.get("role") in ("goods", "dressing", "store")}
    by: dict = {}
    for r in rows:
        for v in (r.get("put") or {}).values():
            for n in v if isinstance(v, list) else [v]:
                if isinstance(n, str) and n != r["id"]:
                    by.setdefault(n, set()).add(r["id"])

    def whole(i):          # it and all that stands by it or lies on it, or nothing where a bed or a seat would go too
        got, todo = set(), [i]
        while todo:
            if (n := todo.pop()) not in got:
                got.add(n)
                todo += by.get(n, ())
        return got if got <= small else set()
    must = {r["id"] for r in rows if r.get("must") or needed(r)}
    for at, w in faults.items():          # a thing the check gives by its id, before a seat or a bed that must stand: it goes, whatever its kind (what only wants room to stand at finds another spot in the run)
        for i in {r["id"] for r in rows} - must if at in must and w.startswith(("nobody can sit", "nobody can lie")) else ():
            if re.search(rf": {re.escape(i)}[),]", w):
                out.update(dict.fromkeys(g, at) if not (g := {i, *by.get(i, ())}) & must else {})
    for at, w in faults.items():
        if "no way" not in w or at not in posed or not any(r["id"] == at and needed(r) for r in rows):
            continue
        far = {i: float(np.hypot(*np.subtract(posed[i][:2], posed[at][:2]))) for i in small if i in posed and abs(posed[i][2] - posed[at][2]) < 0.5}
        near = [g for i in sorted(far, key=far.get) if far[i] < SHUT_IN and (g := whole(i))]
        every = set().union(*near) if near else set()
        if not every or at in ask(every | set(out)):
            continue
        out.update(dict.fromkeys(next((g for g in near if at not in ask(g | set(out))), every), at))
    return out


def looked_down_on(base: str) -> bool:
    """Whether the top of a stand of shelves is itself a counter: open above, low enough to see over and deep enough for two rows."""
    from . import lay as goods_
    b = _body(base)
    of = goods_.boards(b)
    return len(of) > 1 and not np.isfinite(of[-1].roof) and of[-1].z - float(b.lo[2]) <= COUNTER and min(of[-1].zone[1] - of[-1].zone[0]) >= goods_.LANE


def _has_shape(base: str) -> bool:
    try:
        return size(base) is not None
    except (Exception, SystemExit):  # noqa: BLE001 - an item nobody has a model of is sold and not shown
        return False


def told(words: str, story: dict, roles: dict) -> tuple[list, list]:
    """What a builder's own words for a goods row speak of: ([each thing's roles and held bases there are here], [the words
    of things nobody holds loose]). `goods: tools, why: harness laid open, an awl` is an awl before it is any tool."""
    got, none = {}, []
    for w in re.findall(r"[a-z]+", words.lower()):
        one = [w, *([w[:-1]] if w.endswith("s") else []), *([w[:-2]] if w.endswith("es") else []), *([w[:-3] + "f", w[:-3] + "fe"] if w.endswith("ves") else []),
               *([w[:-3] + "y"] if w.endswith("ies") else []), *(["tooth"] if w == "teeth" else [])]
        if (k := next((q for q in one if q in story["things"]), None)) is not None:
            if of := [q for q in story["things"][k] if ":" in q or q in roles]:
                got.setdefault(tuple(of), k)
            else:
                none.append(k)
        elif k := next((q for q in one if q in story["none"]), None):
            none.append(k)
    return [list(q) for q in got], list(dict.fromkeys(none))


def seen_there(roles: dict, hidden: set) -> dict:
    """The roles without what this room's owner hides from whoever comes in at the front; a role of nothing else is not there."""
    if not hidden:
        return roles
    left = {k: [b for b in (v if isinstance(v, list) else [v]) if (b["base"] if isinstance(b, dict) else b) not in hidden] for k, v in roles.items()}
    return {k: v if isinstance(roles[k], list) else v[0] for k, v in left.items() if v}


def goods(furnish: dict, room, roles: dict, table: dict | None = None) -> tuple[dict, list, list]:
    """What lies on the furniture and on the room's own tops: ({thing: lay rows}, layout things for a built top, what
    could not be understood)."""
    table = table or json.loads((HERE / "goods.json").read_text())
    kinds = {k: dict(v) for k, v in table["kinds"].items()}
    for n in room.record.get("serves") or []:
        for k, v in (table["trades"].get(n) or {}).items():
            kinds[k] = {**kinds.get(k, {}), **v}
    given, roles = roles, {**seen_there(table["roles"], furnish.get("hidden") or set()), **roles}
    held = list(dict.fromkeys(q["role"] for q in room.record.get("reserves") or [] if q["role"] != "light"))
    lay, built, odd = {}, [], []
    story, his = json.loads((HERE / "story.json").read_text()), {}
    for r in furnish["things"]:       # what the builder's own words name lies there before anything of its kind
        if r.get("role") == "goods" and f"{r['id']} items" not in roles:
            things_, none = told(r.get("why") or "", story, roles)
            things_ = [q for of in things_ if (q := [b for b in of if b not in (furnish.get("hidden") or ())])]
            for n, of in enumerate(things_):
                given[f"{r['id']} told {n + 1}"] = roles[f"{r['id']} told {n + 1}"] = [b for q in of for b in ([q] if ":" in q else roles[q] if isinstance(roles[q], list) else [roles[q]])]
                his.setdefault(r["id"], []).append(f"{r['id']} told {n + 1}")
            if r.get("goods") == "for sale" and (of := wares(r, furnish.get("sold") or [], [b for q in his.get(r["id"], ()) for b in roles[q]])):
                given[f"{r['id']} sold"] = roles[f"{r['id']} sold"] = of
                # what he has himself is what is on show: a word's own lookalike lies there only where he has none of that sort
                his[r["id"]] = [f"{r['id']} sold", *(q for q in his.get(r["id"], ()) if not any(one_sort(b, w) for b in of for w in roles[q]))]
            if none:
                odd.append(f"{r['id']}: no held piece for {', '.join(none)}: make it or say another thing")
    for r in furnish["things"]:       # a list of two great jars sets out no stall: smaller ones of their sort stand between
        if r.get("role") == "goods" and r.get("goods") == "for sale" and "stalls" in table and len(roles.get(f"{r['id']} items") or ()) < OWN and (more := stall_kind(r, table["stalls"]).get("sells")):
            given[f"{r['id']} more"] = roles[f"{r['id']} more"] = list(more)
    shapes = {q: bases_of(roles, [q]) for q in roles}

    def pick(kind, where, deep=None):
        """The roles this kind lies there with, the trade's own first, until there are enough shapes that no top is one
        thing over and over; only what the top has the depth for."""
        got: list = []
        for q in [*(kind.get(where) or ()), *([table["own"]["any"]] if kind.get(where) and not kind.get("alone") and where in ("top", "boards", "counter") else ())]:
            n = len(dict.fromkeys(b for v in got for b in shapes[v]))
            if enough(n, kind is kinds["for sale"], got):
                break
            got += [v for v in (q if isinstance(q, list) else [q])
                    if v in roles and v not in got and (deep is None or any(min(size(b)[:2]) < deep - 0.02 for b in shapes[v]))]
        return got or None

    def depth(i):
        return max((float(np.ptp(np.asarray(q["outline"], float), axis=0).min()) for q in room.things[i].piece["tops"]), default=0.0)      # a case of shelves has no top of its own

    def count(area, much):
        return max(much["least"], min(24, round(area * much["table"])))

    def area(i):
        return max(float(np.ptp(np.asarray(q["outline"], float), axis=0).prod()) for q in room.things[i].piece["tops"])
    said = {(r.get("put") or {}).get("on") for r in furnish["things"] if r.get("role") == "goods"}
    empty = {q.get("at") for q in furnish.get("left_free") or []}
    seated, laid = {}, set()
    for r in furnish["things"]:
        if r.get("role") == "seat" and (at := (r.get("put") or {}).get("at")) in room.things and r["id"] in room.things:
            seated.setdefault(at, []).append(r["id"])
    for i, seats in seated.items():       # who eats where is known by who sits there: a table with seats and no trade's goods is laid
        kind = next((r.get("goods") for r in furnish["things"] if r.get("role") == "goods" and (r.get("put") or {}).get("on") == i), "household")
        if room.things[i].piece["kind"] == "table" and room.things[i].piece["tops"] and i not in empty and kind in ("household", "kitchen"):
            few = table["amounts"]["few"]
            lay[i] = [dict(of=[k for k in pick(kinds["kitchen"], "top", depth(i)) or [] if k != "raw fish"], how="strew", on="top", wants=settings(room, i, seats, roles, table["own"]),
                           n=count(area(i), few), cover=few["cover"] + 0.25, most=few["most"], why="a table laid for who sits at it")]
            laid.add(i)
    unsaid = [dict(id=f"{i}-goods", role="goods", put={"on": i}, goods="household", amount="few", why="what its people leave about")
              for i, t in room.things.items() if t.piece["kind"] == "table" and t.piece["tops"] and i not in said | empty | laid]      # no table in a lived-in room is bare
    wares_ = furnish.get("sold") or []
    deep_in = {i: depth(i) for i, t in room.things.items() if t.piece.get("tops") and t.piece["kind"] in ("table", "shelf")}
    deep_in |= {i: min((q.get("extent") or q["size"])[:2]) for i, q in room.parts.items() if q.get("extent") or q.get("size")}
    fits = {i: sum(min(size(b)[:2]) < d - 0.02 for b in wares_) for i, d in deep_in.items()}
    loose_rows = [r for r in [*furnish["things"], *unsaid] if r.get("role") == "goods" and (r.get("more") or r in unsaid)]
    # of what nobody spoke for first; else a household top of his own words, which then has his goods beside what the words say
    spoken = [r for r in furnish["things"] if r.get("role") == "goods" and r.get("goods") in ("household", "papers") and not r.get("more")]
    if at := next(filter(None, (shop_top(furnish["things"], wares_, fits, [i for r in sorted(of, key=lambda r: -speaks_of(r.get("why") or "", wares_)) if (i := (r.get("put") or {}).get("on")) in room.things and i not in empty | laid]) for of in (loose_rows, spoken))), None):
        shop_row = dict(next(r for r in [*loose_rows, *spoken] if r["put"].get("on") == at), goods="for sale", amount="full")
        shop_row["why"] = shop_row.get("why") or "what is sold here"
        given[f"{shop_row['id']} sold"] = roles[f"{shop_row['id']} sold"] = wares(shop_row, wares_, [])
        shapes[f"{shop_row['id']} sold"] = bases_of(roles, [f"{shop_row['id']} sold"])
        his[shop_row["id"]] = [f"{shop_row['id']} sold", *his.get(shop_row["id"], ())]
    else:
        shop_row = {}
    for r in [*furnish["things"], *unsaid]:
        if r.get("id") == shop_row.get("id"):
            r = shop_row
        if r.get("role") != "goods" or (r.get("put") or {}).get("on") in laid:
            continue
        w = r.get("put") or {}
        if (under := room.things.get(w.get("on"))) is not None and under.piece.get("lid"):
            odd.append(f"{r['id']}: nothing lies on '{w['on']}', whose lid opens")
            continue
        if under is not None and not under.piece["tops"] and under.piece["kind"] != "shelf":
            odd.append(f"{r['id']}: '{w['on']}' has no flat top to lay things on: put them on another thing")
            continue
        run = room.things.get(r["id"])
        at = w.get("on") or w.get("in") if run is None else r["id"]
        kind, much = kinds.get(r.get("goods")), table["amounts"].get(r.get("amount", "some"))
        if kind is not None and much is not None and at not in room.things and any(q["id"] == at for q in furnish["things"]):
            odd.append(f"{r['id']}: '{at}', which it lies on, was left out")
            continue
        if kind is None or much is None or (at not in room.things and at not in room.parts):
            odd.append(f"{r['id']}: goods are one of {', '.join(table['kinds'])}; few, some or full; on a thing or in a part")
            continue

        own = [f"{r['id']} items"] if f"{r['id']} items" in roles else None        # he said which items: those and no others
        mine = his.get(r["id"], [])
        more = [f"{r['id']} more"] if f"{r['id']} more" in roles else []
        if own:
            own += more

        def with_his(of, deep=None, low=0.0):
            """Kinds of things with what his words name first, and fewer of the general kind beside them."""
            first = [q for q in mine if any((deep is None or min(size(b)[:2]) < deep - 0.02) and size(b)[2] >= low for b in shapes[q])]
            own_kinds = sum((deep is None or min(size(b)[:2]) < deep - 0.02) and size(b)[2] >= low for q in first if q.endswith(" sold") for b in shapes[q])
            if own_kinds >= OWN:        # a seller with goods of his own sets out those, and nothing of anybody's
                return first
            return [*first, *(of or [])[:max(1, 3 - len(first))]] if first else of
        if run is not None:
            of = own or (pick(kind, "wall") if run.piece["kind"] == "hung" else with_his(pick(kind, "floor"), low=STANDS))
            bases = [b for q in of or [] for b in (roles[q] if isinstance(roles[q], list) else [roles[q]])]
            bases = [b["base"] if isinstance(b, dict) else b for b in bases]
            for n, (base, pose, along, hung) in enumerate(ranged(run, bases, much["fill"], r["id"]) if of else []):
                row = dict(id=f"{r['id']}.{n + 1}", base=base, role="goods", optional=True, why=r.get("why") or r["goods"],
                           put_at=dict(pose=pose, on=None, along=along, air=hung), takes=held)
                built.append(row if hung else as_it_lies(row))
        elif at in room.things:
            shelf = room.things[at].piece["kind"] == "shelf"
            of = own or with_his(pick(kind, "boards" if shelf or "top" not in kind else "top", depth(at)), depth(at))
            if of:
                row = dict(of=of, why=r.get("why") or r["goods"], untidy=0.6, most=kind.get("most", much["most"]))
                if shelf and r["goods"] == "for sale" and room.things[at].piece["size"][2] < STEPPED:       # goods steps, looked down on
                    row.update(how="show", on="boards", vessels="show bowl", rate=much["metre"], mixed=True)
                elif shelf and r["goods"] == "for sale" and w.get("board") is None and (base := (furnish.get("bases") or {}).get(at)) and looked_down_on(base):
                    lay.setdefault(at, []).append(dict(row, how="show", on="top", vessels="show bowl", rate=much["metre"]))      # its top is a counter
                    row.update(how="row", on="under", fill=max(much["fill"], 0.5), mixed=len(of) > 1)
                elif shelf:
                    row.update(how="row", on="boards" if w.get("board") is None else w["board"], fill=max(much["fill"], 0.5), mixed=len(of) > 1)
                elif r["goods"] == "for sale":
                    row.update(how="show", on="top", vessels="show bowl", rate=much["metre"])
                else:       # a table is used: things in twos and threes where hands left them, never ranks from edge to edge
                    row.update(how="strew", on="top", n=count(area(at), much), cover=much["cover"])
                    if mine and not own:
                        row["wants"] = along_top(room.things[at], [[q] for q in of if q in mine])
                lay.setdefault(at, []).append(row)
        else:
            deep = min((room.parts[at].get("extent") or room.parts[at]["size"])[:2])
            narrow = deep < SHELF and r["goods"] != "for sale"        # shelves built into the wall, not a counter: what goes on them is what a shelf that deep takes
            of = own or [*(with_his(pick(kind, "boards" if narrow and "boards" in kind else "counter", deep if narrow else None), deep if narrow else None) or []), *more]
            laid_out = spread(room, at, much, r["id"], [(b, _body(b)) for q in of or [] for b in shapes[q]], kind.get("most", much["most"]),
                              [(b, _body(b)) for b in shapes["show bowl"]] if r["goods"] == "for sale" else None) if of else []
            if of and not laid_out:
                odd.append(f"{r['id']}: nothing of it fits on '{at}'")
            for n, (base, pose, along, into) in enumerate(laid_out):
                built.append(as_it_lies(dict(id=f"{r['id']}.{n + 1}", base=base, role="goods", optional=True, why=r.get("why") or r["goods"],
                                       takes=held, **(dict(put_at=dict(pose=pose, on=None, along=along, built=True)) if into is None else
                                                      dict(on=f"{r['id']}.{into + 1}", laid=[round(v, 4) for v in pose])))))
        if not of:
            odd.append(f"{r['id']}: this palette has no piece for {r['goods']}")
    if tops := furnish.get("tops"):       # the shelves and counters of the shell itself, which no row of his names
        from . import shelving
        floors = [t.pose[2] for r in furnish["things"] if r.get("goods") == "for sale" and (t := room.things.get(r["id"]) or room.things.get((r.get("put") or {}).get("on"))) is not None]
        shop = [b for b in tops if any(-0.2 < b["at"][2] - z < 2.2 for z in floors)] if floors else list(tops) if furnish.get("kind") in SHOPS else []       # his own rooms over the shop sell nothing
        home = [b for b in tops if not any(b is q for q in shop)]
    for tops, selling in ((shop, True), (home, False)) if tops else ():
        if not tops:
            continue
        kind = "for sale" if selling else {"office": "papers", "temple": "offerings"}.get(furnish.get("kind"), "household")
        ware = [b for b in furnish.get("sold") or []] if selling else []
        few = len({shelving.ware(_body(b).name) for b in ware}) < SOLD      # five sizes of soul gem and two ales are not seven wares
        of = {k: list(dict.fromkeys([*ware, *(b for q in (pick(kinds[kind], k) or [] if few else []) for b in shapes[q])])) for k in ("boards", "counter")}
        of["vessels"] = shapes["show bowl"]
        taken = [t.pose[:3] for t in room.things.values()] + [t["put_at"]["pose"][:3] for t in built if t.get("put_at")]
        much, name = table["amounts"]["full" if selling else "some"], "built-top" if selling else "built-home"
        for n, (base, pose, along, into) in enumerate(shelving.filled(tops, room.world.cast, kind, {b: _body(b) for v in of.values() for b in v}, of, much, taken, (room.record.get("title") or "") + ("" if selling else " home"), furnish.get("fabric"), solid=getattr(room.world, "solid", None))):
            built.append(as_it_lies(dict(id=f"{name}.{n + 1}", base=base, role="goods", optional=True, why="on the room's own shelves",
                                         **(dict(put_at=dict(pose=pose, on=None, along=along, built=True)) if into is None else
                                            dict(on=f"{name}.{into + 1}", laid=[round(v, 4) for v in pose])))))
    for i, t in room.things.items():
        if t.piece["kind"] == "bed":
            built += by_bed(room, i, roles, table["own"])
    said |= set(lay)
    small = [b for b in furnish.get("sold") or [] if _has_shape(b) and max(size(b)) < STOCKED] if furnish.get("kind") in SHOPS else []
    if small:                              # in a shop it is what the shop sells: no fish in an enchanter's basket
        given["shop basket"] = roles["shop basket"] = small
    for i, t in room.things.items():       # an open basket has something in it
        if t.piece.get("open") and i not in said | empty and (of := pick(basket_of(t.row.get("piece") or "", table["own"]), "store")):
            sold = next((r["sells"] for r in furnish["things"] if r["id"] == i and r.get("sells")), None)
            lay[i] = [dict(of=[f"{sold} items"] if f"{sold} items" in roles else ["shop basket"] if small else of, how="heap", on="in", n=5, why="what the basket is for")]
    for t in built:
        t.setdefault("takes", held)
    return lay, built, odd


def basket_of(word: str, own: dict) -> dict:
    """What an open basket nobody spoke for is filled with: a net or a fish basket has the catch in it and nothing cooked or baked."""
    return own["catch"] if re.search(r"\b(net|fish|eel)\b", word) else own["baskets"]


def varied(rows: list, room: str) -> None:
    """Pieces of one word are not all one shape: each is one of the word's shapes (words.json `or`), and no two of a word
    listed one after the other are the same."""
    from . import table as shapes
    last: dict = {}
    for r in rows:
        said = shapes.words().get(r.get("word")) or {}
        of = [said.get("base"), *said.get("or", ())]
        if len(of) > 1 and r["base"] in of:
            pick = [b for b in of if b != last.get(r["word"])]
            last[r["word"]] = b = pick[int(number(room, r["id"], "shape") * len(pick))]
            r["base"] = b


SHARE = 6       # a hanging or a rug of one word stands in no more than one room in six of a city


@functools.lru_cache(maxsize=4)
def _asked(files: tuple) -> dict:
    """{word: the rooms that ask for it} of a city's rooms: ((file, its size, its time), ...)."""
    asked: dict = {}
    for f, _size, _at in files:
        for w in {r.get("piece") for r in json.loads(f.read_text())["things"]}:
            asked.setdefault(w, []).append(f.parent.name)
    return asked


def shared_out(rows: list, room: str, folder: Path, culture: str, wealth: int) -> list:
    """The rows with no hanging or rug that would be the mark of our hand on the city: where a word with an `else` (words.json)
    is asked for by more than its share of the city's rooms, those have it and each other room has one of its others, by the
    culture and the wealth of who lives there, or a bare wall."""
    from . import table as shapes
    known = shapes.words()
    folders = sorted(folder.resolve().parent.glob("*/furnish.json"))
    asked = _asked(tuple((f, f.stat().st_size, f.stat().st_mtime_ns) for f in folders))
    out = []
    for r in rows:
        w = r.get("piece")
        other = (known.get(w) or {}).get("else")
        most = 0 if known.get(w, {}).get("people") not in (None, culture) else max(1, len(folders) // SHARE)      # one people's own hanging is on no other's wall
        if other and len(asked.get(w, ())) > most and room not in sorted(asked[w], key=lambda n: number(w, n))[:most]:
            of = other.get(culture) or other[""]
            of = [q for q in of if q is None or not known[q].get("wealth") or known[q]["wealth"][0] <= wealth <= known[q]["wealth"][1]]
            w = of[int(number(room, w, "else") * len(of))] if of else None
            if w is None:
                continue
            r = dict(r, piece=w)
        out.append(r)
    return out


def take(place: str, room: str, folder: Path, out: Path, sheet: bool = True, eyes: bool = True, every: bool = False, had: dict | None = None) -> dict:
    """The room placed, proved and drawn from its builder's furnish.json. What is said back is in `back`. `every`: each piece it
    cannot do without is given the other wall places too (gives.elsewhere), which is asked for only where one did not stand; `had` is what was read of the room the first time."""
    from tools.places import kit_intake, layout
    from tools.places.ware import key_of

    from . import compose, density, fuller, gives, household, kept, run, scene, shelving
    from . import walls as walls_
    from . import table as shapes
    from .space import Space
    t0 = time.time()
    parts, last = {}, [t0, time.process_time()]

    def part(name):        # where a room's time goes: [by the clock, of the processor]
        now = [time.time(), time.process_time()]
        parts[name] = [round(now[0] - last[0], 1), round(now[1] - last[1], 1)]
        last[:] = now
    first, had = not had, had or {}
    put = had.get("put") or kit_put(folder)
    furnish = json.loads((folder / "furnish.json").read_text())
    record = json.loads((folder / "room.json").read_text())
    rd = kit_intake.room_dir(place, room)
    if rd is None:
        raise SystemExit(f"furnish: {place} {room} is not staged here: take the room in first")
    if lost := moved_room(record, json.loads((rd / "room.json").read_text())):
        raise SystemExit(f"furnish: {place} {room} here is not the room he furnished ({', '.join(lost[:4])} stand elsewhere): take the room in again")
    table = known(put.table()["pieces"], furnish["things"])
    back = said_wrong(furnish["things"], table)
    rows = [r for r in furnish["things"] if r["id"] not in back]
    house = household.describe(place, room, json.loads((rd / "room.json").read_text()))
    who = house["household"]
    rows = shared_out(rows, room, folder, "saxhleel" if who["race"] == "Argonian" else "", who["wealth"])
    chest = gives.wanted(place, room, folder, rows, table)          # the city's own chest, where the room gives one and its builder stood none
    people = "saxhleel" if who["race"] == "Argonian" else "dunmer" if who["race"] == "DarkElf" else ""
    trade = f"{who['trade']} {record.get('title') or ''}".lower()
    says = str(furnish.get("about") or "").split(".")[0] if furnish.get("kind") == "office" else ""      # "The copyists' room.": which office it is
    like, theirs = fuller.of_kind(furnish.get("kind") or "home", who["wealth"], f"{record.get('title') or ''} {who['trade']} {says}".lower())
    fits = [w for q in fuller.words(like, people, who["wealth"], trade) for w in q if w in shapes.words()]
    table = known(table, [dict(piece=w) for w in fits])
    rows, pieces, stale, key = standing_as([*rows, *([dict(id="give-chest", piece=chest)] if chest else []), *(dict(id=f"may {w}", piece=w) for w in fits)], table, back,
                                           shapes.fine(house["palette"], furnish.get("kind") or "", people, who["wealth"]))
    rows = [r for r in rows if r["id"] != "give-chest" and not r["id"].startswith("may ")]
    back = {i: w for i, w in back.items() if not i.startswith("may ")}
    part('pieces')
    solids = [(r[:3], r[3:6], np.reshape(r[6:], (3, 3))) for r in json.loads((folder / "solids.json").read_text())]
    sp = had.get("sp") or Space(scene.gather(place, room, layout.session_ops(place), without=set(house["replaces"]), his=True))
    part('the room read')
    walls = np.asarray(sp.scene.fabric, "f")          # the drawn walls, as his own check reads them: a box round a carved wall is thicker than the wall
    posed: dict = {}
    unused = dict(had["unused"]) if not first else out_of_reach(folder, record, furnish, solids, table, walls, posed)
    unused_first = dict(unused)
    if clear := stood_in_the_way(unused, rows):
        rows = [r for r in rows if r["id"] not in clear]
        back.update({i: f"left out: it stood where people use {at}" for i, at in clear.items()})
        unused = {} if not first else out_of_reach(folder, record, dict(furnish, things=[r for r in furnish["things"] if r["id"] not in clear]), solids, table, walls)
    ask = lambda less: out_of_reach(folder, record, dict(furnish, things=[r for r in furnish["things"] if r["id"] not in {*clear, *less}]), solids, table, walls)
    shut = had["shut"] if not first else shuts_in(unused, rows, posed, ask)
    if shut:
        rows = [r for r in rows if r["id"] not in shut]
        back.update({i: f"left out: it shut {at} in" for i, at in shut.items()})
        unused = {i: w for i, w in unused.items() if i not in shut and i not in shut.values()}
    world = had.get("world") or Drawn(sp.fab_rays, put.Boxes(solids))
    if first and sp.scene.fabric_solid is not None:
        from .geom import Rays
        bears = Rays(np.asarray(sp.scene.fabric_solid))
        world.solid = lambda o, d, limit: bears.cast(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), limit)[0]
    part('who can reach what')
    laid, why, rows = as_he_stood_them(put, record, rows, world, pieces)
    rows = gives.elsewhere(laid, rows, why, every)
    back.update(why)
    back.update(unused)
    part('posing')
    given, books, ungiven = gives.add(place, room, laid, rows, chest)
    rows += given
    floor = sum(s.area for s in sp.survey.surfaces if s.kind == "floor" and s.area >= 3)
    wall = sum(f.length for f in sp.survey.faces if not f.low and f.length >= 0.4)
    aim = fuller.measured()[theirs]
    rows += walls_.compose(sp, laid, rows, like, people, who["wealth"], floor, wall, aim, room, trade)
    rows += fuller.tops(laid, rows, like, {q.get("at") for q in furnish.get("left_free") or []})
    part('the walls')
    stand = things(record, dict(furnish, things=rows), laid, key)
    back.update(laid.unhung)
    roles = {**compose.palette(house["palette"]), **(house.get("cast") or {})}
    roles = {**json.loads((HERE / "goods.json").read_text())["roles"], **roles}
    named, lost = asked_for(rows)
    roles.update(named)
    hidden = gives.hidden(place, room)
    roles = seen_there(roles, hidden)
    sold = [b for b in gives.sold(place, room) if _has_shape(b)]
    varied(stand, room)
    walked = [(s.z, sp.survey.centre(s.ij[s.stood])) for s in sp.survey.surfaces if s.kind == "floor"]
    # a ledge of rock in a mine or a cave is no shelf, nor is the rim of a boiling pan (`"shelves": false`): nobody sets cups along it
    tops = had.get("tops") if has_shelves(furnish) else []
    if tops is None:
        steps, solid = list(scene.stairs(record).values()), sp.scene.fabric_solid
        tops = kept.of_shell("boards", (np.asarray(sp.scene.fabric), np.asarray(sp.fab), [] if solid is None else np.asarray(solid), [[z, p.tolist()] for z, p in walked], steps),
                             ("shelving.py", "geom.py", "fast.py", "fast.c"), lambda: shelving.boards(np.asarray(sp.scene.fabric), world.cast, walked, steps, solid=world.solid))
    found = tops
    if sp.scene.panes is not None and len(sp.scene.panes):
        glass = np.asarray(sp.scene.fabric)[np.flatnonzero(sp.scene.panes)]
        tops = [b for b in tops if not shelving.in_a_window(b, glass)]
    if not shelves_built(furnish):
        tops = []
    lay, built, odd = goods(dict(furnish, things=rows, sold=sold, hidden=hidden, tops=tops, fabric=np.asarray(sp.scene.fabric), bases={t["id"]: t["base"] for t in stand}), laid, roles)
    odd += [*lost, *ungiven]
    part('filling')
    for at, book in books.items():
        roles["the book this room gives"] = book
        lay.setdefault(at, []).insert(0, gives.laid(laid.things[at], "the book this room gives"))
    marks_, unshown = gives.signed(place, room, laid, rows, books)
    odd += unshown
    for at, kinds in marks_.items():
        for n, of in enumerate(kinds):
            roles[f"whose {at} {n + 1}"] = sorted(of, key=lambda b: number(room, b, "whose"))[:1]
            lay.setdefault(at, []).insert(n, gives.shows(laid.things[at], f"whose {at} {n + 1}", n))
    for t in [*stand, *built]:
        t["base"] = key_of(t["base"][5:]) if t["base"].startswith("ware:") else t["base"]
    for t in [*stand, *built]:
        if t["id"] in lay:
            t["lay"] = lay[t["id"]]
    asked = dict(his=True, palette=house["palette"], cast=roles, household=house["household"], narrow=furnish.get("narrow") or [], replaces=house["replaces"], things=[*stand, *built])
    out.mkdir(parents=True, exist_ok=True)
    (out / "room.json").write_text(json.dumps(asked, indent=1))
    drawn = {}

    def after(space, refs, boxes, full):
        from . import picture
        part("solve and proof")
        if not eyes:
            return
        drawn["shots"] = picture.shots(space, refs, boxes, great=(furnish.get("kind") or "home") in GREAT)
        if sheet:
            drawn.update(picture.draw(space, refs, boxes, f"{room}: furnished by its builder; {full['verdict']}, {full['counts']}", out / "sheet.jpg"))
    full = run.place_layout(place, room, asked, out, after=after, read=(sp, set(house["replaces"])))
    part("eyes")
    if not every and any(r["result"] != "PLACED" and gives.may_move(q) for q in rows for r in full["things"] if r["id"] == q["id"]):
        return take(place, room, folder, out, sheet, eyes, every=True, had=dict(sp=sp, unused=unused_first, shut=shut, put=put, world=world, tops=found))
    by, was = {r["id"]: r for r in full["things"]}, {r["id"]: r for r in rows if not r.get("more")}
    odd += [f"give-book: {b} found no place on '{at}'" for at, b in books.items()
            if by.get(f"{at}~0.0.0", {}).get("result") != "PLACED"]
    moved = {}
    for i, r in by.items():
        if i in was and r["result"] not in ("PLACED", "OPTIONAL_OMITTED"):
            back[i] = "; ".join(q["text"] for q in r["reasons"])[:300]
        elif i in was and r["result"] == "OPTIONAL_OMITTED":
            back[i] = "left out: " + "; ".join(q["text"] for q in r["reasons"])[:300]
        elif i in was and was[i].get("pose"):
            d = float(np.linalg.norm(np.array(r["position"][:2]) - was[i]["pose"][:2]))
            if d > MOVED:
                moved[i] = round(d, 3)
    need = {r["id"] for r in furnish["things"] if needed(r) and r["id"] not in laid.unhung}      # a pot with nothing to hang from is owed, and the room stands
    owed = [r["id"] for r in furnish["things"] if r.get("must") and r["id"] in back and r["id"] not in need]
    must = [i for i in back if (by[i]["result"] != "OPTIONAL_OMITTED" if i in by else i in need) and (i in need or not back[i].startswith("nobody "))]
    # what the stock step fills (place-stock): each container by the id it has in the place, in its builder's words, and the book the room gives
    holds = {r["id"]: dict(ref=layout.ref_id(room, r["id"]), **{k: r.get(k) for k in ("piece", "owner", "contents", "lock", "why")}, give=r["id"] == "give-chest")
             for r in rows if r.get("role") == "container" and by.get(r["id"], {}).get("result") == "PLACED"}
    holds.update({f"{at}~0.0.0": dict(ref=layout.ref_id(room, f"{at}~0.0.0"), item=b, on=at, give=True) for at, b in books.items() if by.get(f"{at}~0.0.0", {}).get("result") == "PLACED"})
    sp = world = walls = tops = found = had = None          # the room is read again as the place files will hold it: never two at once
    much = density.of_run(place, room, out)
    under, thin = fuller.below(much, aim) if much else ([], [])
    thin = [w for w in thin if "floor covered" in w or "walls used" in w]
    # the last backstop: what nothing solid bears is left out, each said; a room thinner than its kind for it is not done
    odd += [f"{i}: {w}" for i, w in (full.get("fell") or {}).items() if i not in back]
    if (under or thin) and len(full.get("fell") or {}) > max(2, FELL * sum(r["result"] == "PLACED" and "~" in r["id"] for r in full["things"])):
        must += ["what fell"]
        odd.append(f"RED: {len(full['fell'])} things nothing solid bears left the room thinner than its kind")
    got = dict(place=place, room=room, verdict=full["verdict"] if not must else "to mend", under=under, thin=thin, like=theirs, much=much, added=sum(bool(r.get("more")) and by.get(r["id"], {}).get("result") == "PLACED" for r in rows), back=back, owed=owed, moved=moved, stale=stale, goods_said=odd + full["stood_up"],
               counts=full["counts"], walking=full["walking"].get("own") or [], containers=holds, fullness=full["fullness"]["floors"],
               seconds=round(time.time() - t0, 1), parts=parts, solve=full["seconds"], proof_rounds=full["proof_rounds"], peak_gb=full["peak_gb"], seen=drawn.get("seen"),
               shots=drawn.get("shots") or [], loose=sorted(r["id"] for r in full["things"] if r["result"] == "PLACED" and r["id"] not in was and not r["id"].endswith((".cord", ".frame"))))
    if must:        # a room is never left half laid
        (out / "ops.json").unlink(missing_ok=True)
    (out / "taken.json").write_text(json.dumps(got, indent=1))
    (out / "back.txt").write_text("".join(f"{i}: {w}\n" for i, w in back.items()))
    return got


def main(argv: list[str]) -> int:
    def opt(name):
        return argv[argv.index(name) + 1] if name in argv else None
    place, room = argv[:2]
    from tools.places import kit_intake
    folder = Path(opt("--from") or kit_intake.room_dir(place, room))
    out = Path(opt("--out") or Path.home() / ".argonia/scratch/furnish" / place / room)
    got = take(place, room, folder, out, "--no-sheet" not in argv)
    for i, w in got["back"].items():
        print(f"{i}: {w}")
    for i, d in got["moved"].items():
        print(f"{i}: stands {d * 100:.0f} cm from where the kit's check had it")
    for w in [*got["walking"], *got["goods_said"], *(f"{w}: its shape is not the one the table was measured from: write the table again" for w in got["stale"])]:
        print(w)
    print(f"{place} {room}: {got['verdict']}, {got['counts']}, {got['seconds']} s, {got['peak_gb']} GB; {out}")
    return 0 if got["verdict"] == "clear" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
