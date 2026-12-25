"""The hill at a kit city's foot graded back to a bank (skill place-kit-intake, The ground).

    python -m tools.places.kit_banks gideon,giovesse [--write]    # the places whose ground meets, in one run

A kit is fitted to ground whose rivers and shores the province's base cut straight down: beside a wall or a moat that
reads as a cliff of bare land, taller than the walls. Skyrim's own land has such groups round its walled towns (over the
49 cells of Whiterun 35 of 8 squares or more, 18 of 16 or more, read from Skyrim.esm), with rock on them. This lists each group
of GROUP or more land squares over STEEP degrees above the water, within REACH of the kit's pieces, and with `--write`
adds to `land.jsonl` the rows that lower the hill to a bank rising from the shore at PITCH degrees, the pitch wandering
as a bank's does: nothing under the water, nothing within APRON of a piece, and no land raised. A crest beside the water
(land over CREST higher than both of two opposite neighbours) is one spike or a thin dyke, which a player sees as a shard
with its paint drawn out in streaks: with `--write` it is worn down with the shore about it, to 128 units from a piece.
A strip of low land no wider than two vertices between two waters is taken under them where our own changes raised it out
of the province's water: its edge is a zigzag. Ground that is the province's own and dry never goes under, whatever our
rows did to it: a crest of it that is a strip is worn to CREST over the water, no lower, which is neither a crest nor a
low strip. Before it writes, the run judges its rows by the draft check's rule (`kit_land.crossings`) and writes none
where one breaks it.
A sheer shore that runs aslant to the land's squares draws its water line as a stair of straight steps, because the line
clings to the wet vertices below a high lip. Where a player sees one, `--lay X,Y,RADIUS --write` lays the lip back round that
spot: the dry vertices beside the water come down to the depth beside them, so the line runs through the middle of its squares.
No dry vertex goes under and no wet one is touched.
Each cell goes to the place that writes it already, else to the first place named. A clone with no world reads the land as
tools.places.kit_land does. Exit 1 while a group of LEFT or more
or a crest stands, or a strip of either kind: ours, or the province's own that rows of this tool wore low (take those entries
out of `land.jsonl`, then run again)."""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict

import numpy as np

from tools.kits.economy import blocks as K
from tools.places.kit_intake import ROOT, UNITS, load
from tools.places.kit_land import Window, own_land, patched, refuse_crossings, water

STEP, WATER = 128.0, 0.0           # the world's water; main stops where the land says another height
DRY = 8.0                          # the least a shore is worn to: a step over the water
ROUNDS = 12
STEEP, GROUP, LEFT, REACH, APRON, PITCH = 45.0, 8, 16, 2600.0, 256.0, 31.0
CREST, SHORE = 48.0, 384.0
ROCK = re.compile(r"rock|cliff|boulder|reef", re.I)
CLING, STAIR, SEEN = 0.8, 3, 1536.0  # a stair: the edge in the last fifth of its square, three corners in a run, so near a piece
TOOTH, SAW, MOST = 20.0, 300.0, 40.0  # a saw, by eye on nine shores: 500 units of teeth in a run and more read as one, 250 and less do not
LOW = 16.0                          # a laid shore's first dry vertices over the water: as far over it as the bed beside them is under
WHY = "the hill's cliff at the water's edge graded back to a bank of Skyrim's own pitch"
HILL = "the hill beside the fort cut back to a slope no steeper than its own"      # the country's hill where a kit's cut ends in it


def slopes(A: np.ndarray) -> np.ndarray:
    """Degrees of each land square above the water (row north, column east; the last row and column 0)."""
    A, s = np.maximum(A, WATER), np.zeros(A.shape)
    s[:-1, :-1] = np.degrees(np.arctan(np.hypot(np.diff(A, axis=1)[:-1], np.diff(A, axis=0)[:, :-1]) / STEP))
    return s


