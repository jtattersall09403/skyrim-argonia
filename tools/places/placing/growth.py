"""What grows in an outdoor space: climbers on its blank walls and plants in the joints at the walls' feet.

Skyrim's city streets are dressed first by what grows in them (newworld/sources/life/skyrim_streets.json: seven to nine
tenths of the dressing in a walker's view), so a street of ours grows its own marsh flora before it is given goods.

The room is found first, from the real triangles. Rays read each wall from a metre out: where it lies flat and nothing
stands before it, a climber's own leaves are laid over it as a mask, and it grows only where the whole of that mask is
blank wall: never over a door, a window, a lamp or a post. A plant at a wall's foot takes ground a thing may stand on
that nothing stands on, off every door's arrival and the cartway.

The survey cuts one wall in faces of a metre or two, so a wall is read past both ends of its face, as far as the next wall
that comes out of it: a climber asks the wall for its room, never the face.

A space's row in outdoors.json (or its `defaults`) says how much, and why its joints are planted (kit_plants.py: a plant
stands in paving only where the space's record says so):

    "growth": {"climb": 0.3, "foot": 0.5, "trees": 1.5, "why": "nobody weeds the wall's foot in a marsh city"}

`climb` is the share of its blank wall's length under climbers, `foot` the share of the walls' feet planted, `trees`
how many to a hundred square metres of open ground. `bank`, for ground with no wall to grow against (a shore, a clearing), is
how many groups of the `foot` plants grow to a hundred square metres of its open earth, round its edge. A tree stands where a person can pass on every side of its trunk and
where its crown has air on every side. The pieces are the palette's own (palettes_outdoors.json, `growth`): `climbers`,
`foot` and `trees` [base, least scale, most].
"""
from __future__ import annotations

import hashlib
import math
import re

import numpy as np

from .geom import Rays, in_parts

STEP = 0.15        # m between the rays that read a wall
OUT = 1.0          # m: they start this far before it, so what stands against it is met first
FLAT = 0.08        # m a wall may wander and still be one flat face, whose ledges are read
LIE = 0.12         # m a wall may wander under a climber's leaves: they are deeper than a moulding or a course of brick
BEVEL = 0.15       # of the wall under them that may be turned: the edges of those mouldings
MORE = 1.8         # m past each end of a surveyed face that its wall is read: the survey cuts one wall in short faces
PLINTH = (1.4, 0.4)        # m: a wall's plinth, up to so high and so far out; what grows behind it shows over its ledge
BLANK = 0.96       # of a climber's mask that must lie on blank wall
DOOR = 1.6         # m either side of a door's middle that stays bare, twice it before a tree: leaves hang wider than their foot, and who steps out sees the way on
PASS = 1.3         # m of walked ground on every side of a trunk: two people pass it, on whichever side they come
BESIDE = 3.0       # m past a space's own ground whose walls are its street's: between two spaces they are nobody's else
HEAD, LIMB = 2.1, 0.8      # m: below a head's height nothing of a tree but its trunk, so far out from its middle
RING = "ArgoniaOwn.esp:0F2145"        # a kerbed bed of earth 2 m across, the kit's own (ARGThoTreeRing): its kerb is a low step
PARAPET = 0.95     # m up to which a low wall must stand to be a street's side, and no kerb or bench
UP = 5.5           # m of a wall that are read


