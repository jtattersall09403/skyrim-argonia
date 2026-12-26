"""A room with no builder's list (carried from a source, or made from a modular kit) filled from a list of its own to Skyrim's amount for its
kind, in one placing. Its maker's pieces stand; what is short is worked out from the room as last measured (density) and added by relation.

    python -m tools.places.placing carried <place> [--rooms A,B] [--from <folder of lists>] [--write "<why>"] [--again]

A list is newworld/sources/furnish/<place>/<Room>.json:

    {"kind": "home", "about": "whose room it is and what is done in it", "palette": "reed lodge", "most": 2,
     "things": [{"piece": "store barrel", "put": {"against": "hearth"}, "why": "the fish oil"},
                {"piece": "woven table", "put": {"free": "middle"}, "goods": "household", "seats": 3},
                {"piece": "narrow wall shelf", "put": {"hung": "one before"}, "goods": "papers"}],
     "without": {"bed": "nobody sleeps here"}, "left_free": ["grate"]}

`kind` is one of Skyrim's (`placing contents`). `put` says the relation and what it is near: `against` a wall, in a `corner`, `free` on the floor,
`hung` on a wall or `over` a thing from above; near a feature of the room (door, hearth, bed, table, window, stair, station, middle) or `one before`.
`left_free` are words of its maker's pieces the room is known by (a sluice's grate, an altar): nothing of ours stands before them.
`most` is how many of one word the room takes (twice as many of a hung one), a row's own `most` how many of that word. The rows are gone through in order, and again where the room still wants more, so the first
rows are the ones it is known by; where that is past Skyrim's middle, the last are left out. The verdict, the strokes and what is
short come out as a builder's room does (rooms.py), and are written by the same hand.
"""
from __future__ import annotations

import json
import subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
LISTS = ROOT / "newworld/sources/furnish"
RELATIONS = {"against": "wall", "corner": "corner", "free": "free", "hung": "hung", "over": "over"}
FEATURES = ("door", "threshold", "hearth", "bed", "table", "window", "stair", "station", "middle")
BEFORE = "one before"
OVERWRITE = 1.6      # what is written to what is owed: a third of a list finds no place in a carried room, and what is past the count is left out after
TURNS = 6            # how often the rows are gone through
PAST = 1.02          # of Skyrim's middle: where the rest of a list is left out
LOW = 1.62           # m: the middle of a hung thing
CULTURE = {"Argonian": ("saxhleel", "reed lodge")}
SEAT = {"saxhleel": ("stool", "woven chair")}       # by wealth: under 3, from 3


def lists(place: str, src: Path | None = None) -> dict:
    """{room: its list} of a place."""
    d = src or LISTS / place
    return {f.stem: json.loads(f.read_text()) for f in sorted(d.glob("*.json")) if f.name != "targets.json"} if d.is_dir() else {}


@lru_cache
def words() -> dict:
    """Every word with its measured size: the shape table the kit's builders furnish by, as its main branch has it, and our own words of each."""
    from .__main__ import KIT_PY
    from .table import words as ours
    repo = KIT_PY.parents[2]
    got = subprocess.run(["git", "-C", str(repo), "show", "origin/main:kits/core/furnish/table.json"], capture_output=True, text=True)
    if got.returncode:
        raise SystemExit(f"carried: no shape table on the kit's main branch in {repo} ({got.stderr.strip()[-200:]})")
    said = json.loads(got.stdout)["pieces"]
    from .table import kept
    got = {w: {**said.get(w, {}), **r} for w, r in {**said, **ours()}.items()}
    return {w: r if r.get("size") or "base" not in r else {**kept(w, ours()[w]), **r} for w, r in got.items()}       # a word newer than the kit's table is measured here


