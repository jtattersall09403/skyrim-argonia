"""Meshes cut to a stated error. A mesh here is P (corners, metres), U (texture places) and J (triangles, by corner)."""
from __future__ import annotations

import ctypes
from pathlib import Path

import numpy as np
from numba import njit
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

LIB = Path.home() / ".argonia" / "tools" / "meshoptimizer" / "libmeshopt.so"
SPARSE, ABSOLUTE, PRUNE = 2, 4, 8          # meshoptimizer's simplify options
_cut = None


def simplify(P, U, J, error: float, texture: float = 0.02):
    """Fewer triangles over the same corners, none farther than `error` metres off; `texture` weighs a slip of the picture."""
    global _cut
    if not len(J):
        return J
    if _cut is None:
        def arr(t):
            return np.ctypeslib.ndpointer(t, flags="C")
        _cut = ctypes.CDLL(str(LIB)).meshopt_simplifyWithAttributes
        _cut.restype = ctypes.c_size_t
        _cut.argtypes = [arr(np.uint32), arr(np.uint32), ctypes.c_size_t, arr(np.float32), ctypes.c_size_t, ctypes.c_size_t,
                         arr(np.float32), ctypes.c_size_t, arr(np.float32), ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t,
                         ctypes.c_float, ctypes.c_uint, ctypes.POINTER(ctypes.c_float)]
    P, A = np.ascontiguousarray(P, np.float32), np.ascontiguousarray(U, np.float32)
    flat = np.ascontiguousarray(J.ravel(), np.uint32)
    out = np.empty_like(flat)
    n = _cut(out, flat, len(flat), P, len(P), 12, A, 8, np.full(2, texture, np.float32), 2, None, 0, error,
             SPARSE | ABSOLUTE | PRUNE, ctypes.byref(ctypes.c_float()))
    return out[:n].reshape(-1, 3).astype(np.int64)


def welded(P, places: int = 4):
    """Each corner's number once corners at one spot are one."""
    return np.unique(np.round(P, places), axis=0, return_inverse=True)[1].ravel()


def parts(P, J):
    """The number of the separate part each triangle belongs to."""
    W = welded(P)[J]
    n = int(W.max()) + 1
    a, b = np.r_[W[:, 0], W[:, 1]], np.r_[W[:, 1], W[:, 2]]
    return connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False)[1][W[:, 0]]


def face(P, J):
    """Each triangle's normal and area."""
    T = np.asarray(P, float)[J]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a = np.linalg.norm(n, axis=1)
    return n / np.maximum(a, 1e-14)[:, None], a / 2


@njit(cache=True)
def _spread(beside, shift, n):
    off, seen, stack = np.zeros((n, 2), np.int64), np.zeros(n, np.bool_), np.empty(n, np.int64)
    for r in range(n):
        if seen[r]:
            continue
        seen[r], k, stack[0] = True, 1, r
        while k:
            k -= 1
            a = stack[k]
            for e in range(3):
                b = beside[a, e]
                if b >= 0 and not seen[b]:
                    seen[b], stack[k] = True, b
                    off[b] = off[a] + shift[a, e]
                    k += 1
    return off


