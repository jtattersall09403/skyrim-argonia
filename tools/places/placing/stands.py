"""Where a thing stands when its room says only what it is: the places it could have, found from the room and scored.

A set says how it stands and what it wants to be near (`stands` in sets.json), never where:

    "stands": {"as": "wall" | "corner" | "free" | "hung" | "over" | "counter" | "berth" | "spot",
               "floor": "living" | "sleeping" | "any" | [first choice, second],
               "like": {feature or thing: weight},     a weight under 0 keeps it away
               "fill": true           it is there to fill: a storey with a fifth of its floor taken wants none
               "within": [feature, metres]   only so far from it: a house's own things by its own door
               "hot": true            a fire: never on the room's cloth or matting where there is bare floor
               "band": [low, high]    of a counter: how high over the floor the built top is (a shelf's boards)
               "height": how high its foot hangs on a wall}

Outdoors a space with little wall round it (a pier, a garden, a creek's bank) has what would stand by a wall set down at its edge.

`berth` is the bed's own place where the kit reserved one, `spot` the place it reserved for a thing of that `role`
([words]), each else a wall. `counter` is a top built into the room.

A feature is read from the room itself: `hearth`, `window` (its panes), `door` (where a person comes in), `stair`,
`bed` (the kit's berth, or the bed placed), `station` (where the trade is done), `middle`, any reserve by its role, and
any part the room's builder marked by its use (docs/design/rooms-for-furnishing.md). A thing placed before it is said
by its set's word. The candidates are every run of wall, or the open floor, on the floor it wants; each is scored, and
they are given best first to the same tests every other relation's places are put to.
"""
from __future__ import annotations

import numpy as np

from .household import is_bed
from .space import HEADWAY, WAY

WALLED = 0.35        # an outdoor space with wall round less of its edge than this has goods set down at its edge as well
EDGE = 1.5           # how near that edge they are wanted
STEP = 0.15          # how far apart the places along a wall are scored
GRID = 0.2           # and over a floor
WIDE = 40.0          # a floor bigger than this (m2) is asked at wider steps, so that time does not grow with area
ROUND = 0.75         # the room to work or pass that is wanted round a thing standing free
APART = 0.45         # two places nearer than this are one place asked about twice: the second waits its turn
NUDGE = (0.1, 0.2, 0.3)     # how far a bed may stand off the kit's own place for one
MOST = 90            # the best places given to the tests, of all that were scored
FEW = 40             # and of what the room can do without
SLIVER = (0.12, 0.5)  # a gap no person and no thing could use


def features(space) -> dict:
    """{feature: [[x, y, z of its floor], ...]} read from the room, once."""
    got = getattr(space, "_features", None)
    if got is not None:
        return got
    out: dict = {k: [list(map(float, p)) for p in v] for k, v in (getattr(space.scene, "features", None) or {}).items()}

    big = [s for s in space.survey.surfaces if s.kind == "floor" and s.area > 3]

    def add(k, p):      # on the floor it is over
        x, y, z = (float(v) for v in p[:3])
        out.setdefault(k, []).append([x, y, float(max((s.z for s in big if s.z < z + 0.3), default=z))])
    sc = space.scene
    if "arrival" in space.checks:
        add("door", space.checks["arrival"])
        ways = [k for k in space.kept if k.kind == "door"]
        if ways:        # the doorway itself, where a mat lies
            add("threshold", min((k.centre for k in ways), key=lambda c: np.linalg.norm(c - space.checks["arrival"])))
    views = sc.programme.get("views") or {}
    if "Hearth" in views:
        add("hearth", views["Hearth"][1])
    from tools.places.interiors import HEARTH_WORDS
    for p in sc.pieces:
        if HEARTH_WORDS.search(f"{p.name} {p.model or ''}"):
            add("hearth", p.m[:3, 3])
    if sc.panes is not None and sc.panes.any():
        left = np.asarray(sc.fabric, float)[sc.panes].mean(1)
        while len(left):
            m = np.linalg.norm(left - left[0], axis=1) < 1.3
            m = np.linalg.norm(left - left[m].mean(0), axis=1) < 1.3
            if not m.any():
                m[0] = True
            add("window", left[m].mean(0))
            left = left[~m]
    for q in space.reserves:
        if q["kind"] == "object":
            add("bed" if is_bed(q["role"]) else "station", q["position"])
        add(q["role"], q["position"])
    for line in (sc.programme.get("routes") or {}).values():
        for q in (line[0], line[-1]):
            add("stair", q)
    for u in space.uses:
        add(u["use"], u["at"])
    for s in big:
        out.setdefault("middle", []).append([*map(float, space.survey.centre(s.ij.mean(0))), float(s.z)])
    space._features = out
    return out


