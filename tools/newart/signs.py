"""The made trade signs as game files, made on the machine from their records (docs/phases/nw-art.md A7), the faction
banners' way (tools/newart/banners.py): the six marks on Mud Mother Grove's woven disc, the trade banners (Incaendo's
banner 42 retextured in four held materials, each with the six trades' emblems) and the Topal Bay Company's ship on
Jokerine's blank board. Every texture is painted from the player's own copy of the held piece, so it is a derived file
(decision 0014), never committed or shipped: uncompressed BGRA DDS with mips under
`<derived>/argonia-signs/textures/argonia/signs/<id>.dds` (`ARGONIA_DERIVED`, default ~/.argonia/derived), which
places_deploy.sh sends to the play machine as it does the banners. The models are the held ones: each static of ours
(tools/places/own_bases.py, SIGNS) swaps the piece's shape to a texture set of our texture.

Records: newworld/sources/art/trade-marks.json, `build`. Our own pictures (Fal's six disc candidates and the Company's
ship stencil) are fetched once from the bucket the records name, versioned (<name>.v1.png).

  python -m tools.newart.signs build [--force] [--only ID ...]   make what is missing or stale (a stamp keys record, pictures, held textures, code)
  python -m tools.newart.signs check                              each file a DDS with its mips, showing its mark against the bare piece
  python -m tools.newart.signs render [--out D]                   draw the final files on their models beside a game sign (art venv)
  python -m tools.newart.signs list                               the outputs, their editor ids and their state
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SPEC = ROOT / "newworld" / "sources" / "art" / "trade-marks.json"
FOLDER = "argonia-signs"
OUT = "textures/argonia/signs/"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
PICTURES = Path(os.environ.get("ARGONIA_SIGN_PICTURES", Path.home() / ".argonia" / "art" / "trade-signs"))
WORK = Path.home() / ".argonia" / "cache" / "signs-work"          # held textures as pictures, and the painted ones before DDS


def spec() -> dict:
    return json.loads(SPEC.read_text())["build"]


def texture_path(name: str) -> str:
    return f"{OUT}{name}.dds"


def folder(root: Path | None = None) -> Path:
    return Path(root or DERIVED) / FOLDER


def pieces(s: dict | None = None) -> list[dict]:
    """Every output: {id, kind (disc | banner | banner-normal | board), edid, key, txst, ...}."""
    s = s or spec(); out = []
    for d in s["discs"]:
        out.append({**d, "kind": "disc"})
    for m, mat in s["banner"]["materials"].items():
        out.append({"id": f"ban-{m}-n", "kind": "banner-normal", "material": m})
        for t in s["banner"]["trades"]:
            out.append({"id": f"ban-{m}-{t['trade']}", "kind": "banner", "material": m, "trade": t["trade"], "edid": t["edid"].format(Material=mat["Name"]),
                        "key": f"ArgoniaOwn.esp:{mat['key0'] + t['n']:06X}", "txst": f"ArgoniaOwn.esp:{mat['txst0'] + t['n']:06X}"})
    out.append({**s["board"], "kind": "board"})
    return out


def picture(name: str, bucket: str) -> Path:
    f = PICTURES / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["aws", "s3", "cp", "--quiet", bucket + name, str(f)], check=True)
    return f


def held_png(path: str) -> Path:
    """A texture as a picture in the work folder: a held one (a data path from the load order, or a file in a laid
    mod), one of our own pictures (`ours:<name>`, from the bucket), or the normal map of either drawn from its
    lightness as a height (`normal-of:<path>`, for a picture of ours that has none)."""
    if path.startswith("ours:"):
        return picture(path[5:], spec()["pictures"])
    f = WORK / "held" / (hashlib.sha1(path.lower().encode()).hexdigest()[:12] + ".png")
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        if path.startswith("normal-of:"):
            import numpy as np
            from PIL import Image
            from scipy.ndimage import gaussian_filter
            h = gaussian_filter(np.asarray(Image.open(held_png(path[10:])).convert("L"), float) / 255, 1.0)
            gy, gx = np.gradient(h); n = np.dstack([-gx * 6, gy * 6, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
            Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(f)
        else:
            from tools.newart.emblem import held_texture
            held_texture(path).save(f)
    return f


def _bytes(path: str) -> bytes:
    return held_png(path).read_bytes()


def bare_disc(s: dict) -> Path:
    """The woven disc with no mark: the three held hangings share one weave thread for thread, so each pixel is taken
    from the one least painted there (darkness below its surroundings, or red pigment)."""
    import numpy as np
    from PIL import Image
    from scipy.ndimage import median_filter, gaussian_filter
    f = WORK / "bare-disc.png"
    if f.exists():
        return f
    st = [np.asarray(Image.open(held_png(t)).convert("RGB").resize((512, 512), Image.LANCZOS), float) for t in s["disc"]["hangings"]]
    score = []
    for a in st:
        l = a @ [0.299, 0.587, 0.114]
        score.append(gaussian_filter(np.clip(median_filter(l, size=31) - l, 0, None) + np.clip(a[..., 0] - a[..., 1] * 1.2, 0, None), 3))
    k = np.argmin(np.stack(score), 0)
    out = np.take_along_axis(np.stack(st), k[None, ..., None].repeat(3, -1), 0)[0]
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(f); return f


def emblem_stencil(t: dict, s: dict) -> Path:
    """A trade's banner emblem: its own flat silhouette (Fal, black on white, `stencil` in the trade's row), cleaned:
    black islands under `speck_px` and white holes under `hole_px` removed (no specks, no pin-holes; the bold
    cut-outs kept), or every hole filled (`fill`), then cropped to the mark and padded a little."""
    import numpy as np
    from PIL import Image
    from scipy.ndimage import label, binary_fill_holes
    f = WORK / "stencils" / f"{t['trade']}.png"
    if f.exists():
        return f
    a = np.asarray(Image.open(picture(t["stencil"], s["pictures"])).convert("L"), float)
    ink = a < 0.5 * (np.median(a[:20]) + a.min())
    lab, n = label(ink); sz = np.bincount(lab.ravel()); ink &= (sz >= t.get("speck_px", 400))[lab] & (lab > 0)
    if t.get("fill"):
        ink = binary_fill_holes(ink)
    else:
        hl, hn = label(~ink); hs = np.bincount(hl.ravel()); border = set(hl[0]) | set(hl[-1]) | set(hl[:, 0]) | set(hl[:, -1])
        small = (hs < t.get("hole_px", 300))[hl] & ~np.isin(hl, list(border)); ink |= small
    ys, xs = np.nonzero(ink); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; side = max(y1 - y0, x1 - x0) + 16
    out = np.full((side, side), 255, np.uint8); oy, ox = (side - (y1 - y0)) // 2, (side - (x1 - x0)) // 2
    out[oy:oy + y1 - y0, ox:ox + x1 - x0] = np.where(ink[y0:y1, x0:x1], 0, 255)
    f.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(out).save(f); return f


def factor_picture(b: dict, s: dict) -> Path:
    """The Company's ship stencil in its blue, in a ring of two dull colours round a limewashed field."""
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    f = WORK / "factor-picture.png"
    st = np.asarray(Image.open(picture(b["stencil"], b["stencils"])).convert("L").resize((900, 900)), float)
    ink = gaussian_filter((st < 110).astype(float), 1.0)
    S = 1000; pic = np.full((S, S, 3), 255.0); yy, xx = np.mgrid[0:S, 0:S]; r = np.hypot(yy - S / 2, xx - S / 2)
    pic[r < 480] = b["ring"]; pic[r < 462] = b["ring_inner"]; pic[r < 440] = b["field"]
    a = ink[..., None]; pic[50:950, 50:950] = pic[50:950, 50:950] * (1 - a) + np.array(b["ship"], float) * a
    f.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(pic.clip(0, 255).astype(np.uint8)).save(f); return f


