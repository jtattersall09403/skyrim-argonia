"""A finished kit-built place's streets as game models at Skyrim's cost: one drawn model for each 40 m square of ground.

    python -m tools.kits.economy.blocks <place[,place]> [--write] [--out <folder>] [--set px=.003 ...]

1. Each model is cut once to an error of 4 mm and remembered by its file; roof tiles take the kit's own far tiles, and a
   leaf made as a solid becomes one face.
2. Rays from every spot a walker's eye can be (the place's built walking mesh; where no plugin is built, its small file
   in tools/cloud_data/walk), from far watchers and from the open sky find the faces nothing sees, and for the rest the
   nearest eye that does. A tile of ground at a time, remembered by what stands in it.
3. Each placed copy is cut again to the eye nearest to it (`px` metres of error a metre of distance), and everything in a
   square is joined by material.
A light kit, whose models carry their shade in the colours of their corners, takes step 2 alone: it is right-sized as it
is made (a cut of 4 mm finds 2 faces in 100, and a coarser one opens the joints of its stones, which have no backs), but its
city still hides one face in seven. Its walkers' eyes are taken from what stands there, every top and the ground (`stands`);
every face that is left has the corners, normals and colours the kit gave it. Making it lighter is its maker's work.
Doors stay whole. `--out` leaves plain arrays a picture tool reads (tools/kits/shot.py). `--write` makes the game models
under ~/.argonia/derived and the place's kit_blocks.json, which the build reads (tools/places/kit_blocks.py)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from tools.kits import block as K
from tools.kits.economy import mesh as M
from tools.places import kit_blocks as B
from tools.places.kit_intake import DERIVED, load, pose_key
from tools.places.assets.resolve import when_free

ROOT = Path(__file__).resolve().parents[3]
CACHE = Path.home() / ".argonia" / "cache" / "kit-blocks"
LEAKS = Path.home() / ".argonia" / "state" / "kit-blocks"     # what each written cut left whole, by its first place
WALKS = ROOT / "tools" / "cloud_data" / "walk"                # walking meshes, where no plugin is built (tools/cloud_inputs.py)
UNITS = 70.0
FIRST = 0.004                                   # metres: the once-a-model cut
FINE = {"straw": .0015}                         # ... of what is made of strands no thicker than that
LEAFY = ("leaf", "moss")
TILES, FLAT = {"fired", "smoked"}, {"clay", "umber"}     # single roof tiles, and the tiled picture the far roofs wear
UNDER = TILES | {"shadow"}                              # the tiles and the black sheet that shuts the joints beneath them
# materials that are grain all over: a new face may take its picture from any old face it lies along. The others (a course
# of stones, a cloth, a sign, the end of a log) must stay in register with the faces beside them
GRAIN = {"amber", "basalt", "bronze", "cedar", "cord", "drift", "fired", "freestone", "glaze", "greyoak", "iron", "ivory",
         "madder", "oak", "patina", "plaster", "ochre", "rush", "shadow", "smoked", "straw", "wet", "worn"}
FIBRE = {"rush", "straw"}                               # thatch: a fringe's bundles are thinned, never made into blocks
GLANCE = 12.                                            # metres: how near a mended piece is taken to be seen from
CLOTH = {"brocade", "madder"}                            # hung cloth, two sides a hair apart
LAID = {"damp": "flags", "splash": "flags"}              # a wall with water runs, laid as ground, is paved instead
TILE, ROUND = 120.0, 60.0                       # metres: a tile of rays and what stands round it
SEEN_FROM: dict = {}                             # the eyes a light kit's blocks were judged from: `leave` hands them to the hole check
AIMED = 48                                       # eyes a face is asked from once more, of each of three crowds, before it goes
TOUCH = "~"                                      # after a material's name in leaks.json: that piece keeps each face that touches a seen one
SET = dict(px=.003, low=.012, high=.16, small=.1, drop=.012, least=.03, near=2.)


def turn(rx, ry, rz):
    """A placed thing's turn as Skyrim applies it."""
    a, b, c = -rx, -ry, -rz
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def short(*what) -> str:
    h = hashlib.sha1()
    for w in what:
        h.update(w if isinstance(w, bytes) else repr(w).encode())
    return h.hexdigest()[:12]


# ---- 1. each model once --------------------------------------------------------------------------------------------

def shapes(f: Path) -> dict:
    """A model's shapes joined by texture: {texture: (first shape's number, P, U, I)}. A shape painted in its corners'
    colours (a boat's red strake) stands apart, its texture followed by `#` and its paint, the mean of them."""
    npz, tex = K.decoded(f)
    z, got = np.load(npz), defaultdict(list)
    for i, t in enumerate(tex):
        if f"C{i}" in z and (z[f"C{i}"][:, :3] < .97).any():
            t += "#" + bytes(np.minimum(np.round(z[f"C{i}"][:, :3].mean(0) * 16) * 16, 255).astype("u1").tolist()).hex()
        got[t].append((i, z[f"P{i}"], z[f"U{i}"], z[f"I{i}"].reshape(-1, 3)))
    out = {}
    for t, v in got.items():
        at = np.cumsum([0] + [len(x[1]) for x in v[:-1]])
        out[t] = (v[0][0], np.concatenate([x[1] for x in v]), np.concatenate([x[2] for x in v]),
                  np.concatenate([x[3] + a for x, a in zip(v, at)]))
    return out


def paint(t: str, n: int) -> list:
    """[the corners' colours] of `n` corners under a key of `shapes`, or none where it is not painted."""
    return [np.tile(np.array([*bytes.fromhex(t.partition("#")[2]), 255], "f4") / 255, (n, 1))] if "#" in t else []


