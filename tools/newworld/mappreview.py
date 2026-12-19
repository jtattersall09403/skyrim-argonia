"""Off-game preview of the in-game world map of ArgoniaBlackMarsh, to iterate map weather values without the game.

    python -m tools.newworld.mappreview --params P.json --height H [--window x0 y0 x1 y1] [--trees] --out x.png
    python -m tools.newworld.mappreview --compare A.json B.json --height H --out x.png

How the picture is made (all distances are game units, 1/70 m; a cell is 4096 units):
1. Ground colour: what xLODGen bakes into the LOD32 ground texture, per LAND vertex: the blend of its paint layers
   (out/newworld/plugin/tex/cy+NNN.bin; format in tools/newworld/world/texture.py: per quadrant n, 6 material indexes,
   5 x 289 opacities; alpha layer k composites over what is below it) times each material's mean diffuse colour (the
   top mip of the diffuse DDS, from a mod folder's loose textures or Skyrim's BSAs; cached in
   out/newworld/map/preview/materials_colour.json).
2. Light: Lambert from the heightmap's normals: ground * (ambient*amb_k + sunlight*sun_k*max(0, n.l)) with the map
   weather's WTHR 0A6858 day colours (params `sunlight`, `ambient`; sun direction and weights are `sun_dir`, `amb_k`,
   `sun_k`, a stand-in for the engine's terrain shader).
3. Camera: pitch 50 degrees (atmosphere_cs.MAP_CAMERA), height `--height` units over the window's centre, perspective
   with the horizontal field of view fitted to the window (capped at 100 degrees); per pixel the ray's path length L to
   the ground. Above the horizon is the haze colour.
4. Haze as atmosphere_cs.map_settings builds it: transmittance T = 2^(-(density/1000) L); haze colour = Fog
   Inscattering Color + Original Fog Color Amount x the weather's fog far colour, clamped; colour = ground*T + haze*(1-T).
5. Image space (the map weather's IMSP cinematic block): applied as saturation (lerp from luma), tint (lerp toward
   the tint colour by its amount), brightness (multiply), contrast (about `contrast_pivot`, 0.5). No documented formula
   source was found on this machine; this order is a stand-in, so values are for choosing between looks, not exact.
6. Objects: marks for the refs that reach LOD16 (out/newworld/plugin/map/lodplan.json rows with lod16 true, positions
   from the places plugin, else none); `--trees` draws tree dots at LOD16 from the flora refs (bases of mech 'tree'),
   leafy green against bare (leafless/leefless/dead/dry/twig/trunk) to preview an 'Ultra tree LOD'.
Water: heightmap at or under the water level, a dark colour lit by ambient only.

7. Roads: `--tex 256` samples the ground at the LOD32 texture's texel (a cell is 32 texels a side of 8, 512 units), so
   a road narrower than a texel is averaged into the ground around it as xLODGen's bake does; `--roads` applies
   tools/newworld/maproads.py, the pass the world-lod run puts over the LOD32 textures, at that texel size.

What it cannot show: the game's tonemapping and HDR, clouds, the exact terrain and fog shader (the Community Shaders
blend), per-texel detail of the LOD32 texture (mean colours only), the look of billboards, and any lighting of the
game weathers. It is a way to pick values; one game still confirms them.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("/home/ubuntu/skyrim-argonia/out")
NW = OUT / "newworld"
CACHE = NW / "map/preview/materials_colour.json"
MODS = Path.home() / ".argonia/stack/MO2/mods"
DATA = Path.home() / "games/skyrimse/Data"
CELL = 4096.0
QUAD = 17 * 17
QBYTES = 1 + 6 + 5 * QUAD
BARE = ("leafless", "leefless", "dead", "dry", "twig", "trunk")
WATER_RGB = (0.07, 0.13, 0.15)
DEFAULT = {
    "sunlight": [239, 195, 166], "ambient": [202, 210, 210], "fog_far": [194, 233, 252],
    "sun_dir": [-0.45, -0.45, 0.77], "amb_k": 0.45, "sun_k": 0.75, "relief": 1.0, "contrast_pivot": 0.5,
    "cs": {"density": 0.00298, "inscatter": [0.80, 0.74, 0.50], "original_fog_amount": 0.25},
    "imgs": {"saturation": 1.425, "brightness": 0.95, "contrast": 1.45, "tint_amount": 0.65,
             "tint_rgb": [179, 170, 155]},
}


def load_params(path: str | Path | None) -> dict:
    p = json.loads(json.dumps(DEFAULT))
    if path:
        for k, v in json.loads(Path(path).read_text()).items():
            if k.startswith("_"):
                continue
            p[k].update(v) if isinstance(v, dict) and isinstance(p.get(k), dict) else p.__setitem__(k, v)
    return p


# ---- ground colour -----------------------------------------------------------------------------------------------

def mean_colour(dds: bytes) -> list[float]:
    """Mean linear-in-file RGB (0..1) of a DDS's top mip."""
    import io

    from PIL import Image
    im = Image.open(io.BytesIO(dds)).convert("RGB")
    im.draft("RGB", (64, 64))
    return [round(float(c) / 255, 4) for c in np.asarray(im, dtype=np.float64).reshape(-1, 3).mean(0)]


