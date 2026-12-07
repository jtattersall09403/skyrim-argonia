"""Paint a flat mark onto a held cloth or board: the faction emblems on Incaendo's banners and the trade marks on
Jokerine's sign boards (docs/phases/nw-art.md A6, A7; the recipe in docs/research/new-art/make1-design.md).

usage:
    python3 tools/newart/emblem.py mask  STENCIL.png OUT.png               # the stencil cut to a soft two-tone mask
    python3 tools/newart/emblem.py paint SPEC.json OUTDIR                   # every piece of the spec painted, its model built

A piece may carry `wear` (see `worn`): a dye aged by hand, its outline off the straight, blotched and broken along the
weave, for a mark that would otherwise read as printed.

A piece may carry `recolour` ({texture, model, texture_key} of another held cloth): its cloth is first recoloured to
that cloth's colour and lightness range, keeping its own weave, wear and fraying (a tattered banner in pale linen).
A held banner that already carries a mark of its own (a mod's banner given our mark) carries `clear` ({box: fractions
of the cloth's bounding box, k}): its old mark is taken out first and the field filled over it with the weave kept.
`trim` ({colour, held: true} or {colour, zigzag: {...}}, ratio, breakup) works gold thread into the cloth after the
mark: the held banner's own embroidered trim re-threaded, or a zigzag border down both long sides of a plain cloth.

A stencil is a generated picture of the mark, black on a light ground. `mask` takes the ground's level from the
picture's border, so a paper-coloured or slightly shaded ground still cuts clean, crops to the mark and pads it square.

`paint` reads the held model's own colour texture (never a capture), and lays the mark in one of three ways, each
keeping the texture's own detail under it: `dye` (cloth: the dye colour times the weave's own light and dark, so folds,
grain and wear still show), `opaque` (a pale paint over a patterned skin, covering it, worn by `wear`), `scratch` (cloth: the mark scraped pale into the cloth, broken where the blade skipped) and
`paint` (board: paint along the wood's grain, worn through in streaks along it). Wear comes from a noise field fixed by
the piece's id, so a rerun gives the same picture. The model's other textures (its normal map, the board's frame and
post) are the held ones, untouched; the painted colour texture is the only new one. Each piece is written as
OUTDIR/<id>.png (the painted texture, the held texture's size), OUTDIR/<id>.glb (the held model in metres with it) and
its numbers in OUTDIR/measures.json: the lightness and chroma of the painted area against the held texture's (the
game's band for that cloth or board), and the mark's share of the field. Nothing it writes is committed."""
import hashlib, io, json, sys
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
        field_sat: float = 0, ratio: float = 0, tint: float = 0, fade: float = 0, lift_mark=False, wear: dict = None):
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
        if wear:
            a = worn(a, lum, seed, wear)
        new = np.clip(col * weave[..., None] ** 0.9, 0, 255)
    elif how == "opaque":                                        # paint laid over a patterned hide or skin, covering it: a little of the ground's relief left
        from scipy.ndimage import gaussian_filter
        body = gaussian_filter((a > 0.5).astype(float), 0.8)            # the paint covers: no see-through wash
        if wear:                                                     # worn as paint wears: whole chips gone, the ground clean in them
            w = worn(a, lum, seed, wear)
            chips = (w > wear.get("chip", 0.25) * max(w.max(), 1e-6)) | (_noise((H, W), seed + "keep", 25) > 0.6)
            body = body * gaussian_filter(chips.astype(float), 0.7)
        a = body
        relief = gaussian_filter(lum, 6) / max(np.median(lum), 1)       # only the skin's broad light and shadow, never its pattern
        brushv = 0.94 + 0.12 * _noise((H, W), seed + "brush", 20, stretch=(1, 4))
        dirt = 1 - 0.18 * _noise((H, W), seed + "dirt", 12) ** 3
        new = np.clip(col * (relief ** 0.35 * brushv * dirt)[..., None], 0, 255)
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
    im = Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))
    if alpha is not None: im.putalpha(alpha)
    return im, {"box": [round(v, 3) for v in box], "field_lc": _lc(t[y0:y1, x0:x1]), "mark_lc": _lc(out[sel]) if sel.any() else None,
                                                            "mark_share": round(float((a[y0:y1, x0:x1] > 0.5).mean()), 3)}


