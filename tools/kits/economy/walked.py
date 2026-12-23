"""Every kit surface a walker crosses carries collision, and the walker's feet are on what is drawn.

    python -m tools.kits.economy.walked <place[,place]> [--navmesh <plugin>] [--write]

A ray goes down at each half metre of the walking mesh. What it meets is the drawn ground: its piece must have collision,
and it must lie within a hand's breadth of the walking mesh. `--write` gives each walked piece that has none a collision
of its own upward faces, as convex prisms, in the kit's made models (~/.argonia/derived); the walking mesh is cut again by
the next build. Exits 1 while a walked piece has no collision."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K
from tools.kits.economy import mesh as M
from tools.places.kit_intake import load

NEAR, DEEP, MOST, FEW = .6, .25, 220, 8          # metres a foot may be off, a prism's depth, prisms a piece, the points that make it walked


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


def survey(places: list[str], plugin: Path | None = None):
    """({model file: [how far each walked point's drawn ground stands over the walking mesh]}, points with none drawn)"""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    table, org = load(), K.origin(places[0])
    rows = [(r, K.model_file(r, table)) for p in places for r in K.rows_of(p)]
    geo, T = {}, []
    for r, f in rows:
        if f not in geo:
            t, leaf = K.faces(K.once(f)[1])
            geo[f] = t[~leaf]
        T.append(geo[f] @ (K.turn(*r["rot"]) * r["scale"]).T + (np.array(r["pos"]) / K.UNITS - org))
    first = np.cumsum([0] + [len(t) for t in T])
    P = np.concatenate([K.spread(t.astype("f8"), .5)[0] for t in K.ways(places, plugin)]) - org
    sc = EmbreeScene()
    TriangleMesh(sc, np.concatenate(T).astype("f4"))
    q = sc.run((P + [0, 0, NEAR]).astype("f4"), np.broadcast_to(np.array([0, 0, -1], "f4"), P.shape).copy(), output=1)
    ok = (q["geomID"] >= 0) & (q["tfar"] < 2 * NEAR)
    which, over = np.searchsorted(first, q["primID"][ok], "right") - 1, NEAR - q["tfar"][ok]
    out = defaultdict(list)
    for i in np.unique(which):
        out[rows[i][1]].append(over[which == i])
    return {f: np.concatenate(v) for f, v in out.items()}, int((~ok).sum()), geo


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(prog="python -m tools.kits.economy.walked", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("places")
    a.add_argument("--navmesh", type=Path)
    a.add_argument("--write", action="store_true")
    q = a.parse_args(argv)
    found, bare, geo = survey(q.places.split(","), q.navmesh)
    every = np.concatenate(list(found.values()))
    print(f"{len(every):,} walked points over kit pieces, {bare:,} over open land; the drawn ground stands more than 5 cm over the "
          f"walking mesh at {100 * (every > .05).mean():.1f} in 100, more than 5 cm under it at {100 * (every < -.05).mean():.1f}")
    none = {f: v for f, v in found.items() if len(v) >= FEW and not solid(f)}
    for f, v in sorted(none.items(), key=lambda x: -len(x[1])):
        print(f"no collision: {f.stem:34} {len(v):6} points, drawn {np.median(v) * 100:+.0f} cm (middle), {np.percentile(v, 95) * 100:+.0f} at most")
    if q.write and none:
        from tools.kits.economy.nifs import write_floors
        made = [(f, h) for f in none if (h := prisms(geo[f]))]
        write_floors(made)
        print(f"{len(made)} models given collision, {sum(len(h) for _, h in made)} prisms")
        none = {f: v for f, v in none.items() if not solid(f)}
    return bool(none)


if __name__ == "__main__":
    raise SystemExit(main())
