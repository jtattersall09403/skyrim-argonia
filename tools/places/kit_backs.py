"""Which of a kit city's faces show a walker their back, which the game does not draw (skill place-kit-intake, 5a).

    ~/.argonia/bin/heavy python -m tools.places.kit_backs <place[,place]> [--rooms [Home1,Forge]]

A one-sided face is drawn from its front alone. A wall, a road's side or a roof turned about shows as a hole, with what lies
behind it in plain sight, and the kit's own pictures, which draw both sides, never show it. Eyes stand 1.7 m over the city's
paving and over the land round it, and look every way. What they meet from behind is charged to its model, but for leaves,
shapes the game draws from both sides and faces with a twin turned the other way. Our land
stands in the scene, so a wall's buried back is not met through a hill. Eyes under a one-sided floor or shut within a solid or
a house are left out. A model fails where a stretch of over LEAST square metres shows its
back to OFTEN glances or more. With --rooms it looks at the
places' rooms instead, one at a time, from every half metre of floor with headroom: the shell and each piece of furniture a
kit made, whoever placed it; there OWN square metres of back are enough. Exits 1 while a model fails."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K
from tools.places import kit_land as L
from tools.places.kit_intake import UNITS, load

EYE, BODY, ROUND, LEAST, OWN, OFTEN, OPEN, INSIDE = 1.7, .3, 60., .25, .02, 10, .5, .1     # the last two: the most backs an eye under open sky, or a roof, may meet and count


def backs(T: np.ndarray, E: np.ndarray, rays: int = 200, seed: int = 1, inside: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(times each triangle was met from behind, times met at all) from the eyes E."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    mid, s, g = T.reshape(-1, 3).mean(0), EmbreeScene(), np.random.default_rng(seed)
    TriangleMesh(s, np.ascontiguousarray(T - mid, "f4"))
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    up = s.run((E - mid).astype("f4"), np.tile(np.array([0, 0, 1], "f4"), (len(E), 1)))
    use = (up < 0) | (n[np.maximum(up, 0), 2] <= 0)
    E, most = E[use], np.where(up < 0, OPEN, INSIDE if inside is None else inside)[use]          # under a floor drawn from above alone: in a terrace, where nobody comes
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


def floors(T: np.ndarray, step: float = .5) -> np.ndarray:
    """Eyes over every half metre of a room's floor: with headroom, a body's room each way, something overhead, and a way
    between them. Hollows of the walls and the void under a raised floor are no part of the largest such ground."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    s = EmbreeScene()
    TriangleMesh(s, np.ascontiguousarray(T, "f4"))
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    lo, hi = T.min((0, 1)), T.max((0, 1))
    g = np.stack(np.meshgrid(np.arange(lo[0] + .13, hi[0], step), np.arange(lo[1] + .13, hi[1], step), indexing="ij"), -1).reshape(-1, 2)
    P, down, up, got = np.c_[g, np.full(len(g), hi[2] + 1)], np.array([0, 0, -1], "f4"), np.array([0, 0, 1], "f4"), []
    for _ in range(12):
        if not len(P):
            break
        o = np.ascontiguousarray(P, "f4")
        h, d = s.run(o, np.tile(down, (len(o), 1))), s.run(o, np.tile(down, (len(o), 1)), query="DISTANCE")
        P, h = P[h >= 0] - np.c_[np.zeros((int((h >= 0).sum()), 2)), d[h >= 0]], h[h >= 0]
        e = np.ascontiguousarray(P + [0, 0, .05], "f4")
        room = s.run(e, np.tile(up, (len(e), 1)), query="DISTANCE") if len(e) else np.zeros(0)
        got.append(P[(np.abs(n[h, 2]) > .7 * np.linalg.norm(n[h], axis=1)) & (room > EYE + .1) & (room < 40)] + [0, 0, EYE])
        P = P - [0, 0, .02]
    E = np.concatenate(got) if got else np.zeros((0, 3))
    if len(E) < 2:
        return E
    a = np.arange(8) * np.pi / 4
    side = np.c_[np.cos(a), np.sin(a), 0 * a]
    for z in (0, -.8):                                         # at the head and at the hip
        d = s.run(np.repeat(E + [0, 0, z], 8, 0).astype("f4"), np.tile(side, (len(E), 1)).astype("f4"), query="DISTANCE")
        E = E[(d.reshape(-1, 8) > BODY).all(1)]
        if len(E) < 2:
            return E
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    i, j = cKDTree(E * [1, 1, .5]).query_pairs(step * 1.5, output_type="ndarray").T
    v = E[j] - E[i]
    far = np.linalg.norm(v, axis=1)
    ok = (np.abs(v[:, 2]) < .6) & (s.run(E[i].astype("f4"), (v / far[:, None]).astype("f4"), query="DISTANCE") > far)
    n, at = connected_components(coo_matrix((np.ones(ok.sum()), (i[ok], j[ok])), (len(E), len(E))), False)
    return E[at == np.bincount(at).argmax()]