def once(f: Path) -> tuple[str, Path]:
    """A model's sheets after the first cut. A light kit's model is never cut (its blocks are joined from it as made, `as_made`), so it is
    given whole: a check that reads it judges what the game draws."""
    st, whole = f.stat(), shaded(f)
    out = CACHE / f"{f.stem}-{short('c6', st.st_mtime_ns, st.st_size, FIRST, *(['as made'] if whole else []))}.npz"
    if out.exists():
        return f.name, out
    far_file, near, arr, tex, donor = f.with_name(f.stem + "_lod_0.nif"), shapes(f), {}, [], []
    todo = [(t, f.name, *x) for t, x in near.items()]
    if far_file.is_file() and any(Path(t).stem in TILES for t in near):
        todo += [(t, far_file.name, *x) for t, x in shapes(far_file).items() if Path(t).stem in FLAT]
    for t, file, i, P, U, I in todo:
        name = Path(t).stem
        P, U, J = M.unwrap(P, U, I)
        if whole:
            pass
        elif name not in LEAFY:
            J = M.simplify(P, U, J, FINE.get(name, FIRST))
        elif "Ivy" in f.stem or "Creeper" in f.stem:
            P, U, J = M.leaves(P, U, J)
        if name in LAID and len(J) and not whole:
            up = M.face(P, J)[0][:, 2] > .75
            groups = [(t, J[~up]), (t.replace(f"{name}.dds", f"{LAID[name]}.dds"), J[up])]
        else:
            groups = [(t, J)]
        for t_, J in groups:
            if len(J):
                w, j = np.unique(J, return_inverse=True)
                k = len(tex)
                arr[f"P{k}"], arr[f"U{k}"], arr[f"J{k}"] = P[w].astype("f4"), U[w].astype("f4"), j.reshape(-1, 3).astype("i4")
                tex.append(t_)
                donor.append(f"{file}|{i}" if t_ == t else "")
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez(out, tex=np.array(tex), donor=np.array(donor), flat=np.array(["_lod_0" in x for x in donor]), **arr)
    return f.name, out


# ---- 2. what is seen, and from how near ------------------------------------------------------------------------------

def ways(places: list[str], plugin: Path | None = None) -> list[np.ndarray]:
    """The walking triangles, in metres, of each walking mesh of the built plugin near these places that joins 40 others;
    where no built plugin stands (a cloud session), those kept of each place in WALKS."""
    out = walked(places, plugin)
    if isinstance(out, list):
        return list({t.tobytes(): t for f in out for t in kept(f)}.values())         # one that two neighbours hold, once
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    from tools.places import check, reach
    lo, hi = around(places)
    navs = {k: n for k, n in check.plugin_navs(out).items() if str(n.space) == "exterior"}
    beside = reach.neighbours(navs, {})
    num = {k: i for i, k in enumerate(beside)}
    e = np.array([(num[a], num[b]) for a, v in beside.items() for b in v])
    part = connected_components(coo_matrix((np.ones(len(e)), e.T), (len(num),) * 2), directed=False)[1]
    big = np.bincount(part)[part] >= 40
    got = []
    for n in navs.values():
        v = np.asarray(n.verts, float).reshape(-1, 3)
        if not len(v) or (v[:, :2].max(0) < lo).any() or (v[:, :2].min(0) > hi).any():
            continue
        ok = np.array([(n.fk, i) in num and big[num[n.fk, i]] for i in range(len(n.tri))])
        if ok.any():
            got.append(v[np.asarray(n.tri, int).reshape(-1, 3)[ok]] / UNITS)
    if not got:
        raise SystemExit(f"{out} holds no walking mesh at {places}: give a plugin they are built in (--navmesh)")
    return got


def around(places: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """The box 60 m round the places' own pieces, in game units."""
    at = [np.array(r["pos"][:2]) for p in places for r in rows_of(p)]
    return np.min(at, 0) - 60 * UNITS, np.max(at, 0) + 60 * UNITS


def walked(places: list[str], plugin: Path | None = None) -> Path | list[Path]:
    """Where the places' walking mesh is read: the plugin given, else the built one, else each place's small file."""
    if plugin or (plugin := built()).is_file():
        return plugin
    files = [WALKS / f"{p}.npz" for p in places]
    if gone := [f for f in files if not f.is_file()]:
        raise SystemExit(f"no walking mesh to read: there is no built plugin {plugin}, and no small file "
                         f"{', '.join(map(str, gone))}. On the build machine `python -m tools.cloud_inputs walk "
                         f"{','.join(f.stem for f in gone)}` writes it; or give a built plugin (--navmesh)")
    return files


def kept(f: Path) -> list[np.ndarray]:
    """The walking triangles, in metres, of a small file `tools.cloud_inputs walk` wrote, a walking mesh at a time."""
    with np.load(f) as z:
        T, ends, made = z["V"].astype(float)[z["T"]] / UNITS, z["ends"].astype(int), z["built"]
    if not len(T):
        raise SystemExit(f"{f} holds no walking mesh: write it again on the build machine (python -m tools.cloud_inputs walk {f.stem})")
    print(f"walking mesh read from the small file {f}, of the plugin built {made}", file=sys.stderr)
    return np.split(T, ends[:-1])


def built() -> Path:
    from tools.places import check, outlink
    return (outlink.main_tree(ROOT) or ROOT) / "out" / "places" / "plugin" / check.B.PLUGIN


def eyes(places: list[str], org, plugin: Path | None = None) -> np.ndarray:
    """Every half metre a walker's eye can be: 1.7 m over the walking mesh."""
    out = walked(places, plugin)
    if isinstance(out, list):                      # small, and read afresh so each run says how old its walk is
        return stood(ways(places, plugin)) - org
    lo, hi = around(places)
    f = CACHE / f"eyes-{short(out.stat().st_mtime_ns, out.stat().st_size, places, lo.tolist(), hi.tolist())}.npy"
    if not f.exists():
        got = stood(ways(places, out))
        f.parent.mkdir(parents=True, exist_ok=True)
        np.save(f, got)
    return np.load(f) - org


def stood(walks: list[np.ndarray]) -> np.ndarray:
    got = [spread(t.astype("f4"), 1.)[0] for t in walks]
    return np.unique(np.round(np.concatenate(got) * 2) / 2, axis=0) + [0, 0, 1.7]


def spread(T, step: float):
    """Points inside triangles no farther than `step` apart, and each point's triangle."""
    n = np.ceil(np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1) / step).astype(int).clip(1, 300)
    P, I = [], []
    for k in np.unique(n):
        w = np.flatnonzero(n == k)
        i, j = np.meshgrid(np.arange(k), np.arange(k))
        q = i + j < k
        b = (np.stack([i[q], j[q]], 1) + 1 / 3) / k
        b = np.column_stack([b, 1 - b.sum(1)]).astype("f4")
        P.append(np.einsum("bk,tkd->tbd", b, T[w]).reshape(-1, 3))
        I.append(np.repeat(w, len(b)))
    return np.concatenate(P), np.concatenate(I)