def floors(space, want) -> list:
    """The heights of the floors a thing may stand on, the wanted first."""
    f = features(space)
    all_ = sorted({round(s.z, 2) for s in space.survey.surfaces if s.kind == "floor" and s.area > 3}) or [0.0]
    near = {"living": f.get("door"), "sleeping": f.get("bed") or f.get("door")}
    out: list = []
    for w in want if isinstance(want, list) else [want or "any"]:
        z = [min(all_, key=lambda v: abs(v - near[w][0][2]))] if near.get(w) else all_
        out += [v for v in z if v not in out]
    return out


FULL = 0.2            # a storey this much covered wants no more things for the sake of filling it


def bare(space, ctx, z) -> float:
    """How bare a storey is: 1 with nothing on it, 0 where a fifth of its floor is taken."""
    area = sum(s.area for s in space.survey.surfaces if s.kind == "floor" and abs(s.z - z) < 0.12)
    took = 0.0
    for p in [*ctx.placed.values(), *space.standing.values()]:
        lo, hi = p.box()
        if not p.body.flat and z - 0.2 < lo[2] < z + 0.35:
            took += float((hi[0] - lo[0]) * (hi[1] - lo[1]))
    return max(0.0, 1.0 - took / max(area, 0.1) / FULL)


def _tread(space, sf) -> bool:
    """Whether a ledge is a step of a stair: another a step above it and another a step below, each a tread along."""
    c = space.survey.centre(sf.ij.mean(0))
    up = down = False
    for o in space.survey.surfaces:
        if o is not sf and 0.08 < abs(o.z - sf.z) < 0.32 and o.area < 3 \
                and 0.1 < np.linalg.norm(space.survey.centre(o.ij.mean(0)) - c) < 0.5:
            up, down = up or o.z > sf.z, down or o.z < sf.z
    return up and down


