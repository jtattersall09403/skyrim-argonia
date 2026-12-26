"""The road's paint kept to the water's edge: a local patch of the ground paint over the fixed base.

    python3 -m tools.newworld.world.roadpatch apply --plugin out/newworld/plugin
    python3 -m tools.newworld.world.roadpatch check --plugin out/newworld/plugin

The base's paint (tools/newworld/world/texture.py) fades a road out toward water (ROAD_WATER: no road paint at the
waterline, the whole road 8.9 m inland), so the last metres of a road before a ford, a bank or a causeway's end carry
the bank's grassy materials and their grass. The patch rule: a road keeps its grassless paint to the water's edge.
Every vertex on a road's surface (the landcover's road distance within the class's half width, roadpaint.HALF_M,
less the ramp's inset PULL_E[0]), on
land (shore distance 0 or more) and inside the base's fade (shore under ROAD_WATER[1]) is painted wholly with the
quadrant's road materials, in the shares the base gives them there (the nearest such vertex's shares, or the road
set's common track, when the base gives the road nothing there); every other layer's opacity at that vertex is 0.
The engine grows a grassy material's grass at full density wherever its opacity is above 0 on a land triangle's
vertices, however heavy the layers over it (proven in game: 0.02 grows dense reeds on a road painted whole); only an
exact 0 leaves the ground bare. So every vertex of every land triangle the walked corridor touches (zero_set: the
corridor, roadpatch.corridor, the class's half width plus a grass blade's reach GRASS_REACH_M, then every vertex
sharing a triangle with it) carries no grassy material at all: each grassy material's weight there moves to its
grassless twin (the same texture set, no grass: twins.json, written as ANW_Ground_<id>~nograss by the world file's
writer), so the verge keeps its colour and the road's edge is no stripe. Where a quadrant has no free layer for a
twin, the vertex is painted wholly road instead, like the fade above.

The base (`<plugin>/tex/`) is pinned and never rewritten. Out: `<plugin>/patch/tex/<shard>` for each row of cells the
rule changes (the base's row, byte for byte, with the changed quadrants rewritten) and `<plugin>/patch/tex/manifest.json`
(the base's key, the quadrants changed, the rows written) and `<plugin>/patch/tex/twins.json` (the grassless twins,
indexed after materials.json's rows). The world file's writer reads a patched row in place of the
base's (tools/ArgoniaPlugin/NewWorld.cs TexRow). `check` proves every written row is the base's outside the patched
quadrants, that applying the rule again writes the same bytes, and that no road-surface vertex on land the rule reaches
keeps a grassy material's opacity, and no vertex of the walked corridor's triangles keeps any (roadclear.paint_faults,
over the patched rows).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

from tools.newworld.world import groundmosaic as gm
from tools.newworld.world import groundtex
from tools.newworld.world import relief_paint as rpaint
from tools.newworld.world import relief_read as RR
from tools.newworld.world import roadpaint as rp
from tools.newworld.world import texture as tx

Q = tx.Q
TWIN = "~nograss"  # a grassy material's grassless twin: its id with this after it
# How far a grass blade reaches sideways from the point it grows on: the widest land grass the ground grows, its OBND
# half extent x (1 + its height range), measured by tools/newworld/world/grasscheck.py (the widest are TundraGrass01
# and FrozenMarshGrass01, 57 x 1.30 = 74 units). A road or a walk is grassless to its half width plus this (its walked
# corridor), so no blade grown beside it stands over it: the world's roads here, a place's paths in the places build
# (tools/places/build.py plan_paths) and the studio (path_paint.js GRASS_REACH_M).
GRASS_REACH_M = 1.06


KIT_SCALE = 0.25   # the kit-laid roads' paint ramp against a major road's: the kit's kerbs end the road, so its paint
                   # fades within about 2 m of the surface edge and the ground's own cover comes back to the verge
KIT_NEAR_M = 6.0   # a road vertex is the kit's when a kit route's spine is this near and no nearer than its own road
MUD_R_M = 2.6      # metres round a laid chunk's middle where the road's paint is the mud (no other track shows between
MUD = "mud_track"  # chunks)


class Ways:
    """Where the road stages laid their pieces (read from the plugin's refs): the kit routes' spines
    (refs/roadkit/paint.json) and the chunks' middles (refs/roads, cls road_chunk)."""

    def __init__(self, plugin: Path):
        from scipy.spatial import cKDTree
        pj = plugin / "refs/roadkit/paint.json"
        kit = json.loads(pj.read_text())["points"] if pj.exists() else []
        ch = []
        for f in sorted((plugin / "refs/roads").glob("cy*.jsonl")):
            for ln in f.read_text().splitlines():
                if '"road_chunk"' in ln:
                    r = json.loads(ln)
                    ch.append([r["x"], r["y"]])
        self.kit_m = np.asarray(kit, float).reshape(-1, 2) / 70.0
        self.chunks_m = np.asarray(ch, float).reshape(-1, 2) / 70.0
        self.kit = cKDTree(self.kit_m) if kit else None
        self.chunks = cKDTree(self.chunks_m) if ch else None

    def near_row(self, y0_m: float, y1_m: float) -> bytes:
        """The laid ways a row of cells (y0_m..y1_m, metres) can read: the kit's spine points and the chunks' middles
        within reach of it, as bytes for its key."""
        pad = max(KIT_NEAR_M, MUD_R_M) + 1.0
        out = b""
        for a in (self.kit_m, self.chunks_m):
            k = a[(a[:, 1] >= y0_m - pad) & (a[:, 1] <= y1_m + pad)] if len(a) else a
            out += np.ascontiguousarray(k[np.lexsort(k.T[::-1])] if len(k) else k, np.float64).tobytes() + b"|"
        return out

    def at(self, xm: np.ndarray, ym: np.ndarray, rdv: np.ndarray):
        """(kit, mud) per vertex (metres in, as the lattice's xm, ym)."""
        p = np.c_[xm, ym]
        kit = np.zeros(len(p), bool)
        mud = np.zeros(len(p), bool)
        if self.kit is not None:
            d, _ = self.kit.query(p, distance_upper_bound=KIT_NEAR_M)
            kit = np.isfinite(d) & (d <= rdv + 0.5)
        if self.chunks is not None:
            d, _ = self.chunks.query(p, distance_upper_bound=MUD_R_M)
            mud = np.isfinite(d)
        return kit, mud


def _atomic(p: Path, data: bytes) -> None:
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, p)


