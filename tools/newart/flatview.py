"""A banner seen face on at full size: its mesh's own triangles laid flat in the plane the cloth hangs in, each filled
from the texture through its UVs, cut where the texture's alpha cuts, on a neutral ground; two or more textures over
the same mesh side by side, so a made cloth is judged beside the held one it was made from, at the same size and light.

  python -m tools.newart.flatview <mesh> <out.png> <texture or file> [<texture or file> ...] [--height 900]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _mesh(model: str):
    from tools.places.assets.nifglb import dump
    from tools.places.assets.resolve import default, norm
    s = [x for x in dump(default().read(norm(model, "meshes")))["shapes"] if x.get("UV") is not None][0]
    return np.asarray(s["P"], float), np.asarray(s["UV"], float), np.asarray(s["I"]).reshape(-1, 3)


def flat(model: str, tex: Image.Image, height: int = 900, ground=(150, 166, 182)) -> Image.Image:
    """The cloth face on: the mesh's points on the two widest axes of the plane it hangs in, height pixels tall."""
    P, UV, I = _mesh(model)
    c = P - P.mean(0); _, _, vt = np.linalg.svd(c, full_matrices=False)
    xy = c @ vt[:2].T                                            # the plane the cloth hangs in
    if np.ptp(xy[:, 0]) > np.ptp(xy[:, 1]): xy = xy[:, ::-1]    # tall: second axis down the cloth
    if np.corrcoef(xy[:, 1], P[:, 2])[0, 1] > 0: xy[:, 1] = -xy[:, 1]   # its top at the top
    s = (height - 20) / np.ptp(xy[:, 1]); xy = (xy - xy.min(0)) * s + 10
    W = int(np.ptp(xy[:, 0]) + 20); out = np.zeros((height, W, 4)); out[..., :3] = ground; out[..., 3] = 255
    t = np.asarray(tex.convert("RGBA"), float); th, tw = t.shape[:2]
    for tri in I:
        a, b, cc = xy[tri]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), cc)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), cc)).astype(int)
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
        d = (b[1] - cc[1]) * (a[0] - cc[0]) + (cc[0] - b[0]) * (a[1] - cc[1])
        if abs(d) < 1e-9: continue
        l1 = ((b[1] - cc[1]) * (xx - cc[0]) + (cc[0] - b[0]) * (yy - cc[1])) / d
        l2 = ((cc[1] - a[1]) * (xx - cc[0]) + (a[0] - cc[0]) * (yy - cc[1])) / d
        l3 = 1 - l1 - l2; inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        uv = l1[..., None] * UV[tri[0]] + l2[..., None] * UV[tri[1]] + l3[..., None] * UV[tri[2]]
        px = np.clip((uv[..., 0] % 1) * tw, 0, tw - 1).astype(int); py = np.clip((uv[..., 1] % 1) * th, 0, th - 1).astype(int)
        col = t[py, px]; keep = inside & (col[..., 3] >= 128)
        ys, xs = yy[keep].astype(int), xx[keep].astype(int); ok = (ys >= 0) & (ys < height) & (xs >= 0) & (xs < W)
        out[ys[ok], xs[ok], :3] = col[keep][ok][:, :3]
    return Image.fromarray(out[..., :3].round().astype(np.uint8))


def texture(src: str) -> Image.Image:
    from tools.newart.emblem import held_texture
    return held_texture(src).convert("RGBA")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.newart.flatview")
    ap.add_argument("mesh"); ap.add_argument("out"); ap.add_argument("textures", nargs="+")
    ap.add_argument("--height", type=int, default=900)
    a = ap.parse_args(argv)
    tiles = [flat(a.mesh, texture(t), a.height) for t in a.textures]
    sheet = Image.new("RGB", (sum(t.width for t in tiles) + 10 * (len(tiles) + 1), a.height + 20), (64, 66, 70)); x = 10
    for t in tiles: sheet.paste(t, (x, 10)); x += t.width + 10
    sheet.save(a.out); print(a.out, sheet.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
