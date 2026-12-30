"""One layout placed in one room, whole: the scene gathered, the room surveyed, every thing's real shape
measured, the layout solved, the proposal proved (the room's judge, the kit's walking check) and, where a thing
fails its proof, given another place and proved again; then what became of each thing written, with the strokes
that make the room so. Run in the kit's interpreter (tools/places/layout.py starts it).

    <kit python> -m tools.places.placing.run <place> <room> <layout.json> <out dir> [--no-proof] [--people] [--beside=<ops.json>,...]
"""
from __future__ import annotations

import json
import math
import re
import resource
import sys
import time
from pathlib import Path

import numpy as np

from . import asked, borne, compose, fullness, hung, lamps, relations, resting, scene, solver, validate
from .body import SIDES, Body, Posed
from .space import Space


def bodies_of(things: list, seen: dict | None = None) -> tuple[dict, dict, dict]:
    """Each thing's real shape ({id: Body}), its measure ({id: layout.measure's row}) and what could not be read
    ({id: words}). A thing with no piece chosen yet is the box of the size it gives."""
    from tools.places import interiors, use_space
    from tools.places.draft import falls
    bodies, meas, wrong = {}, {}, {}
    for t in things:
        tid = t.get("id")
        try:
            if t.get("built"):            # it stands there: its shape is read from what is built, and no row is written for it
                bodies[tid] = seen[(t["base"], None)]
                bodies[tid].furniture = False
            elif t.get("base"):
                key = (t["base"], tuple(t["tip"]) if t.get("tip") else None)
                m, body = Body.of(*key)
                meas[tid] = m
                if t.get("laid") and seen and key in seen:   # measured already when it was laid
                    bodies[tid] = seen[key]
                    continue
                # a seat or a bed set to a wall turns a side a person gets onto it from to the room: its entry
                # sides are read from its own markers (the judge's reading), and its front is one of them
                ways = _entries(m.get("model"), use_space)
                looks = sees(m.get("model"), use_space)
                if looks:
                    t["front"] = looks
                elif t.get("walls") is not None or t.get("corner") is not None:
                    if ways and t.get("front") not in ways:
                        t["front"] = ways[0]
                elif t.get("at") is not None and len(ways) == 1:
                    # a seat drawn up to a thing is got onto from the side away from it
                    t["front"] = {"-y": "+y", "+y": "-y", "-x": "+x", "+x": "-x"}[ways[0]]
                bodies[tid] = body
                body.front = t.get("front")
                body.seat = bool(looks)
                bodies[tid].moving = bool(m.get("model") and falls.moving(m["model"]))
                row = {"m": 1, "kind": m.get("kind"), "edid": m.get("edid"), "model": m.get("model")}
                bodies[tid].furniture = bool(interiors.furniture_like(row)) and not bodies[tid].flat
                bodies[tid].soft = bool(interiors.soft(row))
            elif t.get("extent"):
                bodies[tid] = Body.box(str(tid), *[float(v) for v in t["extent"]], front=t.get("front"))
                bodies[tid].furniture = t.get("kind") in ("furniture", "container")
            else:
                wrong[tid] = "it needs a base (or an extent [w, d, h] while no piece is chosen)"
        except SystemExit as e:
            wrong[tid] = str(e).removeprefix("layout: ")
    return bodies, meas, wrong


def sees(model, use_space) -> str | None:
    """The side of a seat its sitter looks to, by its sit marker's own heading: never by its bounds or by custom, for
    one maker's chair has its back at +y and another's at -y. None for what is no seat (a station is stood at: it is
    entered from one side alone, and that side is its front)."""
    marks = [q for q in use_space.markers(model) if q[4] == use_space.SIT]
    if not marks or len(_entries(model, use_space)) < 2:
        return None
    v = (math.sin(marks[0][3]), math.cos(marks[0][3]))
    return max(SIDES, key=lambda k: SIDES[k][0] * v[0] + SIDES[k][1] * v[1])


ROUNDS = 8           # how many times the room is proved again after what failed was given another place, or let go
ROUNDS_HIS = 3       # and where its builder has said where each thing stands: what still fails then is told him
NEAR_USE = 1.5   # a thing put this near a seat, a bed or a container may take its user's room


