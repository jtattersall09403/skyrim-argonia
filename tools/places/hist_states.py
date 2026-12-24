"""The Hist's sick and dead looks: texture sets of ours derived from the Hist's own textures, made on the machine.

The Hist (King of the Murkmire's HistTree01 and HistTree04, textures of Skyfall's Sleeping Hist Tree Overhaul) has one
look, the living tree's. A sick Hist and a dead Hist are shown the way Skyrim shows the Eldergleam and the Gildergreen
dead and alive: a second static of the same model whose alternate textures (MODS) point at other texture sets, swapped
in by an enable parent (tools/places/own_bases.py: the statics and texture sets; place-story: the states). This module
makes those textures from the player's own copy of the Hist's (decision 0014: derived files are made on the machine,
never shipped or committed):

  sick bark    the brown bark greyed and drained, blotched with black weeping lesions ringed in sickly yellow,
               dark sap streaking down from each
  sick leaves  the dark green crown yellowed and browned leaf by leaf, and thinned: about half the leaves cut away
               by the crown's own alpha test
  sick vines   the vines browned and thinned the same way
  dead bark    the bark bleached to a pale bone grey, its cracks black
  dead vines   the vines dried to a pale straw and mostly gone

Every look is a pure function of the source image and a fixed seed (the `PARAMS` below), so the same source makes the
same bytes. The outputs are uncompressed BGRA DDS files with their mip chain under
`<derived>/argonia-hist-states/textures/argonia/hist/` (`ARGONIA_DERIVED`, default ~/.argonia/derived), the folder
the asset resolver lays over every mod (as stack.ps1 lays ours\\derived-NewWorld\\<name> over the profile in game) and
places_deploy.sh sends to the play machine.

  python -m tools.places.hist_states build [--force]   make what is missing or stale (a stamp keys source + params)
  python -m tools.places.hist_states list              the outputs and their state
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

VERSION = 1   # part of the stamp, with this file's own bytes, so a change to any look remakes the outputs
FOLDER = "argonia-hist-states"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
SRC = "textures/skyfall/sleeping tree overhaul/"
OUT = "textures/argonia/hist/"
RICE = "textures/argonia/saltrice/"
SIZE = 1024   # the outputs' side: the bark's 2048 halved (the game mips it further; the studio asks for 512)

# output data path -> (source data path, look, seed)
PARAMS = {
    OUT + "sick_bark.dds": (SRC + "crackedbark.dds", "sick_bark", 11),
    OUT + "sick_leaves.dds": (SRC + "cluste_col.dds", "sick_leaves", 12),
    OUT + "sick_vines.dds": (SRC + "vinesb_col.dds", "sick_vines", 13),
    OUT + "dead_bark.dds": (SRC + "crackedbark.dds", "dead_bark", 14),
    OUT + "dead_vines.dds": (SRC + "vinesb_col.dds", "dead_vines", 15),
    # white saltrice (own_bases.WHITE_RICE_PLANT): the held saltrice's leaf and ear, grown with no sun
    RICE + "white_leaf.dds": ("textures/morrowind/pancake/plants/kreshweed_saltrice.dds", "white_rice", 16),
    RICE + "white_ear.dds": ("textures/creationclub/bgssse037/clutter/ingredients/saltrice_d.dds", "white_rice", 17),
}


# ---- noise (tileable, so a tiled bark stays seamless)

def noise(size: int, cells: int, seed: int) -> np.ndarray:
    """Smooth value noise in 0..1 over a size x size tile that wraps, `cells` random values across it."""
    g = np.random.default_rng(seed).random((cells, cells)).astype(np.float32)
    big = np.tile(g, (3, 3))
    im = Image.fromarray(big, "F").resize((size * 3, size * 3), Image.Resampling.BICUBIC)
    return np.asarray(im, np.float32)[size:2 * size, size:2 * size]


def fbm(size: int, seed: int, base: int = 4, octaves: int = 4) -> np.ndarray:
    out, amp, tot = np.zeros((size, size), np.float32), 1.0, 0.0
    for o in range(octaves):
        out += amp * noise(size, base * 2 ** o, seed * 31 + o)
        tot += amp
        amp *= 0.5
    out /= tot
    return (out - out.min()) / max(1e-6, float(out.max() - out.min()))


def smooth(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a: np.ndarray, b, t: np.ndarray) -> np.ndarray:
    return a * (1 - t[..., None]) + np.asarray(b, np.float32) * t[..., None]


def lum(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def drip(mask: np.ndarray, length: int, decay: float = 0.93) -> np.ndarray:
    """Streaks running down from a mask (image rows grow downward; a bark's UV v runs up the trunk in these meshes,
    so the streak is drawn toward +v, which wraps like the tile)."""
    out = mask.copy()
    cur = mask.copy()
    for _ in range(length):
        cur = np.roll(cur, -1, axis=0) * decay
        out = np.maximum(out, cur)
    return out


# ---- the looks (rgba float 0..255 in, rgba float out)

def sick_bark(img: np.ndarray, seed: int) -> np.ndarray:
    n = img.shape[0]
    rgb, a = img[..., :3], img[..., 3]
    l = lum(rgb)
    grey = np.stack([l * 0.92 + 28, l * 0.95 + 30, l * 0.86 + 22], -1)       # drained ash grey, a little green
    m = fbm(n, seed, base=8)
    lesion = smooth(m, 0.67, 0.71)                                         # blotches over about a quarter of the bark
    rim = smooth(m, 0.61, 0.67) * (1 - lesion)                             # a sickly yellow ring round each
    runs = smooth(np.tile(noise(n, 48, seed + 3)[:1], (n, 1)), 0.55, 0.7)  # narrow vertical runs, not a smear
    weep = drip(lesion * runs, max(4, n // 8), 0.985) * (1 - lesion)       # dark sap running down from each
    fine = fbm(n, seed + 7, base=24, octaves=2)
    grain = (l / max(1.0, float(l.mean())))[..., None]                     # the bark's own cracks kept in the rot
    out = mix(grey, [150, 140, 52], rim * 0.85)
    out = mix(out, np.clip(np.float32([40, 30, 24]) * grain, 0, 255), np.clip(weep * 0.85, 0, 1))
    out = mix(out, np.clip(np.float32([24, 16, 14]) * grain, 0, 255), lesion)
    out = mix(out, [170, 176, 96], smooth(fine, 0.82, 0.93) * lesion * 0.45)  # a wet glint in the lesions
    return np.concatenate([out, a[..., None]], -1)


def _thin(a: np.ndarray, seed: int, keep: float) -> np.ndarray:
    """Cut a crown's alpha away in leaf-sized patches: `keep` of it stays above the alpha test."""
    n = a.shape[0]
    m = fbm(n, seed, base=16, octaves=2)
    return a * (m < np.quantile(m, keep))