def _loose_index() -> dict[str, Path]:
    idx: dict[str, Path] = {}
    for mod in sorted(MODS.iterdir()) if MODS.exists() else []:
        tex = mod / "textures"
        if tex.is_dir():
            for dp, _, fs in os.walk(tex):
                for f in fs:
                    if f.lower().endswith(".dds"):
                        idx[str(Path(dp, f).relative_to(mod)).replace("/", "\\").lower()] = Path(dp, f)
    return idx


def material_colours(materials: list[dict], cache: Path = CACHE) -> dict[str, list[float]]:
    """diffuse path -> mean colour; found loose in a mod folder, else in a BSA of the game's Data; cached."""
    have = json.loads(cache.read_text()) if cache.exists() else {}
    need = [m["diffuse"] for m in materials if m.get("diffuse") and m["diffuse"] not in have]
    if need:
        sys.path.insert(0, str(ROOT / "infra/gpu-box"))
        import bsa
        loose, bsas = _loose_index(), sorted(DATA.glob("*.bsa"))
        for d in need:
            rel = "textures\\" + d.replace("/", "\\").lstrip("\\")
            data = loose[rel.lower()].read_bytes() if rel.lower() in loose else None
            for b in ([] if data else bsas):
                try:
                    data = bsa.read_file(str(b), rel)
                    break
                except Exception:
                    continue
            have[d] = mean_colour(data) if data else None
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(have, indent=0))
    return have


def quadrant_colours(blob: bytes, palette: np.ndarray) -> np.ndarray:
    """One quadrant's 17 x 17 x 3 vertex colours: base material, then each alpha layer composited over it."""
    n = blob[0]
    mats = np.frombuffer(blob, np.uint8, 6, 1)
    alpha = np.frombuffer(blob, np.uint8, 5 * QUAD, 7).reshape(5, 17, 17) / 255.0
    col = np.broadcast_to(palette[mats[0]], (17, 17, 3)).copy()
    for k in range(1, n):
        a = alpha[k - 1][..., None]
        col = col * (1 - a) + palette[mats[k]] * a
    return col


def cell_colours(shard: bytes, cells: int, palette: np.ndarray, per: int) -> np.ndarray:
    """A row of cells -> [per, cells*per, 3] (north row first) at `per` samples a cell (per divides 32)."""
    out = np.zeros((per, cells * per, 3))
    f = 32 // per
    for c in range(cells):
        q = [quadrant_colours(shard[(c * 4 + i) * QBYTES:(c * 4 + i + 1) * QBYTES], palette) for i in range(4)]
        # quadrants BL, BR, TL, TR; vertex [y from the south][x]; 16 vertices a side kept from each
        bot = np.concatenate([q[0][:16, :16], q[1][:16, :16]], 1)
        top = np.concatenate([q[2][:16, :16], q[3][:16, :16]], 1)
        cell = np.concatenate([bot, top], 0)[::-1]          # north first
        out[:, c * per:(c + 1) * per] = cell.reshape(per, f, per, f, 3).mean((1, 3))
    return out


