"""Where a thing stands when its room says only what it is: the places it could have, found from the room and scored.

A set says how it stands and what it wants to be near (`stands` in sets.json), never where:

    "stands": {"as": "wall" | "corner" | "free" | "hung" | "over" | "counter" | "berth",
               "floor": "living" | "sleeping" | "any" | [first choice, second],
               "like": {feature or thing: weight},     a weight under 0 keeps it away
               "within": [feature, metres]   only so far from it: a house's own things by its own door
               "hot": true            a fire: never on the room's cloth or matting where there is bare floor
               "height": how high its foot hangs on a wall}

`berth` is the bed's own place where the kit reserved one, else a wall. `counter` is a top built into the room.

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

STEP = 0.15          # how far apart the places along a wall are scored
GRID = 0.2           # and over a floor
WIDE = 40.0          # a floor bigger than this (m2) is asked at wider steps, so that time does not grow with area
ROUND = 0.75         # the room to work or pass that is wanted round a thing standing free
APART = 0.45         # two places nearer than this are one place asked about twice: the second waits its turn
NUDGE = (0.1, 0.2, 0.3)     # how far a bed may stand off the kit's own place for one
MOST = 90            # the best places given to the tests, of all that were scored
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


def _wants(space, ctx, t, like: dict) -> list:
    """[(weight, points)] of what it wants near: a thing placed before it, else a feature of the room."""
    f = features(space)
    out = []
    for k, w in like.items():
        if k in ctx.placed:
            lo, hi = ctx.placed[k].box()
            out.append((float(w), np.array([[(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]])))
        elif k in f:
            out.append((float(w), np.array(f[k])))
    return out


def _pull(wants, xy, z) -> float:
    s = 0.0
    for w, pts in wants:
        p = pts[np.abs(pts[:, 2] - z) < 1.0]
        if len(p):
            s += w / (1.0 + float(np.linalg.norm(p[:, :2] - xy, axis=1).min()) ** 1.5)
    return s


def _way(space, xy, z) -> float:
    """What it costs to stand by the door or where the room's people walk."""
    c = 0.0
    for k in space.kept:
        if getattr(k, "shape", None) is None and k.kind in ("person", "way", "door", "access") and abs(k.centre[2] - k.half[2] - z) < 0.6:
            d = float(np.linalg.norm(k.centre[:2] - xy))
            if d < 1.1:
                c = max(c, (1.1 - d) / 1.1)
    return c


def _held(space, ctx, z) -> np.ndarray:
    """The plan boxes on a floor no solid thing may stand in: where people stand and walk, the reserves, what stands."""
    out = [(k.centre - np.abs(k.half)[[1, 0, 2]] if round(k.yaw / 90) % 2 else k.centre - k.half,
            k.centre + np.abs(k.half)[[1, 0, 2]] if round(k.yaw / 90) % 2 else k.centre + k.half)
           for k in [*space.kept, *ctx.users] if getattr(k, "shape", None) is None]
    out += [p.box() for p in [*ctx.placed.values(), *space.standing.values()] if not p.body.flat]
    for _lb, a, b, wz in space.scene.ways:      # a way between two spots, as squares of a walker's width along it
        a, b = np.asarray(a, float), np.asarray(b, float)
        for u in np.linspace(0, 1, 2 + int(np.linalg.norm(b - a) / 0.25)):
            c = a + (b - a) * u
            out.append((np.r_[c - WAY * 0.9, wz], np.r_[c + WAY * 0.9, wz + 1.8]))
    out = [np.r_[lo[:2], hi[:2]] for lo, hi in out if lo[2] < z + 1.0 and hi[2] > z + 0.1]
    return np.array(out).reshape(-1, 4)


