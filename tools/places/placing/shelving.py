"""The shelves and counters built into a room: a wall of pigeonholes, a dresser's boards, the long top a shop sells over. The
shell comes as one mesh with no name for any of it, so they are found from its drawn triangles. A shelf is a level patch with
a back close behind it, a roof close over it, and before it the open room at a hand's height, where somebody can stand; a
counter is one at a hand's height with nothing over it, broad enough to lay goods on, that nobody walks on."""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree

STEP = 0.03                 # m: the cells the shell's level faces are read in
LOW, HIGH = 0.3, 2.15       # m over the floor: where a hand puts a ware and an eye sees it
HEAD = 0.13, 0.75           # clear height over a shelf: less takes nothing, more is a sill or a counter
TOP = 0.7, 1.25             # m over the floor: a counter's top
BROAD = 0.33, 0.35          # m the narrow way, m2: less is a sill, a kerb or a stair's tread
SMALL = 0.012               # m2: less is a moulding
DEEP = 0.6                  # m: how far in the back of a shelf may be
RACK = 0.8              # m: the same behind a stall, whose open rack stands off the wall
OPEN = 0.9                  # m of clear air before it
STAIR = 0.7                 # m: a body on a stair, and the arm's length of rail beside it
REACH = 1.0                 # m from its front to where a person stands


def by_a_stair(at, ways) -> bool:
    """Whether a level patch is a stair's own: beside the line somebody climbs, between the tread and his head."""
    for line in ways:
        for a, b in zip(line, line[1:]):
            a, b = np.asarray(a[:3], float), np.asarray(b[:3], float)
            d = b[:2] - a[:2]
            t = float(np.clip((np.asarray(at[:2]) - a[:2]) @ d / max(d @ d, 1e-9), 0, 1))
            if np.linalg.norm(a[:2] + t * d - at[:2]) < STAIR and -0.35 < at[2] - (a[2] + t * (b[2] - a[2])) < 1.9:
                return True
    return False


OPEN_SHELF = (1.2, 2.15)       # m over its floor: a board with the open roof over it is a shelf here; lower it is a ledge or a rail, higher a lintel


LEDGE = 0.2          # m as read in cells, up to two of them over: a pier's or a wall's own ledge, a string course, a frame's edge (Skyrim's shallowest shelf board is 0.26 deep)
BORNE = 0.02         # m: how far under a drawn top its solid may be and still bear what lies there


