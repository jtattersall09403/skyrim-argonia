"""Closed insides carry no walking mesh. A building shell whose rooms are elsewhere (a house of a kit, a lean-to's
back, a podium) stands on ground or a floor the mesher finds walkable, so each shut shell got a scrap of mesh nobody
can walk to; a person whose spot lay within reach of one was found walking about inside the walls (Gideon, F010).

An island of the outside mesh is shut in when a body on it can get nowhere: from its triangles the free ground is
flooded in plan on a GRID raster, stopped by every solid that crosses the band a body fills over the island's own level
(BAND: over a climb, under a head). A flood that reaches the main mesh or leaves the island's surroundings (MARGIN) is
open and the island stays (a roof's top, a ledge, a yard a step away: Skyrim leaves its own unlinked ground too), and
so does one with no main mesh near its level (a walled walk or a terrace aloft, which no one below is put on); any
other is a closed inside. The solids are the real collision triangles, sliced at the band's levels, never
their boxes.

`drop` takes the closed insides out of the mesh a build made (kit places, build.exterior_navmesh, after the seams are
joined); `left` finds any still in a built place's files (check.check_navmesh)."""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

GRID = 8.0
BAND = (36.0, 56.0, 76.0, 96.0, 116.0)   # over the climb (32), under the walking capsule's head (119.5, reach.BODY_HEIGHT)
MARGIN = 1024.0
LEVEL = 200.0   # main mesh this near the island's level in height, met by the flood, is a way out


def solids(ctx: dict) -> np.ndarray:
    """A built place's outdoor collision triangles, as its walking mesh was made from them (the build's stored navmesh
    inputs beside its plan), else read again from its pieces."""
    import pickle
    if "solids" not in ctx:
        got = None
        try:
            got = pickle.loads((ctx["shard"] / "navinputs.pkl").read_bytes())["inputs"]["objects"]
        except (OSError, KeyError, EOFError, pickle.UnpicklingError):
            from tools.places import build as B
            got = B.collision_objects(ctx["plan"]["refs"])[0]
        ctx["solids"] = np.asarray(got if got is not None else [], float).reshape(-1, 3, 3)
    return ctx["solids"]


def walls_near(objects: np.ndarray, pos, reach: float) -> np.ndarray:
    """The segments the solids make at a body's height round a point standing at `pos`."""
    if not len(objects):
        return np.zeros((0, 4))
    lo, hi = objects.min(axis=1), objects.max(axis=1)
    p = np.asarray(pos, float)
    on = (hi[:, :2] >= p[:2] - reach).all(axis=1) & (lo[:, :2] <= p[:2] + reach).all(axis=1) & \
        (hi[:, 2] > p[2] + BAND[0]) & (lo[:, 2] < p[2] + BAND[-1])
    return sliced(objects[on], [p[2] + b for b in BAND])


def sliced(objects: np.ndarray, zs) -> np.ndarray:
    """Where the triangles cross each of the levels: segments [[x0, y0, x1, y1], ...]."""
    out = []
    for z in zs:
        d = objects[:, :, 2] - z
        for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):   # the corner alone on its side of the level
            on = (d[:, a] > 0) != (d[:, b] > 0)
            on &= (d[:, a] > 0) != (d[:, c] > 0)
            if not on.any():
                continue
            t, da, db, dc = objects[on], d[on, a], d[on, b], d[on, c]
            p = t[:, a, :2] + (t[:, b, :2] - t[:, a, :2]) * (da / (da - db))[:, None]
            q = t[:, a, :2] + (t[:, c, :2] - t[:, a, :2]) * (da / (da - dc))[:, None]
            out.append(np.concatenate([p, q], axis=1))
    return np.concatenate(out) if out else np.zeros((0, 4))


def _marks(segs: np.ndarray, lo, shape) -> np.ndarray:
    """The raster cells the segments pass through (sampled each half cell, so a wall is never leaked through)."""
    wall = np.zeros(shape, bool)
    if not len(segs):
        return wall
    n = np.ceil(np.linalg.norm(segs[:, 2:] - segs[:, :2], axis=1) / (GRID / 2)).astype(int) + 1
    i = np.repeat(np.arange(len(segs)), n)
    f = (np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n)) / np.maximum(np.repeat(n, n) - 1, 1)
    c = np.floor((segs[i, :2] + (segs[i, 2:] - segs[i, :2]) * f[:, None] - lo) / GRID).astype(int)
    c = c[((c >= 0) & (c < shape)).all(axis=1)]
    wall[c[:, 0], c[:, 1]] = True
    return wall


