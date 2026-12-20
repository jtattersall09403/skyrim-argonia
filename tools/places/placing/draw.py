"""The survey drawn in plan: each floor, the fabric from shin to hip over it, every face with its label."""
from __future__ import annotations

import numpy as np

from .survey import CELL, HIP, SHIN

PX = 4   # pixels a 5 cm cell


def plan(sv, surface_ids=None, path=None, extra=None):
    """One picture of the floors named (every floor when none is): north up. `extra(draw, to_px)` may add to it."""
    from PIL import Image, ImageDraw
    nx, ny, _ = sv.shape
    img = Image.new("RGB", (nx * PX, ny * PX), (58, 58, 62))
    d = ImageDraw.Draw(img)
    floors = [s for s in sv.surfaces if (s.id in surface_ids if surface_ids else s.kind != "ledge")]

    def to_px(x, y):
        return ((x - sv.lo[0]) / CELL * PX, (ny - (y - sv.lo[1]) / CELL) * PX)
    for s in floors:
        col = (236, 226, 200) if s.kind == "floor" else (205, 200, 215)
        for (i, j), st in zip(s.ij, s.stood):
            c = col if st else tuple(int(v * 0.8) for v in col)
            d.rectangle([i * PX, (ny - 1 - j) * PX, i * PX + PX - 1, (ny - 1 - j) * PX + PX - 1], fill=c)
        a, b = int(sv.k(s.z + SHIN)), int(sv.k(s.z + HIP))
        solid = sv.fab[:, :, a:b + 1].any(2)
        lo, hi = s.ij.min(0) - 6, s.ij.max(0) + 7
        for i, j in zip(*np.nonzero(solid[max(lo[0], 0):hi[0], max(lo[1], 0):hi[1]])):
            i, j = i + max(lo[0], 0), j + max(lo[1], 0)
            d.rectangle([i * PX, (ny - 1 - j) * PX, i * PX + PX - 1, (ny - 1 - j) * PX + PX - 1], fill=(92, 80, 70))
    ids = {s.id for s in floors}
    for f in sv.faces:
        if f.surface not in ids:
            continue
        a, b = to_px(*f.a), to_px(*f.b)
        d.line([a, b], fill=(40, 90, 200) if f.low else (200, 40, 40), width=3)
        m = to_px(f.mid[0] + f.into[0] * 0.18, f.mid[1] + f.into[1] * 0.18)
        d.text((m[0] - 8, m[1] - 5), f.label, fill=(20, 20, 20))
    for name, p in sv.marks.items():
        x, y = to_px(p[0], p[1])
        d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(0, 120, 0), width=2)
    if extra:
        extra(d, to_px)
    if path:
        img.save(path)
    return img
