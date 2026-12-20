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
