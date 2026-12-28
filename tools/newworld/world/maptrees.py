"""What a leafy tree wears at LOD level 16, the level the world map draws: a crown seen from above, over its own sides.

A billboard is two upright cards crossed at a right angle; from the map's high camera that reads as a cross (owner, chat,
2026-12-27: "I don't like the cross shaped trees"). Each leafy kind gets one small model instead, made by code from the
tree's own model and leaves:
  - the crown: a low roof of SIDES faces from its top to its rim, wearing the tree drawn from straight above, its leaves cut
    out; the heights of top and rim are read from the tree's own foliage, so a palm droops and a bush is a mound;
  - the sides: two crossed cards from the ground up to the roof alone, wearing the tree drawn from the side. They are under
    the crown when seen from above. A low bush has none.
Every kind wears one shared texture (TEXTURE), so a tile has one more shape, whatever trees stand in it.
"""
from __future__ import annotations

import math
import re

import numba as nb
import numpy as np

TEXTURE = "textures\\argonia\\maptrees\\maptrees.dds"
# by the size a kind mostly stands at (game units, the greater of its width and 0.7 of its height): the roof's faces, and
# the cards under it. At the map's closest a pixel is some 30 to 40 units.
SMALL, LARGE = 1200.0, 2000.0
FORMS = {"small": (4, 1), "middle": (4, 2), "large": (6, 2)}
ROUND = 0.75         # a roof's top stands this far up from rim to crown top: a crown is round, not a tent
UNEVEN = 0.15
GAP = 0.3            # a small kind has a card only where its crown stands clear of the ground by this share of its height
SIZE = 128           # texels a side of a drawing
TEST = 128           # the alpha a leaf's texel passes at


@nb.njit(cache=True)
def _raster(xy, z, uv, col, tex, a_test, out, depth, wrap):
    """Triangles [n, 3] of screen places xy, nearness z (greater is nearer), over out [h, w, 4]; alpha-tested."""
    h, w = depth.shape
    th, tw = tex.shape[:2]
    for i in range(len(xy)):
        x0, y0, x1, y1, x2, y2 = xy[i, 0, 0], xy[i, 0, 1], xy[i, 1, 0], xy[i, 1, 1], xy[i, 2, 0], xy[i, 2, 1]
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-9:
            continue
        for y in range(max(0, int(math.floor(min(y0, y1, y2)))), min(h - 1, int(math.ceil(max(y0, y1, y2)))) + 1):
            for x in range(max(0, int(math.floor(min(x0, x1, x2)))), min(w - 1, int(math.ceil(max(x0, x1, x2)))) + 1):
                px, py = x + 0.5, y + 0.5
                a = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / d
                b = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / d
                c = 1.0 - a - b
                if a < -1e-6 or b < -1e-6 or c < -1e-6:
                    continue
                zz = a * z[i, 0] + b * z[i, 1] + c * z[i, 2]
                if zz <= depth[y, x]:
                    continue
                u = a * uv[i, 0, 0] + b * uv[i, 1, 0] + c * uv[i, 2, 0]
                v = a * uv[i, 0, 1] + b * uv[i, 1, 1] + c * uv[i, 2, 1]
                if wrap:
                    tx, ty = int(math.floor(u * tw)) % tw, int(math.floor(v * th)) % th
                else:
                    tx, ty = min(tw - 1, max(0, int(u * tw))), min(th - 1, max(0, int(v * th)))
                if tex[ty, tx, 3] < a_test:
                    continue
                depth[y, x] = zz
                for k in range(3):
                    out[y, x, k] = tex[ty, tx, k] * (a * col[i, 0, k] + b * col[i, 1, k] + c * col[i, 2, k])
                out[y, x, 3] = 255.0