def stamp_of(p: dict, s: dict) -> str:
    h = hashlib.sha256(json.dumps(p, sort_keys=True).encode())
    for f in ("signs.py", "discmark.py", "material.py", "emblem.py", "picture.py"):
        h.update((ROOT / "tools" / "newart" / f).read_bytes())
    if p["kind"] == "disc":
        h.update(json.dumps(s["disc"], sort_keys=True).encode()); h.update(picture(p["candidate"], s["pictures"]).read_bytes())
        for t in s["disc"]["hangings"]: h.update(_bytes(t))
    elif p["kind"] in ("banner", "banner-normal"):
        m = s["banner"]["materials"][p["material"]]
        h.update(json.dumps([s["banner"]["texture"], m], sort_keys=True).encode()); h.update(_bytes(m["material"])); h.update(_bytes(m["material_n"]))
        if p["kind"] == "banner":
            t = next(t for t in s["banner"]["trades"] if t["trade"] == p["trade"])
            h.update(json.dumps(t, sort_keys=True).encode()); h.update(picture(t["stencil"], s["pictures"]).read_bytes())
    else:
        h.update(_bytes(p["texture"]))
    return h.hexdigest()[:16]


def make(p: dict, s: dict):
    """One piece painted: (a PIL image, its numbers)."""
    from PIL import Image
    work = WORK / "made"
    if p["kind"] == "disc":
        from tools.newart.discmark import finish
        d = s["disc"]
        num = finish({"id": p["id"], "candidate": str(picture(p["candidate"], s["pictures"])), "ground": str(bare_disc(s)),
                      "held": str(held_png(d["hangings"][0])), "box": d["box"], "disc": d["field"], "seed": p["trade"], **p.get("finish", {})}, work)
        return Image.open(work / f"{p['id']}.png"), num["mark"]
    if p["kind"] in ("banner", "banner-normal"):
        from tools.newart.material import make as lay_material
        b = s["banner"]; m = b["materials"][p["material"]]
        base = work / f"ban-{p['material']}.png"
        if not base.exists() or not (work / f"ban-{p['material']}_n.png").exists() or p["kind"] == "banner-normal":
            lay_material({"id": f"ban-{p['material']}", "model": b["model_file"], "texture_key": b["texture"], "texture": str(held_png(b["texture"])),
                          "material": str(held_png(m["material"])), "material_n": str(held_png(m["material_n"])), "scale": b["scale"],
                          **{k: m[k] for k in ("mode", "tile_m", "crop", "shade", "tone", "mirror", "age") if k in m}}, work)
        if p["kind"] == "banner-normal":
            return Image.open(work / f"ban-{p['material']}_n.png"), {}
        from tools.newart.emblem import painted
        trade = next(t for t in b["trades"] if t["trade"] == p["trade"])
        im, num = painted({"id": p["id"], "stencil": str(emblem_stencil(trade, s)), "texture": str(base), "texture_key": b["texture"],
                           "model": b["model_file"], "box": [0, 0, 1, 1], "fit": "cloth", **m["emblem"]})
        return im, num
    from tools.newart.picture import paint
    num = paint({"id": p["id"], "texture": str(held_png(p["texture"])), "picture": str(factor_picture(p, s)), **p["paint"]}, work)
    return Image.open(work / f"{p['id']}.png"), num


