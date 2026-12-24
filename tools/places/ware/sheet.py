"""Every piece of the ware drawn from its own triangles and materials beside a one-metre rule, so a maker sees what was
made before it goes near a room: ray cast (Embree), one light over the shoulder, one soft from the sky."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


@lru_cache(None)
def _map(site: Path, extra: Path, name: str):
    import finish
    for d in (extra, site / "materials"):
        for n in (name, finish.substrate(name)):
            if (d / f"{n}.png").exists():
                im = Image.open(d / f"{n}.png").convert("RGB")
                if (d / f"{n}_a.png").exists():
                    im.putalpha(Image.open(d / f"{n}_a.png").convert("L"))
                rgb = np.asarray(im.convert("RGBA").resize((1024, 1024))).astype("f") / 255
                return rgb
    return np.full((4, 4, 4), .6, "f")


def view(site: Path, stock: Path, maps: Path, key: str, size=360, yaw=-32.0, pitch=22.0, span=None):
    import finish

    from tools.places.placing.geom import Rays
    model = json.loads((stock / "atlas/city.json").read_text())
    raw = np.memmap(stock / "atlas/city0.bin", mode="r", dtype="<f4").reshape(-1, 8)
    parts = [(m, np.asarray(raw[i // 32:i // 32 + n])) for m, i, n in model["pieces"][key]["0"]]
    V = np.concatenate([v for _, v in parts])
    mat = np.concatenate([np.full(len(v) // 3, k) for k, (_, v) in enumerate(parts)])
    lo, hi = V[:, :3].min(0), V[:, :3].max(0)
    c = (lo + hi) / 2
    span = span or float(np.linalg.norm(hi - lo)) * 1.02
    a, b = math.radians(yaw), math.radians(pitch)
    fwd = np.array([-math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), -math.sin(b)])
    right = np.array([math.cos(a), math.sin(a), 0.0])
    up = np.cross(right, fwd)
    n = size * 2
    g = (np.arange(n) + .5) / n - .5
    X, Y = np.meshgrid(g, -g)
    o = c - fwd * 8 + (X[..., None] * right + Y[..., None] * up).reshape(-1, 3) * span
    rays = Rays(V[:, :3].reshape(-1, 3, 3).astype(float))
    d = np.tile(fwd, (len(o), 1))
    img = np.full((len(o), 3), .93, "f")
    live = np.arange(len(o))
    start = o.copy()
    for _ in range(4):                 # past what a leaf's cut-out leaves open
        t, prim, _n = rays.cast(start[live], d[live], 1e3)
        ok = np.isfinite(t)
        live, t, prim = live[ok], t[ok], prim[ok].astype(int)
        if not len(live):
            break
        p = start[live] + d[live] * t[:, None]
        T = V.reshape(-1, 3, 8)[prim]
        e0, e1, e2 = T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3], p - T[:, 0, :3]
        d00, d01, d11 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1)
        d20, d21 = (e2 * e0).sum(1), (e2 * e1).sum(1)
        den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
        v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        A = T[:, 0] * (1 - v - w)[:, None] + T[:, 1] * v[:, None] + T[:, 2] * w[:, None]
        nn = A[:, 3:6] / np.maximum(np.linalg.norm(A[:, 3:6], axis=1), 1e-9)[:, None]
        rgb = np.zeros((len(live), 4), "f")
        for k, (m, _v) in enumerate(parts):
            q = mat[prim] == k
            tex = _map(site, maps, m)
            s = tex.shape[0]
            rgb[q] = tex[(A[q, 7] * s).astype(int) % s, (A[q, 6] * s).astype(int) % s]
            if m in finish.STAINS:
                rgb[q, :3] *= finish.pigment(m, A[q, 6:8]) ** (1 / 2.2)
        solid = rgb[:, 3] > .5
        sun = np.array([-.45, -.62, .64])
        nn = np.where(((nn @ fwd) > 0)[:, None], -nn, nn)
        lit = .42 + .16 * nn[:, 2] + .68 * np.clip(nn @ sun, 0, None)
        far, _, _ = rays.cast(p + nn * .004, np.tile(sun, (len(p), 1)), 3.0)
        lit = np.where(np.isfinite(far), .42 + .16 * nn[:, 2], lit)
        img[live[solid]] = np.clip(rgb[solid, :3] * lit[solid, None] * 1.15, 0, 1)
        start[live] = p + d[live] * .002
        live = live[~solid]
    im = Image.fromarray((img.reshape(n, n, 3) * 255).astype("u1")).resize((size, size), Image.LANCZOS)
    return im, hi - lo, len(V) // 3, span


def sheet(site: Path, stock: Path, maps: Path, out: Path, keys=None, size=360, across=6) -> Path:
    model = json.loads((stock / "atlas/city.json").read_text())
    keys = keys or sorted(model["pieces"])
    down = math.ceil(len(keys) / across)
    im = Image.new("RGB", (size * across, (size + 34) * down), "white")
    d = ImageDraw.Draw(im)
    for k, key in enumerate(keys):
        a, s, tris, span = view(site, stock, maps, key, size)
        x, y = k % across * size, k // across * (size + 34)
        im.paste(a, (x, y))
        d.line((x + 8, y + size - 6, x + 8 + size / span * min(1.0, .5 if span < 1.2 else 1.0), y + size - 6), fill="black", width=3)
        d.text((x + 6, y + size + 2), key, fill="black")
        d.text((x + 6, y + size + 16), f"{s[0]:.2f} x {s[1]:.2f} x {s[2]:.2f} m, {tris} triangles; bar {'0.5' if span < 1.2 else '1'} m", fill=(90, 90, 90))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=88)
    return out
