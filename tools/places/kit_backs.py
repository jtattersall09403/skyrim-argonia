"""Which of a kit city's faces show a walker their back, which the game does not draw (skill place-kit-intake, 5a).

    ~/.argonia/bin/heavy python -m tools.places.kit_backs <place[,place]>

A one-sided face is drawn from its front alone. A wall, a road's side or a roof turned about shows as a hole, with what lies
behind it in plain sight, and the kit's own pictures, which draw both sides, never show it. Eyes stand 1.7 m over the city's
paving and over the land round it, and look every way. What they meet from behind is charged to its model, but for leaves,
shapes the game draws from both sides and faces with a twin turned the other way. Our land
stands in the scene, so a wall's buried back is not met through a hill. Eyes under a one-sided floor or shut within a solid or
a house are left out. A model fails where a stretch of over LEAST square metres shows its
back to OFTEN glances or more. Exits 1 while one does."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K
from tools.places import kit_land as L
from tools.places.kit_intake import UNITS, load

EYE, ROUND, LEAST, OFTEN, OPEN, INSIDE = 1.7, 60., .25, 10, .5, .1     # the last two: the most backs an eye under open sky, or a roof, may meet and count


def backs(T: np.ndarray, E: np.ndarray, rays: int = 200, seed: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """(times each triangle was met from behind, times met at all) from the eyes E."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    mid, s, g = T.reshape(-1, 3).mean(0), EmbreeScene(), np.random.default_rng(seed)
    TriangleMesh(s, np.ascontiguousarray(T - mid, "f4"))
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    up = s.run((E - mid).astype("f4"), np.tile(np.array([0, 0, 1], "f4"), (len(E), 1)))
    use = (up < 0) | (n[np.maximum(up, 0), 2] <= 0)
    E, most = E[use], np.where(up < 0, OPEN, INSIDE)[use]          # under a floor drawn from above alone: in a terrace, where nobody comes
    behind, met = np.zeros(len(T), int), np.zeros(len(T), int)
    for a in range(0, len(E), 2000):
        e = E[a:a + 2000] - mid
        d = g.normal(size=(len(e), rays, 3)) * [1, 1, .5]
        d = (d / np.linalg.norm(d, axis=2)[..., None]).reshape(-1, 3)
        h = s.run(np.repeat(e, rays, 0).astype("f4"), d.astype("f4"))
        hit = h >= 0
        b = hit & (np.einsum("ij,ij->i", n[np.maximum(h, 0)], d) > 0)
        ok = np.repeat(b.reshape(-1, rays).sum(1) <= most[a:a + 2000] * np.maximum(hit.reshape(-1, rays).sum(1), 1), rays)
        behind += np.bincount(h[b & ok], minlength=len(T))
        met += np.bincount(h[hit & ok], minlength=len(T))
    return behind, met


def land(at, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    """Our ground between two corners, metres, as triangles seen from above."""
    (i0, j0), (i1, j1) = (np.floor(lo * UNITS / L.STEP).astype(int) - 40), (np.ceil(hi * UNITS / L.STEP).astype(int) + 40)
    i, j = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing="ij")
    z = np.array([at(int(x), int(y)) for x, y in zip(i.ravel(), j.ravel())], float).reshape(i.shape)
    V = np.stack([i * L.STEP, j * L.STEP, z], 2) / UNITS
    a, b, c, d = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])


def twinned(T: np.ndarray) -> np.ndarray:
    """Which triangles lie on another with the same corners: a face made to show both sides."""
    q = np.round(T * 200).astype(np.int64)
    k = np.unique(q.reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(-1, 3)
    _, at, n = np.unique(np.sort(k, axis=1), axis=0, return_inverse=True, return_counts=True)
    return n[at.ravel()] > 1


def double(f: Path) -> set[str]:
    """The pictures of a model's shapes that the game is told to draw from both sides."""
    from tools.places.assets import nifglb
    return {Path(str(s["tex"][0]).replace("\\", "/")).stem.lower() for s in nifglb.dump(f.read_bytes())["shapes"]
            if s.get("tex") and s["shader"].get("two_sided")}


def city(places: list[str]):
    """(triangles in metres, the number of the thing each is of, each thing's (model, sheet, id, whether both sides are drawn))."""
    table, T, own, names, memo = load(), [], [], [], {}
    for r in (r for p in places for r in K.rows_of(p)):
        f = K.model_file(r, table)
        if f not in memo:
            z, two = np.load(K.once(f)[1]), double(f)
            memo[f] = [(Path(str(t)).stem, z[f"P{k}"][z[f"J{k}"]], Path(str(t)).stem.lower() in two) for k, t in enumerate(z["tex"]) if not z["flat"][k]]
        for t, F, two in memo[f]:
            T.append(F @ (K.turn(*r["rot"]) * r["scale"]).T + np.array(r["pos"]) / UNITS)
            own.append(np.full(len(F), len(names)))
            names.append((f.stem, t, r["id"], two))
    return np.concatenate(T), np.concatenate(own), names


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(prog="python -m tools.places.kit_backs", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("places")
    a.add_argument("--eyes", type=int, default=8000)
    q = a.parse_args(argv)
    places, g = q.places.split(","), np.random.default_rng(0)
    T, own, names = city(places)
    P = L.paving(places) / UNITS
    at = L.ground(L.patched(places)[0])
    lo, hi = P[:, :2].min(0) - ROUND, P[:, :2].max(0) + ROUND
    field = np.array([(x, y, at(round(x * UNITS / L.STEP), round(y * UNITS / L.STEP)) / UNITS)
                      for x, y in g.uniform(lo, hi, (q.eyes // 2, 2))])
    E = np.concatenate([P[g.choice(len(P), q.eyes // 2)], field]) + [0, 0, EYE]
    behind, met = (x[:len(T)] for x in backs(np.concatenate([T, land(at, lo, hi)]), E))
    behind[np.array([two or t in K.LEAFY or t in K.CLOTH for _, t, _, two in names])[own] | twinned(T)] = 0
    size = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    by: dict = defaultdict(lambda: [0., 0, 0, "", None])
    for i in np.flatnonzero(behind > .5 * met):
        name, tex, who, _ = names[own[i]]
        v = by[name, tex]
        v[:3] = v[0] + size[i], v[1] + 1, v[2] + int(behind[i])
        v[3:] = who, (T[i].mean(0) * UNITS).round().astype(int).tolist()
    bad = {k: v for k, v in by.items() if v[0] > LEAST and v[2] >= OFTEN}
    print(f"{met.sum():,} glances met a face, {behind.sum():,} its back ({100 * behind.sum() / max(met.sum(), 1):.2f} in 100); "
          f"{len(bad)} models")
    for (m, t), v in sorted(bad.items(), key=lambda kv: -kv[1][2])[:40]:
        print(f"  {m} {t}: {v[0]:.1f} m2 in {v[1]} faces, met {v[2]} times; {v[3]} at {v[4]}")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
