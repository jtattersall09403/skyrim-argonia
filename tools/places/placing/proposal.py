"""A thing put by its relation, and a whole group proposed at once.

For each kind of relation the pose is computed from the room's survey and the real shapes (never tried and
tested blind): a wall thing has a list of places along its face in the order the layout prefers them; every
other thing has the one place its relation gives. A group (a root and everything placed on it and at it) is
proposed whole: every required member must stand for the proposal to stand, and the poses a proposal is accepted
with are the poses that are written.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field, replace

import numpy as np
from scipy.spatial import cKDTree

from . import clash
from .body import SIDES, Posed
from .relations import COMPASS, Thing
from .result import Why, no, un
from .space import RADIUS, UNDER, Kept, Space, person

STEP = 0.05          # how far apart the places along a wall face are tried
FAR, NEAREST = 9.0, 10   # a side of the room, or `wall`: its faces within this of the datum, at most this many
PITCH = (0.2, 0.4, 0.7, 1.0)      # how far a stall may stand off the middle of a pitch in the open
CORDS = tuple(range(25, 401, 25))      # the lengths a cord is made in (ware/pieces.py), in centimetres
NEAR = 1.7               # how far from its set a part may stand when its own side there is taken
STRIDE = 0.12            # and then a longer one, to 0.84 m, while the same wall is behind it
SLIDE = 0.03         # a step along its wall for what the drawn shape does not quite let stand where it was put
AIR = ("hung", "over", "pinned")   # nothing under it holds it
AIRY = 0.12          # the least air between two hanging things
STOOP = 0.8          # and between a hanging thing and the top of what a person works at
BESIDE = 0.3         # how far from its neighbour a thing set `at` it may end up


@dataclass
class Ctx:
    """What stands so far in one line of the search."""
    placed: dict = field(default_factory=dict)     # id -> Posed
    on: dict = field(default_factory=dict)         # id -> the id it rests on (None: the floor)
    wall: dict = field(default_factory=dict)       # id -> the wall face it stands against
    users: list = field(default_factory=list)      # Kept boxes where the placed things' users stand
    filled: set = field(default_factory=set)       # reserves taken, by their own key

    def copy(self) -> "Ctx":
        return Ctx(dict(self.placed), dict(self.on), dict(self.wall), list(self.users), set(self.filled))


def yaw_to(d, front: str = "-y") -> float:
    """The turn that points a thing's own `front` side along the plan direction d."""
    f = SIDES[front]
    return math.degrees(math.atan2(d[1], d[0]) - math.atan2(f[1], f[0])) % 360


def reach(p: Posed, d) -> float:
    """How far the thing reaches from its own origin along a plan direction."""
    q = p.tris().reshape(-1, 3)[:, :2] - p.at[:2]
    return float((q @ np.asarray(d, float)).max())


def with_it(r: dict, table) -> dict:
    """A seat's places where its table now stands: moved and turned as the table was from where its builder had it, never left behind."""
    x, y, _z, yaw = r["with"][1]
    turn = math.radians(table.yaw - yaw)
    c, s = math.cos(turn), math.sin(turn)

    def go(q):
        dx, dy = q[0] - x, q[1] - y
        return [float(table.at[0]) + dx * c - dy * s, float(table.at[1]) + dx * s + dy * c, q[2], q[3] + math.degrees(turn)]
    along = r.get("along")
    return dict(r, pose=go(r["pose"]), **{"or": [go(q) for q in r.get("or") or ()]}, along=along and [along[0] * c - along[1] * s, along[0] * s + along[1] * c])