def candidates(placer, t, ctx, number) -> list:
    """[(score, how, where)] best first: how is `wall` (face, u), `free` ([x, y, z], yaw)."""
    space, s = placer.space, t.raw["stands"]
    as_ = s.get("as", "wall")
    wants = _wants(space, ctx, t, s.get("like") or {})
    zs = floors(space, s.get("floor"))
    w, d, _h = t.body.size
    out = []
    of, reach = s.get("within") or (None, 0.0)
    round_ = np.array(features(space).get(of) or np.zeros((0, 3)))
    if of and not len(round_):
        return []

    def far(xy, z) -> bool:
        return bool(of) and not ((np.linalg.norm(round_[:, :2] - np.asarray(xy, float)[:2], axis=1) <= reach) & (np.abs(round_[:, 2] - z) < 1.5)).any()
    boxes = [p.box() for p in ctx.placed.values() if not p.body.flat]
    if as_ in ("wall", "corner", "hung", "berth"):
        tuck = float(s.get("tuck", 0.6 if as_ == "corner" else 0.0 if as_ == "hung" else 0.35))
        for f in space.survey.faces:
            z = next((i for i, v in enumerate(zs) if abs(v - f.floor) < 0.1), None)
            held = _held(space, ctx, f.floor) if z is not None and as_ != "hung" else np.zeros((0, 4))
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
            for u in us:
                xy = a + tan * u + into * d / 2
                if far(xy, f.floor):
                    continue
                e = np.abs(tan) * w / 2 + np.abs(into) * d / 2 - 0.05
                if ((held[:, 0] < xy[0] + e[0]) & (held[:, 2] > xy[0] - e[0]) & (held[:, 1] < xy[1] + e[1])
                        & (held[:, 3] > xy[1] - e[1])).any():
                    continue
                score = _pull(wants, xy, f.floor) - 1.2 * z - 0.5 * _way(space, xy, f.floor)
                left = min([u - w / 2] + [u - w / 2 - x1 for x0, x1 in taken if x1 <= u])
                right = min([f.length - u - w / 2] + [x0 - u - w / 2 for x0, x1 in taken if x0 >= u])
                gaps = [max(left, 0.0), max(right, 0.0)]
                score += tuck * (min(gaps) < SLIVER[0])
                score -= 0.15 * sum(SLIVER[0] < g < SLIVER[1] for g in gaps)
                score -= 0.1 * min(1.0, max(0.0, f.length - w) / 3)       # a long run is left for a long thing
                out.append((score + 0.03 * number(f.label, round(float(u), 2)), "wall", (f, float(u))))
    elif as_ == "counter":
        for sf in space.survey.surfaces:
            if sf.kind != "ledge" or not any(0.55 < sf.z - v < 1.25 for v in zs) or sf.area < 0.12:
                continue
            z = max(v for v in zs if v < sf.z)
            for c in space.survey.centre(sf.ij[((sf.ij % 2) == 0).all(1)]):
                out.append((_pull(wants, c, z) + 0.4 * number(*np.round(c, 2)), "counter", ([float(c[0]), float(c[1]), z], float(sf.z - z))))
    else:
        from scipy.ndimage import distance_transform_edt
        for i, v in enumerate(zs):
            held = _held(space, ctx, v)
            solid = np.array([np.r_[lo[:2], hi[:2]] for lo, hi in [*boxes, *(q.box() for q in space.standing.values())]
                              if lo[2] < v + 1.0 and hi[2] > v + 0.1]).reshape(-1, 4)
            for sf in space.survey.surfaces:
                if sf.kind != "floor" or abs(sf.z - v) > 0.12 or sf.area < 1.0:
                    continue
                ij = sf.ij - sf.ij.min(0) + 1
                m = np.zeros(ij.max(0) + 2, bool)
                m[ij[:, 0], ij[:, 1]] = sf.stood
                over, _, _ = space.fab_rays.cast(np.column_stack((space.survey.centre(sf.ij), sf.zs + 0.2)), (0.0, 0.0, 1.0), HEADWAY)
                m[ij[:, 0], ij[:, 1]] &= ~np.isfinite(over)       # under a stair or a low beam is no place for a table
                open_ = distance_transform_edt(m) * 0.05
                if s.get("hot") and space.scene.cloth is not None:
                    _t, prim, _n = space.fab_rays.cast(np.column_stack((space.survey.centre(sf.ij), sf.zs + 0.1)), (0.0, 0.0, -1.0), 0.3)
                    on = np.zeros(m.shape, bool)
                    on[ij[:, 0], ij[:, 1]] = (prim >= 0) & (prim < len(space.scene.cloth)) & space.scene.cloth[np.clip(prim, 0, len(space.scene.cloth) - 1)]
                    bare = space.survey.centre(sf.ij)[on[ij[:, 0], ij[:, 1]]]
                else:
                    bare = None
                if as_ == "over":        # what is overhead there, and so how high the thing's foot would hang
                    up, _p, _n = space.fab_rays.cast(np.column_stack((space.survey.centre(sf.ij), sf.zs + 1.7)), (0.0, 0.0, 1.0), 6.0)
                    foot = np.full(m.shape, np.inf)
                    foot[ij[:, 0], ij[:, 1]] = up + 1.7 - _h
                step = max(1, round(min(0.5, GRID * max(1.0, (sf.area / WIDE) ** 0.5)) / 0.05))     # a yard is not asked every hand's width
                pick = ((sf.ij % step) == 0).all(1) & sf.stood
                long_x = np.ptp(sf.ij[:, 0]) >= np.ptp(sf.ij[:, 1])
                turns = (0, 90, 180, 270) if t.users or t.raw.get("front") else (0, 90)
                square = getattr(space, "square_to", None)       # outdoors: the line a thing there is set square to
                for c, g, z in zip(space.survey.centre(sf.ij[pick]), ij[pick], sf.zs[pick]):
                    if far(c, v):
                        continue
                    room = float(open_[g[0], g[1]])
                    pull = _pull(wants, c, v) - 1.2 * i - (0 if t.body.flat else 0.5 * _way(space, c, v))
                    if as_ == "over":
                        i0, j0 = max(g[0] - 8, 0), max(g[1] - 8, 0)      # it is tied to the lowest within reach of the spot
                        hangs = float(foot[i0:g[0] + 9, j0:g[1] + 9].min())
                        if not np.isfinite(hangs):
                            continue
                        pull -= 1.5 * (hangs < HEADWAY)      # too high is let down on a cord; too low has nothing for it
                        out.append((pull + 0.03 * number(*np.round(c, 2)), "over", ([float(c[0]), float(c[1]), float(z)], 0.0)))
                        continue
                    if room < min(w, d) / 2:
                        continue
                    line = square(c) if square else 0.0
                    for yaw in turns:
                        along = (yaw % 180 == 0) == long_x if w >= d else (yaw % 180 == 0) != long_x
                        e = np.array([w, d] if yaw % 180 == 0 else [d, w]) / 2 - 0.02
                        if line:
                            yaw += line
                            cs, sn = abs(np.cos(np.radians(yaw))), abs(np.sin(np.radians(yaw)))
                            e = np.array([w * cs + d * sn, w * sn + d * cs]) / 2 - 0.02
                        if not t.body.flat and ((held[:, 0] < c[0] + e[0]) & (held[:, 2] > c[0] - e[0])
                                                & (held[:, 1] < c[1] + e[1]) & (held[:, 3] > c[1] - e[1])).any():
                            continue
                        gap = np.maximum(np.maximum(solid[:, 0] - c[0] - e[0], c[0] - e[0] - solid[:, 2]),
                                         np.maximum(solid[:, 1] - c[1] - e[1], c[1] - e[1] - solid[:, 3]))
                        tight = float(np.clip((ROUND - gap) / ROUND, 0, 1).max(initial=0))
                        if t.body.flat and (gap < -0.15).any():     # a mat is seen, not lost under a table
                            continue
                        half = d / 2 if along else max(w, d) / 2
                        out.append((pull + 0.25 * min(1.0, max(0.0, room - half)) + 0.15 * along
                                    - (0 if t.body.flat else 0.6 * tight)
                                    - (0 if bare is None else 3 * float((np.abs(bare - c) <= e).all(1).sum()) * 0.0025 / float(4 * e.prod()))
                                    + 0.03 * number(*np.round(c, 2), yaw), "free",
                                    ([float(c[0]), float(c[1]), float(z)], float(yaw))))
    out.sort(key=lambda r: -r[0])
    first, rest, seen = [], [], []
    clear = getattr(space, "clear_of", None) if not t.body.flat else None      # outdoors: the ground kept free, known cell by cell
    for r in out:
        how, w_ = r[1], r[2]
        if clear and how in ("wall", "free") and as_ != "hung":
            f = w_[0]
            why = clear(t.body, *((np.asarray(f.a) + np.asarray(f.tan) * w_[1] + np.asarray(f.into) * (d / 2 + 0.02),
                                   np.degrees(np.arctan2(f.into[1], f.into[0])) + 90.0) if how == "wall" else (f[:2], w_[1])))
            if why:
                placer._why(t, f"it would stand {why}")
                continue
        at = np.array([*(np.asarray(w_[0].a) + np.asarray(w_[0].tan) * w_[1]), w_[0].floor] if how == "wall" else w_[0][:3])
        turn = np.arctan2(w_[0].into[1], w_[0].into[0]) if how == "wall" else np.radians(w_[1]) if how == "free" else 0.0
        key = np.r_[at, np.cos(turn), np.sin(turn)]
        if len(seen) < MOST and not (len(seen) and (np.linalg.norm(np.array(seen) - key, axis=1) < APART).any()):
            seen.append(key)
            first.append(r)
        else:
            rest.append(r)
    return first[:MOST // 2] + sorted(first[MOST // 2:] + rest, key=lambda r: -r[0])


def places(placer, t, ctx):
    """The best places of a thing that says only how it stands, as the relations' own generators give them."""
    from .lay import number
    from .proposal import Unplaced
    seed = str(t.raw.get("seed") or placer.space.scene.room)
    rows = candidates(placer, t, ctx, lambda *a: number(seed, t.id, *a))
    s = t.raw["stands"]
    given = 0
    if s.get("as") == "berth":
        for role in dict.fromkeys(q["role"] for q in placer.space.reserves if is_bed(q["role"]) and q["id"] not in ctx.filled):
            try:
                exact = next(placer._fills(type(t)(t.id, dict(t.raw, fills=role), "fills", body=t.body, users=t.users,
                                                 takes=t.takes), ctx))
            except Unplaced as e:
                placer._why(t, e.why.text)
                continue
            p, on, notes, allow = exact
            yield exact
            for d in NUDGE:         # a hand's width off it, where the kit's own spot leaves too little room to pass
                for a in range(0, 360, 45):
                    q = placer._posed(t, [p.at[0] + d * np.cos(np.radians(a)), p.at[1] + d * np.sin(np.radians(a)), p.at[2]], p.yaw)
                    yield q, on, notes, allow
    for n, (score, how, where) in enumerate(rows):
        if given >= MOST:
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

