"""The navmesh's L1 checks, over a built box (`<out>/in` the inputs, `<out>/navm` and `navi.json` the records).

    heights   every vertex within TOLERANCE_Z of the ground under it (the LAND's two triangulations of the quad
              bound it), or of the water surface; the triangles' centroids measured the same way (reported)
    degenerate  no triangle with zero area in plan (a repeated corner, or three corners on one line): the engine
              locates actors on the navmesh in plan, and a zero-area triangle has no inside and no normal
    links     every edge link has its reverse (the neighbour's triangle links back to this one), lands on a
              triangle that exists, and its two edges share both ends in plan
    islands   the walkable components across cells (triangle neighbours and edge links): every one apart from the
              largest is an island; the count, and each larger than ISLAND_REPORT_M2, are listed
    navi      the NAVI lists every NAVM once and nothing else; each entry's edge links are its NVNM's neighbour
              navmeshes, its location the vertex mean, its pathing cell the NVNM's
    placed    the placed references fed (those whose collision triangles reached the voxeliser) equal the collidable
              ones (those whose base's mesh has solid collision), no mesh unread, and the navmesh has a hole where
              the probed ones that stand taller than an actor are (the share, against Skyrim's own)
    road      the painted road samples inside the box (dry ones) that lie on a triangle: the share (measured)
    coverage  the same for every dry sample whose ground slope is within the walkable angle (measured)
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.navmesh import nvnm, params, stitch
from tools.navmesh import world as su
from tools.navmesh.esm import subrecords
from tools.navmesh.memo import Memo, code_key, defs_key


class Rasters:
    def __init__(self, d: Path):
        g = json.loads((d / "grid.json").read_text())
        self.g = g
        shape = (g["rows"], g["cols"])
        self.h = np.memmap(d / "height.f32", np.float32, "r", shape=shape)
        self.w = np.memmap(d / "water.f32", np.float32, "r", shape=shape)
        self.f = np.memmap(d / "flags.u8", np.uint8, "r", shape=shape)
        obj = d / "objects.f32"  # the placed objects' collision triangles (inputs.py), 3 corners each
        self.tris = np.fromfile(obj, np.float32).reshape(-1, 3, 3).astype(np.float64) if obj.exists() else None
        # the province's placed scatter (placed.write_rows) only stands in the way: no vertex stands on it, so its
        # triangles are not read here; its probe points are (a point on each sampled tall thing's collision)
        probe = d / "objects" / "probe.npy"
        self.probe = np.load(probe) if probe.exists() else np.zeros((0, 4))

    def tris_key(self, x: int, y: int, pad: float) -> bytes:
        """The digest of the object triangles whose plan box, grown by `pad`, meets cell (x, y): all `top_dist` can
        read for that cell's vertices, so a deck laid elsewhere leaves the cell's memo standing."""
        if self.tris is None or not len(self.tris):
            return b"-"
        if not hasattr(self, "_cells"):
            lo = np.floor((self.tris[:, :, :2].min(axis=1) - pad) / su.CELL_UNITS).astype(int)
            hi = np.floor((self.tris[:, :, :2].max(axis=1) + pad) / su.CELL_UNITS).astype(int)
            self._cells = {}
            for i in range(len(self.tris)):
                for cx in range(lo[i, 0], hi[i, 0] + 1):
                    for cy in range(lo[i, 1], hi[i, 1] + 1):
                        self._cells.setdefault((cx, cy), []).append(i)
        idx = self._cells.get((x, y))
        return hashlib.sha256(self.tris[idx].tobytes()).digest() if idx else b"-"

    def top_dist(self, x, y, z, margin: float):
        """|z - the nearest placed-collision surface| at (x, y), over every object triangle that holds the point in
        plan (its edges grown by `margin`; the plane carried on past them), else inf: a vertex on a porch, a deck or
        a stair stands on that object, not the ground."""
        x, y, z = (np.asarray(a, np.float64) for a in (x, y, z))
        d = np.full(x.shape, np.inf)
        if self.tris is None or not len(x):
            return d
        t = self.tris
        lo, hi = t[:, :, :2].min(axis=1) - margin, t[:, :, :2].max(axis=1) + margin
        t = t[(hi[:, 0] >= x.min()) & (lo[:, 0] <= x.max()) & (hi[:, 1] >= y.min()) & (lo[:, 1] <= y.max())]
        if not len(t):
            return d
        a, b, c = t[:, 0], t[:, 1], t[:, 2]
        den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        ok = np.abs(den) > 1e-6
        a, b, c, den = a[ok], b[ok], c[ok], den[ok]
        sgn = np.sign(den)
        for s in range(0, len(x), 512):
            px, py = x[s:s + 512, None], y[s:s + 512, None]
            inside = np.ones((len(px), len(a)), bool)
            for u, w in ((a, b), (b, c), (c, a)):  # signed plan distance to each edge, inside positive
                ex, ey = w[:, 0] - u[:, 0], w[:, 1] - u[:, 1]
                ln = np.hypot(ex, ey) + 1e-12
                inside &= sgn * (ex * (py - u[:, 1]) - ey * (px - u[:, 0])) / ln >= -margin
            l1 = ((b[:, 1] - c[:, 1]) * (px - c[:, 0]) + (c[:, 0] - b[:, 0]) * (py - c[:, 1])) / den
            l2 = ((c[:, 1] - a[:, 1]) * (px - c[:, 0]) + (a[:, 0] - c[:, 0]) * (py - c[:, 1])) / den
            zs = l1 * a[:, 2] + l2 * b[:, 2] + (1 - l1 - l2) * c[:, 2]
            dz = np.where(inside, np.abs(z[s:s + 512, None] - zs), np.inf)
            d[s:s + 512] = dz.min(axis=1)
        return d

    def frac(self, x, y):
        g = self.g
        return (np.asarray(x, float) - g["x0"]) / g["step"], (g["ytop"] - np.asarray(y, float)) / g["step"]

    def ground_band(self, x, y):
        """(low, high) of the ground at (x, y) over the quad's two diagonal triangulations."""
        c, r = self.frac(x, y)
        c0 = np.clip(np.floor(c).astype(int), 0, self.g["cols"] - 2)
        r0 = np.clip(np.floor(r).astype(int), 0, self.g["rows"] - 2)
        u, v = c - c0, r - r0
        h = self.h
        a, b, cc, d = h[r0, c0], h[r0, c0 + 1], h[r0 + 1, c0], h[r0 + 1, c0 + 1]  # NW NE SW SE
        # diagonal NW-SE
        z1 = np.where(u >= v, a + u * (b - a) + v * (d - b), a + v * (cc - a) + u * (d - cc))
        # diagonal NE-SW
        z2 = np.where(u + v <= 1, a + u * (b - a) + v * (cc - a), d + (1 - u) * (cc - d) + (1 - v) * (b - d))
        return np.minimum(z1, z2), np.maximum(z1, z2)

    def water_at(self, x, y):
        c, r = self.frac(x, y)
        return self.w[np.clip(np.rint(r).astype(int), 0, self.g["rows"] - 1), np.clip(np.rint(c).astype(int), 0, self.g["cols"] - 1)]


