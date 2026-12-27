"""One thing of a built place moved, added or taken away, with all that belongs to it, and nothing else of the place.

    python -m tools.places thing <place> what <thing> [--in <Room>]                        what goes with it, and what only touches it
    python -m tools.places thing <place> move <thing> --to x,y[,z] | --by dx,dy[,dz] [--turn degrees] --why "<who asked, and why>"
    python -m tools.places thing <place> remove <thing> --why "..."                        [--rooms: and the rooms only its doors lead to]
    python -m tools.places thing <place> add --like <thing> --to x,y[,z] [--turn degrees] --why "..."      another of a thing that stands here
    python -m tools.places thing <place> add --base <plugin:form> --to x,y[,z] [--turn] [--scale] --why "..."
    python -m tools.places thing <place> move way:<id> --line "x,y x,y ..." | --by dx,dy   add way:<new id> --line "..." [--width units] [--style dirt]   remove way:<id>
    python -m tools.places thing <place> follow --why "..."                                after a structure was moved, added or taken out in the studio or by `look`: the ground follows it
    python -m tools.places thing <place> move person:<id> --to x,y [--turn] [--in <Room>]   remove person:<id>

`<thing>`: a row's id (or the end of it), several joined by `,`, a carried structure's name, a kit building's own name in quotes
("Tenement 16"), a way of the place (`way:`), or somebody who lives there (`person:`). `--in <Room>`: a thing of that room. `--with a,b` and `--without a,b` settle by hand what goes with it. `--files` leaves the
change in the place's files; without it what is built takes it at once (`built edit`, those parts alone). `--answers <note>` and `--lead
"<decision>"` as `look commit`. `--dry` tells all and writes nothing.

What goes with a thing is read from the real triangles: what rests on it or hangs from it alone, its doors with both sides of each
pair, the light each carries, the loose things that stand against its walls, the seats drawn up to a table, the markers and sounds inside
it, the bare ground painted under it, and the spots of the people, quests and walks that stand in it or at its doors. In the space it
leaves the world's plants come back; in the space it takes the plants are cleared, a loose thing in the way goes to the nearest free spot,
and a wall, a way or a doorway in the way stops the move. Of a way, only the stretch whose line changes moves: what stands along its edges and
who walks it go with that stretch, the plants come back on the old ground and are cleared off the new. A person moves with every stop of
their day that was at the old spot, and leaves with who they are, what they own and what they sell. A thing of a room that cannot stand where it was asked goes to the nearest free
place to it. Every other row keeps every byte."""
from __future__ import annotations

import argparse
import copy
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

CELL = 16.0          # units: a footprint's squares
TOUCH = 3.0          # units: nearer than this two things touch
AGAINST = 28.0       # units: a loose thing this near a wall stands against it
BESIDE = 300.0       # units: a loose thing is no wider than this
WALLS = 220.0        # units over its foot: what of a building stands on the ground
DOORWAY = 128.0      # units: no plant grows this near a door
VERGE = 180.0        # units: what stands this near a way's edge stands along it
AT_DOOR = 150.0      # units: a spot this near a door of the thing is at that door
SHARED = 64.0        # units: another person's spot this near makes it a spot of the place, not of the thing
STEP = 48.0          # units: a rise a walker takes in one step
SKIRT = 12.0         # units: as much more air under a foot than it had
BITE = 12.0          # units: a wall this deep in another cuts into it
FAR = 700.0          # units, ten metres: as far as a loose thing in the way is moved
GROWS = ("plant", "tree", "rock", "groundcover")
BARE = ("light", "marker", "sound", "other", "actor")          # no body to touch
LOOSE = ("clutter", "container", "furniture", "activator", "misc", "item", "flora")


class No(Exception):
    """The change cannot be made as it was asked."""


# ---- shapes ----------------------------------------------------------------------------------------------------------

def solid(p: dict) -> bool:
    return bool(p.get("model")) and p.get("kind") not in BARE


def shape(p: dict):
    from tools.places import shape as S
    return S.posed(p)


def wide(p: dict) -> float:
    s = shape(p)
    return float((s.hi - s.lo).max())


def gap(a, b) -> float:
    """How far two posed shapes stand from each other, point to point."""
    from scipy.spatial import cKDTree
    pad = AGAINST + 8
    A, B = a.P, b.P
    A = A[((A >= b.lo - pad) & (A <= b.hi + pad)).all(1)]
    B = B[((B >= a.lo - pad) & (B <= a.hi + pad)).all(1)]
    if not len(A) or not len(B):
        return math.inf
    return float(cKDTree(B).query(A, k=1)[0].min())


class Print:
    """What some shapes cover on the ground: squares, their walls and all they enclose."""

    def __init__(self, shapes: list, foot: float | None = None):
        self.at: set[tuple[int, int]] = set()
        self.lo = self.hi = 0.0
        got = [s for s in shapes if s.under.size]
        if not got:
            self.box = None
            return
        self.lo, self.hi = min(float(s.lo[2]) for s in got), max(float(s.hi[2]) for s in got)
        base = self.lo if foot is None else foot
        pts = []
        for s in got:
            ii, jj = np.nonzero(~np.isnan(s.under) & (s.under <= base + WALLS))
            if len(ii):
                x, y = s.cell_xy(ii, jj)
                pts.append(np.stack([x, y], 1))
        P = np.concatenate(pts) if pts else np.concatenate([[[(s.lo[0] + s.hi[0]) / 2, (s.lo[1] + s.hi[1]) / 2]] for s in got])
        self._fill(np.floor(P / CELL).astype(int))

    def _fill(self, c: np.ndarray) -> None:
        from scipy.ndimage import binary_closing, binary_fill_holes
        o = c.min(0) - 3
        g = np.zeros(c.max(0) - o + 4, bool)
        g[tuple((c - o).T)] = True
        g = binary_fill_holes(binary_closing(g, np.ones((3, 3))) | g)
        self.at = {(int(i + o[0]), int(j + o[1])) for i, j in np.argwhere(g)}
        self._box()

    def _box(self) -> None:
        a = np.array(sorted(self.at)) if self.at else None
        self.box = None if a is None else (a.min(0) * CELL, (a.max(0) + 1) * CELL)

    def covers(self, x: float, y: float, pad: float = 0.0) -> bool:
        if self.box is None or (np.array([x, y]) < self.box[0] - pad).any() or (np.array([x, y]) > self.box[1] + pad).any():
            return False
        n = int(math.ceil(pad / CELL))
        i, j = math.floor(x / CELL), math.floor(y / CELL)
        return any((i + a, j + b) in self.at and math.hypot(a, b) * CELL <= pad + CELL / 2 for a in range(-n, n + 1) for b in range(-n, n + 1))

    def outside(self, x: float, y: float, clear: float, taken=lambda x, y: False) -> tuple[float, float] | None:
        """The nearest point to (x, y) that stands `clear` of it."""
        for r in range(1, 60):
            for k in range(max(8, 4 * r)):
                a = 2 * math.pi * k / max(8, 4 * r)
                q = (x + r * CELL * math.sin(a), y + r * CELL * math.cos(a))
                if not self.covers(*q, clear) and not taken(*q):
                    return q
        return None


class Turned:
    """A move: turned about a middle (degrees clockwise, as the game's own turn), then taken over."""

    def __init__(self, middle, shift, degrees: float):
        self.c, self.d, self.a = np.asarray(middle[:2], float), np.asarray(shift, float), math.radians(degrees)

    def xy(self, x: float, y: float) -> tuple[float, float]:
        ox, oy = x - self.c[0], y - self.c[1]
        c, s = math.cos(self.a), math.sin(self.a)
        return float(self.c[0] + ox * c + oy * s + self.d[0]), float(self.c[1] - ox * s + oy * c + self.d[1])

    def rot(self, rot: list) -> list:
        from tools.places import xform
        rot = list(rot or [0, 0, 0])
        if not self.a:
            return rot
        if rot[0] or rot[1]:
            return [round(v % (2 * math.pi), 5) for v in xform.turn_rot(rot, self.a)]
        return [rot[0], rot[1], round((rot[2] + self.a) % (2 * math.pi), 5)]


# ---- the thing and what goes with it ---------------------------------------------------------------------------------

def named(sc, name: str) -> list[str]:
    """The rows a name says."""
    got: list[str] = []
    for part in [n.strip() for n in str(name).split(",") if n.strip()]:
        house = [r["id"] for r in sc.refs.values() if (r.get("kit") or {}).get("section") == part]
        try:
            got += house or [p["id"] for p in sc.resolve(part)["pieces"]]
        except KeyError as e:
            raise No(str(e).strip("'\"")) from None
    if not got:
        raise No(f"{name} is no thing of {sc.space}")
    return list(dict.fromkeys(got))


