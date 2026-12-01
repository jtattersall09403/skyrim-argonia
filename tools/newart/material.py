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
default 0.5), "mirror" (true: repeat mirrored, for a material whose edges do not quite meet), "tone" (a multiplier on the material's colour, default [1, 1, 1])}. Nothing it writes is committed."""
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
    key, read = reader(model); a_uv = a_m = 0.0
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
    # the cloth's own shading (folds painted into it), relative to its mean, kept at `shade`
    L = np.asarray(base.convert("L"), float); m = L[c].mean() if c.any() else L.mean()
    sh = gaussian_filter(L, 3) / max(m, 1); sh = 1 + spec.get("shade", 0.5) * (np.clip(sh, 0.4, 1.8) - 1)
    col = np.clip(col * sh[..., None] * np.asarray(spec.get("tone", [1, 1, 1])), 0, 255).astype(np.uint8)
    out = Image.fromarray(col)
    if A is not None: out.putalpha(A)
    outdir.mkdir(parents=True, exist_ok=True)
    out.save(outdir / f"{spec['id']}.png"); Image.fromarray(np.asarray(nrm)).save(outdir / f"{spec['id']}_n.png")
    return meas


if __name__ == "__main__":
    s = json.loads(Path(sys.argv[1]).read_text())
    for p in (s if isinstance(s, list) else [s]):
        print(p["id"], json.dumps(make(p, Path(sys.argv[2]))))