def _dist_band(z, lo, hi):
    return np.maximum(np.maximum(lo - z, z - hi), 0.0)


class UF:
    def __init__(self):
        self.p = {}

    def find(self, a):
        p = self.p
        p.setdefault(a, a)
        while p[a] != a:
            p[a] = p[p[a]]
            a = p[a]
        return a

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def local_components(n: nvnm.Nvnm) -> np.ndarray:
    t = len(n.tris)
    lab = np.arange(t)

    def f(i):
        while lab[i] != i:
            lab[i] = lab[lab[i]]
            i = lab[i]
        return i
    for ti in range(t):
        fl = int(n.tris["flags"][ti])
        for k in range(3):
            e = int(n.tris["e"][ti][k])
            if e >= 0 and not fl & nvnm.EDGE_LINK[k]:
                a, b = f(ti), f(e)
                if a != b:
                    lab[max(a, b)] = min(a, b)
    return np.array([f(i) for i in range(t)])


def plan_area_m2(v: np.ndarray, tv: np.ndarray) -> np.ndarray:
    a, b, c = v[tv[:, 0]], v[tv[:, 1]], v[tv[:, 2]]
    cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    return np.abs(cr) / 2 / su.UNITS_PER_METRE ** 2


def degenerate_mask(v: np.ndarray, tv: np.ndarray) -> np.ndarray:
    """Triangles with zero area in plan: a corner repeated, or the three corners on one line."""
    a, b, c = v[tv[:, 0]], v[tv[:, 1]], v[tv[:, 2]]
    cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    return (tv[:, 0] == tv[:, 1]) | (tv[:, 1] == tv[:, 2]) | (tv[:, 0] == tv[:, 2]) | (cr == 0)


