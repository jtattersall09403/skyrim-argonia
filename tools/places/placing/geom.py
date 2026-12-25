"""The package's plain geometry: triangles sampled in parts, rays by the kit's ray caster, turns.

Lengths in metres, angles in degrees unless a name says radians; triangles are (n, 3, 3) arrays."""
from __future__ import annotations

import math
from functools import lru_cache
from hashlib import blake2b

import numpy as np


def normals(tri: np.ndarray) -> np.ndarray:
    """Each triangle's face normal, unit length (zero for a triangle with no area)."""
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1)
    return n / np.where(ln > 1e-12, ln, 1.0)[:, None]


def in_parts(tri: np.ndarray, step: float = 0.03, part: int = 4000, most: int = 400_000):
    """The triangles' points about a step apart, a part at a time: (which triangles, their points (k, p, 3)).
    A big room's points are never all held at once."""
    for a in range(0, len(tri), part):
        t = tri[a:a + part]
        e = np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 0], axis=1))
        e = np.maximum(e, np.linalg.norm(t[:, 2] - t[:, 1], axis=1))
        n = np.clip(np.ceil(e / step).astype(int), 1, 2000)
        for k in np.unique(n):
            sel = np.flatnonzero(n == k)
            ij = [(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]
            u = np.array([q for q, _ in ij], "f")[None, :, None]
            v = np.array([q for _, q in ij], "f")[None, :, None]
            each = max(1, most // len(ij))
            for b in range(0, len(sel), each):
                idx = sel[b:b + each]
                g = t[idx]
                yield a + idx, g[:, None, 0] * (1 - u - v) + g[:, None, 1] * u + g[:, None, 2] * v


@lru_cache
def device():
    """The one ray device of a process. A scene made without it opens one of its own, and somewhere past a thousand open at once
    the library crashes: a palace has more pieces than that."""
    from embreex.rtcore import EmbreeDevice
    return EmbreeDevice()


_TREES: dict = {}


class Rays:
    """Rays against a set of triangles (Embree, as the kit's ground_dress.reach casts them)."""

    def __init__(self, tri: np.ndarray):
        from embreex.mesh_construction import TriangleMesh
        from embreex.rtcore_scene import EmbreeScene
        self.tri = np.ascontiguousarray(tri, "f")
        self.scene = EmbreeScene(device())
        if len(self.tri):
            TriangleMesh(self.scene, self.tri)

    @classmethod
    def of(cls, tri: np.ndarray) -> "Rays":
        """The same, made once in a process for the shell of the room in hand: its survey, its walk and its measure ask one tree."""
        tri = np.ascontiguousarray(tri, "f")
        key = blake2b(tri.tobytes(), digest_size=16).digest()
        got = _TREES.pop(key, None) or cls(tri)
        _TREES[key] = got
        while len(_TREES) > 4:
            del _TREES[next(iter(_TREES))]
        return got

    def _run(self, o, d, limit) -> dict:
        """The caster's answer, the search ended just past `limit` (a number, or one a ray): a short ray asks a few faces, not the room's."""
        if np.ndim(limit) == 0 and not limit < 1e6:
            return self.scene.run(o, d, output=1)
        ends = np.full(len(o), 0.0, "f")
        ends[:] = np.asarray(limit) * 1.0001 + 1e-4
        return self.scene.run(o, d, ends, output=1)

    def far(self, origins, directions, limit: float = np.inf) -> np.ndarray:
        """`cast`'s first answer alone, for one way: how far to the first face, `limit` where none is nearer."""
        o = np.ascontiguousarray(origins, "f").reshape(-1, 3)
        if not len(self.tri) or not len(o):
            return np.full(len(o), float(limit))
        h = self._run(o, np.ascontiguousarray(np.broadcast_to(np.asarray(directions, "f"), o.shape), "f"), limit)
        return np.where((h["geomID"] >= 0) & (h["tfar"] <= limit), h["tfar"], limit)

    def reach(self, origins, directions, limit: float = np.inf) -> np.ndarray:
        """`cast`'s first answer alone: how far to the first face, inf where none is within the limit."""
        o = np.ascontiguousarray(origins, "f").reshape(-1, 3)
        if not len(self.tri) or not len(o):
            return np.full(len(o), np.inf)
        h = self._run(o, np.ascontiguousarray(np.broadcast_to(np.asarray(directions, "f"), o.shape), "f"), limit)
        return np.where((h["geomID"] >= 0) & (h["tfar"] <= limit), h["tfar"], np.inf)

    def cast(self, origins, directions, limit: float = np.inf):
        """For each ray: how far to the first face (inf when none within the limit, a number or one a ray), which triangle (-1 when
        none) and that face's unit normal turned to face the ray."""
        o = np.ascontiguousarray(origins, "f").reshape(-1, 3)
        d = np.asarray(directions, "f")
        d = np.ascontiguousarray(np.tile(d, (len(o), 1)) if d.ndim == 1 else d, "f")
        if not len(self.tri) or not len(o):
            return np.full(len(o), np.inf), np.full(len(o), -1), np.zeros((len(o), 3))
        h = self._run(o, d, limit)
        hit = (h["geomID"] >= 0) & (h["tfar"] <= limit)
        t = np.where(hit, h["tfar"], np.inf)
        prim = np.where(hit, h["primID"], -1)
        ng = h["Ng"].astype(float)
        ln = np.linalg.norm(ng, axis=1)
        ng = ng / np.where(ln > 1e-12, ln, 1.0)[:, None]
        ng = np.where((np.einsum("ij,ij->i", ng, d) > 0)[:, None], -ng, ng)
        return t, prim, np.where(hit[:, None], ng, 0.0)


def turned(v, deg: float):
    """A plan vector turned counter-clockwise by an angle in degrees."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def box(x0, y0, z0, x1, y1, z1) -> np.ndarray:
    """A box's twelve triangles, facing out."""
    p = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
         (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return p[np.array(f)]


def gaps(values: np.ndarray, gap: float) -> np.ndarray:
    """A group number for each value: sorted, a new group wherever two neighbours are more than `gap` apart."""
    order = np.argsort(values, kind="stable")
    g = np.zeros(len(values), int)
    if len(values):
        g[order] = np.concatenate(([0], np.cumsum(np.diff(values[order]) > gap)))
    return g


def tris_in_box(tri: np.ndarray, centre, half, yaw_deg: float = 0.0) -> int:
    """How many triangles reach into a box (its middle, its half sizes, its turn about the upright axis): the
    separating-axis test the owner's city kit uses (review/clearance.triangles), either winding."""
    if not len(tri):
        return 0
    a = math.radians(yaw_deg)
    R = np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])
    t = (np.asarray(tri, float) - np.asarray(centre, float)) @ R
    r = np.asarray(half, float)
    mask = ((t.min(1) <= r) & (t.max(1) >= -r)).all(1)
    if mask.any():
        v = t[mask]
        e = np.roll(v, 1, axis=1) - v
        axes = np.concatenate((np.cross(e[:, :, None, :], np.eye(3)[None, None, :, :]).reshape(len(v), 9, 3),
                               np.cross(e[:, 0], e[:, 1])[:, None, :]), axis=1)
        span = np.abs(axes) @ r
        q = v @ axes.transpose(0, 2, 1)
        mask[mask] = ((q.min(1) <= span) & (q.max(1) >= -span)).all(1)
    return int(mask.sum())
