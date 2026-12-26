"""Does the cut city still stop every glance the uncut one stops? Run it on every cut, before any picture.

    ~/.argonia/bin/heavy python -m tools.kits.economy.holes <place,place> <folder of blocks --out> [--navmesh plugin]

Rays go from walkers' eyes all over the city into the pieces as they were made and into the street blocks. A ray that
flies on through the cut city, or strikes a face from behind, has found a hole. Each is charged to the piece it should
have struck. A piece is listed, and fails the cut, where a hole wider than a degree of the eye is open in it (wide_open), or
more than one in twenty of the glances it met went through. The list is left in the folder as leaks.json:
`blocks ... --mend <folder>/leaks.json` gives those pieces back the faces that touch
a seen one, and a piece that leaks once more all of its faces, in under three minutes."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K

WIDE, REACH, DEEP, SHARE, LEAST, FRONT = 100., 60., .3, .05, 12, .0005


def glass(uncut, cut, soft, leaf=None):
    """Asks glances of the city before and after its cut: a function of (their eyes, their ways) that gives (the uncut face each ray strikes
    or -1, whether the cut lets it through, metres to the uncut face). `soft` faces of the uncut are leaves, `leaf` those of the cut: a leaf
    and a cloth show both sides."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    scenes = []
    for T in (uncut, cut):
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])          # of two faces back to back in one plane, the one that looks at the eye is met
        s = EmbreeScene()
        TriangleMesh(s, np.ascontiguousarray(T + (n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None] * FRONT)[:, None], "f4"))
        scenes.append(s)

    def side(T, h, d):
        return np.einsum("ij,ij->i", np.cross(T[h, 1] - T[h, 0], T[h, 2] - T[h, 0]), d)

    def cast(o, d):
        a, b = (s.run(np.ascontiguousarray(o, "f4"), np.ascontiguousarray(d, "f4"), output=1) for s in scenes)
        ia, ib = a["primID"].astype(int), b["primID"].astype(int)
        ok = (ia >= 0) & (a["tfar"] < REACH * .8)
        ok[ok] = side(uncut, ia[ok], d[ok]) < 0
        ok &= ~soft[np.maximum(ia, 0)]
        gone = (ib < 0) | (b["tfar"] > a["tfar"] + DEEP)
        back = np.zeros(len(ib), bool)
        h = ib >= 0
        back[h] = (side(cut, ib[h], d[h]) > 0) & (True if leaf is None else ~leaf[ib[h]])
        return np.where(ok, ia, -1), ok & (gone | (back & (b["tfar"] < a["tfar"] + DEEP))), np.where(ia >= 0, a["tfar"], np.inf)
    return cast


