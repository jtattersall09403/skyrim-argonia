"""The whole room solved in one go: every group given a place that stands with every other group's.

Groups are taken in an order that puts the least free first (a reserve filled, a spot given from a datum, a
corner, then a run of wall), each after what it is placed by. A group takes its best place that stands with what
is already accepted, its members with it: the root's places are gone through until every required member stands
(the hall bench moves along its wall so the urn has room beside it). When a group finds no place and a group
accepted earlier stood in its way, that group is moved through its other places until both stand, and the search
goes on from there. When nothing accepted stood in its way, no other arrangement can help and it is said at once.
The poses a group is accepted with are the poses written: nothing is computed again afterwards.
"""
from __future__ import annotations

import itertools
import time
import traceback

from .proposal import AIR, Ctx, Placer
from .relations import compile_layout
from .result import INTERNAL_ERROR, PLACED, Why, no, result_of

FREEDOM = {"put": 1, "pinned": 1, "fills": 0, "from": 1, "on_room": 1, "on": 1, "at": 1, "walls": 2, "hung": 3, "over": 4}
BUDGET = 4000        # proposals one room may weigh before the search says it is not resolved
SECONDS = 240.0      # and how long it may go on moving accepted groups to make room
TRIES = 6            # the places of a set weighed against each other, where not all of it stands at the first
PAIR = 80            # the places of an accepted group gone through to make room for one that has none


def order_roots(things: dict, roots: list) -> list:
    """The roots, least free first, each after the roots it needs."""
    def root_of(tid):
        while things[tid].parent in things:
            tid = things[tid].parent
        return tid
    group = {r: [t.id for t in things.values() if root_of(t.id) == r] for r in roots}
    after = {r: {root_of(n) for m in group[r] for n in things[m].needs} - {r} for r in roots}
    out, left = [], list(roots)

    def free(r):
        t = things[r]
        corner = t.kind == "walls" and len(t.raw.get("walls") or {}) == 2
        if t.raw.get("stands"):       # what finds its own place comes in the room's own order, the hung things last
            # what must stand first, then what may, and what is only there to fill the room last of all
            return (2.5 + (0.1 if t.optional else 0) + (t.kind in AIR) + (2 if t.raw["stands"].get("fill") else 0), roots.index(r))
        return (1 if corner else FREEDOM[t.kind], roots.index(r))
    while left:
        ready = sorted((r for r in left if after[r] <= set(out)), key=free)
        out.append(ready[0])
        left.remove(ready[0])
    return out


def fullest(placer, root: str, ctx):
    """A set that finds its own place takes the one where most of it stands, a better-liked place counting for a
    little: its first place where all of it does, else the best of a few."""
    got = placer.propose(root, ctx)
    if not placer.things[root].raw.get("stands") or not placer.things[root].members:
        return next(got, None)
    best, value = None, -9.0
    for n, (c, res) in enumerate(itertools.islice(got, TRIES)):
        full = sum(r["pose"] is not None for r in res.values()) / len(res)
        if full - 0.04 * n > value:
            best, value = (c, res), full - 0.04 * n
        if full == 1:
            break
    return best


