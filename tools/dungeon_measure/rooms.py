"""Rooms read from a dungeon cell's walking mesh.

A room here is a wide part of the floor with a neck round it, as a player tells one: the floor is sampled every STEP units,
each sample is given its clearance (the distance to the nearest wall edge of the mesh), and the floor is cut where the way
between two wide parts narrows to under NECK of the smaller one's half-width. A part at least 2 x ROOM_HALF wide with
ROOM_M2 of floor is a room; anything narrower is a passage. A hole in the mesh smaller than PILLAR (a pillar, a table, a
fire) is no wall. Distances are in game units (70 = 1 m) unless a name says m."""
from __future__ import annotations

import numpy as np

STEP = 32.0
ROOM_HALF = 120.0      # a room is at least 240 units (3.4 m) wide on the mesh, which stops short of the walls
ROOM_M2 = 15.0
NECK = 0.55
LONG, SLIM = 4.0, 200.0  # floor over LONG squares of its own width, and under SLIM half-wide: a corridor, whatever its width
PILLAR = 600.0         # a mesh hole no longer than this in plan is furniture or a pillar
PASSAGE_M2 = 6.0       # a passage smaller than this belongs to what it touches
M2 = 70.0 * 70.0


class Find:
    def __init__(self, n: int):
        self.p = list(range(n))

    def __call__(self, a: int) -> int:
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a


def mesh(navs: dict) -> dict:
    """The navmeshes of one cell as one: vertices, triangles, for each edge the neighbour or -1, the drops, the door triangles."""
    V, T, first = [], [], {}
    nv = nt = 0
    for g, n in navs.items():
        first[g] = nt
        V.append(np.asarray(n["v"], float))
        T.append(np.asarray(n["t"], int) + nv)
        nv += len(n["v"])
        nt += len(n["t"])
    if not nt:
        return {}
    V, T = np.vstack(V), np.vstack(T)
    E = np.full((nt, 3), -1, int)
    drops, doors, away = [], [], []
    for g, n in navs.items():
        o = first[g]
        for i in range(len(n["t"])):
            for k in range(3):
                e = int(n["e"][i][k])
                if int(n["f"][i]) >> k & 1:
                    if 0 <= e < len(n["links"]):
                        typ, to, tri = n["links"][e]
                        if to in first and 0 <= tri < len(navs[to]["t"]):
                            j = first[to] + tri
                            if typ == 0:
                                E[o + i, k] = j
                            elif typ == 2:
                                drops.append((o + i, j))
                        elif typ == 0:
                            away.append(o + i)
                elif e >= 0:
                    E[o + i, k] = o + e
        doors += [(o + t, d) for t, d in n["doors"] if t >= 0]
    return {"V": V, "T": T, "E": E, "drops": drops, "doors": doors, "C": V[T].mean(axis=1), "away": away}


def area(m: dict) -> np.ndarray:
    """Plan area of each triangle, in m2."""
    a, b, c = (m["V"][m["T"][:, k]] for k in range(3))
    return np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2 / M2


def walls(m: dict) -> np.ndarray:
    """Points every 16 units along the mesh's outer edges, the small holes left out."""
    V, T, E = m["V"], m["T"], m["E"]
    key = {}
    vid = [key.setdefault(tuple(np.round(v / 4).astype(int)), len(key)) for v in V]
    edges = [(T[i, k], T[i, (k + 1) % 3]) for i, k in zip(*np.where(E < 0))]
    f = Find(len(key))
    for a, b in edges:
        f.p[f(vid[a])] = f(vid[b])
    span: dict = {}
    for a, b in edges:
        s = span.setdefault(f(vid[a]), [np.full(3, 1e9), np.full(3, -1e9)])
        for v in (V[a], V[b]):
            s[0], s[1] = np.minimum(s[0], v), np.maximum(s[1], v)
    out = []
    for a, b in edges:
        lo, hi = span[f(vid[a])]
        if max(hi[0] - lo[0], hi[1] - lo[1]) < PILLAR:
            continue
        n = max(2, int(np.linalg.norm(V[b] - V[a]) / 16) + 1)
        out.append(V[a] + (V[b] - V[a]) * np.linspace(0, 1, n)[:, None])
    return np.vstack(out) if out else np.zeros((0, 3))