def _cover(tris: np.ndarray, lo, shape) -> np.ndarray:
    """The raster cells whose middles the triangles cover in plan (each triangle's own middle always)."""
    got = np.zeros(shape, bool)
    for t in tris[:, :, :2]:
        c = np.floor((t.mean(axis=0) - lo) / GRID).astype(int)
        if ((c >= 0) & (c < shape)).all():
            got[c[0], c[1]] = True
        a = np.clip(np.floor((t.min(axis=0) - lo) / GRID).astype(int), 0, None)
        b = np.minimum(np.floor((t.max(axis=0) - lo) / GRID).astype(int) + 1, shape)
        if (a >= b).any():
            continue
        X, Y = np.meshgrid(lo[0] + (np.arange(a[0], b[0]) + .5) * GRID, lo[1] + (np.arange(a[1], b[1]) + .5) * GRID, indexing="ij")
        s = [(t[(k + 1) % 3, 0] - t[k, 0]) * (Y - t[k, 1]) - (t[(k + 1) % 3, 1] - t[k, 1]) * (X - t[k, 0]) for k in range(3)]
        got[a[0]:b[0], a[1]:b[1]] |= ((s[0] >= 0) & (s[1] >= 0) & (s[2] >= 0)) | ((s[0] <= 0) & (s[1] <= 0) & (s[2] <= 0))
    return got


def closed(island: np.ndarray, main: np.ndarray, objects: np.ndarray, boxes=None) -> bool:
    """Whether an island (its triangles, n x 3 x 3) is shut in by the solids, off the main mesh. `boxes`: the
    objects' own lows and highs, given by a caller that asks for many islands."""
    from scipy import ndimage
    V = island.reshape(-1, 3)
    z = float(np.median(V[:, 2]))
    lo, hi = V[:, :2].min(axis=0) - MARGIN, V[:, :2].max(axis=0) + MARGIN
    shape = tuple(np.ceil((hi - lo) / GRID).astype(int) + 1)
    m = main
    if len(main):
        c = main.mean(axis=1)
        m = main[(np.abs(c[:, 2] - z) < LEVEL) & (main[:, :, :2].max(axis=1) >= lo).all(axis=1) & (main[:, :, :2].min(axis=1) <= hi).all(axis=1)]
        if not len(m):
            return False   # aloft: a wall's walk or a terrace behind its parapet, at no level people walk
    omin, omax = boxes if boxes is not None else (objects.min(axis=1), objects.max(axis=1))
    near = (omax[:, :2] >= lo).all(axis=1) & (omin[:, :2] <= hi).all(axis=1) & (omax[:, 2] > z + BAND[0]) & (omin[:, 2] < z + BAND[-1])
    free = ~_marks(sliced(objects[near], [z + b for b in BAND]), lo, shape)
    label, _ = ndimage.label(free)
    mine = set(np.unique(label[_cover(island, lo, shape) & free])) - {0}
    if not mine:
        return True   # solid stands over every bit of it: no body fits on it
    edge = set(np.unique(np.concatenate([label[0], label[-1], label[:, 0], label[:, -1]])))
    if mine & edge:
        return False
    return not (len(m) and mine & set(np.unique(label[_cover(m, lo, shape) & free])))


def closed_point(pos, objects: np.ndarray) -> bool:
    """Whether a point is walled in all round (inside a crate, a capstan's drum, a shell)."""
    x, y, z = (float(v) for v in pos[:3])
    t = np.array([[[x - 1, y - 1, z], [x + 1, y - 1, z], [x, y + 1, z]]])
    return bool(len(objects)) and closed(t, np.zeros((0, 3, 3)), objects)


def shut(islands: dict, main: np.ndarray, objects) -> list:
    """The keys of the islands {key: triangles} that are closed insides."""
    if objects is None or not len(objects) or not islands:
        return []
    objects = np.asarray(objects, float).reshape(-1, 3, 3)
    boxes = objects.min(axis=1), objects.max(axis=1)
    return [k for k, t in islands.items() if closed(np.asarray(t, float), main, objects, boxes)]


def _split(comp: dict, corners: dict, keep=()) -> tuple[dict, np.ndarray]:
    """({island: its triangles' corners}, the main island's) of a components map {triangle: island}."""
    sizes = Counter(comp.values())
    main = sizes.most_common(1)[0][0]
    per = defaultdict(list)
    for t, c in comp.items():
        if t in corners:
            per[c].append(corners[t])
    big = np.asarray(per.pop(main, []), float).reshape(-1, 3, 3)
    return {c: np.asarray(v, float) for c, v in per.items() if c not in keep}, big


