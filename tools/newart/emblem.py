"""Paint a flat mark onto a held cloth or board: the faction emblems on Incaendo's banners and the trade marks on
Jokerine's sign boards (docs/phases/nw-art.md A6, A7; the recipe in docs/research/new-art/make1-design.md).

usage:
    python3 tools/newart/emblem.py mask  STENCIL.png OUT.png               # the stencil cut to a soft two-tone mask
    python3 tools/newart/emblem.py paint SPEC.json OUTDIR                   # every piece of the spec painted, its model built

A piece may carry `recolour` ({texture, model, texture_key} of another held cloth): its cloth is first recoloured to
that cloth's colour and lightness range, keeping its own weave, wear and fraying (a tattered banner in pale linen).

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


def _sat(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1); return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)


def lay(tex: Image.Image, m: Image.Image, box, how: str, colour, seed: str, breakup: float = 0, depth: float = 0.55, mute: float = 0, thicken: int = 0,
        field_sat: float = 0, ratio: float = 0, tint: float = 0, fade: float = 0, lift_mark=False):
    """The mark laid on the texture in the box (fractions of the texture: x0, y0, x1, y1), fitted inside it.
    Skyrim's dye (docs/research/new-art/signs-how-skyrim-does-it.md, section 3): field_sat brings the cloth's median
    saturation down to that value; ratio sets the dyed mark's brightness to that many times the field's (Skyrim: 2 to
    3); tint mixes the mark's colour that far toward the field's own hue, so it is never a clean white; fade lightens
    and greys the cloth and the dye unevenly toward the foot and the edges."""
    alpha = tex.getchannel("A") if "A" in tex.getbands() else None    # a ragged cloth's cut edge, kept as it is
    t = np.asarray(tex.convert("RGB"), float); H, W = t.shape[:2]
    if lift_mark:                                                # the held cloth's own emblem lifted out first (picture.lift)
        from tools.newart.picture import lift
        lb = lift_mark if isinstance(lift_mark, list) else box          # a list: the area the held emblem covers, and a fifth
        t = lift(t, (int(lb[0] * W), int(lb[1] * H), int(lb[2] * W), int(lb[3] * H)), False,   # number the twin half's offset
                 int(lb[4] * W) if isinstance(lift_mark, list) and len(lb) > 4 else None)
    if field_sat:
        cur = float(np.median(_sat(t)[int(box[1] * H):int(box[3] * H), int(box[0] * W):int(box[2] * W)]))
        mute = max(mute, 1 - field_sat / cur) if cur > field_sat else mute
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
    fmean = t[y0:y1, x0:x1].reshape(-1, 3).mean(0)
    if tint: col = col * (1 - tint) + fmean / max(fmean.mean(), 1) * col.mean() * tint
    if ratio: col = col * (ratio * np.median(field) / max(col.mean(), 1))
    col = np.clip(col, 0, 255)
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
    if fade:                                                     # sun and rain: paler and greyer toward the foot and the edges, unevenly
        yy, xx = np.mgrid[0:H, 0:W]; f = fade * np.clip(0.55 * (yy / H) ** 2 + 0.45 * (np.abs(xx / W - 0.5) * 2) ** 3, 0, 1)
        f = f * (0.6 + 0.8 * _noise((H, W), seed + "fade", 30))[..., None] if f.ndim == 3 else (f * (0.6 + 0.8 * _noise((H, W), seed + "fade", 30)))[..., None]
        g = out.mean(-1, keepdims=True); out = out + ((g * 1.15) - out) * np.clip(f, 0, 0.8)
    sel = a > 0.5
    im = Image.fromarray(out.round().astype(np.uint8))
    if alpha is not None: im.putalpha(alpha)
    return im, {"box": [round(v, 3) for v in box], "field_lc": _lc(t[y0:y1, x0:x1]), "mark_lc": _lc(out[sel]) if sel.any() else None,
                                                            "mark_share": round(float((a[y0:y1, x0:x1] > 0.5).mean()), 3)}


FIT = {"width": 0.65, "height": 0.40, "top": 0.15}   # Skyrim's Imperial banner: emblem 59% of the cloth's width, centred, from 15% down


def cloth(model: str, tex: Image.Image, texture_key: str = None) -> np.ndarray:
    """The cloth a banner model really shows on its texture: its triangles drawn in UV space, less what its alpha test
    cuts away (the ragged foot, the torn edges and the holes)."""
    from PIL import ImageDraw
    from tools.newart.held import reader
    from tools.places.assets.nifglb import dump
    key, read = reader(model); W, H = tex.size; m = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(m)
    for s in dump(read(key))["shapes"]:
        if s.get("UV") is None or s.get("I") is None: continue
        if texture_key and not any(texture_key.lower().endswith(t.lower().replace("\\", "/").removeprefix("textures/")) for t in (s.get("tex") or [])[:1] if t): continue
        uv = np.asarray(s["UV"], float) * [W, H]
        for tri in np.asarray(s["I"]).reshape(-1, 3): dr.polygon([tuple(uv[i]) for i in tri], fill=255)
    c = np.asarray(m) > 0
    if "A" in tex.getbands(): c &= np.asarray(tex.getchannel("A")) >= 128
    return c


def fit_box(c: np.ndarray, stencil: Image.Image) -> list:
    """The emblem's square box (fractions) on the cloth mask c: centred on the cloth's centre line, its full width no
    more than FIT["width"] of the narrowest clear width over the emblem's rows, its height no more than FIT["height"] of
    the cloth's height, its top FIT["top"] of the way down: so the field frames it on both sides, as on Skyrim's banners."""
    H, W = c.shape; ys = np.nonzero(c.any(1))[0]; top, bot = ys.min(), ys.max(); ch = bot - top
    a = np.asarray(stencil, float) > 127; yy, xx = np.nonzero(a); aspect = (np.ptp(xx) + 1) / (np.ptp(yy) + 1)
    rows = range(int(top + FIT["top"] * ch), int(top + (FIT["top"] + FIT["height"]) * ch))
    left = np.array([np.argmax(c[r]) for r in rows]); right = np.array([W - 1 - np.argmax(c[r][::-1]) for r in rows])
    cx = float(np.median((left + right) / 2)); clear = float(np.min(np.minimum(cx - left, right - cx))) * 2
    ew = min(FIT["width"] * clear, FIT["height"] * ch * aspect); eh = ew / aspect; side = max(ew, eh)
    cy = top + FIT["top"] * ch + eh / 2
    return [(cx - side / 2) / W, (cy - side / 2) / H, (cx + side / 2) / W, (cy + side / 2) / H]


def recolour(tex: Image.Image, cmask: np.ndarray, ref: Image.Image, rmask: np.ndarray) -> Image.Image:
    """A cloth's colour moved onto another's: the cloth's own light and dark (weave, wear, stains, the darker fraying at
    its holes) kept in order, its lightness mapped through the reference cloth's lightness distribution (a histogram
    match over the cloth each shows), its hue and saturation those of the reference's average. The cut edge (alpha) is kept."""
    t = np.asarray(tex.convert("RGB"), float); r = np.asarray(ref.convert("RGB"), float)
    lt, lr = t.mean(-1), r.mean(-1); src = np.sort(lt[cmask]); dst = np.sort(lr[rmask])
    q = np.interp(lt, src, np.linspace(0, 1, len(src)))                       # each pixel's rank among the cloth's own
    new_l = np.interp(q, np.linspace(0, 1, len(dst)), dst)
    chroma = r[rmask].mean(0) / r[rmask].mean()                               # the reference's hue, as a ratio over its grey
    out = np.clip(new_l[..., None] * chroma, 0, 255)
    im = Image.fromarray(out.round().astype(np.uint8))
    if "A" in tex.getbands(): im.putalpha(tex.getchannel("A"))
    return im