def draw(shapes: list[dict], view: np.ndarray, size: tuple[int, int], out=None, depth=None):
    """shapes [{"P", "UV", "I", "C" (per vertex tint or None), "rgba", "test", "wrap"}] drawn flat on by `view`, a [3, 4]
    that takes a point to (x, y, nearness) in texels. Returns (rgba float [h, w, 4], nearness)."""
    w, h = size
    out = np.zeros((h, w, 4)) if out is None else out
    depth = np.full((h, w), -np.inf) if depth is None else depth
    for s in shapes:
        q = (s["P"] @ view[:, :3].T + view[:, 3])[s["I"]]
        c = np.ones((len(s["P"]), 3)) if s.get("C") is None else np.asarray(s["C"], float)[:, :3]
        _raster(q[:, :, :2].astype(float), q[:, :, 2].astype(float), s["UV"][s["I"]].astype(float), c[s["I"]].astype(float),
                s["rgba"], float(s["test"]), out, depth, bool(s.get("wrap", True)))
    return out, depth


def tree_shapes(raw: bytes, tex) -> list[dict]:
    """A tree model's drawn shapes with their diffuse textures, for draw()."""
    import io

    from PIL import Image

    from tools.newworld.world import lodmodels
    from tools.places.assets import nifglb
    out = []
    head = nifglb.dump(raw)
    for x in head["shapes"]:
        x["skinned"] = False                 # a tree that sways by bones stands in its rest pose
    for p in lodmodels.parts(head):
        d = tex(p["tex"][0])
        if d is None:
            continue
        im = np.asarray(Image.open(io.BytesIO(d)).convert("RGBA"))
        out.append({**p, "rgba": im, "test": 80 if p["alpha_test"] else 0, "wrap": True})
    return out


def _fill(im: np.ndarray) -> np.ndarray:
    """The see-through texels given the colour of the leaves beside them, so no dark rim shows when the texture shrinks."""
    from scipy import ndimage
    on = im[:, :, 3] > 0
    if not on.any():
        return im
    at = ndimage.distance_transform_edt(~on, return_distances=False, return_indices=True)
    out = im[at[0], at[1]].copy()
    out[:, :, 3] = im[:, :, 3]
    return out


def _cover(on: np.ndarray) -> float:
    """The share of a drawing's outline that it covers."""
    from scipy.spatial import ConvexHull
    yx = np.argwhere(on)
    return len(yx) / max(ConvexHull(yx).volume, 1.0) if len(yx) > 8 and np.ptp(yx, 0).min() > 2 else 1.0


def leaves(shapes: list[dict]) -> list[dict]:
    """A tree's cut-out shapes, its leaves; every shape where none is cut out."""
    return [s for s in shapes if s["alpha_test"]] or shapes


MIDDLE = 0.45        # of a crown's reach: its middle
OPEN = 0.12          # the most of a crown's middle that may be bare or bark where the leaves round it are dense


