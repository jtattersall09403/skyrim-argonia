"""The furnishing checks of a place's rooms and loose things (place-rooms, Each household its own room; place-stock,
Furnishing and clutter): what a hand pass inside a room must leave true, measured from the meshes (tools/places/shape).

  python -m tools.places interiors <place> check [--space S] [--all] [--session]
        floaters, bleeders, lone loose things and ruled rows of one space (every space when none is named);
        --session reads the place as this tree's look session has it
  python -m tools.places interiors <place> settle --space S [--ids ID ...] [--dry] [--commit "<why>"]
        finish the seat of the named pieces of one room (default: the hand's own furnishing there) by their real
        triangles (tools/places/settle.py): onto the surface under each, out of walls and neighbours by the least
        move; added to this tree's look session as one stroke (look, then `look commit`), or with --commit written
        straight into the place files as the agent's draft edits; --dry only reports
  python -m tools.places interiors <place> alike [--with P ...] the rooms that are near copies of each other: in this
                                                               place, and against the rooms of the places named

- A FLOATER is a piece the probe finds held by nothing (look/geom.faults: no chain of resting reaches a floor), or
  one the game drops at cell load (draft/falls.py: a moving body with no surface within reach under it).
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
- SCALED: a piece at a scale a hand may not give it: a thing a player picks up is never scaled (dropped again it
  comes back at 1), nor a crate, barrel or chest (standard sizes); furniture 0.9 at least, a basket or urn 0.9 to 1.1,
  a sack 0.75 at least.
- THROWN: a thing a player picks up whose collision, at the size the game simulates it (scale 1, whatever its ref
  says), sinks more than SUNK units into the collision of a fixed piece (a table top, a shelf board, a wall): the game
  pushes it out at cell load and it lands on the floor, knocking what stands beside it. The studio draws it where it
  was put, so only this measure finds it.
- A STRADDLE is furniture or a container standing partly on a rug and partly beside it (its lowest cells, the feet
  it stands on, part inside the rug's outline): a piece stands wholly on a rug or wholly off it.
- BOOKS: two copies of one book in a room, or more than three books in a room that is no bookseller's, library,
  study or temple. HANGINGS: more than two tapestry or banner designs in one room. OFF GRID: a kit's shell piece
  turned off a right angle or tilted. LIGHTS: a light of the hand's at whose spot more than four shadow-casting lights,
  or more than six lights in all, reach (never so in Skyrim's own interiors).
- Each room's line also says `over_refs` (more pieces than nine in ten of Skyrim's and Dragonborn's interiors we
  hold) and `north_marker` (whether the room has one); neither fails the check.
- By default the faults are reported for what a hand placed, moved or swapped; `--all` reads the source's own too.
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
SUNK = 3.0         # a picked-up thing's collision this deep in a fixed piece's is thrown out by the game
NEAR = 72.0        # a loose thing this close to a wall, furniture or structure stands against it (about a metre)
CLUSTER = 96.0     # loose things this close together are one group
GROUP = 3          # a group this big reads as kept together
MATCH = 64.0       # furniture of the same base within this of the same spot is the same arrangement
ALIKE_THINGS = 0.5   # two rooms sharing this share of their furnishing bases (by count)
ALIKE_LAYOUT = 0.3   # and this share of their furniture on the same spots are copies: Windhelm's three rooms on one shell share at most 0.36 and 0.09
SOFT = re.compile(r"sack|pillow|cushion|rug|pelt|fur(?!n)|cloth|tapestry|banner|hay|straw|bedroll|linen|blanket|"
                  r"robe|scatter|cobweb|mat\d|ash|dirt|leaves|moss|debris|bundle|reed|driftwood|rockpile", re.I)
LOOSE_KINDS = ("clutter", "container")
LOOSE_WORDS = re.compile(r"bundle|pile|stack|sack|basket|crate|barrel|bucket|firewood|log\d|jar|urn|pot\d", re.I)
ROW_TOL = 6.0      # three or more of one base this near one straight line, evenly spaced and turned alike, were ruled
HARD_KINDS = ("furniture", "container", "clutter", "static")
FIXED_KINDS = ("building", "static", "furniture", "door", "activator", "rock", "tree")


def _edid(p) -> str:
    return f"{p.get('edid') or ''} {p.get('model') or ''}"


def soft(p: dict) -> bool:
    """A cloth or a heap a thing may rest in. Never a container or furniture, whatever its name says: a chest named
    "...Clothes" is a hard chest (Gideon's Home23 and Home38 chests were exempt from every cut by the word)."""
    if p.get("kind") in ("container", "furniture"):
        return False
    return bool(SOFT.search(_edid(p)))


FRAME = re.compile(r"doorway|doorframe|door_?frame|frame", re.I)


STANDS_IN = re.compile(r"shel(f|ves)|candle|lantern|lamp|sconce|rack|table|bench|stool|sign|banner|key", re.I)


def joined(a: dict, b: dict) -> bool:
    """Two pieces of the room's own making let into each other: a wall's boards, posts, rails and beams (the names
    furniture_kit reads a maker's shell by) are built through one another. A thing standing in the room is neither."""
    from tools.places import furniture_kit
    return all(p.get("kind") in ("static", "building") and furniture_kit.SHELL.search(p.get("edid") or "")
               and not STANDS_IN.search(p.get("edid") or "") for p in (a, b))


def in_its_frame(a: dict, b: dict) -> bool:
    """A door set in a doorway or door frame: the door sits inside its frame by design, as Skyrim sets every door."""
    return any(x.get("kind") == "door" and FRAME.search(_edid(y)) for x, y in ((a, b), (b, a)))


def _xy(p) -> tuple[float, float]:
    return float(p["m"][0][3]), float(p["m"][1][3])


_TREES: list = []   # (cloud, its plan tree): a shell's cloud is asked of again and again by one settle


def _plan_tree(S, owner=None):
    """The plan tree of cloud S, kept for its owner (a Posed: its cloud is made anew each time it is asked)."""
    from scipy.spatial import cKDTree
    if owner is None:
        return cKDTree(S[:, :2])
    for c, t in _TREES:
        if c is owner:
            return t
    t = cKDTree(S[:, :2])
    _TREES.insert(0, (owner, t))
    del _TREES[8:]
    return t


def _in_solid(P, S, N, owner=None):
    """Which points P lie inside the closed surface sampled by S (normals N): the nearest of S's points above each
    point, within half a cell of its column, faces up (the point is under a top face, in the solid) rather than down
    (under a board's underside, in the air of a bay)."""
    import numpy as np
    from scipy.spatial import cKDTree
    from tools.places import shape
    out = np.zeros(len(P), bool)
    if not len(P) or not len(S):
        return out
    pairs = cKDTree(P[:, :2]).sparse_distance_matrix(_plan_tree(S, owner), shape.CELL / 2, output_type="ndarray")
    if not len(pairs):
        return out
    own, idx = pairs["i"].astype(int), pairs["j"].astype(int)
    ok = S[idx, 2] > P[own, 2]
    idx, own = idx[ok], own[ok]
    if not len(idx):
        return out
    order = np.lexsort((S[idx, 2], own))     # per point, its neighbours above from the lowest up
    idx, own = idx[order], own[order]
    first = np.r_[True, own[1:] != own[:-1]]
    out[own[first]] = N[idx[first], 2] > 0
    return out


def _support(a, b, margin: float):
    """The height of a's surface that b rests on, when it does: a's surface points under b's plan within margin of b's
    lowest point, facing up and above a's own foot (the board of a shelf, a table's top). None when b rests on nothing of a."""
    import numpy as np
    from tools.places import shape
    S = a.P
    low = b.low()
    # a's cloud is sampled about a cell apart, so a thing smaller than a few cells (a chisel on a shelf's board) has
    # too few of a's points inside its own plan: look half a cell past its edge, as the hull's true edge lies
    pad = shape.CELL / 2 if min(b.hi[0] - b.lo[0], b.hi[1] - b.lo[1]) < 3 * shape.CELL else 0.0
    m = ((S[:, 0] > b.lo[0] - pad) & (S[:, 0] < b.hi[0] + pad) & (S[:, 1] > b.lo[1] - pad) & (S[:, 1] < b.hi[1] + pad)
         & (np.abs(S[:, 2] - low) <= margin) & (S[:, 2] > a.low() + margin) & (a.N[:, 2] > 0.5))
    return float(S[m, 2].max()) if int(m.sum()) >= 3 else None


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
    # a column's underside and top bound a's solid only where a is solid all the way up: a shelf's open bays, a
    # table's knee room hold air between them (a candle on the middle shelf). A point is in a's solid only when an odd
    # nearest surface of a above it faces up.
    if len(a.P) and (depth > margin).any():
        depth = np.where(_in_solid(P, a.P, a.N, a), depth, -1.0)
        sup = _support(a, b, margin)
        if sup is not None:   # b rests on a board of a (a candle on a shelf): only what sinks under that board cuts
            depth = np.minimum(depth, sup - P[:, 2])
    deep = depth > margin
    return float(depth[deep].max()) if int(deep.sum()) >= min_points else 0.0


def shell_cut_depth(s, b, margin: float = BLEED) -> float:
    """How deep a room's shell (a kit hall, a carried hut's walls and roof) cuts into thing b: the shell's real
    surface inside b's own solid (cut_depth: by b's columns, never its box). A thing standing free on the floor,
    under a roof or a dome's curve, has no shell face inside it wherever it stands; one pushed into a wall or sunk
    through a floor has. The shell's own volume is never used: a room's shell holds the room's air. A column of b is
    solid only between a face of b over the point turned up and one under it turned down (b's own skin round it): the
    air under a bed's frame, between its legs, is not the bed."""
    import numpy as np
    from tools.places import shape
    if shape.boxes_apart(s, b):
        return 0.0
    s = s.near(b.lo, b.hi)
    wall = _wall_through(s, b, margin)
    if cut_depth(b, s, margin) <= margin:
        return wall
    P = s.P
    m = ((P[:, 0] > b.lo[0]) & (P[:, 0] < b.hi[0]) & (P[:, 1] > b.lo[1]) & (P[:, 1] < b.hi[1])
         & (P[:, 2] > b.lo[2] + margin) & (P[:, 2] < b.hi[2] - margin))
    P = P[m]
    BP, BN = b.P, b.N
    lvl = np.abs(BN[:, 2]) > 0.5
    BP, nz = BP[lvl], BN[lvl, 2]
    keep = P[_between_skins(P, BP, nz)] if len(P) and len(BP) else P[:0]
    if len(keep) < 3:
        return wall   # no shell point inside b's solid: a standing face through b's plan still cuts it
    keep = np.asarray(keep)
    under, top = b.at_many(keep[:, :2], "under"), b.at_many(keep[:, :2], "top")
    depth = np.minimum(keep[:, 2] - under, top - keep[:, 2])
    hull = np.asarray(b.outline(), float)
    if len(hull) >= 3:
        depth = np.minimum(depth, _plan_at_height(b, keep, margin, hull))
    depth = np.where(np.isnan(depth), -1.0, depth)
    deep = depth > margin
    return max(wall, float(depth[deep].max()) if int(deep.sum()) >= 3 else 0.0)


def _between_skins(P, BP, nz):
    """Which points P lie between a skin of b's turned up over them and one turned down under them, in their cell
    column of b's level faces (BP, their normals' z nz): the nearest face over each point faces up and the nearest
    under it faces down."""
    import numpy as np
    from tools.places import shape
    kb = np.floor(BP[:, :2] / shape.CELL).astype(np.int64)
    kp = np.floor(P[:, :2] / shape.CELL).astype(np.int64)
    uk, rb = np.unique(kb, axis=0, return_inverse=True)
    rb = rb.ravel()
    z0 = min(float(BP[:, 2].min()), float(P[:, 2].min())) - 1.0
    W = max(float(BP[:, 2].max()), float(P[:, 2].max())) - z0 + 2.0
    cb = rb * W + (BP[:, 2] - z0)
    o = np.argsort(cb, kind="stable")
    cb, rbs, nzs = cb[o], rb[o], nz[o]
    # each point's column rank, or -1 when b has no level face in its column
    flat = uk[:, 0] * (1 << 32) + uk[:, 1]
    fp = kp[:, 0] * (1 << 32) + kp[:, 1]
    j = np.clip(np.searchsorted(flat, fp), 0, len(flat) - 1)
    rp = np.where(flat[j] == fp, j, -1)
    cp = rp * W + (P[:, 2] - z0)
    over = np.searchsorted(cb, cp, "right")
    under = np.searchsorted(cb, cp, "left") - 1
    n = len(cb)
    ov = (rp >= 0) & (over < n)
    ov[ov] &= rbs[over[ov]] == rp[ov]
    un = (rp >= 0) & (under >= 0)
    un[un] &= rbs[under[un]] == rp[un]
    res = ov & un
    res[res] &= (nzs[over[res]] > 0) & (nzs[under[res]] < 0)
    return res


def _plan_depth(hull, P):
    """How far inside the convex plan outline `hull` (cell middles) each point lies: its least distance to an edge,
    the hull's true edge half a cell out."""
    import numpy as np
    from tools.places import shape
    e0, e1 = hull, np.roll(hull, -1, 0)
    d = e1 - e0
    ln = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)
    sgn = 1.0 if float(np.sum(e0[:, 0] * e1[:, 1] - e1[:, 0] * e0[:, 1])) > 0 else -1.0
    return (sgn * ((P[:, None, 0] - e0[None, :, 0]) * d[None, :, 1] * -1
                   + (P[:, None, 1] - e0[None, :, 1]) * d[None, :, 0]) / ln).min(1) + shape.CELL / 2