def _wants(space, ctx, t, like: dict) -> list:
    """[(weight, points)] of what it wants near: a thing placed before it, else a feature of the room."""
    f = features(space)
    out = []
    for k, w in like.items():
        if k[:1] == "~":        # any feature whose word holds this one: `~idle`, `~marker`
            pts = [q for n, v in f.items() if k[1:] in n.lower() for q in v]
            if pts:
                out.append((float(w), np.array(pts)))
        elif k in ctx.placed:
            lo, hi = ctx.placed[k].box()
            out.append((float(w), np.array([[(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]])))
        elif f.get(k):          # one the space has none of draws nothing
            out.append((float(w), np.array(f[k])))
    return out


def _pull(wants, xy, z) -> np.ndarray:
    """How strongly each place [(x, y)] is drawn to what the thing wants to be near on that floor."""
    xy = np.asarray(xy, float).reshape(-1, 2)
    s = np.zeros(len(xy))
    for w, pts in wants:
        p = pts[np.abs(pts[:, 2] - z) < 1.0]
        if len(p):
            s += w / (1.0 + np.linalg.norm(p[None, :, :2] - xy[:, None], axis=2).min(1) ** 1.5)
    return s


def _way(space, xy, z) -> np.ndarray:
    """What it costs to stand by the door or where the room's people walk."""
    xy = np.asarray(xy, float).reshape(-1, 2)
    c = np.zeros(len(xy))
    for k in space.kept:
        if getattr(k, "shape", None) is None and k.kind in ("person", "way", "door", "access") and abs(k.centre[2] - k.half[2] - z) < 0.6:
            c = np.maximum(c, (1.1 - np.linalg.norm(k.centre[:2] - xy, axis=1)) / 1.1)
    return c


def _dice(seed: float, xy, turn=0.0) -> np.ndarray:
    """A choice in 0..1 for each place, of the room's seed, the thing and the place alone."""
    xy = np.asarray(xy, float).reshape(-1, 2)
    v = np.sin(np.round(xy[:, 0], 2) * 127.1 + np.round(xy[:, 1], 2) * 311.7 + np.asarray(turn, float) * 0.747 + seed * 6283.1) * 43758.5453
    return v - np.floor(v)


def _hits(boxes: np.ndarray, xy: np.ndarray, e) -> np.ndarray:
    """Which places a thing of half size `e` could not stand at, for the plan boxes that are taken."""
    if not len(boxes):
        return np.zeros(len(xy), bool)
    return ((boxes[None, :, 0] < xy[:, None, 0] + e[0]) & (boxes[None, :, 2] > xy[:, None, 0] - e[0])
            & (boxes[None, :, 1] < xy[:, None, 1] + e[1]) & (boxes[None, :, 3] > xy[:, None, 1] - e[1])).any(1)


def _kept_box(k) -> list:
    h = np.abs(k.half)[[1, 0, 2]] if round(k.yaw / 90) % 2 else k.half
    return [*(k.centre - h), *(k.centre + h)]


def _held(space, ctx, z, allow=()) -> np.ndarray:
    """The plan boxes on a floor no solid thing may stand in: where people stand and walk, the reserves (but those in
    `allow`), what stands."""
    got = getattr(space, "_held_rows", None)
    if got is None:         # what the room itself holds is the same for every thing asked about
        kept = [k for k in space.kept if getattr(k, "shape", None) is None]
        fixed = [[*lo, *hi] for lo, hi in (p.box() for p in space.standing.values() if not p.body.flat)]
        for _lb, a, b, wz in space.scene.ways:      # a way between two spots, as squares of a walker's width along it
            a, b = np.asarray(a, float), np.asarray(b, float)
            for u in np.linspace(0, 1, 2 + int(np.linalg.norm(b - a) / 0.25)):
                x, y = (a + (b - a) * u)[:2]
                fixed.append([x - WAY * 0.9, y - WAY * 0.9, wz, x + WAY * 0.9, y + WAY * 0.9, wz + 1.8])
        got = space._held_rows = ([(k.id, _kept_box(k)) for k in kept], fixed)
    rows = [b for i, b in got[0] if i not in allow] + got[1] + [_kept_box(k) for k in ctx.users if getattr(k, "shape", None) is None] \
        + [[*lo, *hi] for lo, hi in (p.box() for p in ctx.placed.values() if not p.body.flat)]
    r = np.array(rows, float).reshape(-1, 6)
    return r[(r[:, 2] < z + 1.0) & (r[:, 5] > z + 0.1)][:, [0, 1, 3, 4]]


def mats_on(ctx, z) -> list:
    """The boxes of the mats that lie on a floor."""
    return [b for b in (p.box() for p in ctx.placed.values() if p.body.flat) if abs(b[0][2] - z) < 0.3]


def walled(space) -> float:
    """The share of an outdoor space's edge that has a wall behind it (1 for a room)."""
    got = getattr(space, "_walled", None)
    if got is None:
        import shapely as sh
        area = getattr(space.scene, "area", None)
        if area is None or not getattr(space, "clear_of", None):
            got = 1.0
        else:
            edge = area.boundary
            runs = [sh.LineString([f.a, np.asarray(f.a) + np.asarray(f.tan) * f.length]).buffer(0.8) for f in space.survey.faces if not f.low]
            got = edge.intersection(sh.union_all(runs)).length / edge.length if runs else 0.0
        space._walled = got
    return got


def _far(space, sf, ij) -> np.ndarray:
    """How far each cell of a floor is from where nothing stands on it, in metres (0 where nothing does): its edge, and
    what is under a stair or a low beam, which is no place for a table. The same for every thing asked about, so found once."""
    from scipy.ndimage import distance_transform_edt
    got = space.__dict__.setdefault("_floors_far", {})
    if id(sf) not in got:
        m = np.zeros(ij.max(0) + 2, bool)
        m[ij[:, 0], ij[:, 1]] = sf.stood
        over, _, _ = space.fab_rays.cast(np.column_stack((space.survey.centre(sf.ij), sf.zs + 0.2)), (0.0, 0.0, 1.0), HEADWAY)
        m[ij[:, 0], ij[:, 1]] &= ~np.isfinite(over)
        got[id(sf)] = sf, distance_transform_edt(m) * 0.05       # the floor held with it, so its id is no other's
    return got[id(sf)][1]


def candidates(placer, t, ctx, dice: float) -> list:
    """[(score, how, where)] best first: how is `wall` (face, u), `free` ([x, y, z], yaw)."""
    space, s = placer.space, t.raw["stands"]
    as_ = s.get("as", "wall")
    wants = _wants(space, ctx, t, s.get("like") or {})
    zs = floors(space, s.get("floor"))
    empty = {v: bare(space, ctx, v) for v in zs}
    if s.get("fill"):       # it is only there to fill: a storey with enough on it wants none
        zs = [v for v in zs if empty[v] > 0]
    # where any storey will do the barer is the better; where some are asked for, the first asked for is
    cost = {v: 0.5 * (1 - empty[v]) if s.get("floor", "any") == "any" else 1.2 * i for i, v in enumerate(zs)}
    w, d, _h = t.body.size
    out = []
    of, reach = s.get("within") or (None, 0.0)
    round_ = np.array(features(space).get(of) or np.zeros((0, 3)))
    if of and not len(round_):
        return []

    def beyond(xy, z):
        """Which of the spots are further than it may be from what it belongs to."""
        xy = np.asarray(xy, float).reshape(-1, 2)
        if not of:
            return np.zeros(len(xy), bool)
        q = round_[np.abs(round_[:, 2] - z) < 1.5]
        return ~(np.linalg.norm(xy[:, None] - q[None, :, :2], axis=2) <= reach).any(1)
    boxes = [p.box() for p in ctx.placed.values() if not p.body.flat]
    if as_ in ("wall", "corner", "hung", "berth", "spot"):
        tuck = float(s.get("tuck", 0.6 if as_ == "corner" else 0.0 if as_ == "hung" else 0.35))
        allow = placer._allow(t, ctx)
        holds = {v: _held(space, ctx, v, allow) for v in zs}
        for f in space.survey.faces:
            z = 0 if space.fall else next((i for i, v in enumerate(zs) if abs(v - f.floor) < 0.1), None)     # open ground has one floor, falling
            held = np.zeros((0, 4)) if z is None or as_ == "hung" else _held(space, ctx, f.floor, allow) if space.fall else holds[zs[z]]
            if z is None or f.low or (as_ != "hung" and f.length < min(w, 0.5) * 0.6):
                continue
            a, tan, into = np.asarray(f.a), np.asarray(f.tan), np.asarray(f.into)
            lo, hi = (w / 2 + 0.01, f.length - w / 2 - 0.01) if f.length > w + 0.02 else (f.length / 2,) * 2
            us = np.unique(np.round(np.r_[lo, np.arange(lo, hi, STEP), (lo + hi) / 2, hi], 3))
            taken = []
            for blo, bhi in boxes:
                if blo[2] > f.floor + 1.0 or bhi[2] < f.floor + 0.1:
                    continue
                c = np.array([[blo[0], blo[1]], [bhi[0], blo[1]], [blo[0], bhi[1]], [bhi[0], bhi[1]]]) - a
                if (c @ into).min() < 0.5 and (c @ into).max() > -0.3:
                    taken.append(((c @ tan).min(), (c @ tan).max()))
            for x0, x1 in taken:       # hard by what stands there already
                us = np.r_[us, [v for v in (x0 - w / 2 - 0.04, x1 + w / 2 + 0.04) if lo <= v <= hi]]
            xy = a + tan * us[:, None] + into * d / 2
            e = np.abs(tan) * w / 2 + np.abs(into) * d / 2 - 0.05
            ok = ~_hits(held, xy, e) & ~beyond(xy, f.floor)
            us, xy = us[ok], xy[ok]
            if not len(us):
                continue
            score = _pull(wants, xy, f.floor) - cost[zs[z]] - 0.5 * _way(space, xy, f.floor) + 0.03 * _dice(dice, xy)
            left, right = us - w / 2, f.length - us - w / 2
            for x0, x1 in taken:
                left = np.where(x1 <= us, np.minimum(left, us - w / 2 - x1), left)
                right = np.where(x0 >= us, np.minimum(right, x0 - us - w / 2), right)
            gaps = np.maximum(np.stack([left, right]), 0.0)
            score += tuck * (gaps.min(0) < SLIVER[0])
            score -= 0.15 * ((gaps > SLIVER[0]) & (gaps < SLIVER[1])).sum(0)
            score -= 0.1 * min(1.0, max(0.0, f.length - w) / 3)       # a long run is left for a long thing
            out += [(float(q), "wall", (f, float(u))) for q, u in zip(score, us)]
    elif as_ == "counter":
        for sf in space.survey.surfaces:
            lo, hi = s.get("band") or (0.55, 1.25)
            if sf.kind != "ledge" or not any(lo < sf.z - v < hi for v in zs) or sf.area < (0.05 if s.get("narrow") else 0.12) or _tread(space, sf):
                continue
            mid = space.survey.centre(sf.ij.mean(0))        # a shelf, a sill, a counter is at a wall; a stair's rail is not
            if s.get("narrow") and not any(not f.low and -0.2 < (mid - np.asarray(f.a)) @ np.asarray(f.into) < 0.5 and -0.1 < (mid - np.asarray(f.a)) @ np.asarray(f.tan) < f.length + 0.1
                                           and f.floor < sf.z for f in space.survey.faces):
                continue
            z = max(v for v in zs if v < sf.z)
            c = space.survey.centre(sf.ij[((sf.ij % 2) == 0).all(1)])
            out += [(float(q), "counter", ([float(x), float(y), z], float(sf.z - z)))
                    for q, (x, y) in zip(_pull(wants, c, z) + 0.4 * _dice(dice, c), c)]
    else:
        clear_ground = bool(getattr(space, "clear_of", None))       # outdoors
        for i, v in enumerate(zs):
            held = _held(space, ctx, v)
            solid = np.array([np.r_[lo[:2], hi[:2]] for lo, hi in [*boxes, *(q.box() for q in space.standing.values())]
                              if lo[2] < v + 1.0 and hi[2] > v + 0.1]).reshape(-1, 4)
            if t.body.flat:         # one mat is not laid over another
                solid = np.array([np.r_[lo[:2], hi[:2]] for lo, hi in [*mats_on(ctx, v), *((r[:2], r[2:]) for r in solid)]]).reshape(-1, 4)
            for sf in space.survey.surfaces:
                if sf.kind != "floor" or abs(sf.z - v) > 0.12 or sf.area < 1.0:
                    continue
                ij = sf.ij - sf.ij.min(0) + 1
                far = _far(space, sf, ij)
                m = far > 0
                if s.get("hot") and space.scene.cloth is not None:
                    _t, prim, _n = space.fab_rays.cast(np.column_stack((space.survey.centre(sf.ij), sf.zs + 0.1)), (0.0, 0.0, -1.0), 0.3)
                    on = np.zeros(m.shape, bool)
                    on[ij[:, 0], ij[:, 1]] = (prim >= 0) & (prim < len(space.scene.cloth)) & space.scene.cloth[np.clip(prim, 0, len(space.scene.cloth) - 1)]
                    unclothed = space.survey.centre(sf.ij)[on[ij[:, 0], ij[:, 1]]]
                else:
                    unclothed = None
                if as_ == "over":        # what is overhead there, and so how high the thing's foot would hang
                    up, _p, _n = space.fab_rays.cast(np.column_stack((space.survey.centre(sf.ij), sf.zs + 1.7)), (0.0, 0.0, 1.0), 6.0)
                    foot = np.full(m.shape, np.inf)
                    foot[ij[:, 0], ij[:, 1]] = up + 1.7 - _h
                step = max(1, round(min(0.5, GRID * max(1.0, (sf.area / WIDE) ** 0.5)) / 0.05))     # a yard is not asked every hand's width
                pick = ((sf.ij % step) == 0).all(1) & sf.stood
                long_x = np.ptp(sf.ij[:, 0]) >= np.ptp(sf.ij[:, 1])
                turns = (0, 90, 180, 270) if t.users or t.raw.get("front") else (0, 90)
                C, G, Z = space.survey.centre(sf.ij[pick]), ij[pick], sf.zs[pick]
                near = ~beyond(C, v)
                C, G, Z = C[near], G[near], Z[near]
                if not len(C):
                    continue
                room = far[G[:, 0], G[:, 1]]
                pull = _pull(wants, C, v) - cost[v] - (0 if t.body.flat else 0.5 * _way(space, C, v))
                if as_ == "over":
                    from scipy.ndimage import minimum_filter      # it is tied to the lowest within reach of the spot
                    hangs = minimum_filter(foot, 17, mode="constant", cval=np.inf)[G[:, 0], G[:, 1]]
                    ok = np.isfinite(hangs)
                    q = pull - 1.5 * (hangs < HEADWAY) + 0.03 * _dice(dice, C)      # too high is let down on a cord; too low has nothing for it
                    out += [(float(q[n]), "over", ([*map(float, C[n]), float(Z[n])], 0.0)) for n in np.flatnonzero(ok)]
                    continue
                for yaw in turns:
                    along = (yaw % 180 == 0) == long_x if w >= d else (yaw % 180 == 0) != long_x
                    e = np.array([w, d] if yaw % 180 == 0 else [d, w]) / 2 - 0.02
                    ok = room >= min(w, d) / 2
                    if not t.body.flat:
                        ok &= ~_hits(held, C, e)
                    n = np.flatnonzero(ok)
                    if not len(n):
                        continue
                    c = C[n]
                    if len(solid):
                        gap = np.maximum(np.maximum(solid[None, :, 0] - c[:, None, 0] - e[0], c[:, None, 0] - e[0] - solid[None, :, 2]),
                                         np.maximum(solid[None, :, 1] - c[:, None, 1] - e[1], c[:, None, 1] - e[1] - solid[None, :, 3])).min(1)
                    else:
                        gap = np.full(len(c), 9.0)
                    half = d / 2 if along else max(w, d) / 2
                    sold = 0.0
                    if "back" in t.users and clear_ground:      # sold across: its buyers' ground open before it, its seller's back to a wall
                        from .outdoors import open_before
                        o = open_before(space.fab_rays, np.column_stack((c, Z[n])), yaw, (w, d))
                        sold = 1.2 * np.clip((o[:, 0] - o[:, 1]) / 4, -1, 1) - 2.0 * (o[:, 0] < 2.0)
                    q = sold + pull[n] + 0.25 * np.clip(room[n] - half, 0, 1) + 0.15 * along + 0.03 * _dice(dice, c, yaw)
                    if s.get("edge"):           # set down where the space ends, by what stands there
                        import shapely as sh
                        q += np.clip((EDGE - sh.distance(space.scene.area.boundary, sh.points(c))) / EDGE, 0, 1)
                    elif not t.body.flat:
                        q -= 0.6 * np.clip((ROUND - gap) / ROUND, 0, 1)
                    if unclothed is not None and len(unclothed):
                        on = (np.abs(unclothed[None] - c[:, None]) <= e).all(2).sum(1)
                        q -= 3 * on * 0.0025 / float(4 * e.prod())
                    keep = gap >= -0.15 if t.body.flat else np.ones(len(c), bool)       # a mat is seen, not lost under a table
                    out += [(float(q[k]), "free", ([*map(float, c[k]), float(Z[n[k]])], float(yaw))) for k in np.flatnonzero(keep)]
    out.sort(key=lambda r: -r[0])
    if not out:
        return out
    at = np.array([[*(np.asarray(r[2][0].a) + np.asarray(r[2][0].tan) * r[2][1]), r[2][0].floor] if r[1] == "wall" else r[2][0][:3] for r in out])
    turn = np.array([np.arctan2(r[2][0].into[1], r[2][0].into[0]) if r[1] == "wall" else np.radians(r[2][1]) if r[1] == "free" else 0.0 for r in out])
    key = np.column_stack((at, np.cos(turn), np.sin(turn)))
    clear = getattr(space, "clear_of", None) if not t.body.flat and as_ != "hung" else None      # outdoors: the ground kept free, known cell by cell
    first, left, stood = [], np.ones(len(out), bool), np.ones(len(out), bool)
    asked = [n for n, r in enumerate(out) if r[1] in ("wall", "free")] if clear else []
    if asked:
        poses = [(np.asarray(f.a) + np.asarray(f.tan) * u + np.asarray(f.into) * (d / 2 + 0.02), np.degrees(np.arctan2(f.into[1], f.into[0])) + 90.0)
                 if how == "wall" else (f[:2], u) for _, how, (f, u) in (out[n] for n in asked)]
        for n, why in zip(asked, clear(t.body, np.array([p for p, _ in poses], float), np.array([y for _, y in poses], float))):
            if why:
                placer._why(t, f"it would stand {why}")
                stood[n] = left[n] = False
    while left.any() and len(first) < MOST:         # the best, then the best that is not the same place again
        n = int(np.argmax(left))
        first.append(n)
        left &= np.linalg.norm(key - key[n], axis=1) >= APART
    took = set(first)
    return [out[n] for n in first[:MOST // 2]] + [out[n] for n in sorted([*first[MOST // 2:], *(n for n in range(len(out)) if stood[n] and n not in took)])]


def places(placer, t, ctx):
    """The best places of a thing that says only how it stands, as the relations' own generators give them."""
    from .lay import number
    from .proposal import Unplaced
    seed = str(t.raw.get("seed") or placer.space.scene.room)
    s = t.raw["stands"]
    given = 0
    if s.get("as") in ("berth", "spot"):
        words = s.get("role") or []
        t.takes = []
        for role in dict.fromkeys(q["role"] for q in placer.space.reserves if q["id"] not in ctx.filled and q["kind"] == "object"
                                  and (is_bed(q["role"]) if s["as"] == "berth" else any(w in q["role"].lower() for w in words))):
            try:
                exact = next(placer._fills(type(t)(t.id, dict(t.raw, fills=role), "fills", body=t.body, users=t.users,
                                                 takes=t.takes), ctx))
            except Unplaced as e:       # the kit's own spot is too small for this one: it stands near, and the spot is given up
                placer._why(t, e.why.text)
                t.takes = t.takes or [role]
                continue
            p, on, notes, allow = exact
            yield exact
            for d in NUDGE:         # a hand's width off it, where the kit's own spot leaves too little room to pass
                for a in range(0, 360, 45):
                    q = placer._posed(t, [p.at[0] + d * np.cos(np.radians(a)), p.at[1] + d * np.sin(np.radians(a)), p.at[2]], p.yaw)
                    yield q, on, notes, allow
            t.takes = t.takes or [role]
    dice = number(seed, t.id)
    yield from _given(placer, t, ctx, s, candidates(placer, t, ctx, dice), given)
    if s.get("as", "wall") in ("wall", "corner") and walled(placer.space) < WALLED:      # a yard in the open: at its edge, where no wall has room
        edge = type(t)(t.id, dict(t.raw, stands={**s, "as": "free", "edge": True}), t.kind, body=t.body, users=t.users, takes=t.takes)
        yield from _given(placer, t, ctx, s, candidates(placer, edge, ctx, dice), 0)


def _given(placer, t, ctx, s: dict, rows: list, given: int):
    for score, how, where in rows:
        if given >= (12 if s.get("as") == "counter" and t.optional else FEW if t.optional else MOST):
            return
        given += 1
        if how == "wall":
            f, u = where
            at = [*(np.asarray(f.a) + np.asarray(f.tan) * u), f.floor]
            gen = placer._wall_thing(t, ctx, f, at, float(s.get("height", 1.4)) if s.get("as") == "hung" else None, us=[u])
        elif how == "over":
            q = dict(t.raw, over={"of": where[0], "snap": 0.45, "foot": HEADWAY + 0.04})
            gen = placer._over(type(t)(t.id, q, "over", body=t.body, users=t.users, takes=t.takes), ctx)
        elif how == "counter":
            q = dict(t.raw, near=where[0], height=where[1] + 0.06, turn=float(t.raw.get("turn") or 0))
            gen = placer._on_room(type(t)(t.id, q, "on_room", body=t.body, users=t.users, takes=t.takes), ctx)
        else:
            at, yaw = where
            q = dict(t.raw, **{"from": {"of": at}, "yaw": yaw})
            gen = placer._from(type(t)(t.id, q, "from", body=t.body, users=t.users, takes=t.takes), ctx)
        try:
            for k, (p, on, notes, allow) in enumerate(gen):
                yield p, on, [*notes, ("score", round(score, 2))], allow
                if k >= 2:
                    break
        except Exception as e:  # noqa: BLE001 - this one place has no floor, no ceiling: the next is tried
            why = getattr(e, "why", None)
            if why is None:
                raise
            placer._why(t, why.text)