def ground_grid(per: int, tex: Path = NW / "plugin/tex", rows: tuple[int, int] | None = None) -> tuple:
    man = json.loads((NW / "plugin/land/manifest.json").read_text())["grid"]
    mats = json.loads((tex / "materials.json").read_text())
    cols = material_colours(mats)
    palette = np.full((256, 3), 0.4)
    for m in mats:
        if cols.get(m["diffuse"]):
            palette[m["index"]] = cols[m["diffuse"]]
    top, bot = man["cy_top"], man["cy_bottom"]
    lo, hi = rows or (bot, top)
    img = [cell_colours((tex / f"cy{cy:+04d}.bin").read_bytes(), man["cells_x"], palette, per)
           for cy in range(min(hi, top), max(lo, bot) - 1, -1)]
    return np.concatenate(img, 0), man, min(hi, top)


# ---- the picture -------------------------------------------------------------------------------------------------

def clamp(a):
    return np.clip(a, 0.0, 1.0)


def haze_colour(p: dict) -> np.ndarray:
    cs = p["cs"]
    return clamp(np.array(cs["inscatter"][:3]) + cs["original_fog_amount"] * np.array(p["fog_far"]) / 255.0)


def transmittance(p: dict, length) -> np.ndarray:
    return 2.0 ** (-(p["cs"]["density"] / 1000.0) * np.asarray(length))


def image_space(c: np.ndarray, im: dict, pivot: float = 0.5) -> np.ndarray:
    luma = (c * np.array([0.299, 0.587, 0.114])).sum(-1, keepdims=True)
    c = luma + (c - luma) * im["saturation"]
    t = np.array(im["tint_rgb"]) / 255.0
    c = c + (t - c) * im["tint_amount"]
    c = c * im["brightness"]
    return clamp(pivot + (c - pivot) * im["contrast"])


def shade(ground: np.ndarray, normal_z: np.ndarray, nl: np.ndarray, p: dict, water: np.ndarray) -> np.ndarray:
    lit = (np.array(p["ambient"]) / 255.0 * p["amb_k"] + np.array(p["sunlight"]) / 255.0 * p["sun_k"] * nl[..., None])
    land = ground * lit
    wat = np.array(WATER_RGB) * (np.array(p["ambient"]) / 255.0 * p["amb_k"] * 2)
    return np.where(water[..., None], wat, land)


def compose(ground_lit: np.ndarray, length: np.ndarray, p: dict, sky: np.ndarray | None = None) -> np.ndarray:
    """Haze then image space; `sky` pixels (no ground) are the haze colour."""
    t = transmittance(p, length)[..., None]
    h = haze_colour(p)
    c = ground_lit * t + h * (1 - t)
    if sky is not None:
        c = np.where(sky[..., None], h, c)
    return image_space(c, p["imgs"], p.get("contrast_pivot", 0.5))


def heights(per: int, man: dict, top: int) -> np.ndarray:
    hm = np.load(NW / "terrain/heightmap.npy", mmap_mode="r")
    f = 32 // per
    h = np.asarray(hm[:man["cells_y"] * 32 + 0, :man["cells_x"] * 32]).astype(np.float32)
    h = h.reshape(man["cells_y"] * per, f, man["cells_x"] * per, f).mean((1, 3))
    return h