def quads(a: np.ndarray, nx: int) -> np.ndarray:
    """A row of cells' 33 vertex rows (y from the south) -> [nx, 4, Q, Q] (the shard's quadrant order)."""
    out = np.zeros((nx, 4, Q, Q) + a.shape[2:], a.dtype)
    for q in range(4):
        qy, qx = divmod(q, 2)
        for i in range(nx):
            out[i, q] = a[qy * 16:qy * 16 + Q, i * 32 + qx * 16:i * 32 + qx * 16 + Q]
    return out


class Fields:
    """The landcover's road, class and shore fields, read a row of cells at a time (y from the south)."""

    def __init__(self, lc: Path, grid: dict):
        self.g = grid
        self.lc = lc
        self.road = np.load(RR.lc(lc, "road"), mmap_mode="r")
        self.cls = np.load(RR.lc(lc, "roadcls"), mmap_mode="r")
        self.shore = np.load(lc / "shore.npy", mmap_mode="r")
        self.flags = np.load(RR.lc(lc, "flags"), mmap_mode="r")

    def lattice(self, cy: int, pad: int = 0):
        """The row's fields on its own lattice (33 + 2 pad vertex rows, y from the south), unquartered."""
        n = (self.g["cy_top"] - cy) * 32
        lo, hi = n - pad, n + 33 + pad
        a, b = max(lo, 0), min(hi, self.road.shape[0])

        def rd_(arr, f=lambda x: x, fill=0):
            x = f(np.asarray(arr[a:b]))
            return np.pad(x, ((a - lo, hi - b), (0, 0)), constant_values=fill)[::-1]
        rd = rd_(self.road, lambda x: x.astype(np.float32) / 10, 1e4)
        rc = rd_(self.cls)
        sh = rd_(self.shore, lambda x: x.astype(np.float32) / 10, -1)
        land = rd_(self.flags, lambda x: (x & 1) == 0, False)
        return rd, rc, sh, land

    def row(self, cy: int):
        nx = self.g["cells_x"]
        return tuple(quads(f, nx) for f in self.lattice(cy))

    def zero_row(self, cy: int) -> np.ndarray:
        """[nx, 4, Q, Q]: every land vertex of a triangle the walked corridor touches (roadpatch.zero_set)."""
        f = self.lattice(cy, pad=1)
        return quads(zero_set(*f)[1:-1], self.g["cells_x"])


def surface(rd, rc, sh, land) -> np.ndarray:
    """Road-surface vertices on land: where the base paints the whole road (within the class's half width less the
    ramp's inset, roadpaint.PULL_E[0], as texcheck reads the surface), shore distance 0 or more."""
    half = np.where(rc == 1, rp.HALF_M["major"], rp.HALF_M["minor"]) + rp.PULL_E[0]
    return (rc > 0) & (rd < half) & land & (sh >= 0)


def corridor(rd, rc, sh, land) -> np.ndarray:
    """The walked corridor on land: the class's half width plus the reach of a grass blade (GRASS_REACH_M),
    shore distance 0 or more. No grass may grow here: a blade rooted at its edge leans no further than the surface."""
    half = np.where(rc == 1, rp.HALF_M["major"], rp.HALF_M["minor"]) + GRASS_REACH_M
    return (rc > 0) & (rd < half) & land & (sh >= 0)


def zero_set(rd, rc, sh, land) -> np.ndarray:
    """The land vertices that carry no grassy material: every vertex of a triangle the walked corridor touches."""
    return tri_ring(corridor(rd, rc, sh, land)) & land & (sh >= 0)


def tri_ring(m: np.ndarray) -> np.ndarray:
    """Every vertex sharing a land triangle with a vertex of m ([y from the south, x] lattice): the engine splits each
    square along its SE-NW diagonal, so a vertex's triangles reach its four sides and its SE and NW diagonals."""
    out = m.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (-1, 1), (1, -1)):
        src = m[max(-dy, 0):m.shape[0] - max(dy, 0), max(-dx, 0):m.shape[1] - max(dx, 0)]
        out[max(dy, 0):m.shape[0] - max(-dy, 0), max(dx, 0):m.shape[1] - max(-dx, 0)] |= src
    return out


