"""The free pose for a thing in a room, found before it is put: every hand verb that places or moves a thing in a room
writes the pose this gives, never a pose typed and tested afterwards.

As the owner's city kit places: a spot its maker authored first (a kit room's reserve, `kit_intake spots`), then free
space found near where the hand points (the kit's ground_dress.furnish: candidates anchored to walls and to the room's
plan, each dropped unless it clears everything there, never forced). The hand names what and roughly where:

- `near`: the point the hand typed; the search walks out from it in rings STEP apart over the room's own plan (its
  shell's hull), each spot in each quarter turn from the hand's own turn, to the room's far wall;
- `wall`: spots along the room's walls, the thing's long side to the wall, both facings;
- `spot`: the kit's reserve (underside x, y, z and turn), tried exactly, then the search near it;
- `within`: a surface it rests on (a table, a shelf): spots over that surface's plan.

With no spot given and nothing to rest on or against named, the room's authored spots of the thing's role come
first (maker_spots: the kit's reserves, or the pieces a carried room's maker stood), nearest the point first.

A spot is good when settle seats it there without pushing it sideways (onto the real surface under it) and the rooms
rule's one judge (rooms_rest.judge) adds no finding: no floater, nothing cut into anything (the kit's own shell and
pieces, hearth kerbs and benches included, by their triangles), a bed or seat usable, a chest's lid free and a side to
open it from, nothing of ours on a stair head, a doorway or an arrival. None within the room: refused, with the count
tried and the commonest reason, as the kit returns an unmet item rather than force it.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

STEP = 16.0        # the rings' spacing (shape.CELL, the cell the shapes are read on)
TURNS = (0, 90, 180, 270)
MOVE_TOL = 0.5     # settle may raise or drop it; a sideways push means the spot itself was not free
LIMIT = 600        # spots judged at most; the nearest come first


def _posed(sc, row: dict):
    from tools.places import xform
    have = {p["id"]: p for p in sc.pieces}
    p = have.get(row["id"])
    if p is None or not p.get("model"):
        return sc.piece(row)
    return dict(p, m=xform.matrix(row["pos"], row.get("rot") or [0, 0, 0], row.get("scale", 1)))


def _ring_spots(cx: float, cy: float, far: float, step: float = STEP):
    for k in range(int(far // step) + 1):
        ring = [(i * step, j * step) for i in range(-k, k + 1) for j in range(-k, k + 1) if max(abs(i), abs(j)) == k]
        ring.sort(key=lambda d: math.hypot(*d))
        for dx, dy in ring:
            yield cx + dx, cy + dy


def _wall_spots(plan, depth: float):
    """Points along each edge of the room's hull, `depth` in from it, with the turn that sets the long side to it."""
    if plan is None:
        return
    pts = plan.points
    for a, b in plan.convex_hull:
        A, B = pts[a], pts[b]
        e = B - A
        L = float(np.hypot(*e))
        if L < STEP:
            continue
        u = e / L
        n = np.array([-u[1], u[0]])
        mid = (A + B) / 2
        c = plan.points.mean(0)
        if np.dot(c - mid, n) < 0:
            n = -n
        yaw = math.degrees(math.atan2(u[1], u[0]))
        for t in np.arange(STEP, L - STEP + 0.1, STEP):
            x, y = A + u * t + n * depth
            yield float(x), float(y), yaw


def beside(sc, nid: str) -> tuple[str, list[float]]:
    """A thing set beside another in a group (a cup by a plate, the next pot along a shelf board): the surface the
    neighbour rests on and the neighbour's point, so the search starts touching it and walks out."""
    from tools.places import settle
    n = next((p for p in sc.pieces if p["id"] == nid), None)
    if n is None:
        raise ValueError(f"--beside: no piece {nid} in this room")
    stands = [q for q in sc.pieces if q["id"] != nid and q.get("model") and settle.bears(q, n)]
    r = settle.rest(n, stands)
    if r is None:
        raise ValueError(f"--beside: {nid} rests on nothing that bears it")
    M = n["m"]
    return r[1], [float(M[0][3]), float(M[1][3]), float(M[2][3])]


def _floor_z(sc, x: float, y: float, z: float) -> float | None:
    """The walked floor at (x, y) on the level of z (the floor under a loft when z is low, the loft when z is on it)."""
    g = getattr(sc, "ground", None)
    if g is None:
        return None
    if hasattr(g, "height_below"):
        h = g.height_below(x, y, z)
        if h is not None:
            return float(h)
    h = g.lowest(x, y) if hasattr(g, "lowest") else g.height(x, y)
    if h is None or float(h) > z + 64.0:   # only a loft over the point: the floor here is taken (a table's place)
        return None
    return float(h)