def solve(space, raws: list, bodies: dict, budget: int = BUDGET, banned: dict | None = None, use=None, again: dict | None = None) -> dict:
    """Place a layout's things. `bodies` {thing id: Body}. Returns {things: [row], search: {...}}: each row the
    thing's id, its result, its reasons and, where placed, its Posed. `again` is the last answer to the same layout:
    all that came before the first thing with a place newly refused stands as it was."""
    t0 = time.time()
    things, roots, wrong = compile_layout(raws, standing={p.id for p in space.scene.pieces}
                                          | {p.short() for p in space.scene.pieces}
                                          | {p.name for p in space.scene.pieces})
    for t in things.values():
        t.body = bodies[t.id]
    roots = order_roots(things, roots)
    placer = Placer(space, things)
    placer.banned = banned or {}
    placer.use = use
    def root_of(tid):
        while things[tid].parent in things:
            tid = things[tid].parent
        return tid
    needs = {r: set() for r in roots}
    for t in things.values():
        needs[root_of(t.id)] |= {root_of(x) for x in t.needs} - {root_of(t.id)}
    order = list(roots)
    ctxs, got, failed = [Ctx()], {}, {}
    paired: set = set()
    spent = jumps = 0
    i = 0
    if again:
        order = list(again["kept"]["order"])
        i = min((order.index(root_of(b)) for b in again["kept"]["refused"] if b in things), default=len(order))
        ctxs = again["kept"]["ctxs"][:i + 1]
        got = {r: again["kept"]["got"][r] for r in order[:i] if r in again["kept"]["got"]}
        failed = {r: again["kept"]["failed"][r] for r in order[:i] if r in again["kept"]["failed"]}
    while i < len(order):
        r = order[i]
        del ctxs[i + 1:]
        try:
            nxt = fullest(placer, r, ctxs[i])
            spent += 1
        except Exception as e:   # said, never passed over: the thing is not placed and the rest go on
            at = traceback.extract_tb(e.__traceback__)[-1]
            failed[r] = Why("INTERNAL_ERROR", f"{type(e).__name__}: {e} ({at.filename.rsplit('/', 1)[-1]}:{at.lineno})"[:300], "error")
            got.pop(r, None)
            ctxs.append(ctxs[i])
            i += 1
            continue
        failed.pop(r, None)
        if nxt is not None:
            ctxs.append(nxt[0])
            got[r] = nxt[1]
            i += 1
            continue
        # no place, and groups accepted before it stood in its way: the nearest of them is moved through its
        # other places until this one has a place too, and the two are accepted together (once for each pair)
        # (never for what the room can do without: nothing that stands is moved for it)
        back = [] if things[r].optional else sorted({order.index(root_of(b)) for b in placer.blockers.get(r, ()) if b in things}
                      - set(range(i, len(order))), reverse=True)
        found = False
        for j in back:
            pair = (r, order[j])
            if pair in paired or needs[r] & set(order[j + 1:i]) or spent >= budget or time.time() - t0 > SECONDS:
                continue
            paired.add(pair)
            for cj, resj in itertools.islice(placer.propose(order[j], ctxs[j]), 1, PAIR):
                spent += 1
                both = next(placer.propose(r, cj), None)
                if both is not None:
                    got[order[j]], got[r] = resj, both[1]
                    order.insert(j + 1, order.pop(i))
                    del ctxs[j + 1:]
                    ctxs += [cj, both[0]]
                    jumps += 1
                    i = j + 2
                    found = True
                    break
            if found:
                break
        if found:
            continue
        if back:   # said as it stands with every group at its accepted place
            next(placer.propose(r, ctxs[i]), None)
        if r in placer.partial:
            # the root stands at its first place; the members that cannot stand there are each told why
            c, res = placer.partial[r]
            ctxs.append(c)
            got[r] = res
            i += 1
            continue
        last = placer.last.get(r)
        words = placer.said(r)
        failed[r] = last if last is not None and (last.code in ("FACE_TOO_SHORT", "FLOOR_TOO_SHALLOW")
                                                  or len(placer.tried.get(r, {})) <= 1) \
            else no("NO_PLACE", f"no place for it: {words}" if words else "no place for it",
                    by=sorted(placer.blockers.get(r, ())))
        got.pop(r, None)
        ctxs.append(ctxs[i])
        i += 1
    rows = {}
    for r in order:
        if r in failed:
            rows[r] = dict(pose=None, whys=[failed[r]])
            placer._drop(things[r], rows)
        else:
            rows.update(got[r])
    for tid, why in wrong.items():
        rows[tid] = dict(pose=None, whys=[why])
    out = []
    final = ctxs[-1].copy()     # what is laid on the things is written on this one alone
    walls = placer.capacity(final.placed)
    for w in walls:   # a wall given more than its length: said on each thing of it that has no place
        if w["over"] > 0 and len(w["things"]) > 1:
            said = ", ".join(f"{x['id']} {x['along']:.2f}" for x in w["things"])
            for x in w["things"]:
                row = rows.get(x["id"])
                if row is not None and row["pose"] is None and row["whys"] and row["whys"][0].kind == "refused":
                    row["whys"].insert(0, no("WALL_OVERFULL", f"the wall {w['wall']} is {w['length']:.2f} m and the "
                                             f"layout sets {w['total']:.2f} m of things along it ({said})", **w))
    for raw in raws:
        tid = raw.get("id")
        row = rows.get(tid) or dict(pose=None, whys=[Why("INTERNAL_ERROR", "it was not weighed", "error")])
        t = things.get(tid)
        res = result_of(row["whys"], bool(t and t.optional)) if row["pose"] is None else PLACED
        if row["pose"] is None and res == PLACED:
            res = INTERNAL_ERROR
        out.append(dict(id=tid, result=res, reasons=row["whys"], pose=row["pose"], on=row.get("on"),
                        notes=row.get("notes") or []))
    return dict(things=out, ctx=final, kept=dict(order=order, ctxs=ctxs, got=got, failed=failed, refused=[]), placer=placer, walls=walls, compiled=things, search=dict(proposals=spent, went_back=jumps, unresolved=spent >= budget or time.time() - t0 > SECONDS,
                                                  seconds=round(time.time() - t0, 2), order=order))