def wrong(d: dict, pieces: dict) -> list:
    """What in a list cannot be read, in words: before anything is opened."""
    import difflib

    from . import fuller
    goods = json.loads((HERE / "goods.json").read_text())["kinds"]
    out = [] if d.get("kind") in fuller.measured() else [f"kind '{d.get('kind')}' is none of Skyrim's: {', '.join(fuller.measured())}"]
    if not str(d.get("about") or "").strip():
        out.append("about: whose room it is and what is done in it is not said")
    for n, r in enumerate(d.get("things") or [], 1):
        w, put = r.get("piece"), r.get("put") or {}
        if w not in pieces:
            out.append(f"row {n}: no piece '{w}'; near it: {', '.join(difflib.get_close_matches(str(w), pieces, 4, 0.4)) or 'none'}")
        if len(put) != 1 or next(iter(put)) not in RELATIONS:
            out.append(f"row {n} ({w}): put is one of {', '.join(RELATIONS)}, with what it is near")
        elif (near := next(iter(put.values()))) != BEFORE and near not in FEATURES:
            out.append(f"row {n} ({w}): '{near}' is no feature of a room: {', '.join(FEATURES)}, or '{BEFORE}'")
        elif near == BEFORE and n == 1:
            out.append(f"row 1 ({w}): nothing is before it")
        if r.get("goods") and r["goods"] not in goods:
            out.append(f"row {n} ({w}): no goods '{r['goods']}': {', '.join(goods)}")
    return out


def standing_kinds(rows: list, cat: dict) -> set:
    """The kinds of thing its maker's pieces already give a room."""
    from . import contents, enough
    out = set()
    for r in rows:
        b = cat.get(r.get("base")) or {}
        if not r.get("removed") and (k := contents.what(str(b.get("edid") or ""), str(b.get("type") or ""))):
            out.add(enough.SAME.get(k, k))
    return out


def owed(d: dict, was: dict) -> tuple[float, float]:
    """(square metres of floor to cover, metres of wall to use) that a room wants beyond what stands in it, to Skyrim's middle and a tenth over."""
    from . import enough
    floor, wall = was.get("floor_m2") or 0.0, was.get("wall_m") or 0.0
    want = enough.counts(d["kind"], floor, wall)
    return max(0.0, enough.OVER * want["covered"] - (1 - was.get("floor_bare", 1.0)) * floor), max(0.0, enough.OVER * want["walls"] - was.get("wall_used", 0.0) * wall)


def across(p: dict) -> tuple[float, float, float]:
    """(how much wall a piece takes seen from its front, how deep it is, how high): a banner modelled edge on is as wide as its cloth."""
    if p.get("fallen"):         # fallen stone is a ruin's fabric to the count (density.carried_shell): it fills nothing
        return 0.0, 0.0, [*p.get("size", (0, 0, 1.0)), 1.0][2]
    x, y, z = [*p.get("size", (0.8, 0.8, 1.0)), 1.0][:3]
    return (y, x, z) if str(p.get("front") or "").endswith("x") else (x, y, z)


def lacks(d: dict, was: dict, has: set, pieces: dict) -> list:
    """What a list is short of before it is placed: the kinds of thing nearly every such room of Skyrim's has, and rows enough to fill it."""
    from . import enough
    if not was.get("floor_m2"):
        return ["the room has not been measured: `placing density` first"]
    no, out = d.get("without") or {}, []
    kinds = has | {k for r in d["things"] for k in enough.kinds_of(r["piece"], pieces[r["piece"]])} | {k for r in d["things"] for k, of in enough.LOOSE.items() if r.get("goods") in of} | ({"seat"} if any(r.get("seats") for r in d["things"]) else set())
    if none := [k for k in enough.wanted(d["kind"], was["floor_m2"], {}, d) if k not in kinds]:
        out.append(f"none of these, which nearly every {d['kind']} of Skyrim's has: {', '.join(none)}")
    floor, wall = owed(d, was)
    f = w = 0.0
    for r in d["things"]:
        wide, deep, _ = across(pieces[r["piece"]])
        n = int(r.get("most") or d.get("most") or 2) * (2 if "hung" in r["put"] else 1)
        f += n * wide * deep if not {"hung", "over"} & set(r["put"]) and pieces[r["piece"]].get("kind") != "rug" else 0
        w += n * wide if {"against", "corner", "hung"} & set(r["put"]) else 0
    for much, need, of, k in ((f, floor, "m2 of floor under furniture", "floor"), (w, wall, "m of wall used", "walls")):
        if much < OVERWRITE * need and k not in no:
            out.append(f"its rows come to {much:.1f} {of} at the most, and it is {need:.1f} short: write to {OVERWRITE * need:.1f}")
    return out