def struck(scene, o, d, far=None):
    """Whether each ray meets something (within `far`)."""
    hit = np.empty(len(o), bool)
    for a in range(0, len(o), 1_000_000):
        q = slice(a, a + 1_000_000)
        t = scene.run(np.ascontiguousarray(o[q], "f4"), np.ascontiguousarray(d[q], "f4"), query="OCCLUDED",
                      dists=None if far is None else np.ascontiguousarray(far[q], "f4"))
        hit[q] = t != -1
    return hit


def seen(T, mine, leafy, E) -> np.ndarray:
    """For the triangles `mine` of the scene T: metres to the nearest eye that sees each; 60 where only a far watcher or
    the sky does; infinite where nothing does. Every face is asked at its rim too, corners and the middles of its sides. What stands outside the scene hides nothing, so a face is only ever kept
    that could have gone."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    from scipy.spatial import cKDTree
    scene = EmbreeScene()
    TriangleMesh(scene, np.ascontiguousarray(T, "f4"))
    W = T[mine]
    n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0])
    a = np.linalg.norm(n, axis=1)
    n = (n / np.maximum(a, 1e-12)[:, None]).astype("f4")
    c, X, I = W.mean(1), [W.mean(1)], [np.arange(len(W))]
    big = a / 2 > .005             # a pane behind a cross of bars has its middle hidden, not its corners
    for k in range(3):
        X.append((c + .8 * (W[:, k] - c))[big])
        I.append(np.flatnonzero(big))
    for k in range(3):
        for to in (W[:, k], (W[:, k] + W[:, k - 1]) / 2):
            X.append(c + .96 * (to - c))
            I.append(np.arange(len(W)))
    big = a / 2 > 2
    if big.any():
        p, i = spread(W[big], .8)
        X.append(p)
        I.append(np.flatnonzero(big)[i])
    X, I = np.concatenate(X).astype("f4"), np.concatenate(I)
    best, both = np.full(len(X), np.inf, "f4"), leafy[mine][I]
    few = E[np.random.default_rng(1).random(len(E)) < .06]
    # the nearest eyes to a roof stand under its eaves: the last are strewn so thin that some stand well back
    for eye, k, far in ((E, 12, 25.), (few, 16, 60.), (few[::12], 24, 60.)):
        if not len(eye):
            continue
        tree, eye = cKDTree(eye), eye.astype("f4")
        every = np.flatnonzero(~np.isfinite(best))
        for q in range(0, len(every), 1_000_000):
            todo = every[q:q + 1_000_000]
            d, j = tree.query(X[todo], k=k, distance_upper_bound=far)
            for r in range(k):
                w = np.flatnonzero(np.isfinite(d[:, r]) & ~np.isfinite(best[todo]))
                s = todo[w]
                if not len(s):
                    continue
                v = eye[j[w, r]] - X[s]
                l = np.linalg.norm(v, axis=1)
                u = v / l[:, None]
                f = np.einsum("ij,ij->i", u, n[I[s]])
                ok = (f > .02) | both[s]
                s, u, l, f = s[ok], u[ok], l[ok], f[ok]
                free = ~struck(scene, X[s] + u * .004 + n[I[s]] * (np.sign(f) * .004)[:, None], u, l - .05)
                best[s[free]] = l[free]
    sky = [(0, 0, 1)] + [(math.cos(b) * math.cos(e), math.sin(b) * math.cos(e), math.sin(e))
                         for e, m in ((.12, 12), (.6, 8)) for b in np.arange(m) * 2 * math.pi / m]
    for u in np.array(sky, "f4"):
        s = np.flatnonzero(~np.isfinite(best))
        f = n[I[s]] @ u
        ok = (f > .02) | both[s]
        s, f = s[ok], f[ok]
        U = np.broadcast_to(u, (len(s), 3))
        best[s[~struck(scene, X[s] + U * .004 + n[I[s]] * (np.sign(f) * .004)[:, None], U)]] = 60
    out = np.full(len(W), np.inf, "f4")
    np.minimum.at(out, I, best)
    return aimed(scene, W, n, leafy[mine], out, E)


def aimed(scene, W, n, both, out, E) -> np.ndarray:
    """The faces nothing has seen are asked once more before they go: each AIMED times over from other eyes, near and far, at
    another of its points each time. So a face is judged once, and no hole has to be found after the cut."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(2)
    for eye in (E, E[rng.random(len(E)) < .15], E[rng.random(len(E)) < .02]):
        if not len(eye):
            continue
        tree, eye, every = cKDTree(eye), eye.astype("f4"), np.flatnonzero(~np.isfinite(out))
        for q in range(0, len(every), 200_000):
            todo = every[q:q + 200_000]
            d, j = tree.query(W[todo].mean(1), k=AIMED, distance_upper_bound=60.)
            for r in range(AIMED):
                w = np.flatnonzero(np.isfinite(d[:, r]) & ~np.isfinite(out[todo]))
                s = todo[w]
                if not len(s):
                    continue
                b = np.sort(rng.random((len(s), 2)).astype("f4"), 1)
                x = np.einsum("nk,nkd->nd", np.column_stack([b[:, 0], b[:, 1] - b[:, 0], 1 - b[:, 1]]), W[s])
                v = eye[j[w, r]] - x
                l = np.linalg.norm(v, axis=1)
                u = v / l[:, None]
                f = np.einsum("ij,ij->i", u, n[s])
                ok = (f > 0) | both[s]
                s, x, u, l, f = s[ok], x[ok], u[ok], l[ok], f[ok]
                free = ~struck(scene, x + u * .004 + n[s] * (np.sign(f) * .001)[:, None], u, l - .05)
                out[s[free]] = l[free]
    return out


