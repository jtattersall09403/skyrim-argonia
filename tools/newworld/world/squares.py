"""The far form of what a place builds: big flat faces in place of the thousands of triangles it was drawn with.

A place built from a kit is drawn a square of ground at a time (tools/places/kit_blocks.py): one model holds every
building, street and quay of about 2,800 units, 20,000 to 170,000 triangles of it. An edge collapse (lodmodels.py
`simplify`) spends a far model's few hundred triangles on scraps of such a soup. This maker draws what is seen of it:

  - rays from all round, low to high, count what each triangle shows of itself; what none reaches is left out;
  - the seen triangles of one texture that lie in one plane (COS, OFF) and touch (CELL) become one flat outline of
    three to six corners, split while it covers much more than it stands for (FILL);
  - each outline is laid with the texture as its largest triangle wears it, its triangles' normal and colour;
  - the outlines seen most are kept, down to the triangles asked for.

A place's own buildings and ships (a carried house, a hull) are made the same way: lodplan.py "lod_faces".

Roofs, walls, streets and quays come out at 300 to 600 triangles a square, about what one of Skyrim's own city blocks
carries for the same ground (budget: lodplan.py CITY).
"""
from __future__ import annotations

import numpy as np

COS, OFF = 0.94, 18.0     # one plane: normals within 20 degrees, 18 units (a course of tiles, a beam's relief)
CELL = 64.0               # units: pieces of a plane further apart than this are outlines of their own
FILL = 0.62               # an outline covers no more than its triangles' area over this, or it is split
LEAST = 200.0             # square units: no outline starts from a smaller triangle
RAYS = 700                # a side of each view
ELEVATIONS, ROUND = (25, 45, 70), 8


def is_square(model: str) -> bool:
    """A kit place's merged square: argonia\\<kit>\\blocks\\<place>_<x>_<y>.nif."""
    p = model.replace("/", "\\").lower().split("\\")
    return len(p) == 4 and p[0] == "argonia" and p[2] == "blocks"


def is_carrier(model: str) -> bool:
    """A one-triangle model that carries a piece's collision and is never seen (tools/places/kit_blocks.py solid_model)."""
    return "\\solids\\" in "\\" + model.replace("/", "\\").lower()


def is_joined(model: str) -> bool:
    """A square's small fixed things in one model (tools/places/joined.py): racks, benches, bushes, trees under 720 units.
    Nothing of it is seen from beyond the loaded cells; a taller tree and a larger thing stay models of their own."""
    p = model.replace("/", "\\").lower().split("\\")
    return len(p) == 3 and p[:2] == ["argonia", "joined"]


def seen(parts: list[dict], rays: int = RAYS) -> np.ndarray:
    """How many rays end on each triangle, the parts' triangles in order."""
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    P = np.concatenate([p["P"] for p in parts])
    off = np.cumsum([0] + [len(p["P"]) for p in parts])
    faces = np.concatenate([p["I"] + o for p, o in zip(parts, off)])
    hit = RayMeshIntersector(trimesh.Trimesh(P, faces, process=False))
    c, r = (P.min(0) + P.max(0)) / 2, np.linalg.norm(np.ptp(P, axis=0)) / 2
    g = (np.arange(rays) + 0.5) / rays * 2 - 1
    u, v = (a.reshape(-1, 1) * r for a in np.meshgrid(g, -g))
    n = np.zeros(len(faces))
    for e in np.radians(ELEVATIONS):
        for a in np.radians(np.arange(ROUND) * 360 / ROUND + 11):
            d = -np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
            x = np.cross(d, [0, 0, 1.0])
            x /= np.linalg.norm(x)
            t = hit.intersects_first(c - d * r * 2 + u * x + v * np.cross(x, d), np.repeat(d[None], len(u), 0))
            n += np.bincount(t[t >= 0], minlength=len(n))
    return n


def _area(h: np.ndarray) -> float:
    x, y = h[:, 0], h[:, 1]
    return abs(float((x * np.roll(y, -1) - y * np.roll(x, -1)).sum())) / 2


def outline(Q: np.ndarray) -> np.ndarray | None:
    """The points' convex outline in at most six corners, a corner that matters little left out; None for a line."""
    from scipy.spatial import ConvexHull, QhullError
    try:
        h = Q[ConvexHull(Q).vertices]
    except (QhullError, ValueError):
        return None
    while len(h) > 3:
        a, b = np.roll(h, 1, 0) - h, np.roll(h, -1, 0) - h
        lost = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2
        i = int(lost.argmin())
        if len(h) <= 6 and lost[i] > (0.03 if len(h) > 4 else 0.01) * _area(h):
            break
        h = np.delete(h, i, 0)
    return h


def split(Q: np.ndarray, A: np.ndarray, depth: int = 0) -> list[tuple[np.ndarray, np.ndarray]]:
    """[(outline, the triangles it stands for)] of triangles Q (n x 3 x 2) of areas A."""
    h = outline(Q.reshape(-1, 2))
    if h is None:
        return []
    every = np.arange(len(Q))
    if A.sum() >= FILL * _area(h) or depth >= 4 or len(Q) < 4:
        return [(h, every)]
    c, best = Q.mean(1), None
    for ax in np.linalg.svd(c - np.average(c, 0, A), full_matrices=False)[2]:
        t = c @ ax
        o = np.argsort(t)
        for f in (0.25, 0.5, 0.75):
            k = t <= np.interp(f * A.sum(), np.cumsum(A[o]), t[o])
            if k.all() or not k.any():
                continue
            hs = [outline(Q[s].reshape(-1, 2)) for s in (k, ~k)]
            if any(x is None for x in hs):
                continue
            s = sum(_area(x) for x in hs)
            if best is None or s < best[0]:
                best = (s, k)
    if best is None or best[0] > 0.93 * _area(h):
        return [(h, every)]
    return [(x, i[j]) for i in (np.nonzero(best[1])[0], np.nonzero(~best[1])[0]) for x, j in split(Q[i], A[i], depth + 1)]