def _plan_at_height(b, W, margin: float, hull):
    """How far inside b's plan each point W lies, b's plan read from its real surface at the point's own height
    (bands of two margins; the whole outline where a band holds too little): a barrel is narrower at its foot than
    at its belly, and a skirting beside its foot is not inside it."""
    import numpy as np
    from tools.places import shape
    depth = np.full(len(W), -1.0)
    band = np.floor(W[:, 2] / (2 * margin)).astype(int)
    for k in np.unique(band):
        at = band == k
        z0 = k * 2 * margin
        near = b.P[(b.P[:, 2] > z0 - margin) & (b.P[:, 2] < z0 + 3 * margin)][:, :2]
        got = None
        if len(near) >= 3:
            try:
                from scipy.spatial import ConvexHull
                got = _plan_depth(near[ConvexHull(near).vertices], W[at, :2]) - shape.CELL / 2
            except Exception:   # points in a line
                got = None
        depth[at] = _plan_depth(hull, W[at, :2]) if got is None else got
    return depth


def _wall_through(s, b, margin: float) -> float:
    """How deep a standing face of the shell (a wall, a partition: its face near upright) runs inside b's plan, from
    over b's underside to under b's top in its column: a partition through a bed's middle cuts the bed wherever the
    bed is hollow (2026-12-20: Gideon's BathInn bed seated across a timber partition; its frame's air hid the wall
    from the solid test). The depth is the plan distance to b's outline; a thing standing against a wall leaves the
    wall at its edge: no cut."""
    import numpy as np
    P, N = s.P, s.N
    if not len(P) or not len(N):
        return 0.0
    m = ((np.abs(N[:, 2]) < 0.5) & (P[:, 0] > b.lo[0]) & (P[:, 0] < b.hi[0]) & (P[:, 1] > b.lo[1])
         & (P[:, 1] < b.hi[1]) & (P[:, 2] > b.lo[2] + margin) & (P[:, 2] < b.hi[2] - margin))
    W = P[m]
    hull = np.asarray(b.outline(), float)
    if len(W) < 3 or len(hull) < 3:
        return 0.0
    top = b.at_many(W[:, :2], "top")
    # b's plan is read at each wall point's own height (bands of two margins): a barrel is narrower at its foot
    # than at its belly, and a skirting beside its foot is not inside it
    depth = _plan_at_height(b, W, margin, hull)
    depth = np.where(W[:, 2] < top - margin, depth, -1.0)
    depth = np.where(np.isnan(depth), -1.0, depth)
    deep = depth > margin
    return float(depth[deep].max()) if int(deep.sum()) >= 3 else 0.0


def tucks(a: dict, b: dict) -> bool:
    """A seat pushed in under its table, as every Skyrim dining chair stands: one is a seat and the other a table, and
    none of the seat's surface over the table's plan reaches the table's top (its seat and legs under it, its back
    clear of it). Such a pair is no cut."""
    from tools.places import maker_spots, shape
    ra, rb = maker_spots.role_of(a), maker_spots.role_of(b)
    if {ra, rb} != {"seat", "table"}:
        return False
    seat, table = (a, b) if ra == "seat" else (b, a)
    S, T = shape.posed(seat), shape.posed(table)
    P = S.P
    if not len(P):
        return False
    over = (P[:, 0] >= T.lo[0]) & (P[:, 0] <= T.hi[0]) & (P[:, 1] >= T.lo[1]) & (P[:, 1] <= T.hi[1])
    return int((over & (P[:, 2] > T.hi[2] - 4.0)).sum()) < 3


def _skins_apart(a: dict, b: dict, near: bool = True) -> bool:
    """Whether two things found to share space by their columns (cells of 23 cm, the outline half a cell out) do not by
    their triangles: no edge of either goes through a face of the other, and one within the other's box stands in its air
    (a book between a case's boards), however deep; `near`: no deeper than one column, where two that only stand side by side are asked too. A desk 3 cm clear of a wall's skirting read as cut 12 cm into the wall (Gideon's Archive)."""
    import numpy as np
    from tools.places import shape
    from tools.places.look import outline
    from tools.places.placing.clash import crossing
    T = []
    for p in (a, b):
        t = shape._REG.get(str(p.get("model")).lower())
        t = t if t is not None else outline.model_tris(p["model"]) if shape.REAL else None
        if t is None or not len(t):
            return False
        M = np.asarray(p["m"], float)
        T.append(np.asarray(t, float).reshape(-1, 3, 3) @ M[:3, :3].T + M[:3, 3])
    (alo, ahi), (blo, bhi) = [(t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)) for t in T]
    held = ((alo >= blo - IN) & (ahi <= bhi + IN)).all(), ((blo >= alo - IN) & (bhi <= ahi + IN)).all()
    if not (near or any(held)) or crossing(*T, tol=1.0):
        return False
    return _in_air(*T) if held[0] else _in_air(T[1], T[0]) if held[1] else True


IN = 3.0       # units a thing may stand proud of the box it is in: a book before its board


def _in_air(small, big, most: int = 60) -> bool:
    """Whether a thing within another's box and through none of its faces stands in its air, as a book does between two boards
    of a case, and not in its solid: straight over and under each of its points the first face of the other looks at it."""
    import numpy as np
    P = small.mean(1)
    P = P[np.linspace(0, len(P) - 1, min(len(P), most)).astype(int)]
    a, b, c = big[:, 0], big[:, 1], big[:, 2]
    N = np.cross(b - a, c - a)
    ok = np.abs(N[:, 2]) > 1e-9
    a, b, c, N = a[ok], b[ok], c[ok], N[ok]
    side = lambda p, q, x: (q[None, :, 0] - p[None, :, 0]) * (x[:, None, 1] - p[None, :, 1]) - (q[None, :, 1] - p[None, :, 1]) * (x[:, None, 0] - p[None, :, 0])   # noqa: E731
    s = np.stack([side(a, b, P), side(b, c, P), side(c, a, P)])
    on = (s >= 0).all(0) | (s <= 0).all(0)
    z = a[None, :, 2] - ((P[:, None, 0] - a[None, :, 0]) * N[None, :, 0] + (P[:, None, 1] - a[None, :, 1]) * N[None, :, 1]) / N[None, :, 2]
    up = np.where(on, z - P[:, None, 2], np.inf)
    for d, looks in ((np.where(up > 1e-6, up, np.inf), -1), (np.where(up < -1e-6, -up, np.inf), 1)):
        k = d.argmin(1)
        met = np.isfinite(d[np.arange(len(P)), k])
        if (met & (np.sign(N[k, 2]) != looks)).any():
            return False
    return True


