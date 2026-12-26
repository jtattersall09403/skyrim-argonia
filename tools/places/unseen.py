"""What nobody can see of the dressing joined by squares (joined.py) is not drawn: the side a crate turns to its wall, the floor under a
jar, the inside of a stack.

The eyes, the rays and the hole check are the street blocks' own (tools/kits/economy: `stands`, `seen`, `lean`, holes.py `through`). What
hides a thing is what stands for good: the streets, the ground and the things of its own square. A shape with a hole gets back the
faces that touch a seen one, and all of itself if it is seen through again, until no glance at the square goes through. Each square's
answer is kept by what stands in it and near it, so that a changed square alone is looked at again."""
from __future__ import annotations

import hashlib

import numpy as np

from tools.places.kit_intake import UNITS, load, pose_key

WAY = "u1"        # how it is looked at: a new way takes a new word, and every square is looked at anew
REACH = 30.0      # metres round a square: what hides it, and who sees it
STOOD_ON = 2.0    # metres: a joined thing of this size or more (a loggia, a stair) is stood on, and seen from
GLANCES = 60_000  # at a square, each time it is asked


class Town:
    """The streets, the ground and the eyes of one place, in metres about `org`; read only when a square has to be looked at."""

    def __init__(self, pid: str, rows: list[dict], shapes):
        """`shapes(row)`: (its model's shapes as they are cut, which of them are two-sided)."""
        from tools.kits.economy import blocks as E
        self.E, self.shapes, table = E, shapes, load()
        self.org = np.round(np.array(rows[0]["pos"]) / UNITS)
        self.street = [(E.model_file(r, table), r) for r in E.rows_of(pid)]
        self.big = [r for r in rows if self.span(r) >= STOOD_ON]
        self.at = np.array([r["pos"] for _, r in self.street], float).reshape(-1, 3) / UNITS - self.org
        self.wide = np.array([self.reach(f) for f, _ in self.street]) * [(r.get("scale") or 1) for _, r in self.street]
        at = self.place(rows)
        self.ground = E.earth([pid], self.org, (at.min(0)[:2] - REACH - 20, at.max(0)[:2] + REACH + 20), .1)
        self.eyes_ = None

    def place(self, rows) -> np.ndarray:
        return np.array([r["pos"] for r in rows], float) / UNITS - self.org

    def span(self, r: dict) -> float:
        P = np.concatenate([s[2] for s in self.shapes(r)[0]])
        return float(np.linalg.norm(np.ptp(P, 0))) * (r.get("scale") or 1)

    def reach(self, f, kept={}) -> float:  # noqa: B006 - a model is measured once
        if f not in kept:
            T = self.E.faces(self.E.once(f)[1])[0]
            kept[f] = float(np.linalg.norm(T, axis=-1).max()) if len(T) else 0.
        return kept[f]

    def near(self, lo, hi) -> list[int]:
        return np.flatnonzero(((self.at[:, :2] + self.wide[:, None] > lo) & (self.at[:, :2] - self.wide[:, None] < hi)).all(1)).tolist() if len(self.at) else []

    def soil(self, lo, hi) -> np.ndarray:
        m = self.ground.mean(1)[:, :2]
        return self.ground[((m > lo) & (m < hi)).all(1)]

    def streets(self, which) -> tuple[np.ndarray, np.ndarray]:
        T, two = [np.zeros((0, 3, 3), "f4")], [np.zeros(0, bool)]
        for i in which:
            f, r = self.street[i]
            t, c = self.E.faces(self.E.once(f)[1])
            T.append((t @ (self.E.turn(*r["rot"]) * (r.get("scale") or 1)).T + self.at[i]).astype("f4"))
            two.append(c)
        return np.concatenate(T), np.concatenate(two)

    def things(self, rows) -> tuple[np.ndarray, np.ndarray, np.ndarray, list]:
        """(their triangles, which are two-sided, each one's shape, [(row, shape's number)])"""
        T, two, own, names = [], [], [], []
        for k, r in enumerate(rows):
            R, p = self.E.turn(*r["rot"]) * (r.get("scale") or 1), np.array(r["pos"]) / UNITS - self.org
            for j, (s, c) in enumerate(zip(*self.shapes(r), strict=True)):
                T.append((s[2] @ R.T + p)[s[5]].astype("f4"))
                two.append(np.full(len(s[5]), c))
                own.append(np.full(len(s[5]), len(names)))
                names.append((k, j))
        return np.concatenate(T), np.concatenate(two), np.concatenate(own), names

    def eyes(self) -> np.ndarray:
        if self.eyes_ is None:
            T = self.streets(range(len(self.street)))[0]
            if self.big:
                T = np.concatenate([T, self.things(self.big)[0]])
            self.eyes_ = self.E.stands(T, self.ground)
        return self.eyes_

    def look(self, rows: list[dict], lo, hi) -> np.ndarray:
        """Which faces of a square's things are drawn."""
        from tools.kits.economy import holes as H
        B, leafy = self.streets(self.near(lo, hi))
        G = self.soil(lo, hi)
        D, two, own, names = self.things(rows)
        E = self.eyes()
        E = E[((E[:, :2] > lo) & (E[:, :2] < hi)).all(1)]
        stay = np.ones(len(D), bool)
        if not len(E):
            return stay
        mid = np.array([*(lo + hi) / 2, 0], "f4")
        B, G, D, E = B - mid, G - mid, D - mid, (E - mid).astype("f4")
        d = self.E.seen(np.concatenate([D, B, G]), np.arange(len(D)), np.concatenate([two, leafy, np.zeros(len(G), bool)]), E, True)
        level = np.zeros(len(names), int)
        rng = np.random.default_rng(0)
        for _ in range(12):
            stay = np.concatenate([kept(self.shapes(rows[k])[0][j], d[own == n], level[n]) for n, (k, j) in enumerate(names)])
            bad = holes(H, D, two, stay, B, leafy, G, E, own, rng)
            if not len(bad):
                return stay
            level[bad] += 1
        return np.ones(len(D), bool)