def base_used(plugin: Path) -> np.ndarray:
    """[256] the material indices the fixed base's paint uses anywhere."""
    man = json.loads((plugin / "tex/manifest.json").read_text())
    qb, maxl = int(man["quad_bytes"]), int(man["max_layers"])
    used = np.zeros(256, bool)
    for name in man["shards"]:
        a = np.frombuffer(rpaint.row(plugin, name), np.uint8).reshape(-1, qb)
        for k in range(maxl):
            used[a[a[:, 0] > k, 1 + k]] = True
    return used


def twins(mats: list[dict], used: np.ndarray) -> list[dict]:
    """One grassless twin per texture set that carries grass (materials sharing a source LTEX share one), each
    given a material index the paint has free: one the base never paints, else past materials.json's rows (the
    paint's material index is a byte, and materials.json holds nearly 256)."""
    free = [i for i in range(256) if i >= len(mats) or not used[i]]
    sets: dict[str, int] = {}
    for i, m in enumerate(mats):
        if m["grass"] and m["ltex"] not in sets:
            sets[m["ltex"]] = i
    if len(sets) > len(free):
        raise SystemExit(f"road paint patch: {len(sets)} grassless twins and {len(free)} free material indices")
    out = [{"id": mats[i]["id"].split("~")[0] + TWIN, "of": i, "index": free[k]} for k, i in enumerate(sets.values())]
    if len({t["id"] for t in out}) < len(out):
        raise SystemExit("road paint patch: two texture sets' twins share a name")
    return out


def twin_map(mats: list[dict], tw: list[dict]) -> dict[int, int]:
    """Every grassy material -> the index of its texture set's twin."""
    by_set = {mats[t["of"]]["ltex"]: t["index"] for t in tw}
    return {i: by_set[m["ltex"]] for i, m in enumerate(mats) if m["grass"]}


def materials(plugin: Path) -> list[dict]:
    """The ground materials as the painted rows index them: materials.json's, each grassless twin at its index
    (patch/tex/twins.json; a row the base never paints, or one past the end)."""
    mats = json.loads((plugin / "tex/materials.json").read_text())
    tp = plugin / "patch/tex/twins.json"
    if not tp.exists():
        return mats
    tw = json.loads(tp.read_text())
    out = mats + [{"id": "-", "ltex": "-", "grass": [], "road": False}] * max(0, max(t["index"] for t in tw) + 1 - len(mats))
    out = list(out)
    for t in tw:
        out[t["index"]] = dict(mats[t["of"]], id=t["id"], grass=[])
    return out


def targets(rd, rc, sh, land) -> np.ndarray:
    """The vertices the rule repaints: the road's surface on land inside the base's fade toward water."""
    return surface(rd, rc, sh, land) & (sh < tx.ROAD_WATER[1])