def rooms(place: str, only: set[str] | None = None) -> dict[str, list[dict]]:
    """Each room's rows that wear a kit's model."""
    table, out = load(), {}
    for f in sorted((K.ROOT / "newworld" / "places" / place / "spaces").glob("*/refs.jsonl")):
        if f.parent.name != "exterior" and (not only or f.parent.name in only):
            got = [r for r in map(json.loads, filter(str.strip, f.read_text().splitlines())) if r.get("base") in table]
            if got:
                out[f.parent.name] = got
    return out


def city(places: list[str], rows: list[dict] | None = None):
    """(triangles in metres, the number of the thing each is of, each thing's (model, sheet, id, whether both sides are drawn))."""
    table, T, own, names, memo = load(), [], [], [], {}
    for r in rows if rows is not None else (r for p in places for r in K.rows_of(p)):
        f = K.model_file(r, table)
        if f not in memo:
            z, two = np.load(K.once(f)[1]), double(f)
            memo[f] = [(Path(str(t)).stem, z[f"P{k}"][z[f"J{k}"]], Path(str(t)).stem.lower() in two) for k, t in enumerate(z["tex"]) if not z["flat"][k]]
        for t, F, two in memo[f]:
            T.append(F @ (K.turn(*r["rot"]) * (r.get("scale") or 1)).T + np.array(r["pos"]) / UNITS)
            own.append(np.full(len(F), len(names)))
            names.append((f.stem, t, r["id"], two))
    return np.concatenate(T), np.concatenate(own), names


def charge(T, own, names, behind, met, least: float) -> tuple[dict, int]:
    """({(model, sheet): [square metres, faces, times met, id, spot]} of what fails, backs met that count)"""
    behind = behind.copy()
    behind[np.array([two or t in K.LEAFY or t in K.CLOTH for _, t, _, two in names])[own] | twinned(T)] = 0
    size = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    by: dict = defaultdict(lambda: [0., 0, 0, "", None])
    for i in np.flatnonzero(behind > .5 * met):
        name, tex, who, _ = names[own[i]]
        v = by[name, tex]
        v[:3] = v[0] + size[i], v[1] + 1, v[2] + int(behind[i])
        v[3:] = who, (T[i].mean(0) * UNITS).round().astype(int).tolist()
    return {k: v for k, v in by.items() if v[0] > least and v[2] >= OFTEN}, int(behind.sum())


def tell(bad: dict, head: str) -> None:
    print(f"{head}; {len(bad)} models")
    for (m, t), v in sorted(bad.items(), key=lambda kv: -kv[1][2])[:40]:
        print(f"  {m} {t}: {v[0]:.2f} m2 in {v[1]} faces, met {v[2]} times; {v[3]} at {v[4]}")


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(prog="python -m tools.places.kit_backs", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("places")
    a.add_argument("--eyes", type=int, default=8000)
    a.add_argument("--rooms", nargs="?", const="", help="the places' rooms, or these alone")
    q = a.parse_args(argv)
    if q.rooms is not None:
        worst = False
        for p in q.places.split(","):
            for name, rows in rooms(p, set(filter(None, q.rooms.split(",")))).items():
                T, own, names = city([p], rows)
                E = floors(T)
                if not len(E):
                    print(f"{p}/{name}: no floor of a kit's to stand on")
                    continue
                behind, met = backs(T, E, 400, inside=OPEN)
                bad, n = charge(T, own, names, behind, met, OWN)
                worst |= bool(bad)
                tell(bad, f"{p}/{name}: {len(E)} eyes, {100 * n / max(met.sum(), 1):.2f} in 100 on a back")
        return worst
    places, g = q.places.split(","), np.random.default_rng(0)
    T, own, names = city(places)
    P = L.paving(places) / UNITS
    at = L.ground(L.patched(places)[0])
    lo, hi = P[:, :2].min(0) - ROUND, P[:, :2].max(0) + ROUND
    field = np.array([(x, y, at(round(x * UNITS / L.STEP), round(y * UNITS / L.STEP)) / UNITS)
                      for x, y in g.uniform(lo, hi, (q.eyes // 2, 2))])
    E = np.concatenate([P[g.choice(len(P), q.eyes // 2)], field]) + [0, 0, EYE]
    behind, met = (x[:len(T)] for x in backs(np.concatenate([T, land(at, lo, hi)]), E))
    bad, n = charge(T, own, names, behind, met, LEAST)
    tell(bad, f"{met.sum():,} glances met a face, {n:,} its back ({100 * n / max(met.sum(), 1):.2f} in 100)")
    return bool(bad)


if __name__ == "__main__":
    raise SystemExit(main())