class Use:
    """The room's judge asked of one thing where it is proposed (use_space.faults: a seat's or a bed's way in, a
    sleeper's room, a container's lid and the side it is opened from), and of the furniture near it that it
    might leave unusable. The same test the proof makes, so what is accepted here passes there."""

    def __init__(self, sc, meas: dict, by_raw: dict, rid: dict, layout):
        self.sc, self.meas, self.by_raw, self.rid, self.layout = sc, meas, by_raw, rid, layout
        self.back = {v: k.removesuffix(".cord").removesuffix(".fire").removesuffix(".frame") for k, v in rid.items()}
        self._m: dict = {}

    def piece(self, tid: str, p) -> dict | None:
        from tools.places import xform
        m = self.meas.get(tid)
        if m is None:
            return None
        key = (tid, tuple(np.round(p.at, 4)), round(p.yaw, 3))
        if key not in self._m:
            ref = self.layout.ref_of(self.by_raw[tid], {"position": [*map(float, p.at), float(np.radians(p.yaw))]}, m,
                                     self.sc.origin)
            self._m[key] = dict(id=self.rid[tid], kind=ref["kind"], edid=m.get("edid"), model=m.get("model"),
                                base=ref["base"], m=xform.matrix(ref["pos"], ref["rot"], 1.0))
        return self._m[key]

    def on_fire(self, tid: str, faults: list) -> list:
        """What is said of a pot on a fire, less what is only that: the hearth is under it, and it stands at its mouth."""
        if not (self.by_raw[tid].get("put_at") or {}).get("fire"):
            return faults
        from tools.places.kit_fires import KINDS
        flames = [str(q["id"]) for q in self.sc.look if q.get("base") in {k.get("flame") for k in KINDS.values()}]
        return [f for f in faults if "of its footprint has floor" not in f and "mouth of" not in f
                and not ("no way in" in f and any(i in f for i in flames))]

    def used(self, tid: str) -> bool:
        m = self.meas.get(tid)
        return bool(m) and (self.by_raw[tid].get("kind") or m.get("kind")) in ("furniture", "container")

    def __call__(self, t, p, ctx):
        from tools.places import use_space

        from .result import no
        me = self.piece(t.id, p)
        if me is None:
            return None
        others = list(self.sc.look) + [q for o, po in ctx.placed.items() if o != t.id
                                       for q in [self.piece(o, po)] if q is not None]

        def by(words):
            return next((self.back[i] for i in self.back if i in words and self.back[i] != t.id), None)
        def faults(piece):      # outdoors the floor is the land and the city's paving, no piece of the look scene: that a
            got = use_space.faults(piece, others + [me])     # seat bears on it all over is Space.rest's own measure
            return [w for w in got if "of its footprint has floor" not in w] if hasattr(self.sc, "homes") else got
        if self.used(t.id):
            said = faults(me)
            f = self.on_fire(t.id, said)
            if said and not f and any("no way in" in w for w in said):     # its cook would stand in the flame: another side first, where one is clear
                for x, y, z, yaw in t.raw["put_at"].get("or") or ():
                    q = self.piece(t.id, p.moved((x, y, p.at[2]), yaw))
                    if not any("no way in" in w for w in faults(q)):
                        return no("NO_USE", "its cook would stand in the flame there")
            if f:
                return no("NO_USE", "a person could not use it there: " + self.plain(f[0]), by=by(f[0]))
        lo, hi = p.box()
        for o, po in ctx.placed.items():
            if o == t.id or not self.used(o):
                continue
            olo, ohi = po.box()
            if (olo > hi + NEAR_USE).any() or (ohi < lo - NEAR_USE).any():
                continue
            f = self.on_fire(o, faults(self.piece(o, po)))
            if f:
                return no("TAKES_USE", f"it would leave {o} with no use: " + self.plain(f[0]), by=o)
        return None

    def plain(self, words: str) -> str:
        for i, tid in self.back.items():
            words = words.replace(i, tid)
        return words


def _entries(model, use_space) -> list:
    """The sides of a piece (its own frame) a person gets onto it from, by its sit and sleep markers."""
    out = []
    for (_x, _y, _z, h, kind, e) in use_space.markers(model):
        if kind not in (use_space.SIT, use_space.SLEEP):
            continue
        c, sn = math.cos(h), math.sin(h)
        for bit, (ax, ay) in use_space.SIDES.items():
            if e & bit:
                way = (ax * c + ay * sn, -ax * sn + ay * c)
                side = max(SIDES, key=lambda k: SIDES[k][0] * way[0] + SIDES[k][1] * way[1])
                if side not in out:
                    out.append(side)
    return out


def standing_ids(place: str, room: str, session) -> set:
    """What stands in the room with the session's strokes on it, each by the last part of its id."""
    from tools.places.look.scene import Scene as Look
    refs = Look(place, session or None, space=room).refs
    return {str(r["id"]).split(".")[-1] for r in (refs.values() if isinstance(refs, dict) else refs)}


def besides(beside, stands: set) -> list:
    """The strokes of the spaces filled before this one, as far as they are still to come: what an earlier run added and
    stands there now is not added again, and what is gone is not taken away twice."""
    out, stands = [], set(stands)
    for o in beside:
        add = o["op"] == "ref.add"
        i = str(o["ref"]["id"] if add else o.get("id")).split(".")[-1]
        if (i in stands) == add:
            continue
        (stands.add if add else stands.discard)(i)
        out.append(dict(o, n=10 ** 6 + len(out)))
    return out


def gives_way(cut_by: dict, rows: dict) -> dict:
    """{thing: [ways]} of what has to move for the cut ways to open. Where a thing the room cannot do without cuts only the way to
    one it can do without (a bed, and the way to the box beside it), the second gives way."""
    out: dict = {}
    for tid, issues in cut_by.items():
        for i in issues:
            to = i.split("/")[-1].partition(" user ")[0]
            it = to if to in rows and rows[to].get("optional") and not rows.get(tid, {}).get("optional") else tid
            out.setdefault(it, []).append(i)
    return out


