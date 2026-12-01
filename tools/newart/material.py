"""A held cloth model retextured in another held material (a trade banner in snakeskin, crocodile hide, leather or a
woven reed mat), at the material's real scale on the model's real size: the texels per metre of the cloth are measured
from the model's own triangles (their area in metres against their area in UV), and the material is laid across the
cloth's UV at its stated tile size in metres. The cloth keeps its own alpha cut (the ragged foot and torn edges) and a
share of its own shading (the folds painted into it); the normal map is the material's own, laid the same way.

Two ways to lay a material: "tile" (a seamless material texture repeated at `tile_m` metres) and "hide" (a crop of a
skin that does not tile, such as a creature's back, stretched once over the cloth's box as one pelt; `crop` in pixels
x0, y0, x1, y1 of the material).

usage: material.py SPEC.json OUTDIR   writes OUTDIR/<id>.png and OUTDIR/<id>_n.png (the cloth's colour and normal
                                      textures at the held texture's size) and prints the measures
A spec (or a list): {"id", "model" (the held cloth model), "texture_key" (its colour texture's data path), "texture"
(that texture's file), "material", "material_n" (the material's colour and normal files), "mode" ("tile"|"hide"),
"tile_m" (tile mode: one repeat's size in metres as placed), "scale" (the scale the model is placed at, default 1), "crop" (hide mode), "shade" (0..1: the cloth's own shading kept,
default 0.5), "mirror" (true: repeat mirrored, for a material whose edges do not quite meet), "age" (an old skin: see age()), "tone" (a multiplier on the material's colour, default [1, 1, 1])}. Nothing it writes is committed."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
UNITS_PER_M = 70.0


def load(f):
    from tools.places.assets.dds import decode
    p = Path(f); im = decode(p.read_bytes()) if p.suffix.lower() == ".dds" else Image.open(p)
    return im if isinstance(im, Image.Image) else Image.fromarray(im)


def texels_per_m(model: str, texture_key: str, W: int, H: int) -> float:
    """The cloth's texture pixels per metre, from its own triangles: sqrt(UV area in px / surface area in m)."""
    from tools.newart.held import reader
    from tools.places.assets.nifglb import dump
    from tools.places.assets.resolve import norm
    key, read = reader(model); a_uv = a_m = 0.0
    key = key if Path(model).is_file() else norm(key, "meshes")
    for s in dump(read(key))["shapes"]:
        if s.get("UV") is None or s.get("I") is None or s.get("P") is None: continue
        if not any(texture_key.lower().endswith(t.lower().replace("\\", "/").removeprefix("textures/")) for t in (s.get("tex") or [])[:1] if t): continue
        P = np.asarray(s["P"], float) / UNITS_PER_M; T = np.asarray(s["UV"], float) * [W, H]; I = np.asarray(s["I"]).reshape(-1, 3)
        a_m += 0.5 * np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1).sum()
        e1 = T[I[:, 1]] - T[I[:, 0]]; e2 = T[I[:, 2]] - T[I[:, 0]]; a_uv += 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum()
    return float(np.sqrt(a_uv / a_m))


