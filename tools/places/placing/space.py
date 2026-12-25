"""A room as a place to put things: its scene, its survey, what stands in it, and the tests every proposal is
put to (does it rest, does it cut the room, does it share space with what stands there or with a box kept clear).

Lengths in metres, turns in degrees.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import clash
from .body import Body, Posed
from .geom import Rays, tris_in_box
from .survey import CELL, Survey

RADIUS, HEIGHT = 32 / 70, 128 / 70   # a person, as the kit measures one (review/headroom.py)
HEADWAY = HEIGHT + 0.10                # how high the lowest of a hanging thing is over floor a person walks
WAY = 40 / 70 + 0.04   # a walker's half-width and a margin, as the room's judge has it (interiors.BLOCK_NEAR)
UNDER = 0.1       # this share of a thing straight under another on the same floor: it stands in its leg room
SEAT = 0.035      # a foot this near the height the thing rests at is seated
DIP = 0.085       # the floor may fall this far under a part of a thing's bed (a gutter, a joint): the kit's band
REACH_UP, REACH_DOWN = 0.35, 0.6


@dataclass
class Kept:
    """A box of the room kept clear: where a person stands, a reserve nothing has filled, a view's eye."""
    id: str
    kind: str            # "person", "reserve", "access", "view", "way", "user", "door"
    centre: np.ndarray
    half: np.ndarray
    yaw: float = 0.0
    role: str | None = None
    key: str | None = None      # a reserve's own key (a role may be reserved more than once)
    of: str | None = None       # the thing whose user stands here

    def holds(self, tris) -> int:
        return tris_in_box(tris, self.centre, self.half - 1e-4, self.yaw)

    def near(self, lo, hi) -> bool:
        r = float(np.hypot(self.half[0], self.half[1]))
        return not (self.centre[0] - r > hi[0] or self.centre[0] + r < lo[0] or self.centre[1] - r > hi[1]
                    or self.centre[1] + r < lo[1] or self.centre[2] - self.half[2] > hi[2]
                    or self.centre[2] + self.half[2] < lo[2])


def person(name: str, p, kind: str = "person", of=None) -> Kept:
    return Kept(name, kind, np.array([p[0], p[1], p[2] + 0.03 + (HEIGHT - 0.06) / 2]),
                np.array([RADIUS, RADIUS, (HEIGHT - 0.06) / 2]), of=of)


def _ways(m: np.ndarray) -> np.ndarray:
    """The open floor a person's width passes through, each joined part with its number."""
    from scipy import ndimage
    return ndimage.label(ndimage.distance_transform_edt(m) * 0.05 >= RADIUS + 0.05)[0]      # the kit's walking mesh rounds a person's width up to its own cells


def _way_at(lab: np.ndarray, c, near: int = 9) -> int:
    """The part of the open floor at a spot, or the nearest within a step of it; 0 where there is none."""
    i0, j0 = max(int(c[0]) - near, 0), max(int(c[1]) - near, 0)
    w = lab[i0:int(c[0]) + near + 1, j0:int(c[1]) + near + 1]
    at = np.argwhere(w > 0)
    if not len(at):
        return 0
    n = at[np.argmin(((at + [i0, j0] - np.asarray(c)) ** 2).sum(1))]
    return int(w[n[0], n[1]])