def done_without(cut_by: dict, own: list, rows: dict) -> tuple[dict, list]:
    """({what the room goes without at the end of the rounds: why}, the ways still cut). A thing nobody asked for that alone cuts a way goes; and where
    what cuts it must stand, a thing nobody asked for that only this way led to: the room is not held back by an urn, nor by a shelf behind an altar."""
    opt = {t for t, r in rows.items() if r.get("optional")}
    out = {t: "it cuts a way the room's people walk: " + ", ".join(cut_by[t]) for t in cut_by if t in opt}
    still = [i for i in own if not any(i in cut_by[t] for t in out)]
    for i in list(still):
        to = i.rpartition("/")[2].rpartition(" user ")[0]
        if to in opt:
            by = next((t for t, of in cut_by.items() if i in of), None)
            out[to] = "nobody can come to it" + (f": {by} is in the way" if by else "")
            still.remove(i)
    return out, still


def root(tid: str) -> str:
    """The row of its list a thing came with: its goods, seats and cord go where it goes."""
    return tid.split("~")[0].split(".")[0]


def alone(things: list, names, tag: str, stand, lies_on=lambda i: ()) -> tuple[list, set, set]:
    """The things of a list that an edit of its room is about (`names`: rows of the list, a word whose rows are numbered, or `table~` for what lies on the table), every other left as it
    stands: (those things, the rows that go to make place for them, the names that are no row of the list any more). `stand`: what stands in the room,
    each by the last part of its id. A named thing that is placed by one that stands is placed by that very piece. `lies_on(i)`: what goes where
    the standing thing i goes, for what lay on a thing of the list that is placed anew."""
    from tools.places.layout import ref_id
    rows = {t["id"]: root(t["id"]) for t in things if t.get("id")}
    names = set(names)
    told = {n: {t for t, r in rows.items() if n in (t, r) or n.endswith("~") and t.startswith(n)} or {t for t, r in rows.items() if re.sub(r"-\d+$", "", r) == n} for n in names}
    got = set().union(*told.values())
    gone = {ref_id(tag, n) for n in names | got} & set(stand)
    lost = {n for n, of in told.items() if not of}
    at = {ref_id(tag, t): t for t in rows}
    todo = list(gone)
    while todo:
        for k in lies_on(todo.pop()):
            k = k.split(".")[-1]
            if k in stand and k not in gone:
                gone.add(k)
                todo.append(k)
                if k in at:         # it is of the list too: it is laid again on the thing as that now stands
                    got.add(at[k])
    held = {t: ref_id(tag, t) for t in rows if t not in got and ref_id(tag, t) in stand}

    def by_piece(v, key=None):
        if isinstance(v, dict):
            return {held.get(k, k): by_piece(x, k) for k, x in v.items()}
        if isinstance(v, list):
            return [by_piece(x, key) for x in v]
        return held.get(v, v) if isinstance(v, str) and key not in ("id", "role", "base", "why") else v
    takes = {held[t["id"]]: [t["takes"]] if isinstance(t["takes"], str) else list(t["takes"]) for t in things if t.get("id") in held and t.get("takes")}

    def with_place(t):      # what a standing thing may stand in, what is laid on it or set at it may too
        at = {t.get("on"), (t.get("at") or {}).get("of") if isinstance(t.get("at"), dict) else None, (t.get("put_at") or {}).get("on")} & takes.keys()
        own = t.get("takes") or []
        return {**t, "takes": [*([own] if isinstance(own, str) else own), *(q for i in sorted(at) for q in takes[i])]} if at else t
    return [with_place(by_piece(t)) for t in things if t.get("id") in got], gone, lost