def drop(mine: list[dict], objects, arrivals=()) -> int:
    """Take the closed insides out of the shipped meshes (`mine`: rows with their Nvnm, seams joined). An island that
    links into a mesh that stays as the world has it (none of `mine`), or that a door's arrival stands on, is left. Returns how
    many triangles went."""
    from tools.navmesh import nvnm
    ours = {n["fid"] & 0xFFFFFF: n for n in mine if n["space"] == "exterior"}
    comp, corners = _joined(ours, nvnm)
    keep = set()
    for (f, i), c in comp.items():
        t = ours[f]["nv"].tris[i]
        for k in range(3):
            if t["flags"] & nvnm.EDGE_LINK[k] and int(ours[f]["nv"].links[t["e"][k]]["navm"]) & 0xFFFFFF not in ours:
                keep.add(c)
    if not comp:
        return 0
    islands, main = _split(comp, corners, keep)
    for k in shut_but(islands, main, objects, arrivals):
        for f, i in [t for t, c in comp.items() if c == k]:
            ours[f].setdefault("_gone", []).append(i)
    gone = 0
    for n in ours.values():
        out = n.pop("_gone", [])
        if out and len(out) < len(n["nv"].tris):   # a cell is never left with no mesh: the world's would stand in it
            gone += len(out)
            _cut(n["nv"], out)
            n["joined"] = True
    # the links into a cut mesh follow its triangles' new numbers
    for n in ours.values():
        nv = n["nv"]
        for j in range(len(nv.links)):
            m = getattr((ours.get(int(nv.links[j]["navm"]) & 0xFFFFFF) or {}).get("nv"), "_renumbered", None)
            if m is not None:
                nv.links[j]["tri"] = m[int(nv.links[j]["tri"])]
    for n in ours.values():
        if hasattr(n["nv"], "_renumbered"):
            del n["nv"]._renumbered
    return gone


def shut_but(islands: dict, main: np.ndarray, objects, arrivals) -> list:
    """shut(), less an island a door's arrival stands on (within a body's width in plan, a step in height): the door's
    way is what is wrong there, and the doors check says so."""
    out = []
    for k in shut(islands, main, objects):
        V = islands[k].reshape(-1, 3)
        lo, hi = V.min(axis=0) - (41.2, 41.2, 48.0), V.max(axis=0) + (41.2, 41.2, 48.0)
        if not any((np.asarray(p[:3], float) >= lo).all() and (np.asarray(p[:3], float) <= hi).all() for p in arrivals):
            out.append(k)
    return out


def _joined(ours: dict, nvnm) -> tuple[dict, dict]:
    """({triangle: its island}, {triangle: its corners}) over the shipped meshes' shared edges and edge links."""
    parent: dict = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    corners = {}
    for f, n in ours.items():
        nv = n["nv"]
        v = np.asarray(nv.verts, float)
        for i, t in enumerate(nv.tris):
            corners[(f, i)] = v[t["v"].astype(int)]
            find((f, i))
            for k in range(3):
                e = int(t["e"][k])
                if t["flags"] & nvnm.EDGE_LINK[k]:
                    L = nv.links[e]
                    g, e = int(L["navm"]) & 0xFFFFFF, int(L["tri"])
                    if g not in ours:
                        continue
                elif e < 0:
                    continue
                else:
                    g = f
                parent[find((f, i))] = find((g, e))
    return {t: find(t) for t in corners}, corners


def _cut(nv, gone: list[int]) -> None:
    """Triangles out of an NVNM, whole islands of it, so none that stays names one that goes: the rest renumbered,
    unused vertices and links dropped."""
    from tools.places.build import prune_links
    left = np.ones(len(nv.tris), bool)
    left[gone] = False
    new = np.where(left, np.cumsum(left) - 1, -1)
    nv._renumbered = new
    nv.tris = nv.tris[left].copy()
    from tools.navmesh import nvnm
    for k in range(3):
        own = (nv.tris["flags"] & nvnm.EDGE_LINK[k]) == 0
        e = nv.tris["e"][:, k]
        nv.tris["e"][own & (e >= 0), k] = new[e[own & (e >= 0)]]
    used = np.unique(nv.tris["v"])
    at = np.zeros(len(nv.verts), np.int64)
    at[used] = np.arange(len(used))
    nv.verts = nv.verts[used].copy()
    nv.tris["v"] = at[nv.tris["v"]]
    if len(nv.doors):
        nv.doors = nv.doors[left[nv.doors["tri"]]].copy()
        nv.doors["tri"] = new[nv.doors["tri"]]
    if len(nv.cover):
        nv.cover = new[nv.cover[left[nv.cover]]].astype("<i2")
    prune_links(nv)


def left(navs: dict, comp: dict, objects, arrivals=()) -> list[str]:
    """What a built place's files still hold: one line for each closed inside carrying walking mesh. `navs`: the place's
    own meshes (check.Nav); `comp`: the islands over every mesh loaded."""
    corners = {}
    for n in navs.values():
        if n.space != "exterior":
            continue
        v = np.asarray(n.verts, float).reshape(-1, 3)
        for i, t in enumerate(np.asarray(n.tri, int).reshape(-1, 3)):
            corners[(n.fk, i)] = v[t]
    if not corners:
        return []
    abroad = {c for t, c in comp.items() if t not in corners}   # an island that runs on into another place's mesh
    islands, main = _split(comp, corners, abroad)
    bad = []
    for k in shut_but(islands, main, objects, arrivals):
        p = islands[k].reshape(-1, 3).mean(axis=0)
        bad.append(f"a closed inside carries walking mesh: {len(islands[k])} triangles round {[round(float(x)) for x in p]}, "
                   f"walled in with no way out (tools/places/shut_in.py): build the place again; a person whose spot is "
                   f"near it is stood inside the walls")
    return bad
