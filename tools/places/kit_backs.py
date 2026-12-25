"""Which of a kit city's faces show a walker their back, which the game does not draw (skill place-kit-finish, Backs and walked surfaces).

    ~/.argonia/bin/heavy python -m tools.places.kit_backs <place[,place]> [--rooms [Home1,Forge]]

A one-sided face is drawn from its front alone. A wall, a road's side or a roof turned about shows as a hole, with what lies
behind it in plain sight, and the kit's own pictures, which draw both sides, never show it. Eyes stand 1.7 m over the city's
paving and over the land round it, and look every way. What they meet from behind is charged to its model, but for leaves,
shapes the game draws from both sides and sheets laid twice, once for each side. Our land
stands in the scene, so a wall's buried back is not met through a hill. Eyes under a one-sided floor or shut within a solid or
a house are left out. A model fails where a stretch of over LEAST square metres shows its
back to OFTEN glances or more. With --rooms it looks at the
places' rooms instead, one at a time, from every half metre of floor with headroom: the shell and each piece of furniture a
kit made, whoever placed it; there OWN square metres of back are enough. The outdoor run also lists each street door whose leaf
nobody sees from the step before it, with what stands in the way (`shut`). Exits 1 while a model or a door fails."""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K
from tools.places import kit_land as L
from tools.places.kit_intake import UNITS, load

EYE, BODY, ROUND, LEAST, OWN, OFTEN, OPEN, INSIDE = 1.7, .3, 60., .25, .02, 10, .5, .1
DEPTH = .005     # a drawn face this near behind a back, metres, is the sheet's other side; a thin mat turned inside out has more between
# OPEN and INSIDE: the most backs an eye under open sky, or a roof, may meet and count


def backs(T: np.ndarray, E: np.ndarray, rays: int = 200, seed: int = 1, inside: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(times each triangle was met from behind, times met at all) from the eyes E."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    mid, s, g = T.reshape(-1, 3).mean(0), EmbreeScene(), np.random.default_rng(seed)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    # each face a fifth of a millimetre out on its own front: of a sheet laid twice, however cut, the side that faces the eye is met first
    out = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None] * .0002
    TriangleMesh(s, np.ascontiguousarray(T - mid + out[:, None], "f4"))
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
        k = np.flatnonzero(b)                                  # a back with a drawn face close behind it is the edge of a sheet laid twice
        if len(k):
            o = np.repeat(e, rays, 0)[k]
            far = s.run(o.astype("f4"), d[k].astype("f4"), query="DISTANCE")
            o = (o + d[k] * (far + .001)[:, None]).astype("f4")
            j, gap = s.run(o, d[k].astype("f4")), s.run(o, d[k].astype("f4"), query="DISTANCE")
            m = n[np.maximum(j, 0)]
            lean = np.einsum("ij,ij->i", m, d[k]) / np.maximum(np.linalg.norm(m, axis=1), 1e-12)
            b[k[(j >= 0) & (lean < 0) & (gap * -lean < DEPTH)]] = False
        k = np.flatnonzero(b)                                  # a ray along the joint of two triangles can slip between them: a real opening is open from close by too
        if len(k):
            eye, first = np.repeat(e, rays, 0)[k], h[k]
            spot = eye + d[k] * s.run(eye.astype("f4"), d[k].astype("f4"), query="DISTANCE")[:, None]
            for _ in range(3):
                near = eye + g.uniform(-.006, .006, eye.shape)
                v = spot - near
                v /= np.linalg.norm(v, axis=1)[:, None]
                j = s.run(near.astype("f4"), v.astype("f4"))
                b[k[(j != first) & (np.einsum("ij,ij->i", n[np.maximum(j, 0)], v) <= 0)]] = False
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
            two = double(f)                                    # the model as the kit gave it, never `K.once`'s cut, whose own gaps are `holes`' to find
            memo[f] = [(Path(t).stem, P[I], Path(t).stem.lower() in two) for t, (_, P, _, I) in K.shapes(f).items()]
        for t, F, two in memo[f]:
            T.append(F @ (K.turn(*r["rot"]) * (r.get("scale") or 1)).T + np.array(r["pos"]) / UNITS)
            own.append(np.full(len(F), len(names)))
            names.append((f.stem, t, r["id"], two))
    return np.concatenate(T), np.concatenate(own), names


