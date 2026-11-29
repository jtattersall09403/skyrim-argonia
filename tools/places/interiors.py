"""The furnishing checks of a place's rooms and loose things (place-rooms, Each household its own room; place-stock,
Furnishing and clutter): what a hand pass inside a room must leave true, measured from the meshes (tools/places/shape).

  python -m tools.places interiors <place> check [--space S] [--all] [--session]
        floaters, bleeders, lone loose things and ruled rows of one space (every space when none is named);
        --session reads the place as this tree's look session has it
  python -m tools.places interiors <place> alike [--with P ...] the rooms that are near copies of each other: in this
                                                               place, and against the rooms of the places named

- A FLOATER is a piece the probe finds held by nothing (look/geom.faults: no chain of resting reaches a floor).
- A BLEEDER is a hard thing (furniture, a container, clutter) whose mesh cuts into another hard thing or a wall by
  more than BLEED units. Soft things give: a sack, a pillow, a rug, a pelt, clothes, hay and straw may sink into what
  they lie on, and so may a bundle of reed in its heap; they are never counted.
- A LONE loose thing is clutter or a container standing on the floor or the ground with no wall, furniture or
  structure within NEAR and fewer than GROUP-1 other loose things within CLUSTER: "scattered about the floor" (a
  standing light, a lantern or a candle, may stand on its own). In
  house interiors of Skyrim and our source mods, 96% of floor-standing things are within about a metre of a wall or
  furniture and 79% of small things stand in groups of three or more (docs/research/new-art/interior-dressing.md).
  Outdoors the same holds by a stall, a tent, a fire, a rack or a wall.
- A RULED ROW is three or more loose things of one base on one straight line, evenly spaced and turned alike: laid
  by arithmetic, never by a hand.
- By default the three are reported for what a hand placed, moved or swapped; `--all` reads the source's own too.
- Two rooms are ALIKE when they hold nearly the same things (the share of furnishing bases they have in common, by
  count) and in nearly the same places (the share of one room's furniture matched by the same base within MATCH units
  of the same spot, measured from each room's way in, turned to it). A pair over both is a copy: furnish
  one of them again for its own household.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter

BLEED = 8.0        # a hard thing cut this deep into another is a bleeder
NEAR = 72.0        # a loose thing this close to a wall, furniture or structure stands against it (about a metre)
CLUSTER = 96.0     # loose things this close together are one group
GROUP = 3          # a group this big reads as kept together
MATCH = 64.0       # furniture of the same base within this of the same spot is the same arrangement
ALIKE_THINGS = 0.5   # two rooms sharing this share of their furnishing bases (by count)
ALIKE_LAYOUT = 0.3   # and this share of their furniture on the same spots are copies: Windhelm's three rooms on one shell share at most 0.36 and 0.09
SOFT = re.compile(r"sack|pillow|cushion|rug|pelt|fur(?!n)|cloth|tapestry|banner|hay|straw|bedroll|linen|blanket|"
                  r"robe|scatter|cobweb|mat\d|ash|dirt|leaves|moss|debris|bundle|reed", re.I)
LOOSE_KINDS = ("clutter", "container")
LOOSE_WORDS = re.compile(r"bundle|pile|stack|sack|basket|crate|barrel|bucket|firewood|log\d|jar|urn|pot\d", re.I)
ROW_TOL = 6.0      # three or more of one base this near one straight line, evenly spaced and turned alike, were ruled
HARD_KINDS = ("furniture", "container", "clutter", "static")
FIXED_KINDS = ("building", "static", "furniture", "door", "activator", "rock", "tree")


def _edid(p) -> str:
    return f"{p.get('edid') or ''} {p.get('model') or ''}"


def soft(p: dict) -> bool:
    return bool(SOFT.search(_edid(p)))


def _xy(p) -> tuple[float, float]:
    return float(p["m"][0][3]), float(p["m"][1][3])


def cut_depth(a, b, margin: float = BLEED, min_points: int = 3) -> float:
    """How deep b's real surface goes inside a's mesh: b's surface points (its cloud) that lie inside a's plan outline
    by more than margin and between a's underside and top in their column by more than margin; the depth is the
    deepest such point's least distance to a's outline, underside or top. 0 when fewer than min_points do. A thing
    standing on a floor or against a wall leaves the floor's or wall's points at its edge: no cut."""
    import numpy as np
    from tools.places import shape
    if shape.boxes_apart(a, b):
        return 0.0
    P = b.P
    if not len(P):
        return 0.0
    m = ((P[:, 0] > a.lo[0]) & (P[:, 0] < a.hi[0]) & (P[:, 1] > a.lo[1]) & (P[:, 1] < a.hi[1])
         & (P[:, 2] > a.lo[2]) & (P[:, 2] < a.hi[2]))
    P = P[m]
    hull = np.asarray(a.outline(), float)
    if len(P) < min_points or len(hull) < 3:
        return 0.0
    e0, e1 = hull, np.roll(hull, -1, 0)
    d = e1 - e0
    ln = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)
    area = float(np.sum(e0[:, 0] * e1[:, 1] - e1[:, 0] * e0[:, 1]))
    sgn = 1.0 if area > 0 else -1.0
    inside = sgn * ((P[:, None, 0] - e0[None, :, 0]) * d[None, :, 1] * -1 + (P[:, None, 1] - e0[None, :, 1]) * d[None, :, 0]) / ln
    plan = inside.min(1) + shape.CELL / 2   # the hull is of cell middles: its true edge lies half a cell out
    under, top = a.at_many(P[:, :2], "under"), a.at_many(P[:, :2], "top")
    depth = np.minimum(plan, np.minimum(P[:, 2] - under, top - P[:, 2]))
    depth = np.where(np.isnan(depth), -1.0, depth)
    deep = depth > margin
    return float(depth[deep].max()) if int(deep.sum()) >= min_points else 0.0


WALL_CELLS = 8     # two wall faces this many 16-unit cells apart or nearer are one wall's two sides


def _wall_cells(s):
    """A shell's wall cells and the height band each wall holds there (zlo, zhi; nan: no wall): its surface points
    between a hand over its floor and a hand under its top (a hall's open cells hold only its floor and its vault;
    an arch overhead holds only its own band), the thickness between a wall's two faces filled in."""
    import numpy as np
    from tools.places import shape
    P = s.P
    i = np.floor(P[:, 0] / shape.CELL).astype(np.int64) - s.i0
    j = np.floor(P[:, 1] / shape.CELL).astype(np.int64) - s.j0
    ok = (i >= 0) & (i < s.walk_low.shape[0]) & (j >= 0) & (j < s.walk_low.shape[1])
    i, j, z = i[ok], j[ok], P[ok, 2]
    fl, top = s.walk_low[i, j], s.top[i, j]
    mid = np.where(np.isnan(fl), True, z > fl + 40.0) & (z < top - 40.0)
    lo = np.full(s.walk_low.shape, np.inf)
    hi = np.full(s.walk_low.shape, -np.inf)
    np.minimum.at(lo, (i[mid], j[mid]), z[mid])
    np.maximum.at(hi, (i[mid], j[mid]), z[mid])
    face = np.isfinite(lo)
    for axis in (0, 1):    # a wall's two faces hold its thickness between them (a cloud is surface only)
        F, L, H = (face, lo, hi) if axis == 0 else (face.T, lo.T, hi.T)
        for k in range(F.shape[1]):
            idx = np.flatnonzero(F[:, k])
            for a, b in zip(idx[:-1], idx[1:]):
                if 1 < b - a <= WALL_CELLS:
                    L[a + 1:b, k] = np.minimum(L[a + 1:b, k], max(L[a, k], L[b, k]))
                    H[a + 1:b, k] = np.maximum(H[a + 1:b, k], min(H[a, k], H[b, k]))
    occ = np.isfinite(lo) & (hi >= lo)
    return np.where(occ, lo, np.nan), np.where(occ, hi, np.nan)


