"""A placed thing's pose and the ground it blocks: its rotation, its collision as world triangles, its plan
footprint in an actor's band and the voxel columns it blocks. Pure geometry, apart from the shard reading in
placed.py, so the placement stages (flora, flora-patch, edits) read this file and not placed.py: a change of how
the navmesh reads its shards (REACH_ROWS and the like) stales no plant."""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from tools.navmesh import params


def rotation(rx: float, ry: float, rz: float) -> np.ndarray:
    """A reference's rotation as a matrix on column vectors: Skyrim's angles turn clockwise seen down each axis,
    applied z, then y, then x (the CK's order: the world matrix is Rx(-x) Ry(-y) Rz(-z) on the mesh)."""
    def rot(axis, a):
        c, s = math.cos(a), math.sin(a)
        m = np.eye(3)
        i, j = [(1, 2), (2, 0), (0, 1)][axis]
        m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
        return m
    return rot(0, -rx) @ rot(1, -ry) @ rot(2, -rz)


BAND = (params.AGENT_CLIMB, params.AGENT_HEIGHT)  # above the ground: what stands in an actor's body's way; lower is stepped over


@dataclass
class Footprint:
    centre: np.ndarray  # plan (x, y) of the hull's vertex mean
    stand: np.ndarray  # plan (x, y) of a point on the collision itself in the band: of its points, the nearest the centre
    radius: float  # of the circle with the hull's area
    reach: float  # the hull's farthest point from the centre
    top: float  # the collision's highest point above the ground


def footprint(tris: np.ndarray, ground: float, band=BAND) -> Footprint | None:
    """The plan footprint of collision triangles ((n, 3, 3) world units) within `band` above `ground`: the convex
    hull of the triangles cut to that slab. None when nothing solid lies in the band."""
    if not len(tris):
        return None
    lo, hi = ground + band[0], ground + band[1]
    z = tris[:, :, 2]
    live = (z.max(axis=1) > lo) & (z.min(axis=1) < hi)
    t = tris[live]
    if not len(t):
        return None
    pts = [t[(t[:, :, 2] >= lo) & (t[:, :, 2] <= hi)][:, :2]]
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = t[:, i], t[:, j]
        for lvl in (lo, hi):
            cross = (a[:, 2] - lvl) * (b[:, 2] - lvl) < 0
            if cross.any():
                s = ((lvl - a[cross, 2]) / (b[cross, 2] - a[cross, 2]))[:, None]
                pts.append((a[cross] + s * (b[cross] - a[cross]))[:, :2])
    p = np.unique(np.round(np.concatenate(pts), 2), axis=0)
    if len(p) < 3:
        return None
    try:
        from scipy.spatial import ConvexHull, QhullError
        hull = ConvexHull(p)
    except (QhullError, ValueError):
        return None
    hp = p[hull.vertices]
    c = hp.mean(axis=0)
    return Footprint(c, p[np.hypot(*(p - c).T).argmin()], float(np.sqrt(hull.volume / np.pi)), float(np.hypot(*(hp - c).T).max()), float(tris[:, :, 2].max() - ground))


def world_tris(local: np.ndarray, x: dict) -> np.ndarray:
    """A base's collision (mesh units) as the reference's own triangles in world units."""
    m = rotation(*x["rot"]) * float(x.get("scale") or 1.0)
    return (local.reshape(-1, 3) @ m.T + np.array(x["pos"], float)).reshape(-1, 3, 3)


def blocked_columns(tris: np.ndarray, heights: np.ndarray, frame) -> tuple[np.ndarray, int]:
    """The voxel columns one thing's collision (world triangles) blocks, as rows (j, first i, last i), and how many
    of its faces lie in the band: solid.columns, and every column those close in, over the ground raster `heights` (row 0 north; `frame` = the
    world x and y of its first sample and the sample spacing)."""
    from tools.navmesh import solid
    hit, i0, j0, band = solid.columns(np.ascontiguousarray(tris, np.float64), heights, float(frame[0]), float(frame[1]), float(frame[2]),
                                      params.CELL_SIZE, params.AGENT_CLIMB, params.AGENT_HEIGHT)
    if hit.shape[0] > 2 and hit.shape[1] > 2:
        from scipy import ndimage
        hit = ndimage.binary_fill_holes(hit)  # ground its own columns close in is inside it: under a shell, within a ring
    return solid.runs(hit, i0, j0), int(band)