def samples(m: dict) -> tuple[np.ndarray, np.ndarray]:
    """Floor points on a STEP grid (x, y, z) and the triangle under each; two floors over one another give two points."""
    P, tri = [], []
    seen: dict = {}
    for i, t in enumerate(m["T"]):
        a, b, c = m["V"][t]
        det = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(det) < 1:
            continue
        x0, x1 = np.ceil(min(a[0], b[0], c[0]) / STEP), np.floor(max(a[0], b[0], c[0]) / STEP)
        y0, y1 = np.ceil(min(a[1], b[1], c[1]) / STEP), np.floor(max(a[1], b[1], c[1]) / STEP)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        gx, gy = gx.ravel(), gy.ravel()
        px, py = gx * STEP - a[0], gy * STEP - a[1]
        u = (px * (c[1] - a[1]) - py * (c[0] - a[0])) / det
        w = (py * (b[0] - a[0]) - px * (b[1] - a[1])) / det
        ok = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6)
        for x, y, uu, ww in zip(gx[ok], gy[ok], u[ok], w[ok]):
            z = a[2] + uu * (b[2] - a[2]) + ww * (c[2] - a[2])
            col = seen.setdefault((int(x), int(y)), [])
            if any(abs(z - q) < 40 for q in col):
                continue
            col.append(z)
            P.append((x * STEP, y * STEP, z))
            tri.append(i)
    return np.array(P).reshape(-1, 3), np.array(tri, int)


def cut(m: dict) -> dict:
    """The cell's floor cut into rooms and passages.

    {"part": each triangle's part, "parts": [{"room": bool, "m2", "half": half-width at its widest, "at": that point}]}"""
    from scipy.spatial import cKDTree
    P, tri = samples(m)
    if not len(P):
        return {"part": np.zeros(len(m["T"]), int), "parts": [{"room": False, "m2": float(area(m).sum()), "half": 0.0, "at": m["C"][0]}]}
    W = walls(m)
    clear = cKDTree(W).query(P)[0] if len(W) else np.full(len(P), 1e4)
    at = {}
    for i, (x, y, z) in enumerate(P):
        at.setdefault((round(x / STEP), round(y / STEP)), []).append(i)
    near: list[list[int]] = [[] for _ in P]
    for (x, y), here in at.items():
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            for j in at.get((x + dx, y + dy), ()):
                for i in here:
                    if abs(P[i][2] - P[j][2]) < 60:
                        near[i].append(j)
                        near[j].append(i)
    f, peak = Find(len(P)), clear.copy()
    done = np.zeros(len(P), bool)
    for i in np.argsort(-clear, kind="stable"):
        done[i] = True
        for j in sorted((j for j in near[i] if done[j]), key=lambda j: -peak[f(j)]):
            a, b = f(i), f(j)
            if a == b:
                continue
            if peak[a] < peak[b]:
                a, b = b, a
            s = clear[i]
            if peak[b] <= s + 1e-6 or (peak[b] >= ROOM_HALF and s >= NECK * peak[b]) or peak[a] < ROOM_HALF:
                f.p[b] = a
                peak[a] = max(peak[a], peak[b])
    root = np.array([f(i) for i in range(len(P))])
    n = {r: c * STEP * STEP for r, c in zip(*np.unique(root, return_counts=True))}
    hall = {r: peak[r] >= ROOM_HALF and n[r] / M2 >= ROOM_M2 and not (peak[r] < SLIM and n[r] / (4 * peak[r] ** 2) > LONG) for r in n}
    g = Find(len(P))
    for i in range(len(P)):                                  # passages that touch are one
        for j in near[i]:
            if root[i] != root[j] and not hall[root[i]] and not hall[root[j]]:
                g.p[g(root[i])] = g(root[j])
    root = np.array([r if hall[r] else g(r) for r in root])
    # a passage too small to be one joins what it touches most
    n = {r: c * STEP * STEP / M2 for r, c in zip(*np.unique(root, return_counts=True))}
    votes: dict = {}
    for i in range(len(P)):
        if not hall.get(root[i]) and n[root[i]] < PASSAGE_M2:
            for j in near[i]:
                if root[j] != root[i]:
                    v = votes.setdefault(root[i], {})
                    v[root[j]] = v.get(root[j], 0) + 1
    to = {r: max(v, key=v.get) for r, v in votes.items()}
    root = np.array([to.get(r, r) for r in root])
    ids = {r: k for k, r in enumerate(dict.fromkeys(root))}
    parts = []
    A = area(m)
    k = cKDTree(P).query(m["C"])[1]
    part = np.array([ids[root[i]] for i in k])
    for r, idx in ids.items():
        w = np.where(root == r)[0]
        top = w[np.argmax(clear[w])]
        m2 = float(A[part == idx].sum())
        parts.append({"room": bool(hall.get(r)), "m2": round(m2, 1), "half": round(float(clear[top]), 1),
                      "at": P[top]})
    return {"part": part, "parts": parts}