def patch_quad(row: np.ndarray, maxl: int, slots: int, road_m: np.ndarray, common: int, T: np.ndarray,
               Z: np.ndarray | None = None, grassy: np.ndarray | None = None,
               twin: dict | None = None) -> np.ndarray | None:
    """One quadrant's bytes with the target vertices T [Q, Q] painted wholly road, and every grassy material's weight
    at the zero set Z moved to its grassless twin (twin: material -> twin), else, with no free layer for the twin,
    those vertices painted wholly road; None when it cannot show a road."""
    row = row.copy()
    n = int(row[0])
    mats = row[1:1 + maxl].astype(int)
    al = row[1 + maxl:].reshape(maxl - 1, Q * Q).astype(np.float32) / 255
    W = np.zeros((maxl, Q * Q), np.float32)
    W[1:n] = al[:n - 1]
    W[0] = np.clip(1 - W[1:n].sum(0), 0, 1)
    if Z is not None and grassy is not None:
        z = (Z & ~T).reshape(-1)
        hit = [k for k in range(n) if grassy[mats[k]] and (W[k, z] > 0).any()]
        if hit:
            twin = twin or {}
            ml, Wl = list(mats[:n]), [W[k].copy() for k in range(n)]
            ok = all(mats[k] in twin for k in hit)
            room = min(maxl, slots)
            for k in hit if ok else ():
                t = twin[int(mats[k])]
                if t not in ml and not (Wl[k][~z] > 0).any():
                    ml[k] = t                      # all its weight is on the zero set: the layer becomes its twin
                    continue
                if t not in ml and len(ml) < room:
                    ml.append(t)
                    Wl.append(np.zeros(Q * Q, np.float32))
                if t in ml:
                    j = ml.index(t)
                else:
                    # no free layer: the grassless layer heaviest on the zero set takes it, a road layer last
                    free = [j for j in range(len(ml)) if j != k and not grassy[ml[j]]]
                    if not free:
                        ok = False
                        break
                    j = max(free, key=lambda j: (not road_m[ml[j]], float(Wl[j][z].sum())))
                Wl[j][z] += Wl[k][z]
                Wl[k][z] = 0
            base_hit = 0 in hit and grassy[ml[0]]
            if ok and base_hit and twin.get(int(ml[0])) in ml:
                # a grassy base: its twin becomes the base and the grassy material an alpha layer, 0 on the zero set
                if len(ml) < room:
                    j = ml.index(twin[int(ml[0])])
                    ml.append(ml[0])
                    Wl.append(Wl[0])
                    ml[0], Wl[0] = ml[j], Wl[j]
                    del ml[j], Wl[j]
                    base_hit = False
            if base_hit:   # the base stays grassy: the layers over it must hold the whole of each zero-set vertex
                base_hit = not (np.stack(Wl[1:]).sum(0)[z] >= 1 - 1e-6).all() if len(Wl) > 1 else True
            if ok and len(ml) <= min(maxl, slots) and not (base_hit and grassy[ml[0]]):
                Wn = np.stack(Wl)
                ab = np.rint(Wn[1:] * 255).astype(np.int32)
                # the bytes over the base sum to at most 255; a grassy layer's 0 stays 0
                over = np.clip(ab.sum(0) - 255, 0, None)
                for k in np.argsort(-ab.sum(1)):
                    take = np.minimum(over, ab[k])
                    ab[k] -= take
                    over -= take
                if grassy[ml[0]]:   # a grassy base the zero set never showed: its bytes over it stay whole there
                    short = np.where(z, np.clip(255 - ab.sum(0), 0, None), 0)
                    free = [k for k in range(len(ml) - 1) if not grassy[ml[k + 1]]]
                    if short.any() and free:
                        top = free[int(np.argmax([ab[k][z].sum() for k in free]))]
                        ab[top] += short
                row[0] = len(ml)
                row[1:1 + maxl] = 0
                row[1:1 + len(ml)] = ml
                alpha = np.zeros((maxl - 1, Q * Q), np.uint8)
                alpha[:len(ml) - 1] = ab
                row[1 + maxl:] = alpha.reshape(-1)
                if not T.any():
                    return row
                return patch_quad(row, maxl, slots, road_m, common, T, grassy=grassy)
            T = T | Z    # no free layer for a twin: the zero set is painted wholly road
        if not T.any():
            return row
    isroad = np.array([k < n and road_m[mats[k]] for k in range(maxl)])
    if not isroad.any():
        if n >= min(maxl, slots):
            return None
        mats[n] = common
        row[1 + n] = common
        isroad[n] = True
        n += 1
        row[0] = n
    t = T.reshape(-1)
    rw = np.where(isroad[:, None], W, 0)
    tot = rw.sum(0)
    have = tot > 1e-3
    share = np.zeros_like(rw)
    share[:, have] = rw[:, have] / tot[have]
    # a vertex the base gives the road nothing takes the nearest road vertex's shares, else the first road layer
    src = np.flatnonzero(have)
    first = int(np.flatnonzero(isroad)[0])
    for v in np.flatnonzero(t & ~have):
        if src.size:
            vy, vx = divmod(v, Q)
            sy, sx = np.divmod(src, Q)
            share[:, v] = share[:, src[np.argmin((sy - vy) ** 2 + (sx - vx) ** 2)]]
        else:
            share[first, v] = 1.0
    alpha = row[1 + maxl:].reshape(maxl - 1, Q * Q)
    for k in range(1, maxl):
        alpha[k - 1, t] = np.rint(share[k, t] * 255).astype(np.uint8) if k < n else 0
    # a grassy base shows nothing at a painted vertex: the road's bytes there sum to 255, the rounding put on the
    # heaviest road layer
    if t.any() and not isroad[0] and (grassy is None or grassy[mats[0]]):
        ks = [k for k in range(1, n) if isroad[k]]
        tot_b = alpha[:n - 1][:, t].astype(np.int32).sum(0)
        top = ks[int(np.argmax([share[k, t].sum() for k in ks]))]
        alpha[top - 1, t] = np.clip(alpha[top - 1, t].astype(np.int32) + 255 - tot_b, 0, 255).astype(np.uint8)
    row[1 + maxl:] = alpha.reshape(-1)
    return row


def companion(a: np.ndarray, i: int, q: int, maxl: int, road_m) -> int | None:
    """A quadrant's companion ground for a swathe's spots: its own second heaviest ground material, else the heaviest
    ground material of a neighbouring quadrant in the row that is not its own dominant one."""
    mats, W = gm.decode(a[i * 4 + q], maxl)
    if not mats:
        return None
    tot = W.sum(1)
    order = [mats[k] for k in np.argsort(-tot) if not road_m[mats[k]]]
    if len(order) > 1:
        return order[1]
    for j in (i * 4 + (q ^ 1), (i - 1) * 4 + q, (i + 1) * 4 + q):
        if 0 <= j < a.shape[0]:
            m2, W2 = gm.decode(a[j], maxl)
            for k in np.argsort(-W2.sum(1)):
                if m2[k] not in order[:1] and not road_m[m2[k]]:
                    return m2[k]
    return None


