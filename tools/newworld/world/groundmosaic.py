"""Skyrim's broken ground beside our roads and in our widest one-texture swathes: two steps of the road paint patch
(tools/newworld/world/roadpatch.py), over the fixed base, in the quadrants they reach.

Measured (docs/research/skyrim/roads.md, docs/research/skyrim/place-ground.md; ours in
docs/research/world/ours-ground-128.md; design docs/design/ground-128.md):

- Skyrim's road paint edge is ragged: the road's 0.5 line wanders 1.2-2.4 m (sd) with a repeat of 3-7 m. Ours was
  smooth (sd 0.24-1.14 m). `edge`: the road's weight at a vertex 0.5 m or more outside the surface edge becomes the
  ramp's (roadpaint.pull) at the distance moved by value noise (EDGE_SD_M at EDGE_SCALE_M); the road's own layers
  and the ground's layers keep their shares among themselves.
- Skyrim's ground beside a road changes its dominant texture every 3-11 m; ours kept one verge texture for 150-520 m.
  `verge`: in the band from VERGE_IN to VERGE_OUT m outside the surface edge, spots of value noise (SPOT_SCALE_M,
  about a third of the band) give VERGE_SHARE of the verge material's weight to the heaviest ground material at the
  vertex: the region's own ground shows through in patches, its grass with it outside the grassless corridor.
- Skyrim's largest flat one-texture patch is 0.07-0.5 ha, 99% under 660 m2; ours reached 4.7 ha. `swathe`: a vertex
  of a connected one-texture area over SWATHE_M2 takes, in spots, SWATHE_SHARE of its dominant material's weight for
  a companion: the heaviest other ground material at the vertex, else the quadrant's next material (inside a
  quadrant only, so a shared edge vertex never differs between quadrants).

Every step is a function of the vertex's world position and its own weights, so a vertex shared by quadrants gets
the same weights in each (the seam rule); a grassy material never gains weight on the grassless corridor's vertices
(the zero set) nor anything on the road's surface.
"""
from __future__ import annotations

import math

import numpy as np

from tools.newworld.world import groundtex
from tools.newworld.world import roadpaint as rp

Q = 17
VERTEX_M = rp.VERTEX_M
EDGE_SD_M, EDGE_SCALE_M = 1.6, 5.0
EDGE_IN_M = 0.5            # the surface and its first half metre keep the base's road weight
VERGE_IN, VERGE_OUT = 0.5, 8.0
SPOT_SCALE_M, VERGE_SHARE, SPOT_CUT = 4.0, 0.9, 0.0
SWATHE_M2, SWATHE_SHARE, SWATHE_CUT = 2000.0, 0.7, 0.1
SWATHE_MIN_W = 0.5
ROAD_VERTEX_CAP = (math.ceil(groundtex.rule()["road_vertex_opacity"] * 255) - 2) / 255  # below a road vertex, rounding kept
PRESENT = 0.02             # a material counts at a vertex from this weight: well over the 1-2/255 by which one
# vertex's bytes may differ between the quadrants that share it, so every quadrant makes the same choice         # a vertex belongs to a one-texture area where its dominant material weighs this or more


def _hash(ix, iy, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def noise(xm, ym, scale_m: float, seed: int) -> np.ndarray:
    """Smooth value noise in [-1, 1] at world metres (x, y), one lattice point every scale_m."""
    x, y = np.asarray(xm, np.float64) / scale_m, np.asarray(ym, np.float64) / scale_m
    x0, y0 = np.floor(x), np.floor(y)
    fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    ix, iy = x0.astype(np.int64), y0.astype(np.int64)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return 2 * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy) - 1


def decode(row: np.ndarray, maxl: int) -> tuple[list[int], np.ndarray]:
    """A quadrant's bytes -> (its materials, weights [layers, Q*Q]) as the engine adds them."""
    n = int(row[0])
    mats = [int(m) for m in row[1:1 + n]]
    al = row[1 + maxl:].reshape(maxl - 1, Q * Q).astype(np.float64) / 255
    W = np.zeros((n, Q * Q))
    W[1:] = al[:n - 1]
    W[0] = np.clip(1 - W[1:].sum(0), 0, 1)
    return mats, W


def encode(row: np.ndarray, maxl: int, mats: list[int], W: np.ndarray) -> np.ndarray:
    """(materials, weights) -> the quadrant's bytes: each alpha layer its weight, the base the rest."""
    out = row.copy()
    out[0] = len(mats)
    out[1:1 + maxl] = 0
    out[1:1 + len(mats)] = mats
    ab = np.zeros((maxl - 1, Q * Q), np.int32)
    ab[:len(mats) - 1] = np.rint(np.clip(W[1:], 0, 1) * 255)
    over = np.clip(ab.sum(0) - 255, 0, None)
    for k in np.argsort(-ab.sum(1)):
        take = np.minimum(over, ab[k])
        ab[k] -= take
        over -= take
    if len(mats) > 1:
        # where the base weighs nothing its bytes leave it nothing: the rounding goes on the heaviest layer (a grassy
        # base kept at 1/255 grows its grass at full density)
        short = np.where(W[0] <= 0.5 / 255, np.clip(255 - ab.sum(0), 0, None), 0)
        top = ab[:len(mats) - 1].argmax(0)
        ab[top, np.arange(Q * Q)] += short
    out[1 + maxl:] = np.clip(ab, 0, 255).astype(np.uint8).reshape(-1)
    return out