def covered(points: np.ndarray, v: np.ndarray, tv: np.ndarray) -> np.ndarray:
    """Which plan points lie in some triangle (edges included, 0.5 unit slack)."""
    if len(points) == 0 or len(tv) == 0:
        return np.zeros(len(points), bool)
    a, b, c = v[tv[:, 0], :2], v[tv[:, 1], :2], v[tv[:, 2], :2]
    out = np.zeros(len(points), bool)
    for s in range(0, len(points), 256):
        p = points[s:s + 256, None, :]

        def side(u, w):
            return (w[None, :, 0] - u[None, :, 0]) * (p[..., 1] - u[None, :, 1]) - (w[None, :, 1] - u[None, :, 1]) * (p[..., 0] - u[None, :, 0])
        e = -0.5 * 128
        out[s:s + 256] = ((side(a, b) >= e) & (side(b, c) >= e) & (side(c, a) >= e)).any(axis=1)
    return out


KIT_PAINT = Path(__file__).resolve().parents[2] / "out/newworld/plugin/refs/roadkit/paint.json"
KIT_UNDER = 3.0 * 70     # a road point this near a kit route's laid centre lies under that kit road's paving
_KIT: dict = {}


def _kit_tree():
    if "t" not in _KIT:
        from scipy.spatial import cKDTree
        pts = json.loads(KIT_PAINT.read_text())["points"] if KIT_PAINT.exists() else []
        _KIT["t"] = cKDTree(np.asarray(pts, np.float64)) if pts else None
    return _KIT["t"]