def _floor_free(sc, x: float, y: float, f: float, r: float, wall: bool, yaw: float) -> bool:
    """Free floor under a thing's footprint before it is judged: the walked floor (cut round what stands, shy of
    walls) at height f under its middle."""
    if getattr(sc, "ground", None) is None or r <= 0:
        return True
    pts = [(0.0, 0.0)]   # its middle: the walked floor stops shy of walls and furniture, the free space says the rest
    c, s_ = math.cos(yaw), math.sin(yaw)
    for dx, dy in pts:
        px, py = x + dx * c - dy * s_, y + dx * s_ + dy * c
        h = _floor_z(sc, px, py, f)
        if h is None or abs(h - f) > 8.0:
            return False
    return True


def surface_spots(q: dict, cell: float = 6.0) -> list[tuple[float, float, float]]:
    """The spots a thing may stand on a piece: its real upward faces (a table top, each shelf board, a chest's lid, a
    sill), one spot per `cell` of each face's plan at that face's height; never its bounds' top."""
    from tools.places import settle, shape
    U = settle._up_faces(shape.posed(q))
    if not len(U):
        return []
    seen, out = set(), []
    for x, y, z in U:
        k = (round(x / cell), round(y / cell), round(z / 4))
        if k not in seen:
            seen.add(k)
            out.append((float(x), float(y), float(z)))
    return out


def find(sc, row: dict, *, near=None, wall: bool = False, spot=None, within: str | None = None, free=None) -> dict:
    """{"pose": {pos, rot} or None, "tried", "why": the commonest reasons spots failed, "from": what found it}.
    The trial poses' shapes are let go when it returns: each was cached by its pose (shape.posed), and a daemon's
    searches kept every one (a room's daemon grew 1.5 to 4.2 GB, 2026-12-20)."""
    from tools.places import shape
    had = set(shape._POSED)
    try:
        return _find(sc, row, near=near, wall=wall, spot=spot, within=within, free=free)
    finally:
        for k in set(shape._POSED) - had:
            del shape._POSED[k]