class Placer:
    def __init__(self, space: Space, things: dict):
        self.space, self.things = space, things
        self._shared: dict = {}     # the reserves a thing stands for -> what it may share space with
        self.tried: dict = {}   # thing id -> {reason words: how many places}, for what a refusal says
        self.blockers: dict = {}   # thing id -> ids of placed things that stood in its way
        self.last: dict = {}       # thing id -> the Why its own words could not be met by
        self.banned: dict = {}     # thing id -> [(place, how near, the proof's words)]: places the proof refused
        self.use = None            # the room's judge asked of one thing where it is proposed (run.Use), or None
        self.partial: dict = {}    # root id -> (context, rows) with the root at its first place and the members
        #                            that can stand there, when no place lets every required member stand

    # ------------------------------------------------------------------ helpers
    def _why(self, t: Thing, words: str, by: str | None = None):
        d = self.tried.setdefault(t.id, {})
        d[words] = d.get(words, 0) + 1
        if by:
            self.blockers.setdefault(t.id, set()).add(by)

    def _datum(self, name, ctx: Ctx):
        p = self.space.datum(name, ctx.placed)
        if p is None and name in self.things:
            raise Unplaced(no("DATUM_NOT_PLACED", f"{name}, which it is placed by, was not placed"))
        if p is None:
            raise Unplaced(Why("NO_DATUM", f"no datum '{name}' here: {', '.join(self.space.datums())}, a wall face "
                               "(w1 ...), a piece standing in the room or a thing placed before this one", "input"))
        return p

    def _parent(self, name: str, ctx: Ctx) -> Posed:
        if name in ctx.placed:
            return ctx.placed[name]
        st = self.space.scene.piece(name)
        if st is not None:
            return self.space.standing[st.id]
        raise Unplaced(no("DATUM_NOT_PLACED", f"{name}, which it is placed by, was not placed"))

    def _faces(self, name: str, near, z=None) -> list:
        """The wall faces a name gives, nearest the datum first: one face by its label, its id or the layout's own
        name for it; for a side of the room (n, e, s, w) the faces of the wall on that side of the datum; for
        `wall` the faces nearest the datum whichever way they look."""
        sv = self.space.survey
        f = self.space.alias.get(name) or next((f for f in sv.faces if name in (f.label, f.id)), None)
        if f is not None:
            return [f]
        if name != "wall" and name not in COMPASS:
            raise Unplaced(Why("NO_FACE", f"no wall face '{name}': a face of the plan (w1 ...), n, e, s, w or `wall`",
                               "input"))
        p = np.asarray(near[:2], float)
        zz = near[2] if z is None else z
        faces = [f for f in sv.faces if abs(f.floor - zz) <= 0.6 and not f.low] or [f for f in sv.faces if not f.low]

        def dist(f):
            u = min(max(float((p - np.asarray(f.a)) @ np.asarray(f.tan)), 0.0), f.length)
            return float(np.linalg.norm(np.asarray(f.a) + np.asarray(f.tan) * u - p))
        if name in COMPASS:
            d = np.asarray(COMPASS[name])
            faces = [f for f in faces if -(np.asarray(f.into) @ d) > 0.8 and (np.asarray(f.mid[:2]) - p) @ d > -0.15]
        return sorted((f for f in faces if dist(f) <= FAR), key=dist)[:NEAREST]

    def _face(self, name: str, near, z=None):
        got = self._faces(name, near, z)
        return got[0] if got else None

    def _posed(self, t: Thing, at, yaw) -> Posed:
        return Posed(t.body, at, yaw, t.id)

    def _yaw(self, t: Thing, ctx: Ctx, at, default):
        """The thing's turn: what the layout gives (yaw, a thing or side it faces), else the relation's own."""
        r = t.raw
        if r.get("yaw") is not None:
            return float(r["yaw"])
        face = r.get("facing")
        front = r.get("front") or "-y"
        if face in COMPASS:
            return yaw_to(COMPASS[face], front)
        if face in ctx.placed:
            o = ctx.placed[face].at
            return yaw_to((o[0] - at[0], o[1] - at[1]), front)
        return default

    def _allow(self, t: Thing, ctx: Ctx, parent_id=None) -> set:
        """The kept boxes a thing may share space with: its own users', the reserve it stands for and what the
        kit drew over that reserve. What lies on a thing, and on what lies on it, shares what the thing under it does."""
        ok, roles, under, seen = set(), [], t, set()
        while under is not None and under.id not in seen:
            seen.add(under.id)
            roles += [r for r in ([under.raw["fills"]] if under.raw.get("fills") else []) + list(under.takes) if r not in roles]
            under = self.things.get(str(ctx.on.get(under.id) or under.raw.get("on")))
        got = self._shared.get(key := tuple(roles))
        if got is None:
            got = self._shared[key] = self._shares(roles)
        return ok | got

    def _shares(self, roles: list) -> set:
        """What a thing that stands for these reserves may share space with: they and the room are the same all through a run."""
        ok = set()
        if roles:   # a check point by a reserve: whether a person still stands there is the walk's test to make
            ok |= {k.id for k in self.space.kept if k.id.startswith("kit: check ")}
        for role in roles:
            for q in self.space.reserves:
                if q["role"] in (role, role + "Access", role + " access"):
                    ok.add(q["kept"].id)
            base = next((q for q in self.space.reserves if q["role"] == role), None)
            if base is not None:   # the people's boxes the kit itself drew over the reserve
                kb = base["kept"]
                g = np.array([[a, b, c] for a in np.linspace(-1, 1, 7) for b in np.linspace(-1, 1, 7) for c in (-1, 0, 1)])
                a = math.radians(kb.yaw)
                R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
                P = kb.centre + (g * kb.half) @ R.T
                for o in self.space.kept:
                    if o is not kb and o.kind in ("person", "access"):
                        ao = math.radians(o.yaw)
                        Ro = np.array([[math.cos(ao), -math.sin(ao), 0], [math.sin(ao), math.cos(ao), 0], [0, 0, 1]])
                        if (np.abs((P - o.centre) @ Ro) <= o.half).all(1).any():
                            ok.add(o.id)
        return ok

    # ------------------------------------------------------------------ the tests a pose is put to
    def check(self, t: Thing, p: Posed, ctx: Ctx, on: str | None = None, floor=True, against=(), allow=()):
        """What stops the thing standing here, or None: the room's fabric, a piece standing in the room, a thing
        placed before it, a box kept clear."""
        if t.raw.get("built"):       # it stands there already: the city's kit built it
            return None
        sp = self.space
        lo, hi = p.box()
        for at, near, words in self.banned.get(t.id, ()):
            if float(np.linalg.norm(p.at - at)) <= near:
                return no("PROOF", words)
        for oid, o in ctx.placed.items():
            if oid == t.id:
                continue
            olo, ohi = o.box()
            if (olo[:2] > hi[:2] + 0.02).any() or (ohi[:2] < lo[:2] - 0.02).any():
                continue
            rest = on == oid or ctx.on.get(oid) == t.id or (t.kind == "over" and (t.raw.get("over") or {}).get("rail") and t.parent == oid)
            either = p.body.soft or o.body.soft
            kin = rest or t.parent == oid or self.things[oid].parent == t.id
            got = clash.meets(p, o, resting=rest, soft=either)
            put = t.raw.get("put_at") or {}
            if got and put.get("fire") and put.get("air") and put.get("on") == oid:
                continue   # a pot's handle is on the hook of the frame made for it: they touch there
            if got and got[0] == "inside" and kin:
                continue   # under its table's top, in its basket: where its own relation puts it
            if got:
                return no("MEETS", f"it meets {oid}", by=oid, how=got[0])
            if not kin and not p.body.flat and not o.body.flat and on is None and t.kind not in AIR \
                    and ctx.on.get(oid) is None and self.things[oid].kind not in AIR and abs(olo[2] - lo[2]) < 0.15 \
                    and not ((olo[:2] > hi[:2]).any() or (ohi[:2] < lo[:2]).any()) and clash.shadow(p, o) > (clash.SUNK if either else UNDER) and clash.overhead(p, o) < clash.HEADROOM:
                return no("MEETS", f"it would stand under or over {oid}, in its leg room", by=oid, how="under")
        allow = set(allow) | {k.id for k in ctx.users if k.of == t.id} \
            | {q["kept"].id for q in sp.reserves if q.get("open") and q["id"] in ctx.filled}      # a pitch taken is no longer kept
        if (t.raw.get("put_at") or {}).get("fire"):
            allow |= {q.id for q in sp.kept if q.kind == "flame"}
        k = sp.kept_hit(p, allow)
        if k is None:
            for u in ctx.users:
                if u.id not in allow and u.near(lo, hi) and u.holds(p.tris()):
                    k = u
                    break
        if k is not None:
            words = getattr(k, "words", None) or {"person": "where a person stands", "way": "on a way its people walk", "door": "in a doorway", "flame": "in the fire",
                     "reserve": "in a place the kit reserved (`fills` or `takes` it)", "access": "where a person "
                     "stands to use a reserve", "user": f"where {k.of}'s user stands"}[k.kind]
            return no("KEPT_FREE", f"it stands {words}: {k.id}", by=k.of or k.id)
        if p.body.furniture and not (t.raw.get("put_at") or {}).get("fire") and (w := sp.in_way(p)):
            return no("IN_A_WAY", f"it stands in {w}")
        if (m := sp.meets_standing(p, floor=on is None and t.kind not in AIR)):
            return no("TAKEN", f"{m[0]} stands there" if m[1] != "under" else
                      f"it would stand under or over {m[0]}, in its leg room", by=m[0], how=m[1])
        if (c := sp.cuts(p, floor, against, bool((t.raw.get("put_at") or {}).get("built")), bool(t.raw.get("put_at")))):
            return no("CUTS_ROOM", c)
        return None

    def user_spots(self, t: Thing, p: Posed, ctx: Ctx):
        """Where the thing's users stand, each a box kept clear; a Why where one has no room to stand."""
        out = []
        for n, name in enumerate(t.users):
            spots = self._user_spot(t, p, name)
            good, by = None, []
            for q in spots:
                k = person(f"{t.id} user {n + 1}", q, "user", t.id)
                what = self._box_taken(k, ctx, skip=t.id)
                if what is None:
                    good = k
                    break
                by.append(what)
            if good is None and t.raw.get("built"):       # its builder left its keeper what room there is
                continue
            if good is None:
                return no("NO_ROOM_TO_USE", f"no room for a person to stand at its {name}: " + " and ".join(
                    dict.fromkeys(by)) + (" stand there" if len(set(by)) > 1 else " stands there"),
                    by=next((b for b in by if b in self.things), None))
            out.append(good)
        return out

    def _user_spot(self, t: Thing, p: Posed, name) -> list:
        """The spots a user at that side may stand, best first. A seat is entered from its left or its right,
        level with it or from a step behind (its neighbour's edge is at its front)."""
        if isinstance(name, (list, tuple)):
            return [[float(name[0]), float(name[1]), p.at[2]]]
        front = t.raw.get("front") or "-y"
        back = (0.0, 0.0)
        steps = (0.0,)
        if name == "side":
            fr = SIDES[front]
            sides = [k for k, v in SIDES.items() if abs(v[0] * fr[0] + v[1] * fr[1]) < 0.5]
            dirs = [p.side(k) for k in sides]
            f = p.side(front)
            back, steps = (-f[0], -f[1]), (0.0, 0.2, 0.4)
        elif name == "reach":      # a chest or a shelf is opened from before it, not from its very middle
            f = p.side(front)
            dirs, back, steps = [f], (-f[1], f[0]), (0.0, 0.12, -0.12, 0.24, -0.24)
        elif name in ("front", "back"):
            f = p.side(front)
            dirs = [f if name == "front" else (-f[0], -f[1])]
        else:
            dirs = [COMPASS[name]]
        lo, hi = p.box()
        c = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
        out = []
        for s in steps:
            for f in dirs:
                half = (hi[0] - lo[0]) / 2 if abs(f[0]) > abs(f[1]) else (hi[1] - lo[1]) / 2
                r = half + RADIUS + 0.06
                out.append([c[0] + f[0] * r + back[0] * s, c[1] + f[1] * r + back[1] * s, float(p.at[2])])
        return out

    def _box_taken(self, k: Kept, ctx: Ctx, skip=None) -> str | None:
        """What stands in a person's standing room (the room itself over the floor, a standing piece, a placed
        thing), or None when it is clear."""
        sp = self.space
        lo, hi = k.centre - k.half, k.centre + k.half
        up = np.array([0.0, 0.0, 0.03])
        if sp.fills(k.centre + up, k.half - up - 1e-4):
            return "the room itself"
        for sid, st in sp.standing.items():
            slo, shi = st.box()
            if not ((slo > hi).any() or (shi < lo).any()) and k.holds(st.tris()):
                return f"{sid.split('.')[-1]} ({st.body.name})"
        for oid, o in ctx.placed.items():
            olo, ohi = o.box()
            if oid != skip and not o.body.flat and not ((olo > hi).any() or (ohi < lo).any()) and k.holds(o.tris()):
                return oid
        return None

    # ------------------------------------------------------------------ each relation's places
    def places(self, t: Thing, ctx: Ctx):
        """The places the thing's relation gives, best first: (Posed, what it rests on, notes, allow). A thing
        with one place gives one. Raises Unplaced when its own words cannot be met."""
        if t.raw.get("stands"):
            from . import stands
            yield from stands.places(self, t, ctx)
            return
        yield from getattr(self, "_" + t.kind)(t, ctx)

    def _rest(self, t: Thing, p: Posed, z: float, on: Posed | None = None, **kw) -> Posed:
        zz, why = self.space.rest(p, z, on, **kw)
        if zz is None:
            if t.kind == "from":
                why = f"no floor to rest on at ({p.at[0]:.2f}, {p.at[1]:.2f}), where its `from` puts it: {why}"
            raise Unplaced(un("NO_SUPPORT", why))
        return p.moved((p.at[0], p.at[1], zz))

    def _from(self, t: Thing, ctx: Ctx):
        r = t.raw["from"]
        d = self._datum(r["of"], ctx)
        dx, dy = r.get("d") or [0, 0]
        at = [d[0] + dx, d[1] + dy, d[2]]
        p = self._posed(t, at, self._yaw(t, ctx, at, 0.0))
        yield self._rest(t, p, d[2], down=4.0), None, [], self._allow(t, ctx)

    def _put(self, t: Thing, ctx: Ctx):
        """The one place its builder's relation gives, worked out on the drawn triangles (furnish.py), let down till
        its feet touch; then a hand's breadth along the wall or side it stands at, where the real shape wants it."""
        r = t.raw["put_at"]
        o = self._parent(r["on"], ctx) if r.get("on") else None
        why, none = None, True
        if r.get("with") and r["with"][0] in ctx.placed:
            r = with_it(r, ctx.placed[r["with"][0]])
        slides = (0.0, *(k * SLIDE for k in (1, -1, 2, -2, 3, -3))) if r.get("along") else (0.0,)
        tries = [(q, s) for q in (r["pose"], *(r.get("or") or ())) for s in slides]      # `or`: the other spots that would do as well
        if r.get("along") and not o:      # none of those: the nearest clear place along the same wall
            tries += [(r["pose"], s) for k in range(1, 8) for s in (k * STRIDE, -k * STRIDE)]
        for n, ((x, y, z, yaw), s) in enumerate(tries):
            dx, dy = (v * s for v in r.get("along") or (0, 0))
            p = self._posed(t, [x + dx, y + dy, z], yaw)
            if abs(s) >= STRIDE and not self._same_wall(p, r["along"], s):
                continue
            if not r.get("air"):
                zz, why = self.space.rest(p, z, o, 0.12, 0.3)
                if zz is None:
                    continue
                p = p.moved((x + dx, y + dy, zz))
            none = False
            notes = [("moved", round(math.hypot(x + dx - r["pose"][0], y + dy - r["pose"][1]), 2))] if n else []
            if r.get("cord"):
                cm, q = r["cord"]
                notes.append(("cord", (cm, [q[0] + dx, q[1] + dy, q[2]])))
            yield p, r.get("on"), notes, self._allow(t, ctx)
        if self.space.fall and not o and not r.get("air"):      # open ground is not his level floor: the nearest that bears it
            x, y, z, yaw = r["pose"]
            for off, a in ((q, a) for q in (0.3, 0.6, 0.9, 1.2) for a in range(0, 360, 45)):
                at = [x + off * math.cos(math.radians(a)), y + off * math.sin(math.radians(a)), z]
                p = self._posed(t, at, yaw)
                zz, _why = self.space.rest(p, z)          # a bank rises or falls further than a floor does
                if zz is not None:
                    none = False
                    yield p.moved((at[0], at[1], zz)), None, [("moved", off)], self._allow(t, ctx)
        if none:
            raise Unplaced(un("NO_SUPPORT", f"where it was put, {why}"))

    def _same_wall(self, p: Posed, along, s: float) -> bool:
        """Whether the wall a thing was put against still stands behind the whole of it, moved `s` along that wall."""
        a = np.array([*along, 0.0])
        lo, hi = p.box()
        mid, half = (lo + hi) / 2, float(np.abs((hi - lo) @ np.abs(a))) / 2 - 0.05
        q = np.array([mid - a * s, mid - a * half, mid, mid + a * half])
        d = [self.space.fab_rays.cast(q, back * np.array([a[1], -a[0], 0.0]))[0] for back in (1.0, -1.0)]
        d = min(d, key=lambda v: float(v[0]))
        return bool((np.abs(d[1:] - d[0]) < 0.05).all())

    _pinned = _put

    def _fills(self, t: Thing, ctx: Ctx):
        role = t.raw["fills"]
        rows = [q for q in self.space.reserves if q["role"] == role]
        if not rows:
            raise Unplaced(Why("NO_RESERVE", f"it fills '{role}', and the kit reserved no such role here "
                               f"({sorted(q['role'] for q in self.space.reserves)})", "input"))
        if rows[0]["kind"] != "object":
            raise Unplaced(Why("RESERVE_FOR_A_PERSON", f"'{role}' is where a person stands, never a place for a "
                               "thing", "input"))
        q = next((q for q in rows if q["id"] not in ctx.filled), None)
        if q is None:
            raise Unplaced(no("RESERVE_TAKEN", f"the reserve '{role}' is filled already: one thing fills a reserve"))
        if t.raw.get("built"):
            yield self._posed(t, q["position"][:3], math.degrees(q["position"][3])), None, [("slot", q["id"])], self._allow(t, ctx)
            return
        w, d, _h = t.body.size
        ew, ed = q["extent"][:2]
        if not q.get("open") and (min(w, d) > min(ew, ed) + 0.12 or max(w, d) > max(ew, ed) + 0.2):
            raise Unplaced(no("RESERVE_TOO_SMALL", f"it is {max(w, d):.2f} x {min(w, d):.2f} m and the reserve "
                              f"{max(ew, ed):.2f} x {min(ew, ed):.2f} m: a piece that size, or this one on a wall "
                              f"face near it with `takes: {role}`", thing=[w, d], reserve=[ew, ed]))
        quarter = 90.0 if (w > d) != (ew > ed) else 0.0
        yaw = math.degrees(q["position"][3]) + quarter + float(t.raw.get("turn") or 0.0)
        p = self._posed(t, q["position"][:3], yaw)
        p = self._rest(t, p, q["position"][2])
        yield p, None, [("slot", q["id"])], self._allow(t, ctx)
        for off in PITCH if q.get("open") else ():      # a pitch in the open is a spot, not a slot: as near it as the
            for a in range(0, 360, 45):                 # real ground about it takes this piece
                at = [p.at[0] + off * math.cos(math.radians(a)), p.at[1] + off * math.sin(math.radians(a)), q["position"][2]]
                try:
                    yield self._rest(t, self._posed(t, at, yaw), at[2]), None, [("slot", q["id"])], self._allow(t, ctx)
                except Unplaced as e:
                    self._why(t, e.why.text)

    def _on_room(self, t: Thing, ctx: Ctx):
        r = t.raw
        d = self._datum(r.get("near") or "centre", ctx)
        dx, dy = r.get("d") or [0, 0]
        at = [d[0] + dx, d[1] + dy, d[2]]
        yaw = self._yaw(t, ctx, at, float(r.get("turn") or 0.0))
        p = self._posed(t, at, yaw)
        h = float(r.get("height") or 1.0)
        zz, why = self.space.rest(p, d[2] + h, up=0.05, down=h - 0.1)
        if zz is None:
            raise Unplaced(no("NO_TOP", f"the room has no top under this whole spot below {h:.2f} m ({why})"
                              .replace("the floor", "the top")))
        yield p.moved((at[0], at[1], zz)), None, [], self._allow(t, ctx)

    def _on(self, t: Thing, ctx: Ctx):
        r = t.raw
        o = self._parent(r["on"], ctx)
        lo, hi = o.box()
        b = o.body
        yaw = None
        if r.get("before"):   # at the top's edge before a seat: a place laid for its sitter, in the top's own frame
            seat = self._parent(r["before"], ctx)
            bl = o.local(seat.at)[:2]
            cl = (b.lo[:2] + b.hi[:2]) / 2
            out = np.array([max(b.lo[0] - bl[0], bl[0] - b.hi[0], 0.0), max(b.lo[1] - bl[1], bl[1] - b.hi[1], 0.0)])
            ax = int(out[1] > out[0]) if out.any() else int(abs(bl[1] - cl[1]) > abs(bl[0] - cl[0]))
            w, d, _ = t.body.size
            own = (w, d)
            quarter = r.get("yaw") is None and own[ax] > own[1 - ax]   # its long side along that edge
            yaw = o.yaw + (90.0 if quarter else 0.0)
            e = (own[1], own[0]) if quarter else own
            half = (b.hi[ax] - b.lo[ax]) / 2 - e[ax] / 2 - float(r.get("inset") or 0.12)
            c = cl.copy()
            c[ax] += math.copysign(half, bl[ax] - cl[ax])
            c[1 - ax] = min(max(bl[1 - ax], b.lo[1 - ax] + 0.2), b.hi[1 - ax] - 0.2) + float(r.get("along") or 0.0)
            x, y = o.world([c[0], c[1], 0.0])[:2]
        elif r.get("where_own"):   # across the supporter's own top, as a maker laid it
            u, v = r["where_own"]
            x, y = o.world([b.lo[0] + u * (b.hi[0] - b.lo[0]), b.lo[1] + v * (b.hi[1] - b.lo[1]), 0.0])[:2]
        else:
            u, v = r.get("where") or [0.5, 0.5]
            x, y = float(lo[0] + u * (hi[0] - lo[0])), float(lo[1] + v * (hi[1] - lo[1]))
        if r.get("turn_own") is not None:
            yaw = o.yaw + float(r["turn_own"])
        yaw = self._yaw(t, ctx, (x, y), 0.0 if yaw is None else yaw)
        p = self._posed(t, (x, y, hi[2]), yaw)
        if r.get("up") is not None:      # the board the maker laid it on
            z, up, down = float(o.at[2]) + float(r["up"]), 0.12, 0.3
        elif r.get("z") is not None:     # the face of it nearest this height
            z, up, down = float(r["z"]), 0.3, 0.3
        else:                            # the highest face of it under each point: its top, a basket's floor
            z, up, down = float(hi[2]), 0.05, float(hi[2] - lo[2]) + 0.05
        zz, why = self.space.rest(p, z, o, up, down)
        if zz is None:
            raise Unplaced(un("NO_SUPPORT" if "nothing" in why else "PART_SUPPORT", f"on {r['on']}, {why}",
                              local=True))
        yield p.moved((x, y, zz)), r["on"], [], self._allow(t, ctx)

    def _at(self, t: Thing, ctx: Ctx):
        r, at = t.raw, t.raw["at"]
        o = self._parent(at["of"], ctx)
        side = at["side"]
        if side in ("@free", "@other"):       # along its neighbour's wall: the way there is most room, or the other
            c = np.mean(o.box(), axis=0)
            far = {s: float(self.space.fab_rays.cast([c], (*o.side(s), 0.0), 9.0)[0][0]) for s in ("+x", "-x")}
            sides = sorted(far, key=lambda s: -far[s])
            last = None
            for s in sides if side == "@free" else sides[::-1]:
                try:
                    yield from self._at(replace(t, raw=dict(r, at=dict(at, side=s))), ctx)
                except Unplaced as e:
                    last = e
            if last is not None:
                raise last
            return
        if "@wall" in (r.get("walls") or {}):     # the wall its neighbour stands against, where it stands at one
            own = ctx.wall.get(at["of"])
            r = dict(r, walls={own if k == "@wall" else k: v for k, v in r["walls"].items() if own or k != "@wall"})
        own_side = side in SIDES
        if not own_side and side not in COMPASS:
            raise Unplaced(Why("BAD_SIDE", f"a side '{side}': n, e, s, w of the room, or the neighbour's own -y, +y, "
                               "-x, +x", "input"))
        d = np.asarray(o.side(side) if own_side else COMPASS[side])
        # `along` runs the way makers' arrangements are measured: for a thing's own side, its own +y (sides +x, -x)
        # or its own +x (sides +y, -y) from its middle; for a side of the room, to the left of the way out from it
        al = np.asarray(o.side("+y" if side in ("+x", "-x") else "+x") if own_side else (-d[1], d[0]))
        off_along = float(at.get("along") or 0.0)
        front = r.get("front") or "-y"
        walls = list((r.get("walls") or {}).items())
        if r.get("turn_own") is not None:
            yaw = o.yaw + float(r["turn_own"])
        elif walls:      # beside its neighbour on their wall: its back to that wall
            f = self._face(walls[0][0], o.at)
            yaw = yaw_to(f.into, front) if f is not None else 0.0
        elif t.body.seat and o.body.seat:       # a seat beside a seat looks the way that one does
            yaw = yaw_to(o.side(o.body.front or "-y"), front)
        elif t.users or t.body.seat:    # a seat, or what a person uses, faces its neighbour; a crate or a barrel beside one does not turn
            yaw = yaw_to(-d, front)
        else:
            yaw = 0.0
        yaw = self._yaw(t, ctx, o.at, yaw)
        base_on = ctx.on.get(at["of"]) if at["of"] in ctx.placed else None
        sup = ctx.placed.get(base_on) if base_on else None
        olo, ohi = o.box()
        oc = np.array([(olo[0] + ohi[0]) / 2, (olo[1] + ohi[1]) / 2])
        p = self._posed(t, (0, 0, 0), yaw)
        mine = reach(p, -d)
        notes = []
        if at.get("off") is not None:    # as its maker stood it: that far out from the anchor's own side
            half = ((o.body.hi[0] - o.body.lo[0]) if side in ("+x", "-x") else (o.body.hi[1] - o.body.lo[1])) / 2 \
                if own_side else reach(o, d)
            xy = o.at[:2] + d * (half + float(at["off"])) + al * off_along
            p = p.moved((xy[0], xy[1], o.at[2]))
            k = 0
            while clash.cross(p, o) and k < 50:   # then clear of it
                k += 1
                p = p.moved(p.at + np.array([d[0], d[1], 0.0]) * 0.01)
            if k >= 50:
                raise Unplaced(no("NOT_CLEAR", "it could not be drawn clear of its neighbour"))
        else:                            # drawn in to its neighbour's real shape, then its gap
            gap = float(at.get("gap") or 0.0)
            start = reach(o, d) + mine + 0.3
            xy = o.at[:2] + d * start + al * off_along
            p = p.moved((xy[0], xy[1], o.at[2]))
            pts = p.points()
            tt, _, _ = o.rays().cast(pts, (-d[0], -d[1], 0.0), start + 1.0)
            if np.isfinite(tt).any():
                xy = xy - d * (float(tt.min()) - 0.003 - gap)
                p = p.moved((xy[0], xy[1], o.at[2]))
            else:   # its rays passed its neighbour (under a top, between legs): set at the neighbour's own edge
                xy = oc + d * (reach(o, d) - float((o.at[:2] - oc) @ d) + mine + 0.02 + gap) + al * off_along
                p = p.moved((xy[0], xy[1], o.at[2]))
                k = 0
                while clash.cross(p, o) and k < 40:
                    k += 1
                    p = p.moved(p.at + np.array([d[0], d[1], 0.0]) * 0.01)
                if k >= 40:
                    raise Unplaced(no("NO_PLACE_BESIDE", "no place beside its neighbour on this side"))
            against = []
            for w, dist in walls:        # and set to the wall they share
                f = self._face(w, o.at)
                if f is None:
                    continue
                into = np.asarray(f.into)
                # from where it stands along the wall, out to before the face's own line, then in to the fabric
                out = float((np.asarray(f.a) - p.at[:2]) @ into) + reach(p, -into) + 0.3
                q = p.moved((p.at[0] + into[0] * out, p.at[1] + into[1] * out, p.at[2]))
                _, tt = self._to_wall(q, into, 2.0)
                if np.isfinite(tt).any():
                    xy = q.at[:2] - into * (self._wall_gap(q, into, tt, 2.0) - 0.003 - float(dist))
                    p = p.moved((xy[0], xy[1], p.at[2]))
                against.append((f.a, f.into))
            plo, phi = p.box()
            away = max(plo[0] - ohi[0], olo[0] - phi[0], plo[1] - ohi[1], olo[1] - phi[1])
            tol = float(r.get("tolerance") or BESIDE)
            if away > gap + tol:
                raise Unplaced(no("NOT_BESIDE", f"the nearest it stands to its neighbour is {away:.2f} m off",
                                  away=round(away, 3), allowed=gap + tol))
            notes += [("against", against)] if against else []
        z_ref = float(o.at[2]) if sup is None else float(p.at[2])
        if sup is not None:
            p = self._rest(t, p, float(o.at[2]) + 0.02, sup, up=0.1, down=0.3)
        else:
            p = self._rest(t, p, z_ref)
        yield p, base_on, notes, self._allow(t, ctx)

    def _to_wall(self, p: Posed, into, limit: float = 1.5):
        """From the thing's own surface, how far the room's fabric is behind it against `into`: (the points, their
        distances). A ray along the floor that meets the floor itself (a face looking up, at the thing's foot) has
        met no wall."""
        pts = p.points()
        if not p.body.flat:   # its lowest points are read a little over the floor they will rest on
            pts = np.column_stack((pts[:, :2], np.maximum(pts[:, 2], p.at[2] + p.body.bed_z + 0.03)))
        tt, _, n = self.space.fab_rays.cast(pts, (-into[0], -into[1], 0.0), limit)
        graze = np.isfinite(tt) & (np.abs(n[:, 2]) > 0.7) & (pts[:, 2] < p.at[2] + p.body.bed_z + 0.06)
        return pts, np.where(graze, np.inf, tt)

    def _wall_gap(self, p: Posed, into, tt, limit: float = 1.5) -> float:
        """How far the thing can be drawn back against `into` before it meets the room: the nearest of what its
        own surface sees behind it (tt, from _to_wall) and what the fabric's own corners behind it see of the
        thing (a thin batten, a peg: fabric finer than the thing's sampling)."""
        gap = float(tt.min()) if np.isfinite(tt).any() else np.inf
        sp = self.space
        lo, hi = p.box()
        back = np.array([-into[0], -into[1], 0.0]) * min(limit, gap + 0.05 if np.isfinite(gap) else limit)
        blo, bhi = np.minimum(lo, lo + back), np.maximum(hi, hi + back)
        blo[2] = lo[2] + 0.03
        f = sp.near(blo, bhi)
        if len(f):
            q = np.concatenate((f.reshape(-1, 3), f.mean(1), (f + np.roll(f, 1, axis=1)).reshape(-1, 3) / 2))
            q = q[((q >= blo) & (q <= bhi)).all(1)]
            if len(q):
                t2, _, _ = p.rays().cast(q, (into[0], into[1], 0.0), limit)
                if np.isfinite(t2).any():
                    gap = min(gap, float(t2.min()))
        return gap

    def _wall_thing(self, t: Thing, ctx: Ctx, f, near, hung: float | None, side: bool = False, us=None):
        """The places along one wall for the thing, its back to the wall, nearest the datum first. A face given by
        its own label holds the thing's middle; a side of the room (n, e, s, w, `wall`) is the wall on that side
        as far as it runs. Either way the wall must truly be behind the thing over its width, and that is read
        from the fabric at each place, never from the face's row."""
        r = t.raw
        front = r.get("front") or "-y"
        into, tan = np.asarray(f.into), np.asarray(f.tan)
        a = np.asarray(f.a)
        z0 = f.floor if hung is None else float(near[2]) + hung
        yaw = self._yaw(t, ctx, near, yaw_to(into, front))
        p0 = self._posed(t, (0, 0, 0), yaw)
        back = reach(p0, -into)
        half = max(reach(p0, tan), reach(p0, -tan))
        height = t.body.size[2]
        gap = float(next(iter(r.get("walls", {"": 0}).values())) or 0.0) if hung is None else 0.0
        dxy = r.get("d") or [0, 0]
        q = np.asarray(near[:2], float) + np.asarray(dxy, float)
        want = float((q - a) @ tan)
        if side:
            lo_u, hi_u = want - 6.5, want + 6.5
        else:   # its middle on the face; within the face's own ends first where it is no longer than the face
            lo_u, hi_u = 0.0, f.length
            a_u, b_u = min(half, f.length / 2), max(f.length - half, f.length / 2)
            want = min(max(want if r.get("near") or r.get("d") else f.length / 2, a_u), b_u)
        k = 1
        if us is not None:     # the one place that is asked about
            want, k = us[0], 10 ** 6
        us = [want]
        while want - k * STEP >= lo_u - 1e-9 or want + k * STEP <= hi_u + 1e-9:
            us += [u for u in (want + k * STEP, want - k * STEP) if lo_u - 1e-9 <= u <= hi_u + 1e-9]
            k += 1
        any_back = r.get("backing") == "any"
        allow = self._allow(t, ctx)

        def at_u(u):
            # set off the wall by what is proud of it over the thing's own height here, then drawn in to the real
            # fabric: its back meets what is truly there (the plinth, the skirting, the wall)
            proud = max([b["depth"] for b in f.proud if b["z"][0] < z0 - f.floor + height and b["z"][1] > z0 - f.floor
                         and b["along"][0] < u + half and b["along"][1] > u - half], default=0.0)
            xy = a + tan * u + into * (back + proud + 0.25)
            low = z0 if hung is not None else self.space.foot(xy, z0)
            p = p0.moved((xy[0], xy[1], low))
            pts, tt = self._to_wall(p, into)
            if not np.isfinite(tt).any():
                return None, "no wall behind it"
            tmin = self._wall_gap(p, into, tt)
            off = proud + 0.25 - tmin      # how far before the face's line its back comes to rest
            if off > 0.3 + proud:
                return None, "the room itself stands before the wall there"
            if off < -0.35:
                return None, "the wall stands back there (an opening, an alcove)"
            if not any_back:   # the wall is behind most of its back, not a window or a doorway
                rear = (pts[:, :2] - xy) @ into <= -back + 0.08
                deep, least = (0.2, 0.85) if hung is not None else (0.8, 0.5)      # what hangs has whole wall behind it (the kit's BARE)
                if rear.any() and (tt[rear] <= tmin + deep).mean() < least:
                    return None, "the wall is not behind it there (an opening, a window, a doorway)"
                if self.space.before_panes(pts, into):
                    return None, "it would stand before a window's panes"
            xy = xy - into * (tmin - 0.003 - gap)
            p = p.moved((xy[0], xy[1], low))
            if hung is None:
                zz, why = self.space.rest(p, low)
                if zz is None:
                    return None, why
                p = p.moved((xy[0], xy[1], zz))
            why = self.check(t, p, ctx, floor=hung is None, against=[(f.a, f.into)], allow=allow)
            if why is not None:
                return None, why
            return p, None

        def tell(why):
            if isinstance(why, Why):
                self._why(t, why.text, why.measure.get("by"))
            else:
                self._why(t, why)

        found = False
        first = None
        for n, u in enumerate(us):
            p, why = at_u(u)
            if p is None:
                tell(why)
                if n == 0:
                    first = why.text if isinstance(why, Why) else why
                continue
            notes = [("against", [(f.a, f.into)]), ("face", f.label)]
            if not found and r.get("run") == "centre":   # the free run's two ends found, and it stood in its middle
                ends = []
                for sign in (1, -1):
                    v = u
                    while abs(v - u) < 5.0 and lo_u - 1e-9 <= v + sign * STEP <= hi_u + 1e-9 and at_u(v + sign * STEP)[0] is not None:
                        v += sign * STEP
                    ends.append(v)
                mid, _ = at_u((ends[0] + ends[1]) / 2)
                if mid is not None:
                    p = mid
                    notes.append(("run", round(abs(ends[0] - ends[1]) + 2 * half, 2)))
            found = True
            if abs(u - want) > STEP:
                notes.append(("moved", round(abs(u - want), 2)))
                if first:
                    notes.append(("at_datum", first))
            yield p, None, notes, allow
        named = bool({f.label, f.id} & (set(r.get("walls") or {}) | {(r.get("hung") or {}).get("wall")}))
        if not found and hung is None and named:
            deep = self.space.floor_before(a + tan * want, into, f.floor)
            mine = back + reach(p0, into)
            if deep < mine - 0.1:
                self.last[t.id] = no("FLOOR_TOO_SHALLOW", f"the floor before the wall there (face {f.label}) is "
                                     f"{deep:.2f} m deep and it is {mine:.2f} m", thing=round(mine, 3), floor=round(deep, 3))
        if not found and named and 2 * half > f.length + 0.02:
            self.last[t.id] = no("FACE_TOO_SHORT", f"it is {2 * half:.2f} m along the wall and the wall there (face "
                                 f"{f.label}) is {f.length:.2f} m, with no wall behind the rest of it",
                                 thing=round(2 * half, 3), face=round(f.length, 3))

    def _walls(self, t: Thing, ctx: Ctx):
        r = t.raw
        walls = list(r["walls"].items())
        near = self._datum(r.get("near") or "centre", ctx)
        fs = self._faces(walls[0][0], near)
        if not fs:
            raise Unplaced(no("NO_WALL", "no standing wall face on that side"))
        f = fs[0]
        if len(walls) == 1:
            for f in fs:   # the wall's faces, nearest the datum first: on each, its middle on the face
                yield from self._wall_thing(t, ctx, f, near, None)
            return
        # a corner: against the first wall at the end where the second wall is, drawn in to it
        g = self._face(walls[1][0], near)
        if g is None:
            raise Unplaced(no("NO_WALL", "no standing wall face on the second side"))
        g_into = np.asarray(g.into)
        # where the two walls' lines meet: the first wall is gone along to there, as far as it runs
        fa, ft = np.asarray(f.a), np.asarray(f.tan)
        den = float(ft @ g_into)
        if abs(den) < 0.2:
            raise Unplaced(Why("NO_CORNER", f"the walls {walls[0][0]} and {walls[1][0]} run the same way: they "
                               "make no corner", "input"))
        corner = fa + ft * (float((np.asarray(g.a) - fa) @ g_into) / den)
        side = True
        for p, on, notes, allow in self._wall_thing(Thing(t.id, dict(r, near="corner", d=None, run=None), t.kind, body=t.body,
                                                          users=t.users, takes=t.takes), ctx, f,
                                                    [corner[0], corner[1], near[2]], None, side):
            _, tt = self._to_wall(p, g_into, 1.2)
            if not np.isfinite(tt).any():
                self._why(t, "the second wall is not beside it here")
                continue
            xy = p.at[:2] - g_into * (self._wall_gap(p, g_into, tt, 1.2) - 0.003 - float(walls[1][1] or 0.0))
            q = p.moved((xy[0], xy[1], p.at[2]))
            zz, why = self.space.rest(q, f.floor)
            if zz is None:
                self._why(t, why)
                continue
            q = q.moved((xy[0], xy[1], zz))
            against = [(f.a, f.into), (g.a, g.into)]
            why = self.check(t, q, ctx, against=against, allow=allow)
            if why is not None:
                self._why(t, why.text, why.measure.get("by"))
                continue
            yield q, on, [("against", against), ("face", f.label)], allow
            return
        return

    def _hung(self, t: Thing, ctx: Ctx):
        r = t.raw
        if t.body.moving:
            raise Unplaced(Why("FALLS", "the game moves it (it has a body that falls), so hung on a wall it drops when "
                               "the room loads: stand it on something, or hang a piece made for a wall", "input"))
        near = self._datum(r.get("near") or "centre", ctx)
        fs = self._faces(r["hung"]["wall"], near)
        if not fs:
            raise Unplaced(no("NO_WALL", "no standing wall face on that side"))
        for f in fs:
            yield from self._wall_thing(t, ctx, f, [near[0], near[1], f.floor], float(r["hung"].get("height") or 1.5))

    def _over(self, t: Thing, ctx: Ctx):
        """Hung from what is overhead: from a beam, a joist, a rack's rail. What is over the spot is read upward from
        the real triangles; the lowest of it within `snap` is what a hand would tie to, and the thing hangs with its
        own highest point on it. `of` a placed thing hangs it under that thing's own rail."""
        r = t.raw["over"]
        d = self._datum(r["of"], ctx)
        dx, dy = r.get("d") or [0, 0]
        spot = np.array([d[0] + dx, d[1] + dy])
        if r.get("own") and r["of"] in ctx.placed:     # so far along that thing's own sides, however it stands
            spot = spot + np.asarray(ctx.placed[r["of"]].world([*map(float, r["own"]), 0.0]))[:2] - ctx.placed[r["of"]].at[:2]
        snap = float(r.get("snap", 0.5))
        k = np.arange(-round(snap / 0.03), round(snap / 0.03) + 1) * 0.03
        g = np.stack(np.meshgrid(k, k, indexing="ij"), -1).reshape(-1, 2)
        rail = ctx.placed.get(r["of"]) if r.get("rail") else None
        z0 = d[2] + float(r.get("above", 0.05 if rail is not None else 1.7))
        rays = rail.rays() if rail is not None else self.space.fab_rays
        tt, _, _ = rays.cast(np.column_stack((spot + g, np.full(len(g), z0))), (0.0, 0.0, 1.0), 6.0)
        ok = np.isfinite(tt)
        if not ok.any():
            raise Unplaced(no("NOTHING_OVERHEAD", f"nothing overhead within {snap:.2f} m of the spot to hang it from"))
        low = float(tt[ok].min())
        tie = ok & (tt <= low + (0.03 if rail is None else 0.012))      # a rack's hooks, not the rail they are in
        q, zs = g[tie], z0 + tt[tie]
        near = (q ** 2).sum(1)
        flat = not r.get("rail") and len(q) > 0.75 * len(g)      # one flat ceiling: the spot itself
        P = t.body.tris.reshape(-1, 3)
        tip = P[P[:, 2] > t.body.hi[2] - 0.02][:, :2].mean(0)
        yaw = self._yaw(t, ctx, spot, float(t.raw.get("turn") or 0.0))
        a = math.radians(yaw)
        off = np.array([tip[0] * math.cos(a) - tip[1] * math.sin(a), tip[0] * math.sin(a) + tip[1] * math.cos(a)])
        done: list = []
        for i in np.argsort(near, kind="stable"):       # the nearest place it can be tied, then the next along
            if any(((q[i] - d) ** 2).sum() < 0.12 ** 2 for d in done):
                continue
            done.append(q[i])
            n = i
            if not flat:                                # the middle of the beam's width there
                mate = q[((q - q[i]) ** 2).sum(1) <= 0.2 ** 2]
                c = mate[np.abs(mate - q[i]).min(1) < 0.02].mean(0)
                n = int(np.argmin(((q - c) ** 2).sum(1)))
            at = spot + q[n] - off
            z = float(zs[n]) - t.body.hi[2] + (0.006 if rail is None else -0.006)      # under a hook, not through it
            cord = 0
            if r.get("foot") is not None:               # a high roof: let down on a cord to where it lights and is reached
                cord = max((k for k in CORDS if z + t.body.lo[2] - k / 100 >= d[2] + r["foot"]), default=0)
            p = self._posed(t, (at[0], at[1], z - cord / 100), yaw)
            # what hangs within a rack or a stall is over no way: the rack stands there itself
            why = (None if rail is not None and _within(p, rail) else self.space.low_over_way(p, ctx.placed)) or self._crowds(p, ctx)
            if why is not None:
                self._why(t, why)
                continue
            tied = [("cord", (cord, [*map(float, spot + q[n]), z - cord / 100 + float(t.body.hi[2]) - 0.006]))] if cord else []
            yield p, None, tied, self._allow(t, ctx)
            if len(done) >= 24:
                return

    def _crowds(self, p: Posed, ctx: Ctx) -> str | None:
        """Why a hanging thing cannot hang there: another that hangs is less than AIRY from its real shape, so that
        they would knock together, or it hangs in the way of who works at what is under it."""
        lo, hi = p.box()
        for tid, o in ctx.placed.items():
            olo, ohi = o.box()
            if self.things[tid].kind == "over":
                if not (olo > hi + AIRY).any() and not (ohi < lo - AIRY).any() \
                        and float(cKDTree(o.points()).query(p.points())[0].min()) < AIRY:
                    return f"it would hang against {tid}"
            elif self.things[tid].users and not (olo[:2] > hi[:2]).any() and not (ohi[:2] < lo[:2]).any() \
                    and ohi[2] < hi[2] and lo[2] - ohi[2] < STOOP:
                return f"it would hang {lo[2] - ohi[2]:.2f} m over {tid}, in the face of who works there"
        return None

    # ------------------------------------------------------------------ a whole group
    def propose(self, root: str, ctx: Ctx):
        """Each way the root and everything placed by it can stand together, best first: (the context with them
        in it, {id: (result words)}). A required member that cannot stand fails the root's place, and the next
        is tried; an optional one is left out and said."""
        t = self.things[root]
        self.tried.pop(root, None)
        self.blockers.pop(root, None)
        self.last.pop(root, None)
        self.partial.pop(root, None)
        try:
            for p, on, notes, allow in self.places(t, ctx):
                c = ctx.copy()
                got = self._accept(t, p, on, notes, allow, c)
                if isinstance(got, Why):
                    self._why(t, got.text, got.measure.get("by"))
                    continue
                res = {root: dict(pose=p, on=on, notes=notes, whys=[])}
                fail = self._members(t, c, res)
                if fail is not None:
                    self._why(t, f"of its group, {fail[0]}: {fail[1].text}", fail[1].measure.get("by"))
                    if root not in self.partial:   # said as it is: the root stands, the member is told why not
                        c2 = ctx.copy()
                        self._accept(t, p, on, notes, allow, c2)
                        res2 = {root: dict(pose=p, on=on, notes=notes, whys=[])}
                        self._members(t, c2, res2, strict=False)
                        self._along(t, res2, ctx)
                        self.partial[root] = (c2, res2)
                    if fail[1].measure.get("local"):   # where the root stands changes nothing of it
                        break
                    continue
                yield c, res
        except Unplaced as e:
            self.tried.setdefault(root, {})[e.why.text] = 1
            self.last[root] = e.why
            if e.why.measure.get("by"):
                self.blockers.setdefault(root, set()).add(e.why.measure["by"])

    def _accept(self, t: Thing, p: Posed, on, notes, allow, c: Ctx):
        """The thing checked where its relation put it and taken into the context, or the Why that stops it."""
        hung = t.kind in AIR
        against = next((v for k, v in notes if k == "against"), ())
        if t.kind not in ("walls", "hung"):   # a wall thing's places are checked as they are found
            why = self.check(t, p, c, on=on, floor=not hung, against=against, allow=allow)
            if why is not None:
                return why
        users = self.user_spots(t, p, c)
        if isinstance(users, Why):
            return users
        if not hung and on is None and not p.body.flat and not p.body.soft and not t.raw.get("put_at"):      # a builder's room has its ways proved whole
            floor = [o for k, o in c.placed.items() if c.on.get(k) is None and not o.body.flat and not o.body.soft
                     and self.things[k].kind not in AIR]
            shut = self.space.shuts_off([*floor, p], [*c.users, *users])
            if shut is not None:
                return no("SHUTS_OFF", f"nobody could then walk to {shut}")
        if self.use is not None:   # the judge's own test of whether a person can use it, and what it leaves usable
            why = self.use(t, p, c)
            if why is not None:
                return why
        c.placed[t.id] = p
        c.on[t.id] = on
        c.users += users
        for k, v in notes:
            if k == "slot":
                c.filled.add(v)
            elif k == "face":
                c.wall[t.id] = v
        if t.id not in c.wall and t.kind == "at" and t.parent in c.wall and t.raw.get("walls"):
            c.wall[t.id] = c.wall[t.parent]
        for role in t.takes:
            q = next((q for q in self.space.reserves if q["role"] == role and q["id"] not in c.filled), None)
            if q is not None:
                c.filled.add(q["id"])
        return None

    def _members(self, t: Thing, c: Ctx, res: dict, strict: bool = True):
        """Every thing placed by t, and by those, put in the context; (id, Why) of the first required one that
        cannot stand (`strict`), or each such one given its own row and the rest gone on with."""
        for mid in t.members:
            m = self.things[mid]
            why = None
            try:
                got = itertools.islice(self.places(m, c), 4 if m.kind in ("at", "over") else 1)
                p, on, notes, allow = next(got)
                why = self._accept(m, p, on, notes, allow, c)
                while why is not None and (more := next(got, None)) is not None:     # its other side, the next tie
                    p, on, notes, allow = more
                    if self._accept(m, p, on, notes, allow, c) is None:
                        why = None
            except Unplaced as e:
                why = e.why
            except StopIteration:
                why = no("NO_PLACE", "no place for it")
            if why is not None and m.kind == "at" and t.raw.get("stands"):   # both its sides taken: near by, on its own
                got = self._near(m, t, c)
                if got is not None:
                    (p, on, notes), why = got, None
            if why is None:
                res[mid] = dict(pose=p, on=on, notes=notes, whys=[])
                fail = self._members(m, c, res, strict)
                if fail is not None:
                    return fail
            elif m.optional or not strict:
                res[mid] = dict(pose=None, whys=[why])
                self._drop(m, res)
            else:
                return mid, why
        return None

    def _near(self, m: Thing, t: Thing, c: Ctx):
        """A place of its own within a step of the thing it goes with, for one whose sides there are taken: the stool
        drawn up across the fire, the wood stacked at the next wall."""
        if (m.users or m.body.seat) and not m.raw.get("walls") and c.placed[t.id].body.tops and not c.placed[t.id].body.seat:      # a chair is drawn up to another side of its table, facing it, or not at all
            for side in SIDES:
                try:
                    for p, on, notes, allow in self._at(replace(m, raw=dict(m.raw, at={**m.raw["at"], "side": side})), c):
                        if self._accept(m, p, on, notes, allow, c) is None:
                            return p, on, notes
                except Unplaced:
                    pass
            return None
        raw = {k: v for k, v in m.raw.items() if k not in ("at", "walls")}
        raw["stands"] = {"as": "wall" if m.raw.get("walls") else "free", "like": {t.id: 4}}
        q = type(m)(m.id, raw, "walls" if m.raw.get("walls") else "from", body=m.body, users=m.users, takes=m.takes)
        at = c.placed[t.id].at
        try:
            for p, on, notes, allow in itertools.islice(self.places(q, c), 14):
                if np.linalg.norm(p.at[:2] - at[:2]) < NEAR and abs(p.at[2] - at[2]) < 0.4 \
                        and self._accept(m, p, on, notes, allow, c) is None:
                    return p, on, notes
        except Unplaced:
            pass
        return None

    def _along(self, t: Thing, res: dict, ctx: Ctx):
        """Where a wall thing's neighbours on its own wall have no place, the measure that says why: how long
        they are together, and how long the wall is."""
        if t.kind != "walls" or t.raw.get("stands") or res[t.id]["pose"] is None:
            return
        name = next(iter(t.raw["walls"]))
        if name in COMPASS or name == "wall":
            return
        try:
            f = self._face(name, res[t.id]["pose"].at)
        except Unplaced:
            return
        tan = np.asarray(f.tan)
        out = [m for m in t.members if res.get(m, {}).get("pose") is None and self.things[m].kind == "at"
               and name in (self.things[m].raw.get("walls") or {})]
        if not out:
            return
        p = res[t.id]["pose"]
        total = reach(p, tan) + reach(p, -tan)
        for m in t.members:
            th = self.things[m]
            if th.kind == "at" and name in (th.raw.get("walls") or {}):
                q = res[m]["pose"] or self._posed(th, (0, 0, 0), yaw_to(f.into, th.raw.get("front") or "-y"))
                total += reach(q, tan) + reach(q, -tan)
        if total > f.length:
            for m in out:
                res[m]["whys"] = [no("WALL_TOO_SHORT", f"{t.id} and what stands at it on the wall {name} are at least "
                                     f"{total:.2f} m along it together, and the wall is {f.length:.2f} m",
                                     together=round(total, 3), wall=round(f.length, 3))]

    def capacity(self, placed: dict) -> list:
        """Each wall the layout gives by its own name, with what the layout sets on its floor against it and how
        long they are along it together: [{wall, length, things: [{id, along}], total, over}]."""
        walls: dict = {}
        for t in self.things.values():
            names = list(t.raw.get("walls") or {}) if t.kind in ("walls", "at") else []
            if not names or names[0] == "@wall" or names[0] in COMPASS or names[0] == "wall":
                continue
            try:
                f = self._face(names[0], (0.0, 0.0, 0.0))
            except Unplaced:
                continue
            if f is None:
                continue
            tan = np.asarray(f.tan)
            q = placed.get(t.id) or self._posed(t, (0, 0, 0), yaw_to(f.into, t.raw.get("front") or "-y"))
            w = walls.setdefault(names[0], dict(wall=names[0], length=round(f.length, 2), things=[]))
            w["things"].append(dict(id=t.id, along=round(reach(q, tan) + reach(q, -tan), 2)))
        for w in walls.values():
            w["total"] = round(sum(x["along"] for x in w["things"]), 2)
            w["over"] = round(max(0.0, w["total"] - w["length"]), 2)
        return list(walls.values())

    def _drop(self, t: Thing, res: dict):
        for mid in t.members:
            res[mid] = dict(pose=None, whys=[no("DATUM_NOT_PLACED", f"{t.id}, which it is placed by, was not placed")])
            self._drop(self.things[mid], res)

    def said(self, tid: str) -> str:
        """Why no place was found for a thing, in words: each reason and at how many places."""
        d = self.tried.get(tid) or {}
        return ", ".join(f"{k} (at {n} place{'s' if n > 1 else ''})" if n > 1 else k
                         for k, n in sorted(d.items(), key=lambda kv: -kv[1])[:4])


class Unplaced(Exception):
    def __init__(self, why: Why):
        super().__init__(why.text)
        self.why = why


def _within(p: Posed, o: Posed) -> bool:
    """Whether a thing is, in plan, inside another's own footprint."""
    q = o.local(p.points())[:, :2]
    return bool(((q >= o.body.lo[:2] - 0.05) & (q <= o.body.hi[:2] + 0.05)).all())