def charge(T, own, names, behind, met, least: float) -> tuple[dict, int]:
    """({(model, sheet): [square metres, faces, times met, id, spot]} of what fails, backs met that count)"""
    behind = behind.copy()
    behind[np.array([two or t in K.LEAFY or t in K.CLOTH for _, t, _, two in names])[own]] = 0
    size = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    by: dict = defaultdict(lambda: [0., 0, 0, "", None])
    for i in np.flatnonzero(behind > .5 * met):
        name, tex, who, _ = names[own[i]]
        v = by[name, tex]
        v[:3] = v[0] + size[i], v[1] + 1, v[2] + int(behind[i])
        v[3:] = who, (T[i].mean(0) * UNITS).round().astype(int).tolist()
    return {k: v for k, v in by.items() if v[0] > least and v[2] >= OFTEN}, int(behind.sum())


def leaves_of(place: str) -> list[dict]:
    """The kit's own street door leaves of a place that open on a room."""
    f = L.ROOT / "newworld" / "places" / place / "spaces" / "exterior" / "refs.jsonl"
    rows = (json.loads(x) for x in f.read_text().splitlines() if x.strip())
    got = [r for r in rows if r.get("kit") and not r.get("removed") and (r.get("door") or {}).get("to_space", "exterior") != "exterior"]
    # of a pair, the leaf that hangs turned about looks into the house: its partner is looked at
    return [r for r in got if not any(q["id"] < r["id"] and q["door"]["to_space"] == r["door"]["to_space"] and math.dist(q["pos"], r["pos"]) < 200
                                      and math.cos(q["rot"][2] - r["rot"][2]) < 0 for q in got)]


def shut(T: np.ndarray, own: np.ndarray, names: list, doors: dict[str, np.ndarray], step: float = .9) -> list[str]:
    """The street doors behind a wall: fewer than half of nine sight lines from `step` metres before the leaf (its -y side)
    reach it. `doors` is {row id: the turn of its leaf}. A post or a pot further out than that is walked round (`clear_ways`)."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    ids, out, lo_, hi_ = np.array([n[2] for n in names]), [], T.min(1), T.max(1)
    for who, turn in doors.items():
        mine = ids[own] == who
        if not mine.any():
            continue
        P = T[mine].reshape(-1, 3)
        q = (P - P.mean(0)) @ turn
        lo, hi, front = q.min(0), q.max(0), -turn[:, 1]
        near = np.flatnonzero((lo_ < P.mean(0) + 8).all(1) & (hi_ > P.mean(0) - 8).all(1))
        s = EmbreeScene()
        TriangleMesh(s, np.ascontiguousarray(T[near] - P.mean(0), "f4"))
        O = np.array([turn @ [lo[0] + u * (hi[0] - lo[0]), lo[1] - step, lo[2] + v * (hi[2] - lo[2])]
                      for u in (.25, .5, .75) for v in (.35, .6, .85)])
        h = s.run(O.astype("f4"), np.tile(-front, (9, 1)).astype("f4"))
        met = [names[own[near[i]]] if i >= 0 else ("nothing", "", "", False) for i in h]
        if sum(m[2] == who for m in met) < 5:
            way = Counter(f"{m[0]} {m[1]}".strip() for m in met if m[2] != who).most_common(1)[0][0]
            out.append(f"{who} at {(P.mean(0) * UNITS).round().astype(int).tolist()}: {way} stands before it")
    return out


def tell(bad: dict, head: str) -> None:
    print(f"{head}; {len(bad)} models")
    for (m, t), v in sorted(bad.items(), key=lambda kv: -kv[1][2])[:40]:
        print(f"  {m} {t}: {v[0]:.2f} m2 in {v[1]} faces, met {v[2]} times; {v[3]} at {v[4]}")


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("kit_backs")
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
    leaves = [r for p in places for r in leaves_of(p)]
    closed = shut(*city([], [r for p in places for r in K.rows_of(p)] + leaves), {r["id"]: K.turn(*r["rot"]) for r in leaves}) if leaves else []
    print(f"{len(leaves)} street doors, {len(closed)} behind a wall", *closed, sep="\n  ")
    return bool(bad or closed)


if __name__ == "__main__":
    raise SystemExit(main())