def shell_cut_depth(s, b, margin: float = BLEED) -> float:
    """How deep b goes into a room's shell (a kit hall, a carried room's walls) by the shell's real surfaces, never
    its box: b's points under the shell's floor (depth below it) or within its wall cells over the floor (depth: the
    plan distance to the nearest open cell). 0 when fewer than 3 points do."""
    import numpy as np
    from tools.places import shape
    if shape.boxes_apart(s, b):
        return 0.0
    P = b.P
    if not len(P):
        return 0.0
    band = getattr(s, "_wall_band", None)
    if band is None:
        band = s._wall_band = _wall_cells(s)
    zlo, zhi = band
    occ = ~np.isnan(zlo)
    i = np.floor(P[:, 0] / shape.CELL).astype(np.int64) - s.i0
    j = np.floor(P[:, 1] / shape.CELL).astype(np.int64) - s.j0
    ok = (i >= 0) & (i < occ.shape[0]) & (j >= 0) & (j < occ.shape[1])
    P, i, j = P[ok], i[ok], j[ok]
    if not len(P):
        return 0.0
    fl = s.walk_low[i, j]
    under = np.where(np.isnan(fl), -1.0, fl - P[:, 2])
    free = np.argwhere(~occ)
    wall = np.full(len(P), -1.0)
    inw = occ[i, j] & np.where(np.isnan(fl), True, P[:, 2] > fl + margin)
    inw &= (P[:, 2] >= np.nan_to_num(zlo[i, j], nan=np.inf) - margin) & (P[:, 2] <= np.nan_to_num(zhi[i, j], nan=-np.inf))
    if inw.any() and len(free):
        q = np.stack([i[inw], j[inw]], 1)
        d = np.sqrt(((q[:, None, :] - free[None, :, :]) ** 2).sum(-1)).min(1) * shape.CELL - shape.CELL / 2
        wall[inw] = d
    depth = np.maximum(under, wall)
    deep = depth > margin
    return float(depth[deep].max()) if int(deep.sum()) >= 3 else 0.0


