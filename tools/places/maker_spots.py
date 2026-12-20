"""A room's spots as people made them, for the finder to try first (place-look, Placing a thing): the owner's city kit
authors its rooms' spots with the shell (its reserves, `kit_intake spots`); a carried room's maker authored its own by
furnishing it, so each piece the maker stood (a bed, a table, a shelf, a chest, a seat, a counter) is a spot of that
role at its underside and turn, and what the maker set on it is written with it (each thing's offset on the piece).

`spots(sc)`: the kit's reserves where the room is a kit room, else its maker's pieces from the source cell as the
maker left it (the copy with none of our rows over it). Generated spots (finder's rings and walls) serve only what no
spot here answers.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np

ROLES = [   # (role, words in a piece's editor id or model): the first that matches
    ("access", r"access|idle|marker|wake|guard|vendor"),   # a person's spot, never a thing's
    ("bedroll", r"bedroll|hammock|sleep_?mat|sleeping ?mat|firstmat|secondmat|hay ?bed|haypile"),
    ("bed", r"bed(?!rock)|cot\b|berth|bunk"),
    ("chest", r"chest|trunk|coffer|strongbox|footlocker|lockbox|container|storage"),
    ("seat", r"chair|stool|bench|throne|seat"),
    ("table", r"table|desk"),
    ("counter", r"counter|bar\d|shopcounter"),
    ("shelf", r"shelf|shelves|cupboard|wardrobe|dresser|cabinet|bookcase|rack"),
    ("store", r"barrel|crate|sack|basket|urn|jar"),
    ("work", r"anvil|forge|workbench|tanning|grindstone|smelter|loom|alchemy|enchant|cookingpot|spit"),
]


def role_of(p: dict) -> str | None:
    name = f"{p.get('edid') or ''} {p.get('model') or ''}"
    for role, words in ROLES:
        if re.search(words, name, re.I):
            return role
    return None


def _spot(p: dict, role: str, why: str) -> dict:
    from tools.places import shape
    S = shape.posed(p)
    M = np.asarray(p["m"], float)
    yaw = math.atan2(M[1, 0], M[0, 0])
    return {"role": role, "base": p.get("base"), "edid": p.get("edid"), "by": why,
            "underside": [round(float(M[0, 3]), 1), round(float(M[1, 3]), 1), round(float(S.low()), 1)],
            "pos": [round(float(v), 2) for v in M[:3, 3]], "yaw": round(yaw, 4),
            "extent": [round(float(v), 1) for v in (S.hi - S.lo)], "holds": []}


def spots(sc, place_id: str | None = None) -> list[dict]:
    """The room's authored spots: [{role, base, edid, by, underside, pos, yaw, extent, holds: [{edid, base, offset}]}]."""
    from tools.places import kit_intake, shape
    place_id = place_id or getattr(sc, "place_id", None)
    rd = kit_intake.room_dir(place_id, sc.space) if place_id and sc.space != "exterior" else None
    if rd is not None:
        return [{"role": role_of({"edid": s["role"]}) or s["role"], "kit_role": s["role"], "by": "the kit's reserve", "underside": s["underside"], "pos": s["underside"],
                 "yaw": s["yaw"], "extent": s["extent"], "holds": []} for s in kit_intake.spots(rd)]
    src = getattr(sc, "maker_src", None)
    if src is None:
        return []
    from tools.places import draft_bundle
    rows = [r for r in draft_bundle.copy_space(sc.info, [], src) if r.get("pos") and not r.get("removed")]
    pieces = [p for p in (sc.piece(r) for r in rows) if p and p.get("model")]
    out, big = [], []
    for p in pieces:
        role = role_of(p) if p.get("kind") in ("furniture", "container", "static") else None
        if role:
            s = _spot(p, role, "its maker's piece")
            out.append(s)
            big.append((p, shape.posed(p), s))
    for q in pieces:   # what the maker set on each piece: over its plan, its underside on the piece's top
        if q.get("kind") != "clutter":
            continue
        Q = shape.posed(q)
        c = (Q.lo + Q.hi) / 2
        for p, S, s in big:
            if S.lo[0] <= c[0] <= S.hi[0] and S.lo[1] <= c[1] <= S.hi[1] and S.lo[2] < Q.low() <= S.hi[2] + 8:
                M = np.asarray(p["m"], float)
                off = (np.asarray(q["m"], float)[:3, 3] - M[:3, 3]) @ M[:3, :3]
                s["holds"].append({"edid": q.get("edid"), "base": q.get("base"), "offset": [round(float(v), 1) for v in off]})
                break
    return out


def matching(spots_: list[dict], thing: dict) -> list[dict]:
    """The spots of the thing's own role, nearest first is the finder's to order."""
    r = role_of(thing)
    near = {"chest": {"chest", "store"}, "store": {"chest", "store"}}.get(r, {r})
    return [s for s in spots_ if r and r != "access" and s["role"] in near]


# Spots learnt from how makers stand each role of piece in rooms of its kind (maker_roles.json, measured by
# tools/places/role_census.py over the source interiors we hold), for a room with no authored spot of the thing's
# role: spots along its walls at the makers' gap, each scored by how far its distance from the hearth, a door, a bed
# (a chest) or a table (a seat) falls from the makers' middle, out of a door's swing, the best first. The finder still
# tests each clear.
LEARNT = Path(__file__).with_name("maker_roles.json")


def _stats(role: str, kind: str | None) -> dict:
    import json
    if not LEARNT.exists():
        return {}
    t = json.loads(LEARNT.read_text()).get(role) or {}
    return t.get(kind or "") or t.get("all") or {}