def faces(f: Path):
    """A model's triangles after the first cut, and which are leaves. A flat roof under its tiles hides nothing."""
    z = np.load(f)
    return (np.concatenate([z[f"P{i}"][z[f"J{i}"]] * (0 if z["flat"][i] else 1) for i in range(len(z["tex"]))]),
            np.concatenate([np.full(len(z[f"J{i}"]), Path(str(t)).stem in LEAFY) for i, t in enumerate(z["tex"])]))


def look(work) -> None:
    """One tile's `seen`, written to its file."""
    f, mine, use, near = work
    G = [(faces(a), p, R) for a, p, R in use]
    d = seen(np.concatenate([(t @ R.T + p).astype("f4") for (t, _), p, R in G]), np.arange(sum(len(t) for (t, _), *_ in G[:mine])),
             np.concatenate([leaf for (_, leaf), *_ in G]), near)
    np.save(f, d)


# ---- 3. each copy to its own eye, a square joined ---------------------------------------------------------------------

def beside(P, J, see) -> np.ndarray:
    """The faces that touch one of `see`, and those."""
    g = M.welded(P, 3)
    return np.isin(g, g[J[see]])[J].any(1)


def cut(P, U, J, d, name: str, o: dict, touch: bool = False):
    """One copy's shape of one material, in metres as placed: what nothing sees goes, each part is cut to the error its
    nearest eye allows. `touch`: a part keeps a face that touches a seen one, where the hole check found an edge open."""
    k = np.isfinite(d)
    if touch:
        k = beside(P, J, k)
    if name in CLOTH and len(J):                   # a cloth is whole or gone: a part of it is a tear
        part = M.parts(P, J)
        k = np.bincount(part, k)[part] > 0
        d = np.where(k & ~np.isfinite(d), d.min(), d)
    J, d = J[k], d[k]
    if not len(J):
        return P, U, J
    part = M.parts(P, J)
    n, T = part.max() + 1, P[J]
    lo, hi, D = np.full((n, 3), 1e9), np.full((n, 3), -1e9), np.full(n, 60.)
    np.minimum.at(lo, part, T.min(1))
    np.maximum.at(hi, part, T.max(1))
    np.minimum.at(D, part, np.where(np.isfinite(d), d, 60))
    size, D, leaf = np.linalg.norm(hi - lo, axis=1), np.maximum(D, o["near"]), name in LEAFY
    e = np.clip(o["px"] * D, o["low"], o["high"])
    thin = M.thinness(P, J, part, n)
    round_ = np.bincount(part, M.face(P, J)[1], n) / np.maximum(size, 1e-6)     # a thread: its length much its girth
    e = (np.where((round_ < .1 * size) & (thin > .004), np.maximum(round_ * .1, D * .0004), np.maximum(e, np.minimum(size * .2, .05))) if leaf
         else np.minimum(np.minimum(e, np.maximum(size * o["small"], o["low"] * .5)), np.maximum(thin * (.2 if name in FIBRE else .3), .002)))
    stays = (size > np.maximum(o["drop"] * D, o["least"]))[part]
    step = np.clip(np.ceil(np.log(e / o["low"]) / math.log(1.35) - 1e-6), -20, None).astype(int)[part]
    got = []
    few = (np.bincount(part, minlength=n)[part] <= 4) if leaf else np.zeros(len(J), bool)
    if (few & stays).any():
        got.append((P, U, J[few & stays]))
    before, todo = M.rim(P, J, part, n), stays & ~few

    def torn(W, F, c, s):
        """The parts this fit opened, left for a finer one: a face lost or turned is a hole seen from the street."""
        nonlocal todo
        have = np.bincount(part[todo & (step == s)], minlength=n) > 0
        bad = have & (M.rim(W, F, c, n) > before * 1.2 + .1 * size) if len(F) else np.zeros(n, bool)
        q = todo & (step == s) & bad[part]
        step[q] -= 3                                    # 0.4 of the error
        q &= step < -9                                  # finer than a millimetre and still torn: as it was made
        if q.any():
            got.append((P, U, J[q]))
            todo &= ~q
        return bad
    while todo.any():
        s = step[todo].max()
        err = float(o["low"] * 1.35 ** s)
        q = todo & (step == s)
        f = q & (thin[part] > 2.2 * err) & (not leaf) & ~((thin < .04)[part] & (name in FIBRE))
        if f.any():
            W, uv, F, c, bad = M.by_shape(P, U, J[f], part[f], err)
            bad = [] if name in GRAIN else bad
            open_ = torn(W, F, c, s)
            q &= ~open_[part]
            f &= ~open_[part]
            ok = ~np.isin(c, bad) & ~open_[c]
            ok[ok] = M.still_seen(W, F[ok], c[ok], P, J[f], part[f], np.isfinite(d[f]), err, n)
            F, uv = F[ok], uv[ok]
            got.append((W[F.ravel()], uv.reshape(-1, 2).astype("f4"), np.arange(len(F) * 3).reshape(-1, 3)))
            q &= ~f | np.isin(part, bad)
        if q.any():
            if name in CLOTH:              # one side cut and turned over, or the two would cross
                one = M.face_side(P, J[q], part[q], n)
                F = M.simplify(P, U, J[q][one], err)
                F = np.concatenate([F, F[:, ::-1]])
            else:
                F = M.simplify(P, U, J[q], err)
            if len(F) and not leaf:
                own = np.zeros(len(P), int)
                own[J[q].ravel()] = np.repeat(part[q], 3)
                if name not in CLOTH and name not in FIBRE:
                    open_ = torn(P, F, own[F[:, 0]], s)
                    q &= ~open_[part]
                    F = F[~open_[own[F[:, 0]]]]
                F = F[M.still_seen(P, F, own[F[:, 0]], P, J[q], part[q], np.isfinite(d[q]), err, n)]
            got.append((P, U, F))
        todo &= step != s
    got = [x for x in got if len(x[2])]
    if not got:
        return P, U, J[:0]
    at = np.cumsum([0] + [len(x[0]) for x in got[:-1]])
    return tuple(np.concatenate(x) for x in ([g[0] for g in got], [g[1] for g in got], [g[2] + a for g, a in zip(got, at)]))