def worn(a: np.ndarray, lum: np.ndarray, seed: str, w: dict) -> np.ndarray:
    """A dyed mark aged by hand so it reads as old dye in cloth, not a print (a dark dye on pale cloth shows every clean
    edge). `w` (each optional, 0 to 1): `edge` breaks the outline along the weave's threads; `fine` drops the thin
    strokes (rays, bars) out in places, `fine_px` the stroke width counted thin; `patches` thins the dye in soft blotches
    (`patch_px` their size) and `lost` nearly loses the worst of them; `bleed` lets the dye creep into the cloth round
    the heavy parts; `faint` takes the whole mark down. For a material other than cloth: `creases` cracks the mark along
    a hide's dark creases; `rows` makes the dye take more on some reeds than others (`row_px` one reed); `stitch`
    breaks it where a mat's binding crosses the reeds."""
    from scipy.ndimage import gaussian_filter, grey_dilation, grey_erosion, grey_opening, map_coordinates
    H, W = a.shape
    if w.get("warp"):           # a hand's line: the outline pushed a few pixels by a slow field, so no bar is ruler-straight
        s = w.get("warp_px", 90); yy, xx = np.mgrid[0:H, 0:W].astype(float)
        dy = (_noise((H, W), seed + "wy", s) - 0.5) * 2 * w["warp"]; dx = (_noise((H, W), seed + "wx", s) - 0.5) * 2 * w["warp"]
        a = map_coordinates(a, [yy + dy, xx + dx], order=1)
    if w.get("swell"):          # strokes wider and narrower along their length
        n = _noise((H, W), seed + "swell", w.get("swell_px", 60)); r = int(w["swell"])
        a = np.where(n > 0.6, grey_dilation(a, size=(r, r)), np.where(n < 0.4, grey_erosion(a, size=(r, r)), a))
    out = a.copy()
    if w.get("fine"):
        r = int(w.get("fine_px", 14)); thin = np.clip(a - grey_opening(a, size=(r, r)), 0, 1)
        gone = np.clip((_noise((H, W), seed + "fine", 10) - (1 - w["fine"])) * 6, 0, 1)
        out = out - thin * (0.25 + 0.75 * gone)
    if w.get("edge"):
        thread = lum - gaussian_filter(lum, 1.5); thread /= max(np.percentile(np.abs(thread), 95), 1)
        soft = gaussian_filter((a > 0.25 * a.max()).astype(float), 2.0)   # the outline, softened by two threads' width
        rag = 0.5 + w["edge"] * (0.25 * thread + 0.3 * (_noise((H, W), seed + "edge", 3) - 0.5))
        out = out * np.clip((soft - rag) * 4 + 0.5, 0, 1)
    if w.get("patches"):        # large soft blotches both ways: some clearly thinner, a few where the dye sits nearly full
        n = _noise((H, W), seed + "patch", w.get("patch_px", 70))
        out = out * np.clip(1 + w["patches"] * (0.45 - n) * 2.2, 0.15, 1.12)
        if w.get("lost"):
            out = out * (1 - 0.85 * np.clip((n - (1 - w["lost"])) / max(w["lost"], 1e-3) * 1.5, 0, 1))
    if w.get("breaks"):         # small gaps where a line crosses a thick thread
        thread = gaussian_filter(lum, 1) - gaussian_filter(lum, 6); thread /= max(np.percentile(thread, 99), 1)
        gap = (thread > 1 - w["breaks"]) & (_noise((H, W), seed + "brk", 8) > 0.55)
        out = out * (1 - 0.8 * gaussian_filter(gap.astype(float), 1.5).clip(0, 1) * 2).clip(0.2, 1)
    if w.get("bleed"):
        heavy = gaussian_filter((a > 0.5).astype(float), 6)
        halo = gaussian_filter(np.clip(out, 0, 1), 9) * (heavy > 0.5)
        out = np.maximum(out, w["bleed"] * halo * (0.6 + 0.4 * _noise((H, W), seed + "bleed", 20)))
    if w.get("creases"):        # a hide: the burnt or painted mark cracked along the leather's own dark creases
        crease = gaussian_filter(lum, 3) - gaussian_filter(lum, 0.8); crease /= max(np.percentile(crease, 98), 1)
        out = out * np.clip(1 - w["creases"] * np.clip(crease, 0, 1) * 1.6, 0.05, 1)
    if w.get("rows"):           # a reed mat: the dye taken more by some reeds than others, reed by reed (`row_px` one reed)
        rp = max(2, int(w.get("row_px", 4))); r = np.random.default_rng(int(hashlib.sha1((seed + "rows").encode()).hexdigest()[:8], 16))
        per = np.repeat(r.random(H // rp + 2), rp)[:H][:, None]
        out = out * np.clip(1 - w["rows"] * (per - 0.35) * 1.4, 0.15, 1.15)
    if w.get("stitch"):         # a reed mat: broken where the binding stitches cross the reeds (bright columns of the mat)
        col = gaussian_filter(lum.mean(0), 2); col = (col - np.median(col)) / max(np.percentile(np.abs(col - np.median(col)), 95), 1)
        out = out * np.clip(1 - w["stitch"] * np.clip(col, 0, 1.5), 0.05, 1)[None, :]
    return np.clip(out * (1 - w.get("faint", 0)), 0, 1)


FIT = {"width": 0.65, "height": 0.40, "top": 0.15}   # Skyrim's Imperial banner: emblem 59% of the cloth's width, centred, from 15% down


def cloth(model: str, tex: Image.Image, texture_key: str = None) -> np.ndarray:
    """The cloth a banner model really shows on its texture: its triangles drawn in UV space, less what its alpha test
    cuts away (the ragged foot, the torn edges and the holes)."""
    from PIL import ImageDraw
    from tools.places.assets.nifglb import dump
    if Path(model).is_file():
        from tools.newart.held import reader
        key, read = reader(model)
    else:
        from tools.places.assets.resolve import default, norm
        key, read = norm(model, "meshes"), default().read
    W, H = tex.size; m = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(m)
    for s in dump(read(key))["shapes"]:
        if s.get("UV") is None or s.get("I") is None: continue
        if texture_key and not any(texture_key.lower().endswith(t.lower().replace("\\", "/").removeprefix("textures/")) for t in (s.get("tex") or [])[:1] if t): continue
        uv = np.asarray(s["UV"], float) * [W, H]
        for tri in np.asarray(s["I"]).reshape(-1, 3): dr.polygon([tuple(uv[i]) for i in tri], fill=255)
    c = np.asarray(m) > 0
    if "A" in tex.getbands(): c &= np.asarray(tex.getchannel("A")) >= 128
    return c


def fit_box(c: np.ndarray, stencil: Image.Image, fit: dict | None = None) -> list:
    """The emblem's square box (fractions) on the cloth mask c: centred on the cloth's centre line, its full width no
    more than FIT["width"] of the narrowest clear width over the emblem's rows, its height no more than FIT["height"] of
    the cloth's height, its top FIT["top"] of the way down: so the field frames it on both sides, as on Skyrim's banners."""
    F = {**FIT, **(fit or {})}   # a cloth whose own mark was larger (a mod's banner) takes that mark's measure
    H, W = c.shape; ys = np.nonzero(c.any(1))[0]; top, bot = ys.min(), ys.max(); ch = bot - top
    a = np.asarray(stencil, float) > 127; yy, xx = np.nonzero(a); aspect = (np.ptp(xx) + 1) / (np.ptp(yy) + 1)
    rows = range(int(top + F["top"] * ch), int(top + (F["top"] + F["height"]) * ch))
    left = np.array([np.argmax(c[r]) for r in rows]); right = np.array([W - 1 - np.argmax(c[r][::-1]) for r in rows])
    cx = float(np.median((left + right) / 2)); clear = float(np.min(np.minimum(cx - left, right - cx))) * 2
    ew = min(F["width"] * clear, F["height"] * ch * aspect); eh = ew / aspect; side = max(ew, eh)
    cy = top + F["top"] * ch + eh / 2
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


def clear_mark(tex: Image.Image, cmask: np.ndarray, box, k: float = 1.0) -> Image.Image:
    """A held banner's own mark taken out before ours goes on: inside `box` (fractions of the cloth's bounding box),
    each cloth pixel whose smoothed lightness stands more than k times the cloth's spread from the field's (the mark,
    grown by three pixels) is painted over with the field: the field's own colour there, smoothed from the unmarked
    cloth around it, and a grain drawn from the unmarked weave, so no outline of the old mark is left; the cut edge
    (alpha) is kept."""
    from scipy.ndimage import binary_dilation, gaussian_filter
    t = np.asarray(tex.convert("RGB"), float); lum = t.mean(-1)
    ys, xs = np.nonzero(cmask); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    bx = (int(x0 + box[0] * (x1 - x0)), int(y0 + box[1] * (y1 - y0)), int(x0 + box[2] * (x1 - x0)), int(y0 + box[3] * (y1 - y0)))
    inside = np.zeros_like(cmask); inside[bx[1]:bx[3], bx[0]:bx[2]] = True; inside &= cmask
    med = np.median(lum[inside]); mad = np.median(np.abs(lum[inside] - med)) + 1e-6
    mark = binary_dilation(inside & (np.abs(gaussian_filter(lum, 1.5) - med) > k * 1.4826 * mad), iterations=3) & inside
    field = cmask & ~mark
    w = gaussian_filter(field.astype(float), 12) + 1e-6
    smooth = np.stack([gaussian_filter(t[..., c] * field, 12) / w for c in range(3)], -1)     # the field's colour, mark left out
    grain = (lum - gaussian_filter(lum, 3))[field & inside]
    rng = np.random.default_rng(int(mark.sum()))
    t[mark] = np.clip(smooth[mark] + rng.choice(grain, int(mark.sum()))[:, None], 0, 255)
    im = Image.fromarray(t.round().astype(np.uint8))
    if "A" in tex.getbands(): im.putalpha(tex.getchannel("A"))
    return im


def held_trim(tex: Image.Image, cmask: np.ndarray, box, k: float = 1.0) -> np.ndarray:
    """A held banner's own embroidered trim: the cloth's light pattern outside `box` (the mark's area, fractions of the
    cloth's bounding box), as a soft mask."""
    from scipy.ndimage import gaussian_filter
    lum = np.asarray(tex.convert("RGB"), float).mean(-1)
    ys, xs = np.nonzero(cmask); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    out = cmask.copy(); out[int(y0 + box[1] * (y1 - y0)):int(y0 + box[3] * (y1 - y0)), int(x0 + box[0] * (x1 - x0)):int(x0 + box[2] * (x1 - x0))] = False
    med = np.median(lum[cmask]); mad = np.median(np.abs(lum[cmask] - med)) + 1e-6
    return np.clip((gaussian_filter(lum, 0.8) - med) / (k * 1.4826 * mad) - 1.5, 0, 1) * out


def zigzag_trim(cmask: np.ndarray, inset: float = 0.05, width: float = 0.07, period: float = 0.09, stroke: float = 0.014,
                top: float = 0.04, foot: float = 0.88) -> np.ndarray:
    """An embroidered border for a plain cloth, in the manner of the Xanmeer banners' trim: down each long side, a band
    of a zigzag between two straight lines, set in from the cloth's (smoothed) edge, from near its top to above its
    ragged foot. Fractions are of the cloth's median width, except top and foot (of its height)."""
    from scipy.ndimage import median_filter
    H, W = cmask.shape; rows = np.nonzero(cmask.any(1))[0]; r0, r1 = rows.min(), rows.max(); ch = r1 - r0
    L = np.array([np.argmax(cmask[r]) if cmask[r].any() else 0 for r in range(H)], float)
    R = np.array([W - 1 - np.argmax(cmask[r][::-1]) if cmask[r].any() else 0 for r in range(H)], float)
    band = slice(int(r0 + top * ch), int(r0 + foot * ch))
    L[band] = median_filter(L[band], 61); R[band] = median_filter(R[band], 61)
    cw = float(np.median((R - L)[band])); ins, w, p, t = inset * cw, width * cw, period * cw, stroke * cw
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    m = np.zeros((H, W))
    for edge, sgn in ((L, 1), (R, -1)):
        d = (xx - edge[:, None]) * sgn                           # distance in from that side
        ph = ((yy - r0) / p) % 1; tri = 1 - np.abs(ph * 2 - 1)   # 0..1..0 down the band
        zig = ins + t + (w - 2 * t) * tri
        for line in (ins, ins + w):                              # the two straight lines and the zigzag between
            m = np.maximum(m, np.clip(1 - np.abs(d - line) / (0.45 * t), 0, 1))
        m = np.maximum(m, np.clip(1 - np.abs(d - zig) / (0.6 * t), 0, 1))
    m[:band.start] = 0; m[band.stop:] = 0
    return m * cmask


def gild(im: Image.Image, trim: np.ndarray, colour, seed: str, ratio: float = 2.6, breakup: float = 0.5, tinted: float = 0) -> Image.Image:
    """Gold thread worked into the cloth along `trim`: the thread's colour times the weave's own light and dark, its
    brightness `ratio` times the field's, skipping the weave's raised threads and worn thinner in patches, so it
    reads as stitching and not as a printed line."""
    from scipy.ndimage import gaussian_filter
    alpha = im.getchannel("A") if "A" in im.getbands() else None
    t = np.asarray(im.convert("RGB"), float); lum = t.mean(-1); H, W = lum.shape
    field = np.median(lum[(trim < 0.05) & (lum > 0)]) if (trim < 0.05).any() else np.median(lum)
    col = np.array(colour, float); col = np.clip(col * (ratio * field / max(col.mean(), 1)), 0, 255)
    weave = lum / max(field, 1)
    hi = lum - gaussian_filter(lum, 2)
    a = trim * (0.9 - 0.3 * _noise((H, W), seed + "gild", 30) ** 2)
    a *= np.clip(1 - breakup * hi / max(np.percentile(np.abs(hi), 95), 1), 0, 1)
    stitch = 0.85 + 0.3 * _noise((H, W), seed + "stitch", 2, stretch=(1, 3))     # the thread's own run of stitches
    new = np.clip(col * (weave ** 0.8 * stitch)[..., None], 0, 255)
    if tinted:                  # a held trim re-threaded: its own light and wear kept, only its colour turned to the thread's
        new = np.clip(lum[..., None] * (np.array(colour, float) / max(np.mean(colour), 1)) * tinted, 0, 255)
        a = trim
    out = t * (1 - a[..., None]) + new * a[..., None]
    o = Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8))
    if alpha is not None: o.putalpha(alpha)
    return o