def place_layout(place: str, room: str, lay: dict, out: Path | None = None, proof: bool = True, *, after=None, beside=(), read=None) -> dict:
    """`read`: the room as the caller has read it already ((its Space, what it was read without)), taken where it is the same room, and its walls
    where only what stands in it differs."""
    from tools.places import layout
    from tools.places.look.verbs import _filed
    from tools.places.ware import key_of as ware_key

    from .result import PLACED, UNSATISFIED, UNVERIFIED, Why, no
    t0, cpu0 = time.time(), time.process_time()
    out_ = "space" in lay         # an outdoor space's description: its ground, its ways and its proof are read outdoors
    frames = None
    if out_:
        from . import outdoors
        lay, frames = outdoors.with_frames(outdoors.with_stock(outdoors.with_fronts(lay, place), place), place)
    things, unlaid, seen = compose.expand(lay, room, frames)
    things, left_out = layout.expand(things)
    left_out = unlaid + left_out
    owner = str(lay.get("name") or room)
    tag = room if not lay.get("name") else f"{room}#{lay['name']}"
    session = layout.session_ops(place)
    session = session + besides(beside, standing_ids(place, room, session) if beside else set())
    only, gone = set(lay.get("only") or asked.things()), set()
    if only:
        from .moved import with_it
        look, every = scene.look_of(place, room, session), {layout.ref_id(tag, t["id"]): t for t in things if t.get("id")}
        full_id = {str(p["id"]).split(".")[-1]: p["id"] for p in look.pieces if str(p["id"]).startswith("LAY") and p.get("m") is not None}
        things, gone, lost_ = alone(things, only, tag, {str(r["id"]).split(".")[-1] for r in _rows(place, room, session)}, lambda i: with_it(look, full_id[i], seats=False) if i in full_id else ())
        if none := sorted(n for n in lost_ if layout.ref_id(tag, n) not in gone):
            raise SystemExit(f"{owner}: its list has no {', '.join(none)}, and nothing of that name stands there")
        left_out = [w for w in left_out if any(n in str(w) for n in only)]
    rid = {t["id"]: layout.ref_id(tag, t["id"]) for t in things if t.get("id")}
    cord_of = {t["id"] + ".cord": t["id"] for t in things if t.get("id") and (relations.kind_of(t) == "over" or (t.get("put_at") or {}).get("cord"))}
    fires = json.loads((Path(__file__).parent / "fires.json").read_text())     # where the fire burns in a piece held cold
    cord_of.update({t["id"] + ".fire": t["id"] for t in things if t.get("id") and t.get("base") in fires})
    frame = {t["id"] + ".frame": t["put_at"]["frame"] for t in things if t.get("id") and (t.get("put_at") or {}).get("frame")}     # hung.py
    cord_of.update({c: c.removesuffix(".frame") for c in frame})
    rid.update({c: layout.ref_id(tag, c) for c in cord_of})
    old = [r for r in _rows(place, room, session) if r["id"].split(".")[-1] in gone | set(rid.values())] if only else \
        _old(place, room, session, set(rid.values()), owner, lay.get("replaces") or ())
    if out_:        # a list written over somebody's own work leaves what the place's files speak of, and stands its things round it (the South Watch's strongbox, 2026-12-26)
        theirs = borne.promised(place, [r for r in old if r["id"].split(".")[-1] not in set(rid.values())])
        old = [r for r in old if r["id"] not in theirs]
        lay = {**lay, "given": borne.promised(place, [r for r in old if r.get("kind") == "container"])}
    without = set(rid.values()) | {r["id"] for r in old}
    same = read is not None and not out_ and not any(str(q["id"]) in without or str(q["id"]).split(".")[-1] in without for q in read[0].scene.look) and set(read[1]) <= without
    sc = outdoors.gather(place, lay, session, without=without) if out_ else read[0].scene if same else \
        scene.gather(place, room, session, without=without, his=bool(lay.get("his")))
    t1 = time.time()
    sp = outdoors.read(sc) if out_ else read[0] if same else Space(sc, was=read[0] if read else None)
    lost = sp.name_faces(lay.get("faces"))
    t2 = time.time()
    bodies, meas, wrong = bodies_of(things, seen)
    t3 = time.time()
    raws = [t for t in things if t.get("id") in bodies]
    by_raw = {t["id"]: t for t in things if t.get("id")}
    stood_ = stood_at([every[i] for i in {t.get("on") for t in raws if t.get("laid")} if i in every], look, tag, sc.origin) if only else {}
    banned: dict = {}
    rounds, proofs, walking = 0, {}, dict(status="not run", why="no proof asked")
    use = Use(sc, meas, by_raw, rid, layout)
    res = None
    walks, judged = vars(sp).setdefault("walks_proved", {}), vars(sp).setdefault("judged", {})        # a room laid a second time, a few things of it other, is proved again only there
    while True:
        res = solver.solve(sp, [t for t in raws if not t.get("laid")], bodies, banned=banned, use=use, again=res)
        lay_on(res, [t for t in raws if t.get("laid")], bodies, banned, stood_)
        by = {r["id"]: r for r in res["things"]}
        refs = {tid: layout.ref_of(by_raw[tid], {"position": [*map(float, r["pose"].at), float(np.radians(r["pose"].yaw))]},
                                   meas[tid], sc.origin)
                for tid, r in by.items() if r["pose"] is not None and tid in meas}
        for c, tid in cord_of.items():      # what lets a hung thing down from a high roof, and a hearth's fire, stay with it
            if c.endswith(".fire"):
                if tid in refs:
                    f = fires[by_raw[tid]["base"]]
                    at = by[tid]["pose"].world([f["at"]])[0]
                    by_raw[c] = dict(id=c, base=f["fire"], role="fire", why=f"the fire in {tid}")
                    refs[c] = {"base": f["fire"], "kind": "static", "rot": [0.0, 0.0, 0.0], "scale": f["scale"],     # a flame is
                               "pos": [round(float(v) * layout.UNITS + float(o), 2) for v, o in zip(at, sc.origin)]}  # drawn about its own origin
                continue
            if c in frame:
                if tid in refs:
                    f, p = frame[c], by[tid]["pose"]
                    by_raw[c] = dict(id=c, base=f["base"], role="frame", why=f"what {tid} hangs from, over its fire")
                    meas[c] = meas.get(c) or bodies_of([by_raw[c]], {})[1][c]
                    refs[c] = layout.ref_of(by_raw[c], {"position": [*map(float, p.world([f["at"]])[0]), float(np.radians(p.yaw))]}, meas[c], sc.origin)
                continue
            got = next((v for k, v in by.get(tid, {}).get("notes", ()) if k == "cord"), None) if tid in refs else None
            if got:
                by_raw[c] = dict(id=c, base=ware_key(f"Cord{got[0]}"), role="cord", why=f"lets {tid} down from the roof")
                meas[c] = bodies_of([by_raw[c]], {})[1][c]
                refs[c] = layout.ref_of(by_raw[c], {"position": [*got[1], 0.0]}, meas[c], sc.origin)
        if not proof or not refs:
            if proof and out_:          # its builder's own pieces and nothing more: they stand in the ways as he left them
                walking = dict(status="nothing of ours stands in a way", own=[])
            break
        ops = _ops(place, room, owner, rid, refs, by_raw, old, set(), layout, _filed, lay)
        proofs = {} if out_ else validate.judge(place, room, session, ops, {rid[t] for t in refs}, judged)
        hooked = {frozenset((rid[c], rid[tid])) for c, tid in cord_of.items() if not c.endswith(".fire")}      # a pot's bail goes over its hook
        for tid in by_raw:
            if rid.get(tid) in proofs:
                kept = [f for f in proofs[rid[tid]] if use.on_fire(tid, [f["text"]]) and frozenset((rid[tid], f["into"])) not in hooked and not (lay.get("his") and str(f["into"]).startswith("no wall within"))]      # a bed out in the room is its builder's own choice
                proofs.update({rid[tid]: kept}) if kept else proofs.pop(rid[tid])
        taken = {x for i, t in res["compiled"].items() for x in t.takes if i in by and by[i]["pose"] is not None and "slot" not in dict(by[i]["notes"])}
        floor = repr((sorted(taken), lay.get("narrow") or (), sorted((u.id, *np.round(u.centre, 3)) for u in res["ctx"].users), sorted((k, *np.round(p.at, 3), round(p.yaw, 2)) for k, p in res["ctx"].placed.items() if res["ctx"].on.get(k) is None)))
        if floor not in walks:     # the walk is of what stands on the floor: the same floor is walked once
            walks[floor] = outdoors.walk_proof(sp, res["ctx"].placed) if out_ else validate.walk(sp, res["ctx"], res["compiled"], taken, lay.get("narrow") or ())
        walking = walks[floor]
        back = {v: cord_of.get(k, k) for k, v in rid.items()}
        # a thing with no surface that holds it is not helped by another place of the same kind: it is said at once
        bad = {back[i]: (0.12, " ; ".join(use.plain(f["text"].split(": settle it")[0].split(": place it again")[0])
                                         for f in fs))
               for i, fs in proofs.items() if i in back and back[i] in refs and any(f["rule"] != "floats" for f in fs)}
        for tid, issues in gives_way(walking.get("cut_by") or {}, by_raw).items():   # a way is cut for a body's width about it
            bad[tid] = (0.5, (bad[tid][1] + " ; " if tid in bad else "") + "it cuts a way the room's people walk: "
                        + ", ".join(issues))
        over = rounds - (ROUNDS_HIS if lay.get("his") else ROUNDS)       # past its rounds a room only goes without what it can go without
        if not bad or over >= 2 or over >= 0 and not all(by_raw[t].get("optional") for t in bad):
            break
        rounds += 1
        let_go: list = []
        for tid, (near, words) in bad.items():   # that place, and near it, is refused; the thing is placed again
            top = tid
            while not res["compiled"][top].optional and res["compiled"][top].parent in res["compiled"]:
                top = res["compiled"][top].parent
            if (banned.get(tid) or over >= 0) and res["compiled"][top].optional:      # it failed at another place already: the room does without it
                banned.setdefault(top, []).append((np.array(by[tid]["pose"].at), np.inf, "its proof failed wherever it stood: " + words))
                if top not in bad:
                    let_go.append(top)
                continue
            banned.setdefault(tid, []).append((np.array(by[tid]["pose"].at), near, "its proof failed there: " + words))
        res["kept"]["refused"] = [t for t in [*bad, *let_go] if not by_raw[t].get("laid")]
        if all(by_raw[tid].get("laid") for tid in bad):     # a loaf or a jar is left out where it lies: nothing else moves
            for tid, (_near, words) in bad.items():
                by[tid].update(result="OPTIONAL_OMITTED", pose=None, reasons=[no("PROOF", "its proof failed there: " + words)])
                refs.pop(tid)
                for c in (tid + ".cord", tid + ".fire", tid + ".frame"):
                    refs.pop(c, None)
                res["ctx"].placed.pop(tid, None)
                proofs.pop(rid[tid], None)
            break
    t4 = time.time()
    back = {v: cord_of.get(k, k) for k, v in rid.items()}
    failed = {back[i]: fs for i, fs in proofs.items() if i in back}
    cut = walking.get("cut_by") or {}
    spared, still = done_without(cut, walking.get("own") or [], by_raw)
    if spared:
        walking = dict(walking, own=still, went_without=sorted(spared))
        cut = {t: of for t, of in ((t, [i for i in of if i in still or t in spared]) for t, of in cut.items()) if of}
    rows = []
    for t in things:
        tid = t.get("id")
        r = by.get(tid) or dict(id=tid, result="INVALID_INPUT", reasons=[Why("NO_SHAPE", wrong.get(tid, ""), "input")],
                                pose=None, on=None, notes=[])
        result, reasons = r["result"], [w.to_json() for w in r["reasons"]]
        if r["pose"] is not None and (tid in failed or tid in cut or tid in spared):   # placed, and its proof still fails
            result = "OPTIONAL_OMITTED" if t.get("optional") else UNSATISFIED
            reasons = [dict(code="PROOF", kind="refused", rule=f["rule"],
                            text=use.plain(f["text"].split(": settle it")[0].split(": place it again")[0]))
                       for f in failed.get(tid, [])] \
                + ([dict(code="CUTS_A_WAY", kind="refused", text=spared.get(tid) or "it cuts a way the room's people walk: "
                         + ", ".join(cut[tid]))] if tid in cut or tid in spared else [])
        elif r["pose"] is not None and result == PLACED and proof and walking.get("status") == "not run" \
                and sc.work is not None:
            result = UNVERIFIED
            reasons = [dict(code="WALK_NOT_RUN", kind="note", text="the walking check did not run: "
                            + str(walking.get("why")))]
        row = dict(id=tid, role=t.get("role"), base=t.get("base"), result=result, reasons=reasons)
        if r["pose"] is not None:
            p = r["pose"]
            lo, hi = p.box()
            row.update(position=[round(float(v), 4) for v in p.at] + [round(float(np.radians(p.yaw)), 5)],
                       box=[[round(float(v), 3) for v in lo], [round(float(v), 3) for v in hi]], on=r["on"],
                       face=next((v for k, v in r["notes"] if k == "face"), None),
                       notes={k: v for k, v in r["notes"] if k in ("moved", "at_datum", "run")})
        rows.append(row)
    fell: dict = {}
    if not out_:
        up = {r["id"] for r in rows if r["result"] == PLACED}
        stand = _standing(place, room, session, without)
        lit = {k: v for k, v in refs.items() if k in up or cord_of.get(k) in up}
        dark = lamps.too_lit(lit, by_raw, stand)
        for r in rows:
            if r["id"] in dark:
                r.update(result="OPTIONAL_OMITTED", reasons=[no("PROOF", dark[r["id"]]).to_json()])
        up = {r["id"] for r in rows if r["result"] == PLACED}
        for i, w in hung.let_down({k: v for k, v in refs.items() if k in up or cord_of.get(k) in up}, stand).items():
            for r in rows:
                if r["id"] == i:
                    r.update(result="OPTIONAL_OMITTED", reasons=[no("PROOF", w).to_json()])
        go_with(rows)
        up = {r["id"] for r in rows if r["result"] == PLACED}
        fell = borne.falling({k: v for k, v in refs.items() if k in up or cord_of.get(k) in up}, stand)
        for r in rows:
            if r["id"] in fell:
                r.update(result="OPTIONAL_OMITTED", reasons=[no("PROOF", fell[r["id"]]).to_json()])
    else:            # the city's rows about what hangs here: what it hangs from is one of them
        up = {r["id"]: refs[r["id"]] for r in rows if r["result"] == PLACED and refs.get(r["id"], {}).get("base") in hung.hanging()}
        others = [v for k, v in refs.items() if k not in up and k in {r["id"] for r in rows if r["result"] == PLACED}]
        down = hung.let_down(up, [*_standing(place, room, session, without), *others]) if up else {}
        for r in rows:
            if r["id"] in down:
                r.update(result="OPTIONAL_OMITTED", reasons=[no("PROOF", down[r["id"]]).to_json()])
    if out_ and not only:        # what grows here takes the walls and the walls' feet that the goods left free
        from . import growth
        for p in growth.grow(sp, res["ctx"].placed, lay):
            tid = p["id"]
            by_raw[tid], rid[tid] = dict(id=tid, base=p["base"], role=p["role"], why=p["why"]), layout.ref_id(tag, tid)
            refs[tid] = growth.ref_of(p, sc.origin, {"tree": "tree", "foot plant": "plant"}.get(p["role"], "static"))
            rows.append(dict(id=tid, role=p["role"], base=p["base"], result=PLACED, reasons=[]))
    if out_:
        from . import openable
        up = {r["id"] for r in rows if r["result"] == PLACED}
        opened, short = openable.of(sc, {k: v for k, v in refs.items() if k in up}, lay, owner)
        for tid, base in opened.items():
            refs[tid] = {**refs[tid], "base": base, "kind": "container"}
    counts: dict = {}
    for r in rows:
        counts[r["result"]] = counts.get(r["result"], 0) + 1
    good = {r["id"] for r in rows if r["result"] == PLACED}
    good |= {c for c, tid in cord_of.items() if tid in good}
    required_out = [r["id"] for r in rows if r["result"] not in (PLACED, "OPTIONAL_OMITTED")]
    verdict = "clear" if not required_out and not sc.unread and not walking.get("own") else "to mend"
    full = dict(place=place, room=room, layout=owner, verdict=verdict, things=rows, counts=counts, left_out=left_out,
                search=res["search"], walls=res["walls"], walking=walking, proof_rounds=rounds, faces_lost=lost,
                unread=sc.unread, shell_said=" ".join(sc.said), datums=sp.datums(),
                scene=dict(standing=len(sc.pieces), fingerprint=sc.fingerprint()),
                seconds=dict(cpu=round(time.process_time() - cpu0, 1), gather=round(t1 - t0, 1), survey=round(t2 - t1, 1), shapes=round(t3 - t2, 1),
                             solve_and_proof=round(t4 - t3, 1)),
                peak_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2))
    if out_:
        full["openable"] = dict(given=len(opened), short=short)
        full["posts"] = outdoors.posts_of(sp, res["ctx"].placed, list(by_raw.values()), sc.origin)
    full["fell"] = fell
    full["fullness"] = fullness.read(sp, res["ctx"].placed, rows)
    full["stood_up"] = resting.stood_up([t for t in things if t.get("id") in good])
    if after is not None:       # what stands, for whoever draws or measures it: nothing is read again
        after(sp, {k: v for k, v in refs.items() if k in good},
              {r["id"]: r["box"] for r in rows if r["result"] == PLACED and r.get("box")}, full)
    if out is not None:
        out.mkdir(parents=True, exist_ok=True)
        # strokes only when every required thing is placed and proved: a room is never left half laid
        same: set = set()
        stood = _ops(place, room, owner, rid, {k: v for k, v in refs.items() if k in good}, by_raw, old, same, layout, _filed, lay)
        ops = stood if verdict == "clear" else []
        full.update(ops=str(out / "ops.json") if verdict == "clear" else None,
                    placed=sum(o["op"] == "ref.add" for o in ops), unchanged=len(same))
        if verdict == "clear":
            (out / "ops.json").write_text(json.dumps(ops, indent=1))
        else:                   # what did stand, for a still of a kit in the making alone (rooms --held)
            (out / "ops.json").unlink(missing_ok=True)
            (out / "short.json").write_text(json.dumps(stood, indent=1))
        (out / "solved.json").write_text(json.dumps(full, indent=1))
    return full


