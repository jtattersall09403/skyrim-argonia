"""The walls of a room people fit out, composed bay by bay (docs/research/new-art/wall-dressing.md; Skyrim's own walls in
newworld/sources/life/skyrim_walls.json). A bay is a stretch of flat wall between its posts, windows, doors and corners, read from the
real triangles. At its foot stands what the room still wants of stores and shelves: large pieces on the bay's middle, small ones in a
corner or beside what stands there already. Over it hangs one thing or one group, on the middle of the furniture under it or of the
bay, wide enough for its place; the wall a visitor sees first gets the best. Free floor is found first (Ground), so nothing is stood in
a way. What a builder hung only to be looked at is set by the same rules on the wall he hung it on."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .fuller import MIDDLE, said, to_hang, words

STEP = 0.1            # m between two readings along a wall and up it
FLAT = 0.05           # m: a wall that wanders no more than this takes a flat thing
BEFORE = 0.55         # m before the wall its face is read from
BAND = (1.25, 1.85)   # m over the floor: where a hanging's middle part is; a bay is flat there
LEAST = 0.45          # m: less wall than this is left bare
EYE = 1.65            # m: the middle of what hangs with nothing under it: between a gallery's 1.45 and the 1.9 of Skyrim's own pelts and plaques
SHOWN = 30            # m2 of floor to each thing hung only to be looked at: Skyrim's walls are filled by what stands at them and by shelves
OVER = 0.28           # m from the top of a piece to what hangs over it: what lies on the piece stays clear of it
WIDE = (0.5, 0.8)     # a hanging's width to what it is centred on, where a choice is had; best at BEST
BEST = 0.68
LONE = 0.2            # a single hanging narrower than this part of a wall over 3 m is not hung
GAP = 0.07            # m between the pieces of a group
SAME = 2              # of one word in one room; STORES may be three
STORES = ("store barrel", "crate", "sack", "tied sack", "deep basket")
GOODS_KINDS = ("shop", "inn", "store", "works", "guard", "hold", "wreck", "cellar", "shed", "jail", "mine")      # rooms goods are kept in
MORE = 40                # m2 of floor for one more of each word in a room of goods, twice that in any other: a great room holds more barrels than a small one
SHOW = ("painting", "tapestry", "small hanging", "mirror", "woven panel", "woven star", "feather hanging", "flat basket", "wall map")
CELL = 0.05
SHUT = 6                 # cells of a thing's ground on a way or in a doorway: more than the proof's own shift puts right
SET_BACK = 0.35          # m: a wall over its dado stands no further back than this from the dado's face
MARGIN = 0.03         # over the middle of its kind, as a share of floor and of wall: what the proof takes out again
REACH = 0.45          # m from a wall: what is there uses it (density.NEAR)


# ---- the floor
class Ground:
    """The floor of each level, what is taken of it, and whether every spot people use is still come to when one more thing stands."""

    def __init__(self, sp, room):
        from .space import WAY, _way_at, _ways
        self.sp, self.ways, self.way_at = sp, _ways, _way_at
        sp.shuts_off([])          # reads the levels
        self.levels = []
        for g in sp._ground:
            self.levels.append(dict(z=g["z"], org=g["org"], floor=g["m"], taken=np.zeros(g["m"].shape, bool), high=np.zeros(g["m"].shape, bool), no=np.zeros(g["m"].shape, bool), shut=np.zeros(g["m"].shape, bool), spots=dict(g["spots"])))
        for k in sp.kept:
            for lv in self.levels:
                if k.kind != "reserve" and k.centre[2] - k.half[2] < lv["z"] + 1.0 and k.centre[2] + k.half[2] > lv["z"] + 0.1:
                    a = np.radians(k.yaw)
                    c, s = np.cos(a), np.sin(a)
                    box = self.cells(lv, [[k.centre[0] + x * k.half[0] * c - y * k.half[1] * s, k.centre[1] + x * k.half[0] * s + y * k.half[1] * c] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    lv["no"] |= box
                    if k.kind not in ("access", "view"):
                        lv["shut"] |= box
        for _label, a, b, z in sp.scene.ways:          # a stair's foot and head, a doorway: what the proof keeps clear of furniture (Space.in_way)
            for lv in self.levels:
                if abs(lv["z"] - z) < 0.4:
                    way = self.near(lv, a, b, WAY)
                    lv["no"] |= way
                    lv["shut"] |= way
        for t in room.things.values():
            self.stand(t, person=True)

    def near(self, lv, a, b, r: float) -> np.ndarray:
        """The cells of a level within `r` of the line from a to b in plan."""
        i, j = np.indices(lv["floor"].shape)
        q = np.stack([i, j], -1) * CELL + CELL / 2 + (np.asarray(lv["org"]) * CELL + self.sp.survey.lo[:2])
        a, d = np.asarray(a[:2], float), np.asarray(b[:2], float) - np.asarray(a[:2], float)
        u = np.clip(((q - a) @ d) / max(float(d @ d), 1e-9), 0.0, 1.0)
        return np.linalg.norm(q - a - u[..., None] * d, axis=-1) <= r

    def cells(self, lv, ring) -> np.ndarray:
        """The cells of a level under a plan outline."""
        from PIL import Image, ImageDraw
        h = lv["floor"].shape
        q = (np.asarray(ring, float)[:, :2] - self.sp.survey.lo[:2]) / CELL - lv["org"]
        im = Image.new("1", (h[1], h[0]))
        if len(q) > 2:
            ImageDraw.Draw(im).polygon([(float(y - 0.5), float(x - 0.5)) for x, y in q], fill=1)
        return np.array(im)

    def at(self, z):
        return min(self.levels, key=lambda lv: abs(lv["z"] - z), default=None)

    def under(self, lv, t, low: float = 0.05, high: float = 1.6) -> np.ndarray:
        got = np.zeros(lv["floor"].shape, bool)
        for lo, hi, outs in t.layers():
            if hi > lv["z"] + low and lo < lv["z"] + high:
                for o in outs:
                    got |= self.cells(lv, o)
        return got

    def user(self, lv, t):
        """The middle of the floor where whoever uses a thing stands, or None where nobody does."""
        if t.piece["kind"] not in ("container", "shelf", "station", "table"):
            return None
        from .gives import _before
        c = _before(t).centroid
        return np.array(self.sp.survey.cell(np.array([c.x, c.y, lv["z"]])))[:2] - lv["org"]

    def stand(self, t, person: bool = False) -> None:
        lv = self.at(t.pose[2])
        if lv is not None and t.on is None and t.piece["kind"] == "hung":
            lv = max((q for q in self.levels if q["z"] < t.pose[2]), key=lambda q: q["z"], default=lv)
            lv["high"] |= self.under(lv, t, 0.05, 2.4)
        if lv is None or t.on is not None or t.piece["kind"] in ("hung", "over", "rug", "small") or abs(lv["z"] - t.pose[2]) > 0.4:
            return
        c = self.under(lv, t)
        if person and int((c & lv["shut"]).sum()) >= SHUT:       # the proof will not leave it there: its ground is still to be filled
            return
        lv["taken"] |= c
        u = self.user(lv, t)
        if u is not None:
            lab = self.ways(lv["floor"] & ~lv["taken"])
            start = self.start(lab, lv)
            if start and self.way_at(lab, u) == start:
                lv["spots"][f"user of {t.id}"] = u
                if person and t.piece["kind"] != "table":
                    from .gives import _before
                    lv["no"] |= self.cells(lv, np.array(_before(t).exterior.coords))

    def full(self, faces: list) -> tuple[float, float]:
        """(how much of the floor is covered, how much of the walls is used), as density reads a finished room."""
        from scipy import ndimage
        cov = [int((ndimage.binary_closing(lv["taken"]) & lv["floor"]).sum()) for lv in self.levels]
        near = {id(lv): ndimage.distance_transform_edt(~(lv["taken"] | lv["high"])) * CELL < REACH for lv in self.levels}
        n = used = 0
        for f in faces:
            lv = self.at(f.floor)
            us = np.arange(CELL, f.length, 0.1)
            p = np.asarray(f.a, float) + np.outer(us, f.tan) + np.asarray(f.into, float) * 0.05
            c = np.floor((p - self.sp.survey.lo[:2]) / CELL).astype(int) - lv["org"]
            c = c[((c >= 0) & (c < lv["floor"].shape)).all(1)]
            n += len(c)
            used += int(near[id(lv)][c[:, 0], c[:, 1]].sum())
        return sum(cov) / max(1, sum(int(lv["floor"].sum()) for lv in self.levels)), used / max(1, n)

    def start(self, lab, lv) -> int:
        at = {k: self.way_at(lab, c) for k, c in lv["spots"].items()}
        return at.get("arrival") or next((v for v in at.values() if v), 0)

    def open(self, lv) -> list:
        """The spots come to as the floor stands now: one a narrow step already parts from the rest is not laid to what comes next."""
        now = int(lv["taken"].sum())
        if lv.get("open", (None,))[0] != (now, len(lv["spots"])):
            lab = self.ways(lv["floor"] & ~lv["taken"])
            start = self.start(lab, lv)
            lv["open"] = ((now, len(lv["spots"])), [k for k, c in lv["spots"].items() if start and self.way_at(lab, c) == start])
        return lv["open"][1]

    def in_the_way(self, t) -> bool:
        """Whether a hung thing deep enough to walk into, a shelf, is over a way."""
        lv = max((q for q in self.levels if q["z"] < t.pose[2]), key=lambda q: q["z"], default=None)
        return lv is not None and min(t.piece["size"][:2]) > 0.12 and bool((self.under(lv, t) & lv["shut"]).any())

    def reached(self, lv, t, c) -> bool:
        """Whether a person has room to stand and open it, where the proof stands him (Proposal._user_spot, `reach`): before its front,
        or a step to either side of its middle."""
        from .space import RADIUS
        q = np.concatenate([o for _l, _h, outs in t.layers() for o in outs])[:, :2]
        lo, hi = q.min(0), q.max(0)
        f = np.asarray(t.way(t.piece["front"]), float)[:2]
        half = (hi - lo)[0 if abs(f[0]) > abs(f[1]) else 1] / 2
        bare = lv["floor"] & ~lv["taken"] & ~c
        for s in (0.0, 0.12, -0.12, 0.24, -0.24):
            at = (lo + hi) / 2 + f * (half + RADIUS + 0.06) + np.array([-f[1], f[0]]) * s
            a, b = (np.floor((at + d * (RADIUS - 0.01) - self.sp.survey.lo[:2]) / CELL).astype(int) - lv["org"] for d in (-1, 1))
            if (a >= 0).all() and (b < lv["floor"].shape).all() and bare[a[0]:b[0] + 1, a[1]:b[1] + 1].mean() > 0.97:
                return True
        return False

    def takes(self, t) -> bool:
        """Whether the thing stands on bare floor of the room, in nobody's place, with every spot still come to and its own user's too."""
        lv = self.at(t.pose[2])
        if lv is None or abs(lv["z"] - t.pose[2]) > 0.4:
            return False
        c = self.under(lv, t)
        n = int(c.sum())
        if not n or (c & ~lv["floor"]).sum() > 0.25 * n or (c & lv["taken"]).sum() > 0.04 * n or (c & lv["no"]).any():
            return False
        lab = self.ways(lv["floor"] & ~lv["taken"] & ~c)
        start = self.start(lab, lv)
        spots = {k: lv["spots"][k] for k in self.open(lv)}
        if t.piece["kind"] in ("container", "shelf", "station"):
            if not self.reached(lv, t, c):
                return False
            spots["its user"] = self.user(lv, t)
        return all(self.way_at(lab, k) == start for k in spots.values()) if start else not lv["spots"]


# ---- the walls
@dataclass
class Bay:
    face: object
    a: float                 # its flat stretch along the wall
    b: float
    far: np.ndarray          # how far the wall's face is before the reading line, (stations, heights)
    us: np.ndarray
    zs: np.ndarray
    first: float = 0.0       # how much of what a visitor sees first it is
    hung: list = field(default_factory=list)

    @property
    def width(self):
        return self.b - self.a


def read(sp, face) -> list:
    """The bays of one wall."""
    a, t, n = np.asarray(face.a, float), np.asarray(face.tan, float), np.asarray(face.into, float)
    us = np.arange(STEP / 2, face.length, STEP)
    zs = np.arange(0.15, 3.6, STEP)
    if len(us) < 4:
        return []
    o = np.array([[*(a + t * u + n * BEFORE), face.floor + z] for u in us for z in zs])
    far = sp.fab_rays.cast(o, (-n[0], -n[1], 0.0), 3.0)[0].reshape(len(us), len(zs)) - BEFORE       # 0 at the wall's own line, less where something is proud
    band = far[:, (zs >= BAND[0]) & (zs <= BAND[1])]
    ok = np.isfinite(band).all(1) & (band.max(1) - band.min(1) < FLAT)
    if sp.scene.panes is not None and sp.scene.panes.any():
        at = np.array([[*(a + t * u + n * 0.1), face.floor + z] for u in us for z in (1.2, 1.5, 1.8)])
        sp.before_panes(at[:1], n)
        got = np.isfinite(sp._panes.cast(at, (-n[0], -n[1], 0.0), 0.6)[0]).reshape(len(us), 3).any(1)
        ok &= ~got
    for d in sp.scene.doors:
        q = np.asarray(d["at"][:2], float) - a
        if abs(q @ n) < 0.5 and abs(d["at"][2] - face.floor) < 1.0:
            ok &= abs(us - q @ t) > d["width"] / 2 + 0.2
    out, i = [], 0
    mid = np.median(np.where(np.isfinite(band), band, 9.0), 1)
    while i < len(us):
        if not ok[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(us) and ok[j + 1] and abs(mid[j + 1] - mid[i]) < FLAT:
            j += 1
        if us[j] - us[i] + STEP >= LEAST:
            out.append(Bay(face, float(us[i] - STEP / 2), float(us[j] + STEP / 2), far, us, zs))
        i = j + 1
    return out


def rises(sp, face) -> bool:
    """Whether a wall goes on up over its foot to where things hang. The survey's height is that of the lowest flush part, so a
    wall with a dado, set back over it, is read there as high as the dado."""
    if face.height >= 1.6:
        return True
    a, t, n = np.asarray(face.a, float), np.asarray(face.tan, float), np.asarray(face.into, float)
    us = np.arange(STEP / 2, face.length, STEP)
    o = np.array([[*(a + t * u + n * BEFORE), face.floor + z] for u in us for z in (BAND[0], sum(BAND) / 2, BAND[1])])
    far = sp.fab_rays.cast(o, (-n[0], -n[1], 0.0), 3.0)[0].reshape(len(us), 3) - BEFORE
    return bool((far < SET_BACK).all(1).sum() * STEP >= LEAST)


def windows(sp, face) -> list:
    """[(from, to, sill)] of the panes in a wall, along it and over its floor."""
    if sp.scene.panes is None or not sp.scene.panes.any():
        return []
    a, t, n = np.asarray(face.a, float), np.asarray(face.tan, float), np.asarray(face.into, float)
    us, zs = np.arange(STEP / 2, face.length, STEP), np.arange(0.4, 2.2, STEP)
    if not len(us):
        return []
    at = np.array([[*(a + t * u + n * 0.1), face.floor + z] for u in us for z in zs])
    sp.before_panes(at[:1], n)
    got = np.isfinite(sp._panes.cast(at, (-n[0], -n[1], 0.0), 0.6)[0]).reshape(len(us), len(zs))
    out = []
    for i in np.flatnonzero(got.any(1)):
        if out and us[i] - out[-1][1] < 0.25:
            out[-1][1] = float(us[i])
            out[-1][2] = min(out[-1][2], float(zs[got[i].argmax()]))
        else:
            out.append([float(us[i]), float(us[i]), float(zs[got[i].argmax()])])
    return [(p - STEP, q + STEP, z - 0.12) for p, q, z in out]


def thing_at(room, row: dict, face, u: float, z: float, far: float):
    """The piece with its back to a wall, its middle at `u` along it, its foot at `z`, the wall `far` behind the wall's line."""
    make = type(next(iter(room.things.values())))
    piece = room.pieces[row["piece"]]
    n, t = np.asarray(face.into, float), np.asarray(face.tan, float)
    front = {"-y": (0.0, -1.0), "+y": (0.0, 1.0), "-x": (-1.0, 0.0), "+x": (1.0, 0.0)}[piece["front"]]
    turn = float(np.arctan2(n[1], n[0]) - np.arctan2(front[1], front[0]))
    got = make(row, piece, [0.0, 0.0, z, turn])
    q = np.concatenate([o for _l, _h, outs in got.layers() for o in outs])
    mid = (float((q @ t).min()) + float((q @ t).max())) / 2
    back = float((q @ n).min())
    p = np.asarray(face.a, float) + t * u - n * far
    at = t * (float(p @ t) - mid) + n * (float(p @ n) - back + 0.012)
    return make(row, piece, [round(float(at[0]), 4), round(float(at[1]), 4), round(z, 4), round(turn % (2 * np.pi), 4)])