def bleeders(pieces: list[dict], margin: float = BLEED, of: set | None = None, fabric: set | None = None) -> list[dict]:
    """Hard things another hard thing or a wall cuts into by more than margin, measured both ways (each one's surface
    inside the other's mesh): [{id, edid, into, into_edid, depth}], the smaller of the two named as the bleeder. A
    room's shell piece (look.capture.shell: a kit hall, a carried room's walls) is measured by its real floor and
    walls (shell_cut_depth), never by its columns, and shell pieces are never measured against each other. `of`: only
    the pairs one of these ids is in, for a caller that asks about its own things alone. `fabric`: the ids a kit built
    the room of; one wide in plan is shell however low it is (a vault's piers in one model, whose outline round all
    six holds the room's air)."""
    from tools.places import shape
    from tools.places.look import capture
    shells = [p for p in pieces if p.get("m") is not None and p.get("lo") is not None and not soft(p)
              and (capture.shell(p) or p["id"] in (fabric or ()) and p.get("model") and capture._plan(p) >= capture.KIT_PLAN)]
    sid = {p["id"] for p in shells}
    hard = [p for p in pieces if p.get("model") and p.get("kind") in HARD_KINDS and not soft(p) and p["id"] not in sid]
    walls = [p for p in pieces if p.get("model") and p.get("kind") in ("building", "door", "rock") and not soft(p)
             and p["id"] not in sid]
    out = []
    asked = lambda a, b: of is None or a["id"] in of or b["id"] in of   # noqa: E731
    for a in hard:
        pa = shape.posed(a)
        for b in shells:
            if not asked(a, b) or joined(a, b):
                continue
            pb = shape.posed(b)
            depth = shell_cut_depth(pb, pa, margin)
            if depth > margin:
                out.append({"id": a["id"], "edid": a.get("edid"), "into": b["id"], "into_edid": b.get("edid"),
                            "depth": round(depth, 1)})
    seen = set()
    for a in hard:
        pa = shape.posed(a)
        for b in hard + walls:
            if b["id"] == a["id"] or not asked(a, b) or frozenset((a["id"], b["id"])) in seen:
                continue
            seen.add(frozenset((a["id"], b["id"])))
            pb = shape.posed(b)
            if shape.boxes_apart(pa, pb) or in_its_frame(a, b) or joined(a, b) or tucks(a, b):
                continue
            depth = max(cut_depth(pa, pb, margin), cut_depth(pb, pa, margin) if b not in walls else 0.0)
            if depth <= margin or _skins_apart(a, b, depth <= shape.CELL):
                continue
            va, vb = float((pa.hi - pa.lo).prod()), float((pb.hi - pb.lo).prod())
            small, big = (a, b) if va <= vb or b in walls else (b, a)
            out.append({"id": small["id"], "edid": small.get("edid"), "into": big["id"], "into_edid": big.get("edid"),
                        "depth": round(depth, 1)})
    return sorted(out, key=lambda x: -x["depth"])


CROSS_TOL = 1.0     # an edge reaching this far past a face on both sides crosses it; a thing seated on a face sinks
                    # no deeper than this into it, so what crosses within it of the higher underside of the two is a seat
CROSS_KINDS = HARD_KINDS + ("light",)   # a lit candle and its holder, a lamp, a lantern are hard things too
LAID_KINDS = ("furniture", "container", "clutter", "light")   # what a hand lays in a room


_SHELLS: dict = {}


def _solid_tris(p: dict):
    """The piece's drawn triangles in the world (n, 3, 3), every shape of it: a candle's wax is drawn alpha-tested
    and is a candle all the same, and a blade through its flame is pressed to the flame; None when unread."""
    import numpy as np
    from tools.places import shape
    from tools.places.look import outline
    k = str(p.get("model") or "").lower()
    t = shape._REG.get(k)
    if t is None:
        t = outline.model_tris(k)
    if t is None or not len(t):
        return None
    if len(t) < 20_000:
        return _world_tris(np.asarray(t, float), p["m"])
    key = (id(t), np.asarray(p["m"], float).tobytes())         # a room's shell, asked for by every reading of the room
    got = _SHELLS.pop(key, None) or (t, _world_tris(np.asarray(t, float), p["m"]))
    _SHELLS[key] = got
    while len(_SHELLS) > 3:
        del _SHELLS[next(iter(_SHELLS))]
    return got[1]


def _pierce(E0, E1, T, tol: float):
    """Where segments E0->E1 pass through a triangle of T with both ends at least tol off its plane, one on each side:
    one mesh's edge through another's face, never a face lying on a face. The crossing points (k, 3)."""
    import numpy as np
    out = [np.zeros((0, 3))]
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    N = np.cross(b - a, c - a)
    L = np.linalg.norm(N, axis=1)
    ok = L > 1e-9
    a, b, c, N = a[ok], b[ok], c[ok], N[ok] / L[ok][:, None]
    for s in range(0, len(E0), 256):
        p0, p1 = E0[s:s + 256, None, :], E1[s:s + 256, None, :]
        d0 = np.einsum("ijk,jk->ij", p0 - a[None], N)
        d1 = np.einsum("ijk,jk->ij", p1 - a[None], N)
        cand = (d0 * d1 < 0) & (np.minimum(np.abs(d0), np.abs(d1)) >= tol)
        if not cand.any():
            continue
        i, j = np.nonzero(cand)
        t = d0[i, j] / (d0[i, j] - d1[i, j])
        X = E0[s + i] + t[:, None] * (E1[s + i] - E0[s + i])
        v0, v1, v2 = c[j] - a[j], b[j] - a[j], X - a[j]
        d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
        d02, d12 = (v0 * v2).sum(1), (v1 * v2).sum(1)
        den = np.maximum(d00 * d11 - d01 * d01, 1e-12)
        u, w = (d11 * d02 - d01 * d12) / den, (d00 * d12 - d01 * d02) / den
        out.append(X[(u >= 0) & (w >= 0) & (u + w <= 1)])
    return np.concatenate(out)


def _crossing(ta, tb, tol: float) -> int:
    """Edges of either mesh through a face of the other, within the two meshes' shared box, less those within tol over
    the higher of the two undersides: there a thing seated on the other (a blade on a counter) meets its surface."""
    import numpy as np
    lo = np.maximum(ta.reshape(-1, 3).min(0), tb.reshape(-1, 3).min(0)) - tol
    hi = np.minimum(ta.reshape(-1, 3).max(0), tb.reshape(-1, 3).max(0)) + tol
    if (lo > hi).any():
        return 0

    def near(T):
        return T[((T.max(1) >= lo) & (T.min(1) <= hi)).all(1)]
    A, B = near(ta), near(tb)
    if not len(A) or not len(B):
        return 0
    seat = max(float(ta[:, :, 2].min()), float(tb[:, :, 2].min())) + tol
    hits = 0
    for X, Y in ((A, B), (B, A)):
        E0 = np.concatenate([X[:, 0], X[:, 1], X[:, 2]])
        E1 = np.concatenate([X[:, 1], X[:, 2], X[:, 0]])
        hits += int((_pierce(E0, E1, Y, tol)[:, 2] > seat).sum())
    return hits


def crossings(pieces: list[dict], ids: set[str], tol: float = CROSS_TOL) -> list[dict]:
    """Each piece of `ids` (what a hand placed, moved or swapped) whose real triangles pass through another piece's:
    a blade laid through a candle and its holder, a book through a candlestick, a bowl through a jug, however thin
    either is. What is read is the furnishing a hand lays (furniture, containers, clutter, lights) against every hard
    thing; a room's facing and its built statics overlap by design and are measured as bleeders. A thing resting on
    a surface, sunk under tol into it, crosses nothing; a door in its frame, a room's shell and soft things (a sack, a
    pelt) are not read. [{id, edid, into, into_edid, into_added, edges}]."""
    from tools.places import shape
    from tools.places.look import capture

    def body(p):
        return bool(p.get("model") and p.get("m") is not None and p.get("kind") in CROSS_KINDS and not soft(p)
                    and not re.search(r"marker|^fx", p.get("edid") or "", re.I)
                    and not (p.get("lo") is not None and capture.shell(p)))
    bodies = [p for p in pieces if body(p)]
    tris: dict = {}

    def tri(p):
        if p["id"] not in tris:
            tris[p["id"]] = _solid_tris(p)
        return tris[p["id"]]
    out, seen = [], set()
    for a in [p for p in bodies if p["id"] in ids and p.get("kind") in LAID_KINDS]:
        for b in bodies:
            pair = frozenset((a["id"], b["id"]))
            if b["id"] == a["id"] or pair in seen or in_its_frame(a, b):
                continue
            seen.add(pair)
            if shape.boxes_apart(shape.posed(a), shape.posed(b), CROSS_TOL):
                continue
            ta, tb = tri(a), tri(b)
            if ta is None or tb is None:
                continue
            n = _crossing(ta, tb, tol)
            if n:
                out.append({"id": a["id"], "edid": a.get("edid"), "into": b["id"], "into_edid": b.get("edid"),
                            "into_added": b["id"] in ids, "edges": n})
    return sorted(out, key=lambda x: -x["edges"])


