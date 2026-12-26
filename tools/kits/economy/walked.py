"""Every kit surface a walker crosses carries collision, and everything solid a walker crosses is drawn.

    python -m tools.kits.economy.walked <place[,place]> [--navmesh <plugin>] [--write]

A ray goes down at each half metre of the walking mesh. What it meets is the drawn ground: its piece must have collision,
or lie as a skin (6 cm) on what does. `--write` gives each walked piece that has none a collision
of its own upward faces, as convex prisms, in the kit's made models (~/.argonia/derived); the walking mesh is cut again by
the next build. The walking mesh is cut on what is solid, so where it runs over a solid of a kit's with nothing drawn at
its height, and no land of ours there, the floor is one nobody can see: a doorway whose sill was never drawn. Exits 1
while a walked piece has no collision, a floor is not drawn, or a drawn bank steeper than a stair rises from where people walk."""
from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K
from tools.kits.economy import mesh as M
from tools.places.kit_intake import load

NEAR, DEEP, MOST, FEW, SKIN, BANK = .6, .25, 220, 8, .06, 2.5          # metres a foot may be off, a prism's depth, prisms a piece, the points that
# make it walked, and what may lie on a floor without a solid of its own (an inlay, a joint), the square metres of a bank

FINE, RIM, ACROSS, LEAST, OPEN = .1, .4, 2., .15, 3.    # metres: between the looks for a floor nobody can see; what a solid may stand out
# from its stone, and the widest gap between two boards; the widest gap told from such a rim by the floor beyond it; the
# square metres of one worth a word; under boards, where what they stand over is seen

ROCK = re.compile(r"rock|boulder|crag|cliff|outcrop|fallen(block|stone)", re.I)


def solid(f: Path) -> bool:
    from tools.navmesh.nif import collision
    return len(collision(f.read_bytes()).tris) > 0


def prisms(T: np.ndarray) -> list:
    """The upward faces of a surface as convex prisms: [(corners, planes)] in metres."""
    P, J = np.unique(np.round(T.reshape(-1, 3), 3), axis=0, return_inverse=True)
    J = J.reshape(-1, 3)
    J = J[(J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2])]
    J = J[M.face(P, J)[0][:, 2] > .5]
    e, F = .01, J
    while len(F := M.simplify(P, np.zeros((len(P), 2)), J, e, 0.)) > MOST and e < .08:
        e *= 1.4
    out = []
    for t in P[F].astype(float):
        n = np.cross(t[1] - t[0], t[2] - t[0])
        if np.linalg.norm(n) < 2e-4 or n[2] <= 0:
            continue
        low, planes = t - [0, 0, DEEP], []
        for q in ((t[0], t[1], t[2]), (low[0], low[2], low[1]), *((t[i], low[i], t[(i + 1) % 3]) for i in range(3))):
            m = np.cross(q[1] - q[0], q[2] - q[0])
            m /= np.linalg.norm(m)
            planes.append([*m, -m @ q[0]])
        out.append((np.concatenate([t, low]), np.array(planes)))
    return out