def bleeders(pieces: list[dict], margin: float = BLEED) -> list[dict]:
    """Hard things another hard thing or a wall cuts into by more than margin, measured both ways (each one's surface
    inside the other's mesh): [{id, edid, into, into_edid, depth}], the smaller of the two named as the bleeder. A
    room's shell piece (look.capture.shell: a kit hall, a carried room's walls) is measured by its real floor and
    walls (shell_cut_depth), never by its columns, and shell pieces are never measured against each other."""
    from tools.places import shape
    from tools.places.look import capture
    shells = [p for p in pieces if p.get("m") is not None and p.get("lo") is not None and capture.shell(p)
              and not soft(p)]
    sid = {p["id"] for p in shells}
    hard = [p for p in pieces if p.get("model") and p.get("kind") in HARD_KINDS and not soft(p) and p["id"] not in sid]
    walls = [p for p in pieces if p.get("model") and p.get("kind") in ("building", "door", "rock") and not soft(p)
             and p["id"] not in sid]
    out = []
    for a in hard:
        pa = shape.posed(a)
        for b in shells:
            pb = shape.posed(b)
            depth = shell_cut_depth(pb, pa, margin)
            if depth > margin:
                out.append({"id": a["id"], "edid": a.get("edid"), "into": b["id"], "into_edid": b.get("edid"),
                            "depth": round(depth, 1)})
    seen = set()
    for a in hard:
        pa = shape.posed(a)
        for b in hard + walls:
            if b["id"] == a["id"] or frozenset((a["id"], b["id"])) in seen:
                continue
            seen.add(frozenset((a["id"], b["id"])))
            pb = shape.posed(b)
            if shape.boxes_apart(pa, pb):
                continue
            depth = max(cut_depth(pa, pb, margin), cut_depth(pb, pa, margin) if b not in walls else 0.0)
            if depth <= margin:
                continue
            va, vb = float((pa.hi - pa.lo).prod()), float((pb.hi - pb.lo).prod())
            small, big = (a, b) if va <= vb or b in walls else (b, a)
            out.append({"id": small["id"], "edid": small.get("edid"), "into": big["id"], "into_edid": big.get("edid"),
                        "depth": round(depth, 1)})
    return sorted(out, key=lambda x: -x["depth"])