def rehue(tex: Image.Image, cmask: np.ndarray, colour) -> Image.Image:
    """A held cloth dyed another colour as the same cloth: each pixel keeps its own lightness, weave and wear, and its
    colour moves to `colour`'s hue as far as the pixel was coloured (the field fully, a pale trim or print hardly)."""
    t = np.asarray(tex.convert("RGB"), float); lum = t.mean(-1, keepdims=True)
    sat = (t.max(-1) - t.min(-1)) / np.maximum(t.max(-1), 1)
    fs = max(float(np.median(sat[cmask])), 1e-3)
    c = np.array(colour, float); cn = c / max(c.mean(), 1)
    k = np.clip(sat / fs, 0, 1)[..., None]
    out = np.clip(t * (1 - k) + lum * cn * k, 0, 255)
    im = Image.fromarray(out.round().astype(np.uint8))
    if "A" in tex.getbands(): im.putalpha(tex.getchannel("A"))
    return im


def held_texture(path: str) -> Image.Image:
    """A texture by file path, or by data path from the load order (the owner's archives and the enabled mods)."""
    from tools.places.assets.dds import decode
    src = Path(path)
    if src.is_file():
        raw = src.read_bytes()
    else:
        from tools.places.assets.resolve import default, norm
        raw = default().read(norm(path, "textures"))
        if raw is None: raise SystemExit(f"no texture {path} in the load order")
    if src.suffix.lower() != ".dds": return Image.open(io.BytesIO(raw))
    tex = decode(raw); return tex if isinstance(tex, Image.Image) else Image.fromarray(tex)