def build(root: Path | None = None, force: bool = False, only: set | None = None) -> dict:
    """Make every sign texture that is missing or stale. Returns {id: 'made' | 'kept'}."""
    from tools.places.hist_states import dds
    s = spec(); base = folder(root); stamps_p = base / "stamps.json"
    stamps = json.loads(stamps_p.read_text()) if stamps_p.exists() else {}
    res = {}
    for p in pieces(s):
        if only and p["id"] not in only:
            continue
        st = stamp_of(p, s); f = base / texture_path(p["id"])
        if not force and f.exists() and stamps.get(p["id"], {}).get("stamp") == st:
            res[p["id"]] = "kept"; continue
        im, num = make(p, s)
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(dds(im)); os.replace(tmp, f)
        stamps[p["id"]] = {"stamp": st, **{k: v for k, v in (num or {}).items() if isinstance(v, (int, float, str, list))}}
        res[p["id"]] = "made"
        base.mkdir(parents=True, exist_ok=True); stamps_p.write_text(json.dumps(stamps, indent=1, sort_keys=True))
    return res


def check(root: Path | None = None) -> list[str]:
    """Faults, empty when every sign file is present, a DDS with its full mip chain, and shows its mark: the painted
    texture differs from the bare piece it was painted on over a clear share of its pixels."""
    import numpy as np
    from PIL import Image
    from tools.places.assets.dds import decode
    s = spec(); base = folder(root); faults = []
    for p in pieces(s):
        f = base / texture_path(p["id"])
        if not f.exists():
            faults.append(f"{p['id']}: missing {f}"); continue
        raw = f.read_bytes()
        if raw[:4] != b"DDS ":
            faults.append(f"{p['id']}: not a DDS"); continue
        h, w, mips = (int.from_bytes(raw[o:o + 4], "little") for o in (12, 16, 28))
        if mips != max(w, h).bit_length():
            faults.append(f"{p['id']}: {mips} mips, {max(w, h).bit_length()} owed")
        if p["kind"] == "banner-normal":
            continue
        im = decode(raw); im = (im if isinstance(im, Image.Image) else Image.fromarray(im)).convert("RGB")
        bare = {"disc": lambda: bare_disc(s), "board": lambda: held_png(p["texture"]),
                "banner": lambda: WORK / "made" / f"ban-{p['material']}.png"}[p["kind"]]()
        b = np.asarray(Image.open(bare).convert("RGB").resize(im.size), float); a = np.asarray(im, float)
        share = float((np.abs(a - b).sum(-1) > 45).mean())
        if share < (0.003 if p["kind"] == "banner" else 0.01):   # a needle's thread on a banner is a small share
            faults.append(f"{p['id']}: its mark does not show ({share:.3f} of the texture differs from the bare piece)")
        print(f"{p['id']:24} {w}x{h} mips {mips}  mark covers {share:.1%} of the texture")
    return faults


