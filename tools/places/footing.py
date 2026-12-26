"""Footing: every structure of a place, carried or ours, alone or one piece of a unit, measured foot by foot from its
mesh's real lowest triangles against the ground under each foot, and every outside door's threshold against the
ground touching it. The one seating measure: the build's `footing` check (tools/places/check.py) runs it on the game's
own ground (the built land), `python -m tools.places footing <place> [...]` lists what it finds on the place files.

A structure is any piece the one classifier (classify.py) does not call a plant, tree, rock, ground piece, water,
light, effect, marker, boat, door or loose clutter (place-interiors's), whatever its name says (an "overhang" is a lean-to, not a hanging thing). Its
feet are the mesh's lowest places (look/geom.legs: the local lows within FOOT_BAND of its lowest point, so a deck's
underside over its posts is no foot); a foot a step or more below the body of its underside is a leg.

  floats  a foot stands more than the float tolerance over what is under it (the land, or the highest top or walked
          surface of another standing mesh within a foot's reach: a rock, a deck), and no other solid mesh (the place's
          or the world's) meets that foot: land (under water, the bed: a pile in water stands on the bed), or another
          seated structure's real triangles (its top or walked surface within a foot's reach, or the foot set into
          it: a tent on a scaffold deck, a pile on a rock, a post in a deck), never a plant or a lantern. Every
          leg is judged on its own, never excused by the piece touching something: a lean-to whose back rests on a
          house still floats when its front posts stop short. A piece with no legs (a lantern on its arm, a chimney
          set in a roof, a crate on a deck, a hung banner) is held as a whole by the probe's rules (look/geom.grounding:
          what it rests on, is set into, hangs from or is fixed to, by a chain of holds that reaches the ground, with
          the probe's own tolerance, look/geom.FLOAT_TOL): what `look probe --all` calls floating, now in the build.
  door    a building sunk: an outside door's sill (its mesh's lowest point) has the ground over it by more than the
          door tolerance at either jamb or the middle, on the sill line or up to two paces either side of it: the
          ground climbing a door, a bank in front of an arch. A house is judged by its door, never by its floor:
          Skyrim sets its houses' bodies and walkways deep (Riverwood's farmhouse floors lie 140 units under the
          ground at the median, 360 at worst), and posts and rock feet in the ground are fine.

The leg and door tolerances are Skyrim's own: `python -m tools.places footing --calibrate` measures the same two numbers over
Bethesda's villages on the open world's land (SKYRIM_TOWNS: the walled cities' streets are worldspaces of their own,
which their source bundles do not carry as ground, and Helgen is a fortress ruin), the same kinds as ours (SAME_KINDS
and buildings' doors) and writes footing_calibration.json; each tolerance is
the 99th percentile there, so a seating as rough as Skyrim's worst one in a hundred passes and nothing rougher.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from tools.game_units import say

CALIBRATION = Path(__file__).with_name("footing_calibration.json")
DOOR_SIDES = (-48.0, -24.0, 0.0, 24.0, 48.0)   # across a door's sill line: where the ground touching it is read
PERCENTILE = 99.0
SKYRIM_TOWNS = ("skyrim.riverwood", "skyrim.dawnstarlocation", "skyrim.dushnikhyallocation")
# the kinds a village of ours stands of; Skyrim's fortress and dungeon kits (models under dungeons/) stand on mountain
# rock its source bundles do not carry, so their feet read as in the air there and are not Skyrim's seating
SAME_KINDS = {"building body", "deck", "span", "post", "steps", "railing", "furniture"}
NOT_MEASURED = {"plant", "tree", "rock", "ground piece", "water", "light", "effect", "marker", "boat", "door", "clutter"}


def tolerances() -> dict:
    """{float, door}: units, from footing_calibration.json."""
    c = json.loads(CALIBRATION.read_text())
    return {k: float(c["tolerance"][k]) for k in ("float", "door")}


def structure(p: dict) -> bool:
    from tools.places.classify import kind_of
    from tools.places.look import geom
    return bool(p.get("resolved") and p.get("model")) and not geom.effect(p) and kind_of(p) not in NOT_MEASURED \
        and not geom.editor_only(str(p["model"]))


def outside_door(p: dict) -> bool:
    """A building's door: no gate in a palisade (a gate stands across a slope), no teleport marker (nothing drawn), no
    door set in rock or the ground by design (a cave's, a mine's, a sewer hole, a hatch: models under dungeons/ or
    clutter/)."""
    from tools.places.look import geom
    m = str(p.get("model") or "").lower().replace("\\", "/")
    return bool(p.get("resolved") and m) and p.get("kind") == "door" and "gate" not in m and "marker" not in m \
        and not m.startswith(("dungeons/", "clutter/", "meshes/dungeons/", "meshes/clutter/")) \
        and "/dungeons/" not in m and not geom.editor_only(m)


def feet_of(S) -> tuple[list[dict], list[dict]]:
    """(legs, feet): a mesh's feet (look/geom.legs) split into legs, which reach down a step or more below the body of
    its underside (a post, a stilt, a lean-to's front poles), and the underside's own low places (a slab, a body)."""
    from tools.places import shape
    from tools.places.look import geom
    feet = geom.legs(S)
    U = S.under[~np.isnan(S.under)]
    body = float(np.median(U)) if U.size else None
    legs = [f for f in feet if body is not None and f["z"] <= body - shape.STEP]
    return legs, [f for f in feet if f not in legs]


def _slung(p: dict, ground, pieces: list[dict], gr: dict, boxes: dict) -> bool:
    """A span slung between two held ends (a rope bridge sagging between two decks): each end line rests on a
    standing piece or on the land (the probe's end rule, look/geom.end_report), whatever its name."""
    from tools.places.classify import kind_of
    from tools.places.look import geom
    if kind_of(p) != "span":
        return False
    ends = geom.end_lines(p)
    if len(ends) < 2:
        return False
    for e in ends:
        r = geom.end_report(e, ground, pieces, p["id"], boxes)
        held = r["held_by"] and gr.get(r["held_by"], {"grounded": True})["grounded"]
        if not (held or (r["over_ground"] is not None and r["over_ground"] <= geom.END_TOL)):
            return False
    return True


def _feet_met(S, ground, others, skip: str, tol: float) -> bool:
    """Every foot of a legless piece's underside within tol of the land under it or meeting another mesh (_held)."""
    from tools.places.look import geom
    for f in geom.legs(S):
        (x, y), z = f["at"], float(f["z"])
        g = ground.height(x, y)
        if g is not None and z - g <= tol:
            continue
        if _held(x, y, z, others(x, y, z, skip)) is None:
            return False
    return True


def _below(x: float, y: float, z: float, posed: list) -> tuple[float | None, str | None]:
    """The highest top or walked surface of another mesh within a foot's reach across (STEP) at or under the foot
    (no higher than STEP over it): what a leg stands over when it stands over a rock or a deck, not over the land."""
    from tools.places import shape
    best, by = None, None
    for oid, o in posed:
        i0 = int(np.floor((x - shape.STEP) / shape.CELL)) - o.i0
        i1 = int(np.floor((x + shape.STEP) / shape.CELL)) - o.i0 + 1
        j0 = int(np.floor((y - shape.STEP) / shape.CELL)) - o.j0
        j1 = int(np.floor((y + shape.STEP) / shape.CELL)) - o.j0 + 1
        i0, j0 = max(i0, 0), max(j0, 0)
        if i0 >= o.under.shape[0] or j0 >= o.under.shape[1] or i1 <= 0 or j1 <= 0:
            continue
        for F in (o.top, o.walk, o.walk_low):
            w = F[i0:i1, j0:j1]
            w = w[~np.isnan(w) & (w <= z + shape.STEP)]
            if w.size and (best is None or float(w.max()) > best):
                best, by = float(w.max()), oid
    return best, by


HOLDS_NOTHING = {"plant", "effect", "marker", "light", "hanging fixture", "boat", "clutter"}   # a fern, a lantern, a boat or a pot holds no leg up


def _held(x: float, y: float, z: float, posed: list) -> str | None:
    """The other solid mesh a leg's foot at (x, y, z) meets, else None: a top or walked surface of it within a foot's
    reach (STEP across, STEP up or down: a tent's pole at a scaffold deck's edge, a pile on a rock), the foot set into
    it (inside its column there: a post in a rock or a deck), or the shape tools' own leg rule (shape.legs_held)."""
    from tools.places import shape
    e = {"reach": z, "reach_at": [x, y], "at": [x, y, z]}
    for oid, o in posed:
        if o.surface_near(x, y, z, shape.STEP, shape.STEP) is not None:
            return oid
        u, t = o.at(x, y, "under"), o.at(x, y, "top")
        if u is not None and t is not None and u - shape.STEP <= z <= t:
            return oid
        if shape.legs_held(e, [(oid, o)], None):
            return oid
    return None


SEAM = 128.0        # how far a kit's wall stands from the wall it is fitted to: a pier and its batter


def _seamed(x: float, y: float, z: float, posed: list) -> str | None:
    """The piece of the same kit whose stone runs past a foot at (x, y, z) within SEAM: a kit builds a house's skirt
    against its terrace's wall, so the foot ends behind stone and shows from nowhere."""
    from tools.places import shape
    for oid, o in posed:
        for r in (24.0, 48.0, 72.0, 96.0, SEAM):
            for a in (-r, 0, r):
                for b in (-r, 0, r):
                    u, t = o.at(x + a, y + b, "under"), o.at(x + a, y + b, "top")
                    if u is not None and t is not None and u - shape.STEP <= z <= t:
                        return oid
    return None


PAVED = 48.0        # how far under a kit's paving a foot may end and be hidden by it: the paving's own stone and a tread


def _paved(x: float, y: float, z: float, own: tuple, posed: list) -> bool:
    """Whether a foot at (x, y, z) ends under floor on every side: at each of eight spots about it a surface of its own
    piece or of the kit's others lies over it within PAVED, three of the eight or more the others' (a house set into its
    terrace's paving, whose skirt no eye reaches; a house over the open has none beyond its own edge)."""
    theirs = 0
    for a, b in ((24, 0), (-24, 0), (0, 24), (0, -24), (24, 24), (24, -24), (-24, 24), (-24, -24)):
        t = _below(x + a, y + b, z + PAVED, posed)[0]
        if t is not None and t > z:
            theirs += 1
            continue
        m = _below(x + a, y + b, z + PAVED, [own])[0]
        if m is None or m <= z:
            return False
    return theirs >= 3


SEEN_FROM = 2048.0  # how far off a gap under a foot is looked for: 29 m
EYE = 120.0         # a standing person's eye over the floor
PACE = 16.0         # units between two readings along a look


def _column(o, x: np.ndarray, y: np.ndarray, what: str) -> np.ndarray:
    """A piece's heights at many points at once, nan where it has none."""
    from tools.places import shape
    F = getattr(o, what)
    i, j = np.floor(x / shape.CELL).astype(int) - o.i0, np.floor(y / shape.CELL).astype(int) - o.j0
    out, ok = np.full(len(x), np.nan), (0 <= i) & (i < F.shape[0]) & (0 <= j) & (j < F.shape[1])
    out[ok] = F[i[ok], j[ok]]
    return out


def _shut_in(x: float, y: float, z: float, g: float, ground, posed: list) -> bool:
    """Whether the gap between a foot at (x, y, z) and the ground at g shows from nowhere a person stands: from the
    ground and each floor under the open sky within SEEN_FROM, 24 ways round and every 2 m, a straight look at the gap's top, middle
    and foot meets rising ground or a piece of the kit on its way (a palace's deep foundation inside its terrace's walls)."""
    a, r = np.meshgrid(np.arange(24) * math.pi / 12, np.arange(128.0, SEEN_FROM + 1, 128.0))
    ex, ey = x + (np.cos(a) * r).ravel(), y + (np.sin(a) * r).ravel()
    land = np.array([np.nan if (h := ground.height(u, v)) is None else h for u, v in zip(ex, ey)], float)
    floors = [(ex, ey, land)] + [(ex, ey, _column(o, ex, ey, k)) for _i, o in posed for k in ("walk", "walk_low")]
    E = np.concatenate([np.column_stack([u, v, h + EYE])[~np.isnan(h) & ~(h < land - 8)] for u, v, h in floors])
    E = np.unique(np.round(E), axis=0)
    under = np.zeros(len(E), bool)                                   # built over: the hollow under a palace, where nobody comes
    for _i, o in posed:
        under |= np.nan_to_num(_column(o, E[:, 0], E[:, 1], "top"), nan=-1e9) > E[:, 2]
    E = E[~under]
    if not len(E):
        return True
    n = int(SEEN_FROM / PACE)
    for h in sorted({round(z - 8.0, 1), round((z + g) / 2, 1), round(g + 24.0, 1)}):
        V = E - [x, y, h]
        far = np.linalg.norm(V[:, :2], axis=1)
        t = (np.arange(1, n) * PACE)[None] / far[:, None]
        on = t < 1.0 - 24.0 / far[:, None]                           # up to an arm's length before the eye
        w, k = np.nonzero(on)
        q = np.array([x, y, h]) + V[w] * t[w, k][:, None]
        met = np.array([(v := ground.height(u, s)) is not None and v >= c for u, s, c in q])
        for _i, o in posed:
            if met.all():
                break
            todo = np.nonzero(~met)[0]
            u, top = _column(o, q[todo, 0], q[todo, 1], "under"), _column(o, q[todo, 0], q[todo, 1], "top")
            met[todo[(u <= q[todo, 2]) & (q[todo, 2] <= top)]] = True
        seen = np.ones(len(E), bool)
        seen[w[met]] = False
        if seen.any():
            return False
    return True


TOUCH = 2.0         # how close two surfaces of one kit are where the kit fits them together


def _carried(S, ground, posed: list, tol: float) -> str | None:
    """The piece of the same kit that a piece wholly clear of the ground is fitted to (a roof's hip on its walls, a
    sister post strapped to a walk's side): no part of it comes down to the land, so its low point is no foot. A
    house with one leg on the ground and another in the air is not one."""
    from scipy.spatial import cKDTree
    cl = S.clearance(ground)
    if cl is None or cl["over"] <= tol or not len(S.P):
        return None
    t = cKDTree(S.P)
    for oid, o in posed:
        q = o.P[((o.P >= S.lo - TOUCH) & (o.P <= S.hi + TOUCH)).all(1)]
        if len(q) and np.isfinite(t.query(q, distance_upper_bound=TOUCH)[0]).any():
            return oid
    return None


def _of_kit(p: dict) -> bool:
    from tools.places import kit_intake
    global _KIT
    if _KIT is None:
        _KIT = {v["model"].lower().replace("\\", "/") for v in kit_intake.load().values()}
    return str(p.get("model") or "").lower().replace("\\", "/").removeprefix("meshes/") in _KIT


_KIT: set | None = None


def measure(pieces: list[dict], ground, world: list[dict] = (), tol: dict | None = None,
            raw: bool = False) -> list[dict]:
    """Every footing fault of these pieces on this ground (`ground.height(x, y)`), worst first. `raw`: every measured
    foot and door with its numbers, faults or not (the calibration's samples)."""
    from tools.places import shape
    from tools.places.classify import kind_of
    from tools.places.look import geom
    tol = tol or tolerances()
    solids = [q for q in list(pieces) + list(world) if geom.solid(q)]
    boxes = {q["id"]: geom.aabb(q) for q in solids}
    lo = np.array([boxes[q["id"]][0] for q in solids]).reshape(-1, 3)
    hi = np.array([boxes[q["id"]][1] for q in solids]).reshape(-1, 3)
    tree = np.array([q.get("kind") == "tree" and "root" not in str(q.get("edid") or "").lower() for q in solids], bool)

    def others(x, y, z, skip, wide=0.0):
        r = wide or shape.STEP + shape.CELL           # a foot's reach across, and the cell its middle stands in
        near = np.nonzero((lo[:, 0] - r <= x) & (x <= hi[:, 0] + r) & (lo[:, 1] - r <= y) & (y <= hi[:, 1] + r)
                          & (lo[:, 2] <= z + shape.STEP) & (hi[:, 2] >= z - tol["float"] - shape.STEP) & ~tree)[0]
        return [(solids[k]["id"], shape.posed(solids[k])) for k in near
                if solids[k]["id"] != skip and kind_of(solids[k]) not in HOLDS_NOTHING]

    # the probe's whole-piece holds (rests on, set into, hangs from, fixed to a wall) and their chains to the ground
    gr = geom.grounding([q for q in pieces if geom.solid(q)], ground, world=list(world))

    def standing(i):
        return i is not None and (i not in gr or gr[i]["grounded"])

    at = {q["id"]: q for q in solids}
    out = []
    for p in pieces:
        if structure(p):
            S = shape.posed(p)
            # a hung or wall-fixed thing hangs; a span's ends rest on what it joins (the probe's end rule): no legs
            legs = feet_of(S)[0] if kind_of(p) not in ("hanging fixture", "wall part", "span") else []
            if not legs:
                # no legs (a lantern on its arm, a chimney in a roof, a crate on a deck, a hung banner): held as a
                # whole by the probe's rules (a chain of holds that reaches the ground), or every low place of its
                # underside meets land or a seated structure's surface (a bench on a porch inside a house's mesh)
                g, cl = gr.get(p["id"]), S.clearance(ground)
                if not g or g["over"] is None or cl is None:
                    continue
                row = {"id": p["id"], "kind": p.get("kind"), "model": p.get("model"), "cluster": p.get("cluster"),
                       "at": [round(v) for v in cl["at"]], "foot_z": cl["z"], "ground": cl["ground"],
                       "over": g["over"], "cells": 0, "leg": False}
                if raw:
                    out.append(dict(row, sample="float" if g["over"] > 0 else "foot",
                                    held_by=None if not g["grounded"] else "grounded"))
                elif not g["grounded"] and not _feet_met(S, ground, others, p["id"], tol["float"]) \
                        and not _slung(p, ground, solids, gr, boxes):
                    out.append(dict(row, fault="floats", by=round(g["over"], 1)))
                continue
            for f in legs:
                (x, y), z = f["at"], float(f["z"])
                g = ground.height(x, y)
                if g is None:
                    continue
                near = others(x, y, z, p["id"])
                below, under_id = _below(x, y, z, [(i, o) for i, o in near if standing(i)])
                if below is not None and below > g:
                    g = below     # the leg stands over another standing mesh's surface (a rock, a deck): that is its seat
                over = z - g
                row = {"id": p["id"], "kind": p.get("kind"), "model": p.get("model"), "cluster": p.get("cluster"),
                       "at": [round(x), round(y)], "foot_z": round(z, 1), "ground": round(g, 1),
                       "over": round(over, 1), "cells": f["cells"], "leg": True}
                if over <= tol["float"]:
                    if raw:
                        out.append(dict(row, sample="foot"))
                    continue
                by = _held(x, y, z, near)   # each leg on its own: on or in a standing mesh
                by = by if standing(by) else None
                if by is None and _of_kit(p):
                    kits = [(i, o) for i, o in others(x, y, z, p["id"], SEAM) if _of_kit(at[i])]
                    by = _seamed(x, y, z, kits) or ("paving" if _paved(x, y, z, (p["id"], S), kits) else None)
                    if by is None:
                        box = np.nonzero((lo <= S.hi + TOUCH).all(1) & (hi >= S.lo - TOUCH).all(1))[0]
                        by = _carried(S, ground, [(solids[k]["id"], shape.posed(solids[k])) for k in box if solids[k]["id"] != p["id"]
                                                  and standing(solids[k]["id"]) and _of_kit(solids[k])], tol["float"])
                    if by is None:
                        far = np.nonzero((lo[:, 0] - SEEN_FROM <= x) & (x <= hi[:, 0] + SEEN_FROM) & (lo[:, 1] - SEEN_FROM <= y)
                                         & (y <= hi[:, 1] + SEEN_FROM) & (lo[:, 2] <= z) & (hi[:, 2] >= g))[0]
                        if _shut_in(x, y, z, g, ground, [(solids[k]["id"], shape.posed(solids[k])) for k in far
                                                         if standing(solids[k]["id"]) and _of_kit(solids[k])]):
                            by = "shut in"
                if raw:
                    out.append(dict(row, sample="float", held_by=by))
                elif by is None:
                    out.append(dict(row, fault="floats", by=round(over, 1)))
        elif outside_door(p):
            def floor_at(x, y, g, pid=p["id"]):     # a built floor over the land there: the floor a walker stands on
                top, _ = _below(x, y, g + COVER, others(x, y, g, pid))
                return top if top is not None and top >= g - COVER else None
            d = door_threshold(p, ground, floor_at)
            if d is None:
                continue
            row = {"id": p["id"], "kind": "door", "model": p.get("model"), "cluster": p.get("cluster"), **d}
            if raw:
                out.append(dict(row, sample="door"))
            elif d["ground_over_sill"] > tol["door"]:
                out.append(dict(row, fault="door sunk", by=d["ground_over_sill"]))
    if raw:
        return out
    # one line a piece: its worst foot
    worst: dict = {}
    for r in out:
        k = (r["id"], r["fault"])
        if k not in worst or r["by"] > worst[k]["by"]:
            worst[k] = dict(r, feet=(worst.get(k) or {}).get("feet", 0) + 1)
        else:
            worst[k]["feet"] += 1
    return sorted(worst.values(), key=lambda r: -r["by"])


COVER = 16.0   # a built surface this near the land's height, or over it, is the floor there: the land under it is hidden


def door_threshold(p: dict, ground, floor_at=None) -> dict | None:
    """The sill (the door mesh's lowest point) against the ground at both jambs and the middle, on the sill line and a
    pace either side of it: the most the ground stands over the sill there, and where. Where a built floor covers the
    land (a tower entrance's raised plinth, a deck), that sample is the building's own floor, not ground, and is not
    read (`floor_at(x, y, ground)` gives the floor's top there, or None)."""
    from tools.places import shape
    S = shape.posed(p)
    m = np.asarray(p["m"], float)
    lo, hi = p["lo"], p["hi"]
    ax = 0 if (hi[0] - lo[0]) < (hi[1] - lo[1]) else 1     # the door's thin axis: across its plane
    w = 1 - ax
    sill = S.low()
    s = float(np.linalg.norm(m[:3, ax])) or 1.0
    best = None
    for t in (0.1, 0.5, 0.9):
        for off in DOOR_SIDES:
            q = [0.0, 0.0, 0.0, 1.0]
            q[w] = lo[w] + (hi[w] - lo[w]) * t
            q[ax] = (lo[ax] + hi[ax]) / 2 + off / s
            q[2] = lo[2]
            X = m @ np.array(q)
            g = ground.height(float(X[0]), float(X[1]))
            if g is not None and floor_at is not None and floor_at(float(X[0]), float(X[1]), g) is not None:
                continue     # the land hidden under a floor is never the ground over a sill
            if g is not None and (best is None or g - sill > best[0]):
                best = (g - sill, float(X[0]), float(X[1]))
    if best is None:
        return None
    return {"sill": round(sill, 1), "ground_over_sill": round(best[0], 1), "at": [round(best[1]), round(best[2])]}


def line(r: dict) -> str:
    where = f"at {r['at'][0]},{r['at'][1]}"
    if r["fault"] == "floats":
        return (f"{r['id']}: floats: a foot of its mesh {say(r['by'])} over the ground "
                f"{where}, nothing under it ({r['feet']} foot/feet; {r.get('model')})")
    return (f"{r['id']}: door sunk: the ground {say(r['by'])} over its sill {where} "
            f"({r.get('model')})")


# ---- the place's owed list ----
OWED = "footing_owed.jsonl"   # beside the place's other owed lists: {id, fault, by, why}, one row a finding
WORSE = 16.0                  # units a listed finding may read more than its row before it is worse: two steps of the
#                               game's land heights (a door's measure differed by 9 between the studio and the game files)


def owed_rows(place_dir: Path) -> list[dict]:
    p = Path(place_dir) / OWED
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.is_file() else []


def apply_owed(found: list[dict], rows: list[dict], place: str = "<place>") -> tuple[list[str], list[str], list[str]]:
    """(failures, owed, notes): a finding is owed when the place's owed list has a row for its piece and fault and it
    reads no more than WORSE over that row (it may have moved or shrunk: a land stroke or a door cut beside it); any
    other finding fails, a listed one grown worse fails, and a row with its ref, fault or measure missing fails. A row
    no finding matches any more is cured: a note says to delete it, never a failure (the game's land and the studio's
    may put a finding at the tolerance either side). Every row names one piece: no pattern, no blanket allowance."""
    fails, owed, notes = [], [], []
    by = {(r.get("id"), r.get("fault")): r for r in rows}
    seen = set()
    for f in found:
        k = (f["id"], f["fault"])
        r = by.get(k)
        if r is None:
            fails.append(line(f))
        elif f["by"] > float(r.get("by") or 0) + WORSE:
            seen.add(k)
            fails.append(f"{line(f)} [worse than owed: {OWED} lists {float(r['by']):.0f}]")
        else:
            seen.add(k)
            owed.append(line(f))
    for k, r in by.items():
        if not k[0] or not k[1] or r.get("by") is None:
            fails.append(f"{OWED}: a row without its ref, fault and measure is not an owed finding: {json.dumps(r)}")
        elif k not in seen:
            fails.append(f"footing: owed row {k[0]} ({k[1]}) names no finding now: delete it "
                         f"(python -m tools.places.owedlist drop {place} {OWED} '{k[0]}|{k[1]}')")
    return fails, owed, notes


# ---- the place's verdict: one function for the build's check and the command ----
def verdict(found: list[dict], place_dir: Path, seated=None, accepted: bool = True) -> tuple[list[str], list[str], list[str]]:
    """(failures, owed, notes) of a place's footing findings, the place rule's verdict wherever footing is read (the
    build's check, `python -m tools.places footing`): a door at its maker's seat (`seated(id)`) is no finding; the
    owed list (apply_owed); with `accepted`, the place's accepted rows
    (place.json draft.accepted_checks, check.apply_accepted; the build's check applies them itself after)."""
    found = [f for f in found if not (f.get("kind") == "door" and f.get("fault") == "door sunk" and seated and seated(f["id"]))]
    fails, owed, notes = apply_owed(found, owed_rows(place_dir), Path(place_dir).name)
    if accepted:
        from tools.places import check as C
        rows = [r for r in C.accepted_checks({"place_dir": place_dir}) if r.get("check") == "footing"]
        res, acc = C.apply_accepted({"footing": fails}, rows)
        fails = res["footing"]
        notes = notes + acc["footing"]
    return fails, owed, notes


def maker_seated(place_id: str):
    """id -> whether the place's outside door is its building's source door at its source seat (doors.at_makers_seat):
    a foot its maker buries stays buried."""
    memo: dict = {}

    def seated(rid: str) -> bool:
        from tools.places.draft import doors as D
        if "exterior" not in memo:
            memo["exterior"] = D.place_inputs(place_id)
        refs, bases, _ = memo["exterior"]
        if rid not in memo:
            d = next((r for r in refs if r.get("id") == rid), None)
            memo[rid] = d is not None and D.at_makers_seat(d, refs, bases)
        return memo[rid]
    return seated


# ---- the place files' scene, and the game's pose and ground over it ----
def scene_pieces(place_id: str, built: dict | None = None):
    """(pieces, world, studio ground) of a place: the look tool's scene (place files, bases, the world's own trees and
    rocks about it). `built`: {ref id: {pos, rot, scale}} as the game has them, which replace the files' poses."""
    from tools.places import xform
    from tools.places.look.scene import Scene
    sc = Scene(place_id)
    pieces = sc.pieces
    if built:
        pieces = []
        for p in sc.pieces:
            b = built.get(p["id"])
            if b:
                p = dict(p, m=xform.matrix(b["pos"], b.get("rot") or [0, 0, 0], float(b.get("scale") or 1.0)))
            pieces.append(p)
    return pieces, sc.world, sc.ground


# ---- calibration: how Skyrim seats the same kinds ----
def calibrate(towns=SKYRIM_TOWNS) -> dict:
    """The two numbers over Bethesda's towns, each town's source seen as a view-only place on its own ground."""
    import subprocess
    from tools.places.look import srcview
    samples: dict[str, list[float]] = {"float": [], "door": []}
    per = {}
    for sid in towns:
        pid = srcview.prepare(sid)       # the town as a view-only place, in the source view's own folders
        r = subprocess.run([sys.executable, "-m", "tools.places.footing", "--sample", pid], capture_output=True,
                           text=True, cwd=str(Path(__file__).resolve().parents[2]), env=srcview.env())
        if r.returncode != 0:
            print(f"{sid}: {r.stderr.strip().splitlines()[-1:] or r.returncode}", file=sys.stderr)
            continue
        got = json.loads(r.stdout)
        per[sid] = {k: {"n": len(v), "p99": round(float(np.percentile(v, PERCENTILE)), 1) if v else None}
                    for k, v in got.items()}
        for k in samples:
            samples[k] += got[k]
    tol = {k: _round_up(float(np.percentile(v, PERCENTILE))) if v else None for k, v in samples.items()}
    out = {"how": f"python -m tools.places footing --calibrate: the {PERCENTILE:.0f}th percentile over Skyrim's towns "
                  "of (float) the height of a structure's leg standing over the ground with nothing under it, (door) the "
                  "most the ground stands over an outside door's sill within two paces of it (0 when under it)",
           "percentile": PERCENTILE, "towns": per, "samples": {k: len(v) for k, v in samples.items()},
           "quantiles": {k: {q: round(float(np.percentile(v, q)), 1) for q in (50, 90, 95, 99)} if v else None
                         for k, v in samples.items()},
           "tolerance": tol}
    CALIBRATION.write_text(json.dumps(out, indent=1) + "\n")
    return out


def _round_up(v: float, step: float = 4.0) -> float:
    return float(max(step, math.ceil(v / step) * step))


def sample(pid: str) -> dict:
    """One Skyrim town's samples, its view place `pid` (run in its own process, under the source view's environment:
    the place folders are read when the look modules are imported)."""
    big = {"float": -1e9, "door": 1e9}   # every foot and door, whatever the tolerance
    from tools.places.look.scene import Scene
    sc = Scene(pid)
    from tools.places.classify import kind_of
    by = {p["id"]: p for p in sc.pieces}
    rows = [r for r in measure(sc.pieces, sc.ground, sc.world, tol=big, raw=True)
            if not str(r.get("model") or "").lower().startswith("dungeons/")
            and (kind_of(by[r["id"]]) in SAME_KINDS if r["sample"] != "door"
                 else str(r.get("model") or "").lower().startswith("architecture/"))]   # a house's door, never one set in a rock
    out: dict[str, list[float]] = {"float": [], "door": []}
    for r in rows:
        if r["sample"] == "door":
            out["door"].append(max(0.0, r["ground_over_sill"]))
            continue
        if r["sample"] == "float" and r["leg"] and r.get("held_by") is None and r["over"] > 0:
            out["float"].append(r["over"])          # a foot over the ground with nothing under it: how far
    return out


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("footing")
def main(argv: list[str]) -> int:
    if argv[:1] == ["--calibrate"]:
        c = calibrate()
        print(json.dumps({k: c[k] for k in ("samples", "quantiles", "tolerance")}, indent=1))
        return 0
    if argv[:1] == ["--sample"]:
        print(json.dumps(sample(argv[1])))
        return 0
    if not argv:
        print("usage: python -m tools.places footing <place> [...] | --calibrate", file=sys.stderr)
        return 2
    bad = 0
    for pid in argv:
        from tools.places import build as B
        pieces, world, ground = scene_pieces(pid)
        fails, owed, notes = verdict(measure(pieces, ground, world), B.PLACES / pid, maker_seated(pid))
        bad += len(fails)
        print(f"{pid}: {len(fails)} footing fault(s) (tolerances {tolerances()}; the place rule's verdict: "
              f"{len(owed)} owed, {len(notes)} accepted or noted)")
        for ln in fails:
            print("  " + ln)
        for ln in owed + notes:
            print("  (" + ln[:200] + ")")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