def _faces(p: dict, k: np.ndarray) -> list[tuple]:
    """The flat faces of one part's seen triangles (k: rays each): (rays, corners, normal, UVs, colour)."""
    from scipy import ndimage
    ok = k >= 1
    I, k = p["I"][ok], k[ok]
    T, U = p["P"][I], p["UV"][I]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ar = np.linalg.norm(n, axis=1) / 2
    g = ar > 0.5
    I, k, T, U, n, ar = I[g], k[g], T[g], U[g], n[g] / (2 * ar[g][:, None]), ar[g]
    mid, free, out = T.mean(1), np.ones(len(T), bool), []
    mix = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.33, .33, .34]])
    for s in np.argsort(-ar, kind="stable"):
        if ar[s] < LEAST:
            break
        if not free[s]:
            continue
        nn, d = n[s], mid[s] @ n[s]
        m = free & (n @ nn > COS) & (np.abs(mid @ nn - d) < OFF)
        if m.sum() > 6:   # the plane of all it gathered, in place of the first triangle's
            nn = (n[m] * ar[m][:, None]).sum(0)
            nn /= np.linalg.norm(nn)
            m = free & (n @ nn > COS) & (np.abs(mid @ nn - np.median(mid[m] @ nn)) < OFF)
            m[s] = True
        free &= ~m
        ix = np.nonzero(m)[0]
        x = np.cross(nn, [0, 0, 1.0])
        x = x if np.linalg.norm(x) > 0.1 else np.array([1.0, 0, 0]) - nn * nn[0]
        x /= np.linalg.norm(x)
        B = np.stack([x, np.cross(nn, x)], 1)
        Q = T[ix] @ B
        at = np.floor((np.einsum("st,ntc->nsc", mix, Q) - Q.reshape(-1, 2).min(0)) / CELL).astype(int).clip(0)
        occ = np.zeros(at.reshape(-1, 2).max(0) + 1, bool)
        occ[at[..., 0], at[..., 1]] = True
        lab = ndimage.label(occ, np.ones((3, 3)))[0][at[:, 6, 0], at[:, 6, 1]]
        for piece in np.unique(lab):
            j = np.nonzero(lab == piece)[0]
            for h, jj in split(Q[j], ar[ix[j]]):
                q, R = ix[j[jj]], Q[j[jj]]
                e1, e2, u1, u2 = R[:, 1] - R[:, 0], R[:, 2] - R[:, 0], U[q][:, 1] - U[q][:, 0], U[q][:, 2] - U[q][:, 0]
                det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
                flat = np.abs(det) > 0.5
                if not flat.any():
                    continue
                b = int(np.where(flat, ar[q], -1).argmax())   # the texture as its largest triangle wears it: a mean of
                J = np.stack([u1[b] * e2[b, 1] - u2[b] * e1[b, 1], u2[b] * e1[b, 0] - u1[b] * e2[b, 0]], 1) / det[b]   # turned courses is none
                C = np.average(p["C"][I[q]].mean(1), axis=0, weights=ar[q]) if p["C"] is not None else None
                out.append((float(k[q].sum()), h @ B.T + nn * np.average(mid[q] @ nn, weights=ar[q]), nn,
                            (h - R[b, 0]) @ J.T + U[q][b, 0], C))
    return out


def far(parts: list[dict], target: int, rays: int = RAYS) -> tuple[list[dict], float]:
    """(the far shapes of at most `target` triangles, the share of what is seen that they stand for)."""
    k, faces, o = seen(parts, rays), [], 0
    for i, p in enumerate(parts):
        faces += [(f, i) for f in _faces(p, k[o:o + len(p["I"])])]
        o += len(p["I"])
    faces.sort(key=lambda f: -f[0][0])
    out: dict[int, dict] = {}
    used, got = 0, 0.0
    for (w, V, nn, uv, C), i in faces:
        t = len(V) - 2
        if used + t > target:
            break
        used, got = used + t, got + w
        a = out.setdefault(i, {"P": [], "UV": [], "N": [], "C": [], "I": []})
        fan = np.array([[0, x, x + 1] for x in range(1, t + 1)])
        if np.cross(V[1] - V[0], V[2] - V[0]) @ nn < 0:
            fan = fan[:, ::-1]
        a["I"].append(fan + sum(len(x) for x in a["P"]))
        a["P"].append(V)
        a["UV"].append(uv)
        a["N"].append(np.repeat(nn[None], len(V), 0))
        a["C"].append(None if C is None else np.repeat(C[None], len(V), 0))
    done = []
    for i, a in sorted(out.items()):
        q = dict(parts[i])
        q.update({f: np.concatenate(a[f]) for f in ("P", "UV", "N", "I")}, C=None if a["C"][0] is None else np.concatenate(a["C"]))
        done.append(q)
    return done, got / max(k.sum(), 1.0)