def unwrap(P, U, I):
    """The kit's export moves each triangle's texture by whole repeats. Neighbours are brought back onto one sheet, then
    corners at one spot and one texture place become one."""
    W, T, n = welded(P)[I], U[I].astype("f8"), len(I)
    edge = np.stack([W, np.roll(W, -1, 1)], -1).reshape(-1, 2)
    ends = np.stack([T, np.roll(T, -1, 1)], 2).reshape(-1, 2, 2)
    back = edge[:, 0] > edge[:, 1]
    edge[back], ends[back] = edge[back, ::-1], ends[back, ::-1]
    key = edge[:, 0].astype(np.int64) * (W.max() + 1) + edge[:, 1]
    o = np.argsort(key, kind="stable")
    j = np.flatnonzero(key[o][1:] == key[o][:-1])
    x, y = o[j], o[j + 1]
    d = ends[x] - ends[y]
    r = np.round(d[:, 0])
    ok = np.abs(d - r[:, None]).max((1, 2)) < .02
    x, y, r = x[ok], y[ok], r[ok].astype(np.int64)
    beside, shift = np.full((n, 3), -1, np.int64), np.zeros((n, 3, 2), np.int64)
    beside[x // 3, x % 3], shift[x // 3, x % 3] = y // 3, r
    beside[y // 3, y % 3], shift[y // 3, y % 3] = x // 3, -r
    T = T + _spread(beside, shift, n)[:, None]
    V = np.column_stack([W.ravel(), np.round(T.reshape(-1, 2), 3)])
    _, f, i = np.unique(V, axis=0, return_index=True, return_inverse=True)
    return P[I].reshape(-1, 3)[f], T.reshape(-1, 2)[f].astype("f4"), i.reshape(-1, 3)


def normals(P, I, crease: float = 40):
    """A normal a triangle corner, smooth across edges flatter than `crease` degrees."""
    T = P[I]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    u = n / np.maximum(np.linalg.norm(n, axis=1), 1e-14)[:, None]
    W, f = welded(P)[I].ravel(), np.repeat(np.arange(len(I)), 3)
    o = np.argsort(W, kind="stable")
    W, f, N, c = W[o], f[o], np.zeros((len(W), 3)), np.cos(np.radians(crease))
    start = np.flatnonzero(np.r_[True, W[1:] != W[:-1]])
    size = np.diff(np.r_[start, len(W)])
    for k in np.unique(size):
        q = start[size == k][:, None] + np.arange(k)
        F = f[q]
        near = np.einsum("gid,gjd->gij", u[F], u[F]) > c
        N[q] = np.einsum("gij,gjd->gid", near, n[F])
    R = np.empty_like(N)
    R[o] = N
    return R / np.maximum(np.linalg.norm(R, axis=1), 1e-14)[:, None]


def finish(P, U, I):
    """Ready to write: P, U, N, I with corners shared, each triangle's texture near nought so half floats stay sharp."""
    T = U[I]
    T = T - np.floor(T.min(1, keepdims=True))
    V = np.column_stack([P[I].reshape(-1, 3), T.reshape(-1, 2), np.round(normals(P, I), 3)]).astype("f4")
    v, i = np.unique(V, axis=0, return_inverse=True)
    return v[:, :3], v[:, 3:5], v[:, 5:], i.reshape(-1, 3)


# ---- by shape alone ------------------------------------------------------------------------------------------------

@njit(cache=True)
def _lay(P, T, TU, N, A, start, item, K, n):
    """Each new triangle takes the flat texture of the old one it lies along: of those at its corners, the largest that
    faces its way. `off`: how far that texture misses the picture its corners had."""
    out, fine, off = np.zeros((len(K), 3, 2)), np.ones(len(K), np.bool_), np.zeros(len(K))
    for k in range(len(K)):
        best, score = -1, -9.
        for c in range(3):
            v = K[k, c]
            for q in range(start[v], start[v + 1]):
                t = item[q]
                if A[t] < 1e-9:
                    continue
                dot = N[t, 0] * n[k, 0] + N[t, 1] * n[k, 1] + N[t, 2] * n[k, 2]
                z = min(dot, .95) * 4 + min(A[t], 1.) * (dot > .9)
                if z > score:
                    score, best = z, t
        if best < 0:
            fine[k] = False
            continue
        a = T[best, 0]
        e, f = T[best, 1] - a, T[best, 2] - a
        ee, ff, ef = (e * e).sum(), (f * f).sum(), (e * f).sum()
        D = ee * ff - ef * ef
        for c in range(3):
            v = K[k, c]
            w = P[v] - a
            we, wf = (w * e).sum(), (w * f).sum()
            x, y = (ff * we - ef * wf) / D, (ee * wf - ef * we) / D
            for i in range(2):
                out[k, c, i] = TU[best, 0, i] + x * (TU[best, 1, i] - TU[best, 0, i]) + y * (TU[best, 2, i] - TU[best, 0, i])
            near, met = 9., False
            for q in range(start[v], start[v + 1]):
                t = item[q]
                if A[t] < 1e-9 or N[t, 0] * n[k, 0] + N[t, 1] * n[k, 1] + N[t, 2] * n[k, 2] < .85:
                    continue
                for j in range(3):
                    if (T[t, j, 0] - P[v, 0]) ** 2 + (T[t, j, 1] - P[v, 1]) ** 2 + (T[t, j, 2] - P[v, 2]) ** 2 < 1e-7:
                        met = True
                        du, dv = out[k, c, 0] - TU[t, j, 0], out[k, c, 1] - TU[t, j, 1]
                        near = min(near, max(abs(du - round(du)), abs(dv - round(dv))))
            if met:
                off[k] = max(off[k], near)
    return out, fine, off


def by_shape(P, U, J, part, error: float):
    """Cut by shape alone, texture seams ignored, then every new face given its texture back. Returns corners, a texture
    place a triangle corner, triangles, each triangle's part, and the parts whose texture does not lie flat (cut those with
    their seams instead)."""
    W, g = np.unique(np.round(P, 3), axis=0, return_inverse=True)      # a crack of a millimetre is no edge
    g = g.ravel()[J]
    k = (g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])
    g, J, part = g[k], J[k], part[k]
    K = simplify(W, np.zeros((len(W), 2)), g, error, 0.)
    if not len(K):
        return W, np.zeros((0, 3, 2)), K, np.zeros(0, int), []
    own = np.zeros(len(W), int)
    own[g.ravel()] = np.repeat(part, 3)
    n, a = face(W, g)
    o = np.argsort(g.ravel(), kind="stable")
    start = np.searchsorted(g.ravel()[o], np.arange(len(W) + 1))
    uv, ok, off = _lay(W.astype(float), P[J].astype(float), U[J].astype(float), n, a, start, o // 3, K, face(W, K)[0])
    c = own[K[:, 0]]
    return W, uv, K, c, np.unique(c[~ok | (off > .03)])


@njit(cache=True)
def _still_seen(A, n, part, C, m, start, tol):
    out = np.zeros(len(A), np.bool_)
    for k in range(len(A)):
        for q in range(start[part[k]], start[part[k] + 1]):
            if n[k, 0] * m[q, 0] + n[k, 1] * m[q, 1] + n[k, 2] * m[q, 2] < .6:
                continue
            if abs((C[q, 0] - A[k, 0]) * n[k, 0] + (C[q, 1] - A[k, 1]) * n[k, 1] + (C[q, 2] - A[k, 2]) * n[k, 2]) < tol:
                out[k] = True
                break
    return out


def rim(P, J, part, n: int):
    """Metres of open edge of each part: what a fit that tore it, or lost a face, adds to."""
    W = welded(P, 3)[J]
    e = np.stack([W, np.roll(W, -1, 1)], -1).reshape(-1, 2)
    T = np.asarray(P, float)[J]
    long = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).ravel()
    m = int(W.max()) + 1
    key = e.min(1) * m + e.max(1)
    turn = np.where(e[:, 0] < e[:, 1], 1, -1)
    _, first, k = np.unique(key, return_index=True, return_inverse=True)
    return np.bincount(np.repeat(part, 3)[first], long[first] * (np.bincount(k.ravel(), turn) != 0), n)


def still_seen(W, F, part_new, P, J, part, lit, error: float, n: int):
    """Of new faces, all but those that lie along an old face nothing sees and along none that something sees: the back
    of a stone goes once the stone is a plain block. A face that lies along neither (a corner cut across) stays."""
    if not len(F) or not lit.any():
        return np.zeros(len(F), bool)
    n_, area = face(W, F)

    def along(q):
        J_, part_ = J[q], part[q]
        o = np.argsort(part_, kind="stable")
        J_, part_ = J_[o], part_[o]
        return _still_seen(W[F].astype(float).mean(1), n_, part_new.astype(np.int64), P[J_].astype(float).mean(1), face(P, J_)[0],
                           np.searchsorted(part_, np.arange(n + 1)), 2 * error + .01)
    ok = along(lit)
    if not lit.all():
        ok |= ~along(~lit)
    else:
        ok[:] = True
    # a narrow face between two that stay (the worn edge of a step) stays with them, or the edge would open
    e = np.sort(np.stack([(g := welded(W)[F]), np.roll(g, -1, 1)], -1), 2).reshape(-1, 2)
    e = np.unique(e, axis=0, return_inverse=True)[1].ravel().reshape(-1, 3)
    for _ in range(2):
        held = np.zeros(e.max() + 1, bool)
        held[e[ok]] = True
        m = held[e].sum(1)
        ok = ok | (m > 1) | ((m > 0) & (area < .012))
    return ok


def thinness(P, J, part, n: int):
    """Each part's least thickness: a cloth or a sheet is never cut by shape, which would eat its edge."""
    o = np.argsort(part, kind="stable")
    at, r = np.searchsorted(part[o], np.arange(n + 1)), np.zeros(n)
    for k in range(n):
        x = P[J[o[at[k]:at[k + 1]]].ravel()]
        if len(x) > 3:
            x = x - x.mean(0)
            r[k] = np.ptp(x @ np.linalg.eigh(x.T @ x)[1], axis=0).min()
    return r


def face_side(P, J, part, n: int):
    """The faces on one side of each hung cloth: a flat closed sheet shows two, a hair apart."""
    N, area = face(P, J)
    keep = np.ones(len(J), bool)
    for k in range(n):
        q = np.flatnonzero(part == k)
        if len(q) < 2:
            continue
        x = P[J[q].ravel()].astype(float)
        side = N[q] @ np.linalg.eigh(np.cov(x.T))[1][:, 0] > 0
        if .4 < area[q][side].sum() / max(area[q].sum(), 1e-12) < .6:
            keep[q] = side
    return keep


# ---- leaves --------------------------------------------------------------------------------------------------------

def one_side(P, T):
    """One side of a thin closed leaf: its faces joined over every edge that is not the rim, where two sides meet back to
    back."""
    g, (n, a) = welded(P)[T], face(P, T)
    e = np.sort(np.stack([g, np.roll(g, -1, 1)], -1).reshape(-1, 2), 1)
    f, o = np.repeat(np.arange(len(T)), 3), np.lexsort(e.T)
    e, f = e[o], f[o]
    k = np.flatnonzero((e[1:] == e[:-1]).all(1))
    i, j = f[k], f[k + 1]
    ok = (n[i] * n[j]).sum(1) > -.3
    side = connected_components(coo_matrix((np.ones(ok.sum()), (i[ok], j[ok])), (len(T),) * 2), directed=False)[1]
    area = np.bincount(side, a)
    return T[side == area.argmax()] if area.max() < .8 * area.sum() else T


def leaves(P, U, J):
    """Every leaf made as a thin closed solid becomes one six-cornered face over the same outline, its picture laid flat at
    the same size (drawn from both sides by its shader)."""
    part, keep, NP, NU, NJ, q = parts(P, J), [], [], [], [], len(P)
    rate = np.median(np.linalg.norm(U[J[:, 1]] - U[J[:, 0]], axis=1) / np.maximum(np.linalg.norm(P[J[:, 1]] - P[J[:, 0]], axis=1), 1e-6))
    for k in range(part.max() + 1):
        T = J[part == k]
        x = P[T].reshape(-1, 3)
        c = x.mean(0)
        v = np.linalg.svd(x - c, full_matrices=False)[2]
        if np.ptp((x - c) @ v[0]) > .75 or len(T) > 100:       # a stem or a matted sheet, no single leaf
            keep.append(T)
            continue
        w = np.unique(np.round(P[one_side(P, T)].reshape(-1, 3), 4), axis=0)
        h = (w - c) @ v[:2].T
        left = h[:, 0] <= (h[:, 0].min() + h[:, 0].max()) / 2
        y = h[:, 1]
        ring = [h[:, 0].argmin(), *(np.flatnonzero(z)[pick(y[z])] for z, pick in ((left, np.argmax), (~left, np.argmax))),
                h[:, 0].argmax(), *(np.flatnonzero(z)[pick(y[z])] for z, pick in ((~left, np.argmin), (left, np.argmin)))]
        NP.append(c + (w[ring] - c) * 1.08)
        NU.append(h[ring] * rate + .5)
        NJ.append(np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]) + q)
        q += 6
    return (np.concatenate([P, *NP]).astype("f4"), np.concatenate([U, *NU]).astype("f4"),
            np.concatenate([*keep, *NJ]) if keep or NJ else J[:0])