def normals_nl(h: np.ndarray, spacing: float, p: dict) -> np.ndarray:
    gy, gx = np.gradient(h * p["relief"], spacing)       # rows run north to south
    n = np.stack([-gx, gy, np.ones_like(h)], -1)         # x east, y north (row axis flipped), z up
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    s = np.array(p["sun_dir"], float)
    s /= np.linalg.norm(s)
    return np.clip(n @ s, 0, 1)


def render_view(ground, h, water_level, p, height, window, size, per, origin, marks=(), trees=()):
    """Ray-trace the tilted camera. ground, h: [rows, cols] grids, north row first, `per` samples a cell, whose
    north-west corner is `origin` (x, y units)."""
    x0, y0, x1, y1 = [v * CELL for v in window]          # cells -> units, window = (west, south, east, north)
    wd, ht = size
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pitch = math.radians(50.0)
    cam = np.array([cx, cy - height / math.tan(pitch), height])
    fwd = np.array([0, math.cos(pitch), -math.sin(pitch)])
    right = np.array([1.0, 0, 0])
    up = np.cross(right, fwd)
    dist = height / math.sin(pitch)
    hfov = min(math.radians(100), 2 * math.atan((x1 - x0) / 2 / dist))
    tx = math.tan(hfov / 2)
    u = (np.arange(wd) + 0.5) / wd * 2 - 1
    v = 1 - (np.arange(ht) + 0.5) / ht * 2
    uu, vv = np.meshgrid(u * tx, v * tx * ht / wd)
    d = fwd + uu[..., None] * right + vv[..., None] * up
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    t = np.where(d[..., 2] < -1e-6, -cam[2] / d[..., 2], np.inf)
    sp = CELL / per
    for _ in range(3):                                    # settle on the heightmap's surface
        px, py = cam[0] + d[..., 0] * t, cam[1] + d[..., 1] * t
        gi = np.clip(((origin[1] - py) / sp).astype(int), 0, h.shape[0] - 1)
        gj = np.clip(((px - origin[0]) / sp).astype(int), 0, h.shape[1] - 1)
        z = np.maximum(h[gi, gj], water_level)
        t = np.where(np.isfinite(t), (z - cam[2]) / d[..., 2], t)
    px, py = cam[0] + d[..., 0] * t, cam[1] + d[..., 1] * t
    gi, gj = (origin[1] - py) / sp, (px - origin[0]) / sp
    inside = np.isfinite(t) & (gi >= 0) & (gj >= 0) & (gi < h.shape[0]) & (gj < h.shape[1]) \
        & (px >= x0) & (px <= x1) & (py >= y0) & (py <= y1)
    gi = np.clip(gi.astype(int), 0, h.shape[0] - 1)
    gj = np.clip(gj.astype(int), 0, h.shape[1] - 1)
    nl = normals_nl(h, sp, p)
    lit = shade(ground, None, nl, p, h <= water_level)
    img = compose(lit[gi, gj], np.where(np.isfinite(t), t, 0.0), p, sky=~inside)
    for pts, rgb, rad in ((trees, None, 1), (marks, (1.0, 0.1, 0.1), 3)):
        for x, y, z, col in pts:
            dv = np.array([x, y, z]) - cam
            fw = dv @ fwd
            if fw <= 0:
                continue
            a, b = (dv @ right) / fw / tx, (dv @ up) / fw / (tx * ht / wd)
            ix, iy = int((a + 1) / 2 * wd), int((1 - b) / 2 * ht)
            if 0 <= ix < wd and 0 <= iy < ht and x0 <= x <= x1 and y0 <= y <= y1:
                length = float(np.linalg.norm(dv))
                tt = float(transmittance(p, length))
                c = np.array(col if col is not None else rgb) * tt + haze_colour(p) * (1 - tt)
                img[max(0, iy - rad):iy + rad + 1, max(0, ix - rad):ix + rad + 1] = image_space(c, p["imgs"])
    return img


