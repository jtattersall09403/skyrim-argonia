"""Map markers in bone and obsidian: sheets, the line-share check and the redraw of glyphs that read as all line.

Our own vector glyphs live in newworld/art/map-markers/<Type>.svg (one white evenodd path, viewBox 0 0 1024 1024:
holes are the inner cut-outs). A marker is a glyph with an edge (the rim), drawn in two states as Skyrim draws them:
  discovered   : pale fill, dark edge
  undiscovered : dark fill, pale edge
Finishes: bone and obsidian only (owner, 2026-12-11).

Numbers (owner, #131 item 30: "Go with the 'between' edge thickness, but reduce the width of the glow/shadow"):
  Measured from the design page's own 'between' card (artifact aeccaa9e, card thin-edge/between, version
  1796985944-45e1), glyphs drawn in a 1024 box: rim stroke 64 wide, centred, so 32 beyond the glyph = 0.031;
  shadow stroke 176 (88 beyond) at opacity 0.7 blurred by stdDeviation 22.4, so 56 solid beyond the rim
  (0.055) plus a blur of sigma 0.022. ('Now', Skyrim's weight: stroke 128 = 0.0625; 'hairline': 24 = 0.012.)
  EDGE = 0.031, the page's 'between' rim.
  GLOW = 0.010 beyond the rim, against the page's 0.055 plus blur: narrower, as he asked.

Line share (the measure of "reads as line colour at map size"): rim-colour area / painted area on a mask
supersampled 8x, the glyph fitted to height H (24 and 32 px); the rim is the glyph grown by EDGE*H plus the glyph's
own holes (they show the rim colour). Skyrim's own share per counterpart is in mapmarkers_skyrim.json, measured from
SkyUI's mapmarkerart.swf.

  python -m tools.newart.mapmarkers check            # table; exit 1 when a glyph is over its limit
  python -m tools.newart.mapmarkers sheets [OUTDIR]  # PNG sheets at 24, 32 and 100 px (+ beside Skyrim's)
  python -m tools.newart.mapmarkers redraw SRCDIR    # redraw the glyphs over their limit into newworld/art/map-markers
  python -m tools.newart.mapmarkers thicken          # redraw glyphs whose solid core is under CORE_FLOOR
  python -m tools.newart.mapmarkers build            # SkyUI's own mapmarkerart.swf with our markers, into
                                                     # $ARGONIA_DERIVED/argonia-mapmarkers/interface/skyui/ (never committed),
                                                     # and the map's cursor beside it (tools/newart/mapcursor.py)
  python -m tools.newart.mapmarkers built [SWF]      # the built file read back as the map reads it: every type, both
                                                     # states, ours; exit 1 on any that is not
  python -m tools.newart.mapmarkers drawn OUTDIR     # the built file's markers drawn as the map shows them

Which file the map draws: SkyUI's interface/map.swf wins in our load order and imports MapMarkerArt from
interface/skyui/mapmarkerart.swf. Its MapMarker.as goes to frame markerType + 1, and 80 frames on while the place is
undiscovered; each frame places one sprite. The build gives that sprite three shapes, one over the other: the glow, the
rim (the glyph's outline grown by EDGE, no holes), the glyph; each a plain shape of one fill, as the file's own are,
fitted to the box of the marker it takes the place of. It is written here in Python (tools/ui_theme/swf.py) from
SkyUI's own file (MAPMARKERS_SWF, default ~/argonia-private/ui-extract/skyui/interface/skyui/mapmarkerart.swf). The
update puts it in the set of game files and lays it (places_deploy.sh, stack.ps1 copies it over the mods).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "newworld" / "art" / "map-markers"
SKY = Path(__file__).with_name("mapmarkers_skyrim.json")
DEFAULT_OUT = Path.home() / ".argonia/scratch/map131/markers/out"

EDGE = 0.031
GLOW = 0.010
CAP = 0.545  # the most line any counterpart of ours shows
FILL_FLOOR = 1 - 0.546  # Skyrim's lowest fill share across its types (1 - its highest line share, NordicRuin 0.546)
SS = 8
CORE_DEPTH = 0.03  # a glyph's solid core: the part of it deeper than this share of its larger side from its own edge
CORE_FLOOR = 0.60  # the least share of the glyph that is core: below it the glyph is strokes, which read as line at map size
HEIGHTS = (24, 32)
FINISHES = {  # pale, dark
    "bone": ((232, 223, 200), (43, 36, 26)),
    "obsidian": ((180, 185, 190), (20, 22, 26)),
}


def parse(svg: Path) -> list[list[tuple[float, float]]]:
    d = re.search(r' d="([^"]+)"', svg.read_text()).group(1)
    rings = []
    for sub in re.split(r"[Mm]", d):
        nums = [float(x) for x in re.findall(r"-?\d+\.?\d*", sub)]
        if len(nums) >= 6:
            rings.append(list(zip(nums[0::2], nums[1::2])))
    return rings


def raster(rings, height: int) -> np.ndarray:
    """Evenodd fill of the rings, fitted by the larger side of the bbox to `height` (as Skyrim's are in their box)."""
    pts = np.array([p for r in rings for p in r])
    x0, y0 = pts.min(0)
    x1, y1 = pts.max(0)
    s = (height - 1) / max(y1 - y0, x1 - x0)
    w = int(round((x1 - x0) * s)) + 1
    height = int(round((y1 - y0) * s)) + 1
    mask = np.zeros((height, w), bool)
    for r in rings:
        im = Image.new("1", (w, height), 0)
        ImageDraw.Draw(im).polygon([((x - x0) * s, (y - y0) * s) for x, y in r], fill=1)
        mask ^= np.asarray(im, bool)
    return mask


def share(mask: np.ndarray, edge: float = EDGE) -> float:
    h = max(mask.shape)
    holes = ndi.binary_fill_holes(mask) & ~mask
    outer = ndi.distance_transform_edt(~mask) <= edge * h
    rim = (outer & ~mask) | holes
    return rim.sum() / (rim.sum() + mask.sum())


def shares(rings, edge: float = EDGE) -> dict[int, float]:
    return {h: float(share(raster(rings, h * SS), edge)) for h in HEIGHTS}


def core_share(mask: np.ndarray) -> float:
    """Share of the glyph's pixels deeper than CORE_DEPTH from its own edge (thin strokes have none: they read as line)."""
    d = ndi.distance_transform_edt(mask)
    return float((d > CORE_DEPTH * max(mask.shape)).sum() / mask.sum())


def core(rings) -> float:
    return core_share(raster(rings, 24 * SS))


def limits() -> dict[str, dict]:
    return json.loads(SKY.read_text())["types"]


def check(art: Path = ART, edge: float = EDGE, out=sys.stdout) -> bool:
    ok = True
    lim = limits()
    print(f"edge {edge:.3f} of the glyph's larger side; limit = min(Skyrim counterpart, {CAP})", file=out)
    print(f"fill = 1 - line; fill floor {FILL_FLOOR:.3f} = Skyrim's lowest fill share across its types", file=out)
    print(f"{'type':20} {'line24':>6} {'line32':>6} {'fill24':>6} {'fill32':>6} {'skyF24':>6} {'skyF32':>6} {'core':>5}  verdict", file=out)
    for t, row in lim.items():
        f = art / f"{t}.svg"
        if not f.exists():
            print(f"{t:20} missing", file=out)
            ok = False
            continue
        s = shares(parse(f), edge)
        l24, l32 = min(row["share24"], CAP), min(row["share32"], CAP)
        good = s[24] <= l24 and s[32] <= l32 and 1 - s[24] >= FILL_FLOOR and 1 - s[32] >= FILL_FLOOR
        c = core(parse(f))
        good = good and c >= CORE_FLOOR
        ok &= good
        print(f"{t:20} {s[24]:6.3f} {s[32]:6.3f} {1 - s[24]:6.3f} {1 - s[32]:6.3f} {1 - row['share24']:6.3f} "
              f"{1 - row['share32']:6.3f} {c:5.2f}  {'ok' if good else 'OVER'}", file=out)
    return ok


# ---- drawing --------------------------------------------------------------------------------------------------

def marker_rgba(mask: np.ndarray, finish: str, discovered: bool, edge: float = EDGE, glow: float = GLOW) -> np.ndarray:
    """RGBA marker for a glyph mask (rows = glyph height); canvas has the edge and glow around it."""
    h = max(mask.shape)
    pad = int(np.ceil((edge + glow) * h)) + 2
    m = np.pad(mask, pad)
    holes = ndi.binary_fill_holes(m) & ~m
    dist = ndi.distance_transform_edt(~m)
    re_, gl = edge * h, glow * h
    rim = ((dist <= re_) & ~m) | holes
    pale, dark = (np.array(c, float) for c in FINISHES[finish])
    fillc, rimc = (pale, dark) if discovered else (dark, pale)
    out = np.zeros(m.shape + (4,), float)
    shade = np.linspace(1.10, 0.90, m.shape[0])[:, None]  # a sheen, so a finish is never one flat colour
    fillimg = np.clip(fillc[None, None, :] * shade[:, :, None], 0, 255)
    out[..., :3] = fillimg
    out[..., 3] = m
    out[rim, :3] = rimc
    out[rim, 3] = 1
    g = (~m) & ~rim & (dist <= re_ + gl)
    a = np.clip(1 - (dist - re_) / max(gl, 1e-6), 0, 1) * 0.45
    out[g, :3] = 0
    out[g, 3] = a[g]
    return out


def png(rgba: np.ndarray) -> Image.Image:
    rgba = rgba.copy()
    rgba[..., 3] *= 255
    return Image.fromarray(rgba.round().astype("uint8"), "RGBA")


def shrink(img: Image.Image, h: int) -> Image.Image:
    return img.resize((max(1, round(img.width * h / img.height)), h), Image.LANCZOS)


def marker_image(rings, finish, discovered, px: int) -> Image.Image:
    big = png(marker_rgba(raster(rings, 256), finish, discovered))
    # px is the glyph's larger side; the canvas scales with it
    k = px / 256
    return big.resize((max(1, round(big.width * k)), max(1, round(big.height * k))), Image.LANCZOS)


def sheet(px: int, art: Path = ART, sky_dir: Path | None = None) -> Image.Image:
    types = list(limits())
    cell = int(px * (1 + 2 * (EDGE + GLOW)) + 10)
    cols = 4 + (1 if sky_dir else 0)
    bg = (122, 108, 78)
    im = Image.new("RGB", (cols * cell + 120, len(types) * cell), bg)
    d = ImageDraw.Draw(im)
    for r, t in enumerate(types):
        d.text((4, r * cell + cell // 2 - 5), t[:16], fill=(240, 235, 220))
        rings = parse(art / f"{t}.svg")
        c = 0
        for fin in FINISHES:
            for disc in (True, False):
                mk = marker_image(rings, fin, disc, px)
                im.paste(mk, (120 + c * cell + (cell - mk.width) // 2, r * cell + (cell - mk.height) // 2), mk)
                c += 1
        if sky_dir:
            f = sky_dir / f"{limits()[t]['sprite']}.png"
            if f.exists():
                sk = Image.open(f).convert("RGBA")
                box = int(px * (1 + 2 * (EDGE + GLOW)))
                k = box / max(sk.size)
                sk = sk.resize((max(1, round(sk.width * k)), max(1, round(sk.height * k))), Image.LANCZOS)
                im.paste(sk, (120 + c * cell + (cell - sk.width) // 2, r * cell + (cell - sk.height) // 2), sk)
    return im


def skyrim_pngs(van: Path, out: Path) -> Path:
    """Skyrim's discovered sprites as PNG (ImageMagick) for the beside-Skyrim sheet."""
    import subprocess
    out.mkdir(parents=True, exist_ok=True)
    for t, row in limits().items():
        for d in van.glob(f"DefineSprite_*_{row['sprite'].replace(' ', ' ')}"):
            if (d / "1.svg").exists():
                subprocess.run(["convert", "-background", "none", "-density", "600", str(d / "1.svg"),
                                str(out / f"{row['sprite']}.png")], check=False)
                break
    return out


def sheets(outdir: Path = DEFAULT_OUT, van: Path | None = None) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    made = []
    sky = None
    van = van or Path.home() / ".argonia/scratch/map131/markers/van"
    if van.exists():
        sky = skyrim_pngs(van, outdir / "skyrim")
    for px in (24, 32, 100):
        p = outdir / f"markers_{px}.png"
        sheet(px, ART, None).save(p)
        made.append(p)
    if sky:
        p = outdir / "markers_beside_skyrim_100.png"
        sheet(100, ART, sky).save(p)
        made.append(p)
    return made


# ---- redraw ---------------------------------------------------------------------------------------------------

def trace(mask: np.ndarray, size: int = 1024) -> str:
    from skimage import measure
    h, w = mask.shape
    pad = np.pad(ndi.gaussian_filter(mask.astype(float), 1.0), 1)
    rings = measure.find_contours(pad, 0.5)
    s = (size - 1) / max(h, w)
    parts = []
    for c in rings:
        c = measure.approximate_polygon(c, 0.9)
        if len(c) < 4:
            continue
        parts.append("M" + " ".join(f"{(x - 1) * s:.1f} {(y - 1) * s:.1f}" for y, x in c[:-1]) + " Z")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024"><path fill="#fff" fill-rule="evenodd" '
            f'd="{" ".join(parts)}"/></svg>')


def levels():
    """Increasing changes: fill small holes, then close gaps and fatten while the big cut-outs (a cave's mouth) stay,
    then fill every hole. Each is (hole area as a share of the glyph, close radius, grow radius)."""
    grow = (0.0025, 0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02, 0.025, 0.03)
    for a in (0.0004, 0.001, 0.0025, 0.006, 0.015, 0.04, 0.1):
        yield a, 0.0, 0.0
    for c in (0.0, 0.01, 0.02):
        for g in grow:
            yield 0.1, c, g
    for c in (0.0, 0.01, 0.02, 0.03):
        yield 1.0, c, 0.0
    for g in grow:
        yield 1.0, 0.02, g


SMALL_HOLE = 0.06  # holes whose narrower side is under this share of the glyph's larger side are filled: they read as line at map size
MORE = {"Farm": 0.09, "Mine": 0.10, "Clearing": 0.06, "City": 0.12, "Lighthouse": 0.05}  # thin strokes: read at 24 and 32 px by eye
MARGIN = 0.04  # a redrawn glyph clears its limit by this much, so it reads as fill and not just within the number


def fill_small(mask: np.ndarray) -> np.ndarray:
    m = mask.copy()
    lab, n = ndi.label(ndi.binary_fill_holes(m) & ~m)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        if min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) < SMALL_HOLE * max(m.shape):
            m |= lab == i
    return m


def modify(mask: np.ndarray, hole: float, close: float, grow: float) -> np.ndarray:
    h = max(mask.shape)
    m = fill_small(mask)
    area = m.sum()
    lab, n = ndi.label(ndi.binary_fill_holes(m) & ~m)
    for i in range(1, n + 1):
        comp = lab == i
        if comp.sum() <= hole * area:
            m |= comp
    if close:
        r = max(1, int(close * h))
        st = np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r
        m = ndi.binary_closing(np.pad(m, r + 1), st)[r + 1:-r - 1, r + 1:-r - 1]
    if grow:
        m = ndi.distance_transform_edt(~m) <= grow * h
    return m


def redraw(src: Path, art: Path = ART) -> None:
    art.mkdir(parents=True, exist_ok=True)
    for t, row in limits().items():
        l24, l32 = min(row["share24"], CAP), min(row["share32"], CAP)
        orig = parse(src / f"{t}.svg")
        s = shares(orig)
        mg = MARGIN + MORE.get(t, 0.0) - (MARGIN if t in MORE else 0.0)
        base = raster(orig, 512)
        for lv in [(0.0, 0.0, 0.0), *levels()]:
            svg = trace(modify(base, *lv))
            tmp = art / f".{t}.tmp.svg"
            tmp.write_text(svg)
            s2 = shares(parse(tmp))
            if s2[24] <= l24 - mg and s2[32] <= l32 - mg:
                tmp.rename(art / f"{t}.svg")
                print(f"{t:20} redrawn  {s[24]:.3f} {s[32]:.3f} -> {s2[24]:.3f} {s2[32]:.3f} at {lv}")
                break
            tmp.unlink()
        else:
            print(f"{t:20} NOT MET")


def thicken(art: Path = ART) -> None:
    """Redraw each glyph whose solid core is under CORE_FLOOR by the mildest level that clears it (strokes closed and
    fattened, silhouette kept)."""
    for t, row in limits().items():
        f = art / f"{t}.svg"
        if core(parse(f)) >= CORE_FLOOR:
            continue
        base = raster(parse(f), 512)
        for lv in levels():
            m = modify(base, *lv)
            svg = trace(m)
            tmp = art / f".{t}.tmp.svg"
            tmp.write_text(svg)
            rings = parse(tmp)
            sh = shares(rings)
            if core(rings) >= CORE_FLOOR + 0.02 and sh[24] <= min(row["share24"], CAP) and sh[32] <= min(row["share32"], CAP):
                tmp.rename(f)
                print(f"{t:20} thickened at {lv}: core {core(rings):.2f}")
                break
            tmp.unlink()
        else:
            print(f"{t:20} NOT MET")


# ---- the game file -------------------------------------------------------------------------------------------------

# The number each of our types' markers carries (a map marker's TNAM; MapMarker.as ICON_MAP is indexed by it)
NUMBER = {"City": 1, "Town": 2, "Settlement": 3, "Cave": 4, "Camp": 5, "Fort": 6, "NordicRuin": 7, "Dwemer": 8,
          "Shipwreck": 9, "Landmark": 11, "Farm": 13, "WoodMill": 14, "Mine": 15, "ImperialTower": 22, "Clearing": 23,
          "Lighthouse": 27, "Shack": 30, "NordicTower": 31, "NordicDwelling": 32, "Docks": 33, "DLC02TelvanniTower": 56}
# mapdata.py's type names (Mutagen's) where the glyph file is called otherwise
GLYPH = {"NordicRuins": "NordicRuin", "DwemerRuin": "Dwemer", "TelMithryn": "DLC02TelvanniTower"}
UNDISCOVERED_OFFSET = 80
FINISH = "bone"
GLOW_ALPHA = 0.45


def source_swf() -> Path:
    import os
    return Path(os.environ.get("MAPMARKERS_SWF", Path.home() / "argonia-private/ui-extract/skyui/interface/skyui/mapmarkerart.swf"))


def built_swf(root: Path | None = None) -> Path:
    import os
    root = root or Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia/derived")) / "argonia-mapmarkers"
    return root / "interface" / "skyui" / "mapmarkerart.swf"


def _sub(data: bytes):
    """A DefineSprite's own tags: (code, body)."""
    import struct
    p = 4
    while p < len(data):
        h = struct.unpack_from("<H", data, p)[0]; p += 2
        n = h & 63
        if n == 63:
            n = struct.unpack_from("<I", data, p)[0]; p += 4
        yield h >> 6, data[p:p + n]
        p += n


def _placed(data: bytes) -> list[int]:
    import struct
    return [struct.unpack_from("<H", d, 3)[0] for c, d in _sub(data) if c == 26 and d[0] & 2]


def frames(movie) -> dict[int, int]:
    """MapMarkerArt's frame (from 0) -> the sprite it places."""
    import struct
    art = None
    for t in movie.tags:
        if t.code == 56 and b"\0MapMarkerArt\0" in b"\0" + t.data[4:]:
            art = struct.unpack_from("<H", t.data, 2)[0]
    out, f = {}, 0
    for t in movie.tags:
        if t.code == 39 and struct.unpack_from("<H", t.data)[0] == art:
            for c, d in _sub(t.data):
                if c == 1:
                    f += 1
                elif c == 26 and d[0] & 2:
                    out[f] = struct.unpack_from("<H", d, 3)[0]
    return out


def shape_tag(char_id: int, geom, colour, alpha: float | None = None):
    """DefineShape (DefineShape3 with an alpha) of a shapely geometry in twips, one solid fill, straight edges. Outer
    rings run clockwise on the screen and holes the other way, so the fill is always the edge's right side."""
    import struct
    from shapely.geometry import MultiPolygon
    from shapely.geometry.polygon import orient
    from tools.ui_theme import swf
    polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    rings = []
    for p in polys:
        p = orient(p, 1.0)
        for ring in (p.exterior, *p.interiors):
            pts = [(round(x), round(y)) for x, y in ring.coords]
            pts = [q for k, q in enumerate(pts) if k == 0 or q != pts[k - 1]]
            if len(pts) >= 4:
                rings.append(pts)
    xs, ys = [x for q in rings for x, _ in q], [y for q in rings for _, y in q]
    out = struct.pack("<H", char_id) + swf.rect(min(xs), max(xs), min(ys), max(ys)) + b"\x01\x00" + bytes(colour)
    out += (bytes([round(alpha * 255)]) if alpha is not None else b"") + b"\x00"          # one fill, no lines
    w = swf.BitWriter(); w.u(1, 4); w.u(0, 4)
    for k, q in enumerate(rings):
        (x, y), first = q[0], k == 0
        w.u(0, 1); w.u(0, 2); w.u(1 if first else 0, 1); w.u(0, 1); w.u(1, 1)               # FillStyle1 once, MoveTo
        nb = swf.sbits(x, y); w.u(nb, 5); w.s(x, nb); w.s(y, nb)
        if first:
            w.u(1, 1)
        for (x0, y0), (x1, y1) in zip(q, q[1:]):
            dx, dy = x1 - x0, y1 - y0
            nb = max(2, swf.sbits(dx, dy)); w.u(3, 2); w.u(nb - 2, 4)
            if dx and dy:
                w.u(1, 1); w.s(dx, nb); w.s(dy, nb)
            else:
                w.u(0, 1); w.u(1 if dx == 0 else 0, 1); w.s(dy if dx == 0 else dx, nb)
    w.u(0, 6)
    return swf.Tag(2 if alpha is None else 32, out + w.flush(), True)


def layers(rings, box):
    """(glow, rim, glyph) as geometries in twips, the rim's outline fitted by its larger side to `box` and centred."""
    from shapely import affinity
    from shapely.geometry import MultiPolygon, Polygon
    from shapely.ops import unary_union
    g = Polygon()
    for r in rings:
        g = g.symmetric_difference(Polygon(r).buffer(0))          # evenodd, as the SVG fills
    parts = [p for p in (g.geoms if isinstance(g, MultiPolygon) else [g]) if p.area > 60]
    g = unary_union(parts)
    x0, y0, x1, y1 = g.bounds
    size = max(x1 - x0, y1 - y0)
    outline = unary_union([Polygon(p.exterior) for p in parts])
    rim, glow = outline.buffer(EDGE * size), outline.buffer((EDGE + GLOW) * size)
    x0, y0, x1, y1 = rim.bounds
    bx0, bx1, by0, by1 = box
    k = max(bx1 - bx0, by1 - by0) / max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def fit(a):
        a = affinity.scale(affinity.translate(a, -cx, -cy), k, k, origin=(0, 0))
        return affinity.translate(a, (bx0 + bx1) / 2, (by0 + by1) / 2).simplify(0.6)
    return fit(glow), fit(rim), fit(g)


def shapes_for(glyph: str, discovered: bool, box, ids) -> list:
    pale, dark = FINISHES[FINISH]
    fill, rim = (pale, dark) if discovered else (dark, pale)
    g, r_, f = layers(parse(ART / f"{glyph}.svg"), box)
    return [shape_tag(ids[0], g, (0, 0, 0), GLOW_ALPHA), shape_tag(ids[1], r_, rim), shape_tag(ids[2], f, fill)]


def _sprite(char_id: int, shapes) -> bytes:
    """A one-frame DefineSprite body: each shape at the origin, a depth each, as the file's own sprites are."""
    import struct
    from tools.ui_theme import swf
    body = struct.pack("<HH", char_id, 1)
    for depth, i in enumerate(shapes, 1):
        body += swf.Tag(26, b"\x06" + struct.pack("<HH", depth, i) + b"\x00").encode()
    return body + swf.Tag(1, b"").encode() + swf.Tag(0, b"").encode()


def patched(blob: bytes) -> bytes:
    """SkyUI's mapmarkerart.swf with every type of NUMBER, discovered and undiscovered, drawn by our glyph."""
    import struct
    from tools.ui_theme import swf
    m = swf.read(blob); fr = frames(m)
    boxes = {struct.unpack_from("<H", t.data)[0]: swf.read_rect(swf.BitReader(t.data, 2)) for t in m.tags if t.code in (2, 22, 32)}
    at = {struct.unpack_from("<H", t.data)[0]: t for t in m.tags if t.code == 39}
    k = 60000
    for glyph, n in NUMBER.items():
        for disc in (True, False):
            sid = fr.get(n + (0 if disc else UNDISCOVERED_OFFSET))
            if sid is None or sid not in at:
                raise SystemExit(f"mapmarkers: {glyph}: no sprite on frame {n} of MapMarkerArt")
            box = boxes[_placed(at[sid].data)[0]]
            ids = (k, k + 1, k + 2); k += 3
            here = next(i for i, t in enumerate(m.tags) if t is at[sid])
            m.tags[here:here] = shapes_for(glyph, disc, box, ids)
            at[sid].data = _sprite(sid, ids); at[sid].long = True
    return m.to_bytes()


def built_faults(f: Path) -> list[str]:
    """Reads the built file as the map does: for every type a place of ours can have, both states, the frame it goes to
    places a sprite of our three shapes, each byte for byte what the glyph in the repository gives."""
    import struct
    from tools.newworld.world.mapdata import MARKER_TYPES
    from tools.ui_theme import swf
    if not f.exists():
        return [f"{f}: not built"]
    m = swf.read(f.read_bytes()); fr = frames(m)
    by = {struct.unpack_from("<H", t.data)[0]: t for t in m.tags if t.code in (2, 22, 32, 39)}
    first = swf.read(source_swf().read_bytes())
    src = {struct.unpack_from("<H", t.data)[0]: t for t in first.tags if t.code in (2, 22, 32, 39)}
    out = []
    for t in sorted(MARKER_TYPES):
        glyph = GLYPH.get(t, t)
        if glyph not in NUMBER:
            out.append(f"{t}: a place of ours has this type and no glyph draws it"); continue
        for disc in (True, False):
            who = f"{t} ({'discovered' if disc else 'undiscovered'})"
            sid = fr.get(NUMBER[glyph] + (0 if disc else UNDISCOVERED_OFFSET))
            ids = _placed(by[sid].data) if sid in by else []
            if len(ids) != 3 or not all(i in by for i in ids):
                out.append(f"{who}: the map would draw Skyrim's own marker"); continue
            box = swf.read_rect(swf.BitReader(src[_placed(src[sid].data)[0]].data, 2))
            want = shapes_for(glyph, disc, box, ids)
            if any(by[i].data != w.data or by[i].code != w.code for i, w in zip(ids, want)):
                out.append(f"{who}: not the glyph newworld/art/map-markers/{glyph}.svg gives")
    return out


def build(out: Path | None = None) -> Path:
    dest = built_swf(out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(patched(source_swf().read_bytes()))
    from tools.newart import mapcursor
    cur = mapcursor.build(out)
    if bad := built_faults(dest) + mapcursor.faults(cur):
        dest.unlink()
        raise SystemExit("mapmarkers: " + "; ".join(bad))
    print(f"mapmarkers: {2 * len(NUMBER)} markers ours -> {dest}; the map's cursor ours -> {cur}")
    return dest


def drawn(outdir: Path, f: Path | None = None, px: int = 96) -> Path:
    """One picture of the built file: each type's discovered and undiscovered frame of MapMarkerArt, by Ruffle."""
    import struct
    import subprocess
    from tools.ui_theme import swf
    from tools.ui_theme.flash_still import EXPORTER
    m = swf.read((f or built_swf()).read_bytes()); fr = frames(m)
    cell, cols = 1100, 14
    want = [(n + o) for n in NUMBER.values() for o in (0, UNDISCOVERED_OFFSET)]
    rows = -(-len(want) // cols)
    m.frame = swf.rect(0, cols * cell, 0, rows * cell) + m.frame[-4:]
    places = []
    for i, n in enumerate(want):
        x, y = (i % cols) * cell + cell // 2, (i // cols) * cell + cell // 2
        w = swf.BitWriter(); nb = swf.sbits(x, y); w.u(0, 2); w.u(nb, 5); w.s(x, nb); w.s(y, nb)
        places.append(swf.Tag(26, b"\x06" + struct.pack("<HH", i + 1, fr[n]) + w.flush()))
    m.tags = [t for t in m.tags if t.code not in (0, 1, 9, 56)] + places + [swf.Tag(1, b""), swf.Tag(0, b"")]
    m.tags.insert(1 if m.tags[0].code == 69 else 0, swf.Tag(9, bytes((122, 108, 78))))
    outdir.mkdir(parents=True, exist_ok=True)
    s, png_ = outdir / "markers.swf", outdir / "markers-drawn.png"
    s.write_bytes(m.to_bytes())
    subprocess.run([str(EXPORTER), str(s), str(png_), "--silent", "--frames", "1", "--width", str(cols * px),
                    "--height", str(rows * px)], check=True, capture_output=True)
    return png_


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "check":
        return 0 if check() else 1
    if cmd == "sheets":
        for p in sheets(Path(argv[2]) if len(argv) > 2 else DEFAULT_OUT):
            print(p)
        return 0
    if cmd == "redraw":
        redraw(Path(argv[2]))
        return 0
    if cmd == "build":
        build()
        return 0
    if cmd == "thicken":
        thicken()
        return 0
    if cmd == "built":
        from tools.newart import mapcursor
        bad = built_faults(Path(argv[2]) if len(argv) > 2 else built_swf()) + ([] if len(argv) > 2 else mapcursor.faults(mapcursor.built()))
        print("\n".join(f"FAIL: {b}" for b in bad) or f"mapmarkers built: all {2 * len(NUMBER)} markers and the map's cursor ours")
        return 1 if bad else 0
    if cmd == "drawn":
        print(drawn(Path(argv[2])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