def lone(pieces: list[dict], near: float = NEAR, cluster: float = CLUSTER, group: int = GROUP) -> list[dict]:
    """Loose things standing on their own: no wall, furniture or structure within `near` of their mesh, and fewer
    than group-1 other loose things within `cluster`. [{id, edid, nearest, nearest_edid, gap, group}]."""
    from tools.places import shape
    loose = loose_things(pieces)
    fixed = [p for p in pieces if p.get("model") and p.get("kind") in FIXED_KINDS
             and not re.search(r"^fx|marker|interior\d|shell", p.get("edid") or "", re.I)]
    out = []
    for p in loose:
        sp = shape.posed(p)
        best, gap = None, math.inf
        for f in fixed:
            if f["id"] == p["id"]:
                continue
            sf = shape.posed(f)
            if (sf.hi[:2] - sf.lo[:2]).max() > 1400:   # a whole shell or ground piece: walls are measured by its cells
                g = _cell_gap(sp, sf)
            else:
                g = _box_gap(sp, sf)
            if g < gap:
                best, gap = f, g
        if gap <= near:
            continue
        x, y = _xy(p)
        mates = sum(1 for q in loose if q["id"] != p["id"] and math.dist((x, y), _xy(q)) <= cluster)
        if mates + 1 >= group:
            continue
        out.append({"id": p["id"], "edid": p.get("edid"), "nearest": best and best["id"],
                    "nearest_edid": best and best.get("edid"), "gap": round(gap, 1) if gap < math.inf else None,
                    "group": mates + 1})
    return out


def loose_things(pieces: list[dict]) -> list[dict]:
    """Clutter and containers, and the statics that are loose things in all but record type (a reed bundle, a log
    pile, a stack of crates)."""
    return [p for p in pieces if p.get("model") and not re.search(r"marker|^fx|lantern|candle|torch|lamp", p.get("edid") or "", re.I)
            and (p.get("kind") in LOOSE_KINDS or (p.get("kind") == "static" and LOOSE_WORDS.search(p.get("edid") or "")))]


def ruled(pieces: list[dict], tol: float = ROW_TOL) -> list[dict]:
    """Loose things of one base laid by arithmetic: three or more in a straight line (each within tol of it), evenly
    spaced (gaps within a third of each other) and turned alike (within 0.1 rad). Hands heap, lean and turn things;
    a ruler lays rows. [{ids, edid, count, spacing}]."""
    import numpy as np
    by: dict[str, list[dict]] = {}
    for p in loose_things(pieces):
        by.setdefault(p["base"], []).append(p)
    out = []
    for base, ps in by.items():
        if len(ps) < 3:
            continue
        XY = np.array([_xy(p) for p in ps])
        used: set[int] = set()
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                if i in used or j in used:
                    continue
                d = XY[j] - XY[i]
                n = float(np.hypot(*d))
                if n < 1:
                    continue
                u = d / n
                off = np.abs((XY - XY[i]) @ np.array([-u[1], u[0]]))
                line = [k for k in np.flatnonzero(off <= tol) if k not in used]
                if len(line) < 3:
                    continue
                t = np.sort((XY[line] - XY[i]) @ u)
                gaps = np.diff(t)
                yaw = [math.atan2(ps[k]["m"][1][0], ps[k]["m"][0][0]) for k in line]
                turn = max(abs(math.remainder(a - yaw[0], 2 * math.pi)) for a in yaw)
                if gaps.min() > 1 and gaps.max() <= 1.34 * gaps.min() and turn <= 0.1:
                    used.update(int(k) for k in line)
                    out.append({"ids": [ps[k]["id"] for k in line], "edid": ps[i].get("edid"), "count": len(line),
                                "spacing": round(float(gaps.mean()), 1)})
    return out


