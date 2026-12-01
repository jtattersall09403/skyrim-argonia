"""A trade mark painted on the woven Argonian disc (Mud Mother Grove's WallHanging01), finished by hand in the held
spiral's own paint. Fal's Nano Banana Edit repaints the held disc with the new mark (approach A); this tool lifts that
mark off Fal's picture onto the held disc's own texture (weave and rim stay the held ones) and finishes it as the
spiral's painter would have left it, measured against the spiral itself:

- the mark's darkness below Fal's and no stronger than the spiral's (`fade`: its 90th-percentile darkness as a share of
  the spiral's);
- the line's width varying along its length (`width`), soft soaked edges (`soak`), breaks where it crosses the raised
  weave threads (`breaks`);
- the pigment's tone and density varying along the stroke: pooled dark where the stroke is broad, at its turns and
  starts (`pool`), thin and dry where it runs out (`dry`), worn off the high threads (`wear`), the hue drifting between
  the spiral's black-brown and a warmer brown (`tone`);
- an accent dab of Fal's (the ochre in the sap seller's drop) kept at `accent` of its strength, under the same wear.

usage: discmark.py SPEC.json OUTDIR   writes OUTDIR/<id>.png (the whole texture), <id>-cmp.png (held spiral and the
                                      mark side by side at texture scale and doubled), <id>.json (measures beside the
                                      spiral's), and with "model" given <id>.glb (the held model wearing it)
A spec: {"id", "candidate" (Fal's picture of the box), "ground" (the bare disc texture), "held" (the texture with its
spiral), "box" (x0, y0, x1, y1 fractions of the texture the candidate covers), "disc" (cx, cy, r of the painted field in
box fractions), "size" (texture px, default 1024), "model", "texture_key", "seed", and the finish's parameters above
(defaults in FINISH)}. Nothing it writes is committed (out/newart/ only)."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, median_filter, distance_transform_edt, maximum_filter, binary_opening, label

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
FINISH = {"fade": 0.85, "width": 0.45, "soak": 2.2, "breaks": 0.45, "pool": 0.35, "dry": 0.45, "wear": 0.3, "tone": 0.35, "accent": 0.55}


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


def finish(spec: dict, outdir: Path) -> dict:
    p = {**FINISH, **{k: v for k, v in spec.items() if k in FINISH}}; seed = spec.get("seed", spec["id"]); N = spec.get("size", 1024)
    ground = np.asarray(Image.open(spec["ground"]).convert("RGB").resize((N, N), Image.LANCZOS), float)
    heldt = np.asarray(Image.open(spec["held"]).convert("RGB").resize((N, N), Image.LANCZOS), float)
    x0, y0, x1, y1 = [int(round(v * N)) for v in spec["box"]]; bw, bh = x1 - x0, y1 - y0
    cand = np.asarray(Image.open(spec["candidate"]).convert("RGB").resize((bw, bh), Image.LANCZOS), float)
    yy, xx = np.mgrid[0:bh, 0:bw]; cx, cy, r = spec.get("disc", [0.5, 0.5, 0.36])
    field = ss(r * bw - np.hypot(xx - cx * bw, yy - cy * bh), 0, 12)      # the painted field, clear of the rim

    # the spiral: its darkness against the bare disc, and its pigment as a per-channel factor on the weave
    G = ground[y0:y1, x0:x1]; Hd = heldt[y0:y1, x0:x1]; Lg = gaussian_filter(lum(G), 1.5) + 1
    ds = np.clip(1 - gaussian_filter(lum(Hd), 1.5) / Lg, 0, 1) * field
    # the bare ground: the held texture itself; where the spiral was, the held weave's colour grown in (pull-push) with
    # the threads of the bare disc (the three held hangings' least-painted pixels) laid over it, their dark specks dropped
    under = gaussian_filter(maximum_filter((ds > 0.06).astype(float), 9), 2)[..., None]
    known = (ds < 0.04) & (under[..., 0] < 0.5); base = Hd.copy(); done = known.copy()
    for sg in (3, 6, 12, 24, 48):
        w = gaussian_filter(done.astype(float), sg); est = np.stack([gaussian_filter(base[..., c] * done, sg) for c in range(3)], -1) / (w[..., None] + 1e-6)
        new = (~done) & (w > 0.25); base[new] = est[new]; done |= new
    base = np.stack([gaussian_filter(base[..., c], 6) for c in range(3)], -1)
    detail = np.clip(G - np.stack([gaussian_filter(G[..., c], 4) for c in range(3)], -1), -10, 30)
    G = Hd * (1 - under) + (base + detail) * under; Lg = gaussian_filter(lum(G), 1.5) + 1
    smask = ds > 0.15; s90 = float(np.percentile(ds[smask], 90)); smean = float(ds[smask].mean())
    strong = ds > np.percentile(ds[smask], 75)
    k = np.median(Hd[strong] / (G[strong] + 1), 0); k_d = 1 - k.mean()             # the pigment's factor and its darkness

    # Fal's mark: darkness against its own local ground, and the accent (saturated warm pixels brighter than the ink)
    Lc = lum(cand); dc = np.clip(1 - Lc / (local_ground(Lc) + 1), 0, 1) * field
    sat = (cand.max(-1) - cand.min(-1)) / (cand.max(-1) + 1)
    gr = cand[..., 1] / (cand[..., 0] + 1); red = 1 - gr / np.median(gr[field > 0.5])   # redder than the weave
    acc = ss(red, 0.12, 0.22) * (cand[..., 0] > 80) * field
    lab, n = label(acc > 0.3); keep = np.zeros_like(acc, bool)
    for i in range(1, n + 1):
        if (lab == i).sum() > 300: keep |= lab == i
    acc = acc * gaussian_filter(keep.astype(float), 1.2)
    ink = ss(dc, 0.16, 0.34) * (1 - (acc > 0.2))
    lab, n = label(ink > 0.5); sizes = np.bincount(lab.ravel()); small = (sizes < 150)[lab] & (lab > 0)
    ink = ink * gaussian_filter((~small).astype(float), 1)                          # Fal's stray specks dropped                                   # the line itself, 0..1

    # the hand: width swelling and thinning along the line, soaked edges
    soft = gaussian_filter(ink, 2.5); n1 = noise(soft.shape, seed + "w", 70)
    t = 0.45 + p["width"] * (n1 - 0.5) * 0.8
    cov = ss(soft, t - 0.12, t + 0.12)
    fine = noise(soft.shape, seed + "f", 3)
    cov = np.maximum(cov, gaussian_filter(cov, p["soak"] * 2) * (0.35 + 0.65 * fine) * 0.7)

    # density: pooled where the stroke is broad (its turns and starts), thin and dry where a low noise along it says so
    dt = distance_transform_edt(cov > 0.5); wloc = maximum_filter(dt, 9)
    broad = wloc / max(np.median(wloc[cov > 0.5]), 1) if (cov > 0.5).any() else np.ones_like(dt)
    dens = 1 + p["pool"] * np.clip(broad - 1, -0.6, 1.0)
    n2 = noise(soft.shape, seed + "d", 55); dryz = ss(n2, 0.55, 0.85) * p["dry"]
    dens *= 1 - 0.55 * dryz
    dryspeck = 1 - dryz * ss(0.6 - noise(soft.shape, seed + "s", 7), 0, 0.15)        # dry brush skips in short gaps

    # the weave: raised threads break the line and wear it
    Lgf = lum(G); hp = Lgf - gaussian_filter(Lgf, 2.0); raised = hp / (hp.std() + 1e-6)
    n3 = noise(soft.shape, seed + "r", 18)
    lift = 1 - p["breaks"] * ss(raised, 0.8, 2.2) - p["wear"] * ss(raised, 0.2, 1.2) * ss(n3, 0.4, 0.8)
    D = np.clip(cov * dens * dryspeck * np.clip(lift, 0, 1), 0, 1.4)

    # scale the darkness: its 90th percentile `fade` of the spiral's, never above it
    m = D > 0.15; d90 = np.percentile(D[m], 90) if m.any() else 1
    target = min(p["fade"], 1.0) * s90; Dk = D * target / d90
    # pigment: the spiral's factor, its hue drifting to a warmer brown along the stroke
    warm = np.array([1.10, 1.0, 0.85]); n4 = noise(soft.shape, seed + "t", 40)[..., None] * p["tone"]
    fac = 1 - (Dk / max(k_d, 1e-3))[..., None] * (1 - k)[None, None] * (1 - n4 + n4 * warm)
    out = G * np.clip(fac, 0, 1.2)
    if acc.any():
        ac = np.median(cand[acc > 0.5], 0) if (acc > 0.5).any() else np.array([170, 110, 40.0])
        ar = ac / (np.median(lum(cand)[field > 0.5]) + 1) * Lg[..., None]              # the dab's colour at the weave's own light
        ar = ar * 0.8 + lum(ar)[..., None] * 0.2 * 0.85                                 # earth-dull, as a clay dab is
        a = acc * p["accent"] * np.clip(lift, 0.2, 1) * (0.75 + 0.25 * fine)
        out = out * (1 - a[..., None]) + np.minimum(ar * (0.8 + 0.4 * (G / Lg[..., None])), 255) * a[..., None] * 0.85 + out * a[..., None] * 0.15
    tex = ground.copy(); tex[y0:y1, x0:x1] = out
    outdir.mkdir(parents=True, exist_ok=True); png = outdir / f"{spec['id']}.png"
    Image.fromarray(tex.clip(0, 255).astype(np.uint8)).save(png)

    # measures beside the spiral's
    dm = np.clip(1 - gaussian_filter(lum(out), 1.5) / Lg, 0, 1) * field; mm = dm > 0.15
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