def through(uncut, cut, o, d, soft, leaf=None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """`glass`, asked once."""
    return glass(uncut, cut, soft, leaf)(o, d)


def land(at, org, mid) -> np.ndarray:
    """The ground about a tile as triangles, metres, a hand under where it lies: it hides the foot of a road wall."""
    from tools.places import kit_land as L
    lo, hi = ((np.array(q) + org[:2]) * K.UNITS / L.STEP for q in (mid - WIDE / 2 - REACH, mid + WIDE / 2 + REACH))
    x, y = (np.arange(int(np.floor(a)), int(np.ceil(b)) + 1) for a, b in zip(lo, hi))
    V = np.array([[(i * L.STEP, j * L.STEP, at(i, j)) for j in y] for i in x]) / K.UNITS - org - [0, 0, .1]
    a, b, c, d = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    return np.concatenate([np.stack(t, 2).reshape(-1, 3, 3) for t in ((a, b, c), (a, c, d))]).astype("f4")


def indoors(far: np.ndarray, most: float = 15.) -> np.ndarray:
    """Of eyes (rows) by the metres each glance flies, those shut in on every side: the walking mesh has patches inside
    the solid shells of houses, where nobody comes."""
    return far.max(1) < most


def look(places: list[str], folder: Path, plugin: Path | None, eyes: int, rays: int):
    table, org, rng = K.load(), K.origin(places[0]), np.random.default_rng(0)
    rows = [r for p in places for r in K.rows_of(p) if r["kind"] != "door"]
    at = np.array([r["pos"] for r in rows]) / K.UNITS - org
    listed = json.loads((folder / "blocks.json").read_text())
    E = np.load(folder / "eyes.npy") if (folder / "eyes.npy").is_file() else K.eyes(places, org, plugin)        # a light kit's own (blocks.py `stands`)
    files, memo = {K.model_file(r, table) for r in rows}, {}
    both = K.LEAFY + (tuple({Path(s[0][0]).stem for f in files for s, c in zip(K.as_made(f), K.cards(f), strict=True) if c}) if (folder / "eyes.npy").is_file() else ())

    def model(f):
        if f not in memo:
            z = np.load(K.once(f)[1])
            memo[f] = [(Path(str(t)).stem, z[f"P{k}"][z[f"J{k}"]]) for k, t in enumerate(z["tex"]) if not z["flat"][k]]
        return memo[f]
    from tools.places import kit_land as L
    at_ = L.ground(L.patched(places)[0])
    met, lost, open_, where = defaultdict(int), defaultdict(int), defaultdict(int), {}
    for tile in np.unique((E[:, :2] // WIDE).astype(int), axis=0):
        mine = E[((E[:, :2] // WIDE).astype(int) == tile).all(1)]
        mid = (tile + .5) * WIDE
        near = [i for i in range(len(rows)) if np.abs(at[i, :2] - mid).max() < WIDE / 2 + REACH]
        if not near or len(mine) < 50:
            continue
        G, soft, own, names = [], [], [], []
        for i in near:
            f = K.model_file(rows[i], table)
            for t, T in model(f):
                G.append((T @ (K.turn(*rows[i]["rot"]) * rows[i]["scale"]).T + at[i]).astype("f4"))
                soft.append(np.full(len(T), t in both))
                own.append(np.full(len(T), len(names)))
                names.append((f.stem, t, i))
        C, leaf = [], []
        for n, (m, *_) in listed.items():
            m = np.array(m) - (org if abs(m[0]) > 1000 else 0)
            if np.abs(m[:2] - mid).max() < WIDE / 2 + REACH + 20:
                z = np.load(folder / f"{n}.npz")
                C += [(z[f"P{k}"][z[f"I{k}"]] + m).astype("f4") for k in range(len(z["tex"]))]
                leaf += [np.full(len(z[f"I{k}"]), Path(str(t)).stem in both + tuple(K.CLOTH)) for k, t in enumerate(z["tex"])]
        G.append(land(at_, org, mid))         # to both, and nothing is asked of it
        C.append(G[-1])
        soft.append(np.ones(len(G[-1]), bool))
        own.append(np.full(len(G[-1]), len(names)))
        leaf.append(np.ones(len(G[-1]), bool))
        e = mine[rng.integers(0, len(mine), eyes)]
        d = rng.normal(size=(eyes, rays, 3)) * [1, 1, .45] + [0, 0, .12]
        d = (d / np.linalg.norm(d, axis=2)[..., None]).reshape(-1, 3)
        o = np.repeat(e, rays, 0)
        c = np.array([*mid, 0])
        cast = glass(np.concatenate(G) - c, np.concatenate(C) - c, np.concatenate(soft), np.concatenate(leaf))
        hit, hole, far = cast(o - c, d)
        inside = np.repeat(indoors(far.reshape(eyes, rays)), rays)
        hit, hole = np.where(inside, -1, hit), hole & ~inside
        own = np.concatenate(own)
        for r in wide_open(cast, o - c, d, hole, rng):
            open_[names[own[hit[r]]]] += 1
            where[names[own[hit[r]]]] = (o[r].round(1).tolist(), d[r].round(2).tolist())
        print(f"  {tile.tolist()}: {len(own):,} faces, {hole.sum():,} of {(hit >= 0).sum():,} through", flush=True)
        for j, n in zip(*np.unique(own[hit[hit >= 0]], return_counts=True)):
            met[names[j]] += int(n)
        for j, n in zip(*np.unique(own[hit[hole]], return_counts=True)):
            lost[names[j]] += int(n)
        for r in np.flatnonzero(hole):
            where.setdefault(names[own[hit[r]]], (o[r].round(1).tolist(), d[r].round(2).tolist()))
    return met, lost, open_, where, rows


def wide_open(cast, o, d, hole, rng, cone=np.radians(1.), n=48) -> np.ndarray:
    """Of the glances that went through, those with a hole about them: most of a cone of one degree, 9 cm across at 2.5 m,
    goes through too. The rest passed a cut edge. A share of a piece's glances never tells: a long wall's hole is few of them."""
    r = np.flatnonzero(hole)
    if not len(r):
        return r
    D = np.repeat(d[r], n, 0) + rng.normal(size=(len(r) * n, 3)) * cone / 2
    D /= np.linalg.norm(D, axis=1)[:, None]
    h = cast(np.repeat(o[r], n, 0), D.astype(d.dtype))[1]
    return r[h.reshape(-1, n).mean(1) > .6]


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("places")
    a.add_argument("folder", type=Path)
    a.add_argument("--navmesh", type=Path)
    a.add_argument("--eyes", type=int, default=2500, help="a tile of 100 m")
    a.add_argument("--rays", type=int, default=200, help="an eye")
    q = a.parse_args(argv)
    met, lost, open_, where, rows = look(q.places.split(","), q.folder, q.navmesh, q.eyes, q.rays)
    bad = sorted((k for k in lost if open_[k] or lost[k] >= LEAST and lost[k] > SHARE * met[k]), key=lambda k: (-open_[k], -lost[k]))
    print(f"{sum(met.values()):,} glances, {sum(lost.values()):,} through the cut ({100 * sum(lost.values()) / max(sum(met.values()), 1):.2f} in 100)")
    f = q.folder / "leaks.json"                        # what `blocks --mend` leaves whole; it only ever grows
    leaks = defaultdict(set, {k: set(v) for k, v in (json.loads(f.read_text()) if f.exists() else {}).items()})
    for _, tex, i in bad:
        mine = leaks[rows[i]["id"]]
        mine.add(tex if tex + K.TOUCH in mine else tex + K.TOUCH)          # first the faces that touch a seen one; if it leaks once more, all
    f.write_text(json.dumps({k: sorted(v) for k, v in sorted(leaks.items())}, indent=0))
    kinds = defaultdict(lambda: [0, 0, 0])
    for k in bad:
        v = kinds[k[:2]]
        v[0], v[1], v[2] = v[0] + 1, v[1] + lost[k], v[2] + met[k]
    for (model, tex), (n, l, m) in sorted(kinds.items(), key=lambda x: -x[1][1])[:40]:
        k = max((b for b in bad if b[:2] == (model, tex)), key=lambda b: lost[b])
        print(f"  {model} {tex}: {n} placed, {l} of {m} glances through; {rows[k[2]]['id']} from {where[k][0]} along {where[k][1]}")
    print(f"{len(bad)} shapes with holes")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