def close(top: np.ndarray, leaf: np.ndarray, tilted: np.ndarray, centre: tuple[float, float], reach: float, most: float = 0.7, step: int = 4) -> np.ndarray:
    """A crown as it should read from the map's tilted camera, where only its top drawing is bare.
    `top`: the tree from straight above; `leaf`: the same of its leaves alone; `tilted`: its leaves from the map's camera.
      - a crown whose leaves hang (a willow, a bald cypress) is a few lines from above and dense from the tilt: its gaps are
        filled with what is seen from the tilt until it covers as much of its outline;
      - a crown that is a ring of leaves round a bare middle (the red trees) has its middle filled with its own leaves,
        taken from the ring. A star of fronds (a palm) meets in its middle in leaves and is left."""
    from scipy import ndimage
    on, seen = top[:, :, 3] > 0, tilted[:, :, 3] > 0
    want = min(most, _cover(seen))
    area = on.sum() / _cover(on)
    full, r = on, 0
    while full.sum() < want * area and r < 90:
        r += step
        near = np.pad(ndimage.distance_transform_edt(~np.pad(on, 96)) <= r, 1)
        full = (ndimage.distance_transform_edt(near) > r)[97:-97, 97:-97] & seen | on      # the leaves of it, their own ragged edge
    new = full & ~on
    out = top.copy()
    out[new, :3] = tilted[new, :3] * 0.9
    out[new, 3] = 255
    green = (leaf[:, :, 3] > 0) & (np.abs(leaf[:, :, :3] - top[:, :, :3]).sum(2) < 1) | new        # leaves that are seen from above
    low, ring, much = hollow(green, centre, reach)
    src = out.copy()
    for turn in (0.0, 2.1, 4.2, 1.0, 3.1, 5.2):
        if low.sum() < OPEN * math.pi * (MIDDLE * reach) ** 2 or green[low].mean() >= 0.85 * much:
            break
        # the bare part takes the leaves, and the gaps between them, that grow farther out on one side: leaf shapes stay whole
        y, x = np.nonzero(low & ~green)
        v = np.clip(y + round(math.sin(turn) * 0.68 * reach), 0, len(top) - 1)
        u = np.clip(x + round(math.cos(turn) * 0.68 * reach), 0, len(top) - 1)
        hit = ring[v, u]
        out[y[hit], x[hit], :3] = src[v[hit], u[hit], :3] * 0.95
        out[y[hit], x[hit], 3] = 255
        green[y[hit], x[hit]] = True
    return out


def hollow(green: np.ndarray, centre: tuple[float, float], reach: float) -> tuple[np.ndarray, np.ndarray, float]:
    """(the part of a crown's middle plainly barer than the leaves round it, those leaves, the share of their ground they
    cover): seen over patches of a tenth of the crown, so the gaps between one leaf and the next are no hollow."""
    from scipy import ndimage
    yy, xx = np.mgrid[:green.shape[0], :green.shape[1]]
    d = np.hypot(yy + 0.5 - centre[1], xx + 0.5 - centre[0])
    ring = green & (d > MIDDLE * reach) & (d < reach)
    dense = ndimage.gaussian_filter(green.astype(float), 0.07 * reach)
    much = float(np.percentile(dense[ring], 60)) if ring.any() else 0.0
    return (d <= (MIDDLE + 0.1) * reach) & (dense < 0.7 * much), ring, much


def openness(rgba: np.ndarray, leaf: np.ndarray, centre: tuple[float, float], reach: float) -> float:
    """The share of a crown's middle that is hollow."""
    green = (rgba[:, :, 3] > 0) & leaf
    low, _, _ = hollow(green, centre, reach)
    return float(low.sum() / (math.pi * (MIDDLE * reach) ** 2))