def _flat(x):
    for q in x if isinstance(x, list) else [x]:
        if isinstance(q, list):
            yield from _flat(q)
        else:
            yield q


def _fits(faces, how: str, wide: float, high: float, foot: float) -> bool:
    """Whether some wall of the room is long and high enough for it: a tall cupboard is never asked of a hut's low wall."""
    if faces is None or how not in ("wall", "hung"):
        return True
    return any(f.height >= (0.85 * high if how == "wall" else foot + high) or f.height >= 2.2 for f in faces if not f.low and f.length >= 0.85 * wide)


def layout(d: dict, was: dict, who: dict, pieces: dict, base_of, faces=None) -> dict:
    """The list as a layout: its rows gone through in order till what is owed is written, each with one relation and its goods. `base_of(word)`: the held
    base of a word; `faces`: the room's walls."""
    from . import compose, household
    goods = json.loads((HERE / "goods.json").read_text())
    culture, pal = CULTURE.get(who.get("race"), ("", "marsh town"))
    pal = d.get("palette") or pal
    cast = {**goods["roles"], **compose.palette("marsh town"), **compose.palette(pal), **household.cast(who)}
    floor, wall = (OVERWRITE * v for v in owed(d, was))
    things, n, got = [], Counter(), [0.0, 0.0]
    most, rich = int(d.get("most") or 2), int(who.get("wealth") or 2) >= 3
    for turn in range(TURNS):
        prev, before = None, len(things)
        for r in d["things"]:
            if got[0] >= floor and got[1] >= wall and turn:
                break
            w, (how, near), p = r["piece"], next(iter(r["put"].items())), pieces[r["piece"]]
            how = RELATIONS[how]
            wide, deep, high = across(p)
            flat = p.get("kind") == "rug" or high < 0.06
            if n[w] >= int(r.get("most") or most) * (2 if how == "hung" else 1) or turn and (flat or how == "free" and got[0] >= floor or how in ("hung", "over") and got[1] >= wall):
                continue
            foot = 0.0
            if how == "hung":
                foot = p.get("foot") or max(1.0, LOW - high / 2)
                if not _fits(faces, how, wide, high, foot):     # a low wall takes it a hand under its top
                    foot = max((f.height for f in faces if f.length >= 0.85 * wide), default=0.0) - high - 0.08
                if foot < 0.75:
                    continue
            if not _fits(faces, how, wide, high, foot):
                continue
            n[w] += 1
            tid = f"{w.replace(' ', '-').replace(chr(39), '').replace(',', '')}-{n[w]}"
            like = {prev: 4, "middle": 0.1} if near == BEFORE and prev else {"middle" if near == BEFORE else near: 0.5 if turn else 1.5, "door": 0.05}
            at = {"as": how, "floor": "any", "like": like}
            if turn or near == "middle":
                at["fill"] = True
            if how == "hung":
                at["height"] = round(foot, 2)
            t = dict(id=tid, base=base_of(w, culture), role=w, why=r.get("why") or f"{w}: {d['about'][:80]}", stands=at, optional=True, **({"front": p["front"]} if p.get("front") else {}))
            seats = int(r.get("seats") or 0)
            if how == "wall" and p.get("kind") in ("shelf", "container", "table") or seats:
                t["users"] = ["front"]
            if r.get("goods") and p.get("kind") in ("shelf", "table", "container", "hung"):
                g, tall = goods["kinds"][r["goods"]], p.get("kind") in ("shelf", "hung")
                if of := [i for i in dict.fromkeys(_flat((g.get("boards") if tall else g.get("top")) or [])) if i in cast]:
                    t["lay"] = [dict(of=of, how="row", on="boards" if p["kind"] == "shelf" else "top", fill=[0.55, 0.85] if p["kind"] != "table" else [0.3, 0.55], untidy=0.7)]
            things.append(t)
            got[0] += 0 if flat or how in ("hung", "over") else wide * deep
            got[1] += wide if how in ("wall", "corner", "hung") else 0
            for k in range(min(seats, 1 if how == "wall" else 4)):
                sw = r.get("seat") or SEAT.get(culture, ("stool", "chair"))[rich]
                things.append(dict(id=f"{tid}.s{k}", base=base_of(sw, culture), role=sw, why="a seat at it", at=dict(of=tid, side=("-y", "+y", "-x", "+x")[k], gap=-0.08), optional=True))
                got[0] += 0.8 * pieces[sw]["size"][0] * pieces[sw]["size"][1] if sw in pieces else 0
            if how != "hung":
                prev = tid
        if len(things) == before or got[0] >= floor and got[1] >= wall:
            break
    return dict(name="full", palette=pal, cast=cast, household={k: who.get(k) for k in ("seed", "trade", "wealth", "race")}, things=things)