def _box_gap(a, b) -> float:
    dx = max(b.lo[0] - a.hi[0], a.lo[0] - b.hi[0], 0.0)
    dy = max(b.lo[1] - a.hi[1], a.lo[1] - b.hi[1], 0.0)
    dz = max(b.lo[2] - a.hi[2], a.lo[2] - b.hi[2], 0.0)
    return float(math.sqrt(dx * dx + dy * dy + dz * dz))


def _cell_gap(a, b) -> float:
    """The plan distance from a's box to the nearest cell of b standing taller than a person's knee over a's
    underside within a's height (a wall of a shell, never its floor)."""
    import numpy as np
    from tools.places import shape
    ii, jj = np.nonzero(~np.isnan(b.top) & (b.top >= a.low() + 40) & (b.under <= a.top_z()))
    if not len(ii):
        return math.inf
    cx = (b.i0 + ii + 0.5) * shape.CELL
    cy = (b.j0 + jj + 0.5) * shape.CELL
    dx = np.maximum(np.maximum(a.lo[0] - cx, cx - a.hi[0]), 0)
    dy = np.maximum(np.maximum(a.lo[1] - cy, cy - a.hi[1]), 0)
    return float(np.sqrt(dx * dx + dy * dy).min())


def furnishing(pieces: list[dict]) -> list[dict]:
    """The pieces that furnish a room: furniture, containers and clutter (never its shell, lights, markers or effects)."""
    return [p for p in pieces if p.get("kind") in ("furniture", "container", "clutter", "static")
            and not re.search(r"^fx|marker|interior|shell|wall|floor|ceiling|beam|partition|pillar|door|stair",
                              p.get("edid") or "", re.I)]


def layout(pieces: list[dict], door: dict | None) -> list[tuple[str, float, float]]:
    """Each furnishing piece as (base, x, y) in the frame of the room's way in: origin the door, x along it."""
    ox, oy, a = 0.0, 0.0, 0.0
    if door:
        ox, oy = _xy(door)
        a = math.atan2(door["m"][1][0], door["m"][0][0])
    c, s = math.cos(-a), math.sin(-a)
    out = []
    for p in furnishing(pieces):
        x, y = _xy(p)
        dx, dy = x - ox, y - oy
        out.append((p["base"], dx * c - dy * s, dx * s + dy * c))
    return out


def alike(a: list[dict], b: list[dict], door_a: dict | None = None, door_b: dict | None = None) -> dict:
    """How alike two rooms are: `things` (the shared share of their furnishing bases, by count) and `layout` (the
    share of the smaller room's furnishing matched by the same base within MATCH of the same spot from the way in, or
    from the way in mirrored). `copy` when both reach ALIKE_THINGS and ALIKE_LAYOUT."""
    ca, cb = Counter(p["base"] for p in furnishing(a)), Counter(p["base"] for p in furnishing(b))
    tot = sum((ca | cb).values())
    things = sum((ca & cb).values()) / tot if tot else 0.0
    la, lb = layout(a, door_a), layout(b, door_b)
    best = 0.0
    for mirror in (1, -1):
        used, hit = set(), 0
        for base, x, y in la:
            for j, (bb, x2, y2) in enumerate(lb):
                if j not in used and bb == base and math.dist((x, y), (mirror * x2, y2)) <= MATCH:
                    used.add(j)
                    hit += 1
                    break
        n = min(len(la), len(lb))
        best = max(best, hit / n if n else 0.0)
    return {"things": round(things, 2), "layout": round(best, 2), "copy": things >= ALIKE_THINGS and best >= ALIKE_LAYOUT}