def join(work) -> tuple[dict, Counter]:
    """One square: {texture: (donor "model|shape", P, U, N, I)} about its own middle, and triangles by model."""
    copies, mid, o = work
    out, by = defaultdict(list), Counter()
    for name, f, p, R, d, leaks in copies:
        z, q, scale = np.load(f), 0, np.linalg.norm(R[0])
        for i, t in enumerate(map(str, z["tex"])):
            J, name_ = z[f"J{i}"], Path(t).stem
            see, fit = d[q:(q := q + len(J))], o
            if name_ in leaks:                 # the hole check saw through this one from a walker's eye: whole, as from GLANCE
                see, fit = np.minimum(see, GLANCE), o | {k: o[k] / 2 for k in ("px", "low", "high", "small", "drop")}
            if z["flat"][i]:
                see = np.full(len(J), 60., "f4")
            elif name_ in UNDER and z["flat"].any():       # single tiles only where a walker can tell; else the flat roof
                see = np.where(see < 60, see, np.inf)
            # a folded sheet's two sides would cross if each were fitted alone; the flat roof is few triangles as it is
            P, U, J = (z[f"P{i}"] * scale, z[f"U{i}"], J) if z["flat"][i] else cut(z[f"P{i}"] * scale, z[f"U{i}"], J, see, name_, fit, name_ + TOUCH in leaks)
            if len(J):
                P, U, N, I = M.finish(P / scale, U, J)
                out[t].append((str(z["donor"][i]), (P @ R.T + p - mid).astype("f4"), U,
                               (N @ R.T / scale).astype("f4"), I))
                by[name] += len(I)
    done = {}
    for t, v in out.items():
        at = np.cumsum([0] + [len(x[1]) for x in v[:-1]])
        done[t] = (next((x[0] for x in v if x[0]), ""), *(np.concatenate([x[k] for x in v]) for k in (1, 2, 3)), np.concatenate([x[4] + a for x, a in zip(v, at)]))
    return done, by


# ---- a light kit ---------------------------------------------------------------------------------------------------

def shaded(f: Path) -> bool:
    """Whether a model carries its shade in its corners' colours."""
    return any(k.startswith("C") for k in np.load(K.decoded(f)[0]).files)


def light(files: set[Path]) -> bool:
    """Whether a place is of a light kit: most of its models are shaded so. A few of Gideon's plants are too, and it is cut."""
    return sum(map(shaded, files)) * 2 > len(files)


def as_made(f: Path) -> list:
    """A model's drawn shapes: [((picture, its look), "model|shape", P metres, UV, N, I, C)]"""
    from tools.places.assets import nifglb
    out = []
    for i, s in enumerate(nifglb.dump(f.read_bytes())["shapes"]):
        if s["hidden"] or not s["tris"]:
            continue
        m = np.asarray(s["m"], float).reshape(3, 4)
        look = short(sorted((k, repr(v)) for k, v in s["shader"].items() if k != "block"), repr(s.get("alpha")), [nifglb.tex_uri(t) if t else "" for t in s["tex"][1:]])
        C = np.asarray(s["C"], "f4") if s["C"] is not None else np.ones((len(s["P"]), 4), "f4")
        n = np.asarray(s["N"], float) @ m[:, :3].T
        out.append(((nifglb.tex_uri(s["tex"][0]), look), f"{f.name}|{i}", (s["P"] @ m[:, :3].T + m[:, 3]) / UNITS,
                    np.asarray(s["UV"], "f4"), n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None],
                    np.asarray(s["I"], "i4").reshape(-1, 3), C))
    return out