class Space:
    def __init__(self, scene, survey: Survey | None = None, was: "Space | None" = None):
        """`was`: the same room as it was read before, with other things standing in it: its walls are surveyed once."""
        self.scene = scene
        from .scene import stairs
        self.stair_ends = {f"the {w} of {k}": [float(x) for x in v[n][:3]] for k, v in stairs(scene.programme).items() for w, n in (("foot", 0), ("head", -1))}
        # just inside each of its doors, and where its builder has them stand, a person stands: a part shut off from the way in is a room all the same
        inside = {f"in at {d['slot']}": [float(x) for x in d["arrival"][:3]] for d in scene.programme.get("doors") or []
                  if isinstance(d, dict) and d.get("slot") and d.get("arrival")}
        inside.update({f"at {q['id']}": [float(x) for x in q["at"][:3]] for q in scene.programme.get("spots") or []
                       if isinstance(q, dict) and q.get("kind") in ("stand", "area", "work", "person", "beast") and q.get("at")})
        marks = {**scene.marks, **self.stair_ends, **inside}
        if was is not None and survey is None and self._same_walls(was, marks):
            for k in ("survey", "fab", "fab_lo", "fab_hi", "fab_rays", "_cell", "_org", "_big", "_cells"):
                setattr(self, k, getattr(was, k))
            scene.fabric, scene.fabric_solid = was.scene.fabric, was.scene.fabric_solid
        else:
            self.survey = survey or Survey(scene.fabric, scene.fabric_solid, marks)
            fab = scene.fabric if scene.fabric_solid is None else np.concatenate((scene.fabric, scene.fabric_solid))
            self.fab = np.asarray(fab, float)
            self.fab_lo, self.fab_hi = (self.fab.min(1), self.fab.max(1)) if len(self.fab) else (np.zeros((0, 3)),) * 2
            self._buckets()
            self.fab_rays: Rays = self.survey.rays if len(self.fab) else Rays(self.fab)
        self.standing = {p.id: Posed(Body.measure(p.name, p.render), (0, 0, 0), 0.0, p.id) for p in scene.pieces}
        self._reached = self._ground = None
        self._panes = None
        self.fall = 0.0         # how steep a fall a thing may stand on, sunk to its lowest foot: none in a room
        self.kept: list[Kept] = []
        self.reserves: list[dict] = []
        self.uses: list[dict] = list(scene.programme.get("uses") or [])
        self.alias: dict = {}   # a face by a name a layout gives it: {name: Face}
        fl = [s for s in self.survey.surfaces if s.kind != "ledge"]
        self._floor_xyz = np.concatenate([np.column_stack((self.survey.centre(s.ij), s.zs)) for s in fl]) \
            if fl else np.zeros((0, 3))
        self._people()
        self.kept.extend(scene.kept)

    def _same_walls(self, was: "Space", marks: dict) -> bool:
        """The fabric of `was` triangle for triangle, and its people at the same spots: all a survey is read from."""
        def same(a, b):
            return a is b or (a is not None and b is not None and np.array_equal(a, b))
        return {k: [float(x) for x in v[:3]] for k, v in marks.items()} == was.survey.marks \
            and same(self.scene.fabric, was.scene.fabric) and same(self.scene.fabric_solid, was.scene.fabric_solid)

    def _buckets(self, cell: float = 1.0):
        """The fabric's triangles by the metre cells they reach into, so a thing asks only of those near it."""
        self._cell, self._org = cell, self.fab_lo.min(0) if len(self.fab) else np.zeros(3)
        i0 = np.floor((self.fab_lo - self._org) / cell).astype(int)
        i1 = np.floor((self.fab_hi - self._org) / cell).astype(int)
        big = (i1 - i0 + 1).prod(1) > 27
        self._big = np.flatnonzero(big)
        keys, idx = [], []
        small = np.flatnonzero(~big)
        for dx in range(3):
            for dy in range(3):
                for dz in range(3):
                    c = i0[small] + (dx, dy, dz)
                    ok = (c <= i1[small]).all(1)
                    keys.append(c[ok])
                    idx.append(small[ok])
        keys, idx = (np.concatenate(keys), np.concatenate(idx)) if keys else (np.zeros((0, 3), int), np.zeros(0, int))
        self._cells: dict = {}
        if len(keys):
            order = np.lexsort(keys.T[::-1])
            keys, idx = keys[order], idx[order]
            cut = np.flatnonzero((np.diff(keys, axis=0) != 0).any(1)) + 1
            for k, part in zip(keys[np.r_[0, cut]], np.split(idx, cut)):
                self._cells[tuple(int(v) for v in k)] = part

    def near(self, lo, hi) -> np.ndarray:
        """The fabric's triangles whose own boxes reach into the box lo..hi."""
        if not len(self.fab):
            return self.fab
        a = np.floor((np.asarray(lo) - self._org) / self._cell).astype(int)
        b = np.floor((np.asarray(hi) - self._org) / self._cell).astype(int)
        parts = [self._big]
        for i in range(a[0], b[0] + 1):
            for j in range(a[1], b[1] + 1):
                for k in range(a[2], b[2] + 1):
                    got = self._cells.get((i, j, k))
                    if got is not None:
                        parts.append(got)
        idx = np.unique(np.concatenate(parts))
        idx = idx[((self.fab_hi[idx] >= lo) & (self.fab_lo[idx] <= hi)).all(1)]
        return self.fab[idx]

    # ---- the boxes kept clear ----
    def _people(self):
        sc = self.scene
        checks = sc.programme.get("checks")
        spots = {"arrival": sc.marks["arrival"]} if "arrival" in sc.marks else {}
        spots.update({k: v for k, v in (checks.items() if checks is not None else sc.marks.items()) if k != "arrival"})
        self.checks = {k: [float(x) for x in v[:3]] for k, v in spots.items()}
        for name, p in self.checks.items():
            self.kept.append(person("kit: arrival" if name == "arrival" else f"kit: check {name}", p))
        for name, line in (sc.programme.get("routes") or {}).items():   # the ways its people walk
            for n, q in enumerate(line):
                self.kept.append(person(f"kit: route {name} {n}", q, "way"))
        for row in _reservations(sc):
            c = np.array([row["position"][0], row["position"][1], row["position"][2] + row["extent"][2] / 2])
            k = Kept("kit:" + row["role"], "reserve" if row["kind"] == "object" else "access", c,
                     np.array(row["extent"]) / 2, math.degrees(row["position"][3]), row["role"], row["id"])
            self.kept.append(k)
            self.reserves.append(dict(row, kept=k))
        for d in sc.doors:   # a doorway, from the door to its walk-through point: nothing of ours stands in it
            o, s = np.asarray(d["at"][:2]), np.asarray(d["step"])
            deep = float(np.linalg.norm(s - o))
            if deep > 0.05:
                yaw = math.degrees(math.atan2(s[1] - o[1], s[0] - o[0]))
                self.kept.append(Kept(f"the doorway of door {d['id'].split('.')[-1]}", "door",
                                      np.array([(o[0] + s[0]) / 2, (o[1] + s[1]) / 2, d["at"][2] + 1.0]),
                                      np.array([deep / 2, min(max(d["width"], 0.8), 1.0) / 2, 0.95]), yaw))      # the leaf with its frame is wider than the way
        for name, v in (sc.programme.get("views") or {}).items():   # the kit judges the room from these eyes
            eye = v[0]
            h = self.heights(np.array([[eye[0], eye[1]]]), eye[2] - 1.3)[0]
            if np.isfinite(h):
                top = eye[2] + 0.15
                low = max(h, eye[2] - 0.55)      # what stands well under an eye is looked over
                self.kept.append(Kept(f"kit: view {name}", "view", np.array([eye[0], eye[1], (low + top) / 2]),
                                      np.array([0.15, 0.15, (top - low) / 2])))

    def name_faces(self, faces: dict) -> list:
        """A layout's own names for walls, each given where it runs (a, b, the bearing it looks): the wall along
        that line as it stands now, whatever faces the survey reads it as. Returns the names with no floor of the
        room before them."""
        from .survey import Face
        lost = []
        for name, o in (faces or {}).items():
            a, b = np.asarray(o["a"][:2], float), np.asarray(o["b"][:2], float)
            look = math.radians(float(o["looks"]))
            into = np.array([math.sin(look), math.cos(look)])
            if float((b - a) @ np.array([-into[1], into[0]])) > 0:   # a to b runs clockwise seen from the room
                a, b = b, a
            mid = (a + b) / 2 + into * 0.3
            _sid, z = self.survey.floor_at(float(mid[0]), float(mid[1]), o.get("floor"), 0.6)
            if z is None:
                lost.append(name)
                continue
            self.alias[name] = Face(id=name, label=name, surface="", a=(float(a[0]), float(a[1])),
                                    b=(float(b[0]), float(b[1])), into=(float(into[0]), float(into[1])), floor=z,
                                    length=float(np.linalg.norm(b - a)), height=0.0, tall=True, low=False, relief=0.0)
        return lost

    # ---- named points ----
    def datum(self, name: str, placed: dict | None = None):
        """A named point of the room, of a piece standing in it or of a thing already placed: [x, y, z]."""
        if isinstance(name, (list, tuple)):
            return [float(v) for v in name]
        name = str(name)
        if placed and name in placed:
            return [float(v) for v in placed[name].at]
        st = self.scene.piece(name)
        if st is not None:
            lo, hi = self.standing[st.id].box()
            return [float((lo[0] + hi[0]) / 2), float((lo[1] + hi[1]) / 2), float(lo[2])]
        sv = self.survey
        f = self.alias.get(name) or next((f for f in sv.faces if name in (f.label, f.id)), None)
        if f is not None:
            return [f.mid[0], f.mid[1], f.floor]
        marks = self.checks
        if name in ("arrival", "door") and "arrival" in marks:
            return list(marks["arrival"])
        if name == "centre":
            fl = [s for s in sv.surfaces if s.kind == "floor"]
            if fl:
                big = max(fl, key=lambda s: s.area)
                c = sv.centre(big.ij.mean(0))
                return [float(c[0]), float(c[1]), big.z]
        kind, _, key = name.partition(":")
        if kind == "check" and key in marks:
            return list(marks[key])
        if kind == "kit":
            q = next((q for q in self.reserves if q["role"] == key), None)
            if q:
                return [float(v) for v in q["position"][:3]]
        if kind == "use":      # where the room's builder says a use happens (docs/design/rooms-for-furnishing.md)
            u = next((u for u in self.uses if u["use"] == key), None)
            if u:
                return [float(v) for v in u["at"][:3]]
        if kind == "view" and key in (self.scene.programme.get("views") or {}):
            v = self.scene.programme["views"][key][0]
            return [float(v[0]), float(v[1]), float(v[2]) - 1.5]
        return None

    def datums(self) -> dict:
        out = {"arrival": 1, "centre": 1}
        out.update({f"check:{k}": 1 for k in self.checks if k != "arrival"})
        out.update({f"kit:{q['role']}": 1 for q in self.reserves})
        out.update({f"use:{u['use']}": 1 for u in self.uses})
        out.update({f"view:{k}": 1 for k in (self.scene.programme.get("views") or {})})
        return sorted(out)

    # ---- support ----
    def heights(self, xy, z, up: float = REACH_UP, down: float = REACH_DOWN, on: Posed | None = None) -> np.ndarray:
        """The height of what is under each plan point, looked for from `up` over z to `down` under it: the room's
        fabric, or one thing's own triangles when `on` gives it. nan where nothing is."""
        xy = np.asarray(xy, float).reshape(-1, 2)
        zz = np.broadcast_to(np.asarray(z, float), (len(xy),))
        o = np.column_stack((xy, zz + up))
        t, _, _ = (on.rays() if on is not None else self.fab_rays).cast(o, (0.0, 0.0, -1.0), up + down)
        return np.where(np.isfinite(t), zz + up - t, np.nan)

    def rest(self, p: Posed, z: float, on: Posed | None = None, up: float = REACH_UP, down: float = REACH_DOWN):
        """Where the thing rests when set down about height z: (the height its own origin takes, None) or
        (None, why). Its feet are read one by one, a flat underside by its quarters, as the kit's bearing test
        reads a reserve (review/bearing.py), on the thing's own contact patches."""
        b = p.body
        feet = p.feet()
        h = self.heights(feet[:, :2], z, up, down, on)
        got = np.isfinite(h)
        if not got.any():
            return None, "nothing under it"
        if b.flat or b.soft:   # a rug, scattered hay, a sack: it lies as what is under it lies
            if got.mean() < 0.6:
                return None, f"floor under {got.mean():.0%} of it"
            return float(np.nanpercentile(h, 50 if b.flat else 80)) - b.bed_z + 0.004, None
        # the highest level that bears it: a loaf in a basket rests on the basket's floor, not on the rim a few of
        # its points are over (whether the rim then cuts it is the clash test's to say)
        best = None
        top = float(np.nanmax(h))
        for _ in range(8):
            z, why, share = self._bears(b, h, got, top, on is not None)
            if z is not None:
                return z, None
            if best is None or share > best[0]:
                best = (share, why)
            under = h[got & (h < top - (DIP if on is not None else SEAT))]      # a pole's end under one foot is no floor for four
            if not len(under):
                break
            top = float(under.max())
            if on is None and (h[got] > top + 0.01).mean() > 0.2:       # and half its feet sunk in is no rest either
                break
        if self.fall and got.all() and on is None:      # open ground falls: what is heavy settles to its lowest foot
            if float(np.ptp(h)) <= self.sunk(p):
                return float(h.min()) - b.bed_z + 0.003, None
        return None, best[1]

    def foot(self, xy, z: float) -> float:
        """The height of the floor at a plan point near a wall whose foot is read at `z`: open ground falls along it."""
        g = getattr(self, "ground", None)
        if g is None or not self.fall:
            return z
        here = np.asarray(xy, float)[:2] + 0.05 * np.stack(np.meshgrid(range(-3, 4), range(-3, 4)), -1).reshape(-1, 2)
        at = g.level(here)
        return at if at > -1e8 and abs(at - z) < 2.5 else z

    def sunk(self, p: Posed) -> float:
        """How far the high side of a thing may go into ground that falls under it, its low side standing."""
        return min(self.fall * float(np.linalg.norm(np.ptp(p.feet()[:, :2], axis=0))), 0.15) if self.fall else 0.0

    def _bears(self, b, h, got, top, on_thing: bool = False):
        """Whether the level `top` bears the thing: (the height its origin takes, None, share) or (None, why,
        the share of it borne). On a thing's top a small thing rests on the top's high points (a plate on a
        crate's braces); on the floor each quarter of it, or each foot, must be seated."""
        present = got & (h >= top - DIP)
        seated = got & (h >= top - SEAT)
        share = float(present.mean())
        what = "its top" if on_thing else "the floor"
        if b.slab:
            if share < 0.79:
                return None, f"{what} is under {share:.0%} of its underside", share
            loc = b.feet - (b.lo[:2] + b.hi[:2]) / 2
            for sx in (-1, 1):
                for sy in (-1, 1):
                    q = (loc[:, 0] * sx >= 0) & (loc[:, 1] * sy >= 0)
                    if q.any() and present[q].mean() < 0.58:
                        return None, "one corner of it is over nothing", share
                    if q.any() and not on_thing and seated[q].mean() < 0.3:
                        return None, f"{what} under it is not level (it varies " \
                            f"{top - float(np.nanmin(h[got])):.2f} m)", share
        else:
            for k in np.unique(b.foot):
                q = b.foot == k
                if seated[q].mean() < 0.5:
                    return None, "a foot of it is over nothing" if not present[q].any() \
                        else f"a foot of it hangs {top - float(np.nanmax(h[q])):.2f} m over {what}", share
        return top - b.bed_z + 0.003, None, share

    # ---- clear of the room ----
    def cuts(self, p: Posed, floor: bool = True, against=(), niche: bool = False, drawn: bool = False) -> str | None:
        """What of the room's own fabric the thing shares space with, in words, or None. `floor`: it stands on
        what is under it, which is not counted. `against`: [(point, into)] wall planes it is set to, whose own
        surface is not counted. `drawn`: its place was worked out on the drawn triangles, which alone judge it: the
        survey's cells are too coarse for a flat thing on a wall that runs aslant to them."""
        lo, hi = p.box()
        fl = lo[2] + (0.04 if drawn else 0.02) + self.sunk(p) if floor else None      # a lashing or a board's end under one foot is stood on
        if p.body.soft:
            return None if self.in_room(p) else "it would lie within the room's own fabric"
        if clash.through(p.tris(), self.fab_rays, floor=fl):
            return "the room's own fabric crosses it"
        f = self.near(np.array([lo[0], lo[1], lo[2] if fl is None else fl]), hi)
        if len(f) and clash.through(f, p.rays(), floor=fl):
            return "the room's own fabric crosses it"
        if not niche and not self.in_room(p):        # in a recess of the wall no floor is seen
            return "it would stand within the room's own fabric (no floor of the room is seen from it)"
        if drawn:
            return None
        pts = p.points()
        c0, half = (lo + hi) / 2, ((hi - lo) / 2).clip(1e-6)
        core = c0 + (pts - c0) * ((half - 0.07).clip(0.0) / half)
        if floor:
            core = core[core[:, 2] > lo[2] + 0.05 + self.sunk(p)]
        for q, into in against:
            core = core[(core[:, :2] - np.asarray(q)[:2]) @ np.asarray(into) > 0.06]
        sv = self.survey
        c = np.floor((core - sv.lo) / CELL).astype(int)
        ok = ((c >= 0) & (c < np.array(sv.shape))).all(1)
        if ok.any() and sv.fab[c[ok, 0], c[ok, 1], c[ok, 2]].any():
            return "the room itself stands there"
        return None

    def in_room(self, p: Posed) -> bool:
        """Whether the thing stands in the room's own air: from its middle, the air over a floor cell near it is
        seen with none of the room's fabric between (a spot inside a pier or behind a wall sees none)."""
        if not len(self._floor_xyz):
            return True
        lo, hi = p.box()
        c = (lo + hi) / 2
        cells = self._floor_xyz[np.abs(self._floor_xyz[:, 2] - lo[2]) <= max(2.5, hi[2] - lo[2])]      # its own storey's, however much of the next lies nearer in plan
        if not len(cells):
            return True
        d2 = ((cells[:, :2] - c[:2]) ** 2).sum(1)
        near = np.argpartition(d2, 5)[:6] if len(cells) > 6 else np.arange(len(cells))
        cells = cells[near]
        to = np.column_stack((cells[:, :2], np.maximum(cells[:, 2] + 0.3, c[2])))
        d = to - c
        ln = np.linalg.norm(d, axis=1)
        if (ln < 0.03).any():
            return True
        t, _, _ = self.fab_rays.cast(np.tile(c, (len(to), 1)), d / ln[:, None], 1e9)
        return bool((t >= ln - 0.01).any())

    def low_over_way(self, p: Posed, placed: dict) -> str | None:
        """A hanging thing a walker's head would meet: the lowest of it less than a person's height and a hand over
        open floor. Over what stands higher than the knee (a table, a chest) it may hang as low as it likes, for
        nobody walks there. Read by dropping from the thing's own low points."""
        pts = p.points()
        pts = pts[pts[:, 2] <= pts[:, 2].min() + 0.5]
        fl = self.heights(pts[:, :2], pts[:, 2], 0.0, 4.0)
        low = np.isfinite(fl) & (pts[:, 2] - fl < HEADWAY)
        if low.any():       # over ground reached on foot: a beam or a high shelf just under it is no floor
            at = np.flatnonzero(low)
            at = at[np.linspace(0, len(at) - 1, min(len(at), 80)).astype(int)]
            low = np.zeros(len(pts), bool)
            for i in at:
                sid = self.survey.floor_at(pts[i, 0], pts[i, 1], fl[i], 0.12)[0]
                low[i] = sid is not None and self._foot(sid)
        if not low.any():
            return None
        q, fl = pts[low], fl[low]
        open_ = np.ones(len(q), bool)
        lo, hi = q.min(0), q.max(0)
        for b in (*placed.values(), *self.standing.values()):
            blo, bhi = b.box()
            if b.body.flat or (blo[:2] > hi[:2]).any() or (bhi[:2] < lo[:2]).any() or blo[2] > hi[2]:
                continue
            top = self.heights(q[:, :2], q[:, 2], 0.0, 4.0, on=b)
            open_ &= ~(np.isfinite(top) & (top - fl >= 0.4))
        if open_.mean() * len(q) < 2:
            return None
        return f"it would hang {float((q[open_][:, 2] - fl[open_]).min()):.2f} m over floor people walk, and a head needs {HEADWAY:.2f} m"

    def _foot(self, sid) -> bool:
        if self._reached is None:
            self._reached = {k: s.reached for s in self.survey.surfaces for k in (s.id, id(s))}
        return bool(self._reached.get(sid if isinstance(sid, str) else id(sid)))

    def shuts_off(self, placed: list, users=()) -> str | None:
        """The spot a person must reach that these things standing on the floor would shut off from the way in, or
        None: the open floor is what a person's own width passes through, read from the things' real low points. The
        kit's walking check proves the finished room; this is asked of each thing as it is put down."""
        if self._ground is None:
            self._ground = []
            spots = {**self.checks, **self.stair_ends, **{"kit:" + q["role"]: q["position"][:3] for q in self.reserves if q["kind"] != "object"}}
            for s in self.survey.surfaces:
                if s.kind != "floor" or s.area < 3:
                    continue
                org = s.ij.min(0) - 1
                m = np.zeros(tuple(s.ij.max(0) - org + 2), bool)
                m[s.ij[:, 0] - org[0], s.ij[:, 1] - org[1]] = s.stood
                here = {k: np.array(self.survey.cell(v)) - org for k, v in spots.items() if abs(v[2] - s.z) < 0.4}
                if "arrival" not in here and here:      # an upper floor is come to by its stair, as its spots are joined now
                    here = dict(sorted(here.items()))
                g = dict(z=float(s.z), org=org, m=m, spots=here)
                lab = _ways(m)
                at = {k: _way_at(lab, c) for k, c in here.items()}
                start = at.get("arrival") or next((v for v in at.values() if v), 0)
                g["spots"] = {k: c for k, c in here.items() if start and at[k] == start}
                self._ground.append(g)
        for g in self._ground:
            if not g["spots"]:
                continue
            m = g["m"].copy()
            for p in placed:
                q = p.points()
                q = q[(q[:, 2] > g["z"] + 0.08) & (q[:, 2] < g["z"] + 1.0)]
                if len(q):
                    c = self.survey.cell(q) - g["org"]
                    c = c[((c >= 0) & (c < m.shape)).all(1)]
                    m[c[:, 0], c[:, 1]] = False
            lab = _ways(m)
            spots = dict(g["spots"], **{f"where {u.of}'s user stands": np.array(self.survey.cell(u.centre)) - g["org"]
                                        for u in users if abs(u.centre[2] - u.half[2] - g["z"]) < 0.4})
            at = {k: _way_at(lab, c) for k, c in spots.items()}
            start = at.get("arrival") or next((at[k] for k in g["spots"] if at[k]), 0)
            sat = [p.at[:2] for p in placed if p.body.seat]      # where a seat stands is come to as its user comes, which `users` has
            for k, v in at.items():
                if (v != start or not v) and not any(
                        k in g["spots"] and np.hypot(*(self.survey.cell(np.array([*q, g["z"]]))[:2] - g["org"] - g["spots"][k])) < 3 for q in sat):
                    return k
        return None

    def before_panes(self, pts, into, limit: float = 0.5) -> bool:
        """Whether a window's panes are behind any real part of what these points of its back cover."""
        m = self.scene.panes
        if m is None or not m.any() or not len(pts):
            return False
        if self._panes is None:
            self._panes = Rays(np.asarray(self.scene.fabric, float)[m])
        t, _, _ = self._panes.cast(pts, (-into[0], -into[1], 0.0), limit)
        return bool(np.isfinite(t).mean() > 0.03)

    def in_way(self, p: Posed) -> str | None:
        """The way a walker must go that the thing stands in, as the room's judge reads it (interiors.blocking:
        its real triangles within a walker's half-width of the way), or None."""
        ways = self.scene.ways
        if not ways:
            return None
        pts = p.points()
        for label, a, b, z in ways:
            q = pts[(pts[:, 2] > z - 24 / 70) & (pts[:, 2] < z + 180 / 70)]
            if not len(q):
                continue
            a, b = np.asarray(a, float), np.asarray(b, float)
            ab = b - a
            den = float(ab @ ab)
            u = np.clip(((q[:, :2] - a) @ ab) / den, 0.0, 1.0) if den > 1e-9 else np.zeros(len(q))
            d = np.linalg.norm(q[:, :2] - (a + u[:, None] * ab), axis=1)
            if float(d.min()) <= WAY:
                return label
        return None

    def meets_standing(self, p: Posed, skip=(), floor: bool = True):
        """A piece that already stands in the room and shares space with the thing, or has it under or over it
        where both stand on one floor: (its name, how), or None."""
        lo, hi = p.box()
        for sid, st in self.standing.items():
            if sid in skip:
                continue
            slo, shi = st.box()
            if (slo[:2] > hi[:2]).any() or (shi[:2] < lo[:2]).any():
                continue
            either = p.body.soft or st.body.soft
            got = None if (slo > hi).any() or (shi < lo).any() else clash.meets(p, st, soft=either)
            if got:
                return f"{sid.split('.')[-1]} ({st.body.name})", got[0]
            if floor and not either and not p.body.flat and not st.body.flat and abs(slo[2] - lo[2]) < 0.15 \
                    and clash.shadow(p, st) > UNDER:
                return f"{sid.split('.')[-1]} ({st.body.name})", "under"
        return None

    def floor_before(self, xy, into, z: float, far: float = 4.0) -> float:
        """How deep the floor runs out from a wall's foot at a point of it, along `into`."""
        deep, s, z0 = 0.0, 0.05, None
        while s <= far:
            _sid, zz = self.survey.floor_at(float(xy[0] + into[0] * s), float(xy[1] + into[1] * s), z, 0.25)
            if (zz is None and s > 0.2) or (zz is not None and z0 is not None and abs(zz - z0) > 0.05):
                break   # the floor ends, or steps (a kerb, a gutter)
            if zz is not None:
                deep, z0 = s, zz if z0 is None else z0
            s += 0.05
        return deep

    def kept_hit(self, p: Posed, allow=()):
        """A box kept clear that the thing reaches into, or None. `allow`: ids it may share space with. A mat keeps
        nobody out: it lies under whoever stands there."""
        if p.body.flat:
            return None
        lo, hi = p.box()
        t = p.tris()
        for k in self.kept:
            if k.id in allow or (k.key and k.key in allow) or not k.near(lo, hi):
                continue
            if k.holds_body(p.body, p.at, p.yaw) if hasattr(k, "holds_body") else k.holds(t):
                return k
        return None


def _reservations(sc) -> list:
    """Every reserve the room's programme holds, whichever way the kit writes it (reserves with their access,
    reserve, objects), each with the kit's own id, its kind and its sill lift (review/clearance.reservations)."""
    prog = sc.programme or {}
    if not any(prog.get(k) for k in ("reserves", "reserve", "objects")):
        return []
    from . import scene as scene_mod
    work = sc.work
    if work is None:
        from tools.places import layout
        work, _ = layout.kit_python()
    here = __import__("os").getcwd()
    C, _ = scene_mod.kit(work)
    __import__("os").chdir(here)
    return C.reservations(prog)
