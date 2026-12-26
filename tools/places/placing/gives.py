"""What a room gives the player, put where he finds it, from the room's row in the place's programme (tools/places/serves.py):

    treasure      (unless it lies `open`, in plain sight) a chest that will be locked: the builder's own where the room has one, else one of the city's own chests put
                  against a wall by the owner's bed, or by his desk, or in view of the room
    skill-book    the row's `item`, one copy, on a desk, a table or a shelf by the bed: laid before anything else lies there

What is in the chest and how strong its lock is are the stock source's (tools/places/stock/plan.py). What a person gives or a
fitting the room has (a pot, a bench, a bed) is the builder's and the people's.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np

CLEAR = 0.05          # what is left between the chest and its neighbour
STEP = 0.9            # the open floor a chest wants before it
SIDES = ("n", "e", "s", "w")
ENOUGH = 5
ALONG = (0.5, 0.2, 0.8, 0.35, 0.65, 0.05, 0.95)
TOPS = ("desk", "small table", "end table", "night table", "shelf", "table", "cupboard", "dresser")


def of(place: str, room: str) -> list:
    from tools.places import serves
    return next((r.get("gives") or [] for r in serves.rows(place) or [] if r["room"] == room), [])


LOCKS = ("chest", "strongbox", "box", "locker", "cupboard", "wardrobe")     # what is worth a lock: no barrel, no night table, no drawers


DEAR = 250            # worth more than this, a thing is behind a lock and never out on a counter (scale.json, T2)


def for_show(bases: list) -> list:
    """What of a seller's list may lie on a counter or a stall: nothing that looks Nordic, whatever its name says. It may still be sold."""
    bad = set(nordic(bases))
    return [b for b in bases if b not in bad]


HEAVY, OTHERS = 2500, 4       # triangles; how many other wares a stall must have before the heavy ones stay in the seller's chest


def light_to_draw(bases: list, tris) -> list:
    """What a street's stall sets out of a seller's list: a ware dear to draw (a carved mask, a jewelled amulet) is sold from his chest and not set out
    in rows, as long as OTHERS lighter ones fill his boards. `tris(base)`: how many triangles it draws."""
    light = [b for b in bases if tris(b) <= HEAVY]
    return light if len(light) >= OTHERS else list(bases)


def drawn(base: str) -> int:
    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline
    t = outline.model_tris((catalogue().get(base) or {}).get("model"))
    return 0 if t is None else len(t) // (3 if getattr(t, "ndim", 3) == 2 else 1)


def nordic(bases) -> list:
    """Those that look Nordic by the place check's own rule or the draft check's: what either would fault once it lay in a room."""
    from tools.places import check
    from tools.places.draft import io
    from tools.places.draft_bundle import catalogue
    held, review = catalogue(), io.nordic_review()

    def looks(b):
        r = held.get(b) or {}
        v = io.reviewed(b, r, review)
        return v["verdict"] == "nordic" if v else bool(r.get("nordic")) or check.is_nordic(r.get("model"), r.get("edid"))
    return [b for b in bases if looks(b)]


def sold(place: str, name: str) -> list:
    """What the room's own seller sells, from his list in the place's stock source: what stands on his counter is what he has. Only
    what a shop leaves out: no enchanted thing and none worth more than DEAR."""
    from tools.places import serves
    stock = serves.ROOT / "newworld/sources/stock"
    f, folk = stock / f"places/{place}.json", serves.PLACES / place / "people.jsonl"
    if not f.exists() or not folk.exists():
        return []
    trade = [g for g in of(place, name) if g["kind"].startswith("trader-") or g["kind"] == "fence"]
    named = {g["person"] for g in trade if g.get("person")}
    who = {p["id"] for p in map(json.loads, filter(str.strip, folk.read_text().splitlines()))
           if p["name"] in named or ((p.get("home") == name if trade and not named else False) or (p.get("work") or {}).get("space") == name) and any(s["kind"].startswith("trader-") for s in p.get("services") or [])}
    known = {i["id"]: i for i in json.loads((stock / "items.json").read_text())["items"]}
    got = [i["item"] for t in json.loads(f.read_text()).get("traders") or [] if t["person"] in who for i in t["items"]]
    return [b for b in for_show(list(dict.fromkeys(got))) if (k := known.get(b)) and not k["enchanted"] and not k["never"] and (k["value"] or 0) <= DEAR]