def cards(f: Path) -> list[bool]:
    """Of a model's drawn shapes, which show both their sides: leaves, cloth, whatever is cut out or made double."""
    from tools.places.assets import nifglb
    return [bool((s.get("alpha") or {}).get("flags", 0) & 513 or s["shader"].get("two_sided")) for s in nifglb.dump(f.read_bytes())["shapes"] if not s["hidden"] and s["tris"]]


def lean(shape: tuple, d, leaks: tuple | list = ()) -> tuple:
    """One copy's shape of a light kit (as `as_made` gives it) without the faces nothing sees, `d` its faces' metres to an eye. Where the
    hole check saw through it (`leaks`, the piece's materials), every face that touches a seen one stays too (TOUCH); seen through again, all."""
    key, donor, P, U, N, I, C = shape
    name = Path(key[0]).stem
    if name in leaks:
        return shape
    stay = np.isfinite(d)
    if name + TOUCH in leaks:
        stay = beside(P, I, stay)
    use, J = np.unique(I[stay], return_inverse=True)
    return key, donor, P[use], U[use], N[use], J.reshape(-1, 3).astype("i4"), C[use]


def stands(T, ground) -> np.ndarray:
    """Every half metre an eye can be among the triangles T and on the ground's: 1.7 m and .8 m (crouched) over each top a body has
    room on, open to the air by some way. The rooms inside the shells are shut on every side and have none.
    A roof or a wall's head that only a climber comes to counts as a street does."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    scene = EmbreeScene()
    TriangleMesh(scene, np.ascontiguousarray(np.concatenate([T, ground]), "f4"))
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    q = spread(np.concatenate([T[n[:, 2] > .5 * np.maximum(np.linalg.norm(n, axis=1), 1e-12)], ground]), 1.)[0]
    q = np.unique(np.round(q * 2) / 2, axis=0).astype("f4")
    up = np.tile(np.array([0, 0, 1], "f4"), (len(q), 1))
    q = q[~struck(scene, q + up * .3, up, np.full(len(q), 1.5, "f4"))] + [0, 0, 1.7]
    open_ = np.zeros(len(q), bool)
    for high in (.05, .3, .8, 1.4):
        for round_ in np.arange(12) * math.tau / 12 + high:
            w = np.flatnonzero(~open_)
            u = np.array([math.cos(round_) * math.cos(high), math.sin(round_) * math.cos(high), math.sin(high)], "f4")
            open_[w[~struck(scene, q[w], np.tile(u, (len(w), 1)))]] = True
    q = q[open_]
    return np.concatenate([q, q[::2] - [0, 0, .9]])


def earth(places: list[str], org, box, under: float) -> np.ndarray:
    """The ground about the box (metres) as triangles, `under` metres beneath where it lies: what hides a foundation."""
    from tools.places import kit_land as L
    at, k = L.ground(L.patched(places)[0]), L.STEP / UNITS
    (x0, y0), (x1, y1) = np.floor((box[0] + org[:2]) / k).astype(int), np.ceil((box[1] + org[:2]) / k).astype(int)
    V = np.array([[(i * L.STEP, j * L.STEP, at(i, j)) for j in range(y0, y1 + 1)] for i in range(x0, x1 + 1)]) / UNITS - org - [0, 0, under]
    a, b, c, d = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]
    return np.concatenate([np.stack(t, 2).reshape(-1, 3, 3) for t in ((a, b, c), (a, c, d))]).astype("f4")


def light_seen(places: list[str], org, rows: list, memo: dict) -> tuple[list, np.ndarray]:
    """(for each placed copy (file, place in metres, turn), its shapes' faces' metres to an eye, a list a copy; the eyes). Kept by
    what stands there."""
    f = CACHE / "light-{}.npy".format(short("l7", places, *((x[0].name, x[0].stat().st_mtime_ns, x[1].round(3).tobytes(), x[2].round(4).tobytes()) for x in rows)))
    if not f.exists():
        T = np.concatenate([(P @ R.T + p)[I] for x, p, R in rows for _, _, P, _, _, I, _ in memo[x]]).astype("f4")
        two = np.concatenate([np.full(len(s[5]), c) for x, *_ in rows for s, c in zip(memo[x], cards(x), strict=True)])
        g = earth(places, org, (T[..., :2].min((0, 1)) - 60, T[..., :2].max((0, 1)) + 60), .5)
        E = stands(T, g + np.array([0, 0, .5], "f4"))
        scene, two = np.concatenate([T, g]), np.concatenate([two, np.zeros(len(g), bool)])
        np.save(f, seen(scene, np.arange(len(T)), two, E))
        np.save(f.with_suffix(".eyes.npy"), E)
        print(f"seen from {len(E):,} eyes", flush=True)
    d, at, out = np.load(f), 0, []
    for x, *_ in rows:
        out.append([d[at:(at := at + len(s[5]))] for s in memo[x]])
    return out, np.load(f.with_suffix(".eyes.npy"))


def whole(copies: list, mid, memo: dict) -> dict:
    """One square of a light kit: {(picture, look): (donor, P, U, N, I, C)} about its middle. A copy may bring shapes of its own, `lean`."""
    out = defaultdict(list)
    for f, p, R, *own in copies:
        if f not in memo:
            memo[f] = as_made(f)
        scale = np.linalg.norm(R[0])
        for key, donor, P, U, N, I, C in own[0] if own else memo[f]:
            if not len(I):
                continue
            out[key].append((donor, (P @ R.T + p - mid).astype("f4"), U, (N @ R.T / scale).astype("f4"), I, C))
    done = {}
    for t, v in out.items():
        at = np.cumsum([0] + [len(x[1]) for x in v[:-1]])
        done[t] = (v[0][0], *(np.concatenate([x[k] for x in v]) for k in (1, 2, 3)),
                   np.concatenate([x[4] + a for x, a in zip(v, at)]), np.concatenate([x[5] for x in v]))
    return done


# ---- a place ---------------------------------------------------------------------------------------------------------

def rows_of(place: str) -> list[dict]:
    f = ROOT / "newworld" / "places" / place / "spaces" / "exterior" / "refs.jsonl"
    return [r for r in map(json.loads, f.read_text().splitlines()) if B.member(r)]


def model_file(row: dict, table: dict) -> Path:
    t = table[row["base"]]
    return DERIVED / f"argonia-{t['namespace']}" / "meshes" / t["model"].removeprefix("meshes/")


def origin(place: str) -> np.ndarray:
    """The corner of the squares nearest the place's pin, in metres: fixed while the pin is."""
    pin = next(r for r in map(json.loads, (ROOT / "newworld/story/data/db/place.jsonl").read_text().splitlines())
               if r.get("id") == place)
    return np.array([round(pin["world_x"] / UNITS / 20) * 20., round(pin["world_y"] / UNITS / 20) * 20., 0.])