def _find(sc, row: dict, *, near=None, wall: bool = False, spot=None, within: str | None = None, free=None) -> dict:
    from tools.places import interiors, rooms_rest, settle, shape
    plan = interiors.shell_plan(sc.pieces)
    base_yaw = float((row.get("rot") or [0, 0, 0])[2])
    z0 = float(row["pos"][2])
    p0 = _posed(sc, row)
    S = shape.posed(p0) if p0 and p0.get("model") else None
    half_d = float(min(S.hi[:2] - S.lo[:2]) / 2) if S is not None else 16.0
    cands: list[tuple[float, float, float, float, str]] = []   # x, y, z, yaw (rad), from
    lift = z0 - float(S.low()) if S is not None else 0.0   # origin over underside: a spot gives the underside
    if spot is not None:
        sx, sy, sz, syaw = spot
        cands.append((sx, sy, sz + lift, syaw, "the given spot"))
        near = near or (sx, sy)
    elif not within and not wall and p0 is not None:
        from tools.places import maker_spots
        ref = near if near is not None else row["pos"][:2]
        authored = sorted(maker_spots.matching(maker_spots.spots(sc), p0),
                          key=lambda t: math.hypot(t["underside"][0] - ref[0], t["underside"][1] - ref[1]))
        # no authored spot of its role: the makers' learnt spots in this room, the best first
        for sp in authored or maker_spots.learnt(sc, p0)[:40]:
            x, y, z = sp["underside"]
            cands.append((x, y, z + lift, float(sp["yaw"]), f"{sp['by']} ({sp.get('kit_role') or sp['role']})"))
    nx, ny = (near if near is not None else row["pos"])[:2]
    if within:
        q = next((p for p in sc.pieces if p["id"] == within), None)
        if q is None:
            raise ValueError(f"no piece {within} in this room to put it on")
        for x, y, z in surface_spots(q):
            for t in TURNS:
                cands.append((x, y, z + lift + 0.5, base_yaw + math.radians(t), f"on {within}"))
        # nearest the hand's point in height too: the shelf board it pointed at before the one below
        nz = float(near[2]) if near is not None and len(near) > 2 else z0
        cands.sort(key=lambda c: math.dist((c[0], c[1], c[2] - lift), (nx, ny, nz)))
    elif wall:
        # the thing's plan about its own origin, unturned: its long side goes along the wall and its back 2 units off
        # it, wherever its maker put its origin (a shelf's at its back, a chest's at its middle)
        L0 = shape.posed(_posed(sc, {**row, "pos": [0, 0, 0], "rot": [0, 0, 0]})) if S is not None else None
        lo0, hi0 = (L0.lo[:2], L0.hi[:2]) if L0 is not None else (np.array([-16.0, -16.0]), np.array([16.0, 16.0]))
        box = np.array([[lo0[0], lo0[1]], [hi0[0], lo0[1]], [hi0[0], hi0[1]], [lo0[0], hi0[1]]])
        along = 0.0 if hi0[0] - lo0[0] >= hi0[1] - lo0[1] else 90.0
        for x, y, yaw in _wall_spots(plan, 0.0):
            wx, wy = x, y   # on the wall line
            n = np.asarray(plan.points.mean(0)) - np.array([x, y])
            for flip in (0.0, 180.0):
                a = math.radians(yaw + along + flip)
                R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
                # the room's inward normal at this edge point: the hull edge's own, by _wall_spots' turn
                e = np.array([math.cos(math.radians(yaw)), math.sin(math.radians(yaw))])
                nn = np.array([-e[1], e[0]])
                if np.dot(nn, n) < 0:
                    nn = -nn
                back = float((box @ R.T @ nn).min())
                px, py = wx + nn[0] * (2.0 - back), wy + nn[1] * (2.0 - back)
                f = _floor_z(sc, px, py, z0 - lift)
                if f is not None:
                    cands.append((float(px), float(py), f + lift, a, "along a wall"))
        cands.sort(key=lambda c: math.hypot(c[0] - nx, c[1] - ny))
    if not within:
        far = float(np.max(np.linalg.norm(plan.points - np.array([nx, ny]), axis=1))) if plan is not None else 20 * STEP
        # the hand's own turn through the whole room first, then the other quarter turns: a turn the hand chose is
        # never swapped for another while a spot holds it
        ring = [(x, y, _floor_z(sc, x, y, z0 - lift)) for x, y in _ring_spots(nx, ny, far)]
        for t in TURNS:
            for x, y, f in ring:
                if f is not None:
                    cands.append((x, y, f + lift, base_yaw + math.radians(t),
                                  "free floor near the hand's point" + ("" if t == 0 else f", turned {t} from the turn asked")))
    why: Counter = Counter()
    tried = 0
    from tools.places import freespace
    thing = room = None
    if not within and p0 is not None and cands:   # the room's free space read once: each spot judged on it first
        thing = freespace.Thing(p0)
        # the level asked: the walked floor under the hand's point at the height it gave (a loft's at 239, the room's
        # floor under it at 0); spots on another level are not this search's
        level = _floor_z(sc, nx, ny, z0 - lift)
        level = level if level is not None else z0 - lift   # off the walked floor there: the height the hand gave
        cands = [c for c in cands if abs(c[2] - lift - level) <= 8.0]
        room = free if free is not None else freespace.Room(sc.pieces, level, skip_ids={row["id"]})
    for x, y, z, yaw, src in cands:
        if tried >= LIMIT:
            break
        r = {**row, "pos": [round(x, 2), round(y, 2), round(z, 2)], "rot": [*(row.get("rot") or [0, 0, 0])[:2], round(yaw, 5)]}
        if within:
            r["seat"] = {**(row.get("seat") or {}), "carrier": within}
        q = _posed(sc, r)
        if q is None:
            raise ValueError(f"{row.get('base')}: no mesh to place by")
        if plan is not None and not within and not settle._inside_room(q, plan):
            continue
        if not within and spot is None and not _floor_free(sc, x, y, z - lift, 0.6 * half_d, wall, yaw):
            why["no walked floor under it"] += 1   # the walked floor is cut round what stands: free space first
            continue
        if room is not None and len(thing.P) and room.blocked(thing.at(x, y, z, yaw)):
            why["something solid there"] += 1
            continue
        if room is not None and wall and not freespace.backed(room, thing, x, y, yaw):
            why["no wall at its back"] += 1
            continue
        tried += 1
        if room is not None and len(thing.P):
            # free and level on the real floor: its underside set on the floor's own top there, judged by the room's
            # one judge; nothing is pushed (settle is for a thing on a surface)
            top = room.ground_under(thing.at(x, y, z, yaw))
            if top is not None:
                r["pos"][2] = round(top + lift, 2)
            op = {"op": "ref.add", "ref": r} if row["id"] not in sc.refs else {"op": "ref.move", "id": row["id"], "after": {"pos": r["pos"], "rot": r["rot"]}}
            bad = rooms_rest.added(sc, [op])
            if bad:
                why[bad[0]["rule"]] += 1
                continue
            return {"pose": {"pos": r["pos"], "rot": r["rot"]}, "tried": tried, "from": src, "why": dict(why), "free": True}
        pieces = [p for p in sc.pieces if p["id"] != row["id"]] + [q]
        g = settle.settle(pieces, [row["id"]], {})[0]
        if g.get("left") and not str(g.get("did", "")).startswith("left alone"):
            why[g["did"].split(":")[0]] += 1
            continue
        if abs(g.get("dx", 0)) > MOVE_TOL or abs(g.get("dy", 0)) > MOVE_TOL:
            why["cuts something there"] += 1
            continue
        r["pos"][2] = round(r["pos"][2] + g.get("dz", 0.0), 2)
        op = {"op": "ref.add", "ref": r} if row["id"] not in sc.refs else {"op": "ref.move", "id": row["id"], "after": {"pos": r["pos"], "rot": r["rot"]}}
        bad = rooms_rest.added(sc, [op])
        if bad:
            why[bad[0]["rule"]] += 1
            continue
        return {"pose": {"pos": r["pos"], "rot": r["rot"]}, "tried": tried, "from": src, "why": dict(why)}
    return {"pose": None, "tried": tried, "from": None, "why": dict(why)}