def unchanged(mine: dict, ops: list) -> dict:
    """What an earlier run of the list stood that this run says nothing of: it lays it again just as it stands."""
    told = {o["id"] if o["op"] == "ref.remove" else o["ref"]["id"] for o in ops}
    return {i: r for i, r in mine.items() if i not in told}


def fewest(order: list, past) -> int:
    """How many of the list's first things reach the middle (`past(n)`), all of them where none do."""
    lo, hi = 0, len(order)
    if not hi or not past(hi):
        return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if past(mid) else (mid, hi)
    return hi


def only_inside(sp, rows: list, cat: dict) -> tuple[int, int]:
    """The survey of a carried room kept to what its people can walk to: the outer skin of a hut has faces and ground of its own, which are no
    wall and no floor of the room. The test is the count's own (density.floors)."""
    import numpy as np

    from . import density as D
    tris, stood = D.carried(rows, cat)
    if not len(tris) or not stood:
        return len(sp.survey.faces), len(sp.survey.faces)
    o = np.asarray(sp.scene.origin, float) / 70
    rays = D.Rays(tris)
    rays.normal = D.normals(tris)[:, 2]
    here, q = np.array([(s["lo"] + s["hi"]) / 2 for s in stood]), tris.reshape(-1, 3)
    lo = np.maximum(np.percentile(here, 1, axis=0) - [6, 6, 5], q.min(0))
    levels = D.floors(rays, lo, np.minimum(np.percentile(here, 99, axis=0) + [6, 6, 6], q.max(0)), D.ways_in(rows))

    def on(xy, z):
        w = np.asarray(xy, float).reshape(-1, 2) + o[:2]
        ij, z, out = np.floor((w - lo[:2]) / D.CELL).astype(int), np.broadcast_to(np.asarray(z, float), len(w)) + o[2], np.zeros(len(w), bool)
        for h, m in levels:
            ok = ((ij >= 0) & (ij < m.shape)).all(1) & (abs(z - h) < 0.3)
            out[ok] |= m[ij[ok, 0], ij[ok, 1]]
        return out
    was = len(sp.survey.faces)
    sp.survey.faces[:] = [f for f in sp.survey.faces if on(np.asarray(f.a) + np.asarray(f.tan) * f.length * np.array([0.25, 0.5, 0.75])[:, None] + np.asarray(f.into) * 0.3, f.floor).any()]
    for s in sp.survey.surfaces:
        if s.kind == "floor":
            s.stood = s.stood & on(sp.survey.centre(s.ij), s.zs)
    return was, len(sp.survey.faces)