def make(shapes: list[dict], scale: float = 1.0) -> dict | None:
    """One kind: {"top", "side": rgba [SIZE, SIZE, 4], "P", "UV" (u in 0..1 of its own drawing), "card" (0 top, 1 side) per
    vertex, "I", "tall", "wide", "form"}, in the model's own units. `scale`: the size its things mostly stand at."""
    pts = np.concatenate([s["P"][s["I"]].reshape(-1, 3) for s in shapes])
    lo, hi = pts.min(0), pts.max(0)
    lo[2] = max(lo[2], -0.02 * (hi[2] - lo[2])) if hi[2] > 0 else lo[2]
    ss = 3
    n = SIZE * ss
    half = max(hi[0] - lo[0], hi[1] - lo[1]) / 2 * 1.02
    mid = (lo + hi) / 2
    k = n / (2 * half)
    top, zt = draw(shapes, np.array([[k, 0, 0, n / 2 - k * mid[0]], [0, -k, 0, n / 2 + k * mid[1]], [0, 0, 1, 0]]), (n, n))
    if not (top[:, :, 3] > 0).any():
        return None
    zt = np.where(np.isfinite(zt), zt, np.nan)
    # the side, seen along y
    tall = hi[2] - lo[2]
    kz = n / tall
    side, _ = draw(shapes, np.array([[k, 0, 0, n / 2 - k * mid[0]], [0, 0, -kz, kz * hi[2]], [0, -1, 0, 0]]), (n, n))
    fine = leaves(shapes)
    over = np.array([[k, 0, 0, n / 2 - k * mid[0]], [0, -k, 0, n / 2 + k * mid[1]], [0, 0, 1, 0]])
    leaf, _ = draw(fine, over, (n, n))
    t = math.radians(50)                      # as the map's camera is tilted, over the crown
    tilted, _ = draw(fine, np.array([[k, 0, 0, n / 2 - k * mid[0]], [0, -k * math.sin(t), -k * math.cos(t), n / 2 + k * (math.sin(t) * mid[1] + math.cos(t) * (hi[2] - 0.35 * tall))],
                                     [0, -math.cos(t), math.sin(t), 0]]), (n, n))
    got = leaf[:, :, 3] > 0
    if not got.any():
        got = top[:, :, 3] > 0
    gy, gx = np.nonzero(got)
    cu, cv = float(np.median(gx)) + 0.5, float(np.median(gy)) + 0.5
    far = float(np.percentile(np.hypot(gx + 0.5 - cu, gy + 0.5 - cv), 95))
    bare, green = top, np.abs(leaf[:, :, :3] - top[:, :, :3]).sum(2) < 1
    top = close(top, leaf, tilted, (cu, cv), far)
    changed = np.abs(top - bare).sum(2) > 0
    hole = [round(openness(q, g, (cu, cv), far), 3) for q, g in ((bare, green), (top, green | changed))]
    small = lambda im: _shrink(_fill(im), ss)
    top, side = small(top), small(side)
    # the roof, from the crown's own heights: the top over its middle, the rim where the leaves end on each side
    yy, xx = np.mgrid[:n, :n]
    X, Y = (xx + 0.5 - n / 2) / k + mid[0], (n / 2 - yy - 0.5) / k + mid[1]
    on = np.isfinite(zt)
    cx, cy = X[on].mean(), Y[on].mean()
    r, ang = np.hypot(X - cx, Y - cy), np.arctan2(Y - cy, X - cx)
    size = max(2 * half, 0.7 * tall) * scale
    form = "small" if size < SMALL else "middle" if size < LARGE else "large"
    m, cards = FORMS[form]
    reach = np.percentile(r[on], 98)
    apex = np.nanpercentile(zt[on & (r < 0.35 * reach)], 90) if (on & (r < 0.35 * reach)).any() else np.nanpercentile(zt, 95)
    P, UV = [(cx, cy, apex)], [((cx - mid[0]) / (2 * half) + 0.5, 0.5 - (cy - mid[1]) / (2 * half))]
    rims = []
    for i in range(m):
        a = 2 * math.pi * (i + 0.5) / m
        off = np.abs((ang - a + math.pi) % (2 * math.pi) - math.pi) < math.pi / m
        s = on & off
        far = np.percentile(r[s], 97) if s.any() else 0.5 * reach
        out = s & (r > 0.7 * far)
        z = float(np.nanpercentile(zt[out], 40)) if out.any() else apex
        far /= math.cos(math.pi / m) * 0.97
        # the drawing's own edge is as far as a corner goes
        c, d = math.cos(a), math.sin(a)
        room = min([(half - (cx - mid[0]) * np.sign(c)) / abs(c)] if abs(c) > 1e-6 else [1e9], [(half - (cy - mid[1]) * np.sign(d)) / abs(d)] if abs(d) > 1e-6 else [1e9])[0]
        far = min(far, room)
        rims.append((cx + far * c, cy + far * d, min(z, apex)))
    rim = float(np.median([z for *_, z in rims]))
    # an even roof reads as a haystack: its top stands off the middle, and every other corner of the rim hangs lower
    P[0] = (cx + UNEVEN * reach, cy - 0.5 * UNEVEN * reach, rim + ROUND * (apex - rim))
    UV[0] = ((P[0][0] - mid[0]) / (2 * half) + 0.5, 0.5 - (P[0][1] - mid[1]) / (2 * half))
    rims = [(x, y, z + (1 if i % 2 else -1) * UNEVEN * (apex - rim)) for i, (x, y, z) in enumerate(rims)]
    for x, y, z in rims:
        P.append((x, y, z))
        UV.append(((x - mid[0]) / (2 * half) + 0.5, 0.5 - (y - mid[1]) / (2 * half)))
    I = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)]
    card = [0] * len(P)
    if rim > lo[2] + (GAP if form == "small" else 0.12) * tall:
        up = rim + 0.35 * (apex - rim)
        for a, b in (((mid[0] - half, mid[1]), (mid[0] + half, mid[1])), ((mid[0], mid[1] - half), (mid[0], mid[1] + half)))[:cards]:
            j = len(P)
            P += [(*a, lo[2]), (*b, lo[2]), (*b, up), (*a, up)]
            v = (hi[2] - up) / tall
            UV += [(0, 1), (1, 1), (1, v), (0, v)]
            card += [1] * 4
            I += [(j, j + 1, j + 2), (j, j + 2, j + 3)]
    P = np.array(P)
    N = np.zeros_like(P)
    N[:, 2] = 1.0
    o = P[1:1 + m, :2] - (cx, cy)
    N[1:1 + m, :2] = 0.6 * o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    return {"top": top, "side": side, "P": P, "UV": np.clip(np.array(UV), 0, 1), "card": np.array(card), "N": N, "I": np.array(I),
            "tall": float(tall), "wide": float(2 * half), "form": form, "open": hole}


