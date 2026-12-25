"""The placing modules' inner loops, in C (fast.c), each beside the numpy lines it stands for.

A room's shell is half a million triangles sampled every few centimetres, and numpy makes a dozen arrays of every one of those
points. The C does the same sums on one point at a time: the same bits, held together by tools/tests/test_placing_fast.py. It is
compiled once a version, by the compiler the kit's own walking check is built with; without one the numpy lines run."""
from __future__ import annotations

import ctypes
import functools
import hashlib
import os
import subprocess
from pathlib import Path

import numpy as np

SOURCE = Path(__file__).with_name("fast.c")
KEPT = Path.home() / ".argonia" / "cache" / "placing" / "fast"
FLAGS = ("-O3", "-march=native", "-fno-math-errno", "-ffp-contract=off", "-shared", "-fPIC")


@functools.lru_cache(maxsize=1)
def lib():
    """The compiled loops, or None where nothing here can compile them."""
    if os.environ.get("PLACING_NO_C"):
        return None
    cpu = next((x for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith("flags")), "") if Path("/proc/cpuinfo").exists() else ""
    so = KEPT / f"{hashlib.sha1(SOURCE.read_bytes() + repr(FLAGS).encode() + cpu.encode()).hexdigest()[:16]}.so"
    if not so.exists():
        so.parent.mkdir(parents=True, exist_ok=True)
        tmp = so.with_suffix(f".{os.getpid()}.tmp")
        try:
            subprocess.run(["gcc", *FLAGS, str(SOURCE), "-o", str(tmp), "-lm"], check=True, capture_output=True)
        except (OSError, subprocess.CalledProcessError):
            return None
        os.replace(tmp, so)
    got = ctypes.CDLL(str(so))
    L, P, F, D = ctypes.c_long, ctypes.c_void_p, ctypes.c_float, ctypes.c_double
    for t, c in (("float", F), ("double", D)):
        f = getattr(got, f"count_{t}")
        f.argtypes, f.restype = [P, L, c], L
        f = getattr(got, f"points_{t}")
        f.argtypes, f.restype = [P, L, c, P], None
    got.fill.argtypes, got.fill.restype = [P, L, F, P, F, P, L, L, L], ctypes.c_int
    got.tops.argtypes, got.tops.restype = [P, L, F, P, F, L, L, P, P, L], L
    N = ctypes.c_int
    got.near_count.argtypes, got.near_count.restype = [P, P, L, P, D, P, N, P], None
    got.near_fill.argtypes, got.near_fill.restype = [P, P, L, P, D, P, N, P, P, P, P], L
    got.near_ask.argtypes, got.near_ask.restype = [P, P, P, D, P, P, P, P, L, P, ctypes.c_int32, P, P, N, P], L
    got.inside.argtypes, got.inside.restype = [P, L, P, P, P, P, L, D, P], None
    got.lowest.argtypes, got.lowest.restype = [P, L, D, D, D, D, P, P, P], None
    got.fits.argtypes, got.fits.restype = [P, L, L, P, L, L, P], L
    return got


