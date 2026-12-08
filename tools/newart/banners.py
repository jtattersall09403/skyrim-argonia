"""The nine faction banners as game files, made on the machine from their records (docs/phases/nw-art.md A6).

Each row of newworld/sources/art/faction-banners.json is one emblem dyed or scratched into one of Incaendo's held
banner cloths by tools/newart/emblem.py. The cloth is the mod's, so the painted texture is a derived file (decision
0014): it is made here from the player's own copy, never committed or shipped, exactly as the Hist's sick and dead
looks are (tools/places/hist_states.py). Outputs: uncompressed BGRA DDS with the full mip chain under
`<derived>/argonia-banners/textures/argonia/banners/<id>.dds` (`ARGONIA_DERIVED`, default ~/.argonia/derived), the
folder the asset resolver lays over every mod and places_deploy.sh sends to the play machine, where stack.ps1 lays it
from ours\\derived-NewWorld\\argonia-banners. The model and the normal map stay the held ones: the static of ours
(tools/places/own_bases.py, BANNERS) swaps the banner shape's cloth to a texture set of our texture and the held
cloth's normal map. The stencils (our own pictures) are fetched once from the bucket named in the records.

  python -m tools.newart.banners build [--force]   make what is missing or stale (a stamp keys record, stencil, cloth, code)
  python -m tools.newart.banners check             each file present, a DDS with its mips, the emblem showing on the cloth
  python -m tools.newart.banners render [--out D]  draw the final files on the model and capture them (art venv)
  python -m tools.newart.banners list              the outputs and their state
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
SPEC = ROOT / "newworld" / "sources" / "art" / "faction-banners.json"
FOLDER = "argonia-banners"
OUT = "textures/argonia/banners/"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
STENCILS = Path(os.environ.get("ARGONIA_STENCILS", Path.home() / ".argonia" / "art" / "emblem-stencils"))


def spec() -> dict:
    return json.loads(SPEC.read_text())


def texture_path(piece_id: str) -> str:
    return f"{OUT}{piece_id}.dds"


def folder(root: Path | None = None) -> Path:
    return Path(root or DERIVED) / FOLDER


def stencil(name: str, bucket: str) -> Path:
    f = STENCILS / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["aws", "s3", "cp", "--quiet", bucket + name, str(f)], check=True)
    return f


def _held(path: str) -> bytes:
    from tools.places.assets.resolve import default, norm
    raw = default().read(norm(path, "textures"))
    if raw is None:
        raise SystemExit(f"no {path} in the load order")
    return raw


def stamp_of(p: dict, sten: Path) -> str:
    h = hashlib.sha256(json.dumps(p, sort_keys=True).encode() + sten.read_bytes() + _held(p["texture"]))
    for f in (Path(__file__), ROOT / "tools" / "newart" / "emblem.py"):
        h.update(f.read_bytes())
    if p.get("recolour"):
        h.update(_held(p["recolour"]["texture"]))
    return h.hexdigest()[:16]


def build(root: Path | None = None, force: bool = False, only: set | None = None) -> dict:
    """Make every banner texture that is missing or stale. Returns {id: 'made' | 'kept'}."""
    from tools.newart.emblem import painted
    from tools.places.hist_states import dds
    s = spec(); base = folder(root); stamps_p = base / "stamps.json"
    stamps = json.loads(stamps_p.read_text()) if stamps_p.exists() else {}
    res = {}
    for p in s["pieces"]:
        if only and p["id"] not in only:
            continue
        sten = stencil(p["stencil"], s["stencils"]); st = stamp_of(p, sten); f = base / texture_path(p["id"])
        if not force and f.exists() and stamps.get(p["id"], {}).get("stamp") == st:
            res[p["id"]] = "kept"; continue
        im, num = painted({**p, "stencil": str(sten)})
        f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(".tmp")
        tmp.write_bytes(dds(im)); os.replace(tmp, f)
        stamps[p["id"]] = {"stamp": st, **num}
        res[p["id"]] = "made"
    base.mkdir(parents=True, exist_ok=True)
    stamps_p.write_text(json.dumps(stamps, indent=1, sort_keys=True))
    return res


_ensured: dict = {}


def ensure() -> bool:
    """Build once per process when a banner texture is asked for and missing (the asset resolver calls this, so the
    studio draws a placed banner as the game will); True when it made something."""
    if _ensured.get("done"):
        return False
    _ensured["done"] = True
    if all((folder() / texture_path(p["id"])).exists() for p in spec()["pieces"]):
        return False
    try:
        return "made" in build().values()
    except (Exception, SystemExit) as e:   # no source or no stencil: the studio draws the held cloth and says so
        print(f"banners: {type(e).__name__}: {e}"[:300], file=sys.stderr)
        return False


def check(root: Path | None = None) -> list[str]:
    """Faults, empty when every banner file is present, a DDS of the painted size with its full mip chain, and shows
    its emblem: its strokes stand far further from the cloth's own level than the cloth round it varies
    (emblem_contrast)."""
    from PIL import Image
    from tools.places.assets.dds import decode
    s = spec(); base = folder(root); faults = []
    stamps = json.loads((base / "stamps.json").read_text()) if (base / "stamps.json").exists() else {}
    for p in s["pieces"]:
        f = base / texture_path(p["id"])
        if not f.exists():
            faults.append(f"{p['id']}: missing {f}"); continue
        raw = f.read_bytes()
        if raw[:4] != b"DDS ":
            faults.append(f"{p['id']}: not a DDS"); continue
        h, w, mips = (int.from_bytes(raw[o:o + 4], "little") for o in (12, 16, 28))
        if mips != max(w, h).bit_length():
            faults.append(f"{p['id']}: {mips} mips, {max(w, h).bit_length()} owed")
        im = decode(raw); im = im if isinstance(im, Image.Image) else Image.fromarray(im)
        box = (stamps.get(p["id"]) or {}).get("box") or p.get("box")
        if not box:
            faults.append(f"{p['id']}: no box in the stamps (rebuild)"); continue
        mark, plain, ratio = emblem_contrast(im, box)
        if ratio is None or ratio < 1.5:
            faults.append(f"{p['id']}: the emblem does not stand out of the cloth (contrast {ratio})")
        print(f"{p['id']:20} {w}x{h} mips {mips}  emblem contrast {mark:.0f} against plain cloth {plain:.0f}"
              f" ({ratio:.1f} times)" if ratio else f"{p['id']}: unmeasured")
    return faults



PLAIN_FLOOR = 8.0   # the least the cloth is taken to vary: a mark a few shades off a smooth cloth is still faint


def emblem_contrast(im, box) -> tuple[float | None, float | None, float | None]:
    """How far the emblem stands out of the cloth round it, as a walker sees it: with the weave blurred away, how far
    the emblem's strongest strokes (the 95th percentile inside its box) lie from the cloth's own level (the median of
    its surround: a ring as wide as half the box on each side), against how much that cloth itself varies (the middle
    half of the surround's values, so a trim, a seam or a pattern that crosses part of the ring does not count as the
    cloth), never taken as under PLAIN_FLOOR. A cloth cut from an atlas (the Xanmeer banner's) is read in its own surround, never in its neighbours'
    pieces of the sheet. -> (mark, plain, mark / plain); Nones when the box holds too little cloth."""
    import numpy as np
    from scipy.ndimage import gaussian_filter
    lum = gaussian_filter(np.asarray(im.convert("L"), float), 4)
    H, W = lum.shape
    x0, y0, x1, y1 = int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)
    alpha = np.asarray(im.getchannel("A")) >= 128 if "A" in im.getbands() else np.ones((H, W), bool)
    mx, my = max(2, (x1 - x0) // 2), max(2, (y1 - y0) // 2)
    X0, Y0, X1, Y1 = max(0, x0 - mx), max(0, y0 - my), min(W, x1 + mx), min(H, y1 + my)
    ring = np.zeros((H, W), bool)
    ring[Y0:Y1, X0:X1] = True
    ring[y0:y1, x0:x1] = False
    ring &= alpha
    inside = alpha[y0:y1, x0:x1]
    if inside.mean() < 0.5 or ring.sum() < 50:
        return None, None, None
    level = float(np.median(lum[ring]))
    mark = float(np.percentile(np.abs(lum[y0:y1, x0:x1][inside] - level), 95))
    q1, q3 = np.percentile(lum[ring], [25, 75])
    plain = float(q3 - q1)
    return mark, plain, round(mark / max(plain, PLAIN_FLOOR), 2)

def render(outdir: Path, root: Path | None = None) -> dict:
    """Look at the final files: each banner's DDS drawn on its held model (tools/newart/held.py), captured face-on and
    from a standing eye at 2, 8 and 30 m beside the game's red banner (tools/newart/distances.py), as
    `outdir/banners-final.png`; and the nine cloths side by side as `outdir/fit-sheet.png`. Runs in the art
    environment (out/newart/.venv: trimesh, playwright)."""
    from PIL import Image
    from tools.places.assets.dds import decode
    from tools.newart.held import held
    from tools.newart.distances import capture
    from tools.places.assets.resolve import norm
    outdir.mkdir(parents=True, exist_ok=True); rows, cloths = [], []
    for p in spec()["pieces"]:
        im = decode((folder(root) / texture_path(p["id"])).read_bytes())
        im = im if isinstance(im, Image.Image) else Image.fromarray(im)
        png = outdir / f"{p['id']}.final.png"; im.save(png); cloths.append(im.convert("RGBA"))
        rows.append((p["id"], held(norm(p["model"], "meshes"), str(outdir / f"{p['id']}.final.glb"), 2048, override={p["texture_key"]: png})
                     and str(outdir / f"{p['id']}.final.glb")))
    ref = str(outdir / "ref-banner.glb"); held(norm("meshes/clutter/banners/genericbannerred01.nif", "meshes"), ref)
    title = capture(ref, str(outdir / "banners-final.png"), rows)
    w, h = 210, 420; sheet = Image.new("RGB", (w * len(cloths) + 8 * (len(cloths) + 1), h + 16), (64, 66, 70))
    for i, c in enumerate(cloths):
        tile = Image.new("RGBA", (w, h), (150, 166, 182, 255)); c = c.resize((w, h), Image.LANCZOS)
        c.putalpha(c.getchannel("A").point(lambda v: 255 if v >= 128 else 0)); tile.alpha_composite(c)
        sheet.paste(tile.convert("RGB"), (8 + i * (w + 8), 8))
    sheet.save(outdir / "fit-sheet.png")
    return {"capture": title, "sheet": str(outdir / "fit-sheet.png")}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.newart.banners")
    ap.add_argument("verb", choices=("build", "check", "render", "list"))
    ap.add_argument("--out", type=Path, default=Path.home() / "skyrim-argonia" / "out" / "newart" / "faction-emblems" / "final")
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
    for p in spec()["pieces"]:
        f = folder(a.root) / texture_path(p["id"])
        print(f"{'present' if f.exists() else 'missing':8} {p['edid']:28} {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