def crossings_of(pieces: list[dict], pid: str, tol: float = CROSS_TOL) -> list[dict]:
    """Every crossing one piece is part of, either way round: laid through another (`crossings` of it) and another
    laid thing through it (a blade through a wall's facing is read from the blade). `probe <piece>` gives this, so it
    names every cross `probe --all` names with that piece in it (2026-12-15: `--all` named a facing a jug was laid
    through and the facing's own probe named nothing)."""
    from tools.places import shape
    me = next((p for p in pieces if p["id"] == pid), None)
    if me is None or me.get("m") is None:
        return []
    near = {pid}
    for p in pieces:
        if p["id"] != pid and p.get("kind") in LAID_KINDS and p.get("m") is not None and p.get("model"):
            if not shape.boxes_apart(shape.posed(me), shape.posed(p), tol):
                near.add(p["id"])
    return [c for c in crossings(pieces, near, tol) if pid in (c["id"], c["into"])]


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


PICKUP_TYPES = ("MiscItem", "Weapon", "Armor", "Book", "Ingredient", "Ingestible", "SoulGem", "Ammunition", "Key", "Scroll",
                "MISC", "WEAP", "ARMO", "BOOK", "INGR", "ALCH", "SLGM", "AMMO", "KEYM", "SCRL")   # bundles and catalogue
STANDARD = re.compile(r"crate|barrel|chest|strongbox|footlocker|coffer|cask|keg", re.I)
BASKET = re.compile(r"basket|urn|pot\d|jar", re.I)
SACK = re.compile(r"sack", re.I)
HANGING = re.compile(r"tapestry|banner", re.I)
BOOKROOM = re.compile(r"book|librar|archive|college|scriptor|scribe|study|temple", re.I)
HOME_BOOKS = 3     # a household's room holds one to three common books
RUG = re.compile(r"rug|carpet|mat\d|fur(?:floor|rug)|peltfloor", re.I)
FEET = 6.0         # a piece's cells this near its lowest point are what it stands on
SQUARE = 0.5       # a kit's shell piece turned this many degrees off a right angle is off its grid
SHELL = re.compile(r"hall|wall|floor|ceil|corner|stair|ramp|doorway|junction|turn|deadend|endcap|room|exit", re.I)
NOT_SHELL = re.compile(r"light|lamp|furn|candle|torch|clutter|banner|tapestry|shelf|pillar|platform", re.I)
SHADOW_MAX = 4     # Skyrim's interiors never let more shadow-casting lights reach one spot (median 1, p90 2)
LIGHTS_MAX = 6     # nor more lights in all (median 2, p90 5)
REFS_P90 = 991   # nine in ten of Skyrim's and Dragonborn's interiors we hold have fewer references (median 231)


def _scale(p) -> float:
    m = p["m"]
    return math.sqrt(m[0][0] ** 2 + m[1][0] ** 2 + m[2][0] ** 2)


def scaled(pieces: list[dict], types: dict[str, str]) -> list[dict]:
    """Pieces at a scale a hand may not give them. A thing a player can pick up is never scaled (dropped again it
    comes back at 1); crates, barrels and chests are made to a standard size and never scaled; furniture no smaller
    than 0.9; baskets, urns and jars 0.9 to 1.1; sacks no smaller than 0.75. `types` maps a base to its record type.
    [{id, edid, scale, rule}]."""
    out = []
    for p in pieces:
        s, e, t = _scale(p), p.get("edid") or "", types.get(p.get("base"), "")
        rule = None
        if t in PICKUP_TYPES and abs(s - 1) > 0.01:
            rule = "picked up: never scaled"
        elif p.get("kind") == "container" and STANDARD.search(e) and abs(s - 1) > 0.01:
            rule = "a standard container: never scaled"
        elif SACK.search(e) and s < 0.75 - 1e-3:
            rule = "a sack: 0.75 at least"
        elif p.get("kind") == "container" and BASKET.search(e) and not 0.9 - 1e-3 <= s <= 1.1 + 1e-3:
            rule = "a basket or urn: 0.9 to 1.1"
        elif p.get("kind") == "furniture" and s < 0.9 - 1e-3:
            rule = "furniture: 0.9 at least"
        if rule:
            out.append({"id": p["id"], "edid": p.get("edid"), "scale": round(s, 2), "rule": rule})
    return out


def _tri_z(T, x: float, y: float):
    """The heights at (x, y) of the triangles T (n, 3, 3) whose plan covers it."""
    import numpy as np
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    den = e1[:, 0] * e2[:, 1] - e2[:, 0] * e1[:, 1]
    ok = np.abs(den) > 1e-9
    d = np.where(ok, den, 1.0)
    px, py = x - a[:, 0], y - a[:, 1]
    u, w = (px * e2[:, 1] - e2[:, 0] * py) / d, (e1[:, 0] * py - px * e1[:, 1]) / d
    ins = ok & (u >= 0) & (w >= 0) & (u + w <= 1)
    return (a[:, 2] + u * e1[:, 2] + w * e2[:, 2])[ins]


def _world_tris(tris, m, unscale: bool = False):
    import numpy as np
    M = np.asarray(m, float)
    R = M[:3, :3] / (_scale({"m": m}) if unscale else 1.0)
    return (np.asarray(tris, float).reshape(-1, 3) @ R.T + M[:3, 3]).reshape(-1, 3, 3)


def thrown(pieces: list[dict], types: dict[str, str], coll=None, sunk: float = SUNK) -> list[dict]:
    """Picked-up things the game throws off at cell load: the thing's collision at scale 1 (the game simulates a moving
    body at its model's size) has a bottom point more than `sunk` under the collision top of a fixed piece below it,
    within that piece's plan. `coll(model)` gives a model's solid collision triangles (seat._collision_tris).
    [{id, edid, into, into_edid, depth}]."""
    if coll is None:
        from tools.places.seat import _collision_tris as coll
    cache: dict = {}

    def tris(p, unscale):
        m = p.get("model") or ""
        if m not in cache:
            try:
                cache[m] = coll(m)
            except Exception:  # noqa: BLE001 - an unreadable model has no collision to judge
                cache[m] = None
        t = cache[m]
        return None if t is None or not len(t) else _world_tris(t, p["m"], unscale)

    loose = [p for p in pieces if types.get(p.get("base"), "") in PICKUP_TYPES]
    fixed = [p for p in pieces if types.get(p.get("base"), "") not in PICKUP_TYPES and p.get("kind") in FIXED_KINDS]
    fw = {}
    out = []
    for p in loose:
        t = tris(p, True)
        if t is None:
            continue
        v = t.reshape(-1, 3)
        lo, hi = v.min(0), v.max(0)
        bottom = v[v[:, 2] < lo[2] + 1.0]
        best = None
        for q in fixed:
            if q["id"] not in fw:
                fw[q["id"]] = tris(q, False)
            w = fw[q["id"]]
            if w is None:
                continue
            qv = w.reshape(-1, 3)
            qlo, qhi = qv.min(0), qv.max(0)
            if (qlo[:2] > hi[:2]).any() or (qhi[:2] < lo[:2]).any() or qlo[2] > hi[2] or qhi[2] < lo[2]:
                continue
            for b in bottom:
                zs = _tri_z(w, b[0], b[1])
                zs = zs[(zs > b[2]) & (zs < hi[2] + 1.0)]   # a face of q over the thing's foot, not one far above it
                if len(zs):
                    d = float(zs.max() - b[2])
                    if d > sunk and (best is None or d > best[1]):
                        best = (q, d)
        if best:
            out.append({"id": p["id"], "edid": p.get("edid"), "into": best[0]["id"], "into_edid": best[0].get("edid"),
                        "depth": round(best[1], 1)})
    return out


def books(pieces: list[dict], types: dict[str, str], room_name: str = "") -> list[dict]:
    """A book shelved twice in one room (books are content: a second copy is a decoration), and more than HOME_BOOKS
    books in a room that is no bookseller's, library, study or temple. [{base, edid, count, rule}]."""
    bk = [p for p in pieces if types.get(p.get("base")) in ("Book", "BOOK")]
    out = []
    for base, n in Counter(p["base"] for p in bk).items():
        if n > 1:
            out.append({"base": base, "edid": next(p.get("edid") for p in bk if p["base"] == base), "count": n,
                        "rule": "two copies of one book in a room"})
    if len(bk) > HOME_BOOKS and not BOOKROOM.search(room_name or ""):
        out.append({"base": None, "edid": None, "count": len(bk), "rule": f"more than {HOME_BOOKS} books in a home"})
    return out


def hangings(pieces: list[dict]) -> list[dict]:
    """A room hung with more than two designs of tapestry or banner (one design, or two alternating)."""
    by = Counter(p["base"] for p in pieces if HANGING.search(p.get("edid") or ""))
    return [{"bases": sorted(by), "count": len(by), "rule": "more than two tapestry designs in a room"}] if len(by) > 2 else []


def _inside(XY, hull, pad: float):
    """Which points lie inside the convex outline (its points are cell middles: the true edge lies pad further out)."""
    import numpy as np
    e0, e1 = hull, np.roll(hull, -1, 0)
    d = e1 - e0
    ln = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)
    sgn = 1.0 if float(np.sum(e0[:, 0] * e1[:, 1] - e1[:, 0] * e0[:, 1])) > 0 else -1.0
    dist = sgn * (-(XY[:, None, 0] - e0[None, :, 0]) * d[None, :, 1] + (XY[:, None, 1] - e0[None, :, 1]) * d[None, :, 0]) / ln
    return dist.min(1) + pad >= 0