def is_chest(row: dict) -> bool:
    return row.get("role") == "container" and any(w in str(row.get("piece")).replace("chest of drawers", "") for w in LOCKS)


def city_chest(folder: Path, pieces: dict) -> str | None:
    """The chest this city's rooms have most of: its builders' own."""
    n: Counter = Counter()
    for f in sorted(folder.resolve().parent.glob("*/furnish.json")):
        n.update(r["piece"] for r in json.loads(f.read_text())["things"] if is_chest(r) and "chest" in r["piece"])
    return next((p for p, _ in n.most_common() if p in pieces), None)


def _shape(t):
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union
    got = t.__dict__.get("_plan")           # read once for as long as it stands so: every place tried on a wall asks it of all that stands
    if got is None or got[0] != tuple(t.pose) or got[1] is not t.piece:
        got = t._plan = (tuple(t.pose), t.piece, unary_union([MultiPoint([tuple(map(float, t.world(p))) for p in o]).convex_hull for layer in t.piece["layers"] for o in layer["outlines"]]))
    return got[2]


def _before(t):
    """The floor where whoever opens it stands."""
    from shapely.geometry import MultiPoint
    q = np.concatenate([np.array(o, float) for layer in t.piece["layers"] for o in layer["outlines"]])
    lo, hi = q.min(0), q.max(0)
    f = {"-y": [(lo[0], lo[1] - STEP), (hi[0], lo[1] - STEP), (lo[0], lo[1]), (hi[0], lo[1])], "+y": [(lo[0], hi[1] + STEP), (hi[0], hi[1] + STEP), (lo[0], hi[1]), (hi[0], hi[1])]}
    return MultiPoint([tuple(map(float, t.world(p))) for p in f.get(t.piece.get("front") or "-y", f["-y"])]).convex_hull


def wall_places(room, row: dict, near: list) -> list:
    """The places the walls of the room offer a piece with room to use it, the nearest to `near` (points) first: [(the relation, the
    thing as it would stand)]. The part of the room nearest is asked first, and the asking ends with the part that gives ENOUGH."""
    own = room.things.pop(row["id"], None)
    stood = [(i, _shape(t), t.pose[2], t.pose[2] + t.piece["size"][2]) for i, t in room.things.items()
             if t.on is None and t.piece["kind"] not in ("hung", "over") and t.piece["size"][2] > 0.05]
    def off(n):
        at, size = np.asarray(room.parts[n].get("at") or (0, 0, 0), float), np.asarray(room.parts[n].get("size") or (0, 0), float)
        return min(float(np.linalg.norm(np.maximum(np.abs(np.asarray(p[:2]) - at[:2]) - size[:2] / 2, 0))) + 4 * abs(p[2] - at[2]) for p in near)
    parts = sorted((n for n in room.parts if n.startswith("zone:")), key=off)
    asks = [{"against": q["use"], "along": a} for q in room.record.get("walls") or [] for a in ALONG]
    asks += [{"against": s, "in": z, "along": a} for z in parts for s in SIDES for a in ALONG]
    tried, good, last = set(), [], None
    for w in asks:
        if w.get("in") != last and len(good) >= ENOUGH:
            break
        last = w.get("in")
        try:
            t = room.put(dict(row, put=w))
        except Exception:  # noqa: BLE001 - the relation gives no place there: the next wall is asked
            continue
        room.things.pop(row["id"], None)
        at = tuple(np.round(t.pose[:3], 1))
        if at in tried:
            continue
        tried.add(at)
        body, front, top = _shape(t), _before(t), t.pose[2] + t.piece["size"][2]
        if any(zlo < top and zhi > t.pose[2] + 0.02 and (s.distance(body) < CLEAR or s.intersection(front).area > 0.25 * front.area) for _, s, zlo, zhi in stood):
            continue
        d = min(float(np.linalg.norm(np.array(t.middle()) - np.asarray(q[:2]))) + 4 * abs(q[2] - t.pose[2]) for q in near)
        good.append((d, w, t))
    if own is not None:
        room.things[row["id"]] = own
    good.sort(key=lambda q: q[0])
    return [(w, t) for _, w, t in good]