def _shrink(im: np.ndarray, s: int) -> np.ndarray:
    h, w = im.shape[0] // s, im.shape[1] // s
    return im.reshape(h, s, w, s, 4).mean((1, 3))


# ---- the made crowns: a folder with one model a kind and the one texture they share ---------------------------------

SHEET, HIGH = 2048, 4096           # the shared texture, 16 slots of SIZE by 32: a kind's top is a whole slot, its side half one;
COLS, ROWS = SHEET // SIZE, HIGH // SIZE     # room for 320 kinds, over the 256 the plan draws at most
FOLDER = "meshes\\argonia\\maptrees"
CROWN = re.compile(r"(?i)^meshes\\argonia\\maptrees\\")
TINT = 0.55                        # what DynDOLOD multiplies a billboard's colour by (FlatLODVertexColor), so near kinds match


def trunk(side: np.ndarray) -> np.ndarray:
    """The side drawing with its foot no wider than its trunk. The two sides stand crossed under the crown, so a foot of wide
    roots is a pale star on the map (owner, chat, 2026-12-27: "I don't like the cross shaped trees"). Only a drawing with a
    trunk is trimmed: one narrow between its leaves and a foot half as wide again."""
    on = side[:, :, 3] > TEST
    rows = np.flatnonzero(on.any(1))
    if not len(rows):
        return side
    wide = np.array([np.ptp(np.flatnonzero(on[y])) + 1 for y in rows])
    low = np.flatnonzero(rows >= rows[0] + 0.4 * np.ptp(rows))
    n = low[int(np.argmin(wide[low]))]
    if wide[n] > 0.35 * wide.max() or wide[n:].max() < 1.5 * wide[n]:
        return side
    out, half = side.copy(), wide[n] / 2 + 0.5
    x = float(np.flatnonzero(on[rows[n]]).mean())
    for y in range(rows[n], side.shape[0]):
        at = np.flatnonzero(on[y]) if on[y].any() else np.array([x])
        near = at[np.abs(at - x) <= 2 * half]
        x = float(np.clip(near.mean() if len(near) else x, x - 1, x + 1))
        out[y, np.abs(np.arange(side.shape[1]) - x) > half, 3] = 0
    return out