def straddles(pieces: list[dict]) -> list[dict]:
    """Furniture and containers standing partly on a rug: some of what they stand on (their mesh's lowest cells) over
    the rug's mesh and some beside it. A piece stands wholly on a rug or wholly off it. [{id, edid, rug, share}]."""
    import numpy as np
    from tools.places import shape
    rugs = [(p, shape.posed(p)) for p in pieces if p.get("model") and RUG.search(p.get("edid") or "")]
    if not rugs:
        return []
    out = []
    for p in pieces:
        if not p.get("model") or p.get("kind") not in ("furniture", "container") or RUG.search(p.get("edid") or ""):
            continue
        sp = shape.posed(p)
        if not sp.under.size:
            continue
        ii, jj = np.nonzero(~np.isnan(sp.under) & (sp.under <= sp.low() + FEET))
        if len(ii) < 2:
            continue
        XY = np.c_[(sp.i0 + ii + 0.5) * shape.CELL, (sp.j0 + jj + 0.5) * shape.CELL]
        for r, sr in rugs:
            if shape.boxes_apart(sp, sr):
                continue
            hull = np.asarray(sr.outline(), float)
            if len(hull) < 3:
                continue
            share = float(_inside(XY, hull, shape.CELL / 2).mean())
            if 0.1 < share < 0.9:
                out.append({"id": p["id"], "edid": p.get("edid"), "rug": r["id"], "share": round(share, 2)})
                break
    return out


def off_grid(pieces: list[dict]) -> list[dict]:
    """A kit's shell piece (a wall, floor, hall or chamber of an interior) turned off a right angle (or the half of one a kit's own corner pieces use) or tilted: a kit
    is laid on its grid, every piece square to the others, so its openings meet. [{id, edid, yaw, tilted}]."""
    out = []
    for p in pieces:
        e = p.get("edid") or ""
        if p.get("kind") != "building" or not p.get("model") or not SHELL.search(e) or NOT_SHELL.search(e):
            continue
        m = p["m"]
        s = _scale(p) or 1
        yaw = math.degrees(math.atan2(m[1][0], m[0][0])) % 45   # kits turn by right angles and by halves of one
        off = min(yaw, 45 - yaw)
        # level: the piece's up axis along the world's (a piece turned over by 180 is level)
        tilted = abs(abs(m[2][2] / s) - 1) > 1 - math.cos(math.radians(SQUARE))
        if off > SQUARE or tilted:
            out.append({"id": p["id"], "edid": p.get("edid"), "yaw_off": round(off, 2), "tilted": tilted})
    return out


def light_table() -> dict[str, dict]:
    """Each light base's radius and flags, from the catalogue (out/places/catalogue/lights.jsonl)."""
    from tools.places.bundle import REPO
    f = REPO / "out" / "places" / "catalogue" / "lights.jsonl"
    if not f.exists():
        return {}
    return {r["key"]: r["light"] for r in (json.loads(x) for x in f.read_text().splitlines() if x.strip())}


def crowded_lights(pieces: list[dict], table: dict[str, dict]) -> list[dict]:
    """Spots reached by more lights than Skyrim's own rooms ever let reach one spot: more than SHADOW_MAX lights that
    cast shadows, or more than LIGHTS_MAX lights in all (measured at each light's own spot over the 63 interiors of
    Skyrim, Dawnguard and Dragonborn we hold: at most 4 and 6). [{id, edid, shadow, lights}]."""
    L = [(p, table[p["base"]]) for p in pieces if p.get("base") in table]
    out = []
    for p, _ in L:
        xyz = [p["m"][0][3], p["m"][1][3], p["m"][2][3]]
        reach = [(q, t) for q, t in L if math.dist(xyz, [q["m"][0][3], q["m"][1][3], q["m"][2][3]]) <= float(t.get("radius") or 0)]
        sh = sum(1 for _, t in reach if "Shadow" in (t.get("flags") or ""))
        if sh > SHADOW_MAX or len(reach) > LIGHTS_MAX:
            out.append({"id": p["id"], "edid": p.get("edid"), "shadow": sh, "lights": len(reach)})
    return out


EYE = 100.0     # units over a thing's spot where a player stands to look at it


def lit_spots(rows: list[dict], table: dict[str, dict]) -> list[str]:
    """Each thing of a room a player walks up to (furniture, clutter, containers, statics) whose spot, at eye height,
    more lights reach than Skyrim's own rooms ever let reach one spot (LIGHTS_MAX in all, SHADOW_MAX casting
    shadows); a light reaches as far as its base's radius. One line per crowded thing, with the lights that reach it."""
    L = [(r, table[r["base"]]) for r in rows if r.get("base") in table and r.get("pos") and not r.get("removed")]
    out = []
    for r in rows:
        if r.get("removed") or not r.get("pos") or r.get("base") in table \
                or r.get("kind") not in ("furniture", "container", "clutter", "static"):
            continue
        at = [r["pos"][0], r["pos"][1], r["pos"][2] + EYE]
        reach = [(q, t) for q, t in L if math.dist(at, q["pos"]) <= float(t.get("radius") or 0)]
        sh = sum(1 for _, t in reach if "Shadow" in (t.get("flags") or ""))
        if sh > SHADOW_MAX or len(reach) > LIGHTS_MAX:
            out.append(f"{r['id']}: {len(reach)} lights reach it ({sh} casting shadows; Skyrim's rooms never more "
                       f"than {LIGHTS_MAX} and {SHADOW_MAX}): " + ", ".join(sorted({q['id'] for q, _ in reach})))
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


def _as_its_maker_set_it(sc) -> set[str]:
    """The room's own rows that stand as the source cell has them: the same base, place, turn and size (a chest given
    only a name, a lock or a reason of ours)."""
    src, of = getattr(sc, "maker_src", None), (getattr(sc, "info", None) or {}).get("copy_of")
    from pathlib import Path
    own = {r.get("src") or r["id"]: r for r in (sc.files["spaces"].get(sc.space) or {}).get("refs") or []
           if r.get("pos") and not r.get("removed") and not r.get("added")}
    if not (src and of and own) or ((sc.info.get("cut") or {}).get("empty")):      # a kit's room takes only a cell's header
        return set()
    out, at = set(), Path(src) / "spaces" / of.split("/", 1)[-1] / "refs.jsonl"
    if not at.exists():        # a kit's room: the cell it names lends its light and sound, and its maker set nothing in it
        return out
    with open(at) as f:
        for line in f:
            m = json.loads(line)
            r = own.get(m["id"])
            if r and r.get("base") == m.get("base") and abs((r.get("scale") or 1) - (m.get("scale") or 1)) < 1e-3 \
                    and all(abs(a - b) < 0.01 for k in ("pos", "rot") for a, b in zip(r.get(k) or [0, 0, 0], m.get(k) or [0, 0, 0])):
                out.add(r["id"])
    return out


def hand_made(sc, also: set | None = None) -> set[str]:
    """The ids a hand placed, moved or swapped in the space: rows with a reason or a tier (added), a room's own
    overrides of its source copy (a moved source piece), and the ids a look session touched (`also`); a piece swapped
    back to the source's own base is the source's arrangement again, not the hand's, and so is a piece given only a
    name or a lock where its maker set it."""
    made = _as_its_maker_set_it(sc) if sc.space != "exterior" else set()

    def back(r):   # swapped and swapped back to the source's own piece: the source's arrangement again
        return r.get("swapped_from") and r.get("swapped_from") == r.get("base")
    ids = {r["id"] for r in sc.refs.values() if (r.get("why") or r.get("tier") or ".LOOK" in r["id"]) and not back(r)}
    if sc.space != "exterior":
        ids |= {r["id"] for r in (sc.files["spaces"].get(sc.space) or {}).get("refs") or []
                if r.get("pos") and not r.get("removed") and not back(r)}
    ids -= made
    return ids | ({i for i in (also or set()) if not back(sc.refs.get(i) or {})})


SHELL_WORDS = re.compile(r"wall|floor|interior|shell|ceiling|roof|corner|platform|plank|hut|house|room|cave|hall|stair|corridor|tunnel", re.I)


def shell_plan(pieces: list[dict]):
    """The room's plan as its own shell stands: the convex hull, from above, of the posed corners of its walls,
    floors and roof (the shell's building and static pieces: their editor id says so, or they are the room's large
    pieces). None when the room has no such piece (a cave of rock alone)."""
    import numpy as np
    from scipy.spatial import Delaunay
    pts = []
    for p in pieces:
        if p.get("kind") not in ("building", "static") or not p.get("m") or p.get("lo") is None:
            continue
        if not (SHELL_WORDS.search(p.get("edid") or "") or _area(p) > 250_000):
            continue
        lo, hi = np.asarray(p["lo"], float), np.asarray(p["hi"], float)
        m = np.asarray(p["m"], float)
        for x in (lo[0], hi[0]):
            for y in (lo[1], hi[1]):
                w = m @ np.array([x, y, (lo[2] + hi[2]) / 2, 1.0])
                pts.append(w[:2])
    if len(pts) < 4:
        return None
    try:
        return Delaunay(np.asarray(pts, float))
    except Exception:  # noqa: BLE001 - a shell in a line: no plan to judge by
        return None


def _area(p: dict) -> float:
    s = float(np_norm(p["m"]))
    return (p["hi"][0] - p["lo"][0]) * (p["hi"][1] - p["lo"][1]) * s * s


def np_norm(m) -> float:
    import numpy as np
    return float(np.linalg.norm(np.asarray(m, float)[:3, 0]))


def outside(pieces: list[dict], mine: set | None = None) -> list[dict]:
    """The furnishing (furniture, containers, clutter, lights) standing outside the room's shell from above: a thing
    laid off the room's floor, in the void past its walls, which a flat floor read alone cannot see."""
    plan = shell_plan(pieces)
    if plan is None:
        return []
    out = []
    for p in pieces:
        if p.get("kind") not in ("furniture", "container", "clutter", "light") or not p.get("m"):
            continue
        if mine is not None and p["id"] not in mine:
            continue
        xy = [p["m"][0][3], p["m"][1][3]]
        if plan.find_simplex([xy])[0] < 0:
            out.append({"id": p["id"], "edid": p.get("edid"), "at": [round(v) for v in xy]})
    return out