def fits(sc, bases: list[str], *, near, wall=False, spot=None, within=None, rot: float = 0.0) -> list[dict]:
    """For each of a few bases that would serve (chests of two sizes, a lockbox), the pose the finder gives near the
    point, how far from it, its footprint and what it was put by; or why none. The hand chooses the one that suits the
    spot and places it; nothing is written."""
    from tools.places import shape
    out = []
    for b in bases:
        row = {"id": "finder.TRY", "base": b, "pos": [near[0], near[1], float(spot[2]) if spot else 0.0],
               "rot": [0.0, 0.0, math.radians(rot)], "scale": 1.0, "seat": {"mode": "free", "dz": 0.0}}
        p = sc.piece(row)
        if p is None or not p.get("model"):
            out.append({"base": b, "fits": False, "why": "no mesh held for this base"})
            continue
        row["kind"] = p.get("kind")
        S = shape.posed(p)
        size = [round(float(v)) for v in (S.hi - S.lo)]
        got = find(sc, row, near=near, wall=wall, spot=spot, within=within)
        if got["pose"] is None:
            out.append({"base": b, "edid": p.get("edid"), "size": size, "fits": False, "tried": got["tried"], "why": got["why"]})
            continue
        x, y = got["pose"]["pos"][:2]
        out.append({"base": b, "edid": p.get("edid"), "size": size, "fits": True, "pose": got["pose"],
                    "from_point": round(math.hypot(x - near[0], y - near[1]), 1), "by": got["from"]})
    return sorted(out, key=lambda r: (not r["fits"], r.get("from_point", 0)))


NO_BODY = ("tree", "groundcover", "grass", "light", "marker")   # nothing a walker bumps into (the ways check's own rule)


def walk_corridors(files: dict) -> list[tuple]:
    """Each of the place's walks as (id, its line's points in plan, half its width plus a walker's shoulder): the
    corridor the ways check keeps clear (tools/places/ways.py)."""
    from tools.places import ways
    return [(w["id"], [tuple(q[:2]) for q in w["points"]], w["width"] / 2 + ways.SHOULDER) for w in ways.ways(files)]


def in_a_walk(q: dict, walks: list[tuple]) -> str | None:
    """The walk whose corridor the posed piece's real triangles reach into, in plan; None when clear of every one."""
    if not walks:
        return None
    from tools.places.look import rays
    V = rays.world_tris(q).reshape(-1, 3)[:, :2]
    if not len(V):
        return None
    for wid, pts, half in walks:
        for a, b in zip(pts, pts[1:]):
            a_, b_ = np.asarray(a, float), np.asarray(b, float)
            d = b_ - a_
            L = float(d @ d) or 1.0
            t = np.clip(((V - a_) @ d) / L, 0.0, 1.0)
            if float(np.min(np.linalg.norm(V - (a_ + t[:, None] * d), axis=1))) < half:
                return wid
    return None


