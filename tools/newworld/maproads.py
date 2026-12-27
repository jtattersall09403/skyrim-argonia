"""Road emphasis for the world map: our own pass over xLODGen's LOD32 ground textures.

    python -m tools.newworld.maproads apply <folder holding textures/terrain/<world>/> [--world argoniablackmarsh]
    python -m tools.newworld.maproads measure   # the numbers the settings below were chosen from

The map draws the ground at LOD32 (world-lod skill, section 1). Skyrim's LOD32 ground textures are 256 px for 32 cells
a side (512 units a texel), uncompressed with eight mips, and its roads show in them as lines one to three texels wide,
about a quarter darker than the ground beside (measured 2026-12-19 from textures/terrain/tamriel/tamriel.32.0.-32.dds
of Skyrim - Textures7.bsa). Our roads are ground paint and xLODGen's bake at that size averages a road 4 to 7 m wide
(280 to 480 units, under one texel) into the ground around it, so little is left. This pass reads each LOD32 texture,
works out from landcover/road.npy how much of every texel a road covers, and draws that share as a road that stands out from the
ground beside it (pale earth on dark ground, a darker line on light ground), then writes the texture back uncompressed with its mips (what Tamriel's are). It changes colours of a derived
file only; nothing it writes is committed.
"""
from __future__ import annotations

import argparse
import math
import re
import struct
from pathlib import Path

import numpy as np

OUT = Path("/home/ubuntu/skyrim-argonia/out")
NW = OUT / "newworld"
HALF_DM = {1: 34.5, 2: 20.0}      # road surface half width in decimetres, by class (roadpaint.HALF_M)
VERTEX = 128.0                    # units between ground vertices (road.npy's sample)
CELLS = 32                        # cells a LOD32 texture covers a side
# Skyrim's road against the ground beside it in the LOD32 texture, luminance ratio (measured, see the docstring).
SKYRIM_RATIO = 0.75
# Over light ground our pass darkens a road to this ratio of the ground beside it.
ROAD_RATIO = 0.6
ROAD_PALE = 2.2                   # and over dark ground, how much lighter than the ground beside it a road is drawn
PALE_LEAST = 0.36                 # the least luminance of such a road
DARK_GROUND = 0.36                # ground darker than this takes the pale road
EARTH = (0.80, 0.61, 0.45)        # the colour of dry trodden earth
GAIN = 1.0                        # share of the way to the ratio our roads are taken


def cover_for(road, cls, grid: dict, tx: int, ty: int, size: int) -> np.ndarray:
    """Share [0, 1] of each texel of the LOD32 texture whose south-west cell is (tx, ty) that a road surface covers,
    north row first; `road`, `cls` are landcover's road distance (dm) and class a vertex, laid as the land's."""
    f = CELLS * 32 // size                       # vertices a texel side
    i0 = (grid["cy_top"] - (ty + CELLS - 1)) * 32
    j0 = (tx - grid["cx0"]) * 32
    n = CELLS * 32
    on = np.zeros((n, n), bool)
    ia, ja = max(i0, 0), max(j0, 0)
    ib, jb = min(i0 + n, road.shape[0]), min(j0 + n, road.shape[1])
    if ib > ia and jb > ja:
        d = np.asarray(road[ia:ib, ja:jb])
        c = np.asarray(cls[ia:ib, ja:jb])
        half = np.where(c == 1, HALF_DM[1], np.where(c == 2, HALF_DM[2], -1.0))
        on[ia - i0:ib - i0, ja - j0:jb - j0] = d <= half
    return on.reshape(size, f, size, f).mean((1, 3))


def cover_grid(per: int, grid: dict, road=None, cls=None) -> np.ndarray:
    """The same share over the whole province at `per` texels a cell (north row first, the rows of mappreview's
    ground), for the off-game preview."""
    road = np.load(NW / "landcover/road.npy", mmap_mode="r") if road is None else road
    cls = np.load(NW / "landcover/roadcls.npy", mmap_mode="r") if cls is None else cls
    f = 32 // per
    h, w = grid["cells_y"] * 32, grid["cells_x"] * 32
    on = np.zeros((h, w), bool)
    for i in range(0, h, 1024):                    # a band at a time keeps the memory down
        d = np.asarray(road[i:min(i + 1024, h), :w])
        c = np.asarray(cls[i:min(i + 1024, h), :w])
        half = np.where(c == 1, HALF_DM[1], np.where(c == 2, HALF_DM[2], -1.0))
        on[i:i + d.shape[0]] = d <= half
    return on.reshape(h // f, f, w // f, f).mean((1, 3))


def box(a: np.ndarray, r: int) -> np.ndarray:
    """Mean over a (2r+1) square window, edges repeated (a separable running sum)."""
    k = 2 * r + 1
    for ax in (0, 1):
        p = np.pad(a, [(r, r) if i == ax else (0, 0) for i in range(a.ndim)], mode="edge")
        c = np.cumsum(p, axis=ax, dtype=np.float64)
        c = np.concatenate([np.zeros_like(np.take(c, [0], axis=ax)), c], axis=ax)
        a = (np.take(c, range(k, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - k), axis=ax)) / k
    return a


def emphasise(rgb: np.ndarray, cover: np.ndarray, ratio: float = ROAD_RATIO, gain: float = GAIN,
              radius: int = 3, pale: float = ROAD_PALE) -> np.ndarray:
    """rgb [h, w, 3] float 0..1 -> each road texel taken toward a road's tone by its road share: over dark ground the
    colour of dry trodden earth (EARTH) at `pale` times the luminance of the ground beside it, over light ground (DARK_GROUND and
    up) that ground at `ratio`, as Skyrim's is over its tundra. The ground beside is the mean of the texels within `radius`
    that no road covers. A road reads by standing out from its ground: Black Marsh's map ground is nearly as dark as a
    dark line, so the line there is pale."""
    lum = np.array([0.299, 0.587, 0.114])
    ground = (cover < 0.05).astype(np.float64)
    num, den = box(rgb * ground[..., None], radius), box(ground, radius)[..., None]
    ref = np.where(den > 1e-6, num / np.maximum(den, 1e-6), rgb)
    tone = ref @ lum
    earth = np.array(EARTH) / (np.array(EARTH) @ lum) * np.maximum(tone * pale, PALE_LEAST)[..., None]
    goal = np.where((tone < DARK_GROUND)[..., None], np.clip(earth, 0, 1), ref * ratio)
    # a road across half a texel already reads as a line, and it is drawn as wide as Skyrim's (one to three texels):
    # the texels beside it take what a 3 x 3 mean of the share gives them
    w = (np.maximum(np.clip(cover * 2.0, 0, 1), np.clip(box(cover, 1) * 3.0, 0, 1)) * gain)[..., None]
    return rgb * (1 - w) + goal * w


def read_dds(path: Path) -> np.ndarray:
    from PIL import Image
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), np.float32) / 255.0


