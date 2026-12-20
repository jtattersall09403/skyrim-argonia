"""The whole room solved in one go: every group given a place that stands with every other group's.

Groups are taken in an order that puts the least free first (a reserve filled, a spot given from a datum, a
corner, then a run of wall), each after what it is placed by. A group takes its best place that stands with what
is already accepted. When a group finds no place and a thing accepted earlier stood in its way, the search goes
back to that earlier group and tries its next place (the hall bench moves along its wall so the urn has room
beside it); when nothing accepted stood in its way, no other arrangement can help and it is said at once.
The poses a group is accepted with are the poses written: nothing is computed again afterwards.
"""
from __future__ import annotations

import time

from .proposal import Ctx, Placer
from .relations import compile_layout
from .result import INTERNAL_ERROR, PLACED, Why, no, result_of

FREEDOM = {"fills": 0, "from": 1, "on_room": 1, "on": 1, "at": 1, "walls": 2, "hung": 3}
BUDGET = 4000        # proposals one room may weigh before the search says it is not resolved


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
        return (1 if corner else FREEDOM[t.kind], roots.index(r))
    while left:
        ready = sorted((r for r in left if after[r] <= set(out)), key=free)
        out.append(ready[0])
        left.remove(ready[0])
    return out


def solve(space, raws: list, bodies: dict, budget: int = BUDGET) -> dict:
    """Place a layout's things. `bodies` {thing id: Body}. Returns {things: [row], search: {...}}: each row the
    thing's id, its result, its reasons and, where placed, its Posed."""
    t0 = time.time()
    things, roots, wrong = compile_layout(raws, standing={p.id for p in space.scene.pieces}
                                          | {p.short() for p in space.scene.pieces}
                                          | {p.name for p in space.scene.pieces})
    for t in things.values():
        t.body = bodies[t.id]
    roots = order_roots(things, roots)
    placer = Placer(space, things)
    n = len(roots)
    gens, ctxs, got = [None] * n, [Ctx()] + [None] * n, [None] * n
    had, no_jump, jumped = [False] * n, set(), {}
    failed: dict = {}
    spent = jumps = 0
    owner = {}   # thing id -> the index of its root
    for i, r in enumerate(roots):
        stack = [r]
        while stack:
            x = stack.pop()
            owner[x] = i
            stack += things[x].members
    i = 0
    while i < n:
        r = roots[i]
        if gens[i] is None:
            gens[i] = placer.propose(r, ctxs[i])
            had[i] = False
        try:
            nxt = next(gens[i])
            spent += 1
        except StopIteration:
            nxt = None
        except Exception as e:   # said, never passed over: the thing is not placed and the rest go on
            failed[r] = Why("INTERNAL_ERROR", f"{type(e).__name__}: {e}"[:300], "error")
            nxt, gens[i] = None, iter(())
            had[i] = True   # nothing to go back for
            no_jump.add(i)
        if nxt is not None:
            had[i] = True
            ctxs[i + 1], got[i] = nxt
            failed.pop(r, None)
            i += 1
            continue
        if had[i] and r not in failed:
            # it had a place and every other place of it left a later group with none: its first place stands,
            # and the groups that sent the search back here are said as they are
            no_jump |= jumped.pop(i, set())
            gens[i] = placer.propose(r, ctxs[i])
            ctxs[i + 1], got[i] = next(gens[i])
            i += 1
            continue
        back = sorted({owner[b] for b in placer.blockers.get(r, ()) if b in owner and owner[b] < i})
        if back and i not in no_jump and spent < budget:
            j = back[-1]
            jumped.setdefault(j, set()).add(i)
            jumps += 1
            for k in range(j + 1, i + 1):
                gens[k] = None
            i = j
            continue
        if r in placer.partial and r not in failed:
            # the root stands at its first place; the members that cannot stand there are each told why
            ctxs[i + 1], got[i] = placer.partial[r]
            i += 1
            continue
        if r not in failed:
            last = placer.last.get(r)
            words = placer.said(r)
            failed[r] = last if last is not None and len(placer.tried.get(r, {})) <= 1 else \
                no("NO_PLACE", f"no place for it: {words}" if words else "no place for it",
                   by=sorted(placer.blockers.get(r, ())))
        ctxs[i + 1], got[i] = ctxs[i], None
        i += 1
    rows = {}
    for i, r in enumerate(roots):
        if got[i] is None:
            rows[r] = dict(pose=None, whys=[failed[r]])
            placer._drop(things[r], rows)
        else:
            rows.update(got[i])
    for tid, why in wrong.items():
        rows[tid] = dict(pose=None, whys=[why])
    out = []
    final = ctxs[n]
    for raw in raws:
        tid = raw.get("id")
        row = rows.get(tid) or dict(pose=None, whys=[Why("INTERNAL_ERROR", "it was not weighed", "error")])
        t = things.get(tid)
        res = result_of(row["whys"], bool(t and t.optional)) if row["pose"] is None else PLACED
        if row["pose"] is None and res == PLACED:
            res = INTERNAL_ERROR
        out.append(dict(id=tid, result=res, reasons=row["whys"], pose=row["pose"], on=row.get("on"),
                        notes=row.get("notes") or []))
    return dict(things=out, ctx=final, search=dict(proposals=spent, went_back=jumps, unresolved=spent >= budget,
                                                  seconds=round(time.time() - t0, 2), order=roots))