def number(*words) -> float:
    return int(hashlib.sha1("/".join(map(str, words)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def drift(seed: str, u: float, period: float = 5.0) -> float:
    """A slow 0 to 1 along a wall: growth comes in runs with bare lengths between, never evenly."""
    k = math.floor(u / period)
    t = u / period - k
    t = t * t * (3 - 2 * t)
    return number(seed, k) * (1 - t) + number(seed, k + 1) * t


def mask_of(tri: np.ndarray, step: float = STEP) -> tuple[np.ndarray, float]:
    """A climber's leaves as the cells of the wall they cover ((along, up), from its origin), and how far its back is
    behind that origin. It is modelled with its back to +y."""
    p = np.concatenate([q.reshape(-1, 3) for _, q in in_parts(np.asarray(tri, "f"), step=step / 2)])
    return np.unique(np.round(p[:, [0, 2]] / step).astype(int), axis=0), float(np.percentile(p[:, 1], 97))


def climber(base: str, tri: np.ndarray) -> tuple:
    """What a wall is asked for a climber: (base, the mask of its leaves, how far its back is behind its origin, how long it
    hangs, how high its top is). Read once a space, whatever the number of its walls."""
    mask, back = mask_of(tri)
    return base, mask, back, float(np.ptp(mask[:, 1])) * STEP, float(np.asarray(tri, float).reshape(-1, 3)[:, 2].max())


class Wall:
    """One face read from before it: how deep each cell of it lies, with everything that stands against it."""

    def __init__(self, face, rays: Rays, floor):
        self.f, self.n, self.rays = face, np.array([*face.into[:2], 0.0]), rays
        self.t = np.array([*face.tan, 0.0])
        self.us = np.arange(STEP / 2, face.length, STEP)
        self.zs, self.more = np.arange(STEP / 2, UP, STEP), round(MORE / STEP)
        self.a = np.array([*face.a[:2], 0.0])
        self.foot = np.array([floor(self.a + self.t * u + self.n * 0.25, face.floor) for u in self.us])
        past = STEP / 2 + STEP * np.arange(-self.more, len(self.us) + self.more)
        U, Z = np.meshgrid(past, self.zs, indexing="ij")
        o = self.a + self.t * U[..., None] + self.n * OUT + np.array([0.0, 0.0, 1.0]) * (face.floor + Z)[..., None]
        t, _p, nn = rays.cast(o.reshape(-1, 3), -self.n, OUT + 0.6)
        self.d = (OUT - t).reshape(U.shape)          # how far the surface stands before the face's own line
        self.d[~np.isfinite(self.d)] = -9.0
        face = np.median(self.d[:, self.zs > PLINTH[0]], axis=1)[:, None]
        out = (self.d >= face + FLAT) & (self.d < face + PLINTH[1]) & (self.zs < PLINTH[0])
        self.ledge = np.logical_and.accumulate(out, axis=1)          # forward of the wall all the way from the ground
        self.square = (nn @ self.n).reshape(U.shape) > 0.9
        for end, way in ((self.more, -1), (self.more + len(self.us) - 1, 1)):          # a wall that comes out of this one ends it
            o = self.a + self.t * past[end] + self.n * 0.3 + np.array([0.0, 0.0, 1.0]) * (self.f.floor + self.zs)[:, None]
            clear = rays.cast(o, self.t * way, MORE + STEP)[0]
            self.d[((past - past[end]) * way)[:, None] > clear[None] - STEP] = -9.0
        self.all = self.d, self.square, self.ledge          # with what lies past the face's ends
        self.d, self.square, self.ledge = (v[self.more:self.more + len(self.us)] for v in self.all)

    def stands(self) -> bool:
        """Whether a wall rises here: what the survey reads at the foot may be its plinth, or only a kerb or a bench."""
        up = (self.zs > PLINTH[0]) & (self.zs < PLINTH[0] + 1.0)
        return bool((self.d[:, up] > -0.6).mean() > 0.5)

    def parapet(self) -> bool:
        """Whether what stops a person stands here, if no wall does: a bridge's or a stair's side, planted at its foot and never climbed over."""
        up = (self.zs > 0.6) & (self.zs < PARAPET)
        return bool((self.d[:, up] > -0.3).mean() > 0.5)

    def ledges(self, u: float, least: float = 1.6) -> list:
        """The heights something could hang from here: under what stands out of the wall or roofs it, and the wall's own top."""
        i = min(int(u / STEP), len(self.us) - 1)
        d = np.median(self.d[max(0, i - 2):i + 3], axis=0)          # wider than a lamp or its bracket: nothing hangs from those
        face = float(np.median(d[(self.zs > PLINTH[0]) & (self.zs < 2.6)]))
        flat = np.abs(d - face) < FLAT
        return [float(self.f.floor + self.zs[k] + STEP / 2) for k in range(5, len(d) - 1)
                if flat[k - 4:k + 1].all() and not flat[k + 1] and self.zs[k] >= least]

    def under(self, u: float, d: float, top: float) -> float:
        """The ledge's own height: what is really met going up the wall just before it, the grid only being near it."""
        o = self.a + self.t * u + self.n * (d + 0.04) + np.array([0.0, 0.0, top - 0.3])
        t = float(self.rays.cast(o[None], (0.0, 0.0, 1.0), 0.6)[0][0])
        return top - 0.3 + t if np.isfinite(t) else top

    def room_for(self, mask: np.ndarray, u: float, z: float, scale: float):
        """How far out the wall lies under a climber set here, or None when any of it is not blank wall."""
        D, S, L = self.all
        i = np.floor((u + mask[:, 0] * STEP * scale) / STEP).astype(int) + self.more
        k = np.floor((z - self.f.floor + mask[:, 1] * STEP * scale) / STEP).astype(int)
        low = k < 0
        i, k = i[~low], k[~low]
        if not len(i) or i.min() < 0 or i.max() >= len(D) or k.max() >= len(self.zs):
            return None
        d, sq, ledge = D[i, k], S[i, k], L[i, k]
        if ledge.mean() > 0.5:
            return None
        d, sq = d[~ledge], sq[~ledge]
        mid = float(np.median(d))
        if (np.abs(d - mid) < LIE).mean() < BLANK or (~sq).mean() > BEVEL or (d > mid + LIE).mean() > 0.01:
            return None
        return mid


def pieces_of(name: str) -> dict:
    """A palette's growth: that of the palettes it takes from, with what it says of its own in its place."""
    from .compose import palettes
    table = palettes()
    p = table[name]
    return {**next((g for q in p.get("takes") or [] if (g := pieces_of(q))), {}), **(p.get("growth") or {})}


def sizes() -> dict:
    from tools.places.kit_plants import KINDS
    return {k["base"]: k for ks in KINDS.values() for k in ks}


def grow(sp, placed: dict, lay: dict, shapes=None) -> list[dict]:
    """[{id, base, at (m), yaw (degrees counter-clockwise), scale, plant, why}]: what grows here, in the space's own metres.
    `placed`: what this run has stood in it already. `shapes`: base -> its triangles in metres, from its own origin."""
    import shapely as sh

    from .outdoors import BED, KEPT, PAVEMENT, SPOT
    ask = lay.get("growth")
    if not ask:
        return []
    if (ask.get("foot") or ask.get("trees") or ask.get("bank")) and not ask.get("why"):
        raise SystemExit(f"layout: '{lay.get('space')}' plants in its paving and its `growth` has no `why`")
    kinds, seed, g = pieces_of(lay["palette"]), str((lay.get("household") or {}).get("seed") or lay.get("space")), sp.ground
    shapes = shapes or raw_shape
    stand = [np.asarray(p.render, "f") for p in sp.scene.pieces] + [np.asarray(p.tris(), "f") for p in placed.values()]
    rays = Rays(np.concatenate([np.asarray(sp.scene.fabric, "f"), *stand]))
    under = Rays(np.asarray(sp.scene.fabric, "f"))
    taken, none = _taken(stand, g), rootless(sp.scene, under)
    for p in getattr(sp.scene, "spots", ()):        # where a person stands or passes nothing grows
        at = g.lo + (np.indices(taken.shape).transpose(1, 2, 0) + 0.5) * g.cell
        taken |= np.linalg.norm(at - p[:2], axis=2) < SPOT
    doors = np.array([p[:2] for p in sp.scene.features.get("door", [])] + [p[:2] for _r, p in getattr(sp.scene, "homes", [])]
                     + [d["at"][:2] for d in getattr(sp.scene, "exits", None) or []], float).reshape(-1, 2)      # a builder's own space knows its doors by the placed leaves alone
    taken |= _drowned(g, getattr(sp.scene, "water_z", -math.inf))
    taken |= _on_a_way(g, getattr(sp.scene, "approaches", ()))

    def floor(p, z):
        t = under.cast(np.array([[p[0], p[1], z + 0.8]]), (0.0, 0.0, -1.0), 2.0)[0][0]
        return z + 0.8 - float(t) if np.isfinite(t) else float(z)

    climbers = [climber(b, shapes(b)) for b in kinds.get("climbers") or []] if ask.get("climb") else []
    area, out, grown = sp.scene.area.buffer(BESIDE), [], []
    kind = np.where((g.kind == KEPT) & (g.name == 0) & ~g.cart, g.beyond, g.kind)      # past the edge, by what lies there
    arch = [n for n, w in enumerate(g.names) if w.startswith("arch of ")]
    kind = np.where((kind == KEPT) & np.isin(g.name, arch), PAVEMENT, kind)          # an arcade is kept for walkers, who pass a fern at a pier's foot
    lie = np.argwhere(kind != g.kind)
    far = lie[~sh.contains_xy(area, *(g.lo + (lie + 0.5) * g.cell).T)]
    kind[far[:, 0], far[:, 1]] = KEPT
    for f in sorted(sp.survey.faces, key=lambda q: q.id):
        mid = np.array(f.mid[:2]) + np.array(f.into[:2]) * 0.6
        if f.length < 0.3 or f.height < 0.45 or not sh.contains_xy(area, *mid):
            continue
        w = Wall(f, rays, floor)
        near = np.full(len(w.us), np.inf)
        if len(doors):
            line = (w.a + w.t * w.us[:, None])[:, :2]
            near = np.linalg.norm(line[:, None] - doors, axis=2).min(1)
        wall = w.stands()
        if not wall and not w.parapet():
            continue
        out += [] if not wall else _climb(w, near, ask.get("climb", 0.0), climbers, f"{seed}/{f.id}", grown)
        out += _foot(w, near, ask.get("foot", 0.0), kinds.get("foot") or [], f"{seed}/{f.id}", g, kind, taken, (BED, PAVEMENT), ask.get("why"), none)
    trees = _trees(ask.get("trees", 0.0), kinds.get("trees") or [], seed, sp, kind, taken, doors, rays,
                   (BED,) if lay.get("country") else (BED, PAVEMENT), shapes, ask.get("why"), none)          # no tree in a road's own stones
    trees += [bed_of(p) for p in trees if p.get("paving") is not None]
    if getattr(sp.scene, "verge", None) is not None:
        out += _verge(ask.get("trees", 0.0), ask.get("bank", 0.0), kinds, seed, sp.scene, rays, shapes, under)
    return trees + out + _bank(ask.get("bank", 0.0), kinds.get("foot") or [], seed, g, kind == BED, taken, doors,
                               sh.contains_xy(sp.scene.area, *(g.lo + (np.indices(kind.shape).transpose(1, 2, 0) + 0.5) * g.cell).transpose(2, 0, 1)))


def _bank(each: float, rows: list, seed: str, g, earth, taken, doors, inside) -> list:
    """Groups of plants on open earth, thickest in the middle, with bare ground between them: at the space's edge and a little past it,
    where a walker looks out over them and does not cross. `earth`, `inside`: the cells of open earth, and of the space itself."""
    from scipy import ndimage
    if each <= 0 or not rows or not (earth & ~taken).any():
        return []
    size, out, stood = sizes(), [], []
    deep = ndimage.distance_transform_edt(np.pad(inside, 1))[1:-1, 1:-1] * g.cell
    free = ndimage.distance_transform_edt(np.pad(earth & ~taken, 1))[1:-1, 1:-1] * g.cell
    want = max(1, round(each * (earth & inside).sum() * g.cell ** 2 / 100))
    for i, j in sorted(np.argwhere((free >= 0.4) & (deep <= 2.5)).tolist(), key=lambda q: deep[q[0], q[1]] / 2.5 + 1.5 * number(seed, "bank", *q)):
        if len(stood) >= want:
            break
        mid = g.lo + (np.array([i, j]) + 0.5) * g.cell
        if any(np.linalg.norm(mid - q) < 2.6 for q in stood) or len(doors) and np.linalg.norm(doors - mid, axis=1).min() < 2 * DOOR:
            continue
        stood.append(mid)
        for n in range(4 + int(4 * number(seed, "many", i, j))):
            far, a = (0.0, 0.0) if not n else (0.35 + 1.0 * number(seed, "far", i, j, n), 2 * math.pi * number(seed, "round", i, j, n))
            at = mid + far * np.array([math.cos(a), math.sin(a)])
            base, lo, hi = rows[int(number(seed, "plant", i, j, n) * len(rows)) % len(rows)]
            scale = hi - (hi - lo) * min(1.0, far / 1.35) * (0.5 + 0.5 * number(seed, "size", i, j, n))      # the tallest in the middle
            r = size[base]["across"] * scale / 2
            ij = np.floor((at - g.lo) / g.cell).astype(int)
            if not ((ij >= 0) & (ij < g.kind.shape)).all() or not earth[tuple(ij)] or not _clear(taken, ij, 0.6 * r / g.cell):
                continue
            tid = f"bank{len(out) + 1}"
            out.append(dict(id=tid, base=base, at=[float(at[0]), float(at[1]), float(g.z[tuple(ij)]) - size[base].get("low", 0) * scale - 0.02],
                            yaw=360 * number(seed, "turn", i, j, n), scale=round(scale, 3), role="foot plant", why="grows at the edge of the trodden ground",
                            kit={"plant": tid, "in": "earth"}))
            taken |= np.linalg.norm(g.lo + (np.indices(taken.shape).transpose(1, 2, 0) + 0.5) * g.cell - at, axis=2) < 0.45 * r
    return out


def _verge(trees: float, bank: float, kinds: dict, seed: str, sc, rays, shapes, built=None) -> list:
    """What grows beside a road through open country: the land falls away from its kerb, so it is no ground the survey walks, and it is all a
    traveller sees. Trees and groups of plants stand on the land itself, never in water, on a wall of the road, or under anything built."""
    import shapely as sh
    x0, y0, x1, y1 = sc.verge.bounds
    at = np.stack(np.meshgrid(np.arange(x0, x1, 0.8), np.arange(y0, y1, 0.8), indexing="ij"), -1).reshape(-1, 2)
    at = at + 0.6 * np.array([[number(seed, "x", k) - 0.5, number(seed, "y", k) - 0.5] for k in range(len(at))]).reshape(-1, 2)
    at = at[sh.contains_xy(sc.verge, at[:, 0], at[:, 1])]
    good = []
    for x, y in at:
        if sc.deep(x, y):
            continue
        z = float(sc.land(x, y))
        if max(abs(float(sc.land(x + a, y + b)) - z) for a, b in ((.5, 0), (-.5, 0), (0, .5), (0, -.5))) < 0.5:
            good.append((x, y, z))
    if not good:
        return []
    p = np.array(good)
    down = rays.cast(p + [0, 0, 5.0], (0.0, 0.0, -1.0), 9.0)[0]
    p = p[~np.isfinite(down) | (np.abs(down - 5.0) < 0.25)]          # nothing stands or lies over it
    land = [n for n, w in enumerate(getattr(sc, "owners", ())) if w == "the land"]
    if built is not None and land and len(p):                        # nor in the paving of a street that lies on it
        _t, prim, _n = built.cast(p + [0, 0, 2.0], (0.0, 0.0, -1.0), 3.0)
        p = p[(prim < 0) | np.isin(np.asarray(sc.owner)[prim], land)]
    m2, out, stood, size = len(p) * 0.64, [], [], sizes()
    rows = kinds.get("trees") or []
    for q in sorted(p.tolist(), key=lambda q: number(seed, "tree", *q)):
        if not rows or len(stood) >= round(trees * m2 / 100):
            break
        if any(np.hypot(q[0] - s[0], q[1] - s[1]) < 3.5 for s in stood):
            continue
        n = int(number(seed, "kind", *q) * len(rows))
        for base, lo, hi in rows[n:] + rows[:n]:
            s, yaw = lo + (hi - lo) * number(seed, "tall", *q), 360 * number(seed, "lean", *q)
            while s >= lo and not (headroom(shapes(base), s) and _air(rays, q, leaves(shapes(base)) * s, yaw)):
                s -= 0.08
            if s >= lo:
                out.append(dict(id=f"verge{len(out) + 1}", base=base, at=[q[0], q[1], q[2] - 0.05 - size.get(base, {}).get("low", 0) * s], yaw=yaw,
                                scale=round(s, 3), role="tree", why="a tree beside the road", kit={"plant": f"verge{len(out) + 1}", "in": "earth"}))
                stood.append(q)
                break
    rows, mids = kinds.get("foot") or [], []
    for q in sorted(p[p[:, 2] > -1.5].tolist(), key=lambda q: number(seed, "group", *q)):        # lower than that the kerb hides them
        if not rows or len(mids) >= round(bank * m2 / 100):
            break
        if any(np.hypot(q[0] - s[0], q[1] - s[1]) < 2.2 for s in mids):
            continue
        mids.append(q)
        for w in p[np.hypot(p[:, 0] - q[0], p[:, 1] - q[1]) < 1.3].tolist():
            base, lo, hi = rows[int(number(seed, "plant", *w) * len(rows)) % len(rows)]
            s = lo + (hi - lo) * number(seed, "size", *w)
            out.append(dict(id=f"verge{len(out) + 1}", base=base, at=[w[0], w[1], w[2] - size[base].get("low", 0) * s - 0.02], yaw=360 * number(seed, "turn", *w),
                            scale=round(s, 3), role="foot plant", why="grows beside the road", kit={"plant": f"verge{len(out) + 1}", "in": "earth"}))
    return out


def leaves(tri: np.ndarray, most: int = 240) -> np.ndarray:
    """Points of a tree over a person's head, spread over all of it, its highest among them."""
    p = np.unique(np.round(np.asarray(tri, float).reshape(-1, 3), 2), axis=0)
    top = p[np.argmax(p[:, 2])][None]
    p = p[p[:, 2] > 2.0]
    return np.concatenate([top, p[np.linspace(0, len(p) - 1, min(most, len(p))).astype(int)]]) if len(p) else top


def headroom(tri: np.ndarray, scale: float) -> bool:
    """Whether a person walks under it: at a head's height and below, only its trunk."""
    p = np.asarray(tri, float).reshape(-1, 3) * scale
    low = p[(p[:, 2] > 0.5) & (p[:, 2] < HEAD)]
    return not len(low) or float(np.percentile(np.hypot(low[:, 0], low[:, 1]), 97)) <= LIMB


BOARDS = re.compile(r"deck|plank|jett|boardwalk|landing|wharf|ship|boat|skiff|raft", re.I)
LAID = re.compile(r"pave|sett|flag|quay|bridge|road|wall|house", re.I)       # stone, whose joints hold earth over water too


def rootless(sc, under: Rays):
    """Whether a plant has nothing to root in at a point underfoot: boards, or a ship or a jetty over water. A tree has nothing over
    water whatever is laid there: its roots are in the land. (A tree stood on the planks of two of Thorn's jetties, 2026-12-26.)"""
    owner, owners, deep = getattr(sc, "owner", None), getattr(sc, "owners", None), getattr(sc, "deep", None)

    def none(p, tree: bool = False) -> bool:
        prim = int(under.cast(np.array([[p[0], p[1], p[2] + 0.3]], float), (0.0, 0.0, -1.0), 1.0)[1][0]) if owner is not None else -1
        name = owners[owner[prim]] if prim >= 0 else ""
        return name != "the land" and bool(BOARDS.search(name) or (deep is not None and deep(float(p[0]), float(p[1])) and (tree or not LAID.search(name))))
    return none


def _trees(each: float, rows: list, seed: str, sp, kind, taken, doors, rays, may, shapes, why, none=None) -> list:
    """The trees come first of what grows: the open ground whose every side can be walked is found, then the tree that has
    air for its crown there."""
    from scipy import ndimage

    from .outdoors import PAVEMENT
    g = sp.ground
    ok = np.isin(kind, may) & ~taken
    if each <= 0 or not rows or not ok.any():
        return []
    want = max(1, round(each * ok.sum() * g.cell ** 2 / 100))
    free = ndimage.distance_transform_edt(np.pad(sp.walked & ~taken, 1))[1:-1, 1:-1] * g.cell
    at = np.argwhere(ok & (free >= PASS) & (ndimage.distance_transform_edt(np.pad(ok, 1))[1:-1, 1:-1] * g.cell >= 0.4))
    out, stood = [], []
    for i, j in sorted(at.tolist(), key=lambda q: free[q[0], q[1]] + 1.5 * number(seed, "tree", *q)):     # the pavement's side before its middle
        if len(out) >= want:
            break
        p = np.array([*(g.lo + (np.array([i, j]) + 0.5) * g.cell), g.z[i, j]])
        if any(np.linalg.norm(p[:2] - q) < 6.0 for q in stood) or len(doors) and np.linalg.norm(doors - p[:2], axis=1).min() < 2 * DOOR \
                or none and none(p, True):
            continue
        n = int(number(seed, "kind", i, j) * len(rows))
        for base, lo, hi in rows[n:] + rows[:n]:
            s = lo + (hi - lo) * number(seed, "tall", i, j)
            yaw = 360 * number(seed, "lean", i, j)
            while s >= lo and not (headroom(shapes(base), s) and _air(rays, p, leaves(shapes(base)) * s, yaw)):
                s -= 0.08
            if s < lo:
                continue
            tid = f"tree{len(out) + 1}"
            out.append(dict(id=tid, base=base, at=[float(v) for v in p - [0, 0, 0.05 + sizes().get(base, {}).get("low", 0) * s]],
                            yaw=yaw, scale=round(s, 3), role="tree", why="a tree of the street",
                            kit={"plant": tid, "in": "joint", "why": why}, **({"paving": float(p[2])} if kind[i, j] == PAVEMENT else {})))
            stood.append(p[:2])
            k = np.linalg.norm(g.lo + (np.indices(taken.shape).transpose(1, 2, 0) + 0.5) * g.cell - p[:2], axis=2) < 0.6
            taken |= k
            break
    return out


def _air(rays: Rays, p, pts: np.ndarray, yaw: float) -> bool:
    """Whether a tree has open air to its top, and its leaves all round it touch no wall, eave or ceiling."""
    if np.isfinite(rays.cast((np.asarray(p) + [0, 0, 1.8])[None], (0.0, 0.0, 1.0), float(pts[:, 2].max()) - 1.6)[0]).any():
        return False
    c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    q = np.column_stack((pts[:, 0] * c - pts[:, 1] * n, pts[:, 0] * n + pts[:, 1] * c))
    r = np.linalg.norm(q, axis=1)
    far = r > 0.3
    o = np.column_stack((np.tile(p[:2], (len(q), 1)), p[2] + pts[:, 2]))
    d = np.column_stack((q / np.maximum(r, 1e-6)[:, None], np.zeros(len(q))))
    return not (rays.cast(o[far], d[far])[0] < r[far] + 0.1).mean() > 0.01


def _climb(w: Wall, near, share: float, climbers: list, seed: str, grown: list) -> list:
    if share <= 0 or not climbers:
        return []
    yaw = math.degrees(math.atan2(w.n[0], -w.n[1]))
    want, got, held, out = share * w.f.length, 0.0, [], []
    order = sorted(range(0, len(w.us), 2), key=lambda i: number(seed, "at", i) - 1.5 * drift(seed + "/run", w.us[i]))
    for i in order:
        if got >= want:
            break
        u = float(w.us[i])
        tries = [(top, c) for top in w.ledges(u) for c in climbers]
        tries.sort(key=lambda q: number(seed, "piece", i, q[1][0], round(q[0], 1)) - q[1][3] / 3)        # the longer ones first: a wall is grown over, not dotted
        for top, (base, m, back, long, high) in tries:
            scale = min(0.8 + 0.35 * number(seed, "scale", i, base), (top - float(w.foot[i]) - 0.1) / long)
            if scale < 0.7:
                continue
            half = np.array([m[:, 0].min(), m[:, 0].max()]) * STEP * scale
            if any(u + half[0] < b and u + half[1] > a for a, b in held):
                continue
            z = top - m[:, 1].max() * STEP * scale - 0.03
            d = w.room_for(m, u, z, scale)
            if d is None or near[max(0, i - 3):i + 4].min() < DOOR:
                continue
            z = w.under(u, d, top) - high * scale + 0.02           # its top leaves in under the ledge, never a hand below it
            at = w.a + w.t * u + w.n * (d + back * scale - 0.015)
            wide = float(half[1] - half[0])
            if any(np.dot(w.n, n) > 0.7 and np.linalg.norm(at[:2] - q) < (wide + b) * 0.4 for q, b, n in grown):      # a wall and its plinth are two faces of one
                continue
            if not held_up(w.rays, np.array([at[0], at[1], z + high * scale]) - w.n * (back * scale), w.n, w.t * wide / 2):
                continue
            grown.append((at[:2], wide, w.n))
            out.append(dict(id=f"climb{len(out) + 1}.{w.f.id}", base=base, at=[float(at[0]), float(at[1]), z], yaw=yaw, scale=round(scale, 3),
                            role="climber", why="hangs down the wall"))
            held.append((u + half[0] * 0.8, u + half[1] * 0.8))
            got += float(half[1] - half[0])
            break
    return out


def _foot(w: Wall, near, share: float, rows: list, seed: str, g, kind, taken, may, why, none=None) -> list:
    if share <= 0 or not rows:
        return []
    size, out, u = sizes(), [], 0.2
    while u < w.f.length - 0.2:
        i = min(int(u / STEP), len(w.us) - 1)
        run = 0.65 * drift(seed + "/foot", u, 3.5) + 0.35 * number(seed, "gap", i)
        d = w.d[i, :3]
        fits = None
        first = int(number(seed, "plant", i) * len(rows)) % len(rows)
        tries = [rows[first], *sorted(rows, key=lambda q: -size[q[0]]["across"] * q[1])]          # where the one meant has no room, the widest that has
        for base, lo, hi in tries if run > 1 - (0.25 + 0.5 * share) and np.ptp(d) < 0.15 and d.min() > -0.3 else []:
            k, s = size[base], lo + (hi - lo) * number(seed, "size", i) ** 1.5
            r = k["across"] * s / 2
            at = w.a + w.t * u + w.n * (float(np.median(d)) + 0.62 * r)
            ij = np.floor((at[:2] - g.lo) / g.cell).astype(int)
            if ((ij >= 0) & (ij < g.kind.shape)).all() and near[i] >= DOOR + r and kind[tuple(ij)] in may and _clear(taken, ij, 0.7 * r / g.cell) \
                    and not (none and none((*at[:2], float(g.z[tuple(ij)])))):
                fits = True
                break
        if fits:
            z = float(g.z[tuple(ij)]) - k.get("low", 0) * s
            n = f"foot{len(out) + 1}.{w.f.id}"
            out.append(dict(id=n, base=base, at=[float(at[0]), float(at[1]), z - 0.02], yaw=360 * number(seed, "turn", i), scale=round(s, 3),
                            role="foot plant", why="grows at the wall's foot", kit={"plant": n, "in": "joint", "why": why}))
            taken |= np.linalg.norm(g.lo + (np.indices(taken.shape).transpose(1, 2, 0) + 0.5) * g.cell - at[:2], axis=2) < 0.6 * r
            u += r * (1.2 + number(seed, "step", i))
        else:
            u += 0.3
    return out


def held_up(solid: Rays, top: np.ndarray, out: np.ndarray, across: np.ndarray) -> bool:
    """Whether a climber's top meets what it hangs from, along two fifths of its width at least: a ledge or an eave within half a
    metre over it, or the end of its wall. On blank wall it would start from nothing."""
    o = top + np.outer(np.linspace(-0.5, 0.5, 5), across)
    over = np.zeros(5, bool)
    for off in (0.03, 0.08, 0.15):
        over |= np.isfinite(solid.cast(o + out * off - [0, 0, 0.12], (0.0, 0.0, 1.0), 0.6)[0])
    ends = ~np.isfinite(solid.cast(o + out * 0.2 + [0, 0, 0.3], -out, 0.38)[0])
    return bool((over | ends).mean() >= 0.4)


def bed_of(p: dict) -> dict:
    """The kerbed bed of earth a tree of the paving stands in."""
    return dict(id=f"{p['id']}-bed", base=RING, at=[*p["at"][:2], p["paving"]], yaw=p["yaw"], scale=1.0, role="tree bed", why="the bed the tree stands in")


def _drowned(g, water_z: float) -> np.ndarray:
    """The cells whose ground is under the water: a fern or a tree roots on the land, never on the bed under a quay."""
    return g.z < water_z + 0.05


def _on_a_way(g, ways) -> np.ndarray:
    """The cells on a way in from the road: [(its points, half its width at each)], in the space's own metres."""
    out = np.zeros(g.kind.shape, bool)
    at = g.lo + (np.indices(out.shape).transpose(1, 2, 0) + 0.5) * g.cell
    for pts, half in ways:
        for p, h in zip(pts, half):
            out |= np.linalg.norm(at - p[:2], axis=2) < h + 0.3
    return out


def _taken(stand: list, g) -> np.ndarray:
    """The cells something stands over, from its foot to a person's hip."""
    out = np.zeros(g.kind.shape, bool)
    for t in stand:
        for _, pts in in_parts(t, step=g.cell):
            q = pts.reshape(-1, 3)
            ij = np.floor((q[:, :2] - g.lo) / g.cell).astype(int)
            ok = ((ij >= 0) & (ij < g.kind.shape)).all(1)
            ij, q = ij[ok], q[ok]
            up = q[:, 2] - g.z[ij[:, 0], ij[:, 1]]
            m = (up > -0.1) & (up < 1.0)
            out[ij[m, 0], ij[m, 1]] = True
    return out


def _clear(taken, ij, r: float) -> bool:
    k = int(math.ceil(r))
    lo, hi = np.maximum(ij - k, 0), np.minimum(ij + k + 1, taken.shape)
    return not taken[lo[0]:hi[0], lo[1]:hi[1]].any()


def raw_shape(base: str) -> np.ndarray:
    """A held piece's drawn triangles in metres about its own origin."""
    from tools.places import layout
    m = layout.measure(base)
    return np.asarray(m["tris"], float).reshape(-1, 3, 3) / layout.UNITS


def ref_of(p: dict, origin, kind: str) -> dict:
    from tools.places import layout
    at = np.asarray(p["at"], float) * layout.UNITS + np.asarray(origin, float)
    return {"base": p["base"], "kind": kind, "pos": [round(float(v), 2) for v in at],
            "rot": [0.0, 0.0, round(math.radians(-p["yaw"]) % (2 * math.pi), 5)], "scale": p["scale"], **({"kit": p["kit"]} if p.get("kit") else {}),
            **({"still": True} if p.get("role") in ("foot plant", "tree") else {})}        # joined with the street's fixed things: no draw of its own