def make(spec: dict, outdir: Path) -> dict:
    from tools.newart.emblem import cloth
    base = load(spec["texture"]); W, H = base.size; A = base.getchannel("A") if "A" in base.getbands() else None
    mat = load(spec["material"]).convert("RGB"); matn = load(spec["material_n"]).convert("RGB")
    c = cloth(spec["model"], base, spec["texture_key"]); ys, xs = np.nonzero(c)
    if spec.get("mode", "tile") == "tile":
        ppm = texels_per_m(spec["model"], spec["texture_key"], W, H); rep = max(1, int(round(spec["tile_m"] * ppm / spec.get("scale", 1.0))))   # at the scale the model is placed
        def lay(im):
            t = np.asarray(im.resize((rep, rep), Image.LANCZOS))
            if spec.get("mirror"):        # a texture that does not quite tile: repeated mirrored, so no seam shows
                t = np.concatenate([t, t[:, ::-1]], 1); t = np.concatenate([t, t[::-1]], 0)
            return np.tile(t, (H // t.shape[0] + 1, W // t.shape[1] + 1, 1))[:H, :W]
        col, nrm = lay(mat).astype(float), lay(matn)
        meas = {"texels_per_m": round(ppm, 1), "repeat_px": rep}
    else:
        x0, y0, x1, y1 = spec["crop"]; bx = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        def lay(im):
            out = np.zeros((H, W, 3), np.uint8); out[bx[1]:bx[3], bx[0]:bx[2]] = np.asarray(im.crop((x0, y0, x1, y1)).resize((bx[2] - bx[0], bx[3] - bx[1]), Image.LANCZOS)); return out
        col, nrm = lay(mat).astype(float), lay(matn)
        ppm = texels_per_m(spec["model"], spec["texture_key"], W, H)
        meas = {"texels_per_m": round(ppm, 1), "pelt_m": [round((bx[2] - bx[0]) / ppm, 2), round((bx[3] - bx[1]) / ppm, 2)]}
    if spec.get("age"):
        col = age(col, c, spec["age"], spec["id"])
    # the cloth's own shading (folds painted into it), relative to its mean, kept at `shade`
    L = np.asarray(base.convert("L"), float); m = L[c].mean() if c.any() else L.mean()
    sh = gaussian_filter(L, 3) / max(m, 1); sh = 1 + spec.get("shade", 0.5) * (np.clip(sh, 0.4, 1.8) - 1)
    col = np.clip(col * sh[..., None] * np.asarray(spec.get("tone", [1, 1, 1])), 0, 255).astype(np.uint8)
    out = Image.fromarray(col)
    if A is not None: out.putalpha(A)
    outdir.mkdir(parents=True, exist_ok=True)
    out.save(outdir / f"{spec['id']}.png"); Image.fromarray(np.asarray(nrm)).save(outdir / f"{spec['id']}_n.png")
    return meas


def _n(shape, seed, scale):
    from tools.newart.emblem import _noise
    return _noise(shape, seed, scale)


def age(col, cloth_mask, a: dict, seed: str):
    """An old skin, not a new print (each of `a` 0 to 1): `warp` px of slow displacement so the pattern is not perfectly
    regular; `fade` sun-faded paler, greyer patches; `grime` dirt sunk into the dark gaps between scales; `scuff` some
    scales rubbed pale; `crease` a few long creases across it; `hem` darker handling stains toward the edges and the
    foot; `underside` the pale dried underside showing along the ragged edges and round the holes."""
    from scipy.ndimage import map_coordinates, distance_transform_edt
    k = a.get("strength", 1.0); a = {n: (v * k if n not in ("warp", "strength") else v) for n, v in a.items()}   # `strength` scales every effect
    H, W = col.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(float)
    if a.get("warp"):
        dy = (_n((H, W), seed + "ay", 120) - 0.5) * 2 * a["warp"]; dx = (_n((H, W), seed + "ax", 120) - 0.5) * 2 * a["warp"]
        col = np.stack([map_coordinates(col[..., c], [yy + dy, xx + dx], order=1, mode="reflect") for c in range(3)], -1)
    L = col.mean(-1)
    if a.get("grime"):
        gap = np.clip((gaussian_filter(L, 4) - L) / 40, 0, 1)
        col = col * (1 - a["grime"] * 0.5 * gap)[..., None] + np.array([40, 34, 24.0]) * (a["grime"] * 0.5 * gap)[..., None]
    if a.get("fade"):
        f = a["fade"] * np.clip((_n((H, W), seed + "fade", 140) - 0.35) * 2, 0, 1)
        g = col.mean(-1, keepdims=True) * np.array([1.16, 1.08, 0.92]); col = col + (g - col) * f[..., None]   # sun-bleached toward a warm grey
    if a.get("scuff"):
        sc = np.clip((_n((H, W), seed + "scuff", 9) - 0.72) * 6, 0, 1) * a["scuff"]
        col = col + (np.array([196, 184, 160.0]) - col) * (0.55 * sc)[..., None]
    if a.get("crease"):
        cr = np.abs(_n((H, W), seed + "crease", 60) - 0.5); line = np.clip(1 - cr / 0.03, 0, 1) * a["crease"]
        col = col * (1 - 0.35 * line)[..., None]
    d = distance_transform_edt(cloth_mask) if cloth_mask.any() else np.full((H, W), 99.0)
    if a.get("hem"):
        e = np.clip(1 - d / 60, 0, 1) + np.clip((yy / H - 0.7) / 0.3, 0, 1) * 0.6
        col = col * (1 - a["hem"] * 0.45 * np.clip(e, 0, 1) * (0.6 + 0.4 * _n((H, W), seed + "hem", 30)))[..., None]
    if a.get("underside"):
        u = np.clip(1 - d / 3, 0, 1) * a["underside"] * (0.4 + 0.6 * _n((H, W), seed + "und", 20))
        col = col + (np.array([170, 156, 128.0]) - col) * u[..., None]
    return col


if __name__ == "__main__":
    s = json.loads(Path(sys.argv[1]).read_text())
    for p in (s if isinstance(s, list) else [s]):
        print(p["id"], json.dumps(make(p, Path(sys.argv[2]))))
