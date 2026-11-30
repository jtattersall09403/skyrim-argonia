"""Upscale every texture a model uses, and prove it. usage:
    python3 tools/newart/upscale.py plan  MODEL.gltf[.json] OUTDIR     # every texture the model's materials use, written out with its role
    python3 tools/newart/upscale.py apply MODEL.gltf[.json] OUTDIR NEW.gltf.json   # the upscaled set checked and put back in

A model is never one texture: each material may carry a colour, a normal, a roughness, an occlusion and an emissive
texture, and a model may have many materials. `plan` writes each image the materials reference as OUTDIR/<n>.<role>.png
and OUTDIR/plan.json naming them. The colour-like ones (colour, emissive) are sent to the upscaler (Real-ESRGAN x4 on
Fal) and its result saved beside as OUTDIR/<n>.<role>.up.png; normal, roughness and occlusion maps are not sent (an
image upscaler bends normals): `apply` enlarges them itself, normals re-normalised.

`apply` refuses unless every texture of the model has its upscaled copy and each copy is the same picture: the same
aspect ratio, at least twice as wide, and, shrunk back to the original's size, matching it closely (a per-channel
correlation of at least 0.9). That check is what catches the wrong picture fed to the upscaler (a capture sheet in place
of the texture draws the model flat grey); it writes the measures to OUTDIR/check.json."""
import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROLES = {"baseColorTexture": "colour", "emissiveTexture": "emissive", "normalTexture": "normal",
         "metallicRoughnessTexture": "roughness", "occlusionTexture": "occlusion"}
SENT = {"colour", "emissive"}          # sent to the image upscaler; the rest are enlarged here
MIN_CORR, MIN_GAIN = 0.9, 2.0
# The longest side a texture is shipped at: the ceiling of the game's own buildings. King of the Murkmire's diffuse
# textures (measured 2026-11-30, LOD left out): 332 at 1024, 130 at 2048, one at 4096 (its lizard hut, a whole
# building on one texture); Skyrim's own architecture is 1024 to 2048. An upscaler's larger result is shrunk to this
# with a Lanczos filter: the gain is sharper detail at the size the game uses, never more memory.
MAX_SIDE = 4096


def _uses(g: dict) -> dict:
    """image index -> role, for every texture slot of every material (a slot's role wins in the order of ROLES)."""
    out = {}
    for m in g.get("materials", []):
        slots = dict(m.get("pbrMetallicRoughness", {})); slots.update({k: v for k, v in m.items() if k.endswith("Texture")})
        for k, role in ROLES.items():
            if k in slots:
                out.setdefault(g["textures"][slots[k]["index"]]["source"], role)
    return out


def _image(g: dict, i: int, base: Path) -> Image.Image:
    uri = g["images"][i].get("uri")
    if uri is None:
        raise SystemExit("images in a binary buffer are not read: use the web copy (.gltf.json) or a .gltf with uris")
    data = base64.b64decode(uri.split(",", 1)[1]) if uri.startswith("data:") else (base / uri).read_bytes()
    return Image.open(io.BytesIO(data)).convert("RGB")


def plan(model: Path, out: Path) -> dict:
    g = json.loads(model.read_text()); out.mkdir(parents=True, exist_ok=True); rows = []
    for i, role in sorted(_uses(g).items()):
        im = _image(g, i, model.parent); f = out / f"{i}.{role}.png"; im.save(f)
        rows.append({"image": i, "role": role, "file": f.name, "size": im.size, "send": role in SENT,
                     "upscaled": f"{i}.{role}.up.png"})
    if len(rows) != len(g.get("images", [])):
        print(f"note: {len(g.get('images', [])) - len(rows)} image(s) no material uses")
    p = {"model": str(model), "textures": rows}
    (out / "plan.json").write_text(json.dumps(p, indent=1))
    return p


def _enlarge(im: Image.Image, role: str, k: int = 4) -> Image.Image:
    k = min(k, MAX_SIDE / max(im.size))
    big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if role != "normal":
        return big
    v = np.asarray(big, dtype=np.float32) / 127.5 - 1.0
    v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6)
    return Image.fromarray(np.clip((v + 1.0) * 127.5, 0, 255).astype(np.uint8))


def same_picture(orig: Image.Image, up: Image.Image, role: str = "colour") -> dict:
    """The measures that say whether `up` is `orig` made larger (a normal map by its two tilt channels: its third is
    derived from them and nearly flat, so it carries no picture to compare)."""
    ar = abs((up.width / up.height) / (orig.width / orig.height) - 1)
    small = np.asarray(up.resize(orig.size, Image.LANCZOS), dtype=np.float64); o = np.asarray(orig, dtype=np.float64)
    corr = min(float(np.corrcoef(o[..., c].ravel(), small[..., c].ravel())[0, 1]) if o[..., c].std() > 1 else 1.0 for c in (range(2) if role == "normal" else range(3)))
    gain = up.width / orig.width
    return {"aspect_off": round(ar, 4), "gain": round(gain, 2), "corr": round(corr, 4),
            "ok": ar < 0.01 and (gain >= MIN_GAIN or max(up.size) >= MAX_SIDE) and corr >= MIN_CORR}


def apply(model: Path, out: Path, new: Path) -> dict:
    g = json.loads(model.read_text()); p = json.loads((out / "plan.json").read_text()); faults, checks = [], []
    used = _uses(g)
    if sorted(used) != sorted(r["image"] for r in p["textures"]):
        faults.append(f"the plan covers images {sorted(r['image'] for r in p['textures'])}, the model uses {sorted(used)}")
    for r in p["textures"]:
        orig = Image.open(out / r["file"]).convert("RGB"); f = out / r["upscaled"]
        if not r["send"] and not f.exists():
            _enlarge(orig, r["role"]).save(f)
        if not f.exists():
            faults.append(f"image {r['image']} ({r['role']}): no upscaled copy {f.name}"); continue
        up = Image.open(f).convert("RGB")
        if max(up.size) > MAX_SIDE:
            k = MAX_SIDE / max(up.size); up = up.resize((round(up.width * k), round(up.height * k)), Image.LANCZOS)
        c = {"image": r["image"], "role": r["role"], "from": orig.size, "to": up.size, **same_picture(orig, up, r["role"])}
        checks.append(c)
        if not c["ok"]:
            faults.append(f"image {r['image']} ({r['role']}): not the same picture made larger {c}")
            continue
        buf = io.BytesIO(); up.save(buf, "JPEG", quality=90)
        g["images"][r["image"]] = {"mimeType": "image/jpeg", "uri": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()}
    (out / "check.json").write_text(json.dumps({"checks": checks, "faults": faults}, indent=1))
    if faults:
        raise SystemExit("upscale refused:\n  " + "\n  ".join(faults))
    new.write_text(json.dumps(g))
    return {"checks": checks}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["plan"] and len(a) == 3:
        print(json.dumps(plan(Path(a[1]), Path(a[2])), indent=1))
    elif a[:1] == ["apply"] and len(a) == 4:
        print(json.dumps(apply(Path(a[1]), Path(a[2]), Path(a[3])), indent=1))
    else:
        raise SystemExit(__doc__)