def _door_in(sc) -> dict | None:
    """The room's way out to where it opens from (the door a player comes in by)."""
    parent = (sc.info.get("parent") if getattr(sc, "info", None) else None) or "exterior"
    ds = [p for p in sc.pieces if p.get("kind") == "door" and (p.get("door") or {}).get("to_space") == parent]
    return ds[0] if ds else None


def hand_made(sc, also: set | None = None) -> set[str]:
    """The ids a hand placed, moved or swapped in the space: rows with a reason or a tier (added), a room's own
    overrides of its source copy (a moved source piece), and the ids a look session touched (`also`)."""
    ids = {r["id"] for r in sc.refs.values() if r.get("why") or r.get("tier") or ".LOOK" in r["id"]}
    if sc.space != "exterior":
        ids |= {r["id"] for r in (sc.files["spaces"].get(sc.space) or {}).get("refs") or [] if r.get("pos") and not r.get("removed")}
    return ids | (also or set())


def check_space(sc, mine: set | None = None) -> dict:
    """The space's floaters, bleeders, lone loose things and ruled rows. With `mine` (hand_made), bleeders, lone things
    and rows are of the hand's own pieces: a source's own arrangement (Bethesda hooks a chandelier into its beam and
    sets a counter into a wall) is read, not mended."""
    floats = [f for f in sc.faults() if f.get("fault") in ("floats", "floating")]
    bl, ln, rw = bleeders(sc.pieces), lone(sc.pieces), ruled(sc.pieces)
    if mine is not None:
        bl = [b for b in bl if b["id"] in mine or b["into"] in mine]
        ln = [x for x in ln if x["id"] in mine]
        rw = [x for x in rw if set(x["ids"]) & mine]
    return {"space": sc.space, "pieces": len(sc.pieces), "floaters": floats, "bleeders": bl, "lone": ln, "rows": rw}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places interiors")
    ap.add_argument("place")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--space")
    c.add_argument("--all", action="store_true", help="the source's own pieces too, not only the hand's")
    c.add_argument("--session", action="store_true", help="the place as this tree's look session has it")
    al = sub.add_parser("alike")
    al.add_argument("--session", action="store_true")
    al.add_argument("--with", dest="others", nargs="*", default=[])
    a = ap.parse_args(argv)
    from tools.places.look.scene import Scene as _Scene
    ops, touched = [], set()
    if a.session:
        from tools.places.look.daemon import flat, load_session
        ops = flat(load_session(a.place)["strokes"])
        touched = {o.get("id") or (o.get("ref") or {}).get("id") for o in ops}

    def Scene(place, space="exterior"):
        return _Scene(place, ops if place == a.place else None, space=space)
    sc0 = Scene(a.place)
    spaces = [s for s in sc0.files["spaces"] if s != "exterior"]
    if a.cmd == "check":
        todo = [a.space] if a.space else ["exterior"] + spaces
        bad = 0
        for s in todo:
            sc = sc0 if s == "exterior" else Scene(a.place, space=s)
            r = check_space(sc, None if a.all else hand_made(sc, touched))
            bad += len(r["floaters"]) + len(r["bleeders"]) + len(r["lone"]) + len(r["rows"])
            print(json.dumps(r))
        return 1 if bad else 0
    rooms = {(a.place, s): Scene(a.place, space=s) for s in spaces}
    for o in a.others:
        so = Scene(o)
        rooms.update({(o, s): Scene(o, space=s) for s in so.files["spaces"] if s != "exterior"})
    keys = sorted(rooms)
    copies = 0
    for i, ka in enumerate(keys):
        for kb in keys[i + 1:]:
            if a.place not in (ka[0], kb[0]):
                continue
            r = alike(rooms[ka].pieces, rooms[kb].pieces, _door_in(rooms[ka]), _door_in(rooms[kb]))
            copies += r["copy"]
            print(json.dumps({"a": "/".join(ka), "b": "/".join(kb)} | r))
    return 1 if copies else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