def sick_leaves(img: np.ndarray, seed: int) -> np.ndarray:
    n = img.shape[0]
    l = lum(img[..., :3]) / 255.0
    v = fbm(n, seed, base=12, octaves=2)
    yellow = np.stack([200 + 55 * l, 165 + 60 * l, 25 + 30 * l], -1)        # sickly bright yellow, read from afar
    brown = np.stack([150 + 50 * l, 70 + 40 * l, 20 + 20 * l], -1)           # rust brown
    out = mix(yellow, brown, smooth(v, 0.35, 0.65))
    a = _thin(img[..., 3], seed + 1, 0.45)
    return np.concatenate([out, a[..., None]], -1)


def sick_vines(img: np.ndarray, seed: int) -> np.ndarray:
    l = lum(img[..., :3]) / 255.0
    out = np.stack([80 + 90 * l, 60 + 60 * l, 25 + 25 * l], -1)
    return np.concatenate([out, _thin(img[..., 3], seed, 0.55)[..., None]], -1)


def dead_bark(img: np.ndarray, seed: int) -> np.ndarray:
    n = img.shape[0]
    l = lum(img[..., :3])
    t = np.clip((l - 20) / 90, 0, 1)
    bone = np.stack([60 + 150 * t, 58 + 146 * t, 54 + 136 * t], -1)          # bleached deadwood, black cracks
    m = fbm(n, seed, base=6)
    out = mix(bone, [40, 38, 36], smooth(m, 0.72, 0.80) * 0.6)              # scorched patches
    return np.concatenate([out, img[..., 3:4]], -1)


def dead_vines(img: np.ndarray, seed: int) -> np.ndarray:
    l = lum(img[..., :3]) / 255.0
    out = np.stack([150 + 70 * l, 135 + 65 * l, 95 + 50 * l], -1)
    return np.concatenate([out, _thin(img[..., 3], seed, 0.25)[..., None]], -1)


def white_rice(img: np.ndarray, seed: int) -> np.ndarray:
    """A plant that never saw the sun: its green drained to ivory, a breath of green left in the shadows, its veins
    and its alpha kept."""
    l = lum(img[..., :3])
    t = np.clip(l / max(1.0, float(np.quantile(l[img[..., 3] > 64], 0.95)) if (img[..., 3] > 64).any() else 255.0), 0, 1)
    out = np.stack([92 + 146 * t, 98 + 138 * t, 82 + 138 * t], -1)
    return np.concatenate([out, img[..., 3:4]], -1)