def untrimmed(folder) -> bool:
    """Whether crowns stored in `folder` were drawn before their feet were trimmed (`trunk`)."""
    import json
    from pathlib import Path
    f = Path(folder) / "crowns.json"
    return f.exists() and any("trunk" not in k for k in json.loads(f.read_text())["kinds"].values())


def model_of(edid: str) -> str:
    return f"{FOLDER}\\{edid.lower()}.nif"


def slot(n: int, side: bool) -> tuple[int, int, int, int]:
    """(x, y, w, h) of a kind's drawing: tops from the first row down, sides (half as wide) from the last row up."""
    if side:
        return (n % (2 * COLS)) * SIZE // 2, HIGH - SIZE * (1 + n // (2 * COLS)), SIZE // 2, SIZE
    return (n % COLS) * SIZE, n // COLS * SIZE, SIZE, SIZE


def sheet(draws: list[tuple[np.ndarray, np.ndarray]]) -> list[np.ndarray]:
    """The shared texture and its smaller copies, down to 4 texels a drawing: each kind's leaves cover as much of its slot
    in every copy, so a far crown neither thins out nor closes."""
    levels = []
    side = SHEET
    while side >= SHEET * 4 // SIZE:
        f = SHEET // side
        im = np.zeros((HIGH // f, side, 4), np.uint8)
        for n, pair in enumerate(draws):
            for k, d in enumerate(pair):
                x, y, w, h = (v // f for v in slot(n, bool(k)))
                if d.shape[1] > w * f:                  # a side is drawn square and kept half as wide
                    d = d.reshape(SIZE, w * f, 2, 4).mean(2)
                q = d.reshape(h, f, w, f, 4).mean((1, 3))
                want = float((d[:, :, 3] >= TEST).mean())
                a = np.sort(q[:, :, 3].ravel())[::-1]
                cut = max(float(a[min(len(a) - 1, int(round(want * len(a))) - 1)]), 1.0) if want > 0 else 256.0
                q[:, :, 3] = np.clip(q[:, :, 3] * (TEST / min(cut, 255.0)), 0, 255)
                im[y:y + h, x:x + w] = q.clip(0, 255).astype(np.uint8)
        levels.append(im)
        side //= 2
    return levels


def dds(levels: list[np.ndarray]) -> bytes:
    """BC3 with its smaller copies."""
    import io
    import struct

    from PIL import Image
    body, head = b"", b""
    for im in levels:
        b = io.BytesIO()
        Image.fromarray(im).save(b, "DDS", pixel_format="DXT5")
        head = head or b.getvalue()[:128]
        body += b.getvalue()[128:]
    h = bytearray(head)
    struct.pack_into("<I", h, 8, struct.unpack_from("<I", h, 8)[0] | 0x20000)         # DDSD_MIPMAPCOUNT
    struct.pack_into("<I", h, 28, len(levels))
    struct.pack_into("<I", h, 108, 0x401008)                                          # texture, complex, mipmap
    return bytes(h) + body


def nif(k: dict, n: int) -> bytes:
    """A kind's model: one shape, its UVs in its slots of the shared texture, half a texel inside them."""
    import subprocess
    import tempfile
    from pathlib import Path

    from tools.newworld.world import lodmodels
    UV = np.zeros_like(k["UV"], dtype=float)
    for c in (0, 1):
        x, y, w, h = slot(n, bool(c))
        m = k["card"] == c
        UV[m] = (np.array([x, y]) + 0.5 + k["UV"][m] * (w - 1, h - 1)) / (SHEET, HIGH)
    C = np.full((len(UV), 4), TINT)
    C[:, 3] = 1.0
    s = {"P": k["P"], "UV": UV, "N": k["N"], "C": C, "I": k["I"], "tex": [TEXTURE, "textures\\default_n.dds"], "two_sided": True, "alpha_test": True}
    with tempfile.TemporaryDirectory() as t:
        a, b = Path(t) / "in.bin", Path(t) / "out.nif"
        a.write_bytes(lodmodels.shapes_file([s]))
        subprocess.run([str(lodmodels.NIFLOD), str(a), str(b)], check=True, capture_output=True, timeout=60)
        return b.read_bytes()


def crossed(row: list[str]) -> bool:
    """A line of the tools' export that draws a billboard on the map: a tree whose level-16 form is a texture."""
    return len(row) > 15 and row[15].lower().endswith(".dds")


def build(folder, rows: list[list[str]], read=None, tex=None) -> dict:
    """The crowns of every kind those export lines draw as a billboard, into `folder` (a Data-shaped folder with
    crowns.json and drawings.npz). A kind made before stays as it was made; a new one takes the next slot."""
    import collections
    import hashlib
    import json
    from pathlib import Path
    folder = Path(folder)
    mf = folder / "crowns.json"
    doc = json.loads(mf.read_text()) if mf.exists() else {"kinds": {}}
    kinds = collections.defaultdict(lambda: ["", []])
    for r in rows:
        if crossed(r) or (len(r) > 15 and CROWN.match(r[15])):
            kinds[r[9].lower()][0] = r[12]
            kinds[r[9].lower()][1].append(float(r[8]))
    new = sorted(k for k in kinds if k not in doc["kinds"])
    feet = [k for k in doc["kinds"].values() if "trunk" not in k]
    if not new and not feet:
        return doc
    if read is None and new:
        from tools.newworld.world import lodplan
        read, tex = lodplan.resolver(), lodplan.tex_resolver()
    old = np.load(folder / "drawings.npz") if (folder / "drawings.npz").exists() else {"top": np.zeros((0, SIZE, SIZE, 4), np.uint8), "side": np.zeros((0, SIZE, SIZE, 4), np.uint8)}
    top, side, bad = list(old["top"]), list(old["side"]), []
    for k in feet:                 # only the drawing is trimmed: the kind's model, and so every tile, stays as it was made
        side[k["slot"]], k["trunk"] = trunk(side[k["slot"]]), True
    for e in new:
        model, at = kinds[e]
        raw = read(re.sub(r"(?i)^meshes\\", "", model))
        shapes = tree_shapes(raw, tex) if raw else []
        k = make(shapes, float(np.median(at))) if shapes else None
        if k is None:
            bad.append(f"{e} ({model}): its model cannot be drawn")
            continue
        n = len(top)
        if n // COLS + (n // (2 * COLS)) + 2 > ROWS:
            raise SystemExit("maptrees: the shared texture is full")
        top.append(k["top"].clip(0, 255).astype(np.uint8))
        side.append(trunk(k["side"].clip(0, 255).astype(np.uint8)))
        f = folder / Path(*model_of(e).split("\\"))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(nif(k, n))
        doc["kinds"][e] = {"slot": n, "model": model, "form": k["form"], "triangles": len(k["I"]), "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                           "points": np.round(k["P"], 2).tolist(), "roof": int((k["card"] == 0).sum()), "trunk": True}
    if bad:
        raise SystemExit("\n".join(f"FAULT {b}" for b in bad))
    np.savez_compressed(folder / "drawings.npz", top=np.array(top), side=np.array(side))
    f = folder / Path(*TEXTURE.split("\\"))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(dds(sheet(list(zip(top, side)))))
    mf.write_text(json.dumps(doc, indent=1, sort_keys=True))
    return doc


def wear(rows: list[list[str]], doc: dict) -> int:
    """The export's lines with each leafy tree's level-16 form its crown; levels 4 and 8 as they were. How many changed."""
    n = 0
    for r in rows:
        if crossed(r) and r[9].lower() in doc["kinds"]:
            r[15] = model_of(r[9])
            n += 1
    return n