def kept(shape: tuple, d: np.ndarray, level: int) -> np.ndarray:
    """Which faces of a shape stay: those an eye sees; `level` 1: each that touches one too; 2: all."""
    from tools.kits.economy import mesh as M
    see = np.isfinite(d)
    if level > 1:
        return np.ones(len(see), bool)
    if level:
        g = M.welded(shape[2], 3)
        see = np.isin(g, g[shape[5][see]])[shape[5]].any(1)
    return see


def holes(H, D, two, stay, B, leafy, G, E, own, rng) -> np.ndarray:
    """The shapes that glances at the square go through: each from one of a point's nearest eyes to the point."""
    from scipy.spatial import cKDTree
    solid = np.flatnonzero(~two)
    if not len(solid):
        return solid
    a = np.linalg.norm(np.cross(D[solid, 1] - D[solid, 0], D[solid, 2] - D[solid, 0]), axis=1)
    f = np.concatenate([solid, rng.choice(solid, GLANCES, p=a / a.sum())])
    w = rng.dirichlet((1, 1, 1), len(f)).astype("f4")
    at = np.einsum("nk,nkd->nd", w, D[f])
    far, j = cKDTree(E).query(at, k=min(12, len(E)))
    j = j.reshape(len(f), -1)
    o = E[j[np.arange(len(f)), rng.integers(0, j.shape[1], len(f))]]
    d = at - o
    n = np.linalg.norm(d, axis=1)
    o, d = o[n > .3], (d[n > .3] / n[n > .3, None]).astype("f4")
    T, C = np.concatenate([D, B, G]), np.concatenate([D[stay], B, G])
    soft = np.concatenate([two, np.ones(len(B) + len(G), bool)])            # of the streets and the ground nothing is asked
    leaf = np.concatenate([two[stay], leafy, np.ones(len(G), bool)])
    cast = H.glass(T, C, soft, leaf)
    hit, hole, _ = cast(o, d)
    r = H.wide_open(cast, o, d, hole, rng)
    return np.unique(own[hit[r]])


def drawn(pid: str, squares: dict, models) -> dict[str, list]:
    """{a row's id: its shapes as they are drawn}, for every row of the squares."""
    from tools.kits.economy import blocks as E
    from tools.places import joined
    memo = {}

    def shapes(r: dict) -> tuple[list, list]:
        f = models(r["base"])[0]
        if f not in memo:
            memo[f] = joined.cut(f), E.cards(f)
        return memo[f]
    rows = [r for v in squares.values() for r in v]
    if not rows:
        return {}
    town, out = Town(pid, rows, shapes), {}
    big = town.place(town.big) if town.big else np.zeros((0, 3))
    for v in squares.values():
        at = town.place(v)
        lo, hi = at.min(0)[:2] - REACH, at.max(0)[:2] + REACH
        said = [f"{models(r['base'])[1]} {pose_key(r)}" for r in v]
        said += [f"{(f := town.street[i][0]).name} {f.stat().st_size} {f.stat().st_mtime_ns} {pose_key(town.street[i][1])}" for i in town.near(lo, hi)]
        said += [f"{models(r['base'])[1]} {pose_key(r)}" for r, p in zip(town.big, big) if (p[:2] > lo).all() and (p[:2] < hi).all()]
        f = E.CACHE / ("unseen-" + hashlib.sha1("\n".join([WAY, *said]).encode() + town.soil(lo, hi).round(2).tobytes()).hexdigest()[:20] + ".npy")
        if not f.is_file():
            stay = town.look(v, lo, hi)
            with open(tmp := f.with_suffix(f".{id(stay)}"), "wb") as h:
                np.save(h, np.packbits(stay))
            tmp.replace(f)
        stay, a = np.unpackbits(np.load(f)).astype(bool), 0
        for r in v:
            own = []
            for s in shapes(r)[0]:
                own.append(E.lean(s, np.where(stay[a:a + len(s[5])], 1., np.inf)))
                a += len(s[5])
            out[r["id"]] = own
    return out


def said(shapes: list) -> str:
    """What of a thing is drawn, in a word: the same shapes give the same."""
    return hashlib.sha1(b"".join(s[5].tobytes() + s[2].astype("f4").tobytes() for s in shapes)).hexdigest()[:8]
