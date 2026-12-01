"""Paint a full-colour picture onto a held colour texture the way Skyrim paints its signs and dyes its banners
(docs/research/new-art/signs-how-skyrim-does-it.md, sections 2, 3 and 6): several close tones kept from the picture,
graded down to the game's saturation, sunk into the board's grain or the cloth's weave, worn thinner at the edges and in
patches, the ground under it stained; an old mark of the held texture can be lifted out first.

usage: picture.py SPEC.json OUTDIR      writes OUTDIR/<id>.png, OUTDIR/<id>.glb (held model with it, scaled) and
                                         OUTDIR/<id>.json (the measures of section 6)

A spec: {"id", "model" (data path or a mod file), "texture" (the held colour texture file), "texture_key" (its data
path, as the model names it), "picture" (a picture on a plain white ground), "box" (x0, y0, x1, y1 of the texture,
fractions; the picture is fitted inside it), "fill" (share of the box the picture spans, default 0.8), "round" (true:
the box is a disc, wear and stain follow its rim), "lift" (true: dark marks of the held texture inside the box are
lifted out first), "sat_max" (default 0.45), "contrast" (picture's brightness kept, 0..1, default 0.85),
"tone" (the paint's mean brightness against the ground's, default 0.85), "sink" (how far the grain or weave shows through the paint, 0..1, default 0.5), "wear" (0..1, default 0.35),
"brush" (true: the picture's icon-art outline and highlights redone by hand, brush()),
"stain" (0..1, darkening of the ground towards the rim, default 0.25), "scale" (the model scaled for the render, as a
placed reference would be), "seed"}. Nothing it writes is committed."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter, percentile_filter, binary_dilation
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def noise(shape, seed, scale):
    r = np.random.default_rng(int(hashlib.sha1(seed.encode()).hexdigest()[:8], 16)); out = np.zeros(shape)
    for o in range(4):
        f = scale * 2 ** o; g = r.random((max(2, int(shape[0] / f)), max(2, int(shape[1] / f))))
        out += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(shape[::-1], Image.BICUBIC), float) / 255 / 2 ** o
    out -= out.min(); return out / max(out.max(), 1e-6)


def cut(picture: Image.Image):
    """The picture's own colours and an alpha from its distance to the white ground (soft at anti-aliased edges)."""
    a = np.asarray(picture.convert("RGB"), float)
    d = (255 - a.min(-1)); alpha = np.clip((d - 18) / 40, 0, 1)
    ys, xs = np.nonzero(alpha > 0.5); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return a[y0:y1, x0:x1], alpha[y0:y1, x0:x1]