def stood_at(things: list, look, tag: str, origin) -> dict:
    """{the last part of its row's id: its shape as it stands} of things of the list that stand already, for what is laid on them now."""
    from tools.places import layout
    refs = {str(i).split(".")[-1]: r for i, r in (look.refs.items() if isinstance(look.refs, dict) else ((r["id"], r) for r in look.refs))}
    bodies, meas, _ = bodies_of(things)
    out = {}
    for t in things:
        i = layout.ref_id(tag, t["id"])
        r, m = refs.get(i), meas.get(t["id"])
        if r is None or m is None or t.get("tip"):
            continue
        a = -float(r["rot"][2])
        c, p = (m["lo"] + m["hi"]) / 2.0 / layout.UNITS, (np.asarray(r["pos"], float) - np.asarray(origin, float)) / layout.UNITS
        out[i] = Posed(bodies[t["id"]], [p[0] + math.cos(a) * c[0] - math.sin(a) * c[1], p[1] + math.sin(a) * c[0] + math.cos(a) * c[1], p[2] + float(m["lo"][2]) / layout.UNITS], math.degrees(a), i)
    return out


def lay_on(res: dict, laid: list, bodies: dict, banned: dict, stood: dict | None = None) -> None:
    """What was laid on a thing, stood where that thing was given its place: its pose in the thing's own frame was
    computed from both real shapes when the room file was read (lay.py), so it holds wherever the thing stands. It is
    left out where the room, or another thing, is in the way there."""
    from .proposal import Thing
    from .result import PLACED, no
    by = {r["id"]: r for r in res["things"]}
    ctx, placer = res["ctx"], res["placer"]
    for t in laid:
        on = by.get(t["on"]) or ({"pose": stood[t["on"]]} if t["on"] in (stood or {}) else None)
        row = dict(id=t["id"], result="OPTIONAL_OMITTED", reasons=[], pose=None, on=t["on"], notes=[])
        by[t["id"]] = row
        res["things"].append(row)
        if on is None or on["pose"] is None:
            row["reasons"] = [no("DATUM_NOT_PLACED", f"{t['on']}, which it lies on, was not placed")]
            continue
        if banned.get(t["id"]):
            row["reasons"] = [no("PROOF", banned[t["id"]][-1][2])]
            continue
        o = on["pose"]
        x, y, z, yaw = t["laid"]
        p = Posed(bodies[t["id"]], o.world([x, y, z]), o.yaw + yaw, t["id"])
        th = placer.things[t["id"]] = Thing(t["id"], t, "on", parent=t["on"], optional=True, body=bodies[t["id"]], takes=list(t.get("takes") or []))
        kin = {k for k, q in ctx.on.items() if q == t["on"] and placer.things[k].raw.get("laid")}
        hold = {k: ctx.placed.pop(k) for k in kin}      # laid together: each was let down onto the others
        why = placer.check(th, p, ctx, on=t["on"], floor=True, allow=placer._allow(th, ctx))
        ctx.placed.update(hold)
        if why is not None:
            row["reasons"] = [why]
            continue
        ctx.placed[t["id"]], ctx.on[t["id"]] = p, t["on"]
        row.update(result=PLACED, pose=p)