def boards(tris: np.ndarray, cast, floors: list, ways=(), steps: float = 0.0, solid=None) -> list:
    """[{at, t, f, wide, deep, head}]: each built shelf, `f` to its front. `floors`: [(z, the points a person stands at)];
    `ways`: the lines of the stairs, whose treads and strings are no shelves. `steps`: on a stall, whose wares stand on steps in
    the open and whose roof timbers are no shelves, how high the uppermost is at most. `solid`: the room's solid cast like
    `cast`; a shelf is only as deep as what is solid under its drawn top, or what lies on its edge falls in the game."""
    from . import fast
    from .geom import normals
    if not floors:
        return []
    n = normals(tris)
    up = np.asarray(tris)[n[:, 2] > 0.95]
    zs = up[:, :, 2].mean(1)
    up = up[np.any([(zs > z + LOW) & (zs < z + HIGH) for z, _p in floors], axis=0)]
    if not len(up):
        return []
    pts = fast.points(up, STEP / 2)
    lo = pts.min(0) - STEP
    own = _hang_together(pts, lo)
    order = np.argsort(own, kind="stable")
    out = []
    for q in np.split(order, np.flatnonzero(np.diff(own[order])) + 1):
        high = pts[q, 2]
        z = float(np.median(high))
        flat = np.abs(high - z) < 0.035          # a counter with a grille's foot on it is still one counter
        cells = fast.cells(np.concatenate([fast.cells(np.floor((pts[q[c:c + PART][flat[c:c + PART]], :2] - lo[:2]) / STEP).astype(int)) for c in range(0, len(q), PART)]))
        if solid is not None and len(cells):
            at = np.column_stack((lo[:2] + (cells + 0.5) * STEP, np.full(len(cells), z + 0.1)))
            cells = cells[np.abs(solid(at, [0.0, 0.0, -1.0], 1.0) - 0.1) < BORNE]
        if len(cells) * STEP * STEP < SMALL or flat.mean() < 0.6:
            continue
        xy = lo[:2] + (cells + 0.5) * STEP
        above = cast(np.column_stack((xy, np.full(len(xy), z + 0.02))), [0.0, 0.0, 1.0], 3.0)
        head = float(np.median(above)) + 0.02
        if HEAD[1] < head:
            if len(cells) * STEP * STEP >= BROAD[1] and (got := _counter(xy, z, cast, floors, len(cells))):
                out.append(got)
                continue
            if not any((LOW if steps else OPEN_SHELF[0]) < z - fz < (steps or OPEN_SHELF[1]) for fz, _p in floors):
                continue
            head = HEAD[1]                 # the top shelf of a wall, open to the roof
        if head < HEAD[0]:
            continue
        v = np.linalg.svd(xy - xy.mean(0), full_matrices=False)[2][0] if len(xy) > 3 else np.array([1.0, 0.0])
        best = None
        for a in (np.arctan2(v[1], v[0]) + np.arange(4) * np.pi / 2 if np.ptp((xy - xy.mean(0)) @ v) > 0.4 else np.arange(4) * np.pi / 2):
            f = np.array([np.cos(a), np.sin(a)])
            u, w = (xy - xy.mean(0)) @ [f[1], -f[0]], (xy - xy.mean(0)) @ f
            mid = xy.mean(0) + np.array([f[1], -f[0]]) * (u.min() + u.max()) / 2 + f * (w.min() + w.max()) / 2
            eye = [*mid, z + min(head / 2, 0.15)]
            back, front = cast([eye], [*-f, 0.0], 3.0)[0], cast([eye], [*f, 0.0], 3.0)[0]
            if back > (RACK if steps else DEEP) or front < OPEN:
                continue
            if best is None or front - back > best[0]:
                best = (front - back, mid, f, float(np.ptp(u)) + STEP, float(np.ptp(w)) + STEP)
        if best is None:
            continue
        _s, mid, f, wide, deep = best
        step = mid + f * (deep / 2 + 0.35)
        if not any(LOW < z - fz < HIGH and len(fp) and np.linalg.norm(fp - step, axis=1).min() < REACH for fz, fp in floors):
            continue
        if deep < LEDGE:
            continue
        if len(cells) * STEP * STEP < 0.5 * wide * deep:        # an edge that runs round something, no board
            continue
        out.append(dict(at=[*map(float, mid), z], t=[float(f[1]), float(-f[0])], f=[float(f[0]), float(f[1])], wide=wide, deep=deep, head=head, counter=False))
    return [q for q in out if not by_a_stair(q["at"], ways) and (not steps or any(q["at"][2] - fz < steps for fz, _p in floors))]


PART = 1 << 20              # the points read at once: a palace's shell has forty million