def render(outdir: Path, root: Path | None = None) -> dict:
    """Look at the final files: each disc, one banner per material and the board drawn from its DDS on its held model,
    captured face-on and from a standing eye at 2, 8 and 30 m beside the game's Whiterun alchemist's sign
    (tools/newart/distances.py), as outdir/signs-final.png. Runs in the art environment."""
    from PIL import Image
    from tools.places.assets.dds import decode
    from tools.newart.held import held
    from tools.newart.distances import capture
    from tools.places.assets.resolve import norm
    s = spec(); outdir.mkdir(parents=True, exist_ok=True); rows = []
    shown = [p for p in pieces(s) if p["kind"] in ("disc", "board") or (p["kind"] == "banner" and p["trade"] == "sap")]
    for p in shown:
        im = decode((folder(root) / texture_path(p["id"])).read_bytes()); im = im if isinstance(im, Image.Image) else Image.fromarray(im)
        png = outdir / f"{p['id']}.final.png"; im.save(png)
        model, key = {"disc": (s["disc"]["model_file"], s["disc"]["texture"]), "board": (p.get("model_file"), p.get("texture")),
                      "banner": (s["banner"]["model_file"], s["banner"]["texture"])}[p["kind"]]
        ov = {key: png}
        if p["kind"] == "banner":
            n = outdir / f"ban-{p['material']}_n.final.png"
            nn = decode((folder(root) / texture_path(f"ban-{p['material']}-n")).read_bytes()); (nn if isinstance(nn, Image.Image) else Image.fromarray(nn)).save(n)
            ov[s["banner"]["normal"]] = n
        held(model if Path(model).is_file() else norm(model, "meshes"), str(outdir / f"{p['id']}.final.glb"), 2048, override=ov); rows.append((p["id"], str(outdir / f"{p['id']}.final.glb")))
    ref = str(outdir / "ref-sign.glb"); held(norm("meshes/clutter/signage/whiterun/signwralchemyshop01.nif", "meshes"), ref)
    return {"capture": capture(ref, str(outdir / "signs-final.png"), rows), "sheet": str(outdir / "signs-final.png")}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.newart.signs")
    ap.add_argument("verb", choices=("build", "check", "render", "list"))
    ap.add_argument("--out", type=Path, default=Path.home() / "skyrim-argonia" / "out" / "newart" / "trade-signs" / "final")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--root", type=Path)
    a = ap.parse_args(argv)
    if a.verb == "build":
        for k, v in build(a.root, a.force, set(a.only or ()) or None).items():
            print(f"{v:5} {k}")
        return 0
    if a.verb == "check":
        f = check(a.root)
        for x in f:
            print("FAULT", x)
        return 1 if f else 0
    if a.verb == "render":
        print(json.dumps(render(a.out, a.root)))
        return 0
    for p in pieces():
        f = folder(a.root) / texture_path(p["id"])
        print(f"{'present' if f.exists() else 'missing':8} {p.get('edid', '(normal map)'):40} {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