def mesh_z(q: np.ndarray, v: np.ndarray, tv: np.ndarray) -> float:
    """The navmesh's height at plan point q (the highest triangle holding it), else nan."""
    best = np.nan
    a, b, c = v[tv[:, 0]], v[tv[:, 1]], v[tv[:, 2]]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.abs(d) > 1e-9
    l1 = np.where(ok, ((b[:, 1] - c[:, 1]) * (q[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (q[1] - c[:, 1])) / np.where(ok, d, 1), -1)
    l2 = np.where(ok, ((c[:, 1] - a[:, 1]) * (q[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (q[1] - c[:, 1])) / np.where(ok, d, 1), -1)
    l3 = 1 - l1 - l2
    e = -0.02
    m = ok & (l1 >= e) & (l2 >= e) & (l3 >= e)
    if m.any():
        best = float((l1[m] * a[m, 2] + l2[m] * b[m, 2] + l3[m] * c[m, 2]).max())
    return best


def kit_walked(pts: np.ndarray, cov: np.ndarray, v: np.ndarray, tv: np.ndarray, ras) -> np.ndarray:
    """A painted road point the navmesh does not hold, lying under a kit road's paving, is judged by the kit road
    itself: it passes when the nearest point of that route's laid centre is on the navmesh at a placed surface's
    height (the paving's top), and fails when the kit road there cannot be walked."""
    out = cov.copy()
    tree = _kit_tree()
    if tree is None or out.all():
        return out
    for i in np.flatnonzero(~out):
        d, k = tree.query(pts[i])
        if d > KIT_UNDER:
            continue
        q = tree.data[k]
        z = mesh_z(q, v, tv)
        if np.isfinite(z) and np.isfinite(ras.top_dist(q[:1], q[1:2], np.array([z]), params.TOLERANCE_Z))[0] \
                and ras.top_dist(q[:1], q[1:2], np.array([z]), params.TOLERANCE_Z)[0] <= params.TOLERANCE_Z:
            out[i] = True
    return out


def ground_gap(v: np.ndarray, tv: np.ndarray, cx: int, cy: int, ras: "Rasters", step: float = 128.0) -> np.ndarray:
    """The navmesh's height minus the ground's on a grid over the cell, where a triangle covers it (0 between the
    quad's two triangulations, else the distance to the nearer, negative under): an actor walking a navmesh that
    lies under the land sinks into it (tools/navmesh/land_gap.py measures Skyrim's own)."""
    g = np.arange(step / 2, su.CELL_UNITS, step)
    px, py = (a.ravel() for a in np.meshgrid(cx * su.CELL_UNITS + g, cy * su.CELL_UNITS + g))
    t = v[tv]
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.abs(den) > 1e-9
    a, b, c, den = a[ok], b[ok], c[ok], den[ok]
    l1 = ((b[:, 1] - c[:, 1]) * (px[:, None] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (py[:, None] - c[:, 1])) / den
    l2 = ((c[:, 1] - a[:, 1]) * (px[:, None] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (py[:, None] - c[:, 1])) / den
    l3 = 1 - l1 - l2
    ins = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
    hit = ins.any(axis=1)
    if not hit.any():
        return np.zeros(0)
    zs = np.where(ins, l1 * a[:, 2] + l2 * b[:, 2] + l3 * c[:, 2], np.nan)[hit]
    lo, hi = ras.ground_band(px[hit], py[hit])
    k = np.nanargmin(np.abs(zs - ((lo + hi) / 2)[:, None]), axis=1)
    z = zs[np.arange(len(k)), k]
    gap = np.where(z < lo, z - lo, np.where(z > hi, z - hi, 0.0))
    return gap[np.abs(gap) <= 256]          # a navmesh on a placed object is not on the ground



def _cell(x: int, y: int, n, here: np.ndarray, ras: "Rasters", cos_max: float) -> dict:
    """One cell's part of the check: a pure function of its navmesh record and the rasters round it (memo.py)."""
    v = n.verts.astype(np.float64)
    tv = n.tris["v"].astype(int)
    stand = {"tall": [0, 0], "low": [0, 0]}
    if len(here):
        off = ~covered(here[:, :2], v, tv)
        for name, m in (("tall", here[:, 3] >= params.AGENT_HEIGHT), ("low", here[:, 3] < params.AGENT_HEIGHT)):
            stand[name][0] += int(m.sum())
            stand[name][1] += int((off & m).sum())
    bad = degenerate_mask(v, tv)
    lo, hi = ras.ground_band(v[:, 0], v[:, 1])
    dg = _dist_band(v[:, 2], lo, hi)
    wl = ras.water_at(v[:, 0], v[:, 1])
    dw = np.where(np.isfinite(wl), np.abs(v[:, 2] - wl), np.inf)
    d = np.minimum(np.minimum(dg, dw), ras.top_dist(v[:, 0], v[:, 1], v[:, 2], params.TOLERANCE_Z))
    cen = v[tv].mean(axis=1)
    clo, chi = ras.ground_band(cen[:, 0], cen[:, 1])
    slope_max, steep = 0.0, 0
    g = ((n.tris["flags"] & (nvnm.WATER | nvnm.PREFERRED)) == 0) & ~bad
    if g.any():
        a, b, c = v[tv[g, 0]], v[tv[g, 1]], v[tv[g, 2]]
        nrm = np.cross(b - a, c - a)
        cosz = np.abs(nrm[:, 2]) / np.linalg.norm(nrm, axis=1)
        slope_max = float(np.degrees(np.arccos(np.clip(cosz.min(), -1, 1))))
        steep = int((cosz < cos_max).sum())
    lks = []
    for ti in range(len(tv)):
        fl = int(n.tris["flags"][ti])
        for k in range(3):
            if fl & nvnm.EDGE_LINK[k]:
                lk = n.links[int(n.tris["e"][ti][k])]
                p, q = v[tv[ti, k], :2], v[tv[ti, (k + 1) % 3], :2]
                lks.append((ti, int(lk["navm"]) & 0xFFFFFF, int(lk["tri"]), tuple(sorted([tuple(p), tuple(q)]))))
    lab = local_components(n)
    ar = plan_area_m2(v, tv)
    comp: dict = defaultdict(float)
    for ti, l in enumerate(lab):
        comp[int(l)] += float(ar[ti])
    gx0, gy0 = su.cell_origin(x, y)
    c0 = int(round((gx0 - ras.g["x0"]) / ras.g["step"]))
    r0 = int(round((ras.g["ytop"] - gy0 - su.CELL_UNITS) / ras.g["step"]))
    Q = su.LAND_VERTS
    hh = np.asarray(ras.h[r0:r0 + Q, c0:c0 + Q], np.float64)
    ww = np.asarray(ras.w[r0:r0 + Q, c0:c0 + Q])
    ff = np.asarray(ras.f[r0:r0 + Q, c0:c0 + Q])
    gr, gc = np.gradient(hh, su.VERTEX_SPACING_UNITS)
    cosg = 1 / np.sqrt(1 + gr * gr + gc * gc)
    jj, ii = np.mgrid[0:Q, 0:Q]
    px, py = gx0 + ii * su.VERTEX_SPACING_UNITS, gy0 + su.CELL_UNITS - jj * su.VERTEX_SPACING_UNITS
    dry = ~np.isfinite(ww)
    inner = (ii >= 1) & (ii <= Q - 2) & (jj >= 1) & (jj <= Q - 2)  # away from the seams' half-voxel slack
    rm = (ff & 1).astype(bool) & dry & inner
    pts = np.stack([px[rm], py[rm]], axis=1).astype(np.float64)
    road = (len(pts), int(kit_walked(pts, covered(pts, v, tv), v, tv, ras).sum()))
    deg = np.degrees(np.arccos(np.clip(cosg, -1, 1)))
    walk = {}
    for name, lo_, hi_ in (("under_30", -1, 30), ("30_to_40", 30, 40), ("40_to_45", 40, params.MAX_SLOPE_DEG)):
        wm = dry & inner & (deg > lo_) & (deg <= hi_)
        pts = np.stack([px[wm], py[wm]], axis=1).astype(np.float64)
        walk[name] = (len(pts), int(covered(pts, v, tv).sum()))
    return {"tris": len(tv), "stand": stand, "degenerate": int(bad.sum()),
            "degenerate_at": [[x, y, int(ti)] for ti in np.nonzero(bad)[0][:10]],
            "vdev": d.astype(np.float32), "over": int((d > params.TOLERANCE_Z).sum()),
            "gap": ground_gap(v, tv, x, y, ras).astype(np.float32), "cdev": _dist_band(cen[:, 2], clo, chi).astype(np.float32),
            "slope_max": slope_max, "steep": steep, "links": lks, "comp": dict(comp), "lab": lab, "road": road, "walk": walk}

def cell_memo(out: Path) -> Memo:
    return Memo(out, "cells", defs_key(("tools.navmesh.checks", "_cell"), ("tools.navmesh.nvnm", "decode")),
                legacy=code_key("checks.py", "params.py", "nvnm.py", "world.py", "memo.py"))


def cell_keys(out: Path, ras: "Rasters", memo: Memo):
    """Each navmesh cell under `out` with its probes and its memo key (the older key beside it in memo.alt)."""
    pr = ras.probe
    pr_cell = np.floor(pr[:, :2] / su.CELL_UNITS).astype(int)
    objs = out / "in" / "objects.f32"   # the older key's part: the whole province's object triangles (rekey only)
    objs_key = hashlib.sha256(objs.read_bytes()).digest() if objs.exists() else b"-"
    for x, y, fk, n, rec in stitch.read_navm(out, raw=True):
        here = pr[(pr_cell[:, 0] == x) & (pr_cell[:, 1] == y)]
        gx0, gy0 = su.cell_origin(x, y)
        c0 = int(round((gx0 - ras.g["x0"]) / ras.g["step"]))
        r0 = int(round((ras.g["ytop"] - gy0 - su.CELL_UNITS) / ras.g["step"]))
        Q = su.LAND_VERTS
        win = (slice(max(r0 - 2, 0), r0 + Q + 2), slice(max(c0 - 2, 0), c0 + Q + 2))   # what the cell's part reads
        own = (rec, x, y, np.ascontiguousarray(ras.h[win]).tobytes(), np.ascontiguousarray(ras.w[win]).tobytes(),
               np.ascontiguousarray(ras.f[win]).tobytes(), here.tobytes())
        grid = (ras.g["x0"], ras.g["ytop"], ras.g["step"])
        k = memo.key(*own, ras.tris_key(x, y, 2 * params.TOLERANCE_Z), *grid, legacy_parts=(*own, objs_key, *grid))
        yield x, y, fk, n, rec, here, k


def rekey(out: Path) -> int:
    """Before a build changes the inputs under `out/in`: every check part kept under the older key, which hashes the
    whole province's objects as they stand now (the last green build's), is written back under its cell's own key,
    so a change of objects then misses only the cells it reaches. Returns the parts rekeyed."""
    if not (out / "in" / "grid.json").exists() or not (out / "navm").exists():
        return 0
    memo = cell_memo(out)
    if not memo.old or memo.legacy is None:
        return 0
    ras = Rasters(out / "in")
    n = 0
    for *_, k in cell_keys(out, ras, memo):
        if k in memo.old:
            memo.new[k] = memo.old[k]
        elif memo.alt.get(k) in memo.old:
            memo.new[k] = memo.old[memo.alt[k]]
            n += 1
    if n:
        memo.save()
    return n


def run(out: Path) -> dict:
    ras = Rasters(out / "in")
    box = ras.g["cells"]
    cos_max = math.cos(math.radians(params.MAX_SLOPE_DEG))
    vdev, cdev, gaps = [], [], []
    over = 0
    links = set()
    tri_count = {}
    seam_xy = {}
    comp_area: dict = defaultdict(float)
    uf = UF()
    navm_meta = {}
    road_n = road_in = 0
    walk = {"under_30": [0, 0], "30_to_40": [0, 0], "40_to_45": [0, 0]}
    max_slope_ground, steep_ground = 0.0, 0
    degenerate, degenerate_at = 0, []
    stand = {"tall": [0, 0], "low": [0, 0]}  # probes on a navmeshed cell, and those of them the navmesh leaves a hole for
    memo = cell_memo(out)
    for x, y, fk, n, rec, here, k in cell_keys(out, ras, memo):
        local = int(fk.split(":")[0], 16)
        c = memo.get(k, lambda: _cell(x, y, n, here, ras, cos_max))
        tri_count[local] = c["tris"]
        for name in ("tall", "low"):
            stand[name][0] += c["stand"][name][0]
            stand[name][1] += c["stand"][name][1]
        degenerate += c["degenerate"]
        degenerate_at += c["degenerate_at"][:10 - len(degenerate_at)]
        vdev.append(c["vdev"])
        gaps.append(c["gap"])
        over += c["over"]
        cdev.append(c["cdev"])
        max_slope_ground = max(max_slope_ground, c["slope_max"])
        steep_ground += c["steep"]
        for ti, other, otri, xy in c["links"]:
            links.add((local, ti, other, otri))
            seam_xy[(local, ti, other, otri)] = xy
        for l, ar in c["comp"].items():
            comp_area[(local, l)] += ar
        navm_meta[local] = (n, c["lab"])
        road_n += c["road"][0]
        road_in += c["road"][1]
        for name in walk:
            walk[name][0] += c["walk"][name][0]
            walk[name][1] += c["walk"][name][1]
    memo.save()
    # symmetry
    asym = [lk for lk in links if (lk[2], lk[3], lk[0], lk[1]) not in links]
    bad_target = [lk for lk in links if lk[2] not in tri_count or not 0 <= lk[3] < tri_count[lk[2]]]
    bad_geom = [lk for lk in links if (lk[2], lk[3], lk[0], lk[1]) in seam_xy
                and seam_xy[lk] != seam_xy[(lk[2], lk[3], lk[0], lk[1])]]
    # islands across cells
    for (a_, ti, b_, tj) in links:
        if b_ in navm_meta:
            uf.union((a_, int(navm_meta[a_][1][ti])), (b_, int(navm_meta[b_][1][tj])))
    area = defaultdict(float)
    for k, ar in comp_area.items():
        area[uf.find(k)] += ar
    comps = sorted(area.values(), reverse=True)
    islands = comps[1:]
    big = sorted([a for a in islands if a > params.ISLAND_REPORT_M2], reverse=True)
    # the NAVI
    navi = json.loads((out / "navi.json").read_text())
    rec = base64.b64decode(navi["navi"])
    nv = [p for s, p in subrecords(rec[24:]) if s == b"NVMI"]
    seen, navi_err = set(), []
    for b in nv:
        f = struct.unpack_from("<I", b)[0] & 0xFFFFFF
        cx, cy, cz = struct.unpack_from("<3f", b, 8)
        o = 24
        k = struct.unpack_from("<I", b, o)[0]
        el = {e & 0xFFFFFF for e in struct.unpack_from(f"<{k}I", b, o + 4)}
        if f in seen:
            navi_err.append(f"{f:06X} twice")
        seen.add(f)
        if f not in navm_meta:
            navi_err.append(f"{f:06X} has no NAVM")
            continue
        n = navm_meta[f][0]
        if el != {int(lk["navm"]) & 0xFFFFFF for lk in n.links}:
            navi_err.append(f"{f:06X}: edge links differ from its NVNM's")
        if not np.allclose(n.verts.mean(axis=0), [cx, cy, cz], atol=0.01):
            navi_err.append(f"{f:06X}: location is not the vertex mean")
        gy, gx = struct.unpack_from("<hh", b, len(b) - 4)
        if (gx, gy) != n.grid_xy:
            navi_err.append(f"{f:06X}: pathing cell {gx},{gy} is not the NVNM's {n.grid_xy}")
    missing = sorted(set(navm_meta) - seen)
    vd = np.concatenate(vdev) if vdev else np.zeros(0)
    gp = np.concatenate(gaps) if gaps else np.zeros(0)
    under = float((gp < -16).mean()) if len(gp) else 0.0
    cd = np.concatenate(cdev) if cdev else np.zeros(0)
    res = {
        "box": box, "navm": len(navm_meta), "triangles": int(sum(tri_count.values())), "vertices": int(len(vd)),
        "objects": int(ras.g.get("objects", 0)),
        "heights": {"tolerance": params.TOLERANCE_Z, "over": over, "vertex_max": round(float(vd.max()), 2) if len(vd) else 0,
                    "vertex_p99": round(float(np.percentile(vd, 99)), 2) if len(vd) else 0,
                    "centroid_p99": round(float(np.percentile(cd, 99)), 2) if len(cd) else 0,
                    "centroid_max": round(float(cd.max()), 2) if len(cd) else 0},
        "degenerate": {"count": degenerate, "first": degenerate_at},
        "land_gap": {"samples": int(len(gp)), "under_16": round(under, 4), "skyrim_under_16": params.SKYRIM_UNDER_16,
                     "p1": round(float(np.percentile(gp, 1)), 1) if len(gp) else 0},
        "links": {"count": len(links), "asymmetric": len(asym), "bad_target": len(bad_target), "bad_geometry": len(bad_geom)},
        "islands": {"components": len(comps), "main_m2": round(comps[0], 1) if comps else 0,
                    "islands": len(islands), "islands_m2": round(sum(islands), 1),
                    f"over_{params.ISLAND_REPORT_M2:g}_m2": len(big), "largest_m2": [round(a, 1) for a in big[:10]]},
        "navi": {"entries": len(nv), "missing": len(missing), "errors": navi_err[:10], "error_count": len(navi_err)},
        "road": {"samples": road_n, "on_navmesh": road_in, "share": round(road_in / road_n, 4) if road_n else None},
        "coverage": {k: {"samples": a, "on_navmesh": b, "share": round(b / a, 4) if a else None}
                     for k, (a, b) in walk.items()},
        "ground_triangles_steeper_than_walkable": steep_ground,
        "max_ground_slope_deg": round(max_slope_ground, 1),
    }
    pl = ras.g.get("placed")
    ok_placed = True
    if pl is not None:
        tall = stand["tall"]
        share = round(tall[1] / tall[0], 4) if tall[0] else None
        # every collidable reference is fed, none is lost to an unread mesh, a province's worth of references feeds
        # some, and the built navmesh has a hole where the tall ones stand (Skyrim's own share: params.HOLE_MIN)
        ok_placed = (pl["fed"] == pl["collidable"] and pl["unresolved"] == 0 and (pl["fed"] > 0 or pl["refs"] < params.PLACED_SOME)
                     and (share is None or tall[0] < 20 or share >= params.HOLE_MIN))
        res["placed"] = {**pl, "green": ok_placed, "hole_min": params.HOLE_MIN,
                         "stands_tall": {"probed": tall[0], "in_a_hole": tall[1], "share": share},
                         "stands_low": {"probed": stand["low"][0], "in_a_hole": stand["low"][1]}}
    res["green"] = (ok_placed and under <= params.SKYRIM_UNDER_16 and over == 0 and degenerate == 0 and not asym and not bad_target and not bad_geom and not missing and not navi_err)
    return res


def verify_esm(esm_path: Path, out: Path) -> dict:
    """The written plugin against the built records: every NAVM present once, its NVNM byte for byte as built once
    Mutagen's FormID mapping is undone (the plugin's own index replaces the contract's), and the NAVI's entries."""
    from tools.navmesh import esm as esm_mod
    masters = esm_mod.masters(esm_path)
    own = len(masters)  # the plugin's own index in its FormIDs

    def remap(b: bytes) -> bytes:
        n = nvnm.decode(b)
        if n.world >> 24 == stitch.SELF:
            n.world = (own << 24) | (n.world & 0xFFFFFF)
        for i in range(len(n.links)):
            f = int(n.links["navm"][i])
            if f >> 24 == stitch.SELF:
                n.links["navm"][i] = (own << 24) | (f & 0xFFFFFF)
        return nvnm.encode(n)

    want = {}
    for x, y, fk, n in stitch.read_navm(out):
        want[int(fk.split(":")[0], 16)] = remap(nvnm.encode(n))
    got, same, extra = set(), 0, 0
    navi_entries = 0
    for r in esm_mod.records(esm_path, {b"NAVM", b"NAVI"}):
        if r.sig == b"NAVI":
            navi_entries += sum(1 for s, _ in esm_mod.subrecords(r.data) if s == b"NVMI")
            continue
        local = r.fid & 0xFFFFFF
        if local not in want or local in got:
            extra += 1
            continue
        got.add(local)
        same += dict(esm_mod.subrecords(r.data))[b"NVNM"] == want[local]
    return {"masters": masters, "built": len(want), "in_esm": len(got), "identical": same, "extra": extra,
            "navi_entries": navi_entries, "green": same == len(want) == len(got) == navi_entries and not extra}