def _pose(t) -> list:
    return [*t.pose[:3], float(np.degrees(t.pose[3]))]


def chest(room, rows: list, piece: str, give: dict) -> dict | None:
    """The chest's row, with every place the walls of the room offer it, nearest its owner's bed first; None where no wall has room."""
    owner = [t for t in room.things.values() if t.piece["kind"] == "bed"] or \
        [t for i, t in room.things.items() if t.piece["kind"] in ("table", "shelf")] or list(room.things.values())
    row = dict(id="give-chest", piece=piece, role="container", why=give["what"], must=True)
    good = wall_places(room, row, [[*o.middle(), o.pose[2]] for o in owner])
    if not good:
        return None
    room.things["give-chest"] = good[0][1]
    return dict(row, put=good[0][0], places=[_pose(t) for _, t in good[1:]])


MOVES = ("station", "store", "container", "table")      # a piece a room cannot do without, which another wall serves as well


LEVEL = 0.3        # m between the floor a piece was meant for and the one it may be moved to


def may_move(r: dict) -> bool:
    """Whether another wall serves a piece as well as the one its builder gave it."""
    return bool(r.get("must")) and r.get("role") in MOVES and not {"on", "over", "at", "hung", "fills"} & set(r.get("put") or {}) and "fire" not in str(r.get("why"))


def elsewhere(room, rows: list, why: dict, every: bool = False) -> list:
    """The rows; a piece its builder says must be there, that stands free on the floor and whose own relation has no place for it
    (`why`), stands at the wall place nearest that takes it, the others behind it. `every`: the others too are given wall
    places behind their own, for a room where one of them did not stand."""
    out = []
    for r in rows:
        w = r.get("put") or {}
        if not may_move(r) or r.get("piece") not in room.pieces:
            out.append(r)
            continue
        t = room.things.get(r["id"])
        if t is not None and not every:
            out.append(r)
            continue
        part = next((room.parts[p] for p in (w.get("in"), w.get("middle")) if isinstance(p, str) and p in room.parts), None)
        at = [*t.middle(), t.pose[2]] if t is not None else [*part["at"][:3]] if part else None
        good = wall_places(room, r, [at]) if at is not None else []
        good = [q for q in good if abs(q[1].pose[2] - at[2]) < LEVEL]      # never down in a pit or up on a stand its builder did not mean
        if t is None and good:
            room.things[r["id"]] = good[0][1]
            why.pop(r["id"], None)
            good = good[1:]
        out.append(dict(r, places=[*r.get("places", ()), *(_pose(q) for _, q in good)]) if good else r)
    return out


def book_on(room, rows: list, said: str = "") -> str | None:
    """The top a reader leaves a book on: the desk or the shelf the row's words speak of, else nearest the bed, a desk
    before a table before a shelf."""
    beds = [t for t in room.things.values() if t.piece["kind"] == "bed"]
    tops = [(i, t) for i, t in room.things.items() if t.piece.get("tops") and not t.piece.get("lid") and t.piece["kind"] in ("table", "shelf", "container")]

    def rank(q):
        i, t = q
        word = next((r.get("piece") or "" for r in rows if r["id"] == i), "") + " " + i
        kind = next((n for n, w in enumerate(TOPS) if w in word), len(TOPS))
        near = min((float(np.linalg.norm(np.array(t.middle()) - b.middle())) + 4 * abs(b.pose[2] - t.pose[2]) for b in beds), default=0.0)
        told = "desk" in said and "desk" in word or any(q in said for q in ("shel", "stack")) and t.piece["kind"] == "shelf"
        return near + 0.7 * kind - (100 if told else 0)
    return min(tops, key=rank)[0] if tops else None


def wanted(place: str, name: str, folder: Path, rows: list, pieces: dict) -> str | None:
    """The word of the chest the room is owed: none where its row gives no treasure or its builder stood a chest."""
    if not any(g["kind"] == "treasure" and not g.get("open") for g in of(place, name)) or any(map(is_chest, rows)):
        return None
    return city_chest(folder, pieces)