def make(places: list[str], o: dict, jobs: int = 2, plugin: Path | None = None,
         only: set | None = None, leaks: dict | None = None) -> tuple[dict, np.ndarray]:
    """{(place, square): (middle, {texture: ...}, [rows])}, the origin all is about (metres)"""
    t0, table = time.time(), load()
    rows = [(p, r, model_file(r, table)) for p in places for r in rows_of(p)]
    org = origin(places[0])
    if light({f for *_, f in rows}):
        squares, memo = defaultdict(list), {f: as_made(f) for f in {f for *_, f in rows}}
        at = [(f, np.array(r["pos"]) / UNITS - org, turn(*r["rot"]) * r["scale"]) for _, r, f in rows]
        near, SEEN_FROM["eyes"] = light_seen(places, org, at, memo)
        first = sum(len(s[5]) for *_, f in rows for s in memo[f])
        for (p, r, f), (_, pos, R), D in zip(rows, at, near, strict=True):
            held = (leaks or {}).get(r["id"], ())
            own = [lean(s, d, held) for s, d in zip(memo[f], D, strict=True)]
            squares[p, tuple((pos[:2] // B.SQUARE).astype(int))].append((r, f, pos, R, own))
        out = {}
        for k in sorted(k for k in squares if not only or f"{k[1][0]}_{k[1][1]}" in only):
            mid = np.array([(k[1][0] + .5) * B.SQUARE, (k[1][1] + .5) * B.SQUARE, 0])
            out[k] = (mid, whole([x[1:] for x in squares[k]], mid, memo), [x[0] for x in squares[k]])
        print(f"a light kit: {len(out)} blocks, {first:,} triangles as made, {sum(len(g[4]) for _, q, _ in out.values() for g in q.values()):,} "
              f"triangles, {sum(len(q) for _, q, _ in out.values()):,} draws, {time.time() - t0:.0f}s")
        return out, org
    with ProcessPoolExecutor(jobs) as pool:
        A = dict(pool.map(once, sorted({f for *_, f in rows}), chunksize=4))
        geo = {n: faces(f)[0] for n, f in A.items()}
        at = [(np.array(r["pos"]) / UNITS - org, turn(*r["rot"]) * r["scale"]) for _, r, _ in rows]
        box = np.array([[(x := geo[f.name] @ R.T + p).min((0, 1)), x.max((0, 1))] for (*_, f), (p, R) in zip(rows, at)])
        print(f"{len(rows)} pieces, {sum(len(geo[f.name]) for *_, f in rows):,} triangles after the first cut, {time.time() - t0:.0f}s", flush=True)
        E, D = eyes(places, org, plugin), {}
        tiles = defaultdict(list)
        for i, (p, _) in enumerate(at):
            tiles[tuple((p[:2] // TILE).astype(int))].append(i)
        later = []
        for tile, mine in sorted(tiles.items()):
            lo, hi = np.array(tile) * TILE - ROUND, (np.array(tile) + 1) * TILE + ROUND
            own = set(mine)
            use = mine + [i for i in range(len(rows)) if i not in own and (box[i, 0, :2] < hi).all() and (box[i, 1, :2] > lo).all()]
            near = E[((E[:, :2] > lo) & (E[:, :2] < hi)).all(1)]
            f = CACHE / "seen-{}.npy".format(short("s5", near.round(1).tobytes(), *(
                (A[rows[i][2].name].name, at[i][0].round(3).tobytes(), at[i][1].round(4).tobytes()) for i in use)))
            if not f.exists():
                later.append((f, len(mine), [(A[rows[i][2].name], *at[i]) for i in use], near))
            D[tile] = (f, mine)
        print(f"{len(tiles)} tiles, {len(later)} to be looked at again", flush=True)
        for _ in pool.map(look, later):
            pass
        for f, mine in list(D.values()):
            d, q = np.load(f), 0
            for i in mine:
                n = len(geo[rows[i][2].name])
                D[i], q = d[q:q + n], q + n
        print(f"seen from {len(E):,} eyes, {len(tiles)} tiles, {time.time() - t0:.0f}s", flush=True)
        squares = defaultdict(list)
        for i, (p, r, f) in enumerate(rows):
            squares[p, tuple((at[i][0][:2] // B.SQUARE).astype(int))].append(i)
        keys = sorted(k for k in squares if not only or f"{k[1][0]}_{k[1][1]}" in only)
        mids = [np.array([(k[1][0] + .5) * B.SQUARE, (k[1][1] + .5) * B.SQUARE, 0]) for k in keys]
        work = [([(rows[i][2].name, A[rows[i][2].name], *at[i], D[i], (leaks or {}).get(rows[i][1]["id"], ())) for i in squares[k]], m, o) for k, m in zip(keys, mids)]
        out, by = {}, Counter()
        for k, m, (g, c) in zip(keys, mids, pool.map(join, work, chunksize=2)):
            out[k] = (m, g, [rows[i][1] for i in squares[k]])
            by += c
    tris = sum(len(x[4]) for _, g, _ in out.values() for x in g.values())
    print(f"{len(out)} blocks, {tris:,} triangles, {sum(len(g) for _, g, _ in out.values()):,} draws, {time.time() - t0:.0f}s")
    print("most:", ", ".join(f"{n.removesuffix('.nif')} {c:,}" for n, c in by.most_common(12)))
    return out, org


def write(places: list[str], got: dict, org, jobs: int = 3) -> None:
    """The game models and each place's kit_blocks.json."""
    from tools.kits.economy import nifs
    table, models, solids, lists = load(), [], {}, {p: [] for p in places}
    donors = {t: g[0] for _, groups, _ in got.values() for t, g in groups.items() if g[0]}
    for (place, sq), (mid, groups, rows) in got.items():
        t = table[rows[0]["base"]]
        folder, home = t["model"].rpartition("/")[0], DERIVED / f"argonia-{t['namespace']}" / "meshes"
        if not groups:
            continue
        name = f"{sq[0]}_{sq[1]}"
        model = f"{folder}/blocks/{place}_{name.replace('-', 'm')}.nif"
        P = np.concatenate([g[1] for g in groups.values()]) * UNITS
        models.append(dict(path=home / model, name=f"{place}_{name}", groups=[(home / folder / (d := (g[0] or donors[t]).split("|"))[0], int(d[1]), *g[1:], *(paint(t, len(g[1])) if isinstance(t, str) else [])) for t, g in groups.items()]))
        for r in rows:
            m = table[r["base"]]["model"].removeprefix("meshes/")
            solids[m] = (home / m, home / B.solid_model(m))
        lists[place].append({"name": name, "pos": [round(float(v), 2) for v in (mid + org) * UNITS], "model": model,
                             "bounds": [np.floor(P.min(0)).astype(int).tolist(), np.ceil(P.max(0)).astype(int).tolist()],
                             "drawn": B.drawn(table[r["base"]]["model"] for r in rows),
                             "members": {r["id"]: pose_key(r) for r in rows}})
    nifs.write_blocks(models, jobs)
    nifs.write_solids(list(solids.values()), jobs)
    for p, rows in lists.items():
        (ROOT / "newworld" / "places" / p / B.FILE).write_text(
            '{"blocks": [\n' + ",\n".join(json.dumps(b, separators=(",", ":")) for b in rows) + "\n]}\n")
    print(f"wrote {len(models)} block models, {len(solids)} collision models")


def leave(got: dict, org, out: Path) -> None:
    """Plain arrays for a picture tool, about the origin in blocks.json."""
    out.mkdir(parents=True, exist_ok=True)
    listed = {}
    for (place, sq), (mid, groups, rows) in got.items():
        name = f"{place}_{sq[0]}_{sq[1]}"
        np.savez(out / f"{name}.npz", tex=np.array([t.partition("#")[0] if isinstance(t, str) else t[0] for t in groups]),
                 **{f"{k}{i}": x for i, g in enumerate(groups.values()) for k, x in zip("PUNIC", g[1:])})
        listed[name] = [(mid + org).tolist(), sum(len(g[4]) for g in groups.values()), len(groups), len(rows)]
    (out / "blocks.json").write_text(json.dumps(listed))
    if SEEN_FROM:
        np.save(out / "eyes.npy", SEEN_FROM["eyes"])


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("places")
    a.add_argument("--write", action="store_true")
    a.add_argument("--out", type=Path)
    a.add_argument("--set", nargs="*", default=[], help="name=value of " + ", ".join(SET))
    a.add_argument("--navmesh", type=Path, help="a built places plugin that holds these places (else the main tree's, else each place's small file in tools/cloud_data/walk)")
    a.add_argument("--only", help="only these squares, by name (2_-3,...): a quick trial, never with --write")
    a.add_argument("--mend", type=Path, help="leaks.json of the hole check: these pieces' materials get back what touches a seen face, or all, cut half as far "
                                                 "(else those of the last cut that was written, LEAKS)")
    a.add_argument("--jobs", type=int, default=2, help="2 is 6 GB while the rays are cast")
    q = a.parse_args(argv)
    if q.only and q.write:
        a.error("--write takes the whole place")
    places = q.places.split(",")
    last = LEAKS / f"{places[0]}.json"
    q.mend = q.mend or (last if last.is_file() else None)
    got, org = make(places, SET | {k: float(v) for k, _, v in (s.partition("=") for s in q.set)}, q.jobs, q.navmesh,
                    set(q.only.split(",")) if q.only else None, json.loads(q.mend.read_text()) if q.mend else None)
    if q.out:
        leave(got, org, q.out)
    if q.write:
        when_free()          # an update of the play machine reads the models these replace
        write(places, got, org, q.jobs)
        if q.mend and q.mend != last:
            last.parent.mkdir(parents=True, exist_ok=True)
            last.write_bytes(q.mend.read_bytes())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