def swathe_lattice(plugin: Path, F: "Fields", g: dict, maxl: int, qb: int) -> np.ndarray:
    """[y from the south, x] the vertices of the base's one-texture areas over gm.SWATHE_M2 on land, 30 m or more
    from the shore: the dominant material where it weighs gm.SWATHE_MIN_W or more, 4-connected."""
    man = json.loads((plugin / "tex/manifest.json").read_text())
    H, Wd = (g["cy_top"] - g["cy_bottom"] + 1) * 32 + 1, g["cells_x"] * 32 + 1
    dom = np.full((H, Wd), -1, np.int16)
    land = np.zeros((H, Wd), bool)
    for name in man["shards"]:
        cy = int(name[2:-4])
        a = np.frombuffer(rpaint.row(plugin, name), np.uint8).reshape(-1, qb)
        _, _, sh, ld = F.row(cy)
        y0 = (cy - g["cy_bottom"]) * 32
        for j in range(a.shape[0]):
            i, q = divmod(j, 4)
            qy, qx = divmod(q, 2)
            mats, W = gm.decode(a[j], maxl)
            if not mats:
                continue
            k = W.argmax(0)
            d = np.where(W.max(0) >= gm.SWATHE_MIN_W, np.array(mats)[k], -1).reshape(Q, Q)
            ys, xs = y0 + qy * 16, i * 32 + qx * 16
            dom[ys:ys + Q, xs:xs + Q] = d
            land[ys:ys + Q, xs:xs + Q] = ld[i, q] & (sh[i, q] >= 30)
    n = int(np.ceil(gm.SWATHE_M2 / (rp.VERTEX_M ** 2)))
    return gm.one_texture_areas(dom, land, n)