class Whole:
    """A thing with all that goes with it: `ids` {row: why}, `left` {row: why it stays though it touches it}."""

    def __init__(self, sc, body: list[str], also=(), but=()):
        self.sc, self.body = sc, [i for i in body if i not in but]
        self.by = {p["id"]: p for p in sc.pieces}
        self.ids: dict[str, str] = {i: "the thing itself" for i in self.body}
        self.left: dict[str, str] = {}
        self.but = set(but)
        here = [self.by[i] for i in self.body if i in self.by and solid(self.by[i])]
        self.shapes = {p["id"]: shape(p) for p in here}
        if here:
            lo = np.min([s.lo for s in self.shapes.values()], axis=0) - 400
            hi = np.max([s.hi for s in self.shapes.values()], axis=0) + 400
            self.near = {i: s for i, p in self.by.items() if solid(p) and not self.shell(p) for s in [shape(p)] if (s.lo <= hi).all() and (s.hi >= lo).all()}
        else:
            self.near = {}
        self._gather()
        for i in also:
            if i not in self.ids:
                self.ids[i] = "asked for by name"
        self.print = Print([self.near[i] for i in self.ids if i in self.near and (i in self.body or not self.loose(i))], foot=self.foot())

    def shell(self, p: dict) -> bool:
        from tools.places.look import capture
        return self.sc.space != "exterior" and capture.shell(p)

    def foot(self) -> float:
        return min((float(s.lo[2]) for s in self.shapes.values()), default=0.0)

    def loose(self, i: str) -> bool:
        p, r = self.by.get(i), self.sc.refs.get(i) or {}
        if p is None or not p.get("model") or wide(p) > BESIDE:
            return False
        return p.get("kind") in LOOSE or p.get("kind") in GROWS or bool(r.get("layout")) or r.get("tier") == "AGENT_INVENTED"

    def floor(self, x: float, y: float, z: float, but=()) -> float | None:
        """The highest thing walked on at a point, no higher than a step over z: the ground, a paving, a deck, a room's floor."""
        g = self.sc.ground.height(x, y) if self.sc.ground is not None else None
        room = self.sc.space != "exterior"
        got = [] if g is None or room and g > z + 24 else [g]           # a room's own ground is its uppermost storey's
        for i, s in self._over(x, y):
            if i in but or self.loose(i):
                continue
            a, b = int(math.floor(x / _cell()) - s.i0), int(math.floor(y / _cell()) - s.j0)
            if 0 <= a < s.walk.shape[0] and 0 <= b < s.walk.shape[1]:
                got += [float(v) for v in (s.walk[a, b], s.walk_low[a, b]) if not np.isnan(v) and v <= z + 24]
        if room:
            got += self._room_floors(x, y, z + 24)
        got = [h for h in got if h <= z + 400]
        return max(got) if got else None

    def _over(self, x: float, y: float) -> list:
        """Everything of the space with (x, y) inside its bounds, wherever that is: the new spot is as well known as the old."""
        if not hasattr(self, "_all"):
            self._all = [(i, shape(p)) for i, p in self.by.items() if solid(p) and not self.shell(p)]
            self._lo, self._hi = (np.array([getattr(s, k)[:2] for _, s in self._all]).reshape(-1, 2) for k in ("lo", "hi"))
        q = np.array([x, y])
        return [self._all[n] for n in np.nonzero((self._lo <= q).all(1) & (self._hi >= q).all(1))[0]]

    def _room_floors(self, x: float, y: float, z: float) -> list[float]:
        """Every floor of the room's own shell at a point up to z, from its triangles: a room has a storey over it, a loft, a roof."""
        if not hasattr(self, "_sh"):
            from tools.places.placing.moved import world
            t = np.concatenate([np.zeros((0, 3, 3)), *(world(p) for p in self.by.values() if solid(p) and self.shell(p))])
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            self._sh = t[np.abs(n[:, 2]) > .6 * np.maximum(np.linalg.norm(n, axis=1), 1e-9)]
        t = self._sh
        t = t[(t[:, :, 0].min(1) <= x) & (t[:, :, 0].max(1) >= x) & (t[:, :, 1].min(1) <= y) & (t[:, :, 1].max(1) >= y)]
        a, b, c = t[:, 0], t[:, 1], t[:, 2]
        d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        d = np.where(np.abs(d) < 1e-9, np.nan, d)
        u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d
        v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d
        inside = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        h = (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[inside]
        return [float(q) for q in h if q <= z]

    def stands(self, i: str) -> bool:
        """It stands on the ground or the floor, not on or from another thing."""
        s = shape(self.by[i])
        x, y = (s.lo[:2] + s.hi[:2]) / 2
        f = self.floor(float(x), float(y), float(s.lo[2]) + 12, but={i})
        return f is not None and s.lo[2] <= f + 14

    def _gather(self) -> None:
        from tools.places import shape as S
        todo = [i for i in self.body if i in self.near]
        body = set(self.body)
        seats = self._drawn_up(todo)
        while todo:
            at = todo.pop()
            b = self.near[at]
            for k, a in self.near.items():
                if k in self.ids or k in self.but or S.boxes_apart(a, b, AGAINST):
                    continue
                p = self.by[k]
                if p.get("kind") == "door":
                    if self._door_of(k):
                        self._take(k, "a door of it", todo)
                    continue
                loose = self.loose(k)
                if loose and a.lo[2] > b.lo[2] + 8 and S.rests_on(a, b) and not self._on_other(k):
                    self._take(k, f"on {at}", todo)
                    continue
                d = gap(a, b)
                if d > AGAINST:
                    continue
                on_ground = self.stands(k)
                if d <= TOUCH and not on_ground:
                    by = self._holder(k)
                    if by is None:
                        self._take(k, f"hangs from {at}", todo)
                    else:
                        self.left[k] = f"{by} holds it too"
                elif loose and on_ground and at in body and not self.loose(at) and self.sc.space == "exterior" and self._nearest_wall(k, d):
                    self._take(k, "stands against it", todo)
        for k in seats:
            self._take(k, "drawn up to it", [])
        self.left = {k: w for k, w in self.left.items() if k not in self.ids}
        self._bodiless()

    def _take(self, k: str, why: str, todo: list) -> None:
        if k not in self.ids and k not in self.but:
            self.ids[k] = why
            todo.append(k)

    def _others(self, k: str) -> list[str]:
        from tools.places import shape as S
        a = self.near[k]
        return [o for o, s in self.near.items() if o != k and o not in self.ids and not S.boxes_apart(a, s, TOUCH)]

    def _on_other(self, k: str) -> bool:
        """It rests on something else too that is no part of this."""
        from tools.places import shape as S
        a = self.near[k]
        return any(a.lo[2] > self.near[o].lo[2] + 8 and not self.loose(o) and S.rests_on(a, self.near[o]) and gap(a, self.near[o]) <= TOUCH for o in self._others(k))

    def _holder(self, k: str) -> str | None:
        """What else holds a thing that hangs or lies clear of the ground."""
        mine = wide(self.by[k])
        for o in self._others(k):
            if (not self.loose(o) or wide(self.by[o]) > mine) and self.by[o].get("kind") != "door" and gap(self.near[k], self.near[o]) <= TOUCH:
                return o
        return None

    def _nearest_wall(self, k: str, d: float) -> bool:
        from tools.places import shape as S
        a = self.near[k]
        return not any(o not in self.ids and not self.loose(o) and self.by[o].get("kind") != "door" and not S.boxes_apart(a, s, d)
                       and s.hi[2] > a.lo[2] + 40 and gap(a, s) < d for o, s in self.near.items() if o != k)

    def _door_of(self, k: str) -> bool:
        a = self.near[k]
        best = min(((gap(a, s), o) for o, s in self.near.items() if o != k and self.by[o].get("kind") != "door" and not self.loose(o)), default=(math.inf, None))
        return best[1] in self.ids and best[0] <= AGAINST

    def _drawn_up(self, body: list[str]) -> list[str]:
        """The seats drawn up to a table."""
        if self.sc.space == "exterior" and not all(self.loose(i) for i in body):
            return []
        from tools.places import use_space
        from tools.places.placing.moved import DRAWN_UP
        seat = lambda p: any(m[4] == use_space.SIT for m in use_space.markers(p.get("model")))  # noqa: E731
        out = []
        for i in body:
            if seat(self.by[i]) or self.by[i].get("kind") == "container" or not self.loose(i):
                continue
            b = self.near[i]
            for k, a in self.near.items():
                if k in self.ids or not self.loose(k) or not seat(self.by[k]) or abs(a.lo[2] - b.lo[2]) > 20:
                    continue
                mid = (a.lo + a.hi)[:2] / 2
                to = np.clip(mid, b.lo[:2], b.hi[:2]) - mid
                yaw = float((self.sc.refs[k].get("rot") or [0, 0, 0])[2])
                if np.hypot(*to) <= DRAWN_UP and (np.hypot(*to) < 1 or np.dot(to / np.hypot(*to), [np.sin(yaw), np.cos(yaw)]) > 0.7):
                    out.append(k)
        return out

    def _bodiless(self) -> None:
        """The lights, markers and sounds that are of it."""
        inside = Print([self.near[i] for i in self.ids if i in self.near], foot=self.foot())
        for i, r in self.sc.refs.items():
            if i in self.ids or i in self.but or not r.get("pos"):
                continue
            on = (r.get("seat") or {}).get("on")
            if on in self.ids or i[:-1] in self.ids and i.endswith("L"):
                self.ids[i] = f"carried by {on or i[:-1]}"
            elif on is None and r.get("kind") in BARE and inside.box is not None and inside.lo - 16 <= r["pos"][2] <= inside.hi + 32 and inside.covers(*r["pos"][:2], 8):
                self.ids[i] = "inside it"

    def rows(self) -> list[dict]:
        return [self.sc.refs[i] for i in self.ids if i in self.sc.refs]

    def told(self) -> list[str]:
        by: dict[str, int] = {}
        for w in self.ids.values():
            k = "on it" if w.startswith("on ") else "hung from it" if w.startswith("hangs") else "its lights" if w.startswith("carried") else w
            by[k] = by.get(k, 0) + 1
        return [f"{n} {w}" for w, n in by.items()] + ([f"{len(self.left)} touch it and stay"] if self.left else [])


def _cell() -> float:
    from tools.places import shape as S
    return S.CELL


# ---- where it goes ---------------------------------------------------------------------------------------------------

def posed_rows(sc, rows: list[dict]) -> list[dict]:
    from tools.places import xform
    have = {p["id"]: p for p in sc.pieces}
    out = []
    for r in rows:
        p = have.get(r["id"]) or sc.piece(r)
        if p:
            out.append(dict(p, m=xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1))))
    return out


def poses(w: Whole, t: Turned, dz: float) -> dict[str, dict]:
    """{row: {pos, rot} as moved}: the body and what is on it by one shift; each loose thing beside it at its own height over the ground there."""
    out = {}
    for r in w.rows():
        x, y = t.xy(*r["pos"][:2])
        up = dz
        if w.ids[r["id"]] in ("stands against it", "drawn up to it") and r["id"] in w.near:
            z = float(w.near[r["id"]].lo[2])
            a, b = w.floor(*r["pos"][:2], z + 12, but=w.ids), w.floor(x, y, z + dz + 12, but=w.ids)
            up = dz if a is None or b is None else b - a
        out[r["id"]] = {"pos": [round(x, 3), round(y, 3), round(r["pos"][2] + up, 3)], "rot": t.rot(r.get("rot"))}
    return out


