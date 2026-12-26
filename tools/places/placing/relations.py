"""A layout compiled: each thing with the one relation that places it, what it is placed by, and what must stand
before it can be. The words are the layout's own (fills, hung, over, on, at, walls, from; near, d, users, takes,
optional); nothing is added and nothing is loosened here."""
from __future__ import annotations

from dataclasses import dataclass, field

from .result import Why, bad

KINDS = ("put", "pinned", "fills", "hung", "over", "on_room", "on", "at", "walls", "from")
COMPASS = {"n": (0.0, 1.0), "e": (1.0, 0.0), "s": (0.0, -1.0), "w": (-1.0, 0.0)}


@dataclass
class Thing:
    id: str
    raw: dict
    kind: str
    parent: str | None = None            # the thing or standing piece it stands on or at
    needs: set = field(default_factory=set)     # layout things that must be posed first
    members: list = field(default_factory=list)  # the things placed by it, in the layout's order
    optional: bool = False
    users: list = field(default_factory=list)
    takes: list = field(default_factory=list)
    body: object = None

    def get(self, k, default=None):
        v = self.raw.get(k)
        return default if v is None else v


def kind_of(raw: dict) -> str | None:
    if raw.get("put_at"):     # the room's builder said how it stands and put.py worked it out (furnish.py)
        return "pinned" if raw["put_at"].get("air") else "put"
    if raw.get("stands"):     # it finds its own place (stands.py), and is then a thing of that kind
        return {"free": "from", "hung": "hung", "over": "over", "counter": "on_room"}.get(raw["stands"].get("as"), "walls")
    if raw.get("fills"):
        return "fills"
    if raw.get("hung"):
        return "hung"
    if raw.get("over"):
        return "over"
    if raw.get("on") == "room":
        return "on_room"
    for k in ("on", "at", "walls", "from"):
        if raw.get(k):
            return k
    return None


def compile_layout(raws: list, standing=()) -> tuple[dict, list, dict]:
    """The layout's things by id, its roots in the order they can be solved, and what is wrong with any thing's
    own words ({id: Why}). A root is placed by the room; every other thing by a thing (its parent)."""
    things, wrong = {}, {}
    ids = [r.get("id") for r in raws]
    for r in raws:
        tid = r.get("id")
        if not tid or ids.count(tid) > 1:
            wrong[str(tid)] = bad("BAD_ID", f"the id '{tid}' is missing or used twice")
            continue
        k = kind_of(r)
        if k is None:
            wrong[tid] = bad("NO_RELATION", "it has no relation (fills, hung, over, on, at, walls or from)")
            continue
        users = r.get("users") or []
        users = [users] if isinstance(users, str) else list(users)
        odd = [u for u in users if isinstance(u, str) and u not in ("front", "back", "side", "reach") and u not in COMPASS]
        if odd:
            wrong[tid] = bad("BAD_USER", f"a user at '{odd[0]}': front, back, side, reach, n, e, s, w or a point [x, y]")
            continue
        takes = r.get("takes") or []
        t = Thing(tid, r, k, optional=bool(r.get("optional")), users=users,
                  takes=[takes] if isinstance(takes, str) else list(takes))
        if k == "on":
            t.parent = r["on"]
        elif k in ("put", "pinned"):
            t.parent = r["put_at"].get("on")
        elif k == "at":
            if not isinstance(r["at"], dict) or "of" not in r["at"] or "side" not in r["at"]:
                wrong[tid] = bad("BAD_AT", "`at` needs {of, side}")
                continue
            t.parent = r["at"]["of"]
        things[tid] = t
    for t in things.values():
        r = t.raw
        named = {t.parent, r.get("near"), r.get("facing"), r.get("before"), (r.get("from") or {}).get("of")
                 if isinstance(r.get("from"), dict) else None, (r.get("over") or {}).get("of")
                 if isinstance((r.get("over") or {}).get("of"), str) else None}
        named |= set(((r.get("put_at") or {}).get("with") or ())[:1])       # a seat waits for its table
        named |= set((r.get("stands") or {}).get("like") or {})
        t.needs = {n for n in named if n in things and n != t.id}
        if t.parent is not None and t.parent not in things and t.parent not in standing:
            wrong[t.id] = bad("NO_SUCH_THING", f"'{t.parent}', which it is placed by, is neither a thing of this "
                              "layout nor a piece standing in the room")
    for tid in wrong:
        things.pop(tid, None)
    for t in things.values():   # a thing whose parent's own words are wrong cannot be placed either
        t.needs &= set(things)
    lost = True
    while lost:
        lost = [t.id for t in things.values() if t.parent is not None and t.parent not in things
                and t.parent not in standing]
        for tid in lost:
            wrong[tid] = Why("DATUM_NOT_PLACED", "what it is placed by could not be read", "refused")
            things.pop(tid)
    for t in things.values():
        if t.parent in things:
            things[t.parent].members.append(t.id)
    # roots in an order each one's needs are met by: the layout's own order where nothing says otherwise
    def root_of(tid):
        while things[tid].parent in things:
            tid = things[tid].parent
        return tid
    roots = [t.id for t in things.values() if t.parent not in things]
    group = {r: set() for r in roots}
    for t in things.values():
        group[root_of(t.id)].add(t.id)
    after = {r: {root_of(n) for m in group[r] for n in things[m].needs} - {r} for r in roots}
    order, left = [], list(roots)
    while left:
        ready = [r for r in left if after[r] <= set(order)]
        if not ready:
            for r in left:
                for m in group[r]:
                    wrong[m] = bad("RING", f"{sorted(left)} are placed by each other in a ring")
                    things.pop(m, None)
            break
        order.append(ready[0])
        left.remove(ready[0])
    return things, order, wrong