def see(sp, room: str) -> None:
    """The beds, tables and hearths its maker stood, as features a row may say it is near."""
    import re

    import numpy as np

    from tools.places import interiors

    from . import stands
    f = stands.features(sp)
    levels = [s.z for s in sp.survey.surfaces if s.kind == "floor" and s.area > 1]
    for p in sp.scene.pieces:
        said = f"{p.name} {p.model or ''}"
        k = "bed" if interiors.BED_WORDS.search(said) and not interiors.BED_NOT.search(said) else "table" if re.search("table|desk|counter", said, re.I) else "hearth" if re.search("fire|burner|oven|stove|hearth", said, re.I) else None
        if k:
            c = np.asarray(p.render, float).reshape(-1, 3)
            x, y, z = (float(v) for v in (*((c.min(0) + c.max(0)) / 2)[:2], c[:, 2].min()))
            f.setdefault(k, []).append([x, y, float(min(levels, key=lambda v: abs(v - z))) if levels else z])


SEEN = 0.9          # m: how far round a piece the room is known by nothing of ours stands


def leave_free(sp, words_: list) -> list:
    """Each of the maker's pieces the list says the room is known by, with the ground round it, kept clear; the words no piece answers to."""
    import re

    import numpy as np

    from .space import Kept
    lost = []
    for w in words_:
        got = [p for p in sp.scene.pieces if re.search(re.escape(w).replace(r"\ ", ".?"), f"{p.name} {p.model or ''}", re.I)]
        for p in got:
            c = np.asarray(p.render, float).reshape(-1, 3)
            lo, hi = c.min(0), c.max(0)
            sp.kept.append(Kept(f"what the room is known by: {p.name}", "view", (lo + hi) / 2, (hi - lo) / 2 + [SEEN, SEEN, 0.0]))
        lost += [w] * (not got)
    return lost


def base_of(word: str, culture: str = "") -> str:
    from tools.places.ware import key_of
    q = words()[word]
    b = (q.get("makes") or {}).get(culture) or q["base"]
    return key_of(b[5:]) if b.startswith("ware:") else b