def smooth(a, size, pct=50):
    """A wide median (or another percentile), taken on a quarter-size copy and brought back up (fast at texture size)."""
    k = 4; sm = a[::k, ::k]; fs = (max(3, size // k),) * 2 + ((1,) if a.ndim == 3 else ())
    m = median_filter(sm, size=fs) if pct == 50 else percentile_filter(sm, pct, size=fs)
    return np.stack([np.asarray(Image.fromarray(m[..., c].astype(np.float32)).resize(a.shape[1::-1], Image.BILINEAR)) for c in range(a.shape[2])], -1) if a.ndim == 3 \
        else np.asarray(Image.fromarray(m.astype(np.float32)).resize(a.shape[1::-1], Image.BILINEAR))


def brush(rgb, a, seed):
    """A generated picture's icon-art finish taken out before painting: the even outline given a brush's uneven weight
    (thicker and thinner along its length, by a fixed noise) and the light highlight bars inside a shape flattened into
    the shape's own tone, so the picture reads as a sign-painter's, not a drawing program's."""
    from scipy.ndimage import binary_erosion, median_filter as mf
    lum = rgb @ [0.299, 0.587, 0.114]; H, W = lum.shape; n = noise((H, W), seed + "brush", max(8, W // 12))
    ink = (lum < 70) & (a > 0.5); r = max(1, W // 220)
    heavy = binary_dilation(ink, iterations=r) & (n > 0.62)                 # the brush pressed: the line thicker
    thin = (n < 0.3) & ~binary_erosion(ink, iterations=r)                     # the brush lifted: the line's edge gone
    out = (ink & ~thin) | heavy
    dark = np.median(rgb[ink], 0) if ink.any() else np.array([50, 35, 25.0])
    base = np.stack([mf(rgb[..., c], size=max(5, W // 40)) for c in range(3)], -1)    # each shape's own tone round a point
    hi = (lum - base @ [0.299, 0.587, 0.114] > 22) & ~ink & (a > 0.5)
    rgb = rgb.copy(); rgb[hi] = base[hi]
    rgb[ink & ~out] = base[ink & ~out]; rgb[out] = dark
    return rgb, np.maximum(a, out.astype(float))


def sat_of(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1); return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)


def lift(t, box, rnd: bool, twin: int = None):
    """The held texture's own painted mark lifted out of the field in box (pixels x0, y0, x1, y1), filled from the
    piece's own ground: on a disc the same ring turned about its centre (the weave runs round it, so a turned copy
    matches, the first unmarked source winning); on a cloth the pale dyed emblem found by colour and filled from the
    cloth's twin half (twin: its offset in pixels, where one texture holds two banners on one fold base), then from
    the same column higher or lower."""
    H, W = t.shape[:2]; x0, y0, x1, y1 = box; lum = t @ [0.299, 0.587, 0.114]
    yy, xx = np.mgrid[0:H, 0:W]; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    rr = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) if rnd else np.maximum(abs(xx - cx) / rx, abs(yy - cy) / ry)
    inside = rr < 1
    bg = smooth(lum, max(31, W // 10))
    if not rnd:                                             # a cloth: its dyed emblem is paler and greyer than the cloth round it
        # the whole area rebuilt from the unmarked band of the same cloth above it: the folds hang straight down, so the
        # band is repeated downward (mirrored at each repeat, so no seam), keeping each column's folds and the weave
        sb = sat_of(smooth(t, max(31, W // 10)))
        pale = (lum - bg > 3) & (sat_of(t) < sb * 0.85)
        mark = binary_dilation(inside & pale, iterations=max(4, W // 150))
        fill = t.copy(); todo = mark.copy()
        if twin is not None:                                # the same cloth's other half (two banners share one texture, one fold base)
            sx = np.clip(xx + twin, 0, W - 1)
            ok = todo & ~binary_dilation(pale, iterations=max(4, W // 150))[yy, sx]
            fill[ok] = t[yy[ok], sx[ok]]; todo &= ~ok
        for d in (-0.5, 0.5, -0.8, 0.8):                    # what is left: the same column higher or lower on the cloth
            if not todo.any(): break
            sy = np.clip(yy + int(d * (y1 - y0)), 0, H - 1); ok = todo & ~mark[sy, xx]
            fill[ok] = t[sy[ok], xx[ok]]; todo &= ~ok
        m = gaussian_filter(mark.astype(float), 3)[..., None]
        return t * (1 - m) + fill * m
    mark = inside & (rr < 0.82) & ((bg - lum > 12) | (sat_of(t) - sat_of(smooth(t, max(31, W // 10))) > 0.18))
    mark = binary_dilation(mark, iterations=max(4, W // 150))
    fill = t.copy(); todo = mark.copy()
    for d in [70, 140, 210, 280, 35, 105, 175, 245, 315]:
        if not todo.any(): break
        th = np.radians(d); sx = cx + (xx - cx) * np.cos(th) - (yy - cy) * np.sin(th) * rx / ry
        sy = cy + (xx - cx) * np.sin(th) * ry / rx + (yy - cy) * np.cos(th)
        sx = np.clip(sx.round().astype(int), 0, W - 1); sy = np.clip(sy.round().astype(int), 0, H - 1)
        ok = todo & ~mark[sy, sx]
        fill[ok] = t[sy[ok], sx[ok]]; todo &= ~ok
    for f in (0.3, 0.45, 0.6):                              # near the centre every turned copy is marked too: taken from further out on the same line
        if not todo.any(): break
        r = np.maximum(np.hypot((xx - cx) / rx, (yy - cy) / ry), 1e-3); k = (r + f) / r
        sx = np.clip((cx + (xx - cx) * k).round().astype(int), 0, W - 1); sy = np.clip((cy + (yy - cy) * k).round().astype(int), 0, H - 1)
        ok = todo & ~mark[sy, sx] & (r + f < 0.8)
        fill[ok] = t[sy[ok], sx[ok]]; todo &= ~ok
    m = gaussian_filter(mark.astype(float), 1.5)[..., None]
    return t * (1 - m) + fill * m


def grade(rgb, sat_max, contrast, base_lum, tone=0.85):
    """Saturation brought under sat_max shape by shape (keeps the ratios between tones), brightness pulled toward the
    ground's so the paint is a few tones off the wood, not a sticker on it."""
    lum = rgb @ [0.299, 0.587, 0.114]
    s = sat_of(rgb); k = min(1.0, sat_max / max(np.percentile(s[s > 0.05], 95) if (s > 0.05).any() else 1, 1e-3))
    g = lum[..., None] + (rgb - lum[..., None]) * k
    l2 = base_lum * tone + (lum - lum.mean()) * contrast
    return np.clip(g * (l2 / np.maximum(lum, 1))[..., None], 0, 255)


def paint(spec: dict, outdir: Path) -> dict:
    from tools.places.assets.dds import decode
    outdir.mkdir(parents=True, exist_ok=True); seed = spec.get("seed", spec["id"])
    src = Path(spec["texture"]); tex = decode(src.read_bytes()) if src.suffix.lower() == ".dds" else Image.open(src)
    alpha_ch = tex.getchannel("A") if "A" in tex.getbands() else None
    if spec.get("px") and tex.size[0] < spec["px"]:
        f = spec["px"] / tex.size[0]; tex = tex.resize((spec["px"], int(tex.size[1] * f)), Image.LANCZOS)
        alpha_ch = alpha_ch.resize(tex.size, Image.LANCZOS) if alpha_ch else None
    t = np.asarray(tex.convert("RGB"), float); H, W = t.shape[:2]
    x0, y0, x1, y1 = (int(spec["box"][0] * W), int(spec["box"][1] * H), int(spec["box"][2] * W), int(spec["box"][3] * H))
    lum = t @ [0.299, 0.587, 0.114]
    yy, xx = np.mgrid[0:H, 0:W]; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    rr = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) if spec.get("round") else np.maximum(abs(xx - cx) / rx, abs(yy - cy) / ry)
    inside = rr < 1
    if spec.get("lift"):
        t = lift(t, (x0, y0, x1, y1), bool(spec.get("round"))); lum = t @ [0.299, 0.587, 0.114]
    weave = lum / max(np.median(lum[inside]), 1)                 # the grain's or weave's light and dark, about 1
    st = spec.get("stain", 0.25)
    if st:                                                   # the ground stained darker towards the rim, unevenly
        s = st * np.clip((rr - 0.45) / 0.55, 0, 1) ** 1.5 * (0.6 + 0.8 * noise((H, W), seed + "s", 24))
        t = t * (1 - np.where(inside, s, 0)[..., None])
    rgb, a = cut(Image.open(spec["picture"]))
    if spec.get("brush"): rgb, a = brush(rgb, a, seed)
    fill_ = spec.get("fill", 0.8); bw, bh = (x1 - x0) * fill_, (y1 - y0) * fill_
    f = min(bw / rgb.shape[1], bh / rgb.shape[0]); pw, ph = max(1, int(rgb.shape[1] * f)), max(1, int(rgb.shape[0] * f))
    rgb = np.asarray(Image.fromarray(rgb.astype(np.uint8)).resize((pw, ph), Image.LANCZOS), float)
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((pw, ph), Image.LANCZOS), float) / 255
    ox, oy = int(cx - pw / 2), int(cy - ph / 2)
    P = np.zeros_like(t); A = np.zeros((H, W)); P[oy:oy + ph, ox:ox + pw] = rgb; A[oy:oy + ph, ox:ox + pw] = a
    base = float(np.median((t @ [0.299, 0.587, 0.114])[inside]))
    sel = A > 0.5
    P[sel] = grade(P[sel], spec.get("sat_max", 0.45), spec.get("contrast", 0.85), base, spec.get("tone", 0.85))
    sink = spec.get("sink", 0.5)
    P = P * (weave[..., None] ** sink)                        # the grain or weave shows through the paint
    w = spec.get("wear", 0.35)
    if w:
        patch = noise((H, W), seed + "w", 30) ** 2; fine = noise((H, W), seed + "f", 3)
        edge = np.clip((rr - 0.6) / 0.4, 0, 1)
        hi = lum - gaussian_filter(lum, 2); raised = np.clip(hi / max(np.percentile(np.abs(hi), 95), 1), 0, 1)
        A = A * np.clip(1 - w * (0.9 * patch + 0.8 * edge + 0.5 * raised + 0.4 * (fine > 0.78)), 0, 1)
    out = t * (1 - A[..., None]) + P * A[..., None]
    im = Image.fromarray(out.round().clip(0, 255).astype(np.uint8))
    if alpha_ch: im.putalpha(alpha_ch)
    im.save(outdir / f"{spec['id']}.png")
    from tools.newart.held import held
    g = held(spec["model"], str(outdir / f"{spec['id']}.glb"), 2048, override={spec["texture_key"]: outdir / f"{spec['id']}.png"}) if spec.get("model") else {}
    if spec.get("model") and spec.get("scale", 1) != 1:
        import trimesh
        sc = trimesh.load(outdir / f"{spec['id']}.glb"); sc.apply_scale(spec["scale"]); sc.export(outdir / f"{spec['id']}.glb")
    # the measures of section 6, on the painted pixels
    o = out[A > 0.5]; s = sat_of(o); ol = o @ [0.299, 0.587, 0.114]
    q = (np.clip(o / 255, 0, 0.999) * 6).astype(int); keys = q[:, 0] * 36 + q[:, 1] * 6 + q[:, 2]
    cnt = np.bincount(keys, minlength=216) / max(len(keys), 1)
    m = {"sat_p95": round(float(np.percentile(s, 95)), 3), "lum_std": round(float(ol.std()), 3),
         "lum_p5_p95": [round(float(np.percentile(ol, 5)) / 255, 2), round(float(np.percentile(ol, 95)) / 255, 2)],
         "tones_over_5pct": int((cnt > 0.05).sum()), "painted_share_of_box": round(float((A[y0:y1, x0:x1] > 0.5).mean()), 3), **g}
    (outdir / f"{spec['id']}.json").write_text(json.dumps(m, indent=1)); return m


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    for s in spec if isinstance(spec, list) else [spec]:
        print(s["id"], json.dumps(paint(s, Path(sys.argv[2]))))