def fits(bad: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Every place (i, j) the mask can stand on the board with none of its cells on a bad one, in rows: (n, 2)."""
    from .shelving import fftconvolve
    c = lib()
    if c is None:
        return np.argwhere(fftconvolve(np.asarray(bad, float), mask[::-1, ::-1].astype(float), mode="valid") < 0.5)
    bad, mask = np.ascontiguousarray(bad, np.uint8), np.ascontiguousarray(mask, np.uint8)
    out = np.empty((max(bad.shape[0] - mask.shape[0] + 1, 0) * max(bad.shape[1] - mask.shape[1] + 1, 0), 2), np.int64)
    return out[:c.fits(bad.ctypes.data, *bad.shape, mask.ctypes.data, *mask.shape, out.ctypes.data)].copy()


def points(tri: np.ndarray, step: float) -> np.ndarray:
    """Every point geom.in_parts gives of these triangles, in its order: (n, 3)."""
    from .geom import in_parts
    tri = np.asarray(tri)
    c = lib()
    if c is None or tri.dtype not in (np.float32, np.float64):
        return np.concatenate([np.zeros((0, 3), tri.dtype), *(p.reshape(-1, 3) for _, p in in_parts(tri, step))])
    tri, kind = np.ascontiguousarray(tri), "float" if tri.dtype == np.float32 else "double"
    out = np.empty((getattr(c, f"count_{kind}")(tri.ctypes.data, len(tri), step), 3), tri.dtype)
    getattr(c, f"points_{kind}")(tri.ctypes.data, len(tri), step, out.ctypes.data)
    return out


def fill(grid, tri: np.ndarray, lo, cell: float, step: float = 0.03) -> None:
    """survey.Grid.fill of every point of these triangles (float32)."""
    from .geom import in_parts
    c = lib()
    if c is None:
        for _, pts in in_parts(tri, step):
            grid.fill(np.floor((pts.reshape(-1, 3) - lo) / cell).astype(int))
        return
    tri, lo = np.ascontiguousarray(tri, "f"), np.ascontiguousarray(lo, "f")
    if c.fill(tri.ctypes.data, len(tri), step, lo.ctypes.data, cell, grid.bits.ctypes.data, *grid.shape):
        raise IndexError("a point of the room's fabric falls outside its own box")


def tops(tri: np.ndarray, lo, cell: float, shape: tuple, step: float = 0.03):
    """(cube, height): the highest point of these triangles (float32) in each cube of the grid, by cube and then height; a cube may
    come more than once, for in_parts' bunches are read one at a time."""
    from .geom import in_parts
    _nx, ny, nz = shape
    c = lib()
    if c is None:
        lins, zs = [np.zeros(0, np.int64)], [np.zeros(0, "f")]
        for _, pts in in_parts(tri, step):
            p = pts.reshape(-1, 3)
            q = np.floor((p - lo) / cell).astype(np.int64)
            lin = (q[:, 0] * ny + q[:, 1]) * nz + q[:, 2]
            order = np.lexsort((p[:, 2], lin))
            lin, z = lin[order], p[order, 2]
            last = np.r_[lin[1:] != lin[:-1], True]   # the highest point in each grid cube
            lins.append(lin[last])
            zs.append(z[last])
        lin, z = np.concatenate(lins), np.concatenate(zs)
    else:
        tri, lo = np.ascontiguousarray(tri, "f"), np.ascontiguousarray(lo, "f")
        room = max(1024, 4 * len(tri))
        while True:
            lin, z = np.empty(room, np.int64), np.empty(room, "f")
            n = c.tops(tri.ctypes.data, len(tri), step, lo.ctypes.data, cell, ny, nz, lin.ctypes.data, z.ctypes.data, room)
            if n >= 0:
                break
            room *= 4
        lin, z = lin[:n], z[:n]
    order = np.lexsort((z, lin))
    return lin[order], z[order]


def lowest(tri: np.ndarray, step: float, z0: float, z1: float, cell: float, at, low: np.ndarray) -> None:
    """The lowest of these triangles' points between two heights over each cell of a plan whose first cell is `at`, where it is under what `low` has."""
    c = lib()
    if c is None:
        q = points(tri, step)
        q = q[(q[:, 2] > z0) & (q[:, 2] < z1)]
        ij = np.floor(q[:, :2] / cell).astype(int) - at
        ok = ((ij >= 0) & (ij < low.shape)).all(1)
        np.minimum.at(low, tuple(ij[ok].T), q[ok, 2])
        return
    tri, at, n = np.ascontiguousarray(tri, float), np.array(at, np.int64), np.array(low.shape, np.int64)
    c.lowest(tri.ctypes.data, len(tri), step, z0, z1, cell, at.ctypes.data, n.ctypes.data, low.ctypes.data)


def inside(p: np.ndarray, c, h, R, reach, skin: float = 0.0) -> np.ndarray:
    """Which points are in a box: `c` the boxes' middles, `h` their half sizes, `R` their turns, `reach` how far each goes along the room's axes."""
    p, out, C = np.ascontiguousarray(p, float).reshape(-1, 3), np.zeros(len(p), np.uint8), lib()
    if C is not None and len(p) and len(c):
        c, h, R, reach = (np.ascontiguousarray(x, float) for x in (c, h, R, reach))
        C.inside(p.ctypes.data, len(p), c.ctypes.data, h.ctypes.data, R.ctypes.data, reach.ctypes.data, len(c), skin, out.ctypes.data)
    elif len(p) and len(c):
        for n in np.flatnonzero(((c - reach <= p.max(0)) & (c + reach >= p.min(0))).all(1)):
            out |= (np.abs((p - c[n]) @ R[n]) <= h[n] - skin).all(1)
    return out.astype(bool)


def cells(c: np.ndarray) -> np.ndarray:
    """np.unique(c, axis=0) of whole-number cells (n, k): each row once, in order."""
    c = np.asarray(c)
    if not len(c):
        return c
    lo = c.min(0)
    n = c.max(0) - lo + 1
    if float(np.prod(n.astype(float))) > 2 ** 62:
        return np.unique(c, axis=0)
    key = np.zeros(len(c), np.int64)
    for k in range(c.shape[1]):
        key = key * int(n[k]) + (c[:, k] - lo[k])
    size = int(np.prod(n.astype(object)))
    if size <= 64 * len(c) + 4096:       # a mark a cell is quicker than a sort
        seen = np.zeros(size, bool)
        seen[key] = True
        key = np.flatnonzero(seen)
    else:
        key = np.unique(key)
    out = np.empty((len(key), c.shape[1]), c.dtype)
    for k in range(c.shape[1] - 1, -1, -1):
        key, out[:, k] = np.divmod(key, int(n[k]))
    return out + lo


class Near:
    """Triangles found by where they lie: which of them, by their own boxes, reach into a box."""

    MANY = 27        # a triangle over more cells than these is asked of every time

    def __init__(self, tri: np.ndarray, cell: float = 1.0):
        a, b, c = (np.asarray(tri[:, k], float) for k in range(3))
        self.lo, self.hi = (np.ascontiguousarray(f(f(a, b), c)) for f in (np.minimum, np.maximum))
        self.c = lib() if len(self.lo) else None
        if self.c is None:
            return
        self.cell, self.org = cell, self.lo.min(0)
        self.shape = np.floor((self.hi.max(0) - self.org) / cell).astype(np.int64) + 1
        n, at = len(self.lo), lambda x: x.ctypes.data
        self.start = np.zeros(int(self.shape.prod()) + 1, np.int64)
        self.c.near_count(at(self.lo), at(self.hi), n, at(self.org), cell, at(self.shape), self.MANY, at(self.start))
        self.start = np.cumsum(self.start)
        self.ids, big, to = np.empty(int(self.start[-1]), np.int32), np.empty(n, np.int32), self.start.copy()
        self.big = big[:self.c.near_fill(at(self.lo), at(self.hi), n, at(self.org), cell, at(self.shape), self.MANY, at(self.start), at(to), at(self.ids), at(big))].copy()
        self.seen, self.now, self.out = np.zeros(n, np.int32), 0, np.empty(n, np.int64)

    def ask(self, lo, hi, strict: bool = False) -> np.ndarray:
        """The triangles whose own boxes reach into the box lo..hi, in order; `strict`: one that only touches it does not."""
        lo, hi = np.array(lo, float), np.array(hi, float)
        if self.c is None:
            on = ((self.hi > lo) & (self.lo < hi)) if strict else ((self.hi >= lo) & (self.lo <= hi))
            return np.flatnonzero(on.all(1))
        self.now += 1
        at = lambda x: x.ctypes.data    # noqa: E731
        n = self.c.near_ask(at(self.lo), at(self.hi), at(self.org), self.cell, at(self.shape), at(self.start), at(self.ids), at(self.big), len(self.big),
                            at(self.seen), self.now, at(lo), at(hi), strict, at(self.out))
        return np.sort(self.out[:n])