def take(place: str, room: str, d: dict, out: Path) -> dict:
    """The room placed once from its list; taken.json and ops.json as furnish.take leaves them."""
    from tools.places import layout as LY
    from tools.places.draft_bundle import catalogue

    from . import density as D
    from . import enough, household, run, scene
    root = run.root
    from .space import Space
    cat, was = catalogue(), enough._read(place).get(room) or {}
    sc = scene.gather(place, room, LY.session_ops(place))
    look = scene.look_of(place, room, LY.session_ops(place)).refs
    refs = {r["id"]: r for r in (look.values() if isinstance(look, dict) else look)}
    mine = {i for i, r in refs.items() if str(r.get("layout") or "") == "full"}       # an earlier run's of this list: it is laid afresh
    was_mine = {i: refs[i] for i in mine}
    if mine:
        sc = scene.gather(place, room, LY.session_ops(place), without=mine)
        refs = {i: r for i, r in refs.items() if i not in mine}
    sp = Space(sc)
    see(sp, room)
    if lost := leave_free(sp, d.get("left_free") or []):
        raise SystemExit(f"{room}: left_free: no piece of the room is a {', '.join(lost)}; it has {', '.join(sorted({str(p.name) for p in sp.scene.pieces})[:60])}")
    cut = only_inside(sp, list(refs.values()), cat)
    stood = D.measure(*D.carried(list(refs.values()), cat), D.ways_in(list(refs.values()))) or was
    asked = layout(d, stood, household.facts(place, room, {}), words(), base_of, sp.survey.faces)
    out.mkdir(parents=True, exist_ok=True)
    (out / "room.json").write_text(json.dumps(asked, indent=1))
    full = run.place_layout(place, room, asked, out, read=(sp, mine))
    ops = json.loads((out / "ops.json").read_text()) if (out / "ops.json").exists() else []
    ids = [str(r["id"]) for r in full["things"]]
    name = {LY.ref_id(f"{room}#full", i + e): i for i in ids for e in ("", ".cord", ".fire", ".frame")}
    order = [t["id"] for t in asked["things"] if "." not in t["id"]]
    same = unchanged(was_mine, ops)          # a second run says only what it changes: what it lays again just as it was stands too
    up = {root(name[i]) for i in [*same, *(o["ref"]["id"] for o in ops if o["op"] == "ref.add")] if i in name}
    order = [i for i in order if i in up]
    aim = enough.fuller.measured()[d["kind"]]

    def much(n):
        keep = set(order[:n])
        now = {**refs, **{i: r for i, r in same.items() if edit or root(name.get(i, "")) in keep}}
        for o in ops:
            if o["op"] == "ref.add" and root(name.get(o["ref"]["id"], "")) in keep:
                now[o["ref"]["id"]] = o["ref"]
            elif o["op"] == "ref.remove":
                now.pop(o["id"], None)
        return D.measure(*D.carried(list(now.values()), cat), D.ways_in(list(now.values())))

    def past(n):
        m = much(n)
        return bool(m) and 1 - m["floor_bare"] >= PAST * (1 - aim["floor_bare"][1]) and m["wall_used"] >= PAST * aim["wall_used"][1]
    from .asked import things
    n = len(order) if (edit := things()) else fewest(order, past)       # an edit of the things named: the rest of the room is no longer weighed
    keep = set(order[:n])
    ops = [o for o in ops if o["op"] != "ref.add" or root(name.get(o["ref"]["id"], "")) in keep] + [
        dict(op="ref.remove", space=room, id=i, call="fault", before=r) for i, r in same.items() if not edit and root(name.get(i, "")) not in keep]
    if full["verdict"] == "clear":
        (out / "ops.json").write_text(json.dumps(ops, indent=1))
    laid = [i for i in ids if root(i) in keep]
    by = {r["id"]: r for r in full["things"]}
    got = dict(place=place, room=room, verdict=full["verdict"], like=d["kind"], much=much(n), back={i: (by[i]["reasons"] or [{}])[0].get("text", "")[:300] for i in ids if by[i]["result"] != "PLACED" and "~" not in i},
               owed=[], under=[], thin=[], goods_said=[], walking=full["walking"].get("own") or [], containers={}, counts=full["counts"], fullness=full["fullness"]["floors"],
               solve=full["seconds"], peak_gb=full["peak_gb"], faces=cut, kept=[n, len(order)], shots=[], loose=[i for i in laid if "~" in i])
    (out / "taken.json").write_text(json.dumps(got, indent=1))
    return got


def unready(place: str, got: dict, goals: dict | None = None) -> dict:
    """{room: what is wrong with its list or lacking in it}, in seconds: such a room is not placed. `goals`: the rooms' measured targets as the
    repository has them (furnish.targets_of), which need no game file; else they are read off the place's files here."""
    from . import enough
    pieces, out, cat = words(), {}, None
    for room, d in got.items():
        f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
        if not f.exists():
            out[room] = ["the place has no such room"]
        elif bad := wrong(d, pieces):
            out[room] = bad
        elif goals is not None:
            t = goals.get(room) or {}
            if t.get("under", ["floor"]) and (q := lacks(d, t, set(t.get("holds") or ()), pieces)):
                out[room] = q
        else:
            from tools.places.draft_bundle import catalogue
            cat = cat or catalogue()
            was = enough._read(place).get(room) or {}
            if was.get("under", ["floor"]) and (q := lacks(d, was, standing_kinds([json.loads(x) for x in f.read_text().splitlines() if x.strip()], cat), pieces)):
                out[room] = q
    return out