def _hang_together(pts: np.ndarray, lo) -> np.ndarray:
    """Which patch each point is of, the patches numbered as ndimage.label numbers them in a grid of STEP cells joined at faces, edges
    and corners. Of the cells that are taken alone: a palace's whole box is half a thousand million of them, two gigabytes to label."""
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    n = [int(np.floor((pts[:, k].max() - lo[k]) / STEP)) + 3 for k in range(3)]      # a cell over at each end: no neighbour's number wraps

    def cell_of(p):
        key = np.zeros(len(p), np.int64)
        for k in range(3):
            key = key * n[k] + np.floor((p[:, k] - lo[k]) / STEP).astype(np.int64) + 1
        return key
    taken = np.unique(np.concatenate([np.unique(cell_of(pts[c:c + PART])) for c in range(0, len(pts), PART)]))
    a, b = [], []
    for step in [x * n[1] * n[2] + y * n[2] + z for x in (0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) > (0, 0, 0)]:
        at = np.searchsorted(taken, taken + step)
        met = np.flatnonzero(taken[np.minimum(at, len(taken) - 1)] == taken + step)
        a.append(met.astype(np.int32))
        b.append(at[met].astype(np.int32))
    a, b = np.concatenate(a), np.concatenate(b)
    _k, part = connected_components(sparse.coo_matrix((np.ones(len(a), bool), (a, b)), shape=(len(taken),) * 2), directed=False)
    _u, first, back = np.unique(part, return_index=True, return_inverse=True)
    rank = np.empty(len(first), np.int32)
    rank[np.argsort(first)] = np.arange(1, len(first) + 1)        # by the first of its cells, the grid read in its order
    own, rank = np.empty(len(pts), np.int32), rank[back]
    for c in range(0, len(pts), PART):
        own[c:c + PART] = rank[np.searchsorted(taken, cell_of(pts[c:c + PART]))]
    return own


def _counter(xy: np.ndarray, z: float, cast, floors: list, n: int) -> dict | None:
    if any(abs(z - fz) < 0.12 and len(fp) and cKDTree(fp).query(xy[::7])[0].min() < 0.1 for fz, fp in floors):
        return None                                     # a landing or a dais: people walk there
    c = xy.mean(0)
    v = np.linalg.svd(xy - c, full_matrices=False)[2][0]
    f = np.array([-v[1], v[0]])
    u, w = (xy - c) @ v, (xy - c) @ f
    wide, deep = float(np.ptp(u)) + STEP, float(np.ptp(w)) + STEP
    if deep < BROAD[0] or n * STEP * STEP < 0.7 * wide * deep:
        return None
    mid = c + v * (u.min() + u.max()) / 2 + f * (w.min() + w.max()) / 2
    sides = [d for d in (f, -f) if any(TOP[0] < z - fz < TOP[1] and len(fp) and np.linalg.norm(fp - (mid + d * (deep / 2 + 0.35)), axis=1).min() < 0.45 for fz, fp in floors)
             and cast([[*(mid + d * deep / 2), z + 0.15]], [*d, 0.0], 3.0)[0] > 0.5]
    if not sides:
        return None
    f = sides[0]
    return dict(at=[*map(float, mid), z], t=[float(f[1]), float(-f[0])], f=[float(f[0]), float(f[1])], wide=wide, deep=deep, head=1.0, counter=True)


GRID = 0.02                 # m: the cells a board's free room is read in
SHIFT = 0.45                # m: how far a thing is moved along a board to where it has room


