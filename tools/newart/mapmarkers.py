"""Map markers in bone and obsidian: sheets, the line-share check and the redraw of glyphs that read as all line.

Our own vector glyphs live in newworld/art/map-markers/<Type>.svg (one white evenodd path, viewBox 0 0 1024 1024:
holes are the inner cut-outs). A marker is a glyph with an edge (the rim), drawn in two states as Skyrim draws them:
  discovered   : pale fill, dark edge
  undiscovered : dark fill, pale edge
Finishes: bone and obsidian only (owner, 2026-12-11).

Numbers (owner, #131 item 30: "Go with the 'between' edge thickness, but reduce the width of the glow/shadow"):
  EDGE = 0.045 of glyph height. The owner's 'between' value is recorded in no file (the page that drew it is gone);
  it lies between our thin round-2 edge (0.03 of height, the sweep's thin end) and Skyrim's 16/256 = 0.0625 weight;
  0.045 is that midpoint (0.046) and Skyrim's own measured median rim (4.4% of height).
  GLOW = 0.010 of height, the shadow beyond the edge, under a quarter of the edge.
  The design page (artifact aeccaa9e, round 7) holds only base64 pictures; its text names no edge or glow width and
  the claude-artifacts tools return the page only through the model's context (1.1 MB), so no width was measured
  from its 'between' picture; the numbers above stand until the picture is measured.

Line share (the measure of "reads as line colour at map size"): rim-colour area / painted area on a mask
supersampled 8x, the glyph fitted to height H (24 and 32 px); the rim is the glyph grown by EDGE*H plus the glyph's
own holes (they show the rim colour). Skyrim's own share per counterpart is in mapmarkers_skyrim.json, measured from
SkyUI's mapmarkerart.swf.

  python -m tools.newart.mapmarkers check            # table; exit 1 when a glyph is over its limit
  python -m tools.newart.mapmarkers sheets [OUTDIR]  # PNG sheets at 24, 32 and 100 px (+ beside Skyrim's)
  python -m tools.newart.mapmarkers redraw SRCDIR    # redraw the glyphs over their limit into newworld/art/map-markers
  python -m tools.newart.mapmarkers thicken          # redraw glyphs whose solid core is under CORE_FLOOR
  python -m tools.newart.mapmarkers swfsvg OUTDIR    # the per-type SVGs the swf is patched from
  python -m tools.newart.mapmarkers build            # SkyUI's own mapmarkerart.swf patched with our glyphs, into
                                                     # $ARGONIA_DERIVED/argonia-mapmarkers/interface/skyui/ (never committed)

The swf is patched on the build VM by FFDec (java -jar), from SkyUI's own file (MAPMARKERS_SWF, default
~/argonia-private/ui-extract/skyui/interface/skyui/mapmarkerart.swf), and laid like every derived folder by the update
(places_deploy.sh lays argonia-mapmarkers, stack.ps1 copies it over the mods). The play machine runs no FFDec.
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

EDGE = 0.045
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


def swfsvg(outdir: Path) -> None:
    """Per type and state, an SVG of three paths (glow, edge, fill) in the marker's own pixel size (glyph 40 high)."""
    outdir.mkdir(parents=True, exist_ok=True)
    H = 40.0
    for t in limits():
        rings = parse(ART / f"{t}.svg")
        pts = np.array([p for r in rings for p in r])
        x0, y0 = pts.min(0)
        x1, y1 = pts.max(0)
        s = H / max(y1 - y0, x1 - x0)
        w = (x1 - x0) * s
        hh = (y1 - y0) * s
        pad = (EDGE + GLOW) * H
        fin_pale, fin_dark = FINISHES["bone"]
        for disc in (True, False):
            fill, rim = (fin_pale, fin_dark) if disc else (fin_dark, fin_pale)
            fillhex, rimhex = ("#%02x%02x%02x" % c for c in (fill, rim))

            def path(rs, grow=0.0):
                return " ".join("M" + " L".join(f"{(x - x0) * s + pad:.2f} {(y - y0) * s + pad:.2f}" for x, y in r) + " Z" for r in rs)

            outer = max(rings, key=lambda r: abs(sum(x0_ * y1_ - x1_ * y0_ for (x0_, y0_), (x1_, y1_) in zip(r, r[1:] + r[:1]))))
            body = path(rings)
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 2 * pad:.2f}" height="{hh + 2 * pad:.2f}">'
                   f'<path fill="{rimhex}" stroke="{rimhex}" stroke-linejoin="round" stroke-width="{2 * EDGE * H:.2f}" d="{path([outer])}"/>'
                   f'<path fill="{fillhex}" fill-rule="evenodd" d="{body}"/></svg>')
            (outdir / f"{t}{'' if disc else 'Undiscovered'}.svg").write_text(svg)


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