def on_face(t, face):
    """(from, to, low, high) of a thing before a wall, along it and over its floor; None where it stands off it or behind it."""
    q = np.concatenate([o for _l, _h, outs in t.layers() for o in outs]) - np.asarray(face.a, float)
    d = q @ np.asarray(face.into, float)
    u = q @ np.asarray(face.tan, float)
    lo = t.pose[2] - face.floor
    if d.max() < -0.1 or d.min() > 0.35 or u.max() < 0 or u.min() > face.length or lo > 3.2 or lo < -0.6:
        return None
    return float(u.min()), float(u.max()), float(lo), float(lo + t.piece["size"][2])


class Composer:
    def __init__(self, sp, room, rows: list, kind: str, culture: str, wealth: int, seed: str, trade: str = ""):
        self.sp, self.room, self.rows, self.kind, self.seed = sp, room, rows, kind, seed
        self.culture, self.wealth = culture, wealth
        self.seen: dict = {}
        self.stand_words, self.hang_words, self.over_words = words(kind, culture, wealth, trade)
        self.ground = Ground(sp, room)
        faces = [f for f in sp.survey.faces if not f.low and f.length >= LEAST and any(abs(f.floor - lv["z"]) < 0.4 for lv in self.ground.levels) and rises(sp, f)]
        self.faces = faces
        self.bays = [b for f in faces for b in read(sp, f)]
        self.win = {id(f): windows(sp, f) for f in faces}
        self.count: dict = {}
        for r in rows:
            if r.get("piece"):
                self.count[r["piece"]] = self.count.get(r["piece"], 0) + 1
        self.out: list = []
        self.floor = 0.0          # m2, all its storeys (compose says it)
        self.seen_first()

    def number(self, *a) -> float:
        from .furnish import number
        return number(self.seed, *a)

    def seen_first(self) -> None:
        """How much of each bay whoever comes in sees, and how squarely it looks at him: the best wall of the room is the one before him."""
        here = self.sp.scene.marks.get("arrival")
        if here is None:
            return
        eye = np.array([here[0], here[1], here[2] + 1.6])
        for b in self.bays:
            n, t = np.asarray(b.face.into, float), np.asarray(b.face.tan, float)
            p = np.asarray(b.face.a, float) + t * (b.a + b.b) / 2 + n * 0.1
            to = np.array([*p, b.face.floor + EYE]) - eye
            d = float(np.linalg.norm(to))
            if d < 0.3:
                continue
            clear = float(self.sp.fab_rays.cast(eye[None], to / d, 60.0)[0][0]) > d - 0.05
            b.first = clear * max(0.0, float(-(to[:2] / d) @ n)) * min(b.width, 3.0) / 3.0 + 0.2 * (abs(b.face.floor - here[2]) < 0.4)

    def before(self, face) -> list:
        """What stands before a wall: each thing and wall asked of once for as long as the thing stands as it does."""
        out = []
        for i, t in self.room.things.items():
            if t.on is None and t.piece["kind"] not in ("over", "rug"):
                key = (i, face.id)
                got = self.seen.get(key)
                if got is None or got[0] is not t or got[1] is not face or got[2] != t.pose:
                    got = self.seen[key] = (t, face, list(t.pose), on_face(t, face))
                if got[3]:
                    out.append((i, t, got[3]))
        return out

    # ---- the foot
    def stand(self, covered: float, used: float) -> None:
        """Stores, shelves and small furniture at the foot of the walls until as much of the floor and of the walls is
        taken as in Skyrim's rooms of its kind, or nothing more has a place."""
        turn = 0
        while True:
            c, u = self.ground.full(self.faces)
            if c >= covered and u >= used:
                return
            # the walls are lined and the floor still bare: what covers most of it first, not one more basket
            said = self.stand_words if u < used else sorted(self.stand_words, key=lambda w: -self.covers(w))
            order = [*said[turn % len(said):], *said[:turn % len(said)]] if u < used else said
            got = next((n for n, w in enumerate(order) if self.foot(w) is not None), None)
            if got is None:
                return
            turn += got + 1

    def covers(self, word: str) -> float:
        """How much floor a piece takes, in m2."""
        q = self.room.pieces.get(word)
        return q["size"][0] * q["size"][1] if q else 0.0

    def most(self, word: str) -> int:
        """How many of one word the room may have: more in a great room, soonest where goods are kept."""
        goods = self.kind in GOODS_KINDS
        return (1 if word in said()["one"] else SAME + (word in STORES and goods)) + int(self.floor // (MORE if goods else 2 * MORE))

    def foot(self, word: str):
        piece = self.room.pieces.get(word)
        if piece is None or self.count.get(word, 0) >= self.most(word):
            return None
        w, _d, h = piece["size"] if piece["front"][1] == "y" else (piece["size"][1], piece["size"][0], piece["size"][2])
        role = "container" if piece["kind"] == "container" else "store"
        row = dict(id=f"more-{word.replace(' ', '-')}-{self.count.get(word, 0) + 1}", piece=word, role=role, why="as Skyrim's rooms of its kind have", more=True, put={"against": "wall"})
        if role == "container":
            row.update(owner=next((r["owner"] for r in self.rows if r.get("owner")), None), contents="stores")
        got = []
        done = set()
        for b in self.bays:
            f = b.face
            if id(f) in done:
                continue
            done.add(id(f))
            there = [q for q in self.before(f) if q[2][2] < 0.5]
            for score, u in self.places(f, w, there):
                if any(q[2][0] < u + w / 2 - 0.01 and q[2][1] > u - w / 2 + 0.01 for q in there) or u - w / 2 < 0 or u + w / 2 > f.length:
                    continue
                if any(p < u + w / 2 and q > u - w / 2 and h > z for p, q, z in self.win[id(f)]):
                    continue
                got.append((score - b.first - 0.15 * self.number(row["id"], f.id), f, u, b))
        got.sort(key=lambda q: q[0])
        for _s, f, u, b in got[:60]:
            far = b.far[np.ix_(abs(b.us - u) < w / 2 + 0.03, b.zs < min(h, 2.4))]
            if not far.size or not np.isfinite(far).all() or far.max() - far.min() > 0.35:
                continue
            t = thing_at(self.room, row, f, u, f.floor, float(far.min()))
            if self.ground.takes(t) and not self.meets(t):
                self.keep(t, row)
                return t
        self.count[word] = 9
        return None

    @staticmethod
    def places(f, w: float, there: list) -> list:
        """[(how good, where)] along a wall for a piece `w` wide: a wide one on the middle of a free stretch, a narrow one in a
        corner or beside what stands there."""
        free, at = [], 0.0
        for a, b in [*sorted((q[2][0], q[2][1]) for q in there), (f.length, f.length)]:
            if a - at >= w + 0.06:
                free.append((at, a))
            at = max(at, b)
        out = []
        for a, b in free:
            ends = [a + w / 2 + 0.05, b - w / 2 - 0.05]
            if w >= 0.85:
                out += [(0.0, (a + b) / 2), (0.3, ends[0]), (0.3, ends[1])]
            else:
                near = [0.0 if a > 0 else 0.15, 0.0 if b < f.length else 0.15]
                out += [(near[0], ends[0]), (near[1], ends[1]), (0.7, (a + b) / 2)]
        return out

    def meets(self, t) -> bool:
        from .gives import _shape
        s, lo, hi = _shape(t), t.pose[2], t.pose[2] + t.piece["size"][2]
        return any(o.on is None and o.piece["kind"] != "rug" and o.pose[2] < hi - 0.02 and o.pose[2] + o.piece["size"][2] > lo + 0.02 and _shape(o).distance(s) < 0.02 for o in self.room.things.values())

    def keep(self, t, row: dict) -> None:
        self.room.things[row["id"]] = t
        self.count[row["piece"]] = self.count.get(row["piece"], 0) + 1
        if row.get("more"):
            self.out.append(row)
        self.ground.stand(t)

    def from_the_roof(self) -> None:
        """What a trade dries or stores overhead, over a table or a counter with nothing hung over it."""
        tables = [i for i, t in self.room.things.items() if t.piece["kind"] in ("table", "shelf") and t.piece["size"][2] < 1.3 and t.on is None]
        over = {(r.get("put") or {}).get("over") for r in self.rows}
        for word in self.over_words[:2]:
            for at in tables:
                if word in self.room.pieces and at not in over and not self.count.get(word):
                    row = dict(id=f"more-{word.replace(' ', '-')}-1", piece=word, role="dressing", why="dried and stored overhead", more=True, put={"over": at})
                    try:
                        t = self.room.put(row)
                    except Exception:  # noqa: BLE001 - no roof near enough over it: the next table is asked
                        self.room.things.pop(row["id"], None)
                        continue
                    over.add(at)
                    self.keep(t, row)
                    break

    # ---- over it
    def again(self) -> None:
        """What a builder hung only to be looked at, set by the rules on the wall he hung it on, or left as he hung it."""
        for r in self.rows:
            t = self.room.things.get(r["id"])
            if t is None or r.get("piece") not in SHOW or "hung" not in (r.get("put") or {}):
                continue
            del self.room.things[r["id"]]
            at = np.asarray(t.middle())
            near = []
            for b in self.bays:
                f = b.face
                u = float((at - np.asarray(f.a)) @ np.asarray(f.tan))
                off = float((at - np.asarray(f.a)) @ np.asarray(f.into))
                if abs(f.floor - t.pose[2]) < 3.0 and f.floor < t.pose[2] and abs(off) < 0.4 and b.a - 1.2 < u < b.b + 1.2:
                    near.append((max(b.a - u, u - b.b, 0.0), b))
            new = next((n for _d, b in sorted(near, key=lambda q: q[0]) if (n := self.over(b, [r], min_part=0.0))), None)
            self.room.things[r["id"]] = new[0] if new else t
            if new:
                near[0][1].hung.append(r["piece"])

    def space(self, b, w: float, h: float, foot: float | None = None):
        """`foot`: the height its maker hangs it at, where he says one. (the middle along the wall, the foot's height, what it is centred on is how wide) for a thing or group on a bay; None where it has no room."""
        f = b.face
        there = [q for q in self.before(f) if q[2][1] > b.a and q[2][0] < b.b]
        low = [q for q in there if q[2][2] < 0.5 and 0.45 < q[2][3] < 1.5 and q[2][1] - q[2][0] >= 0.6 and q[1].piece["kind"] != "seat" and b.a < (q[2][0] + q[2][1]) / 2 < b.b]
        tries = [((q[2][0] + q[2][1]) / 2, q[2][3] + OVER, q[2][1] - q[2][0]) for q in sorted(low, key=lambda q: q[2][0] - q[2][1]) if foot is None or q[2][3] + 0.1 < foot] + [((b.a + b.b) / 2, 0.0, b.width)]
        for c, least, on in tries:
            z = max(least, EYE - h / 2, 0.5) if foot is None else foot
            if c - w / 2 < b.a + 0.04 or c + w / 2 > b.b - 0.04:
                continue
            if any(q[2][0] < c + w / 2 + 0.08 and q[2][1] > c - w / 2 - 0.08 and q[2][3] > z - 0.1 and q[2][2] < z + h + 0.1 for q in there):
                continue
            far = b.far[np.ix_(abs(b.us - c) < w / 2 + 0.05, (b.zs > z - 0.06) & (b.zs < z + h + 0.06))]
            if not far.size or z + h > b.zs[-1] or not np.isfinite(far).all() or far.max() - far.min() > FLAT:
                continue
            return c, z, on, float(far.min())
        return None

    def over(self, b, rows: list, min_part: float = WIDE[0], gap: float = GAP):
        """The things of a group hung side by side on a bay, or None where they have no room or would be lost on it."""
        ps = [self.room.pieces[r["piece"]]["size"] for r in rows]
        w, h = sum(p[0] for p in ps) + gap * (len(ps) - 1), max(p[2] for p in ps)
        at = self.space(b, w, h, self.room.pieces[rows[0]["piece"]].get("foot") if len(rows) == 1 else None)
        if at is None or w / at[2] < min_part or (b.width > 3 and w < LONE * b.width and at[2] == b.width):
            return None
        u, out = at[0] - w / 2, []
        for r, p in zip(rows, ps):
            t = thing_at(self.room, r, b.face, u + p[0] / 2, b.face.floor + at[1] + (h - p[2]) / 2, at[3])
            u += p[0] + gap
            out.append(t)
        return out

    def groups(self) -> list:
        """What may hang on one bay, as lists of words: one thing, three of a kind, or one with a light at either side."""
        few = ("flat basket", "woven star", "painting")
        have = [w for w in self.hang_words if w in self.room.pieces and w not in ("wall candle", "cloak pegs")]
        out = [[w] for w in have] + [[w] * 3 for w in have if w in few] + [[w] * 2 for w in have if w in ("small hanging",)]
        if "wall candle" in self.room.pieces:
            out += [["wall candle", w, "wall candle"] for w in have if w in ("tapestry", "painting", "mirror", "woven panel", "wall map")]
        return out

    def hang(self, over: int) -> None:
        """One thing or group to a bay, the bay seen first before the others, until the room has as many as Skyrim's of its kind. Whole bays are left bare."""
        led, shown = {}, max(1, round(self.floor / SHOWN)) - sum(len(b.hung) for b in self.bays)
        for b in sorted(self.bays, key=lambda q: (-round(q.first, 2), -q.width)):
            if over <= 0:
                return
            if b.hung or b.width < 0.7 or any(q[1].piece["kind"] == "hung" and q[2][1] > b.a - 0.3 and q[2][0] < b.b + 0.3 for q in self.before(b.face)):
                continue
            tried = []
            for g in self.groups():
                lead = g[len(g) // 2]
                if lead in SHOW and shown <= 0:
                    continue
                if self.count.get(lead, 0) + g.count(lead) > (3 if g.count(lead) == 3 else SAME) or led.get(lead, 0) >= (1 if self.room.pieces[lead].get("foot") and "shelf" not in lead else SAME):
                    continue
                size = [self.room.pieces[w]["size"] for w in g]
                w = sum(s[0] for s in size) + GAP * (len(g) - 1)
                at = self.space(b, w, max(s[2] for s in size), self.room.pieces[lead].get("foot") if len(g) == 1 else None)
                if at is not None and WIDE[0] * 0.8 <= w / at[2] <= 1.0:
                    tried.append((abs(w / at[2] - BEST) + 0.25 * self.number(lead, b.face.id, round(b.a, 1)) + 0.12 * self.hang_words.index(lead) / len(self.hang_words), g))
            for _s, g in sorted(tried, key=lambda q: q[0]):
                rows = [dict(id=f"more-{w.replace(' ', '-')}-{len(self.out) + i + 1}", piece=w, role="light" if w == "wall candle" else "dressing", why="on the wall", more=True, put={"hung": "wall"}) for i, w in enumerate(g)]
                got = self.over(b, rows, WIDE[0] * 0.8, 0.18 if "wall candle" in g and len(g) == 3 else GAP)
                if got and not any(self.meets(t) or self.ground.in_the_way(t) for t in got):
                    for t, r in zip(got, rows):
                        self.keep(t, r)
                    lead = g[len(g) // 2]
                    led[lead] = led.get(lead, 0) + 1
                    b.hung.append(lead)
                    shown -= lead in SHOW
                    over -= len(g)
                    break


def compose(sp, room, rows: list, kind: str, culture: str, wealth: int, floor: float, wall: float, aim: dict, seed: str, trade: str = "") -> list:
    """The rows added, their things laid in `room`; the builder's own hangings are set again by the rules."""
    if not room.things or not sp.survey.faces:
        return []
    c = Composer(sp, room, rows, kind, culture, wealth, seed, trade)
    c.floor = floor
    c.again()
    c.stand(1 - aim["floor_bare"][MIDDLE] + MARGIN, aim["wall_used"][MIDDLE] + MARGIN)
    c.from_the_roof()
    c.hang(to_hang(room, wall, aim))
    return c.out