def fftconvolve(a: np.ndarray, b: np.ndarray, mode: str = "valid") -> np.ndarray:
    """scipy.signal's own where the second grid lies whole in the first ("valid", the one we use), by the same steps: that package takes over a processor second to load, and this is all we ask of it."""
    from scipy import fft
    if mode != "valid" or any(np.less(a.shape, b.shape)):
        raise ValueError("the second grid lies whole in the first")
    ways = [k for k in range(a.ndim) if a.shape[k] != 1 and b.shape[k] != 1]
    if not ways:
        whole = a * b
    else:
        full = [a.shape[k] + b.shape[k] - 1 if k in ways else max(a.shape[k], b.shape[k]) for k in range(a.ndim)]
        fast = [fft.next_fast_len(full[k], True) for k in ways]
        whole = fft.irfftn(fft.rfftn(a, fast, axes=ways) * fft.rfftn(b, fast, axes=ways), fast, axes=ways)[tuple(slice(n) for n in full)]
    left = [a.shape[k] - b.shape[k] + 1 if k in ways else whole.shape[k] for k in range(a.ndim)]
    return whole[tuple(slice((m - n) // 2, (m - n) // 2 + n) for m, n in zip(whole.shape, left))].copy()


def settled(got: list, shapes: dict, at, t, f, near: np.ndarray, wide: float, deep: float) -> list:
    """What was laid out on a board as if nothing stood round it, each thing moved to the nearest spot where its own shape has room among
    the shell's real triangles (`near`: a jamb, an arch, a grille on the counter) and what lies there already; what has none is left off."""
    from scipy import ndimage

    from . import fast
    if not got:
        return got
    edge = 0.25
    n = np.ceil([(wide + 2 * edge) / GRID, (deep + 2 * edge) / GRID]).astype(int) + 1
    zero = -np.array([wide, deep]) / 2 - edge

    def cells(xy):
        ij = np.floor((xy - zero) / GRID).astype(int)
        return ij[((ij >= 0) & (ij < n)).all(1)]
    low = np.full(tuple(n), np.inf)          # how high over the board the lowest of the shell is, cell by cell
    board = np.zeros(tuple(n), bool)
    if len(near):
        q = fast.points(near, GRID * 0.8) - at
        uv, h = np.column_stack((q[:, :2] @ t, q[:, :2] @ f)), q[:, 2]
        ij = cells(uv[np.abs(h) < 0.02])
        board[ij[:, 0], ij[:, 1]] = True
        up = h > 0.02
        ok = ((np.floor((uv[up] - zero) / GRID) >= 0) & (np.floor((uv[up] - zero) / GRID) < n)).all(1)
        ij = cells(uv[up])
        np.minimum.at(low, (ij[:, 0], ij[:, 1]), h[up][ok])
    out, to = [], {}
    used = np.zeros(tuple(n), bool)
    for k, (base, pose, into) in enumerate(got):
        if into is not None:
            if into in to:
                out.append((base, pose, to[into]))
            continue
        b, best = shapes[base], None
        for turn in (0.0, 90.0):
            a = np.radians(pose[3] + turn)
            q = b.points()
            r = np.column_stack((q[:, 0] * np.cos(a) - q[:, 1] * np.sin(a), q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a)))
            m = np.floor(r / GRID).astype(int)
            off = m.min(0) - 2
            foot = np.zeros(tuple(m.max(0) - off + 3), bool)
            foot[tuple((m - off).T)] = True
            foot = ndimage.binary_fill_holes(ndimage.binary_closing(foot, np.ones((3, 3)))).astype(np.float32)
            if any(np.greater(foot.shape, n)):
                continue
            high = float(b.hi[2] - b.lo[2]) + 0.01

            def meets(where):
                return fftconvolve(where.astype(np.float32), foot[::-1, ::-1], mode="valid")
            free = (meets((low < high) | used) < 0.5) & (meets(~board) < 0.15 * foot.sum())
            if not free.any():
                continue
            at_ = np.argwhere(free)
            xy = (at_ - off) * GRID + zero
            d = np.hypot(*(xy - pose[:2]).T)
            i = int(np.argmin(d))
            if d[i] < SHIFT:
                best = (at_[i], xy[i], foot, turn)
                break
        if best is None:
            continue
        c, xy, foot, turn = best
        used[c[0]:c[0] + foot.shape[0], c[1]:c[1] + foot.shape[1]] |= foot > 0
        to[k] = len(out)
        out.append((base, (float(xy[0]), float(xy[1]), pose[2], pose[3] + turn), None))
    return out


def ware(name: str) -> str:
    """The kind of thing a piece is, from the first two words of its name (SoulGemLesserFilled: a soul gem)."""
    import re
    return "".join(re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", name)[:2]).lower() or name


def in_a_window(b: dict, panes: np.ndarray) -> bool:
    """Whether a level patch is the sill of a window: glass over it, within a wall's depth of it."""
    if not len(panes):
        return False
    c = panes.mean(1) - b["at"]
    return bool(((np.abs(c[:, :2] @ b["t"]) < b["wide"] / 2 + 0.1) & (np.abs(c[:, :2] @ b["f"]) < 0.7) & (c[:, 2] > 0) & (c[:, 2] < 1.5)).any())


def filled(tops: list, cast, kind: str, shapes: dict, roles: dict, much: dict, taken: list, tag: str, tris=None, solid=None) -> list:
    """Things for every built shelf and counter (`tops`: boards) that the builder's own rows have put nothing on (`taken`: where
    they stand): `roles` {"boards", "counter", "vessels"} the pieces each takes. [(base, [x, y, z, turn], the way it may slide,
    which of the list it lies in)]."""
    from . import lay
    out, held = [], {}
    for k, b in enumerate(tops):
        t, f, at = np.asarray(b["t"]), np.asarray(b["f"]), np.asarray(b["at"])
        d = np.asarray([q[:2] for q in taken if abs(q[2] - at[2]) < 0.25] or np.zeros((0, 2))) - at[:2]
        if len(d) and ((np.abs(d @ t) < b["wide"] / 2) & (np.abs(d @ f) < b["deep"] / 2)).any():
            continue
        g = lay.Ground.built(cast, b["at"], t, f, (b["wide"] / 2, b["wide"] / 2, b["deep"] / 2, b["deep"] / 2), b["head"], solid)
        seed, first = [tag, "built", k], len(out)
        if b["counter"]:
            g.whole()
            items = [(q, shapes[q]) for q in roles["counter"]]
            got = lay.show(g, items, [(q, shapes[q]) for q in roles["vessels"]], seed, much["metre"]) if kind == "for sale" else [
                (*q, None) for q in lay.strew(g, items, seed, max(3, round(b["wide"] * b["deep"] * much["table"])), much["cover"], most=much["most"])]
        else:
            fits = [(q, shapes[q]) for q in roles["boards"] if (s := np.sort((shapes[q].hi - shapes[q].lo)[:2]))[0] < b["deep"] - 0.02 and s[1] < max(b["wide"], b["deep"]) - 0.02
                    and (shapes[q].hi - shapes[q].lo)[2] < b["head"] - 0.03]
            if b["wide"] < 0.45:        # a pigeonhole: one kind to a hole, and here and there an empty one
                kin: dict = {}              # six sizes of soul gem are one ware among the shop's others, not six
                for q in fits:
                    kin.setdefault(ware(shapes[q[0]].name), []).append(q)
                one = sorted(kin[min(kin, key=lambda k: (held.get(k, 0), lay.number(*seed, k)))], key=lambda q: lay.number(*seed, q[0]))[:1] if kin else []
                bare = lay.number(*seed, "bare") > much["fill"] + 0.05
                if one and not bare:
                    k_ = ware(shapes[one[0][0]].name)
                    held[k_] = held.get(k_, 0) + 1
                got = [] if bare else [(*q, None) for q in lay.strew(g, one, seed, 1 + int(lay.number(*seed, "n") * 2.5), 0.8)]
            else:
                got = [(*q, None) for q in lay.row(g, fits, seed, fill=max(much["fill"], 0.6), untidy=0.5, most=much["most"])]
        if tris is not None:
            c = np.concatenate((tris[:, :, :2].min(1) - at[:2], tris[:, :, :2].max(1) - at[:2]), 1)
            r = np.hypot(b["wide"], b["deep"]) / 2 + 0.3
            k_ = (c[:, 0] < r) & (c[:, 1] < r) & (c[:, 2] > -r) & (c[:, 3] > -r) & (tris[:, :, 2].max(1) > at[2] - 0.03) & (tris[:, :, 2].min(1) < at[2] + 1.0)
            got = settled(got, shapes, at, t, f, tris[k_], b["wide"], b["deep"])
        a = np.arctan2(t[1], t[0])
        for base, (x, y, zz, yaw), into in got:
            if into is None:
                xy = at[:2] + t * x + f * y
                out.append((base, [float(xy[0]), float(xy[1]), float(zz), float(np.degrees(a)) + yaw], [float(t[0]), float(t[1])], None))
            else:                       # said from the bowl it lies in
                ox, oy, oz, turn = got[into][1]
                c, s, dx, dy = np.cos(np.radians(turn)), np.sin(np.radians(turn)), x - ox, y - oy
                out.append((base, [float(dx * c + dy * s), float(dy * c - dx * s), float(zz - oz), yaw - turn], None, first + into))
    return out