def _rows(place: str, room: str, session) -> list:
    """Every row of the room as it stands."""
    refs = scene.look_of(place, room, session).refs
    return [r for r in (refs.values() if isinstance(refs, dict) else refs) if r.get("space", room) == room]


def _standing(place: str, room: str, session, without) -> list:
    """The rows of the room, or of the open ground, that stay when this run's own earlier ones go."""
    gone = {str(i).split(".")[-1] for i in without}
    return [r for r in _rows(place, room, session) if r["id"].split(".")[-1] not in gone]


def go_with(rows: list) -> None:
    """What lay on a thing the run left out goes with it: it did not fall, and nothing of it is told."""
    from .result import PLACED, no
    by = {r["id"]: r for r in rows}
    for r in rows:
        if r["result"] == PLACED and (under := by.get(r.get("on"))) is not None and under["result"] != PLACED:
            r.update(result="OPTIONAL_OMITTED", reasons=[no("PROOF", f"{under['id']}, which it lay on, was left out").to_json()])


def _old(place: str, room: str, session, ids: set, owner: str, replaces=()) -> list:
    """The rows an earlier run of this layout left in the room, and the rows the layout says it replaces. What a hand set there stands, whatever its row says:
    the things are laid round it."""
    from . import household
    gone = set(replaces) | {str(r).split(".")[-1] for r in replaces}
    return [r for r in _rows(place, room, session) if (
        r["id"].split(".")[-1] in ids or r["id"] in gone or r["id"].split(".")[-1] in gone
        or r.get("layout") == owner and not household.by_hand(r["id"]))]