def banks(rows: list, T: list, P: np.ndarray) -> list:
    """Drawn slopes between a stair's pitch and a wall's (40 to 70 degrees) that rise from where people walk: [(area in
    square metres, model, where in metres)]. The ground of a town meets a height with a wall or a stair, never a bank."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    walk, out = cKDTree(P), []
    for (_, f), t in zip(rows, T):
        if ROCK.search(f.stem):           # a boulder's own side is no bank of the town's ground
            continue
        x = t.reshape(-1, 3)
        n, a = M.face(x, np.arange(len(x)).reshape(-1, 3))
        k = np.flatnonzero((n[:, 2] < .76) & (n[:, 2] > .34) & (a > 1e-4))
        if a[k].sum() < BANK:
            continue
        g = np.unique(np.round(t[k].reshape(-1, 3), 2), axis=0, return_inverse=True)[1].ravel()
        m = len(k)
        c = connected_components(coo_matrix((np.ones(m * 3), (np.repeat(np.arange(m), 3), m + g)), (m + g.max() + 1,) * 2), directed=False)[1][:m]
        size = np.bincount(c, a[k])
        for i in np.flatnonzero(size >= BANK):
            v = t[k][c == i].reshape(-1, 3)
            foot = v[v[:, 2] < v[:, 2].min() + .3]
            if np.ptp(v[:, 2]) > 1 and walk.query(foot)[0].min() < 1.2:
                out.append((float(size[i]), f.stem, v.mean(0)))
    return sorted(out, key=lambda x: -x[0])


def _scene(T: list):
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    sc = EmbreeScene()
    TriangleMesh(sc, np.ascontiguousarray(np.concatenate(T), "f4"))
    return sc


def _under(sc, P: np.ndarray) -> np.ndarray:
    """The triangle of the scene met within NEAR over or under each point, -1 where there is none."""
    q = sc.run((P + [0, 0, NEAR]).astype("f4"), np.broadcast_to(np.array([0, 0, -1], "f4"), P.shape).copy(), output=1)
    return np.where((q["geomID"] >= 0) & (q["tfar"] < 2 * NEAR), q["primID"].astype(int), -1)


def _gap(see, P: np.ndarray, land=None) -> np.ndarray:
    """Which of these undrawn points are no mere rim of a solid: nothing is drawn within RIM on any side, or the drawn
    floor is on two opposite sides, as it is of a sill that was never drawn. A narrow gap with something to be seen under
    it is one between two boards."""
    near, wide = np.zeros(len(P), bool), np.full(len(P), np.inf)
    for a in np.arange(4) * np.pi / 4:
        way, side = np.array([np.cos(a), np.sin(a), 0]), np.full((2, len(P)), np.inf)
        for i, w in enumerate((way, -way)):
            for m in range(1, round(ACROSS / FINE) + 1):
                side[i, np.isinf(side[i]) & (_under(see, P + w * m * FINE) >= 0)] = m * FINE
            near |= side[i] <= RIM + .01
        wide = np.minimum(wide, side.sum(0))
    below = np.zeros(len(P), bool) if land is None else P[:, 2] - land(P) < OPEN
    for z in np.arange(NEAR, OPEN, 2 * NEAR):
        below |= _under(see, P - [0, 0, z]) >= 0
    return ~near | np.isfinite(wide) & ((wide > RIM + .01) | ~below)


def blind(ways: list, drawn: list, solids: list, land=None) -> list:
    """[(square metres, which piece, where in metres)] of the floors nobody can see. `ways`: the walking triangles, mesh by
    mesh; `drawn` and `solids`: each placed piece's triangles, its leaves and mats with the rest; `land(points)`: the
    height of our land under each. A floor is one hole however many pieces its solid is made of, and has the name of the
    piece that has most of it."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    if not sum(map(len, solids)):
        return []
    see, hold = _scene(drawn), _scene(solids)
    first = np.cumsum([0] + [len(t) for t in solids])
    cell = lambda P: np.round(P / [FINE, FINE, NEAR]).astype(int)   # noqa: E731
    got, tri = [np.zeros((0, 3))], [np.zeros(0, int)]
    for T in ways:
        T = np.asarray(T, "f8")
        P, of = K.spread(T, NEAR / 2)
        if not (on := np.unique(of[_under(hold, P) >= 0])).size:          # open land
            continue
        P = K.spread(T[on], FINE)[0]
        P = P[np.unique(cell(P), axis=0, return_index=True)[1]]
        P = P[_under(see, P) < 0]
        t = _under(hold, P)
        P, t = P[t >= 0], t[t >= 0]
        if land is not None and len(P):
            k = np.abs(land(P) - P[:, 2]) > NEAR
            P, t = P[k], t[k]
        got.append(P)
        tri.append(t)
    P, t = np.concatenate(got), np.concatenate(tri)
    P, t = (v[np.unique(cell(P), axis=0, return_index=True)[1]] for v in (P, t))
    k = _gap(see, P, land)
    P, t = P[k], t[k]
    if not len(P):
        return []
    # a foot's breadth, whichever way the floor is turned: a look with the four beside it, nothing drawn at any
    q = cell(P) * [1, 1, .5]
    tree = cKDTree(q)
    foot = tree.query_ball_point(q, 1.2, return_length=True) >= 5
    e = tree.query_pairs(1.5, output_type="ndarray")
    part = connected_components(coo_matrix((np.ones(len(e)), e.T), (len(q),) * 2), directed=False)[1]
    which, out = np.searchsorted(first, t, "right") - 1, []
    for c in np.unique(part[foot]):
        k = np.flatnonzero(part == c)
        if len(k) * FINE ** 2 > LEAST:
            mid = P[k][np.argmin(np.linalg.norm(P[k] - P[k].mean(0), axis=1))]
            out.append((len(k) * FINE ** 2, int(np.bincount(which[k]).argmax()), mid))
    return sorted(out, key=lambda x: -x[0])


