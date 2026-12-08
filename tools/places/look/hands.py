"""The hands' own rules beyond a move: the decks of a structure and their height over the ground (what `move` and
`sink` report), a duplicate's own seat and reason, and one flight of steps laid from a deck or a door down to the
ground the way the streets stage lays them (tools/places/draft/walk.py: the place's own steps pieces first, then
its decks' kit; hung square off the deck's edge, its top tread at the deck's height, its foot where a tread meets
the ground). Numbers only; verbs.py turns them into ops."""
from __future__ import annotations

import copy
import math

from tools.places.look import geom


def _walk():
    from tools.places.draft import walk
    return walk


UNIT_KINDS = ("house", "walkway", "bridge", "dock", "small", "boat", "thing", "added")


def units_of(sc):
    """The place's units (tools/places/units.py) as the scene stands, read once per scene."""
    if getattr(sc, "_units", None) is None:
        from tools.places import units
        sc._units = units.Place(sc.place_id, scene=sc)
    return sc._units


def thing(sc, name: str, piece: bool = False) -> dict:
    """What a hand acts on: a unit by its id (house.<room>, walkway.03, ...) as its own pieces, else the scene's thing.
    A house's body is never moved without its deck: a thing holding a body but not all of its unit's decks is refused
    unless `piece` (the agent means that one piece)."""
    head = name.split(".", 1)[0].lower()
    if sc.space == "exterior" and head in UNIT_KINDS:
        pl = units_of(sc)
        u = pl.unit(name)
        ids = [i for v in u["pieces"].values() for i in v if i in sc.by_id]
        return sc._of(u["id"], "unit", [sc.by_id[i] for i in ids])
    th = sc.resolve(name)
    if piece or sc.space != "exterior":
        return th
    got = {p["id"] for p in th["pieces"]}
    for u in units_of(sc).units:
        body, deck = set(u["pieces"].get("body", [])), set(u["pieces"].get("deck", []))
        if u["kind"] == "house" and body & got and deck - got:
            raise ValueError(f"{name} holds the body of {u['id']} but not its deck: a house moves with its platform. "
                             f"Act on the unit ({u['id']}) or give --piece to move that piece alone")
    return th


def decks(sc, rows: list[dict], named: bool = False) -> list[tuple[dict, float, tuple]]:
    """The deck pieces among rows (floors, platforms, planks: a level walked top): [(row, deck height, own rect)].
    `named`: the rows are the thing a hand named to lay steps from, so a carried walk piece (a row with a `walk`
    height) the source filed as a static is read for its deck as a building is."""
    rows = [r for r in rows if r.get("pos")]
    try:
        got = _walk().decks(rows, sc.bases)
    except Exception:  # noqa: BLE001  a model whose collision cannot be read is no deck the tool can measure
        got = []
    have = {id(t[0]) for t in got}
    for r in rows:
        if id(r) not in have and (r.get("kind") == "building" or named and r.get("walk") is not None):
            b = sc.bases.get(r["base"]) or {}
            d = platform_top(b)
            if d is None:   # a walkway's own level deck: a flight may leave its end as from any deck
                try:
                    d = _walk().deck_rect(b)
                except Exception:  # noqa: BLE001
                    d = None
            if d is not None:
                got.append((r, r["pos"][2] + d[0] * float(r.get("scale") or 1.0), d[1]))
    return got


def platform_top(base: dict) -> tuple[float, tuple] | None:
    """A house's own platform (a stilt base whose model is no walkway, e.g. blackwood/house04platform.nif): its
    flat top, (height over the origin, (x0, y0, x1, y1)) of the upward faces at the piece's top, when they are at
    least DECK_MIN wide both ways; None otherwise. The house's deck one leaves its door by."""
    from tools.places import check as C
    from tools.places.draft import paths
    m, bb = str(base.get("model") or "").lower(), base.get("bounds")
    if not m or not bb or "platform" not in m or paths.walked(base):
        return None
    try:
        up = C._up_faces(m, [*bb[0], *bb[1]])
    except Exception:  # noqa: BLE001
        return None
    if not len(up):
        return None
    top = float(up[:, :, 2].max())
    up = up[abs(up[:, :, 2] - top).max(axis=1) <= C.ON_TOP]
    lo, hi = up[:, :, :2].min(axis=(0, 1)), up[:, :, :2].max(axis=(0, 1))
    if min(hi[0] - lo[0], hi[1] - lo[1]) < paths.DECK_MIN:
        return None
    return round(top, 1), (float(lo[0]), float(lo[1]), float(hi[0]), float(hi[1]))


