"""A room file made into a layout: sets, roles and goods become things with relations.

A room file is written the way a person says a room: "the baker's table by the oven, a loaf rack on the north wall,
a store corner by the stair". Each of those is a **set** (sets.json): an anchor and what belongs with it, in roles.
A **palette** (palettes.json) says which held pieces play each role for a culture and a wealth. What lies on a
board, a top or in a basket is said as goods (`lay`) and computed from the real sizes (lay.py). A thing that is no
set is written as any layout thing, in the same list.

    {"palette": "imperial-poor", "household": {"seed": "Pullus Deeh", "trade": "baker"}, "cast": {role: base},
     "things": [
       {"set": "bakers table", "id": "table", "from": {...}, "with": {"tray": false, "loaves": {"n": 9}}},
       {"id": "broom", "role": "broom", "walls": {"s": 0}, "near": "arrival"}]}

A set's part has the layout's own words, where `@` is the set's anchor and `@name` another part of the set, and:
    chance   how often the part is there (its own address in the household's seed says, so a change elsewhere
             never moves it)
    when     {household word: value or [values]}: only in such a household
    lay      goods on it: [{"of": role or [roles], "how": "row" | "strew" | "show" | "stack" | "heap" | "one", "on": "boards" | "top" | "broad"
             | "in" | board number, "zone": [u0, v0, u1, v1], "n", "fill", "layers", "turn", "untidy", "deep"}]
`@wall` in a part's `walls` is the wall its anchor stands against; `ware:Name` is a piece of our own town ware. A side `@free`
is along that wall the way there is room (out of the corner, for an anchor in one), `@other` the other way.
`with` on the set's row in the room file changes a part by its name: false leaves it out, words replace its own.
The room file's own words on a set go to its anchor.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np

from ..ware import key_of
from . import lay
from .body import Body

HERE = Path(__file__).parent
OWN = ("set", "with", "lay", "chance", "when", "part", "tip")


def palettes() -> dict:
    return {**json.loads((HERE / "palettes.json").read_text()), **json.loads((HERE / "palettes_outdoors.json").read_text())}


def sets() -> dict:
    return {**json.loads((HERE / "sets.json").read_text()), **json.loads((HERE / "sets_outdoors.json").read_text())}


def palette(name: str, table: dict | None = None) -> dict:
    """A palette whole: its roles over those of the palettes it takes from."""
    table = palettes() if table is None else table
    if name not in table:
        raise SystemExit(f"layout: no palette '{name}': {', '.join(table)}")
    p = table[name]
    out: dict = {}
    for q in p.get("takes") or []:
        out.update(palette(q, table))
    out.update(p.get("roles") or {})
    return out


class Room:
    def __init__(self, lay_file: dict, room: str, shapes=None, sets_=None, palettes_=None):
        self.file = lay_file
        self.house = dict(lay_file.get("household") or {})
        self.seed = str(self.house.get("seed") or room)
        self.roles = dict(palette(lay_file["palette"], palettes_)) if lay_file.get("palette") else {}
        self.roles.update(lay_file.get("cast") or {})
        self.sets = sets() if sets_ is None else sets_
        self.shapes = {} if shapes is None else shapes     # base (and its tip) -> Body
        self.out: list = []
        self.said: list = []

    def number(self, *parts) -> float:
        return lay.number(self.seed, *parts)

    # ---- roles ----
    def pieces(self, role) -> list:
        """The held pieces of a role, each (base, tip): a role's row is a base, or {"base", "tip"} for a piece laid
        another way than its model stands (a peel leant on a wall, a loaf on its side)."""
        def key(b):     # ware:<Name>, a piece of the town ware by the word its maker gave it
            return key_of(b[5:]) if str(b).startswith("ware:") else b
        rows = []
        for r in role if isinstance(role, list) else [role]:
            got = self.roles.get(r) or ([r] if ":" in str(r) else None)
            if got is None:
                raise SystemExit(f"layout: no piece plays the role '{r}' in this palette: cast it")
            for q in got if isinstance(got, list) else [got]:
                rows.append((key(q["base"]), tuple(q["tip"])) if isinstance(q, dict) and q.get("tip")
                            else (key(q["base"] if isinstance(q, dict) else q), None))
        return rows

    def lying(self, role) -> list:
        """The same as they lie when put down (resting.py): a hammer on its side, a jug on its foot."""
        from .resting import tip
        return [(b, t or tip(b)) for b, t in self.pieces(role)]

    def cast(self, role, *address):
        rows = self.pieces(role)
        return rows[int(self.number(*address, "cast") * len(rows)) % len(rows)]

    def body(self, piece) -> Body:
        if piece not in self.shapes:
            self.shapes[piece] = Body.of(*piece)[1]
        return self.shapes[piece]

    # ---- the list ----
    def expand(self) -> list:
        used: dict = {}
        for t in self.file.get("things") or []:
            t = {"set": t} if isinstance(t, str) else t      # a set by its word alone finds its own place (stands.py)
            if t.get("set"):
                w = t["set"].replace(" ", "")
                used[w] = used.get(w, 0) + 1
                if used[w] > 1 and not t.get("id"):
                    t = dict(t, id=f"{w}{used[w]}")
                roles = self.roles                     # what this one set is cast with: a stall's own seller's stock
                self.roles = {**roles, **(t.get("cast") or {})}
                self._set({k: v for k, v in t.items() if k != "cast"})
                self.roles = roles
            else:
                self._thing(dict(t), t.get("id"), t.get("lay"))
        return self.out

    def _there(self, p: dict, *address) -> bool:
        for k, v in (p.get("when") or {}).items():
            if self.house.get(k) not in (v if isinstance(v, list) else [v]):
                return False
        return self.number(*address, "chance") < float(p.get("chance", 1.0))

    def _set(self, t: dict):
        name, sid = t["set"], t.get("id") or t["set"].replace(" ", "")
        s = self.sets.get(name)
        if s is None:
            raise SystemExit(f"layout: no set '{name}': {', '.join(self.sets)}")
        change = t.get("with") or {}
        odd = set(change) - {p["part"] for p in s.get("parts") or []} - {"@"}
        if odd:
            raise SystemExit(f"layout: {sid}: the set '{name}' has no part {', '.join(sorted(odd))}")
        why = t.get("why") or s.get("about") or name
        anchor = {**s["anchor"], **{k: v for k, v in t.items() if k not in OWN and k != "id"}}
        if any(k in t for k in ("walls", "from", "fills", "at", "on", "hung", "over")):   # the room's relation, whole
            for k in ("walls", "from", "fills", "at", "on", "hung", "over", "stands"):
                if k not in t:
                    anchor.pop(k, None)
        elif s["anchor"].get("stands"):
            st = {**s["anchor"]["stands"], **(t.get("stands") or {})}
            st["like"] = {k.replace(" ", "") if k in self.sets else k: v for k, v in (st.get("like") or {}).items()}
            anchor.update(stands=st, seed=self.seed)
        anchor.setdefault("why", why)
        goods = t.get("lay", s["anchor"].get("lay"))
        there: dict = {}
        self._thing(anchor, sid, goods)
        for p in s.get("parts") or []:
            part = p["part"]
            c = change.get(part)
            if c is False or (c is None and not self._there(p, sid, part)):
                continue
            q = {**p, **(c if isinstance(c, dict) else {})}
            if any(isinstance(v, str) and v.startswith("@") and v not in ("@", "@free", "@other") and v[1:] not in there for v in _words(q)):
                continue     # what it goes with is not there
            pid = f"{sid}.{part}"
            there[part] = pid
            q = _named(q, sid, there)
            side = (q.get("at") or {}).get("side")
            if side in ("@free", "@other") and not anchor.get("stands"):
                side = _side(side, list(anchor.get("walls") or {}))
                if side is None:
                    there.pop(part)
                    continue
                q["at"]["side"] = side
            if "@wall" in (q.get("walls") or {}) and not anchor.get("stands"):    # its back to the wall its anchor is set to, where there is one
                own = next(iter(anchor.get("walls") or {}), None)
                q["walls"] = {own if k == "@wall" else k: v for k, v in q["walls"].items() if own or k != "@wall"}
                if not q["walls"]:
                    q.pop("walls")
            q.setdefault("why", why)
            self._thing(q, pid, q.get("lay"))

    def _thing(self, t: dict, tid: str, goods):
        role = t.get("role")
        if not t.get("base") and role and (role in self.roles or t.get("one_of")):
            base, tip = self.cast(t.get("one_of") or role, tid)
            t["base"] = base
            if tip and not t.get("tip"):
                t["tip"] = list(tip)
        if t.get("put") and not t.get("base"):
            raise SystemExit(f"layout: {tid}: no piece plays the role '{role}' in this palette: cast it")
        out = {k: v for k, v in t.items() if k in ("tip",) or k not in OWN}
        out["id"] = tid
        out.pop("one_of", None)
        if t.get("put"):       # one thing laid on another where the set wants it
            self._put(out, t)
            return
        self.out.append(out)
        self._lay(goods, tid, t.get("why") or role or tid)

    # ---- goods ----
    def _ground(self, tid: str, on):
        """The surface(s) of a thing goods are laid on, each kept as what has been laid so far has left it."""
        t = next((q for q in self.out if q["id"] == tid), None)
        if t is None or not t.get("base"):
            raise SystemExit(f"layout: nothing can be laid on '{tid}': it is no thing of this room file with a piece")
        if not hasattr(self, "_g"):
            self._g = {}
        if tid not in self._g:
            b = self.body((t["base"], tuple(t["tip"]) if t.get("tip") else None))
            if not hasattr(self, "_read"):
                self._read = {}
            if id(b) not in self._read:            # one reading a model: each thing of it is laid on its own copy
                self._read[id(b)] = lay.boards(b)
            self._g[tid] = dict(boards=copy.deepcopy(self._read[id(b)]), vessel=None, body=b)
        g = self._g[tid]
        if on == "in":
            g["vessel"] = g["vessel"] or lay.vessel(g["body"])
            return [g["vessel"]]
        if not g["boards"]:
            self.said.append(f"{tid}: it has no flat top a thing could stand on")
            return []
        if on in (None, "top"):
            return [g["boards"][-1]]
        if on == "boards":
            return g["boards"]
        if on == "broad":         # its broadest: a desk's writing board, not the narrow top of its pigeonholes
            return [max(g["boards"], key=lambda b: float(np.prod(np.subtract(*lay._zone(b, None)[::-1]))))]
        if on == "under":          # its boards below its top
            return g["boards"][:-1]
        n = int(on)
        return [g["boards"][n]] if -len(g["boards"]) <= n < len(g["boards"]) else []

    def _lay(self, goods, tid: str, why: str):
        for n, g in enumerate(goods or []):
            if not self._there(g, tid, "lay", n):
                continue
            of = g["of"]
            grounds = self._ground(tid, g.get("on"))
            for k, ground in enumerate(grounds):
                # on several boards each board holds one kind, as a hand sorts them, unless the goods are mixed
                roles = of if isinstance(of, list) and (len(grounds) == 1 or g.get("mixed")) else \
                    [of[(k + int(self.number(tid, n, "first") * len(of))) % len(of)]] if isinstance(of, list) else [of]
                items = [(p, self.body(p)) for r in roles for p in self.lying(r)]
                tag = [self.seed, tid, n, k]
                how = g.get("how") or "row"
                loose = float(g.get("untidy", 0.35))
                if how == "row":
                    fill = g.get("fill", 0.9)
                    fill = fill if not isinstance(fill, list) else fill[0] + (fill[1] - fill[0]) * lay.number(*tag, "fill")
                    got = lay.row(ground, items, tag, g.get("zone"), fill, float(g.get("turn") or 0), loose,
                                  g.get("deep"), int(g.get("layers") or 1), g.get("most"))
                elif how == "strew":
                    wants = [([(p, self.body(p)) for r in q["of"] for p in self.lying(r)], q["at"], q.get("turn")) for q in g.get("wants") or []]
                    got = lay.strew(ground, items, tag, self._n(g, tag), g.get("cover", 0.45), wants, g.get("most"))
                elif how == "show":
                    got = [q[:2] for q in lay.show(ground, items, [(p, self.body(p)) for p in self.lying(g["vessels"])], tag, g["rate"])]
                elif how == "heap":
                    got = lay.heap(ground, items, tag, self._n(g, tag), g.get("zone"))
                else:
                    lo, hi = lay._zone(ground, None)
                    u, v = g.get("where") or [0.5, 0.5]
                    at = lo + (hi - lo) * [u, v] + (np.array([lay.number(*tag, "x"), lay.number(*tag, "y")]) - 0.5) * 0.05 * loose
                    got = lay.stack(ground, items, tag, at, self._n(g, tag) if how == "stack" else 1, float(g.get("turn") or 0), loose)
                    if how == "one" and not got:        # something of the top's own is there: the free place nearest
                        turn = float(g.get("turn") or 0)
                        got = next(([(p, q)] for p, b in items if (q := lay.nearest(ground, b, at, (turn, turn + 90)))), [])
                if not got:
                    self.said.append(f"{tid}: no room for {of} on {g.get('on') or 'its top'}")
                for i, (piece, p) in enumerate(got):
                    self.out.append(dict(id=f"{tid}~{n}.{k}.{i}", role=str(roles[0]), base=piece[0], on=tid,
                                         laid=[round(v, 4) for v in p], optional=True, why=g.get("why") or why,
                                         **({"tip": list(piece[1])} if piece[1] else {})))

    def _n(self, g: dict, tag) -> int:
        n = g.get("n", 5)
        return int(n) if not isinstance(n, list) else int(round(n[0] + (n[1] - n[0]) * lay.number(*tag, "n")))

    def _put(self, out: dict, t: dict):
        """A part laid on another part of the set (`put`: {on, where, turn}), and what is laid on it in its turn."""
        w = t["put"]
        on = w["on"]
        g = self._ground(on, w.get("board", "top"))
        if not g:
            return
        g = g[0]
        piece = (out["base"], tuple(out["tip"]) if out.get("tip") else None)
        lo, hi = lay._zone(g, None)
        u, v = w.get("where") or [0.5, 0.5]
        tag = [self.seed, out["id"]]
        at = lo + (hi - lo) * [u, v] + (np.array([lay.number(*tag, "x"), lay.number(*tag, "y")]) - 0.5) * 0.04
        turn = float(w.get("turn") or 0) + (lay.number(*tag, "turn") - 0.5) * float(w.get("untidy", 14))
        p = None
        for d in (0.0, 0.04, 0.08, 0.13, 0.19):        # as near as it stands to where it is wanted, clear of what is there
            for a in range(1 if not d else 8):
                q = at + d * np.array([np.cos(a * np.pi / 4), np.sin(a * np.pi / 4)])
                f = lay.form(self.body(piece), turn)
                got = g.drop(f, q)
                if got and got[2] and got[1] >= 0.55 and (g.z is None or w.get("over") or got[0] <= g.z + 0.03):
                    g.put(f, q, got[0])
                    p = [float(q[0]), float(q[1]), got[0] + 0.001, turn]
                    break
            if p:
                break
        if p is None:
            self.said.append(f"{out['id']}: no room for it on {on}")
            return
        out.pop("put", None)
        out.update(on=on, laid=[round(v, 4) for v in p], optional=True)
        self.out.append(out)
        self._lay(t.get("lay"), out["id"], t.get("why") or out["id"])


def _side(side: str, walls: list) -> str | None:
    """Along the anchor's wall: `@free` the way there is room to go on (out of the corner, where it stands in one),
    `@other` the other way (none, in a corner)."""
    if len(walls) > 1:
        return {"n": "s", "s": "n", "e": "w", "w": "e"}[walls[1]] if side == "@free" else None
    return "+x" if side == "@free" else "-x"


def _words(q):
    for v in q.values():
        if isinstance(v, dict):
            yield from _words(v)
        else:
            yield v


def _named(q: dict, sid: str, there: dict) -> dict:
    out = {}
    for k, v in q.items():
        if isinstance(v, dict):
            v = _named(v, sid, there)
        elif isinstance(v, str) and v.startswith("@") and v not in ("@free", "@other"):
            v = there[v[1:]] if len(v) > 1 else sid
        out[k] = v
    return out


def expand(lay_file: dict, room: str, shapes: dict | None = None) -> tuple[list, list, dict]:
    """The room file's things as layout things, what could not be laid, and every shape measured on the way."""
    r = Room(lay_file, room, shapes)
    return r.expand(), r.said, r.shapes