def groups(A: np.ndarray, near: np.ndarray) -> tuple[np.ndarray, list]:
    """The steep squares in groups of GROUP or more within REACH of a piece but not on its apron; -> (squares, groups)."""
    from scipy import ndimage as nd
    s = (slopes(A) > STEEP) & (near < REACH) & (near >= APRON)
    lab, n = nd.label(s, np.ones((3, 3)))
    size = np.bincount(lab.ravel(), minlength=n + 1)
    size[0] = 0
    return size[lab] >= GROUP, [np.argwhere(lab == i) for i in np.flatnonzero(size >= GROUP)]


def graded(A: np.ndarray, pick: np.ndarray, near: np.ndarray, seed: int = 3, least: np.ndarray | float = DRY) -> np.ndarray:
    """The change (0 or less, in steps of 8) that lays a bank where the picked cliffs stand, no lower than `least`."""
    from scipy import ndimage as nd
    rng = np.random.default_rng(seed)

    def noise(k):
        v = nd.gaussian_filter(rng.normal(size=A.shape), k)
        return v / max(float(v.std()), 1e-9)
    wide, fine, wet = noise(3), noise(1.2), A < WATER
    d = nd.distance_transform_edt(~wet) * STEP if wet.any() else np.full(A.shape, 1e9)
    top = WATER + 24 + math.tan(math.radians(PITCH)) * (1 + .22 * wide) * np.maximum(d - STEP, 0) + 14 * fine
    top = np.where(d <= STEP, np.minimum(A, 16), top)
    w = np.clip((near - APRON) / 640, 0, 1)
    w = w * w * (3 - 2 * w) * np.clip((REACH - nd.distance_transform_edt(~pick) * STEP) / 900, 0, 1)
    B = np.where(wet | (top >= A), A, A + (top - A) * w)
    eased = np.minimum(nd.gaussian_filter(B - A, 1.2), 0) * np.clip((near - APRON) / 256, 0, 1)      # no crease at its top
    C = np.where(wet | (near < APRON), A, A + eased)
    C = np.where(d <= 256, np.minimum(C, B), C)
    C = np.where(wet, A, np.maximum(C, np.minimum(A, np.maximum(least, 16.0))))          # dry ground stays dry beside a channel that stands above the sea
    return np.round((C - A) / 8) * 8


