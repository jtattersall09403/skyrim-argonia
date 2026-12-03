"""Rays against the pieces' real triangles (their converted models, or a test's registered mesh): the first face a
ray strikes, which piece it belongs to and the face's normal. What `flush` sets a piece against and what the nearest
free stand reads a line of sight by; never a box, unless the model cannot be read (then its box stands in, as
everywhere in the look)."""
from __future__ import annotations

import numpy as np

from tools.places.look import geom

_TRIS: dict = {}


def model_tris(model: str | None, lo=None, hi=None) -> np.ndarray:
    """(n, 3, 3) model-frame triangles: a registered mesh, the converted model, else its box (lo, hi) as stand-in."""
    from tools.places import shape
    k = str(model or "").lower()
    if k in shape._REG:
        return np.asarray(shape._REG[k], float)
    if k in _TRIS:
        return _TRIS[k]
    T = None
    if k and shape.REAL:
        from tools.places.look import outline
        T = outline.model_tris(k)
    if T is not None and len(T):
        _TRIS[k] = np.asarray(T, float)
        return _TRIS[k]
    if lo is not None and hi is not None:
        return shape.box_tris(lo, hi).reshape(-1, 3, 3).astype(float)
    return np.zeros((0, 3, 3))


_WORLD: dict = {}


def world_tris(p: dict) -> np.ndarray:
    """The piece's triangles in the world (its matrix `m`), kept for the run by model and pose."""
    k = (str(p.get("model") or "").lower(), tuple(np.round(np.asarray(p["m"], float).ravel(), 3)),
         tuple(p.get("lo") or ()), tuple(p.get("hi") or ()))
    if k in _WORLD:
        return _WORLD[k]
    T = model_tris(p.get("model"), p.get("lo"), p.get("hi"))
    if len(T):
        M = np.asarray(p["m"], float)
        T = T @ M[:3, :3].T + M[:3, 3]
    if len(_WORLD) > 4000:
        _WORLD.clear()
    _WORLD[k] = T
    return T


def hit_tris(T: np.ndarray, o, d) -> tuple[float, int] | None:
    """The nearest t > 0 at which the ray o + t d strikes one of T (both faces), with the triangle's index."""
    if not len(T):
        return None
    o, d = np.asarray(o, float), np.asarray(d, float)
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    e1, e2 = b - a, c - a
    p = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    s = o - a
    u = np.einsum("ij,ij->i", s, p) * inv
    q = np.cross(s, e1)
    v = (q @ d) * inv
    t = np.einsum("ij,ij->i", e2, q) * inv
    good = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
    if not good.any():
        return None
    i = int(np.argmin(np.where(good, t, np.inf)))
    return float(t[i]), i


def normal(tri: np.ndarray, d) -> np.ndarray:
    """The triangle's unit normal turned to face back along the ray (toward whoever cast it)."""
    n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
    n = n / max(float(np.linalg.norm(n)), 1e-12)
    return -n if float(n @ np.asarray(d, float)) > 0 else n


def _near_ray(pieces, o, d, length):
    """The solid pieces whose box the segment can reach (a cheap first cut before their triangles)."""
    e = np.asarray(o, float) + np.asarray(d, float) * length
    slo, shi = np.minimum(o, e), np.maximum(o, e)
    for p in pieces:
        if p.get("m") is None or p.get("lo") is None or not geom.solid(p):
            continue
        lo, hi = geom.aabb(p)
        if (lo <= shi).all() and (hi >= slo).all():
            yield p


class Boxes:
    """The solid pieces with their world boxes, read once, for many rays among the same pieces."""
    def __init__(self, pieces: list[dict]):
        self.pieces = [p for p in pieces if p.get("m") is not None and p.get("lo") is not None and geom.solid(p)]
        bx = [geom.aabb(p) for p in self.pieces]
        self.lo = np.array([b[0] for b in bx]).reshape(-1, 3)
        self.hi = np.array([b[1] for b in bx]).reshape(-1, 3)

    def near(self, o, d, length):
        e = np.asarray(o, float) + np.asarray(d, float) * length
        slo, shi = np.minimum(o, e), np.maximum(o, e)
        k = np.nonzero((self.lo <= shi).all(1) & (self.hi >= slo).all(1))[0]
        return [self.pieces[i] for i in k]


def first_hit(pieces, o, d, length: float = 1e5, skip=frozenset()) -> dict | None:
    """The first face along the ray within `length`: {piece, t, point, normal}; None when nothing is struck.
    `pieces`: a list of pieces, or Boxes over them (faster for many rays)."""
    d = np.asarray(d, float) / max(float(np.linalg.norm(d)), 1e-12)
    best = None
    for p in (pieces.near(o, d, length) if isinstance(pieces, Boxes) else _near_ray(pieces, o, d, length)):
        if p["id"] in skip:
            continue
        T = world_tris(p)
        h = hit_tris(T, o, d)
        if h and h[0] <= length and (best is None or h[0] < best["t"]):
            best = {"piece": p, "t": h[0], "point": np.asarray(o, float) + d * h[0], "normal": normal(T[h[1]], d)}
    return best


def label(p: dict) -> str:
    return f"{p.get('edid') or p.get('base') or p['id']} ({p['id']})"