def painted(p: dict) -> tuple:
    """One piece painted: (the texture, its numbers). `p["stencil"]` is a file path; `p["box"]` is set when fitted."""
    tex = held_texture(p["texture"])
    if p.get("enlarge"):        # a fine weave the upscaler smooths away (it fails upscale.py's check): enlarged here, the mark painted at the new size
        tex = tex.resize((tex.size[0] * p["enlarge"], tex.size[1] * p["enlarge"]), Image.LANCZOS)
    trim = None
    if p.get("trim"):           # gold thread: the held banner's own trim ({"held": true}), or a zigzag border worked anew
        cm = cloth(p["model"], tex, p["texture_key"])
        trim = held_trim(tex, cm, p["clear"]["box"]) if p["trim"].get("held") else zigzag_trim(cm, **p["trim"].get("zigzag", {}))
    if p.get("clear"):          # a held banner that carries a mark of its own: that mark taken out first ({"box", "k"})
        tex = clear_mark(tex, cloth(p["model"], tex, p["texture_key"]), p["clear"]["box"], p["clear"].get("k", 1.0))
    if p.get("rehue"):          # the held cloth dyed another colour, its own lightness, weave and pale trim kept
        tex = rehue(tex, cloth(p["model"], tex, p["texture_key"]), p["rehue"])
    if p.get("recolour"):       # the cloth takes another held cloth's colour and tone range: {"texture", "model", "texture_key"} of that cloth
        rc = p["recolour"]; rt = held_texture(rc["texture"])
        if p.get("enlarge"): rt = rt.resize((rt.size[0] * p["enlarge"], rt.size[1] * p["enlarge"]), Image.LANCZOS)
        tex = recolour(tex, cloth(p["model"], tex, p["texture_key"]), rt, cloth(rc["model"], rt, rc["texture_key"]))
    mk = mask(Path(p["stencil"]), size=2048)
    if p.get("flat"):            # a brand or a reed dye carries a plain silhouette: the stencil's inner lines and highlights filled
        from scipy.ndimage import binary_fill_holes, binary_closing
        m0 = np.asarray(mk) > 127; r = p.get("flat_px", 20)
        b = binary_fill_holes(binary_closing(np.pad(m0, r), iterations=r))[r:-r, r:-r]   # one flat shape per part: lines closed, insides filled
        mk = Image.fromarray((b * 255).astype(np.uint8))
    if p.get("fit") == "cloth":                  # placed and sized on the cloth the model shows, not the texture's rectangle
        p["box"] = fit_box(cloth(p["model"], tex, p["texture_key"]), mk, p.get("fit_size"))
    im, num = lay(tex, mk, p["box"], p["how"], p["colour"], p["id"], p.get("breakup", 0), p.get("depth", 0.55), p.get("mute", 0), p.get("thicken", 0),
                  p.get("field_sat", 0), p.get("ratio", 0), p.get("tint", 0), p.get("fade", 0), p.get("lift", False), p.get("wear"))
    if trim is not None:
        im = gild(im, trim, p["trim"]["colour"], p["id"], p["trim"].get("ratio", 2.6), p["trim"].get("breakup", 0.5), p["trim"].get("tinted", 0))
    return im, num


def paint(spec: dict, outdir: Path) -> dict:
    from tools.newart.held import held
    outdir.mkdir(parents=True, exist_ok=True); res = {}
    for p in spec["pieces"]:
        im, num = painted(p)
        im.save(outdir / f"{p['id']}.png")
        up = outdir / f"{p['id']}.up.png"          # the upscaler's copy, once made and checked (upscale step), drawn in its place
        use = up if p.get("upscaled") and up.exists() else outdir / f"{p['id']}.png"
        g = held(p["model"], str(outdir / f"{p['id']}.glb"), 2048, override={p["texture_key"]: use, **p.get("overrides", {})})   # overrides: other textures of the model drawn from files (a retextured cloth's normal map)
        res[p["id"]] = {**num, **g, "texture_px": list(Image.open(use).size), "held_texture": p["texture_key"], "texture": use.name}
    (outdir / "measures.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    if sys.argv[1] == "mask":
        mask(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "paint":
        print(json.dumps(paint(json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])), indent=1))