def _land(places: list[str], org: np.ndarray):
    """Our land's height, in metres, under points about `org`."""
    from tools.places import kit_land as L
    at = L.ground(L.patched(places)[0])
    memo: dict = {}

    def height(P: np.ndarray) -> np.ndarray:
        (V, w), _ = L.weights((P + org) * K.UNITS)
        z = np.array([memo[v] if v in memo else memo.setdefault(v, at(*v)) for v in map(tuple, V.reshape(-1, 2).tolist())])
        return (z.reshape(-1, 3) * w).sum(1) / K.UNITS
    return height


def survey(places: list[str], plugin: Path | None = None):
    """({model file: [how far each walked point's drawn ground stands over the walking mesh]}, points with none drawn, each model's faces, the banks, the floors nobody can see)"""
    from tools.navmesh.nif import collision
    table, org = load(), K.origin(places[0])
    rows = [(r, K.model_file(r, table)) for p in places for r in K.rows_of(p)]
    geo, every, stiff, T, D, S = {}, {}, {}, [], [], []
    for r, f in rows:
        if f not in geo:
            every[f], leaf = K.faces(K.once(f)[1])
            geo[f] = every[f][~leaf]
            stiff[f] = np.asarray(collision(f.read_bytes(), whole=True).tris).reshape(-1, 3, 3) / K.UNITS
        M_, at = (K.turn(*r["rot"]) * r["scale"]).T, np.array(r["pos"]) / K.UNITS - org
        for out_, g in ((T, geo), (D, every), (S, stiff)):
            out_.append(g[f] @ M_ + at)
    first = np.cumsum([0] + [len(t) for t in T])
    ways = [t.astype("f8") - org for t in K.ways(places, plugin)]
    P = np.concatenate([K.spread(t, .5)[0] for t in ways])
    sc = _scene(T)
    q = sc.run((P + [0, 0, NEAR]).astype("f4"), np.broadcast_to(np.array([0, 0, -1], "f4"), P.shape).copy(), output=1)
    ok = (q["geomID"] >= 0) & (q["tfar"] < 2 * NEAR)
    which, over = np.searchsorted(first, q["primID"][ok], "right") - 1, NEAR - q["tfar"][ok]
    out = defaultdict(list)
    for i in np.unique(which):
        out[rows[i][1]].append(over[which == i])
    return {f: np.concatenate(v) for f, v in out.items()}, int((~ok).sum()), geo, banks(rows, T, P), [
        (a, rows[i][1].stem, at) for a, i, at in blind(ways, D, S, _land(places, org))]


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(prog="python -m tools.kits.economy.walked", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("places")
    a.add_argument("--navmesh", type=Path)
    a.add_argument("--write", action="store_true")
    q = a.parse_args(argv)
    found, bare, geo, steep, lost = survey(q.places.split(","), q.navmesh)
    org = K.origin(q.places.split(",")[0])
    every = np.concatenate(list(found.values()))
    print(f"{len(every):,} walked points over kit pieces, {bare:,} over open land; the drawn ground stands more than 5 cm over the "
          f"walking mesh at {100 * (every > .05).mean():.1f} in 100, more than 5 cm under it at {100 * (every < -.05).mean():.1f}")
    none = {f: v for f, v in found.items() if len(v) >= FEW and np.percentile(v, 95) > SKIN and not solid(f)}
    for f, v in sorted(none.items(), key=lambda x: -len(x[1])):
        print(f"no collision: {f.stem:34} {len(v):6} points, drawn {np.median(v) * 100:+.0f} cm (middle), {np.percentile(v, 95) * 100:+.0f} at most")
    for area, name, at in steep:
        print(f"a bank where people walk: {area:5.1f} m2 of {name} at {np.round((at + org) * K.UNITS).astype(int).tolist()}: a wall or a stair belongs there")
    for area, name, at in lost:
        print(f"a floor nobody can see: {area:5.2f} m2 of {name}'s solid with nothing drawn, one spot at {np.round((at + org) * K.UNITS).astype(int).tolist()}")
    if q.write and none:
        from tools.kits.economy.nifs import write_floors
        made = [(f, h) for f in none if (h := prisms(geo[f]))]
        write_floors(made)
        print(f"{len(made)} models given collision, {sum(len(h) for _, h in made)} prisms")
        none = {f: v for f, v in none.items() if not solid(f)}
    return bool(none or steep or lost)


if __name__ == "__main__":
    raise SystemExit(main())