EDGE_V = [v for v in range(Q * Q) if v // Q == Q - 1 or v % Q == Q - 1]


def mosaic(row: np.ndarray, maxl: int, slots: int, road_m, verge_m, grassy, rd, rc, T, Z, S, cx: int, cy: int,
           q: int, companion: int | None, canon=None, ways: "Ways | None" = None, mud: int | None = None) -> np.ndarray:
    """A quadrant's bytes after the ragged road edge, the verge's spots and a swathe's spots (groundmosaic). Each
    vertex is worked from its owner quadrant's weights (`canon(mats)`: [layers, Q*Q] in this quadrant's layer order,
    and where they serve), so a vertex shared by quadrants comes out the same in each."""
    mats, W = gm.decode(row, maxl)
    if not mats:
        return row
    Wown = W
    if canon is not None:
        Wc, ok = canon(mats, W)
        W = np.where(ok[None, :], Wc, W)
    qy, qx = divmod(q, 2)
    r, c = np.divmod(np.arange(Q * Q), Q)
    xm = (cx * 4096 + qx * 2048 + c * 128) / 70.0
    ym = (cy * 4096 + qy * 2048 + r * 128) / 70.0
    rcv, rdv = rc.reshape(-1), rd.reshape(-1)
    half = np.where(rcv == 1, rp.HALF_M["major"], rp.HALF_M["minor"])
    scale = np.where(rcv == 1, rp.SCALE["major"], rp.SCALE["minor"])
    e_m = np.where(rcv > 0, rdv - half, 1e4)
    z, t, s = Z.reshape(-1), T.reshape(-1), S.reshape(-1)
    if ways is not None and (e_m < gm.VERGE_OUT + 4).any():
        kit, mudv = ways.at(xm, ym, rdv)
        scale = np.where(kit, KIT_SCALE, scale)
        # under the laid pieces the road's paint is the mud, so no other track shows between them
        mudv |= kit & (e_m < 0)
        if mud is not None and mud in mats and mudv.any():
            isroad = np.array([road_m[m] for m in mats])
            k = mats.index(mud)
            tot = W[isroad][:, mudv].sum(0)
            W = W.copy()
            W[np.ix_(isroad, mudv)] = 0.0
            W[k, mudv] = tot
    if (e_m < gm.VERGE_OUT + 4).any():
        W = gm.edge(W, mats, road_m, e_m, scale, xm, ym, z, grassy)
        W = gm.verge(W, mats, road_m, verge_m, e_m, xm, ym, z, grassy, t)
    if s.any():
        comp = companion if len(mats) < min(maxl, slots) or companion in mats else None
        mats, W = gm.swathe(W, mats, road_m, grassy, z, s & ~t, xm, ym, comp)
    if len(mats) == int(row[0]) and np.abs(W - Wown).max() < 0.5 / 255:
        return row
    return gm.encode(row, maxl, mats, W)


CACHE = "patch/tex-cache"   # under the plugin: the swathe lattice and each row's result, under the digest of what makes it


def cache_dir(plugin: Path) -> Path:
    return Path(os.environ.get("ARGONIA_ROADPATCH_CACHE") or plugin / CACHE)


def code_key() -> bytes:
    """The code that paints: this module and everything of ours it runs (tools/newworld/codekey.py)."""
    from tools.newworld import codekey
    h = hashlib.sha256()
    for f in codekey.closure("tools.newworld.world.roadpatch"):
        h.update(f.as_posix().encode() + hashlib.sha256(f.read_bytes()).digest())
    return h.digest()


def _cached_swathes(plugin: Path, F: "Fields", g: dict, maxl: int, qb: int, code: bytes,
                    dry: bool = False) -> np.ndarray | None:
    """swathe_lattice, kept under the digest of the paint it reads (every row as the relief leaves it), the
    landcover's fields and the code: the base's paint is fixed, so a road change finds it kept."""
    man = json.loads((plugin / "tex/manifest.json").read_text())
    h = hashlib.sha256(code + json.dumps([g, maxl, qb, sorted(man["shards"])], sort_keys=True).encode())
    for name in sorted(man["shards"]):
        h.update(hashlib.sha256(rpaint.row(plugin, name)).digest())
    for f in ("road", "roadcls", "shore", "flags"):
        h.update(f.encode() + str(os.stat(F.lc / f"{f}.npy").st_size).encode()
                 + hashlib.sha256((F.lc / f"{f}.npy").read_bytes()).digest())
    p = cache_dir(plugin) / f"swathes-{h.hexdigest()[:24]}.npy"
    if p.exists():
        return np.load(p)
    if dry:
        return None
    SW = swathe_lattice(plugin, F, g, maxl, qb)
    p.parent.mkdir(parents=True, exist_ok=True)
    for old in p.parent.glob("swathes-*.npy"):
        old.unlink()
    tmp = p.with_name(p.stem + ".tmp.npy")
    np.save(tmp, SW)
    os.replace(tmp, p)
    return SW


def plan(plugin: Path, lc: Path = tx.LC, counts: dict | None = None, dry: bool = False) -> tuple[dict[str, bytes], list, list, list]:
    """{shard: the base's row with the patched quadrants rewritten}, [patched (cx, cy, q)], [quadrants that cannot],
    [the grassless twins]."""
    from tools.newworld.world import texcheck as tc
    man = json.loads((plugin / "tex/manifest.json").read_text())
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    mats = json.loads((plugin / "tex/materials.json").read_text())
    road_m = np.array([bool(m.get("road")) for m in mats])
    tw = twins(mats, base_used(plugin))
    twin = twin_map(mats, tw)
    road_m = np.resize(road_m, 256)
    road_m[len(mats):] = False
    grassy = np.zeros(256, bool)
    grassy[:len(mats)] = [bool(m["grass"]) for m in mats]
    for t in tw:
        road_m[t["index"]] = bool(mats[t["of"]].get("road"))
        grassy[t["index"]] = False
    ids = [m["id"] for m in mats]
    common = ids.index(rp.COMMON_TRACK) if rp.COMMON_TRACK in ids else int(np.flatnonzero(road_m)[0])
    maxl = int(man["max_layers"])
    qb = int(man["quad_bytes"])
    F = Fields(lc, g)
    nx = g["cells_x"]
    verge_m = np.zeros(256, bool)
    for i, m in enumerate(mats):
        verge_m[i] = m["id"].split("~")[0] in {v for *_, v in rp.ROAD_SETS.values()}
    for t in tw:
        verge_m[t["index"]] = verge_m[t["of"]]
    code = code_key()
    SW = _cached_swathes(plugin, F, g, maxl, qb, code, dry)
    if SW is None:     # the counter, with no swathes kept: every row is made
        (counts if counts is not None else {}).update(rows=len(man["shards"]), made=len(man["shards"]))
        return {}, [], [], tw
    ways = Ways(plugin)
    rows_dir = cache_dir(plugin) / "rows"
    rows_dir.mkdir(parents=True, exist_ok=True)
    common = hashlib.sha256(code + json.dumps([mats, tw, maxl, qb, g], sort_keys=True).encode()).digest()
    counts = counts if counts is not None else {}
    counts.update(rows=0, made=0)
    mud = ids.index(MUD) if MUD in ids else None
    shard_names = set(man["shards"])
    dense_cache: dict = {}

    def dense(cy_: int, j: int) -> dict:
        """The base's quadrant j of row cy_ as {material: [Q, Q] weight}."""
        key = (cy_, j)
        if key not in dense_cache:
            if len(dense_cache) > 20000:
                dense_cache.clear()
            a_ = np.frombuffer(rpaint.row(plugin, f"cy{cy_:+04d}.bin")[j * qb:(j + 1) * qb], np.uint8)
            ms, Wd = gm.decode(a_, maxl)
            d = {}
            for k, m in enumerate(ms):
                d[m] = d.get(m, 0) + Wd[k].reshape(Q, Q)
            dense_cache[key] = d
        return dense_cache[key]

    def canon_for(cy_: int, i: int, q: int):
        qy, qx = divmod(q, 2)

        def f(mats_, W_):
            Wc = W_.copy()
            ok = np.ones(Q * Q, bool)
            for v in EDGE_V:     # a vertex inside the quadrant's south-west 16 x 16 is its own
                r, c = divmod(v, Q)
                Wc[:, v] = 0.0
                Yl, Xl, cyo = qy * 16 + r, i * 32 + qx * 16 + c, cy_
                if Yl == 32:
                    if f"cy{cy_ + 1:+04d}.bin" in shard_names:
                        Yl, cyo = 0, cy_ + 1
                    else:
                        Yl = 32
                ci = min(Xl // 32, nx - 1)
                xl, yl = Xl - ci * 32, Yl
                oq = (min(yl // 16, 1)) * 2 + min(xl // 16, 1)
                rr, cc = yl - min(yl // 16, 1) * 16, xl - min(xl // 16, 1) * 16
                d = dense(cyo, ci * 4 + oq)
                tot = 0.0
                for k, m in enumerate(mats_):
                    if m in d and k == mats_.index(m):
                        Wc[k, v] = d[m][rr, cc]
                        tot += d[m][rr, cc]
                ok[v] = tot >= 0.99
            return Wc, ok
        return f
    shards, done, cannot = {}, [], []
    from tools.newworld import edited
    mine = edited.rows(ring=1)     # an edit paints its own rows of cells; the rest stay as built (built.keep_outside)
    for name in man["shards"]:
        cy = int(name[2:-4])
        if mine is not None and cy not in mine:
            continue
        fields = F.row(cy)
        rd, rc, sh, land = fields
        T, Sf, Su = targets(*fields), F.zero_row(cy), surface(*fields)
        y0 = (cy - g["cy_bottom"]) * 32
        Sq = np.zeros((nx, 4, Q, Q), bool)
        for q in range(4):
            qy, qx = divmod(q, 2)
            for i in range(nx):
                Sq[i, q] = SW[y0 + qy * 16:y0 + qy * 16 + Q, i * 32 + qx * 16:i * 32 + qx * 16 + Q]
        band = (rc > 0) & (rd < np.where(rc == 1, rp.HALF_M["major"], rp.HALF_M["minor"]) + gm.VERGE_OUT + 4)
        if not (Sf.any() or band.any() or Sq.any()):
            if (plugin / rpaint.OUT / name).exists():
                shards[name] = rpaint.row(plugin, name)     # the relief's paint, no road quadrant to change in it
            continue
        base = rpaint.row(plugin, name)
        # the row's result is kept under the digest of all it reads: its paint and the next row's (canon_for), its
        # fields, its swathes, the laid ways within reach, and what every row shares
        up = f"cy{cy + 1:+04d}.bin"
        k = hashlib.sha256(common + name.encode() + hashlib.sha256(base).digest()
                           + (hashlib.sha256(rpaint.row(plugin, up)).digest() if up in shard_names else b"-")
                           + (plugin / rpaint.OUT / name).exists().to_bytes(1, "little"))
        for arr in (*fields, Sq):
            k.update(np.ascontiguousarray(arr).tobytes())
        y_m0 = (cy * 4096) / 70.0
        k.update(ways.near_row(y_m0 - 70.0, y_m0 + 4096 / 70.0 + 70.0))
        kf = rows_dir / f"{name[:-4]}-{k.hexdigest()[:24]}"
        counts["rows"] += 1
        if kf.with_suffix(".json").exists() and kf.with_suffix(".bin").exists():
            meta = json.loads(kf.with_suffix(".json").read_text())
            done += [tuple(c) for c in meta["done"]]
            cannot += [tuple(c) for c in meta["cannot"]]
            if meta["include"]:
                shards[name] = kf.with_suffix(".bin").read_bytes()
            continue
        counts["made"] += 1
        if dry:
            continue
        n_done, n_cannot = len(done), len(cannot)
        a = np.frombuffer(base, np.uint8).reshape(-1, qb).copy()
        changed = False
        for i in range(nx):
            for q in range(4):
                if not (Sf[i, q].any() or band[i, q].any() or Sq[i, q].any()):
                    continue
                # the mosaic first, on the base's seam-true weights (each of its steps is a function of the vertex
                # alone), then the corridor's grass moved to the twins
                comp = companion(a, i, q, maxl, road_m)
                new = mosaic(a[i * 4 + q], maxl, tc.SLOTS, road_m, verge_m, grassy, rd[i, q], rc[i, q], Su[i, q],
                             Sf[i, q], Sq[i, q], g["cx0"] + i, cy, q, comp, canon_for(cy, i, q), ways, mud)
                if Sf[i, q].any():
                    new = patch_quad(new, maxl, tc.SLOTS, road_m, common, T[i, q], Sf[i, q], grassy, twin)
                if new is None:
                    cannot.append((g["cx0"] + i, cy, q))
                    continue
                if not np.array_equal(new, a[i * 4 + q]):
                    a[i * 4 + q] = new
                    done.append((g["cx0"] + i, cy, q))
                    changed = True
        include = bool(changed or (plugin / rpaint.OUT / name).exists())
        if include:
            shards[name] = a.tobytes()
        for old_f in rows_dir.glob(f"{name[:-4]}-*"):
            old_f.unlink()
        _atomic(kf.with_suffix(".bin"), a.tobytes() if include else b"")
        _atomic(kf.with_suffix(".json"), json.dumps({"include": include, "done": done[n_done:],
                                                     "cannot": cannot[n_cannot:]}).encode())
    return shards, done, cannot, tw


def apply(plugin: Path, lc: Path = tx.LC) -> dict:
    shards, done, cannot, tw = plan(plugin, lc)
    out = plugin / "patch/tex"
    out.mkdir(parents=True, exist_ok=True)
    for name, data in shards.items():
        p = out / name
        if not p.exists() or p.read_bytes() != data:
            _atomic(p, data)
    for p in out.glob("cy*.bin"):
        if p.name not in shards:
            p.unlink()
    man = json.loads((plugin / "tex/manifest.json").read_text())
    doc = {"base_key": man["key"], "rule": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16],
           "quadrants": [list(c) for c in done], "cannot": [list(c) for c in cannot], "shards": sorted(shards)}
    _atomic(out / "twins.json", json.dumps(tw).encode())
    _atomic(out / "manifest.json", json.dumps(doc).encode())
    print(f"road paint patch: {len(done)} quadrants repainted (the water's edge, the corridor's grass) in {len(shards)} rows of cells; "
          f"{len(cannot)} quadrants hold no free layer for a road")
    return doc


def check(plugin: Path, lc: Path = tx.LC) -> list[str]:
    from tools.newworld.world import roadclear
    man = json.loads((plugin / "tex/manifest.json").read_text())
    qb = int(man["quad_bytes"])
    out = plugin / "patch/tex"
    faults = []
    doc = json.loads((out / "manifest.json").read_text())
    if doc["base_key"] != man["key"]:
        faults.append(f"the road paint patch was laid on base {doc['base_key']}, the base is {man['key']}")
    want, done, _, tw = plan(plugin, lc)
    from tools.newworld import edited
    mine, rows = edited.cells(ring=1), edited.rows(ring=1)      # in an edit its own cells are judged: the rest are as built
    if not (out / "twins.json").exists() or json.loads((out / "twins.json").read_text()) != tw:
        faults.append("twins.json is not the patch's grassless twins")
    on_disk = {p.name for p in out.glob("cy*.bin") if rows is None or int(p.name[2:-4]) in rows}
    if on_disk != set(want):
        faults.append(f"rows on disk {sorted(on_disk ^ set(want))[:4]} are not the patch's rows")
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    ok = {(c[0], c[1], c[2]) for c in done}
    for name in sorted(on_disk & set(want)):
        data = (out / name).read_bytes()
        cy = int(name[2:-4])
        if data != want[name] and (mine is None or any(
                data[i * 4 * qb:(i + 1) * 4 * qb] != want[name][i * 4 * qb:(i + 1) * 4 * qb]
                for i in range(len(data) // (4 * qb)) if (g["cx0"] + i, cy) in mine)):
            faults.append(f"{name}: applying the patch again writes other bytes")
        base = rpaint.row(plugin, name)
        for j in range(len(data) // qb):
            i, q = divmod(j, 4)
            if mine is not None and (g["cx0"] + i, cy) not in mine:
                continue
            if (g["cx0"] + i, cy, q) not in ok and data[j * qb:(j + 1) * qb] != base[j * qb:(j + 1) * qb]:
                faults.append(f"{name}: quadrant {g['cx0'] + i},{cy},{q} differs from the base outside the patch")
    faults += roadclear.paint_faults(plugin, lc)
    faults += road_vertex_faults(want, json.loads((plugin / "tex/materials.json").read_text()), tw,
                                 int(man["max_layers"]), qb)
    print(f"road paint patch check: {len(done)} quadrants, {len(on_disk)} rows: " + ("PASS" if not faults else "FAIL"))
    for f in faults[:20]:
        print(f"  FAIL {f}")
    return faults


def road_vertex_faults(rows: dict, mats: list, tw: list, maxl: int, qb: int) -> list[str]:
    """The world file's road grass rule over the patch's rows, as its writer's check counts it (groundtex,
    ground_textures.json road_grass): in a quadrant a road reaches, no vertex the road holds at road_vertex_opacity
    or more keeps any grassy weight."""
    r = groundtex.rule()
    vat, qat = math.ceil(r["road_vertex_opacity"] * 255), math.ceil(r["road_quadrant_opacity"] * 255)
    road, grassy = np.zeros(256, bool), np.zeros(256, bool)
    for i, m in enumerate(mats):
        road[i], grassy[i] = bool(m.get("road")), bool(m["grass"])
    for t in tw:
        road[t["index"]], grassy[t["index"]] = bool(mats[t["of"]].get("road")), False
    out = []
    for name, data in sorted(rows.items()):
        b = np.frombuffer(data, np.uint8)
        for j in range(len(b) // qb):
            row = b[j * qb:(j + 1) * qb]
            if row[0] == 0:
                continue
            ms, W = gm.decode(row, maxl)
            ms = np.array(ms)
            Wb = np.rint(W * 255)
            if not (road[ms] & (Wb.max(1) >= qat)).any():
                continue
            n = int(((Wb[road[ms]].sum(0) >= vat) & (Wb[grassy[ms]].sum(0) > 0)).sum())
            if n:
                out.append(f"{name}: quadrant {j}: {n} road vertices keep grassy weight")
    return out


def tex_row(plugin: Path, name: str) -> bytes:
    """The paint row the world file writes: the patch's when one is written, else the base's."""
    p = plugin / "patch/tex" / name
    return (p if p.exists() else plugin / "tex" / name).read_bytes()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("apply", "check"))
    ap.add_argument("--plugin", type=Path, default=Path("out/newworld/plugin"))
    ap.add_argument("--landcover", type=Path, default=tx.LC)
    a = ap.parse_args(argv)
    if a.cmd == "apply":
        apply(a.plugin, a.landcover)
        return 0
    return 1 if check(a.plugin, a.landcover) else 0


if __name__ == "__main__":
    sys.exit(main())