def laid(top, role: str) -> dict:
    """The one copy, lying a little aside on its broadest board, or on the one under a shelf's highest."""
    shelf = top.piece["kind"] == "shelf" and len(top.piece["tops"]) > 1
    return dict(of=[role], how="one", on=-2 if shelf else "broad", where=[0.3, 0.45], turn=-12, untidy=0.4, why="the book this room gives whoever reads it")


LIES = (0.6, 0.95, 0.75)        # m, its narrow way, its long way and its height: what shows an owner and lies on a table; greater is furniture
SHOWN = 3


def signed(place: str, name: str, room, rows: list, taken=()) -> tuple[dict, list]:
    """({top: [bases]}, what is owed) of what shows whose room it is (tools/places/whose.py): up to SHOWN of its owner's signature
    things that lie on a table, each kind on another top, the tops nearest the door first, where somebody coming in sees them."""
    from tools.places import serves, whose

    from .furnish import _has_shape, size
    row = next((r for r in serves.rows(place) or [] if r["room"] == name), {})
    if not row.get("whose") or row["whose"] not in whose.owners():
        return {}, []
    kinds = []
    for t in whose.signature(row["whose"], row.get("side")):
        fit = [b for b in t["pieces"].values() if not b.startswith("ArgoniaOwn") and _has_shape(b)
               and all(v <= m for v, m in zip((*sorted(map(float, size(b)[:2])), float(size(b)[2])), LIES))]
        if fit:
            kinds.append(fit)
    if not kinds:
        return {}, [f"whose: nothing that shows {row['whose']} lies on a table: a stand, a rack or a hanging of theirs is written into the room"]
    at = room.record.get("arrival") or [0, 0, 0]
    tops = [(i, t) for i, t in room.things.items() if t.piece.get("tops") and not t.piece.get("lid") and i not in taken and t.piece["kind"] in ("table", "shelf")]
    tops.sort(key=lambda q: (q[1].piece["kind"] != "table", float(np.linalg.norm(np.array(q[1].middle()) - at[:2])) + 4 * abs(q[1].pose[2] - at[2])))
    if not tops:
        return {}, [f"whose: the room has no top for what shows {row['whose']}"]
    out: dict = {}
    for n, of in enumerate(kinds[:SHOWN]):
        out.setdefault(tops[n % len(tops)][0], []).append(of)
    return out, []


def hidden(place: str, name: str) -> set:
    """The held pieces that show what this room's owner hides, where the room is a front of theirs: they stand in the inner rooms only."""
    from tools.places import serves, whose
    row = next((r for r in serves.rows(place) or [] if r["room"] == name), {})
    if row.get("side") != "front" or row.get("whose") not in whose.owners():
        return set()
    inner, front = ({b for t in whose.owners()[row["whose"]]["signature"] if (t.get("side") == "inner") is s for b in t["pieces"].values()} for s in (True, False))
    return inner - front


def shows(top, role: str, n: int) -> dict:
    """One of the owner's things, lying where the last one put on this top does not."""
    return dict(laid(top, role), where=[(0.3, 0.45), (0.72, 0.5), (0.5, 0.3)][n % 3], why="it shows whose room this is")


def add(place: str, name: str, room, rows: list, piece: str | None) -> tuple[list, dict, list]:
    """(the rows to add, {top: book}, what it could not give) for the room as its builder laid it out."""
    new, books, odd = [], {}, []
    for g in of(place, name):
        if g["kind"] == "treasure" and piece:
            if row := chest(room, rows, piece, g):
                new.append(row)
            else:
                odd.append(f"give-chest: no wall of the room has a place for {g['what']}")
        elif g["kind"] == "skill-book":
            if not g.get("item"):
                odd.append(f"give-book: the programme's row has no `item` for {g['what']}")
            elif at := book_on(room, rows, g["what"]):
                books[at] = g["item"]
            else:
                odd.append(f"give-book: the room has no top for {g['what']}")
    return new, books, odd