def _fronts(role: str) -> list[float]:
    """The turns that put the role's front into the room, by the census's measured front axis: +y as is, -y turned
    half round; both where makers set it either way about as often (a chest: 220 against 203)."""
    import json
    meta = json.loads(LEARNT.read_text()).get("_meta") or {} if LEARNT.exists() else {}
    cal = (meta.get("calibration") or {}).get(role) or {}
    n, plus, minus = cal.get("n") or 0, cal.get("plus_y") or 0, cal.get("minus_y") or 0
    if not n or abs(plus - minus) < 0.2 * n:
        return [0.0, math.pi]
    return [0.0] if plus > minus else [math.pi]


def kind_of(sc) -> str | None:
    """The census's kind of room for this room, by its name as room_census sorts a cell (a home, an inn, a shop)."""
    from tools.places import room_census
    k = room_census.kind_of(str(sc.space))
    return k if k and k != "other" else None


def learnt(sc, thing: dict, kind: str | None = None, step: float = 16.0) -> list[dict]:
    """Proposed spots for the thing's role by the makers' measured relations, best first:
    [{role, by, underside, yaw, score, why}]. Empty when the role was never measured or the room has no plan."""
    from tools.places import interiors, shape
    role = role_of(thing)
    st = _stats(role, kind or kind_of(sc)) if role and role != "access" else {}
    plan = interiors.shell_plan(sc.pieces)
    if not st or plan is None:
        return []
    S = shape.posed(thing) if thing.get("model") else None
    half = float(min(S.hi[:2] - S.lo[:2]) / 2) if S is not None else 16.0
    hearths = [np.asarray(h[:2], float) for h, _ in interiors._hearths(sc)]
    doors = [np.asarray(p["m"], float)[:2, 3] for p in sc.pieces if p.get("kind") == "door" and p.get("m") is not None]
    beds = [np.asarray(p["m"], float)[:2, 3] for p in sc.pieces if p.get("m") is not None and role_of(p) in ("bed", "bedroll")
            and p.get("kind") == "furniture"]
    tables = [np.asarray(p["m"], float)[:2, 3] for p in sc.pieces if p.get("m") is not None and role_of(p) == "table"]

    def off(v, s):
        if not s or s.get("median") is None:
            return 0.0
        return abs(v - float(s["median"])) / (max(float(s["p90"]) - float(s["p10"]), 1.0) / 2)

    def near(P, pts):
        return min(float(np.hypot(*(P - q))) for q in pts)

    stairs = []   # a stair's plan: no learnt spot on its steps
    for q in sc.pieces:
        if q.get("model") and q.get("m") is not None and interiors.STAIR_WORDS.search(f"{q.get('edid') or ''} {q.get('model')}"):
            S = shape.posed(q)
            stairs.append((S.lo[:2], S.hi[:2]))
    gap = 2.0   # against its wall: the census's wall gap is read from each cell's whole hull and runs wide
    #             (docs/design/where-makers-stand-pieces.md), so the spot stands at contact and the finder seats it
    pts = plan.points
    c = pts.mean(0)
    out = []
    for a, b in plan.convex_hull:
        A, B = pts[a], pts[b]
        e = B - A
        L = float(np.hypot(*e))
        if L < 2 * step:
            continue
        u = e / L
        n = np.array([-u[1], u[0]])
        if np.dot(c - (A + B) / 2, n) < 0:
            n = -n
        yaw = math.atan2(n[1], n[0]) - math.pi / 2   # +y into the room, its back to the wall
        yaws = [yaw + f for f in _fronts(role)]
        for t in np.arange(step, L - step + 0.1, step):
            P = A + u * t + n * (half + gap)
            if doors and near(P, doors) < 100:   # a door's swing and its way through
                continue
            if any((P >= lo - half).all() and (P <= hi + half).all() for lo, hi in stairs):
                continue
            score, why = 0.0, []
            for name, pts_, key in (("the hearth", hearths, st.get("hearth_dist")), ("a door", doors, st.get("door_dist")),
                                    ("a bed", beds if role == "chest" else [], (st.get("bed_rel") or {}).get("dist")),
                                    ("a table", tables if role == "seat" else [], st.get("table_dist"))):
                if pts_ and key:
                    d = near(P, pts_)
                    score += off(d, key)
                    why.append(f"{d:.0f} from {name}")
            if role == "store" and float((st.get("corner_share") or {}).get("share") or 0) > 0.3:
                corner = min(t, L - t) < half + 40
                score += 0.0 if corner else 0.5
                why.append("in a corner" if corner else "along a wall")
            g = getattr(sc, "ground", None)
            fz = (g.lowest(float(P[0]), float(P[1])) if hasattr(g, "lowest") else g.height(float(P[0]), float(P[1]))) \
                if g is not None else None
            if fz is None:
                continue   # no walked floor there: outside the room's floor
            for y in yaws:
                out.append({"role": role, "by": "learnt from makers' rooms", "underside": [round(float(P[0]), 1),
                            round(float(P[1]), 1), round(float(fz), 1)], "yaw": round(y, 4), "score": round(score, 2),
                            "why": ", ".join(why)})
    if out:   # the room's own floor: a spot raised over it stands on a step, a ledge or a loft's edge
        floor = min(s["underside"][2] for s in out)
        out = [s for s in out if s["underside"][2] <= floor + 16.0]
    return sorted(out, key=lambda s: s["score"])