def walked(w: Whole, a, b, z: float) -> tuple[float, float]:
    """(the height somebody at height z comes out at who goes straight from a to b, how far off that the end lies): past the edge of a terrace,
    a quay or a loft there is a step nobody takes."""
    n, h = max(int(math.dist(a, b) / 8), 1), z
    for k in range(1, n + 1):
        f = w.floor(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, h + 12, but=w.ids)
        if f is not None and h - f > STEP:
            return h, f - h
        h = h if f is None else f
    return h, 0.0


def height(w: Whole, t: Turned, z: float | None, told: bool = True) -> float:
    """How far up or down the thing goes with the ground: its highest ground stays as far under it as it was. A foot that would hang in the
    air stops the move, and so (`told`) does the edge of a terrace or a floor on the way: whoever wants it there says the height."""
    if z is not None:
        return z
    mid = w.sc.refs[w.body[0]]["pos"][:2] if w.print.box is None else [float(v) for v in (w.print.box[0] + w.print.box[1]) / 2]
    at = w.floor(*mid, w.foot() + 12, but=w.ids)
    if at is None:
        return _height(w, t, None)
    if w.print.at and w.foot() - at > STEP:
        return 0.0                          # it hangs, on a wall or from a beam
    level, off = walked(w, mid, t.xy(*mid), at)
    dz = _height(w, t, None if off else level)
    if told and off and abs(dz) > STEP:
        raise No(f"it would go over an edge on the way there, {abs(off) / 70:.2f} m down, and stand {abs(dz) / 70:.2f} m {'lower' if dz < 0 else 'higher'}: "
                 f"another spot, or, where that is what is wanted, the height with it (--by x,y,{dz:.0f})")
    return dz


def _height(w: Whole, t: Turned, level: float | None) -> float:
    """`level`: the height of the floor at the new spot, where the way there is known."""
    pts = [(CELL * (i + .5), CELL * (j + .5)) for i, j in w.print.at]
    if not pts:
        i = w.body[0]
        a, b = (w.floor(*q, w.sc.refs[i]["pos"][2] + 12, but=w.ids) for q in (w.sc.refs[i]["pos"][:2], t.xy(*w.sc.refs[i]["pos"][:2])))
        return 0.0 if a is None or b is None else b - a
    room, foot = w.sc.space != "exterior", w.foot()
    land = w.sc.ground.height if w.sc.ground is not None else lambda x, y: None
    # what it stands on now: never an awning or a roof over it
    was = [w.floor(x, y, foot + 12 if room else max(foot, foot if (g := land(x, y)) is None else g), but=w.ids) for x, y in pts]
    raised = max((v - g for (x, y), v in zip(pts, was) if v is not None and (g := land(x, y)) is not None), default=0.0)       # it stands on the ground, or on a deck so far over it
    there = [t.xy(x, y) for x, y in pts]
    mid = np.mean(there, axis=0)

    def upto(q) -> float:
        """The highest a floor there may lie: about the level somebody comes out at, higher the farther out on a slope; never the top of a kerb, a crate or an oven."""
        g = land(*q)
        if level is not None:
            far = level - 12 + .35 * math.dist(q, mid)
            return far if room or g is None else max(far, g - 12)
        return foot + STEP if room else foot + 4000 if g is None else g + max(raised, 0) + 96
    new = [w.floor(*q, upto(q), but=w.ids) for q in there]
    if any(v is None for v in new):
        raise No("part of it would stand where the place has no ground")
    if all(v is None for v in was):
        return 0.0
    # a building goes by its highest ground; furniture by the floor under most of it, never by a kerb or a crate at one corner
    of = 95 if float((w.print.box[1] - w.print.box[0]).max()) > BESIDE else 50
    dz = float(np.percentile(new, of) - np.percentile([v for v in was if v is not None], of))
    air = [(n - o - dz) for n, o in zip(new, was) if o is not None]
    low = -min(air)
    feet = [i for i in w.body if i in w.near and not w.loose(i)]
    if feet and low > SKIRT:
        # only where the thing's own underside does not reach down that far
        under = _under(w)
        short = [(under[c] + dz) - n for c, n in zip(w.print.at, new) if c in under]
        had = [under[c] - o for c, o in zip(w.print.at, was) if c in under and o is not None]
        more = max(short, default=0.0) - max(max(had, default=0.0), 0.0)
        if more > SKIRT:
            raise No(f"the ground falls away under it there: {more / 70:.2f} m of air would show under its downhill side; another spot, or --by with a height of its own")
    return dz