WAY_TALL = 140.0        # how high over a way a thing is still in it: a person's 128 units and a hand; more reaches through a ceiling to the floor above a stair
BLOCK_NEAR = 40.0       # a walker's half-width and a margin (the player's collision capsule radius, the check's chosen margin); to be re-measured against the game's own furniture
BED_WALL = 24.0         # a bed stands against a wall when its mesh lies this near one
DOOR_STEP = 60.0        # the walk-through point of a door: this far out of it into the room
STAIR_WORDS = re.compile(r"stair|steps|ramp|ladder", re.I)
BED_WORDS = re.compile(r"bed(?!side|post|stand|ding)|bedroll|hammock", re.I)
BED_NOT = re.compile(r"marker|rug|pelt|fur(?!n)|^fx", re.I)
FURNITURE_WORDS = re.compile(r"bed|bench|table|shelf|shelves|chest|cupboard|dresser|wardrobe|desk|counter|crate|barrel|mat\b|hammock|chair|stool|cabinet", re.I)
WALL_NOT = re.compile(r"(?<!shop)floor|ceil|roof|rug|marker|^fx|stair|steps|ramp|ladder|door", re.I)   # a kit room named Shopfloor is a whole room


def _sample(T, n: int = 4):
    """Points on triangles T (k, 3, 3): vertices, and a barycentric grid of n steps, so a large low-poly face is
    not read by its corners alone."""
    import numpy as np
    pts = [T.reshape(-1, 3)]
    for i in range(1, n):
        for j in range(1, n - i):
            u, v = i / n, j / n
            pts.append(T[:, 0] * (1 - u - v) + T[:, 1] * u + T[:, 2] * v)
    return np.concatenate(pts)


def _seg_dist(P, A, B):
    """Plan distance (n, m) from points P (n, 2) to segments A->B (m, 2)."""
    import numpy as np
    d = B - A
    L = np.maximum((d * d).sum(1), 1e-9)
    t = np.clip(((P[:, None, :] - A[None]) * d[None]).sum(2) / L[None], 0, 1)
    X = A[None] + t[..., None] * d[None]
    return np.linalg.norm(P[:, None, :] - X, axis=2)