def lod16_marks() -> list[tuple]:
    plan = json.loads((NW / "plugin/map/lodplan.json").read_text())
    want = {b["edid"] for b in plan["bases"] if b.get("lod16")}
    esp = OUT / "places/plugin/ArgoniaNWPlaces.esp"
    out = []
    try:
        from tools.newworld.world import lodplan
        for r in lodplan.place_refs(esp):
            if r["edid"] in want:
                out.append((r["pos"][0], r["pos"][1], r["pos"][2], (1.0, 0.1, 0.1)))
    except Exception as e:                                # the places plugin is not built here
        print(f"lod16 marks: none ({e})", file=sys.stderr)
    return out


def tree_dots(h, per, origin, water_level) -> list[tuple]:
    plan = json.loads((NW / "plugin/map/lodplan.json").read_text())
    trees = {b["edid"] for b in plan["bases"] if b.get("mech") == "tree"}
    out = []
    for f in sorted((NW / "plugin/refs/flora").glob("cy*.jsonl")):
        for line in f.open():
            r = json.loads(line)
            if r["base"].split(":")[-1] in trees or r["base"].split(":")[-1].replace("ANW_", "") in trees:
                bare = any(w in r["base"].lower() for w in BARE)
                out.append((r["x"], r["y"], r["z"], (0.45, 0.4, 0.3) if bare else (0.12, 0.45, 0.12)))
    return out


def load_world(per: int) -> dict:
    ground, man, top = ground_grid(per)
    h = heights(per, man, top)
    rows = min(ground.shape[0], h.shape[0])
    ground, h = ground[:rows], h[:rows]
    origin = (man["origin_x"], man["origin_y"])
    return {"ground": ground, "h": h, "man": man, "origin": origin, "per": per, "water": man.get("water", 0.0)}


def with_roads(world: dict, ratio: float | None = None) -> dict:
    """The world with our road emphasis pass (tools/newworld/maproads.py) applied at the ground's texel size."""
    from tools.newworld import maproads
    cov = maproads.cover_grid(world["per"], world["man"])
    rows = min(cov.shape[0], world["ground"].shape[0])
    g = world["ground"].copy()
    g[:rows] = maproads.emphasise(g[:rows], cov[:rows], maproads.ROAD_RATIO if ratio is None else ratio)
    return {**world, "ground": g}


def preview(world: dict, params: dict, height: float, window=None, size=(1400, 900), trees=False) -> np.ndarray:
    man = world["man"]
    window = window or (man["cx0"], man["cy_bottom"], man["cx0"] + man["cells_x"], man["cy_top"] + 1)
    marks = lod16_marks()
    dots = tree_dots(world["h"], world["per"], world["origin"], world["water"]) if trees else ()
    return render_view(world["ground"], world["h"], world["water"], params, height, window, size, world["per"],
                       world["origin"], marks, dots)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--params")
    ap.add_argument("--compare", nargs=2, metavar=("A", "B"))
    ap.add_argument("--height", type=float, default=160000)
    ap.add_argument("--window", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"), help="cells, west south east north")
    ap.add_argument("--scale", type=int, default=4, help="samples a cell (divides 32)")
    ap.add_argument("--tex", type=int, help="the LOD32 ground texture's side in px: the ground is sampled at that texel "
                    "size (256 is Tamriel's: 8 samples a cell, 512 units), as the map draws it")
    ap.add_argument("--roads", action="store_true", help="apply our road emphasis pass (maproads.py)")
    ap.add_argument("--size", nargs=2, type=int, default=[1400, 900])
    ap.add_argument("--trees", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    from PIL import Image
    world = load_world(a.tex // 32 if a.tex else a.scale)
    if a.roads:
        world = with_roads(world)
    names = a.compare or [a.params]
    ims = [preview(world, load_params(n), a.height, a.window, tuple(a.size), a.trees) for n in names]
    img = np.concatenate(ims, 1) if len(ims) > 1 else ims[0]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((clamp(img) * 255 + 0.5).astype(np.uint8)).save(a.out)
    print(a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