# Skyrim sprite name of each of our types (the sprite's two states are "<name>" and "<name> Undiscovered").
SPRITE = {"City": "City00", "ImperialTower": "Imperial Tower", "NordicDwelling": "Nordic Dwelling",
          "NordicRuin": "Nordic Ruin", "NordicTower": "Nordic Tower", "Shack": "Shack_House", "WoodMill": "Wood Mill"}
ALIAS = {"Docks Undiscovered": "Docs Undiscovered"}  # the swf spells Docks' undiscovered sprite "Docs"


def build(out: Path | None = None) -> Path:
    """Patch each marker sprite's shape in SkyUI's mapmarkerart.swf with our glyph (FFDec -replace, SVG)."""
    import os
    import shutil
    import subprocess
    import tempfile
    from urllib.parse import unquote
    swf = Path(os.environ.get("MAPMARKERS_SWF", Path.home() / "argonia-private/ui-extract/skyui/interface/skyui/mapmarkerart.swf"))
    jar = Path(os.environ.get("FFDEC_JAR", Path.home() / "argonia-private/ffdec/ffdec-cli.jar"))
    if not jar.exists():
        jar = jar.with_name("ffdec.jar")
    out = out or Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia/derived")) / "argonia-mapmarkers"
    work = Path(tempfile.mkdtemp(prefix="argonia-mapmarkers-"))
    try:
        svgs = work / "svg"
        swfsvg(svgs)
        ff = ["java", "-Djava.awt.headless=true", "-jar", str(jar)]
        subprocess.run([*ff, "-format", "sprite:svg", "-export", "sprite", str(work / "sprites"), str(swf)],
                       check=True, capture_output=True)
        shape: dict[str, str] = {}
        for d in sorted((work / "sprites").iterdir()):
            m = re.match(r"DefineSprite_\d+_(.+)$", d.name)
            f = d / "1.svg"
            if m and f.exists():
                name = re.sub(r"\s+", " ", unquote(m.group(1)).strip().replace("Marker", ""))
                cid = re.search(r'characterId="(\d+)"', f.read_text())
                if cid:
                    shape.setdefault(name, cid.group(1))
        cur = work / "cur.swf"
        shutil.copy(swf, cur)
        n = 0
        for t in limits():
            for state in ("", " Undiscovered"):
                key = (SPRITE.get(t, t) + state).strip()
                key = ALIAS.get(key, key)
                if key not in shape:
                    raise SystemExit(f"mapmarkers: no sprite '{key}' in {swf}")
                nxt = work / "next.swf"
                subprocess.run([*ff, "-replace", str(cur), str(nxt), shape[key], str(svgs / f"{t}{state.strip()}.svg")],
                               check=True, capture_output=True)
                if not nxt.exists():
                    raise SystemExit(f"mapmarkers: FFDec wrote nothing for {key}")
                nxt.replace(cur)
                n += 1
        dest = out / "interface" / "skyui"
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy(cur, dest / "mapmarkerart.swf")
        print(f"mapmarkers: {n} shapes replaced -> {dest / 'mapmarkerart.swf'}")
        return dest / "mapmarkerart.swf"
    finally:
        shutil.rmtree(work, ignore_errors=True)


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
    if cmd == "swfsvg":
        swfsvg(Path(argv[2]))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