def _seg_dist_min(P, A, B, pairs: int = 1 << 16) -> float:
    """The least plan distance from points P (n, 2) to segments A->B (m, 2), read in slices of about `pairs` point and
    segment pairs: the same number as _seg_dist(P, A, B).min() without its (n, m, 2) arrays, which for a detailed bed
    beside a carried room's walls reached 8.5 GB (Helstrom 01ArgonianHouseinside.8, 2026-12-15).
    A slice lies in the processor's cache: a million pairs a slice took 100 MB and twice as long."""
    if not len(P) or not len(A):
        return math.inf
    step = max(1, pairs // len(A))
    return float(min(_seg_dist(P[i:i + step], A, B).min() for i in range(0, len(P), step)))


def _stair_ends(T):
    """The two ends of a stair's walk line: [(plan segment A, B, z)] for its top and its bottom, each the plan extent of
    the triangle vertices lying in the highest (lowest) tenth of its height."""
    import numpy as np
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    up = N[:, 2] / np.maximum(np.linalg.norm(N, axis=1), 1e-9)
    T = T[up > 0.3]     # treads only: a stair's undersides and risers are no walk line
    if not len(T):
        return []
    V = T.reshape(-1, 3)
    z0, z1 = float(V[:, 2].min()), float(V[:, 2].max())
    if z1 - z0 < 20:
        return []
    out = []
    for sel, z in ((V[:, 2] >= z1 - 0.1 * (z1 - z0), z1), (V[:, 2] <= z0 + 0.1 * (z1 - z0), z0)):
        Q = V[sel][:, :2]
        c = Q.mean(0)
        u, s, vt = np.linalg.svd(Q - c, full_matrices=False)
        ax = vt[0]
        t = (Q - c) @ ax
        out.append((c + ax * t.min(), c + ax * t.max(), z))
    return out


def furniture_like(p: dict) -> bool:
    """A piece that stands in a walker's way where it is put: furniture, containers and the furniture-like statics
    (clutter is walked over)."""
    if p.get("m") is None or re.search(r"marker|^fx|light|lantern|candle", p.get("edid") or "", re.I) \
            or STAIR_WORDS.search((p.get("edid") or "") + " " + str(p.get("model") or "")):
        return False
    return p.get("kind") in ("furniture", "container") or (p.get("kind") == "static" and FURNITURE_WORDS.search(p.get("edid") or ""))


KIT_HEARTH = "the kit's hearth"
STOREY = 120.0        # units: a goal this far above or below a door is on another floor, come to by the stairs


def door_mid(p: dict, tris=None):
    """The middle of a door's opening in plan: where the door stands, or, for a kit's leaf modelled from its hinge, the
    middle of the leaf. A source's door is read where its maker stood it, for it may stand open."""
    import numpy as np
    M = np.asarray(p["m"], float)
    o = M[:2, 3].copy()
    if not re.match(r"argonia[/\\]", str(p.get("model") or ""), re.I):
        return o
    t = tris if tris is not None else _solid_tris(p)
    if t is None or not len(t):
        return o
    x = M[:2, 0] / (np.linalg.norm(M[:2, 0]) or 1.0)
    q = np.asarray(t, float).reshape(-1, 3)[:, :2] @ x
    return o + x * ((q.min() + q.max()) / 2 - o @ x)


def ways(pieces: list[dict], arrivals=(), hearths=(), tris=None, walked: bool = False) -> list[tuple]:
    """Where a walker must go in a room: [(label, plan A, plan B, z)], each a segment (a point is a segment of no
    length): a stair's head and foot, a door's walk-through point (DOOR_STEP out of it into the room), a door's
    arrival point, a hearth's mouth, and the clear way from each doorway to each hearth's mouth and stair's foot of its
    own floor. `walked`: a room the city's kit built has no straight way kept through it to a hearth or a stair: it is walked
    round what stands in it, on the kit's own walker (placing/validate.walk), when it is furnished."""
    import numpy as np

    def T(p):
        return tris(p) if tris is not None else _solid_tris(p) if p.get("model") is not None else None

    def name(p):
        return (p.get("edid") or "") + " " + str(p.get("model") or "")
    # the ways: (label, plan A, plan B, z) each a segment (a point is a segment of no length)
    ways = []
    for p in pieces:
        if p.get("m") is None:
            continue
        if STAIR_WORDS.search(name(p)) and p.get("kind") in ("building", "static", "furniture"):
            t = T(p)
            for k, (a, b, z) in zip(("head", "foot"), _stair_ends(t) if t is not None else []):
                ways.append((f"the {k} of stair {p['id']}", a, b, z))
    solid = [p for p in pieces if p.get("m") is not None and p.get("model") is not None and p.get("kind") in ("building", "static")]
    pts = [np.asarray(p["m"], float)[:2, 3] for p in solid] or [np.zeros(2)]
    mid = np.mean(pts, axis=0)
    for p in pieces:
        if p.get("kind") != "door" or p.get("m") is None:
            continue
        M = np.asarray(p["m"], float)
        o = door_mid(p, T(p))
        f = M[:2, 1] / (np.linalg.norm(M[:2, 1]) or 1.0)
        pt = o + f * DOOR_STEP
        if np.linalg.norm(o - f * DOOR_STEP - mid) < np.linalg.norm(pt - mid):
            pt = o - f * DOOR_STEP
        ways.append((f"the doorway of door {p['id']}", pt, pt, float(M[2, 3])))
    for to_pos, label in arrivals:
        a = np.asarray(to_pos[:2], float)
        ways.append((f"the arrival from {label}", a, a, float(to_pos[2]) if len(to_pos) > 2 else 0.0))
    for h, label in hearths:   # a hearth's mouth: where its fire is tended, kept as clear as a doorway
        a = np.asarray(h[:2], float)
        ways.append((f"the mouth of {label}", a, a, float(h[2]) if len(h) > 2 else 0.0))
    # the clear ways a walker takes through the room: from each doorway to each hearth's mouth and each stair's foot
    doors_ = [(lb, a, z) for lb, a, b, z in ways if lb.startswith("the doorway of")]
    goals = [(lb, a, z) for lb, a, b, z in ways if lb.startswith("the mouth of") or (lb.startswith("the foot of"))]
    for dl, a, z in doors_ if not walked else ():
        for gl, g, gz in goals:
            if gl.endswith(KIT_HEARTH) or abs(gz - z) > STOREY:
                continue
            ways.append((f"the way from {dl[4:]} to {gl[4:]}", a, g, z))
    return ways


_WALLS: dict = {}


def _walls_in(t, reach) -> tuple:
    """(whether a piece has an upright face at all, those of them that come within `reach`: its low corner, its high)."""
    import numpy as np
    got = []
    for v in (t[i:i + 50_000] for i in range(0, 0 if t is None else len(t), 50_000)):       # a room's shell is half a million triangles
        N = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        n = np.linalg.norm(N, axis=1)
        v = v[(n > 1e-6) & (np.abs(N[:, 2]) / np.maximum(n, 1e-9) < 0.5)]
        if len(v):
            got.append(v[((v.max(1) >= reach[0]) & (v.min(1) <= reach[1])).all(1)])
    return bool(got), np.concatenate(got) if got else np.zeros((0, 3, 3))


def blocking(pieces: list[dict], arrivals=(), mine: set | None = None, tris=None, hearths=(), walked: bool = False) -> list[dict]:
    """Furniture that stands where a walker must go, and a bed standing free of every wall, from the pieces' real
    triangles (a box of bounds only decides what is worth reading). Furniture (furniture, containers and the
    furniture-like statics; clutter is walked over) within BLOCK_NEAR of a stair's head or foot (the two ends of its
    walk line), of a door's walk-through point (DOOR_STEP out of it into the room) or of a door's arrival point
    (`arrivals`: [(to_pos, label)]); a bed (BED_WORDS) with no wall within BED_WALL of its mesh. With `mine`, furniture of
    the hand's own and every bed in a way; a bed's wall only for the hand's own beds. [{id, edid, rule, blocks, dist}]."""
    import numpy as np
    tris = tris or _solid_tris
    cache: dict = {}

    def T(p):
        if p["id"] not in cache:
            cache[p["id"]] = tris(p) if p.get("model") is not None or tris is not _solid_tris else None
        return cache[p["id"]]

    def name(p):
        return (p.get("edid") or "") + " " + str(p.get("model") or "")

    def bed(p):
        return p.get("kind") == "furniture" and BED_WORDS.search(name(p)) and not BED_NOT.search(name(p))

    fs = [p for p in pieces if furniture_like(p)]
    ways_ = ways(pieces, arrivals, hearths, T, walked)
    from tools.places.settle import cooks_on
    fires = [p for p in pieces if p.get("m") is not None and HEARTH_WORDS.search(name(p))]
    out = []
    for f in fs:
        if mine is not None and f["id"] not in mine and not bed(f):
            continue
        t = T(f)
        if t is None:
            continue
        S = None
        over = [q["id"] for q in fires if cooks_on(f, q)]     # a pot hung over a hearth's fire is what its mouth is for
        for label, a, b, z in ways_:
            if label.endswith(tuple(f" {i}" for i in (f["id"], *over))):
                continue
            if label.endswith(KIT_HEARTH) and re.search("cookingpot|cookpot", name(f), re.I):      # the same, the hearth built into the shell
                continue
            lo, hi = np.minimum(a, b) - BLOCK_NEAR, np.maximum(a, b) + BLOCK_NEAR
            keep = t[((t[:, :, :2].max(1) >= lo) & (t[:, :, :2].min(1) <= hi)).all(1) & (t[:, :, 2].max(1) > z - 24) & (t[:, :, 2].min(1) < z + WAY_TALL)]
            if not len(keep):
                continue
            S = _sample(keep)
            S = S[(S[:, 2] > z - 24) & (S[:, 2] < z + WAY_TALL)]
            if not len(S):
                continue
            d = float(_seg_dist(S[:, :2], a[None], b[None]).min())
            if d <= BLOCK_NEAR:
                out.append({"id": f["id"], "edid": f.get("edid"), "rule": "way", "blocks": label, "dist": round(d, 1), "say": _say(d)})
    # a bed's wall is judged for the beds the stroke moved (with `mine`) or every bed (without): a cupboard put
    # down leaves another bed's wall where it was, and reading every wall for it cost 21 s a judge (2026-12-20)
    # a bed swapped like for like stands where the source's own bed stood: its place is the maker's, no choice of ours
    beds = [p for p in pieces if bed(p) and not p.get("swapped_from") and (mine is None or p["id"] in mine)]
    walls, stands = [], False
    # only the walls that come within BED_WALL of some bed, about its height, are held
    at = [t.reshape(-1, 3) for t in map(T, beds) if t is not None]
    reach = (np.min([q.min(0) for q in at], 0) - [BED_WALL, BED_WALL, 0], np.max([q.max(0) for q in at], 0) + [BED_WALL, BED_WALL, 120]) if at else (np.zeros(3), np.zeros(3))
    solid = [p for p in pieces if p.get("m") is not None and p.get("model") is not None and p.get("kind") in ("building", "static")]
    for p in solid if beds else ():
        if WALL_NOT.search(name(p)) or bed(p) or furniture_like(p):
            continue
        key = (p["model"], np.asarray(p["m"], float).tobytes(), np.asarray(reach).tobytes()) if tris is _solid_tris else None
        got = _WALLS.get(key) if key else None
        if got is None:
            got = _walls_in(T(p), reach)
            if key:         # a room is judged some times over, its shell the same each time
                if len(_WALLS) > 4000:
                    _WALLS.clear()
                _WALLS[key] = got
        if got[0]:
            stands = True
            walls.append(got[1])
    W = np.concatenate(walls) if stands else None
    for p in beds:
        t = T(p)
        if t is None or W is None:
            continue
        z0 = float(t[:, :, 2].min())
        w = W[(W[:, :, 2].max(1) > z0 + 5) & (W[:, :, 2].min(1) < z0 + 120)]
        lo, hi = t[:, :, :2].reshape(-1, 2).min(0) - BED_WALL, t[:, :, :2].reshape(-1, 2).max(0) + BED_WALL
        near = w[((w[:, :, :2].max(1) >= lo) & (w[:, :, :2].min(1) <= hi)).all(1)]
        S = _sample(t)[:, :2]
        best = math.inf
        if len(near):
            A = near[:, :, :2]
            # a vertical face is a segment in plan: its two farthest corners
            ij = [(0, 1), (0, 2), (1, 2)]
            ln = np.stack([np.linalg.norm(A[:, i] - A[:, j], axis=1) for i, j in ij])
            k = ln.argmax(0)
            a = np.stack([A[r, ij[c][0]] for r, c in enumerate(k)])
            b = np.stack([A[r, ij[c][1]] for r, c in enumerate(k)])
            ab = np.unique(np.concatenate((a, b), 1), axis=0)       # a wall's many faces stand on few lines, and a corner is many triangles' own
            best = _seg_dist_min(S[::max(1, len(S) // 200)], ab[:, :2], ab[:, 2:])      # a bed at its wall is told from a few of its points
            if best > BED_WALL:
                best = _seg_dist_min(np.unique(S, axis=0), ab[:, :2], ab[:, 2:])
        if best > BED_WALL:
            out.append({"id": p["id"], "edid": p.get("edid"), "rule": "free", "blocks": "no wall within " + _say(BED_WALL) + " of its sides or ends",
                        "dist": None if best == math.inf else round(best, 1),
                        "say": None if best == math.inf else _say(best)})
    return out


def _say(u: float) -> str:
    from tools.game_units import say
    return say(u)


HEARTH_WORDS = re.compile(r"hearth|fireplace|firepit|campfire|cookfire", re.I)


def kit_walked(sc) -> bool:
    """Whether this is a room a city's kit built, whose ways are proved by walking it: by its place's own record, so that it
    is told the same where the kit is not staged."""
    import json

    from tools.places.seat import PLACES
    f = PLACES / str(getattr(sc, "place_id", None) or "") / "spaces" / str(sc.space) / "space.json"
    return f.is_file() and bool((json.loads(f.read_text()).get("kit") or {}).get("room"))


def _hearths(sc) -> list:
    """Each hearth's mouth in this room: a hearth piece's own origin, or a kit room's Hearth view's target (the kit
    builds its hearth into the shell: Gideon's homes)."""
    import numpy as np
    out = [(list(np.asarray(p["m"], float)[:3, 3]), f"hearth {p['id']}") for p in sc.pieces
           if p.get("m") is not None and HEARTH_WORDS.search(f"{p.get('edid') or ''} {p.get('model') or ''}")]
    try:
        from tools.places import kit_intake
        rd = kit_intake.room_dir(getattr(sc, "place_id", None) or "", sc.space)
        v = kit_intake.views(rd).get("Hearth") if rd else None
    except Exception:  # noqa: BLE001 - no kit here: the hearth pieces alone
        v = None
    if v:
        t = v["target"]
        out.append(([t[0], t[1], 0.0], KIT_HEARTH))
    return out


def _arrivals(sc) -> list:
    """Where each outer door's way in lands in this room: [(to_pos, the door's id)], read from the exterior's door rows
    that open to this space."""
    out = []
    for sp in (getattr(sc, "files", None) or {}).get("spaces", {}).values():
        for r in sp.get("refs") or []:
            d = r.get("door") or {}
            if d.get("to_space") == sc.space and d.get("to_pos"):
                out.append((list(d["to_pos"]), r.get("id")))
    return out


def floaters(sc) -> list[dict]:
    """The space's things nothing holds up: the probe's floaters, and what the game drops at cell load (draft/falls.py:
    a moving body with no surface within reach under it), one test of whether a thing is held up."""
    floats = [f for f in sc.faults() if f.get("fault") in ("floats", "floating")]
    from tools.places.draft import falls
    rows = [r for r in sc.refs.values() if r.get("pos")]
    have = {f["id"] for f in floats}
    return floats + [{"id": i, "fault": "falls", "why": msg} for i, msg in
                     falls.falling(rows, falls.bases_of(rows), ground=None if sc.space != "exterior" else sc.ground)
                     if i not in have]


def check_space(sc, mine: set | None = None) -> dict:
    """The space's floaters, bleeders, lone loose things and ruled rows. With `mine` (hand_made), bleeders, lone things
    and rows are of the hand's own pieces: a source's own arrangement (Bethesda hooks a chandelier into its beam and
    sets a counter into a wall) is read, not mended."""
    floats = floaters(sc)
    bl, ln, rw = bleeders(sc.pieces, fabric={r["id"] for r in sc.refs.values() if r.get("kit")}), lone(sc.pieces), ruled(sc.pieces)
    types = {k: (b or {}).get("type") or "" for k, b in (getattr(sc, "bases", None) or {}).items()}
    name = ((getattr(sc, "info", None) or {}).get("name") or "") if sc.space != "exterior" else ""
    sz, st = scaled(sc.pieces, types), straddles(sc.pieces)
    room = sc.space != "exterior"
    tw = thrown(sc.pieces, types) if room else []
    bk = books(sc.pieces, types, name) if room else []
    hg = hangings(sc.pieces) if room else []
    og = off_grid(sc.pieces) if room else []
    cl = crowded_lights(sc.pieces, light_table()) if room else []
    ot = outside(sc.pieces, mine) if room else []
    if mine is not None:
        cl = [x for x in cl if x["id"] in mine]
        bl = [b for b in bl if b["id"] in mine or b["into"] in mine]
        ln = [x for x in ln if x["id"] in mine]
        rw = [x for x in rw if set(x["ids"]) & mine]
        sz = [x for x in sz if x["id"] in mine]
        tw = [x for x in tw if x["id"] in mine or x["into"] in mine]
        st = [x for x in st if x["id"] in mine or x["rug"] in mine]
        hand_bases = {p["base"] for p in sc.pieces if p["id"] in mine}
        bk = [x for x in bk if x["base"] in hand_bases or (x["base"] is None and hand_bases & {p["base"] for p in sc.pieces if types.get(p["base"]) in ("Book", "BOOK")})]
        hg = [x for x in hg if set(x["bases"]) & hand_bases]
        og = [x for x in og if x["id"] in mine]
    cx = crossings(sc.pieces, mine if mine is not None else {p["id"] for p in sc.pieces}) if room else []
    bk2 = blocking(sc.pieces, _arrivals(sc), mine, walked=kit_walked(sc)) if room else []
    north = any(re.search(r"northmarker", p.get("edid") or "", re.I) for p in sc.pieces)
    return {"space": sc.space, "pieces": len(sc.pieces), "over_refs": room and len(sc.pieces) > REFS_P90,
            "north_marker": north if room else None, "floaters": floats, "bleeders": bl, "lone": ln, "rows": rw,
            "scaled": sz, "thrown": tw, "straddles": st, "books": bk, "hangings": hg, "off_grid": og, "lights": cl,
            "outside": ot, "crosses": cx, "blocking": bk2}


FAULTS = ("floaters", "bleeders", "lone", "rows", "scaled", "thrown", "straddles", "books", "hangings", "off_grid", "lights",
          "outside", "crosses", "blocking")


def room_open_glaze(place: str, space: str) -> list[dict]:
    """A room's open glaze patches as the scene draws it (surfaces.open_glaze), or none when no structural piece of its
    shell is drawn in the glaze at all (read from the models' materials, without their triangles)."""
    from tools.places import assets, surfaces
    from tools.places.look.scene import Scene
    sc = Scene(place, None, space=space)
    for p in sc.pieces:
        if not p.get("model") or not surfaces._structural(p):
            continue
        b = sc.bases.get(p.get("base") or "") or {}
        meta = assets.mesh_info(p["model"], 0, b.get("bounds"), b.get("key") or p.get("base")) or {}
        if any(surfaces.GLAZE.search(m.get("diffuse") or "") for m in meta.get("materials") or []):
            return surfaces.by_doors(surfaces.open_glaze(sc.pieces, sc.bases), sc.pieces, sc.bases)
    return []


def room_glaze(sc) -> dict:
    """One room's open glaze: its open patches and their sum in m2 (surfaces.open_glaze on the room's own pieces)."""
    from tools.places import surfaces
    cat = getattr(sc, "bases", {}) or {}
    op = surfaces.by_doors(surfaces.open_glaze(sc.pieces, cat), sc.pieces, cat)
    return {"space": sc.space, "open": op, "open_m2": round(sum(p["m2"] for p in op), 2)}


def surfaces_main(a) -> int:
    """`interiors <place> surfaces`: each room's (or one room's) shell share in stone and plain glaze, with --planes its
    glazed wall planes, with --open the glaze still seen; or a plan not yet carried (--plan)."""
    from tools.places import surfaces
    from tools.places.look.scene import Scene
    if a.plan:
        from tools.places.draft import io
        for p in a.plan:
            sid, cell = p.split("/", 1)
            cat = io.catalogue_bases({r["base"] for r in io.load(f"src.{sid}").spaces[cell].refs if r.get("base")})
            print(json.dumps({"plan": p, **surfaces.room(surfaces.source_pieces(p, cat), cat, a.planes)}))
        return 0
    ops = None
    if a.session:
        from tools.places.look.daemon import flat, load_session
        ops = flat(load_session(a.place)["strokes"])
    sc0 = Scene(a.place, ops)
    spaces = [a.space] if a.space else [s for s in sc0.files["spaces"] if s != "exterior"]
    for s in spaces:
        sc = Scene(a.place, ops, space=s)
        r = {"space": s, **surfaces.room(sc.pieces, sc.bases, a.planes)}
        if a.open:
            r.update({k: v for k, v in room_glaze(sc).items() if k != "space"})
        print(json.dumps(r), flush=True)
    return 0


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("interiors", world="none")
def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places interiors")
    ap.add_argument("place")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--space")
    c.add_argument("--all", action="store_true", help="the source's own pieces too, not only the hand's")
    c.add_argument("--session", action="store_true", help="the place as this tree's look session has it")
    st = sub.add_parser("settle")
    st.add_argument("--space", required=True)
    st.add_argument("--ids", nargs="*")
    st.add_argument("--dry", action="store_true")
    st.add_argument("--commit", metavar="WHY")
    al = sub.add_parser("alike")
    al.add_argument("--session", action="store_true")
    al.add_argument("--with", dest="others", nargs="*", default=[])
    su = sub.add_parser("surfaces", help="each room's shell in stone and plain glaze; its glazed planes; its open glaze")
    su.add_argument("--space")
    su.add_argument("--planes", action="store_true")
    su.add_argument("--open", action="store_true")
    su.add_argument("--session", action="store_true")
    su.add_argument("--plan", nargs="*", default=[], help="<source id>/<cell> of a plan not yet carried")
    a = ap.parse_args(argv)
    if a.cmd == "surfaces":
        return surfaces_main(a)
    from tools.places.look.scene import Scene as _Scene
    ops, touched = [], set()
    if a.cmd == "settle":
        return settle_main(a)
    if a.session:
        from tools.places.look.daemon import flat, load_session
        ops = flat(load_session(a.place)["strokes"])
        touched = {o.get("id") or (o.get("ref") or {}).get("id") for o in ops}

    def Scene(place, space="exterior"):
        return _Scene(place, ops if place == a.place else None, space=space)
    if a.cmd == "check" and a.space and a.space != "exterior":   # one room loads that room alone, never the town
        sc = Scene(a.place, space=a.space)
        r = check_space(sc, None if a.all else hand_made(sc, touched))
        print(json.dumps(r))
        return 1 if sum(len(r[k]) for k in FAULTS) else 0
    sc0 = Scene(a.place)
    spaces = [s for s in sc0.files["spaces"] if s != "exterior"]
    if a.cmd == "check":
        todo = [a.space] if a.space else ["exterior"] + spaces
        bad = 0
        for s in todo:
            sc = sc0 if s == "exterior" else Scene(a.place, space=s)
            r = check_space(sc, None if a.all else hand_made(sc, touched))
            bad += sum(len(r[k]) for k in FAULTS)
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


def add_stroke(sess: dict, stroke: list[dict]) -> None:
    """A stroke appended to a look session, each op numbered as the look numbers a hand's ops (the session's edits
    are read back by their numbers)."""
    for op in stroke:
        sess["n_op"] = op["n"] = sess.get("n_op", 0) + 1
    sess["strokes"].append(stroke)


def unreadable(place: str, strokes: list[list[dict]]) -> str | None:
    """Why the look could not read these session strokes back (an op unnumbered or out of order, an op that does not
    apply to the place files), or None: the strokes are applied to the place files as the look applies them."""
    from tools.places import edits
    from tools.places.look.daemon import flat
    from tools.places.look.scene import data_out
    from tools.places.seat import PLACES
    ops = flat(strokes)
    ns = [o.get("n") for o in ops]
    if any(not isinstance(n, int) for n in ns) or ns != sorted(set(ns)):
        return f"the session's ops are not numbered one after another: {ns[-8:]}"
    try:
        edits.apply(edits.load_place(PLACES / place), ops, edits.bundle_source(data_out() / "bundles"))
    except Exception as e:  # noqa: BLE001  any failure to apply is a stroke the look cannot read
        return f"{type(e).__name__}: {e}"[:300]
    return None


def settle_main(a) -> int:
    """`settle`: the room as this tree's look session has it, its named pieces settled; one row per piece."""
    from tools.places import settle
    from tools.places.look import verbs
    from tools.places.look.daemon import flat, load_session, save_session
    from tools.places.look.scene import Scene
    from tools.places.seat import PLACES
    sess = load_session(a.place)
    ops = flat(sess["strokes"])
    sc = Scene(a.place, ops or None, space=a.space)
    touched = {o.get("id") or (o.get("ref") or {}).get("id") for o in ops}
    ids = a.ids or settle.default_ids(sc, touched)
    got = settle.settle(sc.pieces, ids, settle.held_rows(sc, PLACES / a.place))
    stroke = settle.ops(sc, got)
    from tools.places import rooms_rest   # the one verdict: settle never ends in a state the rule rejects
    named = set(ids)
    still = [f for f in rooms_rest.judge(rooms_rest.after(sc, stroke), named) if f["id"] in named or f["into"] in named]
    for g in got:
        bad = [f["text"].split(": settle it")[0].split(": place it again")[0] for f in still
               if g["id"] in (f["id"], f["into"])]
        if bad:
            g = g | {"left": True, "did": f"refused: {g['did']}; the rooms rule still rejects it: {'; '.join(bad)}"}
        print(json.dumps(g, default=float))
    if still:
        print(json.dumps({"settled": 0, "written": False, "refused": "the rooms rule rejects the room as settle would "
                          "leave it: move or swap the refused pieces by hand (a thing meant to stand on furniture "
                          "takes place --within <its id>)"}))
        return 1
    if a.dry or not stroke:
        print(json.dumps({"settled": len(stroke), "written": False}))
    elif a.commit:
        print(json.dumps({"settled": len(stroke)} | verbs.write_agent_save(a.place, [stroke], a.commit), default=str))
    else:
        add_stroke(sess, stroke)
        why = unreadable(a.place, sess["strokes"])
        if why:   # never a stroke the look cannot read back: the session is left as it was
            print(json.dumps({"settled": 0, "written": False, "refused": why}))
            return 1
        save_session(a.place, sess)
        print(json.dumps({"settled": len(stroke), "written": "the look session (look, then look commit -m ...)"}))
    return 1 if any(g["left"] and not g["did"].startswith("left alone") for g in got) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