def _ops(place, room, owner, rid, refs, by_raw, old, same, layout, filed, lay) -> list:
    """The strokes that leave the room as proposed: only what changed is written (a thing standing where the last
    run stood it keeps its row untouched)."""
    import math

    from tools.places.light_pairs import light_row, shadowless
    was = {r["id"].split(".")[-1]: r for r in old}      # a jar somebody filled by hand (`given`) stays the jar that opens, where the list has one there too
    for tid, n in refs.items():
        w = was.get(rid[tid])
        if w and (w.get("base") == n["base"] or w["id"] in lay.get("given", ())) and abs(float(w.get("scale") or 1) - n["scale"]) < 0.002 and max(abs(a - b) for a, b in zip(w["pos"], n["pos"])) <= 0.5 \
                and all(abs((a - b + math.pi) % (2 * math.pi) - math.pi) <= 0.002 for a, b in zip(w["rot"], n["rot"])):
            same.add(tid)
    kept = {rid[i] + e for i in same for e in ("", "L")}
    ops = [{"op": "ref.remove", "space": room, "id": r["id"], "call": "fault", "before": filed(r)} for r in old
           if r["id"].split(".")[-1] not in kept]
    for tid, ref in refs.items():
        if tid in same:
            continue
        t = by_raw[tid]
        # _free: its place is found already, from the real triangles; the stroke is written as found
        ops.append({"op": "ref.add", "space": room, "call": "fault", "_free": True, "ref": {
            "id": rid[tid], **ref, "layer": "place", "flags": [], "layout": owner,
            "seat": {"mode": "free", "dz": 0.0}, "why": f"with {tid.split('~')[0].split('.')[0]}" if ("." in tid or "~" in tid) and "space" in lay else t.get("why") or t.get("role") or tid,
            "tier": "AGENT_INVENTED"}})
        lit = light_row(ops[-1]["ref"], rid[tid] + "L", exterior=False)     # what burns gives the light it gives in the game
        if lit:
            if room == "exterior":
                lit["base"] = shadowless(lit["base"])         # Skyrim's lamps that cast shadows are for rooms
            ops.append({"op": "ref.add", "space": room, "call": "fault", "_free": True, "ref": {**lit, "layout": owner,
                        "tier": "AGENT_INVENTED"}})
    return ops