LOOKS = {"white_rice": white_rice, "sick_bark": sick_bark, "sick_leaves": sick_leaves, "sick_vines": sick_vines,
         "dead_bark": dead_bark, "dead_vines": dead_vines}


def make(img: Image.Image, look: str, seed: int, size: int = SIZE) -> Image.Image:
    """One look of one source image at `size`: deterministic for the same input."""
    im = img.convert("RGBA")
    if im.size != (size, size):
        im = im.resize((size, size), Image.Resampling.BOX)
    a = np.asarray(im, np.float32)
    out = LOOKS[look](a, seed)
    return Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8), "RGBA")


# ---- DDS: uncompressed 32-bit BGRA with its mip chain (the game and Pillow both read it)

def dds(im: Image.Image) -> bytes:
    im = im.convert("RGBA")
    w, h = im.size
    levels, body, cur = 0, [], im
    while True:
        r, g, b, a = cur.split()
        body.append(Image.merge("RGBA", (b, g, r, a)).tobytes())
        levels += 1
        if cur.size == (1, 1):
            break
        cur = cur.resize((max(1, cur.size[0] // 2), max(1, cur.size[1] // 2)), Image.Resampling.BOX)
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | 0x20000            # caps, height, width, pitch, pixelformat, mipmapcount
    pf = struct.pack("<II4sIIIII", 32, 0x41, b"\0\0\0\0", 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    head = struct.pack("<4sIIIIIII", b"DDS ", 124, flags, h, w, w * 4, 0, levels) + b"\0" * 44 + pf + \
        struct.pack("<IIIII", 0x1000 | 0x400000 | 0x8, 0, 0, 0, 0)
    return head + b"".join(body)


# ---- build

def folder(root: Path | None = None) -> Path:
    return Path(root or DERIVED) / FOLDER


def _read(resolver, path: str) -> bytes | None:
    from tools.places.assets.resolve import norm
    return resolver.read(norm(path, "textures"))


def stamp_of(src: bytes, out: str) -> str:
    src_path, look, seed = PARAMS[out]
    me = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return hashlib.sha256(src + json.dumps([VERSION, me, out, src_path, look, seed, SIZE]).encode()).hexdigest()[:16]


def build(root: Path | None = None, resolver=None, force: bool = False) -> dict:
    """Make every output that is missing or stale. Returns {out: 'made' | 'kept' | 'no source'}."""
    from tools.places.assets import dds as ddsread
    if resolver is None:
        from tools.places.assets.resolve import Resolver
        resolver = Resolver(derived=None)   # the sources as the mods lay them, never our own outputs
    base = folder(root)
    stamps_p = base / "stamps.json"
    stamps = json.loads(stamps_p.read_text()) if stamps_p.exists() else {}
    res, cache = {}, {}
    for out, (src, look, seed) in PARAMS.items():
        if src not in cache:
            cache[src] = _read(resolver, src)
        raw = cache[src]
        if raw is None:
            res[out] = "no source"
            continue
        st = stamp_of(raw, out)
        f = base / out
        if not force and f.exists() and stamps.get(out) == st:
            res[out] = "kept"
            continue
        data = dds(make(ddsread.decode(raw), look, seed))
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, f)
        stamps[out] = st
        res[out] = "made"
    base.mkdir(parents=True, exist_ok=True)
    stamps_p.write_text(json.dumps(stamps, indent=1, sort_keys=True))
    return res


_ensured: dict = {}


def ensure() -> bool:
    """Build once per process when an output is asked for and missing (the asset resolver calls this); True when it
    made something."""
    if _ensured.get("done"):
        return False
    _ensured["done"] = True
    if all((folder() / o).exists() for o in PARAMS):
        return False
    try:
        return "made" in build().values()
    except Exception as e:   # a missing source: the studio draws its stand-in and says so
        print(f"hist_states: {type(e).__name__}: {e}"[:300], file=sys.stderr)
        return False


def png(im: Image.Image) -> bytes:
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.hist_states")
    ap.add_argument("verb", choices=("build", "list"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--root", type=Path)
    a = ap.parse_args(argv)
    if a.verb == "build":
        r = build(a.root, force=a.force)
        for k, v in r.items():
            print(f"{v:9} {k}")
        return 1 if "no source" in r.values() else 0
    for o in PARAMS:
        f = folder(a.root) / o
        print(f"{'present' if f.exists() else 'missing':8} {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