def paint(spec: dict, outdir: Path) -> dict:
    from tools.places.assets.dds import decode
    from tools.newart.held import held
    outdir.mkdir(parents=True, exist_ok=True); res = {}
    for p in spec["pieces"]:
        src = Path(p["texture"]); tex = decode(src.read_bytes()) if src.suffix.lower() == ".dds" else Image.open(src)
        tex = tex if isinstance(tex, Image.Image) else Image.fromarray(tex)
        if p.get("enlarge"):        # a fine weave the upscaler smooths away (it fails upscale.py's check): enlarged here, the mark painted at the new size
            tex = tex.resize((tex.size[0] * p["enlarge"], tex.size[1] * p["enlarge"]), Image.LANCZOS)
        if p.get("recolour"):       # the cloth takes another held cloth's colour and tone range: {"texture", "model", "texture_key"} of that cloth
            rc = p["recolour"]; rs = Path(rc["texture"]); rt = decode(rs.read_bytes()) if rs.suffix.lower() == ".dds" else Image.open(rs)
            rt = rt if isinstance(rt, Image.Image) else Image.fromarray(rt)
            if p.get("enlarge"): rt = rt.resize((rt.size[0] * p["enlarge"], rt.size[1] * p["enlarge"]), Image.LANCZOS)
            tex = recolour(tex, cloth(p["model"], tex, p["texture_key"]), rt, cloth(rc["model"], rt, rc["texture_key"]))
        mk = mask(Path(p["stencil"]), size=2048)
        if p.get("fit") == "cloth":                  # placed and sized on the cloth the model shows, not the texture's rectangle
            p["box"] = fit_box(cloth(p["model"], tex, p["texture_key"]), mk)
        im, num = lay(tex, mk, p["box"], p["how"], p["colour"], p["id"], p.get("breakup", 0), p.get("depth", 0.55), p.get("mute", 0), p.get("thicken", 0),
                       p.get("field_sat", 0), p.get("ratio", 0), p.get("tint", 0), p.get("fade", 0), p.get("lift", False))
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