def crests(A: np.ndarray, near: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(how far each vertex stands over both of two opposite neighbours, which of them are crests at the water's edge)."""
    from scipy import ndimage as nd
    B = np.maximum(A, WATER)
    P, (h, w), over = np.pad(B, 1, mode="edge"), B.shape, np.zeros(B.shape)
    for (a, b), (c, d) in (((0, 1), (2, 1)), ((1, 0), (1, 2)), ((0, 0), (2, 2)), ((0, 2), (2, 0))):
        over = np.maximum(over, B - np.maximum(P[a:a + h, b:b + w], P[c:c + h, d:d + w]))
    wet = nd.distance_transform_edt(A >= WATER) * STEP if (A < WATER).any() else np.full(A.shape, 1e9)
    return over, (over > CREST) & (near >= STEP) & (near < REACH) & (wet <= SHORE)


def worn(A: np.ndarray, near: np.ndarray, least: np.ndarray | float = DRY) -> np.ndarray:
    """The change (0 or less, in steps of 8) that wears the crests down with the shore about them, no lower than `least`."""
    from scipy import ndimage as nd
    C, least = A, np.minimum(A, least)                        # dry ground stays dry
    for _ in range(6):                     # where a worn shore ends beside high ground a new crest can stand: again
        bad = crests(C, near)[1]
        if not bad.any():
            break
        d = nd.distance_transform_edt(C >= WATER) * STEP
        zone = nd.binary_dilation(bad, np.ones((3, 3)), 3) & (C >= WATER) & (near >= STEP) & (d <= SHORE + 2 * STEP)
        bank = WATER + 30 + math.tan(math.radians(PITCH)) * np.maximum(d - STEP, 0)
        C = np.where(zone & (near >= APRON), np.maximum(np.minimum(C, bank), least), C)
        for _ in range(40):
            over = crests(C, near)[0]
            if not (hit := (over > CREST / 2) & zone & (C > least)).any():
                break
            C = np.where(hit, np.maximum(C - np.clip(over - CREST / 3, 8, 40), least), C)
    return np.minimum(np.floor((C - A) / 8) * 8, 0)           # down, so that a strip at CREST is no crest: under a step below `least`


def standing(places: list[str], spots: list[tuple]) -> np.ndarray:
    """The places' own outdoor pieces round the spots (a rope bridge's end, a tent, a hearth), by their triangles, in vertices:
    the ground at their feet stands as it is. Plants and rocks are not counted; they are seated again."""
    from tools.newworld.place.openpad import BANKS
    from tools.places import xform
    from tools.places.build import jsonl
    from tools.places.draft.io import catalogue_bases
    from tools.places.look.outline import model_tris
    rows = [r for p in places for r in jsonl(ROOT / "newworld" / "places" / p / "spaces" / "exterior" / "refs.jsonl")
            if r.get("pos") and not r.get("removed") and not r.get("kit") and r.get("kind") not in ("plant", "tree", "marker", "light")
            and r.get("layout") != BANKS]
    rows = [r for r in rows if any(math.dist(r["pos"][:2], s[:2]) < s[2] + 2048 for s in spots)]
    bases, pts = catalogue_bases({r["base"] for r in rows}), [np.zeros((0, 2), int)]
    for r in rows:
        b = bases.get(r["base"]) or {}
        if ROCK.search(f"{b.get('edid')} {b.get('model')}"):
            continue
        T, m = model_tris(b.get("model")), np.asarray(xform.matrix(r["pos"], r["rot"], r.get("scale") or 1))
        q = np.array([r["pos"]], float) if T is None else K.spread(T, STEP / 2)[0] @ m[:3, :3].T + m[:3, 3]
        pts.append(np.unique(np.round(q[:, :2] / STEP).astype(int), axis=0))
    return np.concatenate(pts)


def seen(q: tuple[float, float], places: list[str]) -> bool:
    """Whether a place accepts the stair at q after a look: a `draft.accepted_checks` row {check: "shore", ids: ["x,y"], why}."""
    for p in places:
        f = ROOT / "newworld" / "places" / p / "place.json"
        for r in ((json.loads(f.read_text()) if f.exists() else {}).get("draft") or {}).get("accepted_checks") or []:
            if r.get("check") == "shore" and r.get("why") and any(math.dist(q, map(float, i.split(","))) < 4 * STEP for i in r["ids"]):
                return True
    return False


def teeth(A: np.ndarray) -> np.ndarray:
    """How far, in units, the water's edge is bent inside each square (its south-west vertex): the crossing of the square's
    diagonal off the straight line between the crossings of its sides. The square is split from south-east to north-west, as the
    studio draws it."""
    B = np.where(A == WATER, 1e-3, A - WATER)
    sw, se, nw, ne = B[:-1, :-1], B[:-1, 1:], B[1:, :-1], B[1:, 1:]
    y, x = np.nonzero((se < 0) != (nw < 0))
    a, b, c, d = (Q[y, x] for Q in (sw, se, nw, ne))
    cut = lambda u, v: u / np.where(u == v, 1.0, u - v)
    below = np.where(((a < 0) != (b < 0))[:, None], np.stack([cut(a, b), 0 * a], 1), np.stack([0 * a, cut(a, c)], 1))
    above = np.where(((d < 0) != (b < 0))[:, None], np.stack([1 + 0 * d, 1 - cut(d, b)], 1), np.stack([1 - cut(d, c), 1 + 0 * d], 1))
    t = cut(b, c)
    mid, way = np.stack([1 - t, t], 1), above - below
    long = np.hypot(*way.T)
    out = np.zeros(A.shape)
    out[y, x] = np.where(long > 0.2, np.abs(way[:, 0] * (mid - below)[:, 1] - way[:, 1] * (mid - below)[:, 0])
                         / np.maximum(long, 0.2) * STEP, 0)
    return out


def stairs(A: np.ndarray, near: np.ndarray) -> list[np.ndarray]:
    """The groups of corners where the water's edge runs as a stair of square steps: a dry vertex with the water beside it both
    ways, over a lip so high that the edge clings to the wet vertices, STAIR or more of them in a run, within SEEN of a piece.
    Or as a saw: a run of squares with a tooth (`teeth`) of TOOTH or more each, SAW units of teeth in all. One with a piece or a rock on it
    (`near` counts them) is hidden."""
    from scipy import ndimage as nd

    def clings(axis: int) -> np.ndarray:
        got = np.zeros(A.shape, bool)
        for step in (1, -1):
            B = np.roll(A, step, axis)
            got |= (A > WATER) & (B < WATER) & ((A - WATER) >= CLING * (A - B))
        return got
    corner = clings(0) & clings(1) & (near >= STEP) & (near <= SEEN)
    corner[[0, -1]] = corner[:, [0, -1]] = False
    saw = (teeth(A) >= TOOTH) & (near >= STEP) & (near <= SEEN)
    runs, T = [], teeth(A)
    for mark, enough in ((corner, lambda q: len(q) >= STAIR), (saw, lambda q: T[tuple(q.T)].sum() >= SAW)):
        at, n = nd.label(nd.binary_dilation(mark, np.ones((3, 3), bool)), np.ones((3, 3), int))
        runs += [q for k in range(1, n + 1) if enough(q := np.argwhere(mark & (at == k)))]
    return sorted(runs, key=len, reverse=True)


def laid_back(A: np.ndarray, near: np.ndarray, spot: np.ndarray) -> np.ndarray:
    """The change (0 or less, in steps of 8) that lays the dry shore within `spot` back from the water at PITCH, its first
    vertices LOW over it, and never under it."""
    from scipy import ndimage as nd
    wet = A < WATER
    if not wet.any():
        return np.zeros(A.shape)
    d = nd.distance_transform_edt(~wet) * STEP
    top = np.maximum(WATER + LOW, WATER + LOW + math.tan(math.radians(PITCH)) * (d - STEP))
    top = np.where(strips(A), np.maximum(top, CREST), top)       # dry ground between two waters stays that high
    return np.where(~wet & spot & (near >= APRON) & (top < A), np.floor((top - A) / 8) * 8, 0.0)


def smoothed(A: np.ndarray, near: np.ndarray, spot: np.ndarray) -> np.ndarray:
    """The change (0 or less, in steps of 8, MOST at the most) that takes the teeth out of the water's edge within `spot`: one
    vertex beside it lowered at a time, dry or wet, only where the teeth round it shrink, and none across the water."""
    B, thin = A.copy(), strips(A)
    size = lambda y, x: float((teeth(B[max(y - 2, 0):y + 3, max(x - 2, 0):x + 3]) ** 2).sum())
    for _ in range(8):
        moved = False
        for y, x in np.argwhere((teeth(B) > 5) & spot):
            for i, j in ((y, x), (y, x + 1), (y + 1, x), (y + 1, x + 1)):
                if near[i, j] < APRON or thin[i, j]:
                    continue
                while A[i, j] - B[i, j] < MOST and not WATER <= B[i, j] < WATER + 16:
                    was = size(i, j)
                    B[i, j] -= 8
                    if size(i, j) > was - 6:
                        B[i, j] += 8
                        break
                    moved = True
        if not moved:
            break
    return B - A


def strips(A: np.ndarray) -> np.ndarray:
    """The dry vertices of strips no wider than two vertices, water on both sides."""
    dry = A >= WATER
    P, (h, w), thin = np.pad(dry, 2, constant_values=True), A.shape, np.zeros(A.shape, bool)
    at = lambda y, x: ~P[2 + y:2 + y + h, 2 + x:2 + x + w]
    for y, x in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a, b = at(y, x), at(-y, -x)
        thin |= a & b
        if not x * y:                       # two abreast; on a slant one square is already 180 units
            thin |= a & at(-2 * y, -2 * x) | b & at(2 * y, 2 * x)
    return thin & dry


def slivers(A: np.ndarray, near: np.ndarray, own: np.ndarray) -> np.ndarray:
    """The change that takes a strip of low land (`strips`) under the water beside it. Its shore follows the squares of the
    land mesh, so from beside it a player sees a dark zigzag across the water. Only where the province's `own` ground lies
    under the water, so that our changes raised the strip."""
    C = A.copy()
    for j, i in np.argwhere(strips(A) & (own < WATER) & (A <= CREST) & (near >= STEP) & (near < REACH)):
        round_ = A[max(j - 2, 0):j + 3, max(i - 2, 0):i + 3]
        C[j, i] = min(float(np.median(round_[round_ < WATER])), WATER - 26)
    return np.minimum(np.round((C - A) / 8) * 8, 0)


def worn_low(A: np.ndarray, near: np.ndarray, was: np.ndarray) -> np.ndarray:
    """The strips of ground that was dry (`was`) and that now stand a step or more under CREST and lower than they did."""
    return strips(A) & (was >= WATER) & (A <= CREST - 8) & (A < was) & (near >= STEP) & (near < REACH)


def settled(A: np.ndarray, near: np.ndarray, own: np.ndarray) -> np.ndarray:
    """The change of `shore`, done again for as long as each round leaves fewer squares in cliffs; then the crests and strips
    alone. Each choice is made from the ground as it stands, so a second run finds nothing to do."""
    def cliffs(Z):
        pick, found = groups(Z, near)
        return pick, sum(len(q) for q in found if len(q) >= LEFT)
    D = np.zeros(A.shape)
    while True:
        pick, n = cliffs(A + D)
        step = shore(A + D, near, own, pick) if n else D * 0
        if not step.any() or cliffs(A + D + step)[1] >= n:
            step = shore(A + D, near, own)
        if not step.any():
            return D
        D += step


def shore(A: np.ndarray, near: np.ndarray, own: np.ndarray, pick: np.ndarray | None = None) -> np.ndarray:
    """One round's change (0 or less, in steps of 8): the picked cliffs graded, the crests worn, our strips taken under. Where a
    strip of the province's own dry ground came out worn low, all is done again with that strip left at CREST."""
    least = np.where(strips(A) & (own >= WATER), CREST, DRY)
    while True:
        D = np.zeros(A.shape) if pick is None else graded(A, pick, near, least=least)
        for _ in range(ROUNDS):             # a strip taken under leaves the one beside it thin, or a crest: until none is left
            step = worn(A + D, near, least)
            step += slivers(A + D + step, near, own)
            if not step.any():
                break
            D += step
        low = worn_low(A + D, near, np.where(own < WATER, own, A)) & (least < CREST)
        if not low.any():
            return D
        least = np.where(low, CREST, least)


def ground(places: list[str], rocks: bool = True) -> tuple[np.ndarray, np.ndarray, int, int, dict]:
    """(heights, units to the nearest kit piece, first column, first row, cell -> its place) round the places. `rocks`: count
    the kit's loose rocks as pieces; a shore is laid back among them, and the seat check tells of one left in the air."""
    from scipy import ndimage as nd

    L = own_land()
    W = None if L else Window(places)            # stops here, before any work, where there is no land to read
    table, geo, pts = load(), {}, []
    for r in (r for p in places for r in K.rows_of(p)):
        f = K.model_file(r, table)
        if f not in geo:
            geo[f] = K.spread(K.faces(K.once(f)[1])[0].astype("f8"), 1.2)[0]
        if not rocks and "Rock" in f.name:
            continue
        q = (geo[f] @ (K.turn(*r["rot"]) * r["scale"]).T * UNITS + r["pos"])[:, :2]
        pts.append(np.unique(np.round(q / STEP).astype(int), axis=0))
    P = np.concatenate(pts)
    lo, hi = P.min(0) - 60, P.max(0) + 60
    if L:
        H, g = L.finished(), L.grid
        r0, c0 = g.cy_top * 32 + 32 - lo[1], lo[0] - g.cx0 * 32
        H = H[r0 - (hi[1] - lo[1]):r0 + 1, c0:c0 + hi[0] - lo[0] + 1]
    else:
        H = W.block(lo, hi)
    A = np.array(H, float)[::-1]
    total, held = patched(places)
    for (x, y), d in total.items():
        if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]:
            A[y - lo[1], x - lo[0]] += d
    own = np.zeros(A.shape, bool)
    own[P[:, 1] - lo[1], P[:, 0] - lo[0]] = True
    return A, nd.distance_transform_edt(~own) * STEP, int(lo[0]), int(lo[1]), {c: v[0] for c, v in held.items()}


def by_cell(D: np.ndarray, x0: int, y0: int, carried: set) -> tuple[dict, int]:
    """({cell: {(row, column): change}}, vertices left out). A vertex on an edge is written in every cell that shares it or in none,
    so no crack opens; and in none where one of them is a cell no named place carries."""
    cells, beyond = defaultdict(dict), 0
    for j, i in np.argwhere(D):
        X, Y = int(i) + x0, int(j) + y0
        on = [(cx, cy) for cx in {X // 32, (X - 1) // 32} for cy in {Y // 32, (Y - 1) // 32}]
        if not carried.issuperset(on):
            beyond += 1
            continue
        for cx, cy in on:
            cells[cx, cy][Y - cy * 32, X - cx * 32] = float(D[j, i])
    return cells, beyond


def main(argv: list[str] | None = None) -> int:
    from tools.places.build import jsonl
    ap = argparse.ArgumentParser(prog="python -m tools.places.kit_banks", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--lay", metavar="X,Y,RADIUS", action="append", help="lay the sheer shore round this spot back, and do nothing "
                    "else; may be given more than once")
    a = ap.parse_args(argv)
    places = a.places.split(",")
    A, near, x0, y0, held = ground(places, rocks=False) if a.lay else ground(places)
    found = groups(A, near)[1]
    s = slopes(A)
    for q in sorted(found, key=len, reverse=True):
        y, x = q.mean(0)
        print(f"  {len(q)} squares over {STEEP:.0f} degrees round {(x + x0) * STEP:.0f},{(y + y0) * STEP:.0f}, up to "
              f"{max(s[i, j] for i, j in q):.0f}, land to {max(A[i, j] for i, j in q):.0f}")
    print(f"{len(found)} steep groups at the kit's foot, {sum(len(q) >= LEFT for q in found)} of them cliffs ({LEFT} squares or more)")
    sharp = np.argwhere(crests(A, near)[1])
    print(f"{len(sharp)} crests at the water's edge" + "".join(f"; {(x + x0) * STEP:.0f},{(y + y0) * STEP:.0f}" for y, x in sharp[:6]))
    stair = 0
    if not a.lay:
        for q in stairs(A, near):
            y, x = q.mean(0)
            if seen(((x + x0) * STEP, (y + y0) * STEP), places):
                continue
            stair += 1
            print(f"  the water's edge runs as a stair of {len(q)} square steps round {(x + x0) * STEP:.0f},{(y + y0) * STEP:.0f}: "
                  "look at it, and lay it back (--lay) or accept it (draft.accepted_checks, check `shore`)")
    if (sea := water()) != WATER:
        raise SystemExit(f"stopped: this land's water stands at {sea:.0f} units, and the banks are drawn for {WATER:.0f}")
    own = A.copy()                          # the province's ground, with no row of ours on it
    for (x, y), d in patched(places)[0].items():
        if 0 <= y - y0 < A.shape[0] and 0 <= x - x0 < A.shape[1]:
            own[y - y0, x - x0] -= d
    laid, took = own.copy(), np.zeros(A.shape)     # the ground the kit laid, and what this tool's rows took from the ground
    for Z, only in ((laid, {"by": "kit"}), (took, {"why": WHY})):
        for (x, y), d in patched(places, **only)[0].items():
            if 0 <= y - y0 < A.shape[0] and 0 <= x - x0 < A.shape[1]:
                Z[y - y0, x - x0] += d
    # a strip is this tool's to undo where it is low now and this tool's rows alone would have made it so
    mine = worn_low(A, near, np.where(own < WATER, own, A - took)) & (laid + took <= CREST - 8)
    thin, low = np.argwhere(slivers(A, near, own)), np.argwhere(mine)
    if len(low):
        at = [divmod(int(i) + o, 32) for y, x in low for i, o in ((y, y0), (x, x0))]
        print(f"{len(low)} vertices of the province's own dry strips that this tool's rows wore low. Take their entries out of the rows of "
              "land.jsonl that say `the hill's cliff at the water's edge`, in each cell that holds them, and run again: "
              + "; ".join(f"cell {c[0]},{r[0]} vertex {r[1]},{c[1]}" for r, c in zip(at[::2], at[1::2])))
    if a.lay:
        from scipy import ndimage as nd
        spots = [tuple(map(float, x.split(","))) for x in a.lay]
        j, i = np.mgrid[0:A.shape[0], 0:A.shape[1]]
        spot = np.any([np.hypot((i + x0) * STEP - X, (j + y0) * STEP - Y) <= reach for X, Y, reach in spots], axis=0)
        ours = np.ones(A.shape, bool)
        for x, y in standing(places, spots) - (x0, y0):
            if 0 <= y < A.shape[0] and 0 <= x < A.shape[1]:
                ours[y, x] = False
        clear = near if ours.all() else np.minimum(near, nd.distance_transform_edt(ours) * STEP)
        D = laid_back(A, clear, spot)
        D += smoothed(A + D, clear, spot)
        if not a.write or not D.any():
            print(f"{int((D < 0).sum())} vertices to lay back, by up to {-D.min():.0f}")
            return 0
    elif not a.write or not (found or len(sharp) or len(thin)):
        return int(stair > 0 or bool(len(sharp)) or bool(len(thin)) or bool(len(low)) or any(len(q) >= LEFT for q in found))
    else:
        D = settled(A, near, own)
    after = groups(A + D, near)[1]
    print(f"{int((D < 0).sum())} vertices lowered, by up to {-D.min():.0f}; {len(after)} steep groups left, the largest "
          f"{max(map(len, after), default=0)} squares, and {int((left := crests(A + D, near)[1]).sum())} crests")
    carried = set(held) | {(int(r["pos"][0] // 4096), int(r["pos"][1] // 4096)) for p in places for r in K.rows_of(p)}
    cells, beyond = by_cell(D, x0, y0, carried)
    if beyond:
        print(f"{beyond} vertices left as they are: they lie on a cell none of these places stands in, which a bank alone never takes in")
    rows = {p: [{"cell": list(c), "verts": [[r, k, d] for (r, k), d in sorted(v.items())], "by": "agent", "why": WHY}
                for c, v in sorted(cells.items()) if held.get(c, places[0]) == p] for p in places}
    files = {p: ROOT / "newworld" / "places" / p / "land.jsonl" for p in places}
    for p, mine in rows.items():            # every place judged before any is written
        refuse_crossings(jsonl(files[p]), mine, lambda x, y: own[y - y0, x - x0] if 0 <= y - y0 < own.shape[0]
                         and 0 <= x - x0 < own.shape[1] else None, WATER)
    for p, mine in rows.items():
        if mine:
            text = files[p].read_text().rstrip("\n") + "\n" if files[p].exists() else ""
            files[p].write_text(text + "".join(json.dumps(r) + "\n" for r in mine))
            print(f"{p}: {len(mine)} cells")
    other = sorted({p for c in cells if (p := held.get(c, places[0])) not in places})
    if other:
        print(f"not written: ground that {', '.join(other)} writes; name it in the run")
    return int(stair > 0 or left.any() or len(low) > 0 or any(len(q) >= LEFT for q in after))


if __name__ == "__main__":
    raise SystemExit(main())