def edge(W, mats, road_m, e_m, scale, xm, ym, Z, grassy) -> np.ndarray:
    """The road's weight moved to the ramp's at a noisy distance, beyond EDGE_IN_M outside the surface edge."""
    isroad = np.array([road_m[m] for m in mats])
    if not isroad.any() or isroad.all():
        return W
    s = noise(xm, ym, EDGE_SCALE_M, 11) * EDGE_SD_M * 1.7   # value noise's sd is about 0.59 of its amplitude
    want = rp.pull(e_m + s, scale)
    rt, gt = W[isroad].sum(0), W[~isroad].sum(0)
    v = (e_m > EDGE_IN_M) & (rt > PRESENT) & (gt > PRESENT)
    # on the zero set only grassless ground may grow: a vertex whose ground is grassy there keeps its weights
    g_grassy = np.array([grassy[m] for m in mats])
    v &= ~(Z & (W[~isroad & g_grassy].sum(0) > 1e-6)) if (~isroad & g_grassy).any() else True
    want = np.clip(want, 0.0, 1.0)
    # a road vertex (road weight at the road_vertex_opacity or more) carries no grass (groundtex rule): where the
    # ground the edge leaves keeps a grassy material, the road stops a byte short of a road vertex
    gw = W[~isroad & g_grassy].sum(0) if (~isroad & g_grassy).any() else np.zeros(W.shape[1])
    want = np.where(gw > 1e-6, np.minimum(want, ROAD_VERTEX_CAP), want)
    out = W.copy()
    out[:, v] = np.where(isroad[:, None], W[:, v] * (want[v] / rt[v]), W[:, v] * ((1 - want[v]) / gt[v]))
    return out


def give(W, mats, mask, frm, to_choice, share) -> np.ndarray:
    """At each vertex of mask, `share` of material index frm[v]'s weight (a layer index) moves to layer to[v]."""
    out = W.copy()
    for v in np.flatnonzero(mask):
        f, t = int(frm[v]), int(to_choice[v])
        if f < 0 or t < 0 or f == t:
            continue
        d = out[f, v] * share
        out[f, v] -= d
        out[t, v] += d
    return out


def heaviest_ground(W, mats, road_m, grassy, Z, exclude=None) -> np.ndarray:
    """Per vertex, the layer of the heaviest ground (not road) material with weight there, never a grassy one on
    the zero set; -1 where none."""
    ok = np.array([not road_m[m] for m in mats])[:, None] & (W > PRESENT)
    g = np.array([grassy[m] for m in mats])[:, None]
    ok &= ~(g & Z[None, :])
    if exclude is not None:
        ok &= np.arange(len(mats))[:, None] != exclude[None, :]
    # ties go to the lower material index, never to the layer order (which differs between quadrants)
    k = np.where(ok, W - 1e-9 * np.array(mats, float)[:, None], -1).argmax(0)
    return np.where(ok.any(0), k, -1)


def verge(W, mats, road_m, verge_m, e_m, xm, ym, Z, grassy, T) -> np.ndarray:
    """Spots in the verge band where the verge's weight goes to the ground at the vertex."""
    vk = [k for k, m in enumerate(mats) if verge_m[m]]
    if not vk:
        return W
    band = (e_m >= VERGE_IN) & (e_m <= VERGE_OUT) & ~T
    spot = noise(xm, ym, SPOT_SCALE_M, 23) > SPOT_CUT
    to = heaviest_ground(W, mats, road_m, grassy, Z)
    out = W
    for k in vk:
        out = give(out, mats, band & spot & (to >= 0), np.full(Q * Q, k), to, VERGE_SHARE)
    return out


def swathe(W, mats, road_m, grassy, Z, S, xm, ym, companion: int | None) -> tuple[list[int], np.ndarray]:
    """Spots of a one-texture area's vertices S where the dominant material's weight goes to a companion: the
    heaviest other ground material at the vertex, else, inside the quadrant (never on its edge), `companion`."""
    if not S.any():
        return mats, W
    dom = (W - 1e-9 * np.array(mats, float)[:, None]).argmax(0)
    spot = (noise(xm, ym, SPOT_SCALE_M, 37) > SWATHE_CUT) & S
    to = heaviest_ground(W, mats, road_m, grassy, Z, exclude=dom)
    if companion is not None and companion not in mats:
        inner = np.zeros((Q, Q), bool)
        inner[1:-1, 1:-1] = True
        need = spot & (to < 0) & inner.reshape(-1) & ~(Z & grassy[companion])
        if need.any():
            mats = mats + [companion]
            W = np.vstack([W, np.zeros((1, Q * Q))])
            to = np.where(need, len(mats) - 1, to)
    elif companion is not None:
        inner = np.zeros((Q, Q), bool)
        inner[1:-1, 1:-1] = True
        c = mats.index(companion)
        to = np.where(spot & (to < 0) & inner.reshape(-1) & ~(Z & grassy[companion]), c, to)
    return mats, give(W, mats, spot & (to >= 0), dom, to, SWATHE_SHARE)


def one_texture_areas(dom: np.ndarray, land: np.ndarray, min_vertices: int) -> np.ndarray:
    """[y, x] mask of the vertices of 4-connected areas of one dominant material (dom >= 0) of min_vertices or
    more, on land."""
    from scipy import ndimage
    out = np.zeros(dom.shape, bool)
    for m in np.unique(dom[(dom >= 0) & land]):
        lab, n = ndimage.label((dom == m) & land)
        if not n:
            continue
        size = np.bincount(lab.ravel())
        big = np.flatnonzero(size >= min_vertices)
        big = big[big > 0]
        if big.size:
            out |= np.isin(lab, big)
    return out