def mips(a: np.ndarray) -> list[np.ndarray]:
    out = [a]
    while a.shape[0] > 2 and a.shape[1] > 2:        # 256 px gives eight levels, as Tamriel's
        a = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3))
        out.append(a)
    return out


def dds_bytes(rgb: np.ndarray) -> bytes:
    """Uncompressed 32-bit (B, G, R, x) with a full mip chain, the layout of Tamriel's LOD32 textures."""
    h, w = rgb.shape[:2]
    chain = mips(rgb)
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000 | 0x20000     # caps, height, width, pitch, pixel format, mip count
    head = b"DDS " + struct.pack("<7I", 124, flags, h, w, w * 4, 0, len(chain)) + bytes(44)
    head += struct.pack("<8I", 32, 0x40, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0)
    head += struct.pack("<5I", 0x401008, 0, 0, 0, 0)
    body = b""
    for m in chain:
        u = np.clip(m * 255 + 0.5, 0, 255).astype(np.uint8)
        px = np.zeros(u.shape[:2] + (4,), np.uint8)
        px[..., 0], px[..., 1], px[..., 2] = u[..., 2], u[..., 1], u[..., 0]
        body += px.tobytes()
    return head + body


def dds_mips(path: Path) -> int:
    return struct.unpack_from("<I", path.read_bytes()[:32], 28)[0]


def textures(folder: Path, world: str) -> list[tuple[Path, int, int]]:
    """The world's LOD32 ground textures under <folder>/textures/terrain (the folder and file names in whatever case the
    machine wrote them), as (path, south-west cell x, y)."""
    out = []
    base = folder / "textures" / "terrain"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        if d.name.lower() != world.lower():
            continue
        for p in sorted(d.iterdir()):
            m = re.fullmatch(rf"{re.escape(world)}\.32\.(-?\d+)\.(-?\d+)\.dds", p.name, re.I)
            if m:
                out.append((p, int(m[1]), int(m[2])))
    return out


def apply(folder: Path, world: str = "argoniablackmarsh", ratio: float = ROAD_RATIO, gain: float = GAIN,
          pale: float = ROAD_PALE) -> dict:
    import json
    grid = json.loads((NW / "plugin/land/manifest.json").read_text())["grid"]
    road = np.load(NW / "landcover/road.npy", mmap_mode="r")
    cls = np.load(NW / "landcover/roadcls.npy", mmap_mode="r")
    done = changed = 0
    for p, tx, ty in textures(folder, world):
        rgb = read_dds(p)
        cov = cover_for(road, cls, grid, tx, ty, rgb.shape[0])
        p.write_bytes(dds_bytes(emphasise(rgb, cov, ratio, gain, pale=pale)))
        done += 1
        changed += int(cov.any())
    return {"textures": done, "with_roads": changed}


def check(folder: Path, world: str = "argoniablackmarsh") -> list[str]:
    """Faults of the LOD32 textures under <folder>: none found, a size that is not square, or fewer mips than the
    size gives down to 2 px (Tamriel's 256 px have eight)."""
    found = textures(folder, world)
    faults = [] if found else [f"no LOD32 texture of {world} under {folder}"]
    for p, _, _ in found:
        d = p.read_bytes()[:32]
        h, w, mips = (struct.unpack_from("<I", d, o)[0] for o in (12, 16, 28))
        want = max(int(math.log2(min(h, w))), 1)
        if h != w or mips != want:
            faults.append(f"{p.name}: {w} x {h} px with {mips} mips (a square one with {want} wanted)")
    return faults


def settings_of(path: str | Path) -> dict:
    import json
    r = json.loads(Path(path).read_text())["roads"]
    return {"ratio": r["ratio"], "gain": r["gain"], "pale": r["pale"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("apply")
    a.add_argument("folder")
    a.add_argument("--world", default="argoniablackmarsh")
    a.add_argument("--settings", help="lod-settings.json: its roads section gives the ratio and gain")
    a.add_argument("--ratio", type=float, default=ROAD_RATIO)
    a.add_argument("--gain", type=float, default=GAIN)
    c = sub.add_parser("check")
    c.add_argument("folder")
    c.add_argument("--world", default="argoniablackmarsh")
    ns = ap.parse_args(argv)
    if ns.cmd == "check":
        faults = check(Path(ns.folder), ns.world)
        print("\n".join(faults) or "roads check: every LOD32 texture square with its full mips")
        return 1 if faults else 0
    kw = settings_of(ns.settings) if ns.settings else {"ratio": ns.ratio, "gain": ns.gain}
    print(apply(Path(ns.folder), ns.world, **kw))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
