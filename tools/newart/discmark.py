"""A trade mark painted on the woven Argonian disc (Mud Mother Grove's WallHanging01), finished by hand in the held
spiral's own paint. Fal's Nano Banana Edit repaints the held disc with the new mark (approach A); this tool lifts that
mark off Fal's picture onto the held disc's own texture (weave and rim stay the held ones) and finishes it as the
spiral's painter would have left it, measured against the spiral itself:

- the ground: where the spiral was, the disc's own unpainted weave at the same radius, turned about its centre;
- one continuous stroke, never broken: its path wandering a few pixels at low frequency (`wobble`, px), its width
  swelling and narrowing smoothly along the run (`width`: 1 -/+ this share of the half-width), drawn with the spiral's
  own edge profile (its darkness against distance from the stroke's edge, measured);
- the pigment's density and tone varying broadly along the stroke: near-black pools where it is broad, at its starts and
  turns (`pool`), thinner and browner stretches where it narrows (`dry`, `tone`), worn a little off the high threads
  (`wear`);
- its darkness `fade` of the spiral's (90th percentile);
- an accent dab of Fal's (the ochre in the sap seller's drop) kept at `accent` of its strength;
- a mark Fal drew thinner than the spiral thickened by `thicken` pixels each side.

usage: discmark.py SPEC.json OUTDIR   writes OUTDIR/<id>.png (the whole texture), <id>-cmp.png (held spiral and the
                                      mark side by side at texture scale and doubled), <id>.json (measures beside the
                                      spiral's), and with "model" given <id>.glb (the held model wearing it)
A spec (or a list of them): {"id", "candidate" (Fal's picture of the box), "ground" (the bare disc texture), "held" (the
texture with its spiral), "box" (x0, y0, x1, y1 fractions of the texture the candidate covers), "disc" (cx, cy, r of the
painted field in box fractions), "size" (texture px, default 1024), "model", "texture_key", "seed", and the finish's
parameters above (defaults in FINISH), "accent_hue" ("cool": the accent is a blue-green dab, not a warm one)}. Nothing it writes is committed (out/newart/ only)."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import (gaussian_filter, median_filter, distance_transform_edt, maximum_filter, binary_opening, label, map_coordinates)

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
FINISH = {"fade": 0.95, "wobble": 3.0, "width": 0.5, "pool": 0.5, "dry": 0.5, "wear": 0.12, "tone": 0.4, "accent": 0.55, "thicken": 0.0}


def noise(shape, seed, scale):
    r = np.random.default_rng(int(hashlib.sha1(seed.encode()).hexdigest()[:8], 16)); out = np.zeros(shape)
    for o in range(3):
        f = scale / 2 ** o; g = r.random((max(2, int(shape[0] / f)), max(2, int(shape[1] / f))))
        out += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(shape[::-1], Image.BICUBIC), float) / 255 / 2 ** o
    out -= out.min(); return out / max(out.max(), 1e-6)


def lum(a): return a @ [0.299, 0.587, 0.114]


def local_ground(L, size=41):
    k = 4; m = median_filter(L[::k, ::k], size=max(3, size // k))
    return np.asarray(Image.fromarray(m.astype(np.float32)).resize(L.shape[::-1], Image.BILINEAR))


def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def widths(dark, thr=0.5):
    """The stroke's width along its ridge (twice the distance to its edge at ridge points): mean and spread."""
    m = binary_opening(dark > thr, iterations=1); dt = distance_transform_edt(m)
    ridge = (dt >= maximum_filter(dt, 3)) & (dt > 1.5); w = 2 * dt[ridge]
    return (float(w.mean()), float(w.std() / w.mean())) if w.size else (0.0, 0.0)


def signed(m): return distance_transform_edt(m) - distance_transform_edt(~m)