def deck_heights(sc, rows: list[dict], dx: float = 0.0, dy: float = 0.0, dz: float = 0.0) -> list[dict]:
    """Each deck piece's walked top over the ground under its middle, as it stands (`seated` z) and after a move of
    dx, dy, dz: [{id, edid, over, after}]."""
    out = []
    seated = {r["id"]: r for r in sc.refs.values()} if hasattr(sc, "refs") else {}
    w = _walk()
    for r, top, rect in decks(sc, [seated.get(r["id"], r) for r in rows]):
        cx, cy = w.to_world(r, (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2)
        g0, g1 = sc.ground.height(cx, cy), sc.ground.height(cx + dx, cy + dy)
        out.append({"id": r["id"], "edid": (sc.bases.get(r["base"]) or {}).get("edid"),
                    "over": None if g0 is None else round(top - g0, 1),
                    "after": None if g1 is None else round(top + dz - g1, 1)})
    return out


def own_seat(sc, r: dict, nr: dict, group: set[str]) -> tuple[dict, float]:
    """A copy's own seat where it stands, and its height there: a seat on the ground (ground, above, stilts, water,
    clear) is the original's rule, measured afresh at the copy's spot; a piece the original stood on that is not
    copied is never the copy's: it goes on what is under it at the height it comes to, else on the ground at the
    original's height over its own ground. A room's copies keep their height (free)."""
    from tools.places.seat import reference_z
    z0 = (sc.refs.get(r["id"]) or r)["pos"][2]
    s = copy.deepcopy(r.get("seat") or {"mode": "free"})
    if sc.space != "exterior" or s.get("mode", "free") == "free":
        return {"mode": "free"}, z0
    rz, foot = (r.get("rot") or [0, 0, 0])[2], s.get("foot")
    g0 = reference_z(sc.ground, "ground", r["pos"][0], r["pos"][1], rz, foot)
    g1 = reference_z(sc.ground, "ground", nr["pos"][0], nr["pos"][1], rz, foot)
    over = z0 - g0 if g0 is not None else 0.0
    if s["mode"] != "on":
        base = reference_z(sc.ground, s["mode"], nr["pos"][0], nr["pos"][1], rz, foot)
        return s, (base + float(s.get("dz", 0.0))) if base is not None else z0
    z = (g1 + over) if g1 is not None else z0
    others = [p for p in sc.pieces if p["id"] not in group]
    sup = geom.support_under(others, nr["pos"][0], nr["pos"][1], z, geom.FLOAT_TOL)
    if sup and sup in sc.refs:
        return {"mode": "on", "on": sup, "dz": round(z - sc.refs[sup]["pos"][2], 3)}, z
    return {"mode": "ground", "dz": round(over, 3)} | ({"foot": foot} if foot else {}), z


def duplicate_rows(sc, rows: list[dict], dx: float, dy: float, why: str, new_id) -> list[dict]:
    """The copies of rows moved by dx, dy: each its own id, its own reason, seated where it stands (a copy seated on
    another copied piece goes on that piece's copy)."""
    ids = {r["id"]: new_id(i) for i, r in enumerate(rows)}
    out = []
    for r in rows:
        nr = {k: v for k, v in copy.deepcopy(r).items()
              if k not in ("src", "why", "why_tier", "tier", "need", "door", "_filed_pos")}
        nr["id"] = ids[r["id"]]
        nr["pos"] = [round(r["pos"][0] + dx, 3), round(r["pos"][1] + dy, 3), r["pos"][2]]
        on = (r.get("seat") or {}).get("on")
        if on in ids:   # on another copied piece: on that piece's copy, as the original stands on the original
            nr["seat"] = dict(r["seat"], on=ids[on])
        else:
            nr["seat"], z = own_seat(sc, r, nr, set(ids) | set(ids.values()))
            nr["pos"][2] = round(z, 3)
        nr["why"] = why
        nr["tier"] = "AGENT_INVENTED"
        out.append(nr)
    return out


def steps_bases(sc) -> list[str]:
    """The steps pieces a flight may be laid with: the place's own (commonest first), then its decks' kit."""
    from collections import Counter
    w = _walk()
    rows = list(sc.refs.values())
    got = Counter(r["base"] for r in rows if w.is_steps(r, sc.bases))
    out = sorted(got, key=lambda b: (-got[b], b))
    try:
        for k, b in w.kit_steps({r["base"] for r, _, _ in w.decks(rows, sc.bases)}, sc.bases).items():
            sc.bases.setdefault(k, b)
            if k not in out:
                out.append(k)
    except Exception:  # noqa: BLE001  no catalogue: the place's own steps only
        pass
    return out


def edge_toward(sc, d: dict, rect: tuple, to_xy) -> tuple[tuple, tuple]:
    """The middle of the deck's edge facing a point, and the unit plan direction off it (square to the edge)."""
    w = _walk()
    x0, y0, x1, y1 = rect
    best = None
    for mx, my, ox, oy in (((x0 + x1) / 2, y1, 0, 1), ((x0 + x1) / 2, y0, 0, -1), (x1, (y0 + y1) / 2, 1, 0),
                           (x0, (y0 + y1) / 2, -1, 0)):
        a = w.to_world(d, mx, my)
        far = w.to_world(d, mx + ox, my + oy)
        o = (far[0] - a[0], far[1] - a[1])
        n = math.hypot(*o)
        o = (o[0] / n, o[1] / n)
        dist = math.dist(a, to_xy[:2])
        toward = (to_xy[0] - a[0]) * o[0] + (to_xy[1] - a[1]) * o[1]
        if toward > 0 and (best is None or dist < best[0]):
            best = (dist, a, o)
    if best is None:
        raise ValueError("no edge of that deck faces the point")
    return best[1], best[2]


FLIGHT_WALKED = 0.8   # a flight's tread line rises at most this per unit of run (about 39 degrees): the build's walking
#                      mesh reads a steeper one (a 44-degree platform stair) as a wall, so no one walks up it


def flight_slope(fl: dict) -> float:
    """A flight's rise per unit of run, from its top tread to its foot (walk.flight's profile)."""
    run = abs(fl["us"][-1] - fl["us"][0])
    return (fl["zs"][0] - fl["zs"][-1]) / run if run else float("inf")


def lay_steps(sc, deck_row: dict, to_xy, new_id: str, why: str) -> dict:
    """One flight from a deck piece's edge facing to_xy down to the ground: the first steps piece (steps_bases order)
    whose foot meets the ground the bank buries least of; hung on the deck (seat `on`), its foot resting where a
    tread meets the ground. Returns {row, top, foot, base, tried}; raises when no piece of the kit comes down."""
    w = _walk()
    base = sc.bases.get(deck_row["base"]) or {}
    dr = w.deck_rect(base) or platform_top(base)
    if dr is None:
        raise ValueError(f"{deck_row['id']} has no level deck to hang steps from")
    dz = deck_row["pos"][2] + dr[0] * float(deck_row.get("scale") or 1.0)
    a, o = edge_toward(sc, deck_row, dr[1], to_xy)
    tried, cand = [], []
    for sb in steps_bases(sc):
        fl = w.flight(sc.bases.get(sb) or {})
        if fl is None:
            continue
        if flight_slope(fl) > FLIGHT_WALKED:
            tried.append({"base": sb, "edid": (sc.bases.get(sb) or {}).get("edid"), "lands": False,
                          "why": f"too steep for the walking mesh ({flight_slope(fl):.2f} rise per run)"})
            continue
        pos, rot, seat = w.hang(fl, deck_row, dz, a, o)
        landed, buried = w.landing(fl, pos[2], a, o, sc.ground)
        tried.append({"base": sb, "edid": (sc.bases.get(sb) or {}).get("edid"), "lands": landed is not None})
        if landed is None:
            continue
        cand.append((round(buried / w.BURY), math.dist(landed[:2], to_xy[:2]), sb, pos, rot, seat, landed))
    if not cand:
        raise ValueError(f"no steps piece of the place's kit comes down to the ground from that edge: {tried}")
    cand.sort(key=lambda t: t[:2])
    _, _, sb, pos, rot, seat, landed = cand[0]
    row = {"id": new_id, "base": sb, "kind": "building", "pos": pos, "rot": rot, "scale": 1.0, "layer": "place",
           "flags": [], "src": None, "seat": seat, "why": why, "tier": "AGENT_INVENTED"}
    return {"row": row, "top": [round(a[0]), round(a[1]), round(dz)], "foot": [round(float(v)) for v in landed],
            "base": sb, "edid": (sc.bases.get(sb) or {}).get("edid"), "tried": tried}


def deck_of(sc, th, near_xy) -> dict:
    """The deck piece a flight leaves from: of a thing's deck pieces the one nearest the point; for a door, the deck
    under where one comes out of it."""
    rows = [sc.refs[p["id"]] for p in th["pieces"] if p["id"] in sc.refs]
    if th["kind"] == "door":
        p = th["pieces"][0]
        at = (p.get("door") or {}).get("arrival") or [p["m"][0][3], p["m"][1][3], p["m"][2][3]]
        sup = geom.support_under(sc.pieces, at[0], at[1], at[2] + 8, 64)
        if not sup:
            raise ValueError("no deck where one comes out of that door: name the deck")
        rows = [sc.refs[sup]]
    ds = decks(sc, rows, named=True)
    if not ds:
        raise ValueError(f"{th['name']} has no deck piece to lay steps from")
    w = _walk()
    return min(ds, key=lambda t: math.dist(w.to_world(t[0], (t[2][0] + t[2][2]) / 2, (t[2][1] + t[2][3]) / 2), near_xy[:2]))[0]


# ---------- a swap (the like-for-like swap pass, place-adapt) ----------
def reseat_dz(sc, r: dict, nr: dict) -> tuple[float, dict]:
    """How far the new row must rise (+) or drop so its mesh's underside stands where the old mesh's did, and both
    footprints (the meshes' plan extents in metres: width, depth, height) at the same pose."""
    from tools.places import shape
    pa, pb = shape.posed(sc.piece(r)), shape.posed(sc.piece(dict(nr, pos=r["pos"])))

    def fp(p):
        return [round(float(p.hi[i] - p.lo[i]) / geom.UNITS_PER_M, 2) for i in range(3)]
    return float(pa.low() - pb.low()), {"footprint_before": fp(pa), "footprint_after": fp(pb),
                                        "mesh": bool(pa.mesh and pb.mesh)}


def cuts(sc, row: dict, skip: set, margin: float = 6.0) -> dict[str, dict]:
    """What a row's mesh cuts into by more than margin: {id: {id, edid, depth}}. A thing resting on it, or it resting
    on a thing, is no cut (shape.overlap counts only crossing height spans)."""
    from tools.places import shape
    me = shape.posed(sc.piece(row))
    out = {}
    for p in sc.pieces:
        if p["id"] in skip or p["id"] == row["id"] or p.get("kind") in ("marker", "light", "other"):
            continue
        hit = shape.overlap(me, shape.posed(p), margin)
        if hit:
            out[p["id"]] = {"id": p["id"], "edid": p.get("edid"), "depth": hit["depth"]}
    return out


def cuts_into(sc, r: dict, nr: dict, margin: float = 6.0) -> list[dict]:
    """What the new piece cuts into that the old one did not, or cuts deeper (a shell both stand in by the same
    depth is no new cut): [{id, edid, depth}], deepest first."""
    old = cuts(sc, r, {nr["id"]}, margin)
    new = cuts(sc, nr, {r["id"]}, margin)
    got = [c for k, c in new.items() if k not in old or c["depth"] > old[k]["depth"] + margin]
    return sorted(got, key=lambda x: -x["depth"])[:8]




FACES = {"+y": (0.0, 1.0, 0.0), "-y": (0.0, -1.0, 0.0), "+x": (1.0, 0.0, 0.0), "-x": (-1.0, 0.0, 0.0)}
ROOF_FOOT = 8.0   # `flush --roof`: the piece's underside band (model units over its lowest point) its footprint is read from


def _about(axis, a: float):
    """The rotation by a (radians) about a unit axis (Rodrigues)."""
    import numpy as np
    k = np.asarray(axis, float)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def _struck(h, target: dict) -> None:
    from tools.places.look import rays
    if h is None:
        raise ValueError(f"no hit: the ray struck nothing; aim at {rays.label(target)} from another heading or height")
    if h["piece"]["id"] != target["id"]:
        raise ValueError(f"the ray struck {rays.label(h['piece'])} before {rays.label(target)}, at "
                         f"{','.join(f'{v:.0f}' for v in h['point'])}: aim past it, or set the piece on that one")


def flush(target: dict, pieces: list[dict], base_tris, where, height: float | None = None, roof: bool = False,
          scale: float = 1.0, sink: float = 0.0, roll: float = 0.0, face: str = "+y", along: float = 0.0) -> dict:
    """A piece set into the target's surface, by the target's real triangles (tools/places/look/rays.py).

    `where`: ("heading", compass degrees from the target's centre) or ("point", (x, y[, z])). On a wall, a ray
    level at the target's floor + `height` (or the point's z) comes in from outside toward the centre; the piece's
    `face` axis (its model +y unless told) is turned along the face's normal at the hit, its up kept as near upright
    as the face allows (a wall leaning in tilts it back with it), turned `roll` degrees about the normal, and its back
    (its own triangles' least depth along the normal) set `sink` units into the surface. With `roof`, a ray straight
    down onto the target's top at the point (or `along` units out from its centre on the heading): the piece stands
    upright, turned `roll` degrees, its underside at the lowest roof under its footprint less `sink` (a chimney's
    uphill side goes into the pitch, never its downhill side in the air). Refused when nothing is struck, or the
    first thing struck is another piece (named)."""
    import numpy as np
    from tools.places import xform
    from tools.places.look import rays
    TT = rays.world_tris(target)
    if not len(TT):
        raise ValueError(f"{rays.label(target)} has no triangles to set a piece into")
    V = TT.reshape(-1, 3)
    c = (V.min(0) + V.max(0)) / 2
    floor, top = float(V[:, 2].min()), float(V[:, 2].max())
    reach = float(np.linalg.norm(V[:, :2] - c[:2], axis=1).max()) + 64.0
    kind, w = where
    B = np.asarray(base_tris, float).reshape(-1, 3) * float(scale)
    if not len(B):
        raise ValueError("the base has no triangles to set")
    if kind == "heading":
        a = math.radians(float(w))
        out = np.array([math.sin(a), math.cos(a), 0.0])
    else:
        off = np.array([float(w[0]) - c[0], float(w[1]) - c[1], 0.0])
        out = off / max(float(np.linalg.norm(off)), 1e-9)
    if roof:
        xy = np.array([float(w[0]), float(w[1])]) if kind == "point" else c[:2] + out[:2] * float(along)
        down = np.array([0.0, 0.0, -1.0])
        h = rays.first_hit(pieces, [xy[0], xy[1], top + 64.0], down, top - floor + 128.0)
        _struck(h, target)
        R = _about((0, 0, 1), -math.radians(float(roll)))   # clockwise from above, as the game's yaw
        Bw = B @ R.T
        foot = Bw[Bw[:, 2] <= Bw[:, 2].min() + ROOF_FOOT * float(scale)]
        zs = [float(h["point"][2])]
        for fx, fy in foot[:, :2][:: max(1, len(foot) // 64)]:
            g = rays.hit_tris(TT, [xy[0] + fx, xy[1] + fy, top + 64.0], down)
            if g:
                zs.append(top + 64.0 - g[0])
        z = min(zs) - float(sink) - float(Bw[:, 2].min())
        pos = np.array([xy[0], xy[1], z])
    else:
        if kind == "point" and len(w) > 2 and height is None:
            z = float(w[2])
        else:
            z = floor + (float(height) if height is not None else (top - floor) / 2)
        o = np.array([c[0], c[1], z]) + out * reach
        h = rays.first_hit(pieces, o, -out, 2 * reach)
        _struck(h, target)
        n = h["normal"]
        u = np.array([0.0, 0.0, 1.0]) - n * n[2]
        if np.linalg.norm(u) < 0.1:
            raise ValueError(f"the face struck on {rays.label(target)} is level (a top, not a wall): use --roof")
        u /= np.linalg.norm(u)
        f = np.asarray(FACES[face], float)
        ez = np.array([0.0, 0.0, 1.0])
        W = np.column_stack([n, u, np.cross(n, u)])
        Mf = np.column_stack([f, ez, np.cross(f, ez)])
        R = _about(n, -math.radians(float(roll))) @ W @ Mf.T
        Bw = B @ R.T
        pos = h["point"] + n * (-float(sink) - float((Bw @ n).min()))
    m = [list(R[i]) + [float(pos[i])] for i in range(3)] + [[0.0, 0.0, 0.0, 1.0]]
    rot = [round(v % (2 * math.pi), 5) for v in xform.decompose(m)[1]]
    return {"pos": [round(float(v), 2) for v in pos], "rot": rot, "scale": float(scale),
            "hit": [round(float(v), 1) for v in h["point"]], "normal": [round(float(v), 3) for v in h["normal"]],
            "struck": rays.label(h["piece"])}