def _under(w: Whole) -> dict[tuple[int, int], float]:
    """The lowest of the body in each square of its rim."""
    out: dict[tuple[int, int], float] = {}
    for i in w.body:
        s = w.near.get(i)
        if s is None or not s.under.size:
            continue
        ii, jj = np.nonzero(~np.isnan(s.under))
        x, y = s.cell_xy(ii, jj)
        for a, b, z in zip(np.floor(x / CELL).astype(int), np.floor(y / CELL).astype(int), s.under[ii, jj]):
            out[a, b] = min(out.get((a, b), math.inf), float(z))
    rim = {c for c in w.print.at if any((c[0] + a, c[1] + b) not in w.print.at for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return {c: z for c, z in out.items() if c in rim}


def moved_op(r: dict, to: dict, t: Turned, space: str, ids: set) -> dict:
    """One row's move as a save writes it, its seat and its door's arrival with it."""
    from tools.places.look import verbs
    before = verbs._pose(r)
    after = {**copy.deepcopy(before), **copy.deepcopy(to)}
    seat = after.get("seat")
    if r.get("_filed_pos"):       # the files say the pose before the seat rule read the ground
        after["pos"][2] = round(before["pos"][2] + to["pos"][2] - r["pos"][2], 3)
    if seat and seat.get("mode", "free") != "free" and seat.get("on") not in ids and seat.get("mode") == "on":
        after["seat"] = {k: v for k, v in seat.items() if k != "on"} | {"mode": "free", "dz": 0.0}
    keys = [k for k in ("pos", "rot", "scale", "seat") if k in r or k in ("pos", "rot")]
    got = {"id": r["id"], "before": {k: before[k] for k in keys}, "after": {k: after[k] for k in keys}}
    d = r.get("door") or {}
    if d.get("arrival") and space == "exterior":
        x, y = t.xy(*d["arrival"][:2])
        got["before"]["door"] = copy.deepcopy(d)
        got["after"]["door"] = {**copy.deepcopy(d), "arrival": [round(x, 2), round(y, 2), round(d["arrival"][2] + to["pos"][2] - r["pos"][2], 2)]}
    return got


# ---- the spots, the plants and the paint -----------------------------------------------------------------------------

def spots(files: dict, w: Whole, t: Turned, dz: float, space: str) -> dict:
    """The people, quests, walks and ways that go with it: a spot in it or at its door, unless it is a guard's or one others stand at too."""
    from tools.places import edits
    doors = [r["door"]["arrival"] for r in w.rows() if (r.get("door") or {}).get("arrival")]
    lead = {r["id"] for r in w.rows() if r.get("door")}

    def at(q) -> bool:
        if len(q) > 2 and not w.print.lo - 80 <= q[2] <= w.print.hi + 40:
            return False
        return w.print.covers(*q[:2], 24) or any(math.dist(q[:2], d[:2]) <= AT_DOOR for d in doors)

    def to(q) -> list:
        x, y = t.xy(*q[:2])
        return [round(x, 1), round(y, 1), *([round(q[2] + dz, 1), *q[3:]] if len(q) > 2 else [])]
    out: dict = {}
    people = files.get("people") or []
    for p in people:
        q = copy.deepcopy(p)
        guard = str(p.get("role") or "").lower() == "guard"
        for a in [q.get("work"), *[s.get("at") for s in q.get("routine") or []]]:
            if not a or a.get("ref") or (a.get("space") or "exterior") != space or not isinstance(a.get("pos"), list) or not at(a["pos"]):
                continue
            if guard or space == "exterior" and any(o["id"] != p["id"] and any(math.dist(a["pos"][:2], s[:2]) <= SHARED for _, s in edits._spots(o)) for o in people):
                continue
            a["pos"] = to(a["pos"])
            if a.get("facing") is not None and t.a:
                a["facing"] = round((a["facing"] + math.degrees(t.a)) % 360, 1)
        for s in q.get("routine") or []:
            if space == "exterior" and s.get("route"):
                s["route"] = [to(v) if at(v) else v for v in s["route"]]
        if q != p:
            out.setdefault("people", []).append({"person": q, "before": copy.deepcopy(p)})
    for q in files.get("quests") or []:
        if (q.get("space") or "exterior") == space and isinstance(q.get("pos"), list) and at(q["pos"]):
            out.setdefault("quests", []).append({"quest": {**copy.deepcopy(q), "pos": to(q["pos"]), **({"rot": t.rot(q["rot"])} if q.get("rot") else {})}, "before": copy.deepcopy(q)})
    for z in files.get("walk") or []:
        k = "points" if z.get("kind") == "join" else "outline"
        if (z.get("space") or "exterior") == space and z.get(k) and all(at(q) for q in z[k]):
            out.setdefault("walks", []).append({"walk": {**copy.deepcopy(z), k: [to(q) for q in z[k]]}, "before": copy.deepcopy(z)})
    for v in (files.get("paths") or []) if space == "exterior" else []:
        pts = [list(q) for q in v.get("points") or []]
        n = len(pts)
        for end, nxt, link in ((0, 1, v.get("from")), (n - 1, n - 2, v.get("to"))):
            if n > 1 and link in lead:
                a, pts[end] = pts[end], to(pts[end])
                if n > 2:
                    pts[nxt] = [round(pts[nxt][i] + (pts[end][i] - a[i]) / 2, 1) for i in range(2)] + pts[nxt][2:]
        if n > 1 and pts != v["points"]:
            out.setdefault("paths", []).append({"path": {**copy.deepcopy(v), "points": pts}, "before": copy.deepcopy(v)})
    return out


def world_refs(sc) -> list[dict]:
    """The world's own plants and rocks about the place, cleared or not."""
    from tools.places.draft import io
    from tools.places.look import scene
    grd = io.load(f"ground.{sc.place_id}", scene.data_out() / "bundles")
    return [r for r in (grd.exterior.refs if grd.exterior else []) if r.get("layer", "world") == "world" and r.get("kind") in GROWS and r.get("pos")]


def doorways(rows, at: Print) -> None:
    """The ground before each door is as much its building's as what it stands on: no plant grows there."""
    for r in rows:
        if d := (r.get("door") or {}).get("arrival"):
            i, j, n = math.floor(d[0] / CELL), math.floor(d[1] / CELL), int(DOORWAY // CELL)
            at.at |= {(i + a, j + b) for a in range(-n, n + 1) for b in range(-n, n + 1) if math.hypot(a, b) <= n}
    at._box()


def grown_back(sc, w: Whole, keep: Print | None) -> list[dict]:
    """The clear rows of the plants that stood where the thing did, which come back: none that anything still standing covers, or that a way,
    a door or a hand's own reason keeps clear."""
    rest = [s for i, s in w.near.items() if i not in w.ids]
    about = Print([s for s in rest if (s.lo[:2] <= w.print.box[1] + 64).all() and (s.hi[:2] >= w.print.box[0] - 64).all()]) if w.print.box else None
    mine = set(w.ids)
    out = []
    for c in sc.files.get("clear") or []:
        why = str(c.get("why") or "")
        its = c.get("for") in mine or w.print.covers(*c["pos"][:2], CELL) and (c.get("by") == "draft" and ("footprint" in why or "building" in why or "door" in why or "street" in why) or "for" in c)
        if its and not (keep and keep.covers(*c["pos"][:2], CELL)) and not (about and about.covers(*c["pos"][:2])):
            out.append(c)
    return out


def cleared(sc, at: Print, thing: str, why: str) -> list[dict]:
    """A clear row for each plant or rock of the world's where the thing now stands."""
    from tools.places.look import scene
    if at.box is None:
        return []
    refs = [r for r in world_refs(sc) if (np.array(r["pos"][:2]) >= at.box[0] - 32).all() and (np.array(r["pos"][:2]) <= at.box[1] + 32).all()]
    gone = scene.cleared_ids(refs, sc.files.get("clear") or [])
    return [{"base": r["base"], "pos": [round(v, 1) for v in r["pos"]], "by": "agent", "why": f"it stood where {thing} now does ({why})", "ref": r["id"], "for": thing}
            for r in refs if r["id"] not in gone and at.covers(*r["pos"][:2], CELL)]


def painted(files: dict, w: Whole, t: Turned) -> list[tuple[dict, dict]]:
    """(the stroke as it was, as it moves) of every stroke laid for a thing that moves, or lying wholly under it."""
    out = []
    for p in files.get("paint") or []:
        pts = p.get("polygon") or p.get("points") or ([p["circle"]] if p.get("circle") else [])
        if p.get("under") in w.ids or pts and "under" not in p and all(w.print.covers(*q[:2], 48) for q in pts):
            q = copy.deepcopy(p)
            for k in ("polygon", "points"):
                if q.get(k):
                    q[k] = [[*(round(v, 1) for v in t.xy(*s[:2])), *s[2:]] for s in q[k]]
            if q.get("circle"):
                q["circle"] = [*(round(v, 1) for v in t.xy(*q["circle"][:2])), *q["circle"][2:]]
            out.append((p, q))
    return out


# ---- what is in the way ----------------------------------------------------------------------------------------------

def bite(a, b) -> float:
    """How deep two shapes are in each other: the lesser of what they share in height and across, over more than a brush of squares."""
    from tools.places import shape as S
    got = S.overlap(a, b, BITE)
    if not got or got["cells"] < 3:
        return 0.0
    return min(got["depth"], math.sqrt(got["area"]))


def in_the_way(sc, w: Whole, moved: dict[str, dict], at: Print) -> dict:
    """{plants, loose, walls} of ours where the thing is to stand."""
    rows = [{**sc.refs[i], **moved[i]} for i in moved]
    new = {p["id"]: shape(p) for p in posed_rows(sc, rows) if solid(p)}
    out: dict = {"plants": [], "loose": [], "walls": []}
    if at.box is None:
        return out
    was, riding = {i: w.near[i] for i in new if i in w.near}, []
    for i, p in w.by.items():
        if i in w.ids or not solid(p) or w.shell(p):
            continue
        s = shape(p)
        if (s.hi[:2] < at.box[0] - 16).any() or (s.lo[:2] > at.box[1] + 16).any() or s.lo[2] > at.hi or s.hi[2] < at.lo:
            continue
        mid = (s.lo + s.hi) / 2
        over = at.covers(float(mid[0]), float(mid[1])) and s.lo[2] < at.hi - 20 and at.lo < s.hi[2] - 4      # what it is laid on top of stays under it
        deep = max((bite(a, s) for a in new.values()), default=0.0)
        if deep <= 0 and not (over and (p.get("kind") in GROWS or w.loose(i) and w.stands(i))):       # what hangs or lies on another thing goes where that goes
            continue
        if p.get("kind") in GROWS:
            out["plants"].append(i)
        elif w.loose(i) and w.stands(i):
            out["loose"].append(i)
        elif w.loose(i):
            riding.append((i, deep))
        elif deep > BITE and deep > max((bite(a, s) for a in was.values()), default=0.0) + BITE and s.hi[2] > at.lo + 48:
            out["walls"].append(i)
    goes = {k for i in out["loose"] for k in Whole(sc, [i]).ids}
    out["walls"] += [i for i, deep in riding if i not in goes and deep > BITE and shape(w.by[i]).hi[2] > at.lo + 48]
    return out


def aside(sc, w: Whole, i: str, at: Print) -> dict | None:
    """The nearest free spot for a loose thing the thing would stand on, by the finder's own way of placing outdoors."""
    from tools.places import finder
    row = sc.refs[i]
    p = at.outside(*row["pos"][:2], 48, taken=lambda x, y: math.dist((x, y), row["pos"][:2]) > FAR)
    if p is None:
        return None
    was = sc.pieces
    sc.pieces = [q for q in sc.pieces if q["id"] not in w.ids]
    try:
        for near in (p, *[at.outside(p[0] + a, p[1] + b, 48) or p for a, b in ((160, 0), (-160, 0), (0, 160), (0, -160))]):
            got = finder.find_out(sc, row, near=near, rings=4)["pose"]
            if got and not at.covers(*got["pos"][:2], 40):
                z = float(shape(w.by[i]).lo[2])
                a, b = w.floor(*row["pos"][:2], z + 12, but={i, *w.ids}), w.floor(*got["pos"][:2], z + 48, but={i, *w.ids})
                return {"pos": [round(got["pos"][0], 2), round(got["pos"][1], 2), round(row["pos"][2] + (0 if a is None or b is None else b - a), 2)], "rot": got["rot"]}
    finally:
        sc.pieces = was
    return None


def ways_shut(sc, w: Whole, at: Print) -> list[str]:
    """The ways and doorways of the place the thing would stand in."""
    if sc.space != "exterior" or at.box is None:
        return []
    out = []
    for p in sc.files.get("paths") or []:
        pts = p.get("points") or []
        own = {p.get("from"), p.get("to")} & set(w.ids)
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a[:2], b[:2]) // CELL))
            if not own and any(at.covers(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)):
                out.append(f"the way {p.get('name') or p['id']}")
                break
    for r in sc.refs.values():
        d = (r.get("door") or {}).get("arrival")
        if d and r["id"] not in w.ids and at.covers(*d[:2], 60) and at.lo - 40 < d[2] < at.hi:
            out.append(f"the door {r['id']} into {r['door'].get('to_space')}")
    return out


# ---- the changes -----------------------------------------------------------------------------------------------------

class Change:
    """What one command writes: ops as a save holds them, and what it says."""

    def __init__(self, sc, why: str):
        self.sc, self.why, self.ops, self.said = sc, why, [], []

    def op(self, **o) -> None:
        self.ops.append({"space": self.sc.space, "call": "fault", **o})

    def drop(self, i: str) -> None:
        from tools.places.look import verbs
        self.op(op="ref.remove", id=i, before=verbs._filed(self.sc.refs[i]))

    def repaint(self, was: dict, now: dict) -> None:
        self.op(op="paint.remove", paint=copy.deepcopy(was), before=copy.deepcopy(was))
        self.op(op="paint.add", paint=now)

    def unpaint(self, ids: set) -> None:
        for p in self.sc.files.get("paint") or []:
            if p.get("under") in ids:
                self.op(op="paint.remove", paint=copy.deepcopy(p), before=copy.deepcopy(p))

    def plants(self, w: Whole | None, at: Print | None, name: str) -> None:
        """The space it leaves grows again, the space it takes is cleared."""
        if self.sc.space != "exterior":
            return
        if w is not None and w.print.box is not None and any((r.get("door") or {}).get("arrival") for r in w.rows()):
            doorways(w.rows(), w.print)
        if w is not None and (back := grown_back(self.sc, w, at)):
            self.op(op="veg.restore", items=[copy.deepcopy(c) for c in back])
            self.said.append(f"{len(back)} plants of the world's come back where it stood")
        if at is not None and (new := cleared(self.sc, at, name, self.why)):
            self.op(op="veg.clear", items=new)
            self.said.append(f"{len(new)} plants of the world's cleared where it stands")

    def room_for(self, w: Whole, moved: dict, at: Print) -> None:
        """What is in its new spot makes way, or stops it."""
        if shut := ways_shut(self.sc, w, at):
            raise No(f"it would stand in {', '.join(shut[:4])}")
        got = in_the_way(self.sc, w, moved, at)
        if got["walls"]:
            raise No(f"it would cut into {', '.join(got['walls'][:6])}")
        for i in got["plants"]:
            self.drop(i)
        gone = set(got["plants"])
        if got["plants"]:
            self.said.append(f"{len(got['plants'])} plants of the place's own taken out of its spot")
        for i in got["loose"]:
            gone |= self.aside(w, i, at)
        self.unpaint(gone)
        self._stock(gone)
        self._people_out(w, at)

    def aside(self, w: Whole, i: str, at: Print) -> set:
        """A loose thing in the way to the nearest free spot, with what is on it; taken out where there is none ({what is taken out})."""
        if any(i == m["id"] for o in self.ops for m in ([o] if o["op"] in ("ref.move", "ref.remove") else o.get("refs") or [])):
            return set()        # it went with the thing it was on
        with_i = Whole(self.sc, [i])
        to = aside(self.sc, w, i, at)
        if to is None:
            for k in with_i.ids:
                self.drop(k)
            self.said.append(f"{i} was in its spot, with no free spot in {FAR / 70:.0f} m: taken out")
            return set(with_i.ids)
        r = self.sc.refs[i]
        t = Turned(r["pos"], [to["pos"][0] - r["pos"][0], to["pos"][1] - r["pos"][1]], math.degrees(to["rot"][2] - (r.get("rot") or [0, 0, 0])[2]))
        for k, q in poses(with_i, t, to["pos"][2] - r["pos"][2]).items():
            self.op(op="ref.move", **moved_op(self.sc.refs[k], q, t, self.sc.space, set(with_i.ids)))
        for a, b in painted(self.sc.files, with_i, t):
            self.repaint(a, b)
        self.said.append(f"{i} was in its spot: {math.dist(to['pos'][:2], r['pos'][:2]) / 70:.1f} m aside")
        return set()

    def _people_out(self, w: Whole, at: Print) -> None:
        """A person whose spot the thing would stand on goes beside it."""
        carried = {m["person"]["id"] for o in self.ops for m in o.get("people") or []}
        for p in self.sc.files.get("people") or []:
            if p["id"] in carried:
                continue
            q = copy.deepcopy(p)
            for a in [q.get("work"), *[s.get("at") for s in q.get("routine") or []]]:
                if a and not a.get("ref") and (a.get("space") or "exterior") == self.sc.space and isinstance(a.get("pos"), list) and at.covers(*a["pos"][:2], 24) and at.lo - 60 < a["pos"][2] < at.hi:
                    to = at.outside(*a["pos"][:2], 48)
                    if to is None:
                        raise No(f"{p.get('name') or p['id']} stands there")
                    z = w.floor(*to, a["pos"][2] + 40, but=w.ids)
                    a["pos"] = [round(to[0], 1), round(to[1], 1), round(a["pos"][2] if z is None else z, 1)]
            if q != p:
                self.op(op="person.edit", person=q, before=copy.deepcopy(p))
                self.said.append(f"{p.get('name') or p['id']} stands beside it now")

    def _stock(self, ids: set) -> None:
        """The contents and the loose stock of what is taken out go with it."""
        stock = self.sc.files.get("stock") or {}
        for r in stock.get("containers") or []:
            if (r.get("ref") or r.get("id")) in ids:
                self.op(op="stock.container.remove", container=copy.deepcopy(r), before=copy.deepcopy(r))
        for r in stock.get("loose") or []:
            if (r.get("ref") or r.get("id")) in ids:
                self.op(op="stock.loose.remove", loose=copy.deepcopy(r), before=copy.deepcopy(r))


def scene(place: str, room: str | None):
    from tools.places.look.scene import Scene
    sc = Scene(place, None, space=room or "exterior")
    if sc.space == "exterior":
        sc.files = {**sc.files, "stock": sc.files.get("stock")}
    return sc


def move(sc, w: Whole, to, by, turn: float, why: str) -> Change:
    first = sc.refs[w.body[0]]
    mid = first["pos"][:2] if len(w.body) == 1 or w.print.box is None else (w.print.box[0] + w.print.box[1]) / 2
    d = by[:2] if by else [to[0] - mid[0], to[1] - mid[1]]
    t = Turned(mid, d, turn)
    c = Change(sc, why)
    if sc.space != "exterior":
        return _move_in_room(c, w, t, (by[2] if len(by) > 2 else None) if by else (to[2] - first["pos"][2] if len(to) > 2 else None))
    z = (by[2] if by and len(by) > 2 else None) if by else (to[2] - first["pos"][2] if len(to) > 2 else None)
    dz = height(w, t, z)
    at = poses(w, t, dz)
    new = Print([shape(p) for p in posed_rows(sc, [{**sc.refs[i], **at[i]} for i in at]) if solid(p) and (p["id"] in w.body or not w.loose(p["id"]))], foot=w.foot() + dz)
    c.op(op="unit.move", unit=w.body[0], turn=round(turn, 3), refs=[moved_op(r, at[r["id"]], t, sc.space, set(w.ids)) for r in w.rows()], **spots(sc.files, w, t, dz, sc.space))
    c.room_for(w, at, new)
    for a, b in painted(sc.files, w, t):
        c.repaint(a, b)
    doorways([m["after"] for m in c.ops[0]["refs"]], new)
    c.plants(w, new, w.body[0])
    c.said.insert(0, f"{w.body[0]} {math.hypot(*d) / 70:.1f} m over{f', {dz / 70:+.2f} m up' if abs(dz) > 1 else ''}{f', turned {turn:g} degrees' if turn else ''}, with {', '.join(w.told()[1:]) or 'nothing on it'}")
    return c


def _move_in_room(c: Change, w: Whole, t: Turned, dz: float | None) -> Change:
    """A thing of a room at the asked spot, or at the nearest free one to it: the room's own rule judges each."""
    from tools.places import rooms_rest
    from tools.places.placing.moved import free, world
    from tools.places.placing.fast import points
    sc = c.sc
    height(w, t, dz)            # an edge on the way to the spot asked for stops it
    up = lambda s: height(w, s, dz, told=False)  # noqa: E731

    def ops(dx: float, dy: float) -> tuple[list, Turned]:
        s = Turned(t.c, t.d[:2] + [dx, dy], math.degrees(t.a))
        at = poses(w, s, up(s))
        return [dict(op="ref.move", space=sc.space, call="fault", **moved_op(r, at[r["id"]], s, sc.space, set(w.ids))) for r in w.rows()], s
    was = {rooms_rest._key(f) for f in rooms_rest.judge(sc)}

    def good(o: list) -> bool:
        return not [f for f in rooms_rest.added(sc, o) if rooms_rest._key(f) not in was]
    got, s = ops(0, 0)
    if not good(got):
        v = rooms_rest.after(sc, got)
        of = {p["id"]: p for p in v.pieces}
        own = np.concatenate([points(world(of[i]), 3.0) for i in w.ids if i in of and solid(of[i])])
        lo, hi = own.min(0) - [215, 215, 0], own.max(0) + [215, 215, 0]
        about = [np.zeros((0, 3))]
        for i, p in of.items():
            if i not in w.ids and solid(p):
                tri = world(p)
                tri = tri[((tri.min(1) <= hi) & (tri.max(1) >= lo)).all(1)]
                about += [points(tri, 3.0)] if len(tri) else []
        tried: list = []
        # the free spots, the nearest first; and the way back to where it stands, for a thing free only close by
        way = float(np.hypot(*t.d[:2]))
        back = [-t.d[:2] * k / way for k in np.arange(9, min(way - 9, 210), 9)] if way else []
        spare: list = []
        for d in free(own, np.concatenate(about)):
            if len(spare) < 60 and all(np.hypot(*(d - e)) >= 9 for e in spare):
                spare.append(d)
        for d in sorted([*spare, *back], key=lambda d: float(np.hypot(*d))):
            if any(np.hypot(*(d - e)) < 9 for e in tried):
                continue
            tried.append(d)
            try:
                got, s = ops(float(d[0]), float(d[1]))
            except No:
                continue
            if good(got):
                break
        else:
            got = []
        if not got:
            new = rooms_rest.added(sc, ops(0, 0)[0])
            raise No(f"it cannot stand there or within 3 m of it: {'; '.join(f['text'] for f in new[:3])}")
        c.said.append(f"what stands there left no room: {float(np.hypot(*tried[-1])) / 70:.2f} m from the spot asked for")
    c.ops += got
    with_people = spots(sc.files, w, s, up(s), sc.space)
    for k, one in (("people", "person"), ("quests", "quest"), ("walks", "walk")):
        for m in with_people.get(k) or []:
            c.op(op=f"{one}.edit", **{one: m[one], "before": m["before"]})
    c.said.insert(0, f"{w.body[0]} {float(np.hypot(*s.d[:2])) / 70:.2f} m over in {sc.space}, with {', '.join(w.told()[1:]) or 'nothing on it'}")
    return c


def remove(sc, w: Whole, why: str, rooms: bool) -> tuple[Change, list[str]]:
    c = Change(sc, why)
    ids = set(w.ids)
    lead = [r["door"]["to_space"] for r in w.rows() if (r.get("door") or {}).get("to_space") and r["door"]["to_space"] != "exterior"]
    other = {r["door"].get("to_space") for sp in sc.files["spaces"].values() for r in sp["refs"] if r.get("door") and r["id"] not in ids}
    shut = sorted(set(lead) - other - {None})
    if shut and not rooms:
        raise No(f"its door is the only way into {', '.join(shut)}: --rooms takes them out with it")
    within = {r["id"] for s in shut for r in sc.files["spaces"][s]["refs"]}
    for p in sc.files.get("people") or []:
        text = json.dumps(p)
        if hit := [i for i in ids | within if f'"{i}"' in text] or [s for s in shut if f'"{s}"' in text]:
            raise No(f"{p.get('name') or p['id']} lives or works there ({hit[0]}): give them another place first (place-npcs)")
    for q in sc.files.get("quests") or []:
        if q.get("space") in shut or any(f'"{i}"' in json.dumps(q) for i in ids | within):
            raise No(f"the quest {q.get('quest')} needs it ({q['id']})")
    for i in w.ids:
        c.drop(i)
    c.unpaint(ids)
    c._stock(ids | within)
    c.plants(w, None, w.body[0])
    c.said.insert(0, f"{w.body[0]} taken out, with {', '.join(w.told()[1:]) or 'nothing on it'}")
    return c, shut


def add(sc, like: Whole | None, base: str | None, to, turn: float, scale: float, why: str) -> Change:
    """Another of a thing that stands here, or a new one of a base, at a free spot at or nearest to the one asked."""
    from tools.places.look import verbs
    c = Change(sc, why)
    sess: dict = {}
    n = verbs.next_n(sc, sess, "")
    stem = verbs.look_stem(sc, n)
    if like is None:
        g = sc.ground.height(*to[:2]) if sc.ground is not None else None
        z = to[2] if len(to) > 2 else g if g is not None else getattr(sc.ground, "floor", 0.0)
        row = {"id": f"{stem}PLACE", "base": base, "pos": [to[0], to[1], z], "rot": [0.0, 0.0, 0.0], "scale": scale, "layer": "place", "flags": [], "seat": {"mode": "free", "dz": 0.0}, "why": why, "tier": "AGENT_INVENTED"}
        p = sc.piece(row)
        if p is None or p.get("missing"):
            raise No(f"{base} is no base the game holds")
        row["kind"] = p["kind"]
        sc.refs[row["id"]], sc.pieces, sc.by_id = row, [*sc.pieces, p], {**sc.by_id, row["id"]: p}
        w = Whole(sc, [row["id"]])
        w.ids = {row["id"]: "the thing itself"}
        rows = {row["id"]: row}
        if len(to) < 3 and solid(p):          # its lowest point on what is walked on there
            f = w.floor(*to[:2], z + 40, but=w.ids)
            row["pos"][2] = round(z + ((f if f is not None else z) - float(shape(p).lo[2])), 2)
    else:
        rows, new = {}, {}
        for k, r in enumerate(like.rows()):
            if r.get("door"):
                c.said.append(f"{r['id']} is a door: a new one is made with its room (place-rooms)")
                continue
            new[r["id"]] = f"{stem}{k:02d}PLACE"
        for r in like.rows():
            if r["id"] in new:
                q = {k: copy.deepcopy(v) for k, v in verbs._filed(r).items() if k not in ("kit", "src", "layout", "unit")}
                q.update(id=new[r["id"]], tier="AGENT_INVENTED", why=why, pos=list(r["pos"]))
                if (q.get("seat") or {}).get("on"):
                    q["seat"] = {**q["seat"], "on": new.get(q["seat"]["on"])} if q["seat"]["on"] in new else {"mode": "free", "dz": 0.0}
                rows[q["id"]] = q
        w = like
    first = next(iter(rows.values()))
    if like is None:
        t, at = Turned(first["pos"], [0, 0], turn), {first["id"]: {"pos": first["pos"], "rot": [0.0, 0.0, round(math.radians(turn) % (2 * math.pi), 5)]}}
    else:
        mid = sc.refs[like.body[0]]["pos"]
        t = Turned(mid, [to[0] - mid[0], to[1] - mid[1]], turn)
        held = like.ids
        dz = height(like, t, to[2] - mid[2] if len(to) > 2 else None)
        back = {v: k for k, v in new.items()}
        got = poses(like, t, dz)
        at = {i: got[back[i]] for i in rows}
        like.ids = held
    rows = {i: {**r, **at[i]} for i, r in rows.items()}
    # what is new stands beside all that is here, the thing it was copied from too
    sc.refs = {k: v for k, v in sc.refs.items() if k not in rows}
    sc.pieces = [p for p in sc.pieces if p["id"] not in rows]
    if sc.space != "exterior":
        from tools.places import finder, rooms_rest
        ops = lambda: [dict(op="ref.add", space=sc.space, call="fault", ref=r) for r in rows.values()]  # noqa: E731
        if len(rows) == 1 and rooms_rest.added(sc, ops()):
            r = next(iter(rows.values()))
            got = finder.find(sc, r, near=r["pos"][:2])["pose"]
            if got is None:
                raise No("it cannot stand there, and no spot near it is free")
            rows = {r["id"]: {**r, **got}}
        if bad := rooms_rest.added(sc, ops()):
            raise No(f"it cannot stand there: {'; '.join(f['text'] for f in bad[:3])}")
        c.ops += ops()
    else:
        ghost = Whole.__new__(Whole)
        ghost.__dict__.update(w.__dict__, ids={i: "the thing itself" for i in rows}, body=list(rows), by={p["id"]: p for p in sc.pieces})
        posed = posed_rows(sc, list(rows.values()))
        ghost.near = {**{i: s for i, s in w.near.items() if i not in rows}, **{p["id"]: shape(p) for p in posed if solid(p)}}
        new_ = Print([shape(p) for p in posed if solid(p)])
        for r in rows.values():
            c.op(op="ref.add", ref=r)
            sc.refs[r["id"]] = r
        c.room_for(ghost, {i: {"pos": r["pos"], "rot": r["rot"]} for i, r in rows.items()}, new_)
        c.plants(None, new_, first["id"])
        for i in rows:
            sc.refs.pop(i, None)
    c.said.insert(0, f"{first['id']} added, {len(rows)} rows")
    return c


# ---- a way of the place ----------------------------------------------------------------------------------------------

class Bend:
    """The stretch of a line that changes: a point beside the old line, by how far along that stretch it is and how far to its side, is taken beside the new."""

    def __init__(self, old: list, new: list):
        old, new = [list(map(float, q)) for q in old], [list(map(float, q)) for q in new]
        a = b = 0
        same = lambda p, q: math.dist(p[:2], q[:2]) < 1  # noqa: E731
        while a < min(len(old), len(new)) - 1 and same(old[a], new[a]):
            a += 1
        while b < min(len(old), len(new)) - max(a, 1) and same(old[-1 - b], new[-1 - b]):
            b += 1
        self.old, self.new = np.array([q[:2] for q in old[max(a - 1, 0):len(old) - max(b - 1, 0)]]), np.array([q[:2] for q in new[max(a - 1, 0):len(new) - max(b - 1, 0)]])
        self.all_old = np.array([q[:2] for q in old])

    @staticmethod
    def _near(line, x, y):
        """(distance, how far along, how far to the right, heading) of the line's nearest point."""
        best, run = (math.inf, 0.0, 0.0, 0.0), 0.0
        for p, q in zip(line, line[1:]):
            d, n = q - p, float(np.hypot(*(q - p)))
            if n < 1e-6:
                continue
            u = d / n
            s = min(max(float(np.dot([x, y] - p, u)), 0.0), n)
            off = np.array([x, y]) - (p + u * s)
            far = float(np.hypot(*off))
            if far < best[0]:
                best = (far, run + s, float(off[0] * u[1] - off[1] * u[0]), math.atan2(u[0], u[1]))
            run += n
        return best

    def beside(self, x, y, reach: float) -> bool:
        d = self._near(self.old, x, y)[0]
        return d <= reach and d <= self._near(self.all_old, x, y)[0] + 1

    def at(self, x: float, y: float) -> tuple[tuple[float, float], float]:
        """(where it goes, how many degrees it turns)."""
        length = lambda line: float(np.hypot(*np.diff(line, axis=0).T).sum())  # noqa: E731
        _, s, side, h = self._near(self.old, x, y)
        s *= length(self.new) / max(length(self.old), 1e-6)
        for p, q in zip(self.new, self.new[1:]):
            n = float(np.hypot(*(q - p)))
            if s <= n or q is self.new[-1] or (q == self.new[-1]).all():
                u = (q - p) / max(n, 1e-6)
                to = p + u * min(s, n) + np.array([u[1], -u[0]]) * side
                return (float(to[0]), float(to[1])), math.degrees(math.atan2(u[0], u[1]) - h)
            s -= n
        return (x, y), 0.0


def band(line, half: float) -> Print:
    """The ground a line covers, `half` to each side."""
    p, n = Print([]), int(math.ceil(half / CELL))
    disc = [(a, b) for a in range(-n, n + 1) for b in range(-n, n + 1) if math.hypot(a, b) * CELL <= half]
    for a, b in zip(line, line[1:]):
        for k in range(m := max(1, int(math.dist(a[:2], b[:2]) // (CELL / 2))), -1, -1):
            i, j = math.floor((a[0] + (b[0] - a[0]) * k / m) / CELL), math.floor((a[1] + (b[1] - a[1]) * k / m) / CELL)
            p.at |= {(i + x, j + y) for x, y in disc}
    p._box()
    p.lo, p.hi = -1e9, 1e9
    return p


def blocked(sc, w: Whole, line, half: float) -> list[str]:
    """What a body walking the line would walk into: a thing no way goes over or under. A loose one makes way and is not said."""
    core, out = band(line, max(half - CELL, CELL)), []
    for i, p in w.by.items():
        if i in w.ids or not solid(p) or p.get("kind") in GROWS or w.loose(i):
            continue
        s = shape(p)
        if (s.hi[:2] < core.box[0]).any() or (s.lo[:2] > core.box[1]).any():
            continue
        ii, jj = np.nonzero(~np.isnan(s.under))
        x, y = s.cell_xy(ii, jj)
        hit = 0
        for a, b, lo, hi in zip(x, y, s.under[ii, jj], s.top[ii, jj]):
            if (math.floor(a / CELL), math.floor(b / CELL)) in core.at and (g := sc.ground.height(float(a), float(b))) is not None and lo < g + 110 and hi > g + 45:
                hit += 1
        if hit > 6:
            out.append(i)
    return out


def _way(sc, name: str) -> dict:
    got = [p for p in sc.files.get("paths") or [] if p["id"] == name or p["id"].endswith(name) or p.get("name") == name]
    if len(got) != 1:
        raise No(f"{'no' if not got else 'more than one'} way {name}: {', '.join(p['id'] for p in sc.files.get('paths') or [])[:400] or 'the place has none of its own'}")
    return got[0]


def way(sc, do: str, name: str, line, by, width: float | None, style: str, also: list, but: list, why: str) -> Change:
    """A way of the place moved, added or taken away, with what stands along it."""
    c = Change(sc, why)
    was = None if do == "add" else _way(sc, name)
    if was and (was.get("kind") == "walkway" or was.get("style") == "boardwalk"):
        raise No("its boards are pieces of the place: move those by their ids, and the way goes with them")
    old = was["points"] if was else []
    if do == "move" and by:
        line = [[q[0] + by[0], q[1] + by[1]] for q in old]
    half = float(width or (was or {}).get("width") or 128.0) / 2
    w = Whole.__new__(Whole)
    Whole.__init__(w, sc, [])
    w.near = {i: shape(p) for i, p in w.by.items() if solid(p)}
    bend = Bend(old, line) if do == "move" else None

    def z(q):
        f = w.floor(q[0], q[1], sc.ground.height(q[0], q[1]) + 60)
        return [round(q[0], 1), round(q[1], 1), round(f, 1)]
    new = [next((list(p) for p in old if math.dist(p[:2], q[:2]) < 1), None) or z(q) for q in line] if line else []
    for end, link in ((0, (was or {}).get("from")), (-1, (was or {}).get("to"))):
        d = (sc.refs.get(link) or {}).get("door") or {}
        if new and d.get("arrival") and math.dist(new[end][:2], d["arrival"][:2]) > AT_DOOR:
            raise No(f"its end is at the door {link}, {d['arrival'][0]:.0f},{d['arrival'][1]:.0f}: the line starts or ends there")
    edge = half + VERGE
    ways = [p["points"] for p in sc.files.get("paths") or [] if p is not was and p.get("points")]

    def along(i) -> bool:
        """It stands along this way: by itself on the ground at its edge, and no nearer another way or a wall."""
        s = w.near[i]
        x, y = (float(v) for v in (s.lo[:2] + s.hi[:2]) / 2)
        run = np.array([q[:2] for q in old])
        far, s_ = Bend._near(run, x, y)[:2]
        if not 1 < s_ < float(np.hypot(*np.diff(run, axis=0).T).sum()) - 1:          # past its end: what the way leads to
            return False
        if i in but or float((s.hi - s.lo)[:2].max()) > BESIDE or far > edge or bend and not bend.beside(x, y, edge) or any(Bend._near(np.array([q[:2] for q in o]), x, y)[0] < far for o in ways):
            return False
        return w.stands(i) and not any(o != i and not w.loose(o) and float((t.hi - t.lo)[:2].max()) > BESIDE and gap(s, t) <= AGAINST for o, t in w.near.items() if not (t.lo[:2] > s.hi[:2] + AGAINST).any() and not (t.hi[:2] < s.lo[:2] - AGAINST).any())
    carried = [i for i in w.near if old and w.by[i].get("kind") != "door" and along(i)] + [i for i in also if i in w.near]
    group: dict[str, Whole] = {}
    for i in carried:
        if not any(i in g.ids for g in group.values()):
            group[i] = Whole(sc, [i], but=but)
    w.ids = {k: "along it" for g in group.values() for k in g.ids}
    w.print = band(bend.old if bend else old, half) if old else Print([])
    at = band(bend.new if bend else new, half) if new else None
    if at is not None:
        if hit := blocked(sc, w, (bend.new if bend else new), half):
            raise No(f"it would run into {', '.join(hit[:6])}")
    moved: dict = {}
    if do == "move":
        for i, g in group.items():
            s = w.near[i]
            x, y = (float(v) for v in (s.lo[:2] + s.hi[:2]) / 2)
            to, deg = bend.at(x, y)
            t = Turned([x, y], [to[0] - x, to[1] - y], deg)
            a, b = w.floor(x, y, float(s.lo[2]) + 12, but=w.ids), w.floor(*to, sc.ground.height(*to) + 60, but=w.ids)
            pose = poses(g, t, 0.0 if a is None or b is None else b - a)
            shapes = [shape(p) for p in posed_rows(sc, [{**sc.refs[k], **pose[k]} for k in pose]) if solid(p)]
            if any(bite(q, o) > 0 for q in shapes for k, o in w.near.items() if k not in w.ids and w.by[k].get("kind") not in GROWS):
                for k in g.ids:
                    c.drop(k)
                c.unpaint(set(g.ids))
                c._stock(set(g.ids))
                c.said.append(f"{i} has no room along the new line: taken out")
                continue
            moved |= pose
            for k, q in pose.items():
                c.op(op="ref.move", **moved_op(sc.refs[k], q, t, sc.space, set(g.ids)))
            for p, q in painted(sc.files, g, t):
                c.repaint(p, q)
        for p in sc.files.get("people") or []:
            q = copy.deepcopy(p)
            for a in [q.get("work"), *[s.get("at") for s in q.get("routine") or []]]:
                if a and not a.get("ref") and (a.get("space") or "exterior") == "exterior" and isinstance(a.get("pos"), list) and w.print.covers(*a["pos"][:2], 24):
                    to, _ = bend.at(*a["pos"][:2])
                    a["pos"] = z(to)
            for s in q.get("routine") or []:
                if s.get("route"):
                    s["route"] = [z(bend.at(*v[:2])[0])[:len(v)] if w.print.covers(*v[:2], 24) else v for v in s["route"]]
            if q != p:
                c.op(op="person.edit", person=q, before=copy.deepcopy(p))
                c.said.append(f"{p.get('name') or p['id']} walks the new line")
    elif do == "remove":        # its dressing goes with it; what the place itself has there stands
        for k in [k for k in w.ids if not (sc.refs[k].get("layout") or w.by.get(k, {}).get("kind") in GROWS or k in also)]:
            c.said.append(f"{k} stands beside it and stays")
            del w.ids[k]
        for k in w.ids:
            c.drop(k)
        c.unpaint(set(w.ids))
        c._stock(set(w.ids))
    if at is not None:
        ground = Print([])
        ground.__dict__.update(at.__dict__, lo=min(q[2] for q in new) - 60, hi=max(q[2] for q in new) + 130)
        got = in_the_way(sc, w, {}, ground)
        for i in got["plants"]:
            c.drop(i)
        for i in got["loose"]:
            c.aside(w, i, at)
        c.unpaint(set(got["plants"]))
    if do == "add":
        c.op(op="path.add", path={"id": name if name.startswith(sc.place_id) else f"{sc.place_id}.path.{name}", "kind": "path", "points": new, "width": half * 2, "style": style, "from": None, "to": None, "laid": why})
    elif do == "remove":
        c.op(op="path.remove", path=copy.deepcopy(was), before=copy.deepcopy(was))
    else:
        c.op(op="path.edit", path={**copy.deepcopy(was), "points": new, "width": half * 2}, before=copy.deepcopy(was))
    c.plants(w if old else None, at, was["id"] if was else name)
    c.said.insert(0, f"the way {(was or {}).get('name') or name} {'laid' if do == 'add' else 'taken away' if do == 'remove' else 'moved'}, with {len(w.ids)} things along it")
    return c


# ---- somebody who lives there ----------------------------------------------------------------------------------------

def person(place: str, do: str, name: str, room: str, to, turn: float, why: str) -> Change:
    """Somebody's spot moved, with every stop of their day that was at it; or somebody gone, with who they are, what they own and what they sell."""
    sc = scene(place, None if room == "exterior" else room)
    got = [p for p in sc.files.get("people") or [] if p["id"] == name or p["id"].endswith(name) or p.get("name") == name]
    if len(got) != 1:
        raise No(f"nobody of {place} is {name}")
    p, c = got[0], Change(sc, why)
    who = p.get("name") or p["id"]
    if do == "remove":
        if p.get("services"):
            raise No(f"{who} serves the place ({', '.join(str(s.get('kind')) for s in p['services'])}): give each to somebody else first (place-npcs)")
        quests = [f for f in (Path(__file__).resolve().parents[2] / "newworld/story/quests").rglob("*.json") if p["id"] in f.read_text()]
        if quests:
            raise No(f"{who} has a part in {', '.join(f.stem for f in quests[:3])}")
        c.op(op="person.remove", person=copy.deepcopy(p), before=copy.deepcopy(p))
        for r in (sc.files.get("identities") or {}).get("people") or []:
            if r["id"] == p["id"]:
                c.op(op="identity.remove", person=copy.deepcopy(r), before=copy.deepcopy(r))
        for k, table in (("possessions", "possessions"), ("trader", "traders")):
            for r in (sc.files.get("stock") or {}).get(table) or []:
                if r.get("person") == p["id"]:
                    c.op(op=f"stock.{k}.set", **{k: None, "before": copy.deepcopy(r)})
        c.said.append(f"{who} is gone, with who they are, what they own and what they sell; the bed and the home stand")
        return c
    work = p.get("work") or {}
    if work.get("ref") or not isinstance(work.get("pos"), list) or (work.get("space") or "exterior") != room:
        raise No(f"{who} works at {work.get('ref') or work.get('space')}, no open spot of {room}: move that piece, and they go with it")
    w = Whole(sc, [])
    w.near = {i: shape(q) for i, q in w.by.items() if solid(q) and not w.shell(q)}
    f = w.floor(*to[:2], (to[2] if len(to) > 2 else work["pos"][2]) + 60)
    if f is None:
        raise No("nothing to stand on there")
    for i, s in w.near.items():
        if (s.lo[:2] <= np.array(to[:2]) + 20).all() and (s.hi[:2] >= np.array(to[:2]) - 20).all() and s.lo[2] < f + 100 and s.hi[2] > f + 30:
            if (np.hypot(*(s.P[(s.P[:, 2] > f + 30) & (s.P[:, 2] < f + 100)][:, :2] - np.array(to[:2])).T) < 20).any():
                raise No(f"{i} stands there")
    q, was, n = copy.deepcopy(p), work["pos"], 0
    for a in [q.get("work"), *[s.get("at") for s in q.get("routine") or []]]:
        if a and not a.get("ref") and (a.get("space") or "exterior") == room and isinstance(a.get("pos"), list) and math.dist(a["pos"][:2], was[:2]) <= SHARED:
            a["pos"] = [round(to[0], 1), round(to[1], 1), round(f, 1)]
            n += 1
            if turn and a.get("facing") is not None:
                a["facing"] = round((a["facing"] + turn) % 360, 1)
    c.op(op="person.edit", person=q, before=copy.deepcopy(p))
    c.said.append(f"{who} stands {math.dist(to[:2], was[:2]) / 70:.1f} m over, at {n} times of the day")
    return c


# ---- what a hand moved in the scene ----------------------------------------------------------------------------------

def followed(sc, was: list[dict], clear_was: list[dict], why: str) -> Change:
    """What the hand's changes since the place was built (`was`: its rows as built) ask of the ground: the plants come back where a wall, a
    deck or a door stood, and are cleared where one stands now; the bare ground under a moved thing goes with it. A plant that a hand
    brought back or cleared itself stays so."""
    c, old, new = Change(sc, why), {r["id"]: r for r in was if not r.get("removed")}, sc.refs
    pose = lambda r: (r.get("base"), r.get("pos"), r.get("rot"), r.get("scale"))  # noqa: E731
    moved = [i for i in old.keys() | new.keys() if i not in old or i not in new or pose(old[i]) != pose(new[i]) or (old[i].get("door") or {}).get("arrival") != (new[i].get("door") or {}).get("arrival")]
    w = Whole(sc, [])
    w.near = {i: shape(p) for i, p in w.by.items() if solid(p)}

    def ground(rows: list[dict]) -> Print:
        at = Print([])
        for r in rows:
            p = sc.piece(r)
            if p is None or not solid(p) or p.get("kind") in GROWS or wide(p) <= BESIDE and (p.get("kind") in LOOSE or r.get("layout")):
                continue
            s = shape(p)
            g = sc.ground.height(*(float(v) for v in (s.lo[:2] + s.hi[:2]) / 2))
            if g is None or s.lo[2] > g + WALLS:
                continue
            one = Print([s], foot=max(g, float(s.lo[2])))
            at.at |= one.at
            at.lo, at.hi = min(at.lo, one.lo), max(at.hi, one.hi)
        at._box()
        doorways(rows, at)
        return at
    w.print, at = ground([old[i] for i in moved if i in old]), ground([new[i] for i in moved if i in new])
    w.ids = dict.fromkeys(moved, "moved by hand")
    said = {r.get("ref") or (r["base"], *r["pos"]) for r in clear_was}
    if w.print.box is not None:
        stood = {r.get("ref") or (r["base"], *r["pos"]) for r in clear_was}
        back = [r for r in grown_back(sc, w, at) if (r.get("ref") or (r["base"], *r["pos"])) in stood]
        if back:
            c.op(op="veg.restore", items=[copy.deepcopy(r) for r in back])
            c.said.append(f"{len(back)} plants of the world's come back where something stood")
    for r in cleared(sc, at, "what was moved", why):
        if r["ref"] not in said:
            c.ops.append({"space": sc.space, "call": "fault", "op": "veg.clear", "items": [r]})
    if n := sum(o["op"] == "veg.clear" for o in c.ops):
        c.said.append(f"{n} plants of the world's cleared where something stands now")
    for i in moved:
        if i in old and i in new and old[i].get("pos") != new[i].get("pos"):
            a, b = old[i], new[i]
            t = Turned(a["pos"], [b["pos"][0] - a["pos"][0], b["pos"][1] - a["pos"][1]], math.degrees((b.get("rot") or [0, 0, 0])[2] - (a.get("rot") or [0, 0, 0])[2]))
            for p in sc.files.get("paint") or []:
                if p.get("under") == i and p in (sc.files.get("paint_was") or sc.files["paint"]):
                    c.repaint(*next(q for q in painted({"paint": [p]}, w, t)))
    return c


def follow(place: str, why: str, places: Path) -> tuple[Change, list]:
    from tools.places import built
    rec = built.record(place, places)
    sc = scene(place, None)
    if rec is None:
        return Change(sc, why), []
    files = built.files_of(rec)
    sc.files = {**sc.files, "paint_was": built.rows_in(files.get("paint.jsonl"))}
    return followed(sc, built.rows_in(files.get("spaces/exterior/refs.jsonl")), built.rows_in(files.get("clear.jsonl")), why), []


def drop_rooms(place: str, rooms: list[str], places: Path) -> None:
    """The rooms nothing leads into any more: their folders, and their entries in the place's record."""
    import shutil
    from tools.places import hands
    pdir = places / place
    for s in rooms:
        shutil.rmtree(pdir / "spaces" / s)
    doc = json.loads((pdir / "place.json").read_text())

    def less(v):
        if isinstance(v, dict):
            return {k: less(x) for k, x in v.items() if k not in rooms}
        return [less(x) for x in v if not (isinstance(x, str) and x in rooms or isinstance(x, dict) and x.get("space") in rooms)] if isinstance(v, list) else v
    hands.write_json(pdir / "place.json", less(doc))


def main(argv: list[str]) -> int:
    from tools.places import built
    nums = lambda s: [float(v) for v in s.split(",")]  # noqa: E731
    ap = argparse.ArgumentParser(prog="python -m tools.places thing", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("do", choices=("what", "move", "remove", "add", "follow"))
    ap.add_argument("thing", nargs="?")
    ap.add_argument("--in", dest="room", metavar="ROOM")
    ap.add_argument("--to", type=nums)
    ap.add_argument("--by", type=nums)
    ap.add_argument("--line", type=lambda v: [nums(q) for q in v.split()])
    ap.add_argument("--width", type=float)
    ap.add_argument("--style", default="dirt")
    ap.add_argument("--turn", type=float, default=0.0)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--like")
    ap.add_argument("--base")
    ap.add_argument("--with", dest="also", default="")
    ap.add_argument("--without", default="")
    ap.add_argument("--rooms", action="store_true")
    ap.add_argument("--why", default="")
    ap.add_argument("--answers")
    ap.add_argument("--lead")
    ap.add_argument("--files", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args([x if not x.startswith("-") or x[:3] != "-0" and not x[1:2].isdigit() else f" {x}" for x in argv])
    if a.do != "what" and not a.why:
        ap.error("--why: who asked for it, and what for")
    if a.do == "follow":
        c, gone = follow(a.place, a.why, built.PLACES)
        if not c.ops:
            print(f"{a.place}: the ground is as what stands on it asks")
            return 0
        a.files = True
        return written(a, c, gone, built.PLACES, time.time())
    kind, _, name = (a.thing or "").partition(":")
    kind = kind if kind in ("way", "person") else ""
    if kind == "way" and a.do in ("move", "add") and not (a.line or a.by and a.do == "move") or kind == "person" and (a.do == "add" or a.do == "move" and not a.to):
        ap.error("a way: --line \"x,y x,y ...\" (move: or --by); a person: move --to, remove; somebody new is made by the skill place-npcs")
    if not kind and (a.do == "move" and not (a.to or a.by or a.turn) or a.do == "add" and not (a.to and (a.like or a.base))):
        ap.error("move: --to or --by, or --turn alone; add: --to with --like or --base")
    places, t0 = built.PLACES, time.time()
    was = built.unbuilt(a.place, places) if built.record(a.place, places) else []
    if was and a.do != "what" and not a.files and not a.dry:
        print(f"{a.place}: its files already say what is not built: {built.command(a.place, was)}, or --files")
        return 1
    try:
        try:
            sc = scene(a.place, a.room)
        except (KeyError, FileNotFoundError) as e:
            raise No(f"no such place or room: {str(e).strip(chr(39) + chr(34))}") from None
        if kind == "way":
            sees = lambda v: [i for x in v.split(",") if x for i in named(sc, x)]  # noqa: E731
            if a.do == "what":
                c = way(sc, "remove", name, None, None, None, "", sees(a.also), sees(a.without), "")
                print("\n".join([o["id"] for o in c.ops if o["op"] == "ref.remove"] + c.said))
                return 0
            c, gone = way(sc, a.do, name, a.line, a.by, a.width, a.style, sees(a.also), sees(a.without), a.why), []
            return written(a, c, gone, places, t0)
        if kind == "person":
            if a.do == "what":
                print("\n".join(person(a.place, "remove", name, a.room or "exterior", None, 0, "").said))
                return 0
            return written(a, person(a.place, a.do, name, a.room or "exterior", a.to, a.turn, a.why), [], places, t0)
        ids = lambda s: [i for x in s.split(",") if x for i in named(sc, x)]  # noqa: E731
        if a.do != "add" and not a.thing:
            raise No("say which thing: its id, or the last characters of it")
        w = Whole(sc, named(sc, a.like or a.thing), ids(a.also), ids(a.without)) if a.like or a.thing else None
        gone: list[str] = []
        if a.do == "what":
            for i, y in w.ids.items():
                print(f"{i}  {(w.by.get(i) or {}).get('edid') or sc.refs[i].get('kind')}: {y}")
            for i, y in w.left.items():
                print(f"stays: {i}  {(w.by.get(i) or {}).get('edid')}: {y}")
            print(f"{len(w.ids)} rows: {', '.join(w.told())}")
            return 0
        if a.do == "move":
            c = move(sc, w, a.to, a.by or (None if a.to else [0.0, 0.0]), a.turn, a.why)
        elif a.do == "remove":
            c, gone = remove(sc, w, a.why, a.rooms)
        else:
            c = add(sc, w, a.base, a.to, a.turn, a.scale, a.why)
    except No as e:
        print(f"{a.place}: not changed: {e}")
        return 1
    return written(a, c, gone, places, t0)


def written(a, c: Change, gone: list, places: Path, t0: float) -> int:
    """The change into the place's files, and from them into what is built."""
    from tools.places import built
    from tools.places.look import verbs
    print("\n".join(c.said))
    if a.dry:
        return 0
    got = verbs.write_agent_save(a.place, [c.ops], a.why, answers=a.answers, lead=a.lead)
    if got.get("warning"):
        print(got["warning"])
        return 1
    if gone:
        drop_rooms(a.place, gone, places)
        print(f"rooms taken out: {', '.join(gone)}")
    print(f"{got['ops']} rows of its files changed ({Path(got['save']).name}), {time.time() - t0:.0f} s; every other row as it was")
    if a.files or built.record(a.place, places) is None:
        return 0
    return built.main(["edit", a.place, "--changed", "--why", a.why])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
