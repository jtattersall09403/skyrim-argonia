"""The bare room measured once, from its fabric's real triangles, before anything is put in it.

    surfaces   every upward surface of the fabric, each one connected sheet: a floor a person stands on (joined on
               foot to a spot the room's people stand at), a floor apart (a cell behind its gate), or a ledge;
               stacked decks, a gallery over a hall and a stair's treads are each their own surface
    faces      every straight run of wall that bounds a floor, read from the floor's own edge by rays: its true
               ends, the way it looks, its height, what stands proud of it (a skirting, a post, a beam), any opening
               in it, how deep the room is before it and how deep the floor is at its foot

Nothing here knows what stands in the room: a face is the same face whatever is put before it. Lengths in metres.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field

import numpy as np

from . import fast
from .geom import Rays, gaps, normals

CELL = 0.05
SAME = 0.04          # two neighbouring cells of one surface differ in height by no more than this
STEP = 0.30          # a person steps up or down this much: what joins two surfaces on foot
SHIN, HIP = 0.25, 0.9   # a spot is stood at when nothing of the fabric is in this band over it
REACH = 2.5          # how far up head room is read
WIDE = 0.3           # a floor has somewhere this far from its every edge (0.6 m across)
TREAD = 0.15         # out of doors: a street that climbs is all broad treads, and a pot stands on one beside its wall
POCKET = 6.0         # m2: floor this small and shut off from all the walked air (under a closed stair) is a hollow of the fabric
FLAT = 0.03          # a run of wall is one face while it stays this near its line


@dataclass
class Surface:
    id: str
    kind: str                 # "floor", "floor apart", "ledge"
    z: float                  # its middle height
    zmin: float
    zmax: float
    area: float
    head: float               # the head room over most of it
    ij: np.ndarray            # (n, 2) its cells in the survey's grid
    zs: np.ndarray            # (n,) each cell's height
    stood: np.ndarray         # (n,) whether a thing or a person can stand in that cell (nothing from shin to hip)
    reached: bool = False     # joined on foot to a spot the room's people stand at

    def to_json(self, sv) -> dict:
        return dict(id=self.id, kind=self.kind, z=round(self.z, 3), z_range=[round(self.zmin, 3), round(self.zmax, 3)],
                    area=round(self.area, 2), head=round(self.head, 2), outline=sv.outline(self))


@dataclass
class Face:
    id: str                   # lasting: from where it is and the way it looks, never from the order of reading
    label: str                # w1, w2 ... for people
    surface: str
    a: tuple
    b: tuple
    into: tuple               # the unit plan direction it looks, into the room
    floor: float
    length: float
    height: float             # how high the wall stands unbroken from its foot
    tall: bool
    low: bool                 # a kerb, a rail or a ledge's edge: nothing above the hip
    relief: float             # how far its surface wanders from its line
    us: np.ndarray = field(repr=False, default=None)            # stations along it, from a
    depth: np.ndarray = field(repr=False, default=None)         # (bands, n) free depth of room before it at each
    floor_depth: np.ndarray = field(repr=False, default=None)   # (n,) floor at its foot, out from the wall
    top: np.ndarray = field(repr=False, default=None)           # (n,) the wall's height at each station
    proud: list = field(default_factory=list)       # [{z: [lo, hi], depth, along: [u0, u1]}]
    openings: list = field(default_factory=list)    # [{along: [u0, u1], z: [lo, hi]}]
    set_back: list = field(default_factory=list)    # [{z: [lo, hi], depth}] the wall over its foot, further back

    @property
    def tan(self):
        return ((self.b[0] - self.a[0]) / self.length, (self.b[1] - self.a[1]) / self.length)

    @property
    def mid(self):
        return ((self.a[0] + self.b[0]) / 2, (self.a[1] + self.b[1]) / 2, self.floor)

    @property
    def looks(self) -> float:
        """The compass bearing it looks, degrees clockwise from north."""
        return math.degrees(math.atan2(self.into[0], self.into[1])) % 360

    def to_json(self) -> dict:
        d = self.depth
        return dict(label=self.label, id=self.id, surface=self.surface, a=[round(v, 3) for v in self.a],
                    b=[round(v, 3) for v in self.b], length=round(self.length, 3), looks=round(self.looks, 1),
                    floor=round(self.floor, 3), height=round(self.height, 2), tall=self.tall, low=self.low,
                    relief=round(self.relief, 3), proud=self.proud, openings=self.openings, set_back=self.set_back,
                    room_before=None if d is None or not d.size else round(float(np.median(d.min(0))), 2),
                    floor_before=None if self.floor_depth is None or not self.floor_depth.size
                    else round(float(np.median(self.floor_depth)), 2))


class Grid:
    """Which of a room's grid cubes hold some of its fabric, a bit a cube, eight heights to a byte: a great cavern's 877
    million cubes stand in 110 MB, and a band of heights is read a plane at a time."""

    def __init__(self, shape: tuple):
        nx, ny, nz = shape
        self.shape = tuple(shape)
        self.bits = np.zeros(((nz + 7) // 8, nx, ny), np.uint8)

    def fill(self, c: np.ndarray):
        np.bitwise_or.at(self.bits, (c[:, 2] >> 3, c[:, 0], c[:, 1]), (1 << (c[:, 2] & 7)).astype(np.uint8))

    def at(self, i, j, k) -> np.ndarray:
        return (self.bits[k >> 3, i, j] >> (k & 7) & 1).astype(bool)

    def between(self, a: int, b: int) -> np.ndarray:
        """(nx, ny) whether anything stands from height a to height b, both counted."""
        out = np.zeros(self.shape[:2], bool)
        for n in range(a >> 3, min(b, self.shape[2] - 1) + 8 >> 3):
            m = sum(1 << q for q in range(8) if a <= n * 8 + q <= b)
            out |= (self.bits[n] & np.uint8(m)) != 0
        return out

    def over(self, i, j, k, n: int) -> np.ndarray:
        """The n cubes from height k up over each column, as the bits of one number, the lowest first (n up to 56)."""
        got, first = np.zeros(len(k), np.uint64), k >> 3
        for q in range(8):
            at = first + q
            ok = at < len(self.bits)
            got[ok] |= self.bits[at[ok], i[ok], j[ok]].astype(np.uint64) << np.uint64(8 * q)
        return got >> (k & 7).astype(np.uint64) & np.uint64((1 << n) - 1)


class Plan:
    """A yes or no for each plan cell, a bit each: a room keeps one for every level it is asked about."""

    def __init__(self, m: np.ndarray):
        self.bits = np.packbits(m, axis=1)

    def at(self, ij: np.ndarray) -> np.ndarray:
        return (self.bits[ij[:, 0], ij[:, 1] >> 3] >> (7 - (ij[:, 1] & 7)) & 1).astype(bool)


def parts_with(lab: np.ndarray, n: int, i, j) -> np.ndarray:
    """The numbered parts of a plan that hold any of these cells, as a yes or no a cell."""
    has = np.zeros(n + 1, bool)
    has[lab[i, j]] = True
    has[0] = False
    return has[lab]


class Survey:
    """A room's fabric surveyed. `render` the fabric's drawn triangles, `collision` its solid ones where it has
    them, `marks` {name: [x, y, z]} the spots its people stand at (arrivals, the kit's stations)."""

    def __init__(self, render: np.ndarray, collision: np.ndarray | None = None, marks: dict | None = None, wide: float = WIDE):
        self.wide = wide
        self.render = np.asarray(render, "f").reshape(-1, 3, 3)
        self.collision = None if collision is None or not len(collision) else np.asarray(collision, "f").reshape(-1, 3, 3)
        self.marks = {k: [float(x) for x in v[:3]] for k, v in (marks or {}).items()}
        self.said: list[str] = []
        self.surfaces: list[Surface] = []
        self.faces: list[Face] = []
        self.counts: dict = {}
        if not len(self.render):
            self.said.append("the room has no fabric to survey")
            self.lo, self.shape, self.fab = np.zeros(3), (1, 1, 1), Grid((1, 1, 1))
            return
        every = self.render if self.collision is None else np.concatenate((self.render, self.collision))
        P = every.reshape(-1, 3)
        self.lo = P.min(0) - 0.5
        self.shape = tuple(int(v) for v in np.ceil((P.max(0) + 0.5 - self.lo) / CELL).astype(int) + 1)
        self.fab = Grid(self.shape)
        fast.fill(self.fab, every, self.lo, CELL)
        self.rays = Rays.of(every)
        self._surfaces()
        self._faces()

    @classmethod
    def of(cls, render, collision=None, marks: dict | None = None) -> "Survey":
        """The survey of a shell, made once for as long as the shell and its people's spots are as they were."""
        from .kept import of_shell
        render = np.asarray(render, "f").reshape(-1, 3, 3)
        if not len(render):
            return cls(render, collision, marks)
        solid = None if collision is None or not len(collision) else np.asarray(collision, "f").reshape(-1, 3, 3)
        rays = []

        def make():
            got = cls(render, solid, marks)
            rays.append(got.rays)
            return {k: v for k, v in vars(got).items() if k not in ("render", "collision", "rays")}
        said = of_shell("survey", (render, solid if solid is not None else [], marks or {}), ("survey.py", "geom.py", "fast.py", "fast.c"), make)
        got = cls.__new__(cls)
        vars(got).update(said, render=render, collision=solid, rays=rays[0] if rays else Rays.of(render if solid is None else np.concatenate((render, solid))))
        return got

    # ---- the grid ----
    def cell(self, xy) -> np.ndarray:
        return np.floor((np.asarray(xy, float)[..., :2] - self.lo[:2]) / CELL).astype(int)

    def k(self, z) -> np.ndarray:
        return np.clip(np.floor((np.asarray(z, float) - self.lo[2]) / CELL).astype(int), 0, self.shape[2] - 1)

    def centre(self, ij) -> np.ndarray:
        return self.lo[:2] + (np.asarray(ij, float) + 0.5) * CELL

    # ---- surfaces ----
    def _surfaces(self):
        from scipy import ndimage
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        t = self.render
        n = normals(t)
        level = np.abs(n[:, 2]) > 0.7
        if self._winding(t, n):
            level &= n[:, 2] > 0
        else:
            self.said.append("the fabric's faces are not wound one way: a surface is told from an underside by the "
                             "room over it alone")
        nx, ny, nz = self.shape
        lin, z = fast.tops(t[level], self.lo, CELL, self.shape)
        if not len(lin):
            self.said.append("the room's fabric has no level surface")
            return
        col = lin // nz
        new = np.r_[True, (col[1:] != col[:-1]) | (np.diff(z) > 0.2)]   # in one column, 0.2 m apart is another sheet
        grp = np.cumsum(new) - 1
        top = np.r_[grp[1:] != grp[:-1], True]
        col, z = col[top], z[top].astype(float)
        ci, cj = (col // ny).astype(int), (col % ny).astype(int)
        # the room over each cell: head room, and whether a thing can stand there (nothing from shin to hip)
        K = int(REACH / CELL)
        k0 = self.k(z + 0.1)
        head = np.full(len(z), REACH)
        stood = np.ones(len(z), bool)
        b0, b1 = int(round((SHIN - 0.1) / CELL)), int(round((HIP - 0.1) / CELL))
        body = np.uint64((1 << b1 + 1) - (1 << b0))
        for a in range(0, len(z), 200_000):
            s = slice(a, a + 200_000)
            over = self.fab.over(ci[s], cj[s], k0[s], K)
            low = over & (~over + np.uint64(1))         # the lowest thing over the cell, alone
            first = np.where(over != 0, np.bitwise_count(low - np.uint64(1)), K)
            head[s] = np.minimum(0.1 + first * CELL, REACH)
            stood[s] = over & body == 0
        keep = head >= 0.15
        ci, cj, z, head, stood = ci[keep], cj[keep], z[keep], head[keep], stood[keep]
        N = len(z)
        # each cell's sheets in order of height, for joining neighbours
        order = np.lexsort((z, cj, ci))
        ci, cj, z, head, stood = ci[order], cj[order], z[order], head[order], stood[order]
        col = ci * ny + cj
        first = np.r_[True, col[1:] != col[:-1]]
        rank = np.arange(N) - np.maximum.accumulate(np.where(first, np.arange(N), 0))
        L = int(rank.max()) + 1 if N else 0
        idx = np.full((L, nx, ny), -1, np.int32)
        idx[rank, ci, cj] = np.arange(N)
        same_e, walk_e = [], []
        for a in range(L):
            for b in range(L):
                for sl_a, sl_b in (((slice(None, -1), slice(None)), (slice(1, None), slice(None))),
                                   ((slice(None), slice(None, -1)), (slice(None), slice(1, None)))):
                    ia, ib = idx[a][sl_a], idx[b][sl_b]
                    m = (ia >= 0) & (ib >= 0)
                    if not m.any():
                        continue
                    ia, ib = ia[m], ib[m]
                    dz = np.abs(z[ia] - z[ib])
                    s = dz <= SAME
                    same_e.append(np.stack((ia[s], ib[s])))
                    w = (dz <= STEP) & stood[ia] & stood[ib] & (head[ia] >= 1.2) & (head[ib] >= 1.2)
                    walk_e.append(np.stack((ia[w], ib[w])))

        def comps(edges):
            e = np.concatenate(edges, axis=1) if edges else np.zeros((2, 0), int)
            g = coo_matrix((np.ones(e.shape[1], bool), (e[0], e[1])), shape=(N, N))
            return connected_components(g, directed=False)[1]
        sheet, walk = comps(same_e), comps(walk_e)
        self._idx, self._z, self._sheet = idx, z, sheet
        # the spots the room's people stand at, and what is joined to them on foot
        reached = set()
        for name, m in self.marks.items():
            i, j = self.cell(m)
            best = None
            for li in range(L):
                near = idx[li, max(i - 4, 0):i + 5, max(j - 4, 0):j + 5]
                for q in near[near >= 0]:
                    if stood[q] and abs(z[q] - m[2]) <= 0.75 and (best is None or abs(z[q] - m[2]) < abs(z[best] - m[2])):
                        best = int(q)
            if best is None:
                self.said.append(f"the spot '{name}' stands on no surface of the fabric")
            else:
                reached.add(int(walk[best]))
        on_foot = np.isin(walk, sorted(reached)) & stood
        # the ground outside the walls, level by level: what the grid's rim reaches round the solid
        outside_at: dict = {}

        def outside(lv):
            key = round(lv / 0.25)
            if key not in outside_at:
                a, b = int(self.k(lv + SHIN)), int(self.k(lv + HIP))
                air, n = ndimage.label(~self.fab.between(a, b))
                ei = np.r_[np.zeros(ny, int), np.full(ny, nx - 1), np.arange(nx), np.arange(nx)]
                ej = np.r_[np.arange(ny), np.arange(ny), np.zeros(nx, int), np.full(nx, ny - 1)]
                outside_at[key] = Plan(parts_with(air, n, ei, ej))
            return outside_at[key]
        # a ledge is one the room's air reaches: never the hollow of a wall or the top of a slab shut in above
        room_air_at: dict = {}

        def in_room_air(lv, ij, over="roomy"):
            """Whether the air just over these cells is the air over floor with headroom (`roomy`), or over floor people walk (`walked`)."""
            key, roomy = (over, round(lv / 0.1)), (stood & (head >= 1.2)) if over == "roomy" else on_foot
            if key not in room_air_at:
                a, b = int(self.k(lv + 0.1)), int(self.k(lv + 0.3))
                lab, n = ndimage.label(~self.fab.between(a, b))
                m = roomy & (z <= lv + 0.1) & (z + head >= lv + 0.3)
                room_air_at[key] = Plan(parts_with(lab, n, ci[m], cj[m]))
            return bool(room_air_at[key].at(ij).any())
        found = []
        scrap = out = shut = 0
        sizes = np.bincount(sheet)
        order = np.argsort(sheet, kind="stable")
        starts = np.r_[0, np.cumsum(sizes)]
        for s in np.flatnonzero(sizes >= 9):   # a sheet under 0.15 m square bears nothing
            q = order[starts[s]:starts[s + 1]]
            ij = np.stack((ci[q], cj[q]), 1)
            zz = z[q]
            st = stood[q]
            is_reached = bool(on_foot[q].any())
            lo2, hi2 = ij.min(0), ij.max(0)
            mask = np.zeros(tuple(hi2 - lo2 + 3), bool)
            mask[ij[st, 0] - lo2[0] + 1, ij[st, 1] - lo2[1] + 1] = True
            wide = bool(st.any()) and float(ndimage.distance_transform_edt(mask).max()) * CELL >= self.wide
            lv = float(np.median(zz))
            if not is_reached:
                o = outside(lv)
                if o.at(ij).mean() > 0.5:
                    out += 1
                    continue
            hd = float(np.median(head[q]))
            # a floor nobody walks to is a floor only when it is a room's size and level: a berth's or a counter's
            # top, or the back of a vault, is a ledge
            kind = "floor" if is_reached and wide else \
                "floor apart" if wide and hd >= 1.2 and len(q) * CELL * CELL >= 2.0 and zz.max() - zz.min() <= 0.3 \
                else "ledge"
            if kind == "floor apart" and len(q) * CELL * CELL < POCKET and on_foot.any() and not in_room_air(lv, ij, "walked"):
                shut += 1
                continue
            if kind == "ledge" and len(q) * CELL * CELL < 0.04:
                scrap += 1
                continue
            if kind == "ledge" and not in_room_air(lv, ij):
                shut += 1
                continue
            found.append(Surface("", kind, lv, float(zz.min()), float(zz.max()), len(q) * CELL * CELL, hd, ij, zz, st,
                                 is_reached))
        rank_of = {"floor": 0, "floor apart": 1, "ledge": 2}
        found.sort(key=lambda s: (rank_of[s.kind], round(s.z, 1), -s.area))
        n_of = {"floor": 0, "floor apart": 0, "ledge": 0}
        for s in found:
            n_of[s.kind] += 1
            s.id = {"floor": "f", "floor apart": "fa", "ledge": "l"}[s.kind] + str(n_of[s.kind])
        self.surfaces = found
        self.counts.update(surfaces=len(found), floors=n_of["floor"], floors_apart=n_of["floor apart"],
                           ledges=n_of["ledge"], outside=out, scraps=scrap, shut_in=shut, sheets_in_a_column=L)

    def _winding(self, t, n) -> bool:
        """Whether the fabric's level faces are wound to face the room: read under the spots people stand at."""
        if not self.marks:
            return bool((n[np.abs(n[:, 2]) > 0.7, 2] > 0).mean() > 0.35) if len(n) else True
        o = np.array([[m[0], m[1], m[2] + 0.5] for m in self.marks.values()], "f")
        lo, hi = o[:, :2].min(0), o[:, :2].max(0)
        by = np.flatnonzero((t[:, :, :2].min(1) <= hi).all(1) & (t[:, :, :2].max(1) >= lo).all(1))      # what lies under none of them is not asked of
        d, prim, _ = Rays(t[by]).cast(o, (0, 0, -1), 1.5)
        got = by[prim[prim >= 0]]
        return bool(len(got) == 0 or (n[got, 2] > 0).mean() >= 0.6)

    def surface(self, sid: str) -> Surface:
        return next(s for s in self.surfaces if s.id == sid)

    def outline(self, s: Surface) -> list:
        """A surface's outline and holes, as rings of [x, y]: its cells joined row by row."""
        from shapely.geometry import box as sbox
        from shapely.ops import unary_union
        ij = s.ij[np.lexsort((s.ij[:, 1], s.ij[:, 0]))]
        brk = np.r_[True, (ij[1:, 0] != ij[:-1, 0]) | (ij[1:, 1] != ij[:-1, 1] + 1)]
        a = np.flatnonzero(brk)
        b = np.r_[a[1:], len(ij)] - 1
        x0, y0 = self.lo[0], self.lo[1]
        rects = [sbox(x0 + ij[i, 0] * CELL, y0 + ij[i, 1] * CELL, x0 + (ij[i, 0] + 1) * CELL, y0 + (ij[j, 1] + 1) * CELL)
                 for i, j in zip(a, b)]
        g = unary_union(rects).simplify(0.02)
        polys = list(g.geoms) if hasattr(g, "geoms") else [g]
        big = max(polys, key=lambda p: p.area)
        return [[[round(x, 2), round(y, 2)] for x, y in ring.coords] for ring in [big.exterior, *big.interiors]]

    def floor_at(self, x: float, y: float, z: float | None = None, reach: float = 0.75):
        """The surface under a point and its height there: the nearest sheet to z (the highest when z is None)."""
        i, j = self.cell((x, y))
        if not (0 <= i < self.shape[0] and 0 <= j < self.shape[1]) or not hasattr(self, "_idx"):
            return None, None
        qs = [int(q) for q in self._idx[:, i, j] if q >= 0]
        if z is not None:
            qs = [q for q in qs if abs(self._z[q] - z) <= reach]
        if not qs:
            return None, None
        q = max(qs, key=lambda q: self._z[q]) if z is None else min(qs, key=lambda q: abs(self._z[q] - z))
        sid = self._of_sheet().get(int(self._sheet[q]))
        return sid, float(self._z[q])

    def _of_sheet(self) -> dict:
        if not hasattr(self, "_sheet_ids"):
            self._sheet_ids = {}
            for s in self.surfaces:
                q = self._idx[:, s.ij[0, 0], s.ij[0, 1]]
                q = [int(v) for v in q if v >= 0 and abs(self._z[v] - s.zs[0]) < 1e-6]
                if q:
                    self._sheet_ids[int(self._sheet[q[0]])] = s.id
        return self._sheet_ids

    # ---- wall faces ----
    def _faces(self):
        found = []
        for s in self.surfaces:
            if s.kind == "ledge":
                continue
            found += self._faces_of(s)
        if not found:
            return
        c = np.mean([f.mid[:2] for f in found], axis=0)
        order_s = {s.id: n for n, s in enumerate(self.surfaces)}
        found.sort(key=lambda f: (order_s[f.surface], -math.atan2(f.mid[0] - c[0], f.mid[1] - c[1]) % (2 * math.pi)))
        seen = set()
        for n, f in enumerate(found):
            f.label = f"w{n + 1}"
            key = f"{round(f.floor / 0.25)}:{round(f.mid[0] / 0.25)}:{round(f.mid[1] / 0.25)}:{round(f.looks / 15) % 24}"
            fid = hashlib.sha1(key.encode()).hexdigest()[:8]
            while fid in seen:   # two faces in one quarter-metre square looking one way: told apart, and said
                fid = hashlib.sha1((fid + "+").encode()).hexdigest()[:8]
            seen.add(fid)
            f.id = fid
        self.faces = found
        self.counts["faces"] = len(found)

    def _faces_of(self, s: Surface) -> list:
        lo2 = s.ij.min(0) - 1
        shape = tuple(s.ij.max(0) - lo2 + 2)
        stood = np.zeros(shape, bool)
        zmap = np.full(shape, np.nan)
        any_ = np.zeros(shape, bool)
        li, lj = s.ij[:, 0] - lo2[0], s.ij[:, 1] - lo2[1]
        stood[li[s.stood], lj[s.stood]] = True
        any_[li, lj] = True
        zmap[li, lj] = s.zs
        pts, nrm, low = [], [], []
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = np.roll(stood, (-d[0], -d[1]), (0, 1))
            edge = stood & ~nb
            ei, ej = np.nonzero(edge)
            if not len(ei):
                continue
            xy = self.centre(np.stack((ei + lo2[0], ej + lo2[1]), 1))
            zz = zmap[ei, ej]
            ts, ns = [], []
            for h in (0.3, 0.6, 1.0):
                t, _, ng = self.rays.cast(np.column_stack((xy, zz + h)), (d[0], d[1], 0.0), 0.25)
                ts.append(t)
                ns.append(ng)
            with np.errstate(invalid="ignore"):
                wall = np.isfinite(ts[0]) & np.isfinite(ts[2]) & (np.abs(ts[0] - ts[2]) <= 0.2)
            kerb = np.isfinite(ts[0]) & np.isfinite(ts[1]) & ~np.isfinite(ts[2])
            # a face's line is the wall at its foot, where a thing stands against it; what is proud of that higher
            # up (a sill, a shelf, a beam) is read on the face afterwards
            for sel, t, ng, is_low in ((wall, ts[0], ns[0], False), (kerb, ts[0], ns[0], True)):
                ng2 = ng[sel][:, :2]
                ln = np.linalg.norm(ng2, axis=1)
                ok = ln > 0.85   # a standing face, never a soffit or a slope
                p = xy[sel][ok] + np.array(d, float) * t[sel][ok, None]
                pts.append(p)
                nrm.append(ng2[ok] / ln[ok, None])
                low.append(np.full(int(ok.sum()), is_low))
        if not pts or not sum(len(p) for p in pts):
            return []
        P, Nn, Lw = np.concatenate(pts), np.concatenate(nrm), np.concatenate(low)
        out = []
        for is_low in (False, True):
            p, n = P[Lw == is_low], Nn[Lw == is_low]
            if len(p) < 4:
                continue
            for run in self._runs(p, n):
                f = self._face(s, p[run], n[run], is_low, stood, any_, lo2)
                if f is not None:
                    out.append(f)
        return out

    @staticmethod
    def _runs(p, n) -> list:
        """The points gathered into straight runs: by the way their faces look, then by their line, then along it;
        a run that bends (a curved wall) is cut where it leaves its line."""
        ang = np.degrees(np.arctan2(n[:, 1], n[:, 0])) % 360
        srt = np.sort(ang)
        big = np.argmax(np.diff(np.r_[srt, srt[0] + 360]))   # the widest empty arc: where the circle is opened
        base = srt[(big + 1) % len(srt)]
        g_ang = gaps((ang - base) % 360, 4.0)
        runs = []
        for ga in np.unique(g_ang):
            ia = np.flatnonzero(g_ang == ga)
            m = n[ia].mean(0)
            m = m / max(np.linalg.norm(m), 1e-9)
            tan = np.array([-m[1], m[0]])
            g_off = gaps(p[ia] @ m, 0.02)
            for go in np.unique(g_off):
                io = ia[g_off == go]
                g_u = gaps(p[io] @ tan, 0.13)
                for gu in np.unique(g_u):
                    runs += Survey._straight(p, io[g_u == gu])
        return runs

    @staticmethod
    def _straight(p, idx) -> list:
        if len(idx) < 3:
            return []
        q = p[idx]
        c = q.mean(0)
        _, _, vt = np.linalg.svd(q - c, full_matrices=False)
        tan = vt[0]
        u = (q - c) @ tan
        if u.max() - u.min() < 0.09:
            return []
        off = (q - c) @ np.array([-tan[1], tan[0]])
        if np.abs(off).max() <= FLAT or len(idx) < 8:
            return [idx]
        order = np.argsort(u)
        a, b = q[order[0]], q[order[-1]]
        ch = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        dev = np.abs((q - a) @ np.array([-ch[1], ch[0]]))
        cut_u = u[np.argmax(dev)]
        left, right = idx[u <= cut_u], idx[u > cut_u]
        if len(left) < 4 or len(right) < 4:
            return [idx]
        return Survey._straight(p, left) + Survey._straight(p, right)

    def _face(self, s, p, n, is_low, stood, any_, lo2):
        c = p.mean(0)
        into = n.mean(0)   # the way its own triangles look, never a line through a few points
        if np.linalg.norm(into) < 0.9:
            _, _, vt = np.linalg.svd(p - c, full_matrices=False)
            into = np.array([-vt[0][1], vt[0][0]]) * (1 if np.array([-vt[0][1], vt[0][0]]) @ into >= 0 else -1)
        into = into / np.linalg.norm(into)
        tan = np.array([into[1], -into[0]])   # along the face, a to b, with the room on the left hand
        u = (p - c) @ tan
        off = (p - c) @ into
        relief = float(off.max() - off.min())
        line = c + into * float(off.max())    # the line everything of the wall is behind
        u0, u1 = float(u.min()), float(u.max())
        z = float(np.median(s.zs))
        zf = self._floor_under(s, line + into * 0.1, lo2, any_, z)
        h_wall = 0.3

        def there(us):   # the wall met square on at those places along it, at the height it is read by
            o = np.column_stack((line[0] + tan[0] * us + into[0] * 0.15, line[1] + tan[1] * us + into[1] * 0.15,
                                 np.full(len(us), zf + h_wall)))
            t, _, _ = self.rays.cast(o, (-into[0], -into[1], 0.0), 0.4)
            return np.isfinite(t) & (np.abs(t - 0.15) <= 0.04 + relief)
        # its true ends, to a centimetre: out from the last point read while the wall itself goes on
        steps = np.arange(1, 13) * 0.01
        for sign in (-1, 1):
            e = u0 if sign < 0 else u1
            o = [[line[0] + tan[0] * e + into[0] * 0.15, line[1] + tan[1] * e + into[1] * 0.15, zf + h_wall]]
            side, _, _ = self.rays.cast(o, (sign * tan[0], sign * tan[1], 0.0), 0.2)   # never past a wall it runs into
            ok = there(e + sign * steps) & (steps <= float(side[0]) + 0.004)
            k = int(np.argmin(ok)) if not ok.all() else len(ok)
            if sign < 0:
                u0 = e - steps[k - 1] if k else e
            else:
                u1 = e + steps[k - 1] if k else e
        length = u1 - u0
        if length < 0.15:
            return None
        a = line + tan * u0
        b = line + tan * u1
        us = np.arange(0.05, max(length - 0.049, 0.051), 0.1)
        if not len(us):
            us = np.array([length / 2])
        base = a[None, :] + tan[None, :] * us[:, None]
        # the wall's height at each station, what stands proud of it and what opens in it
        hs = np.arange(0.05, 2.5, 0.1)
        o = np.concatenate([np.column_stack((base + into * 0.3, np.full(len(us), zf + h))) for h in hs])
        t, _, _ = self.rays.cast(o, (-into[0], -into[1], 0.0), 0.7)
        t = t.reshape(len(hs), len(us))
        tol = 0.04 + relief
        present = np.isfinite(t) & (t <= 0.3 + tol)
        proud = np.isfinite(t) & (t < 0.3 - tol)
        top = np.zeros(len(us))
        for j in range(len(us)):
            col = present[:, j]
            start = int(np.argmax(col)) if col.any() else None
            if start is None or hs[start] > 0.45:
                continue
            gone = np.flatnonzero(~col[start:])
            top[j] = hs[start + gone[0] - 1] + 0.05 if len(gone) else hs[-1] + 0.05
        height = float(np.median(top))
        proud_rows = []
        for i, h in enumerate(hs):
            m = proud[i]
            if m.mean() >= 0.1:
                proud_rows.append((float(h), float(np.max(0.3 - t[i][m])), float(us[m].min()), float(us[m].max())))
        bands = []
        for h, d, x0, x1 in proud_rows:
            if bands and h - bands[-1]["z"][1] <= 0.11 and abs(d - bands[-1]["depth"]) <= 0.05:
                bands[-1]["z"][1] = round(h + 0.05, 2)
                bands[-1]["depth"] = round(max(d, bands[-1]["depth"]), 3)
                bands[-1]["along"] = [round(min(x0 - 0.05, bands[-1]["along"][0]), 2),
                                      round(max(x1 + 0.05, bands[-1]["along"][1]), 2)]
            else:
                bands.append(dict(z=[round(h - 0.05, 2), round(h + 0.05, 2)], depth=round(d, 3),
                                  along=[round(x0 - 0.05, 2), round(x1 + 0.05, 2)]))
        # where the wall above its foot stands back from the line (a plinth's wall, a battered wall): how far
        back = []
        for i, h in enumerate(hs):
            m = np.isfinite(t[i]) & (t[i] > 0.3 + tol)
            if m.mean() >= 0.5:
                dpt = float(np.median(t[i][m]) - 0.3)
                if back and h - back[-1]["z"][1] <= 0.11 and abs(dpt - back[-1]["depth"]) <= 0.05:
                    back[-1]["z"][1] = round(h + 0.05, 2)
                else:
                    back.append(dict(z=[round(h - 0.05, 2), round(h + 0.05, 2)], depth=round(dpt, 3)))
        openings = []
        if not is_low:
            body = (hs >= 0.3) & (hs <= min(1.7, max(height, 0.4)))
            gone = (~present[body]).mean(0) >= 0.6 if body.any() else np.zeros(len(us), bool)
            j = 0
            while j < len(us):
                if gone[j]:
                    k = j
                    while k + 1 < len(us) and gone[k + 1]:
                        k += 1
                    rows = np.flatnonzero((~present[:, j:k + 1]).mean(1) >= 0.6)
                    openings.append(dict(along=[round(float(us[j]) - 0.05, 2), round(float(us[k]) + 0.05, 2)],
                                         z=[round(float(hs[rows[0]]) - 0.05, 2), round(float(hs[rows[-1]]) + 0.05, 2)]
                                         if len(rows) else [0.0, 0.0]))
                    j = k + 1
                else:
                    j += 1
        # how deep the room is before it, at the shin, the hip, the chest and the head
        bands_h = (0.15, 0.6, 1.2, 1.8)
        clear = 0.03 + max([b_["depth"] for b_ in bands], default=0.0)   # from before whatever is proud of it
        o = np.concatenate([np.column_stack((base + into * clear, np.full(len(us), zf + h))) for h in bands_h])
        d, _, _ = self.rays.cast(o, (into[0], into[1], 0.0), 12.0)
        depth = np.where(np.isfinite(d), d + clear, 12.0).reshape(len(bands_h), len(us))
        # and how deep the floor is at its foot: the surface's own cells out from the wall
        ks = np.arange(0, 160)
        fd = np.zeros(len(us))
        for j in range(len(us)):
            q = base[j][None, :] + into[None, :] * (0.025 + ks[:, None] * CELL)
            ij = self.cell(q) - lo2
            inside = (ij[:, 0] >= 0) & (ij[:, 1] >= 0) & (ij[:, 0] < any_.shape[0]) & (ij[:, 1] < any_.shape[1])
            on = np.zeros(len(ks), bool)
            on[inside] = any_[ij[inside, 0], ij[inside, 1]]
            first = 2 if not on[0] and on[1:3].any() else 0   # the wall's own foot may hide the first cell or two
            bad = np.flatnonzero(~on[first:] & ~np.r_[on[first + 1:], False])   # two cells running with no floor
            fd[j] = ((bad[0] + first) if len(bad) else len(ks)) * CELL
        return Face("", "", s.id, (float(a[0]), float(a[1])), (float(b[0]), float(b[1])),
                    (float(into[0]), float(into[1])), zf, float(length), height, height >= 1.6, is_low, relief,
                    us, depth, fd, top, bands, openings, back)

    def _floor_under(self, s, xy, lo2, any_, z):
        i, j = self.cell(xy) - lo2
        if 0 <= i < any_.shape[0] and 0 <= j < any_.shape[1] and any_[i, j]:
            near = s.zs[(np.abs(s.ij[:, 0] - (i + lo2[0])) <= 2) & (np.abs(s.ij[:, 1] - (j + lo2[1])) <= 2)]
            if len(near):
                return float(np.median(near))
        return z

    # ---- what the plan gives ----
    def face(self, name: str) -> Face:
        f = next((f for f in self.faces if name in (f.label, f.id)), None)
        if f is None:
            raise KeyError(name)
        return f

    def to_json(self) -> dict:
        return dict(counts=self.counts, said=self.said, surfaces=[s.to_json(self) for s in self.surfaces],
                    faces=[f.to_json() for f in self.faces])