def find_out(sc, row: dict, *, near=None, rings: int = 12, within: str | None = None) -> dict:
    """Outdoors, the kit's ground_dress way: spots in rings STEP apart out from the hand's point (the hand's own turn,
    then each quarter turn), its height kept as its seat rule gave it, each dropped unless it cuts no hard neighbour
    (a wall, a post, a tree by its collision, a stall, a chest) deeper than contact; none within `rings` rings is
    refused. A light, a marker, an effect and what the row rests in (`--within`) are no obstacle. `within`: the
    piece it stands on (a jar on a pole's top, a pot on a stall): its underside on that piece's real upward faces
    under each spot, a spot with none under it dropped. At most LIMIT poses are judged, the nearest first: a cut
    against a large kit piece costs about a tenth of a second, and the whole of 12 rings at four turns (2,500 poses)
    held a look call over four minutes (South Watch, 2026-12-20)."""
    from tools.places import settle
    from tools.places.check import rests
    nx, ny = (near if near is not None else row["pos"])[:2]
    base_yaw = float((row.get("rot") or [0, 0, 0])[2])
    hard = [p for p in sc.pieces if p.get("model") and p["id"] != row["id"]
            and p.get("kind") not in ("light", "marker", "other", "actor", "sound")]
    hard = [q for q in hard if not rests(row, (getattr(sc, "refs", {}) or {}).get(q["id"]) or q)]
    on = None
    if within:
        from tools.places.look import rays
        from tools.places.seat import top_at
        base = next((p for p in sc.pieces if p["id"] == within), None)
        if base is None:
            raise ValueError(f"--within {within}: no such piece here")
        hard = [q for q in hard if q["id"] != within]
        on = rays.world_tris(base)
        under = _posed(sc, row)
        sole = float((under or {}).get("lo", [0, 0, 0])[2]) * float(row.get("scale") or 1.0)
    walks = walk_corridors(getattr(sc, "files", None) or {}) if row.get("kind") not in NO_BODY else []
    why: Counter = Counter()
    tried = 0
    spots = list(_ring_spots(nx, ny, rings * STEP))
    if on is not None:   # the face nearest the height the hand gave first (a pole's top, not a peg on its side)
        near_in = [(nx + i * 4.0, ny + j * 4.0) for i in range(-8, 9) for j in range(-8, 9)]   # a pole's top is small
        fine = [(x, y, top_at(on, x, y)) for x, y in [*near_in, *spots]]
        fine = [(x, y, t) for x, y, t in fine if t is not None]
        why["nothing of the piece under it"] += len(spots) + len(near_in) - len(fine)
        want = float(row["pos"][2]) + sole
        fine.sort(key=lambda s: (round(abs(s[2] - want) / 8), math.hypot(s[0] - nx, s[1] - ny)))
        spots = [(x, y) for x, y, _ in fine]
        tops = {(x, y): t for x, y, t in fine}
    for x, y in spots:
        if tried >= LIMIT:
            break
        if on is not None:
            z = tops[(x, y)] - sole
        for t in TURNS:
            if tried >= LIMIT:
                break
            zz = z if on is not None else float(row["pos"][2]) + _ground_dz(sc, row, x, y)
            r = {**row, "pos": [round(x, 2), round(y, 2), round(zz, 2)],
                 "rot": [*(row.get("rot") or [0, 0, 0])[:2], round(base_yaw + math.radians(t), 5)]}
            q = _posed(sc, r)
            if q is None or not q.get("model"):
                return {"pose": {"pos": row["pos"], "rot": row.get("rot")}, "tried": 0, "from": "no mesh to judge", "why": {}}
            tried += 1
            way = in_a_walk(q, walks)
            if way:
                why[f"in the walk {way}"] += 1
                continue
            depth, into = settle.cut(q, hard, getattr(sc, "ground", None))
            if depth > settle.CLEAR:
                why[f"cuts {into}"] += 1
                continue
            return {"pose": {"pos": r["pos"], "rot": r["rot"]}, "tried": tried, "from": "free ground near the hand's point",
                    "why": dict(why.most_common(3))}
    return {"pose": None, "tried": tried, "from": None, "why": dict(why.most_common(3))}


def _ground_dz(sc, row: dict, x: float, y: float) -> float:
    """How much the ground rises from the hand's point to (x, y), for a row seated `above` the ground."""
    if (row.get("seat") or {}).get("mode") != "above" or getattr(sc, "ground", None) is None:
        return 0.0
    a, b = sc.ground.height(*row["pos"][:2]), sc.ground.height(x, y)
    return 0.0 if a is None or b is None else float(b - a)
