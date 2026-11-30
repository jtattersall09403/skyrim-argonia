"""Paint a flat mark onto a held cloth or board: the faction emblems on Incaendo's banners and the trade marks on
Jokerine's sign boards (docs/phases/nw-art.md A6, A7; the recipe in docs/research/new-art/make1-design.md).

usage:
    python3 tools/newart/emblem.py mask  STENCIL.png OUT.png               # the stencil cut to a soft two-tone mask
    python3 tools/newart/emblem.py paint SPEC.json OUTDIR                   # every piece of the spec painted, its model built

A stencil is a generated picture of the mark, black on a light ground. `mask` takes the ground's level from the
picture's border, so a paper-coloured or slightly shaded ground still cuts clean, crops to the mark and pads it square.

`paint` reads the held model's own colour texture (never a capture), and lays the mark in one of three ways, each
keeping the texture's own detail under it: `dye` (cloth: the dye colour times the weave's own light and dark, so folds,
grain and wear still show), `scratch` (cloth: the mark scraped pale into the cloth, broken where the blade skipped) and
`paint` (board: paint along the wood's grain, worn through in streaks along it). Wear comes from a noise field fixed by
the piece's id, so a rerun gives the same picture. The model's other textures (its normal map, the board's frame and
post) are the held ones, untouched; the painted colour texture is the only new one. Each piece is written as
OUTDIR/<id>.png (the painted texture, the held texture's size), OUTDIR/<id>.glb (the held model in metres with it) and
its numbers in OUTDIR/measures.json: the lightness and chroma of the painted area against the held texture's (the
game's band for that cloth or board), and the mark's share of the field. Nothing it writes is committed."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def mask(stencil: Path, out: Path = None, size: int = 1024) -> Image.Image:
    a = np.asarray(Image.open(stencil).convert("L"), float)
    border = np.concatenate([a[:8].ravel(), a[-8:].ravel(), a[:, :8].ravel(), a[:, -8:].ravel()])
    ground, ink = np.median(border), np.percentile(a, 2)
    m = np.clip((ground - 18 - a) / max(ground - 18 - ink, 1), 0, 1)
    ys, xs = np.nonzero(m > 0.5)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape; s = max(h, w); p = np.zeros((s, s)); p[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = m
    im = Image.fromarray((p * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    if out: im.save(out)
    return im


def _noise(shape, seed: str, scale: float, stretch=(1, 1)) -> np.ndarray:
    """Smooth noise 0..1, fixed by the seed; stretch makes it run along an axis (wood grain)."""
    r = np.random.default_rng(int(hashlib.sha1(seed.encode()).hexdigest()[:8], 16)); out = np.zeros(shape)
    for o in range(4):
        f = scale * 2 ** o; gh, gw = max(2, int(shape[0] / f / stretch[0])), max(2, int(shape[1] / f / stretch[1]))
        g = Image.fromarray((r.random((gh, gw)) * 255).astype(np.uint8)).resize(shape[::-1], Image.BICUBIC)
        out += np.asarray(g, float) / 255 / 2 ** o
    out -= out.min(); return out / max(out.max(), 1e-6)


def _lc(rgb: np.ndarray) -> tuple:
    """Median lightness (0..100, the L of Lab by a quick formula) and chroma of a set of pixels."""
    l = 116 * np.cbrt(np.clip((0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]) / 255, 0.008856, 1)) - 16
    c = rgb.max(-1) - rgb.min(-1)
    return round(float(np.median(l)), 1), round(float(np.median(c)), 1)


def lay(tex: Image.Image, m: Image.Image, box, how: str, colour, seed: str, breakup: float = 0, depth: float = 0.55, mute: float = 0, thicken: int = 0):
    """The mark laid on the texture in the box (fractions of the texture: x0, y0, x1, y1), fitted inside it."""
    alpha = tex.getchannel("A") if "A" in tex.getbands() else None    # a ragged cloth's cut edge, kept as it is
    t = np.asarray(tex.convert("RGB"), float); H, W = t.shape[:2]
    if mute:                                                     # a dyed cloth brighter than the game's cloths: its chroma brought down
        g = t.mean(-1, keepdims=True); t = g + (t - g) * (1 - mute)
    if thicken:                                                  # thin strokes that blur away at 8 m: the mark grown by that many pixels
        m = m.filter(ImageFilter.MaxFilter(2 * thicken + 1))
    x0, y0, x1, y1 = int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)
    s = min(x1 - x0, y1 - y0); ox, oy = x0 + (x1 - x0 - s) // 2, y0 + (y1 - y0 - s) // 2
    a = np.zeros((H, W)); a[oy:oy + s, ox:ox + s] = np.asarray(m.resize((s, s), Image.LANCZOS), float) / 255
    lum = t.mean(-1); field = lum[y0:y1, x0:x1]
    weave = lum / max(np.median(field), 1)                       # the cloth's or board's own light and dark, about 1
    col = np.array(colour, float)
    if how == "dye":
        a *= 0.92 - 0.35 * _noise((H, W), seed, 40) ** 2          # worn thinner in patches, never everywhere at once
        if breakup:                                              # printed cloth: the dye skips the weave's raised threads
            from scipy.ndimage import gaussian_filter
            hi = lum - gaussian_filter(lum, 2)
            a *= np.clip(1 - breakup * hi / max(np.percentile(np.abs(hi), 95), 1), 0, 1)
        new = np.clip(col * weave[..., None] ** 0.9, 0, 255)
    elif how == "scratch":
        cut = _noise((H, W), seed, 6) > 0.32                     # where the blade skipped
        a = np.where(cut, a, a * 0.15)
        new = np.clip(t * (1 - depth) + col * depth * weave[..., None] ** 0.5, 0, 255)   # depth: how far the scrape lifts toward the bare fibre
    elif how == "paint":
        a *= np.clip(1.75 - 0.9 * _noise((H, W), seed, 18, stretch=(1, 9)), 0, 1)  # solid, worn through in a few streaks along the grain
        new = np.clip(col * weave[..., None] ** 0.4, 0, 255)
    else:
        raise SystemExit(f"unknown way {how}")
    out = t * (1 - a[..., None]) + new * a[..., None]
    sel = a > 0.5
    im = Image.fromarray(out.round().astype(np.uint8))
    if alpha is not None: im.putalpha(alpha)
    return im, {"field_lc": _lc(t[y0:y1, x0:x1]), "mark_lc": _lc(out[sel]) if sel.any() else None,
                                                            "mark_share": round(float((a[y0:y1, x0:x1] > 0.5).mean()), 3)}


def paint(spec: dict, outdir: Path) -> dict:
    from tools.places.assets.dds import decode
    from tools.newart.held import held
    outdir.mkdir(parents=True, exist_ok=True); res = {}
    for p in spec["pieces"]:
        tex = decode(Path(p["texture"]).read_bytes()); tex = tex if isinstance(tex, Image.Image) else Image.fromarray(tex)
        if p.get("enlarge"):        # a fine weave the upscaler smooths away (it fails upscale.py's check): enlarged here, the mark painted at the new size
            tex = tex.resize((tex.size[0] * p["enlarge"], tex.size[1] * p["enlarge"]), Image.LANCZOS)
        im, num = lay(tex, mask(Path(p["stencil"]), size=2048), p["box"], p["how"], p["colour"], p["id"], p.get("breakup", 0), p.get("depth", 0.55), p.get("mute", 0), p.get("thicken", 0))
        im.save(outdir / f"{p['id']}.png")
        up = outdir / f"{p['id']}.up.png"          # the upscaler's copy, once made and checked (upscale step), drawn in its place
        use = up if p.get("upscaled") and up.exists() else outdir / f"{p['id']}.png"
        g = held(p["model"], str(outdir / f"{p['id']}.glb"), 2048, override={p["texture_key"]: use})
        res[p["id"]] = {**num, **g, "texture_px": list(Image.open(use).size), "held_texture": p["texture_key"], "texture": use.name}
    (outdir / "measures.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    if sys.argv[1] == "mask":
        mask(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "paint":
        print(json.dumps(paint(json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])), indent=1))