def finish(spec: dict, outdir: Path) -> dict:
    p = {**FINISH, **{k: v for k, v in spec.items() if k in FINISH}}; seed = spec.get("seed", spec["id"]); N = spec.get("size", 1024)
    ground = np.asarray(Image.open(spec["ground"]).convert("RGB").resize((N, N), Image.LANCZOS), float)
    heldt = np.asarray(Image.open(spec["held"]).convert("RGB").resize((N, N), Image.LANCZOS), float)
    x0, y0, x1, y1 = [int(round(v * N)) for v in spec["box"]]; bw, bh = x1 - x0, y1 - y0
    cand = np.asarray(Image.open(spec["candidate"]).convert("RGB").resize((bw, bh), Image.LANCZOS), float)
    yy, xx = np.mgrid[0:bh, 0:bw].astype(float); cx, cy, r = spec.get("disc", [0.5, 0.5, 0.36])
    field = ss(r * bw - np.hypot(xx - cx * bw, yy - cy * bh), 0, 12)      # the painted field, clear of the rim

    # the spiral: its darkness against the bare disc
    G0 = ground[y0:y1, x0:x1]; Hd = heldt[y0:y1, x0:x1]
    ds = np.clip(1 - gaussian_filter(lum(Hd), 1.5) / (gaussian_filter(lum(G0), 1.5) + 1), 0, 1) * field

    # the ground: the held texture; where the spiral was, the bare disc ("ground": the three held hangings share one
    # weave thread for thread, so each pixel is taken from the one least painted there), and the few pixels painted on all
    # three (red or dark residue) grown in from the clean weave round them
    spiral = binary_opening(ds > 0.2, iterations=2); lab, n = label(spiral); sizes = np.bincount(lab.ravel())
    spiral &= (sizes > 1500)[lab] & (lab > 0)                                         # the spiral, not dark threads
    under = gaussian_filter(maximum_filter(spiral.astype(float), 13), 3)
    Lb = lum(G0); grb = G0[..., 1] / (G0[..., 0] + 1)
    resid = ((1 - grb / np.median(grb[field > 0.5])) > 0.1) | (Lb < 0.72 * local_ground(Lb))
    resid = maximum_filter(resid & (under > 0.05), 3); bare = G0.copy(); done = ~resid
    for sg in (1.5, 3, 6, 12):
        w = gaussian_filter(done.astype(float), sg); est = np.stack([gaussian_filter(bare[..., c] * done, sg) for c in range(3)], -1) / (w[..., None] + 1e-6)
        new = (~done) & (w > 0.25); bare[new] = est[new]; done |= new
    G = Hd * (1 - under[..., None]) + bare * under[..., None]; Lg = gaussian_filter(lum(G), 1.5) + 1
    smask = ds > 0.15; s90 = float(np.percentile(ds[smask], 90)); smean = float(ds[smask].mean())
    strong = ds > np.percentile(ds[smask], 75)
    k = np.median(Hd[strong] / (G[strong] + 1), 0); k_d = 1 - k.mean()             # the pigment's factor and its darkness

    # the spiral's edge profile: darkness against signed distance from its stroke's edge
    sd_s = np.round(signed(ds > 0.5 * s90)); bins = np.arange(-8, 13)
    prof = np.array([np.median(ds[(sd_s == b_) & (field > 0.5)]) if ((sd_s == b_) & (field > 0.5)).any() else 0 for b_ in bins])
    prof = np.maximum.accumulate(np.clip(prof - np.median(ds[(ds < 0.1) & (field > 0.5)]), 0, None))   # above the weave's own
    prof = prof / max(prof.max(), 1e-6); prof[0] = 0

    # Fal's mark: its line (darkness against its own local ground) and its accent (pixels redder than the weave)
    Lc = lum(cand); dc = np.clip(1 - Lc / (local_ground(Lc, 121) + 1), 0, 1) * field
    gr = cand[..., 1] / (cand[..., 0] + 1); red = 1 - gr / np.median(gr[field > 0.5])
    acc = ss(red, 0.12, 0.22) * (cand[..., 0] > 80) * field
    if spec.get("accent_hue") == "cool":                          # a blue-green dab (bog jasper): bluer than the weave, not darker
        br = cand[..., 2] / (cand[..., 0] + 1); blue = br / np.median(br[field > 0.5]) - 1
        acc = ss(blue, 0.35, 0.7) * (Lc > 45) * field
    lab, n = label(acc > 0.3); keep = np.zeros_like(acc, bool)
    for i in range(1, n + 1):
        if (lab == i).sum() > 300: keep |= lab == i
    acc = acc * gaussian_filter(keep.astype(float), 1.2)
    ink = (gaussian_filter(ss(dc, 0.13, 0.32), 1.0) > 0.45) & ~(gaussian_filter(acc, 1) > 0.3)
    lab, n = label(ink); sizes = np.bincount(lab.ravel()); ink &= ~((sizes < 400)[lab] & (lab > 0))   # Fal's stray specks dropped
    ink = gaussian_filter(ink.astype(float), 1.6) > 0.42                               # its edge's weave hairs smoothed off

    # the path: the mark warped by a low displacement, so the line wanders and its corners go lumpy
    wob = p["wobble"]; dy = (noise(ink.shape, seed + "py", 90) - 0.5) * 2 * wob; dx = (noise(ink.shape, seed + "px", 90) - 0.5) * 2 * wob
    sdm = map_coordinates(signed(ink), [yy + dy, xx + dx], order=1, mode="nearest") + p["thicken"]   # `thicken`: px added to a mark whose Fal line is thinner than the spiral's
    acc = map_coordinates(acc, [yy + dy, xx + dx], order=1, mode="nearest")
    # the width: swelling and narrowing smoothly along the run; broader still where it pools at starts and turns
    inside = np.where(sdm > 0, sdm, 0); half = gaussian_filter(maximum_filter(inside, 15), 6)
    hmed = np.median(half[sdm > 0]) if (sdm > 0).any() else 1
    pooled = ss(gaussian_filter(maximum_filter(inside, 9), 4) / (hmed + 1e-6), 1.05, 1.5)
    nW = noise(ink.shape, seed + "w", 60); mW = 1 + p["width"] * (nW - 0.5) * 2
    sd2 = sdm + (mW - 1) * half + p["pool"] * pooled * half * 0.3
    cov = np.interp(sd2, bins, prof)                                                   # the spiral's own edge

    # density and tone, broad and smooth along the stroke: browner, lighter stretches where it narrows; near-black pools
    thin = ss(0.5 - nW, 0.0, 0.4)
    dens = 1 - p["dry"] * thin * 0.4 + p["pool"] * pooled * 0.2
    Lgf = lum(G); raised = gaussian_filter(Lgf - gaussian_filter(Lgf, 2.0), 1.0); raised = raised / (raised.std() + 1e-6)
    lift = gaussian_filter(1 - p["wear"] * ss(raised, 0.6, 2.0) * ss(noise(ink.shape, seed + "r", 30), 0.45, 0.8), 1.0)
    D = np.clip(cov * dens * lift, 0, 1.3)
    m = D > 0.15; d90 = np.percentile(D[m], 90) if m.any() else 1
    Dk = D * min(p["fade"], 1.0) * s90 / d90
    warm = np.array([1.14, 1.0, 0.80]); n4 = (thin * p["tone"])[..., None]
    fac = 1 - (Dk / max(k_d, 1e-3))[..., None] * (1 - k)[None, None] * (1 - n4 + n4 * warm)
    out = G * np.clip(fac, 0, 1.2)
    if (acc > 0.5).any():
        ac = np.median(cand[acc > 0.5], 0)
        ar = ac / (np.median(lum(cand)[field > 0.5]) + 1) * Lg[..., None]              # the dab's colour at the weave's own light
        ar = ar * 0.8 + lum(ar)[..., None] * 0.2 * 0.85                                 # earth-dull, as a clay dab is
        a = (acc * p["accent"] * np.clip(lift, 0.3, 1))[..., None]
        out = out * (1 - a) + np.minimum(ar * (0.8 + 0.4 * (G / Lg[..., None])), 255) * a
    tex = ground.copy(); tex[y0:y1, x0:x1] = out
    outdir.mkdir(parents=True, exist_ok=True); png = outdir / f"{spec['id']}.png"
    Image.fromarray(tex.clip(0, 255).astype(np.uint8)).save(png)

    # measures beside the spiral's
    dm = np.clip(1 - gaussian_filter(lum(out), 1.5) / Lg, 0, 1) * field; mm = dm > 0.15
    if not mm.any(): mm = dm >= 0
    sw, scv = widths(ds, 0.2); mw, mcv = widths(dm, 0.2)
    meas = {"spiral": {"dark_p90": round(s90, 3), "dark_mean": round(smean, 3), "width_px": round(sw, 1), "width_cv": round(scv, 2),
                       "tone_sd": round(float(lum(Hd)[smask].std()), 1)},
            "mark": {"dark_p90": round(float(np.percentile(dm[mm], 90)), 3), "dark_mean": round(float(dm[mm].mean()), 3),
                     "width_px": round(mw, 1), "width_cv": round(mcv, 2), "tone_sd": round(float(lum(out)[mm].std()), 1)},
            "fal": {"dark_p90": round(float(np.percentile(dc[dc > 0.15], 90)), 3)}, "params": p}
    json.dump(meas, open(outdir / f"{spec['id']}.json", "w"), indent=1)

    # the comparison: held spiral and the mark at texture scale, then doubled crops of a stroke each
    a = Image.fromarray(Hd.clip(0, 255).astype(np.uint8)); b = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    S = bw; sheet = Image.new("RGB", (S * 2 + 10, S + 10 + S), (30, 30, 30)); sheet.paste(a, (0, 0)); sheet.paste(b, (S + 10, 0))
    def crop2(img, d):
        ys, xs = np.nonzero(d > 0.3); c = (int(np.median(xs)), int(np.median(ys))) if xs.size else (S // 2, S // 2); h = S // 4
        return img.crop((c[0] - h, c[1] - h, c[0] + h, c[1] + h)).resize((S, S), Image.LANCZOS)
    sheet.paste(crop2(a, ds), (0, S + 10)); sheet.paste(crop2(b, dm), (S + 10, S + 10)); sheet.save(outdir / f"{spec['id']}-cmp.png")
    if spec.get("model"):
        from tools.newart.held import held
        held(spec["model"], str(outdir / f"{spec['id']}.glb"), 2048, override={spec["texture_key"]: str(png)})
    return meas


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text()); specs = spec if isinstance(spec, list) else [spec]
    base = Path(sys.argv[1]).parent
    for s in specs:
        for k in ("candidate", "ground", "held"):
            if not Path(s[k]).is_absolute(): s[k] = str(base / s[k])
        print(s["id"], json.dumps(finish(s, Path(sys.argv[2]))))