def main(argv: list[str]) -> int:
    proof = "--no-proof" not in argv
    people = "--people" in argv        # the sellers of an outdoor space stood behind their stalls, in the place's people file
    beside = [o for a in argv if a.startswith("--beside=") for f in a[9:].split(",") if f for o in json.loads(Path(f).read_text())]
    argv = [a for a in argv if a not in ("--no-proof", "--people") and not a.startswith("--beside=")]
    place, room, path, out = argv[:4]
    full = place_layout(place, room, json.loads(Path(path).read_text()), Path(out), proof, beside=beside)
    for r in full["things"]:
        if r["result"] != "PLACED":
            print(f"  {r['id']:<22} {r['result']:<17} " + "; ".join(w["text"] for w in r["reasons"])[:500])
    w = full["walking"]
    print(f"walking: {w.get('status')}" + (f" ({w.get('why')})" if w.get("why") else "")
          + (f"; the layout's things cut: {w['own']}" if w.get("own") else ""))
    if people and full["verdict"] == "clear":
        from .outdoors import stand
        print("stood behind their stalls:", ", ".join(stand(place, full.get("posts") or [])) or "nobody moved")
    print(f"{room}: {full['verdict']}; {full['counts']}; proof rounds {full['proof_rounds']}; {full['seconds']}; "
          f"peak {full['peak_gb']} GB")
    return 0 if full["verdict"] == "clear" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
