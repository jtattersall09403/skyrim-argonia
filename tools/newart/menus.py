"""The main menu and the loading screens as game files (owner, #128, 2026-12-15; docs/design/menus.md), made on the
machine from newworld/sources/art/menus.json and the player's own interface files (decision 0014).

How Skyrim builds them, read from its files (2026-12-15): the main menu is startmenu.swf drawn over a 3D scene whose
model is meshes/interface/logo/logo.nif (logo01ae.nif and logo01ae_animated.nif in the Anniversary build): a lit
BSLightingShaderProperty model standing in the X-Z plane at y 14 to 19.6; its list's face is fontconfig's
$StartMenuFont. A loading screen is loadingmenu.swf over the model of a loading screen record (a STAT), with the
record's text in the menu's text field (right-aligned, 500 px of a 1280 x 720 stage, $EverywhereMediumFont 22). In our
load order SkyUI's copies of both menus win and no other mod ships either, or a fontconfig.txt (measured over the
staged mods). Ours, all derived into <derived>/argonia-menus, which places_deploy.sh sends and stack.ps1 lays over
every mod:
  - textures/argonia/menus/loadplate.dds: the Hist plate, the approved loading mock-up with its fact text and level
    bar taken from the approved menu mock-up (the two share one picture);
  - textures/argonia/menus/menuplate.dds: the plate with the lettering: the mock-up's ARGONIA, the R's gap filled,
    and THE ELDER SCROLLS over it;
  - meshes/argonia/menus/loadplate.nif (the loading screens' model, Loading.cs) and the three logo paths: one plane
    each, laid out as Skyrim's logo is (BSFadeNode, BSTriShape, BSLightingShaderProperty with diffuse and normal);
  - interface/fonts_argonia.swf and interface/fontconfig.txt: the player's fontconfig with our library added and every
    name that shows ordinary letters mapped to the one face he chose (an OFL font, our build);
  - the movies that carry a face of their own or whose fields his wider letters ran out of (tools/newart/fonts.py), and
    the .ttf files and ini of the menus plugins draw;
  - interface/loadingmenu.swf: the player's SkyUI copy with the text field centred under the plate in the loading face.

  python -m tools.newart.menus build [--force]   make what is missing or stale (a stamp keys sources, spec and code)
  python -m tools.newart.menus check             every file there and as built; the plates' measures
  python -m tools.newart.menus shapes [--out D]  both menus drawn at each screen shape; a pixel the picture leaves bare fails
  python -m tools.newart.menus screens [--out D] the screens behind the first (Load, message box, system menu) drawn so
  python -m tools.newart.menus render [--out D]  stills of both screens as the player will see them, made outside the
                                                 game (the plate, the lettering, the list and the fact in their faces)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.newart import fonts as face_of, menu_cover  # noqa: E402
SPEC = ROOT / "newworld" / "sources" / "art" / "menus.json"
FOLDER = "argonia-menus"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
ART = Path(os.environ.get("ARGONIA_MENU_ART", Path.home() / ".argonia" / "art" / "menus"))
FFDEC = Path(os.environ.get("ARGONIA_FFDEC", Path.home() / "argonia-private" / "ffdec" / "ffdec-cli.jar"))
NIFLOD = Path.home() / ".argonia" / "bin" / "niflod"
LOGOS = ("meshes/interface/logo/logo.nif", "meshes/interface/logo/logo01ae.nif",
         "meshes/interface/logo/logo01ae_animated.nif")
LOADPLATE_NIF = "meshes/argonia/menus/loadplate.nif"
TEX_LOAD, TEX_MENU = "textures/argonia/menus/loadplate.dds", "textures/argonia/menus/menuplate.dds"
NORMAL = "textures/argonia/menus/flat_n.dds"
LIGHT = (233, 223, 198)   # the lettering's cream, sampled from the mock-up's ARGONIA


def spec() -> dict:
    return json.loads(SPEC.read_text())


def folder(root: Path | None = None) -> Path:
    return Path(root or DERIVED) / FOLDER


def source(name: str) -> Path:
    f = ART / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["aws", "s3", "cp", "--quiet", spec()["sources"] + name, str(f)], check=True)
    return f


# --- the plates -----------------------------------------------------------------------------------------------------

def inpaint(im, box, lift: float = 8.0, grow: int = 4):
    """Lift light marks (type, the level bar) off the dark plate inside `box`: a pixel lighter than the box's smoothed
    ground by `lift` is a mark; each column's run of marks, grown by `grow` pixels, is filled by blending the median
    of the three ground pixels above the run into the three below, so the water's vertical reflections run on through
    where the type stood."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    x0, y0, x1, y1 = box
    a = np.asarray(im, "f4").copy(); sub = a[y0:y1, x0:x1]
    lum = sub @ np.array([0.3, 0.59, 0.11], "f4")
    ground = ndimage.median_filter(lum, size=25)
    mask = ndimage.binary_dilation(lum > ground + lift, iterations=grow)
    mask[0, :] = mask[-1, :] = False   # the box's own edge is ground
    h = sub.shape[0]
    for x in range(sub.shape[1]):
        col = mask[:, x]; y = 0
        while y < h:
            if not col[y]:
                y += 1; continue
            e = y
            while e < h and col[e]:
                e += 1
            above, below = sub[max(0, y - 9):max(0, y - 3), x], sub[min(h, e + 3):min(h, e + 9), x]
            if not len(above) and not len(below):
                y = e; continue
            top = np.median(above, 0) if len(above) else np.median(below, 0)
            bot = np.median(below, 0) if len(below) else top
            grey = (top + bot).mean() / 2   # the fringe's colour off: the water here is near grey
            top, bot = 0.5 * top + 0.5 * grey, 0.5 * bot + 0.5 * grey
            t = np.linspace(0, 1, e - y + 2)[1:-1, None]
            sub[y:e, x] = top * (1 - t) + bot * t
            y = e
    a[y0:y1, x0:x1] = sub
    return Image.fromarray(np.clip(a, 0, 255).astype("u1")), int(mask.sum())


def loadplate():
    """The bare Hist plate (1600 x 900): the approved loading mock-up with its fact text and level bar lifted off."""
    from PIL import Image
    s = spec(); c = s["clean"]
    plate = Image.open(source(s["mock_loading"])).convert("RGB")
    for _ in range(3):   # each pass lifts what the last one's samples carried in
        plate, _ = inpaint(plate, c["loading_text"]); plate, _ = inpaint(plate, c["level_bar"])
    return plate


def fill_r_gap(im, box, light=LIGHT) -> int:
    """Fill the dark sliver between the R's bowl and its leg: in each column of `box`, a dark run with the letter's
    light both above and below it (within the box) is painted the letter's colour. Returns pixels filled."""
    px = im.load(); x0, y0, x1, y1 = box; n = 0
    lum = lambda p: 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]   # noqa: E731
    for x in range(x0, x1):
        col = [lum(px[x, y]) for y in range(y0, y1)]
        lit = [i for i, v in enumerate(col) if v > 150]
        if len(lit) < 2:
            continue
        for i in range(lit[0] + 1, lit[-1]):
            if col[i] <= 150:
                px[x, y0 + i] = light; n += 1
    return n


def r_gaps(im, box) -> int:
    """Dark pixels left between light ones in any column of the R's junction (0 when the leg joins the bowl)."""
    px = im.load(); x0, y0, x1, y1 = box; n = 0
    for x in range(x0, x1):
        col = [0.3 * px[x, y][0] + 0.59 * px[x, y][1] + 0.11 * px[x, y][2] for y in range(y0, y1)]
        lit = [i for i, v in enumerate(col) if v > 150]
        if len(lit) >= 2:
            n += sum(1 for i in range(lit[0] + 1, lit[-1]) if col[i] <= 150)
    return n


def title_line(im, s) -> None:
    """THE ELDER SCROLLS, tracked caps centred over ARGONIA where the mock-up's old line stood."""
    from PIL import ImageDraw, ImageFont
    L = s["lettering"]
    font = ImageFont.truetype(str(source("fonts/" + L["title_font"])), L["title_px"])
    try:
        font.set_variation_by_axes([500])
    except Exception:  # noqa: BLE001 - a static face has no axes
        pass
    track = L["title_tracking"] * L["title_px"]
    widths = [font.getlength(ch) for ch in L["title_text"]]
    total = sum(widths) + track * (len(widths) - 1)
    x = L["title_centre_x"] - total / 2; d = ImageDraw.Draw(im)
    for ch, w in zip(L["title_text"], widths):
        d.text((x, L["title_baseline"]), ch, font=font, fill=LIGHT, anchor="ls")
        x += w + track


def menuplate():
    """The main menu's plate (1600 x 900): the approved menu mock-up with its list, version and old name lifted off,
    the R's gap filled and the game's name set over ARGONIA."""
    from PIL import Image
    s = spec(); L = s["lettering"]; c = s["clean"]
    plate = Image.open(source(s["mock_menu"])).convert("RGB")
    for _ in range(3):
        for b in (c["menu_list"], c["version"], c["title_line"]):
            plate, _ = inpaint(plate, b)
    fill_r_gap(plate, L["r_gap"])
    title_line(plate, s)
    return plate


def menu_split(mp=None):
    """The menu plate as two layers, so the picture can be cropped to any screen while the title stays whole: the
    bare scene (the lettering box filled from the Hist plate, the same scene, brought to the menu plate's level by a
    per-colour gain fitted on everything outside the box, its edge feathered) and the lettering as RGBA (alpha from
    how far each pixel stands above the scene, colour un-mixed from it), cut to the box."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    s = spec(); x0, y0, x1, y1 = s["lettering"]["box"]
    mp = mp or menuplate()
    m = np.asarray(mp, "f4"); lp = np.asarray(loadplate(), "f4")
    out = np.ones(m.shape[:2], bool); out[y0 - 20:y1 + 20, x0 - 20:x1 + 20] = False
    gain = np.array([(m[..., c][out] * lp[..., c][out]).sum() / (lp[..., c][out] ** 2).sum() for c in range(3)], "f4")
    fill = np.clip(lp * gain, 0, 255)
    w = np.zeros(m.shape[:2], "f4"); w[y0:y1, x0:x1] = 1
    w = ndimage.gaussian_filter(w, 6)[..., None]
    bg = m * (1 - w) + fill * w
    sub_m, sub_b = m[y0:y1, x0:x1], bg[y0:y1, x0:x1]
    light = np.array(LIGHT, "f4")
    lum = lambda a: a @ np.array([0.3, 0.59, 0.11], "f4")   # noqa: E731
    alpha = np.clip((lum(sub_m) - lum(sub_b)) / np.maximum(lum(light) - lum(sub_b), 1), 0, 1)
    alpha[alpha < 0.04] = 0
    col = np.where(alpha[..., None] > 0, (sub_m - (1 - alpha[..., None]) * sub_b) / np.maximum(alpha[..., None], 1e-3),
                   light)
    rgba = np.concatenate([np.clip(col, 0, 255), alpha[..., None] * 255], 2).astype("u1")
    # wherever the title stood, the scene shows the fill alone (no ghost of the letters)
    bg[y0:y1, x0:x1] = np.where(alpha[..., None] > 0, fill[y0:y1, x0:x1], bg[y0:y1, x0:x1])
    return Image.fromarray(np.clip(bg, 0, 255).astype("u1")), rgba


def to_texture(im, size):
    from PIL import Image
    return im.resize(tuple(size), Image.Resampling.LANCZOS)


# --- the planes ------------------------------------------------------------------------------------------------------

def plane_shapes(width: float, height: float, centre, tex: str) -> bytes:
    """niflod's input for one plane in the X-Z plane facing +Y; u runs from -X to +X, which both the menu and the
    loading view show at screen right (measured in game, walk 128: u from +X showed both plates mirrored)."""
    import numpy as np
    from tools.newworld.world.lodmodels import shapes_file
    cx, cy, cz = centre; hw, hh = width / 2, height / 2
    P = np.array([[cx + hw, cy, cz + hh], [cx - hw, cy, cz + hh], [cx - hw, cy, cz - hh], [cx + hw, cy, cz - hh]], "f4")
    UV = np.array([[1, 0], [0, 0], [0, 1], [1, 1]], "f4")   # P[0] is +X, the plate's right edge
    N = np.array([[0, 1, 0]] * 4, "f4")
    I = np.array([[0, 2, 1], [0, 3, 2]], "u2")
    return shapes_file([{"P": P, "UV": UV, "N": N, "C": None, "I": I, "tex": [tex.replace("/", "\\"), NORMAL.replace("/", "\\")],
                         "two_sided": True, "alpha_test": False}])


def write_plane(out: Path, width, height, centre, tex) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as t:
        t.write(plane_shapes(width, height, centre, tex))
    try:
        r = subprocess.run([str(NIFLOD), t.name, str(out)], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise SystemExit(f"menus: niflod failed: {(r.stderr or r.stdout).strip()[:300]}")
    finally:
        os.unlink(t.name)


# --- fonts -----------------------------------------------------------------------------------------------------------

def vanilla_interface(name: str) -> bytes:
    """A file of the player's Skyrim - Interface.bsa."""
    raw = face_of.load_order().read("interface/" + name)
    if raw is None:
        raise SystemExit(f"menus: no interface/{name} in the load order")
    return raw


def fontconfig(vanilla: str, library: str, maps: dict[str, str]) -> str:
    """The player's fontconfig with our library added after its own and our maps set (new names appended)."""
    lines = vanilla.replace("\r\n", "\n").rstrip("\n").split("\n")
    libs = [i for i, ln in enumerate(lines) if ln.startswith("fontlib ")]
    lines.insert(libs[-1] + 1 if libs else 0, f'fontlib "Interface\\{library}"')
    done = set()
    for i, ln in enumerate(lines):
        m = re.match(r'map "([^"]+)" = ', ln)
        if m and m.group(1) in maps:
            lines[i] = f'map "{m.group(1)}" = "{maps[m.group(1)]}" Normal'; done.add(m.group(1))
    at = max(i for i, ln in enumerate(lines) if ln.startswith("map ")) + 1
    for k, v in maps.items():
        if k not in done:
            lines.insert(at, f'map "{k}" = "{v}" Normal'); at += 1
    return "\r\n".join(lines) + "\r\n"


def font_library(faces: dict[str, str], same_as: dict[str, str] | None = None) -> tuple[bytes, dict[str, int]]:
    """Our library, and each face's count of letters. `same_as`: a character a face lacks -> the one drawn for it."""
    from tools.ui_theme import fontlib, swf
    fonts, counts = [], {}
    for name, ttf in faces.items():
        define, copyright_, glyphs = fontlib.build_font(source("fonts/" + ttf), name, same_as)
        fonts.append((name, define, copyright_)); counts[name] = len(glyphs)
    return swf.font_library(fonts).to_bytes(), counts


# --- the loading menu's recipe ---------------------------------------------------------------------------------------

def skyui_interface(name: str) -> bytes:
    """The winning copy of an interface file in the staged load order, ours apart (SkyUI's, measured)."""
    raw = face_of.load_order().read("interface/" + name)
    if raw is None:
        raise SystemExit(f"menus: no interface/{name} in the load order")
    return raw


def loading_recipe(xml: str, lm: dict) -> tuple[str, list[str]]:
    """The loading menu's XML (JPEXS swf2xml) with the fact field centred: its edit text widened and centre-aligned
    in our face and colour, the LoadingText clip moved so the field's centre and top land where the mock-up has them.
    Returns the XML and what it did not find (a changed file stops the build)."""
    missing = []
    m = re.search(r'<item type="DefineEditTextTag" align="\d"([^>]*?)characterID="2"', xml)
    if not m:
        return xml, ["the fact field (DefineEditText 2)"]
    start = m.start(); end = xml.index("</item>", start)
    tag = xml[start:end]
    tag = re.sub(r'align="\d"', 'align="2"', tag, count=1)
    w = lm["width"] * 20
    tag, n = re.subn(r'(<bounds type="RECT" Xmax=")\d+(" Xmin=")-?\d+', rf'\g<1>{w - 40}\g<2>-40', tag, count=1)
    if not n:
        missing.append("the field's bounds")
    colour = lm["colour"].lower()
    tag = tag.replace("align=&quot;right&quot;", "align=&quot;center&quot;")
    tag = tag.replace("$EverywhereMediumFont", lm["face"]).replace("#ffffff", colour)
    tag = re.sub(r"size=&quot;22&quot;", f"size=&quot;{lm['size']}&quot;", tag)
    xml = xml[:start] + tag + xml[end:]
    # the clip holding the field sits inside LoadingTextFader at (-11000, -4706) twips; the fader stands on the
    # stage at (26798, 10034): the field's left edge on the stage is fader + clip + 40
    fader = re.search(r'name="LoadingTextFader"[^>]*>\s*<matrix[^>]*translateX="(-?\d+)" translateY="(-?\d+)"', xml)
    clip = re.search(r'(name="LoadingText"[^>]*>\s*<matrix[^>]*translateX=")(-?\d+)(" translateY=")(-?\d+)"', xml)
    if not (fader and clip):
        return xml, missing + ["the LoadingText and LoadingTextFader placements"]
    fx, fy = int(fader.group(1)), int(fader.group(2))
    nx = (lm["centre_x"] - lm["width"] / 2) * 20 - fx - 40
    ny = lm["top"] * 20 - fy - 40
    xml = xml[:clip.start()] + f'{clip.group(1)}{int(nx)}{clip.group(3)}{int(ny)}"' + xml[clip.end():]
    xml = re.sub(r'(name="LoadingText"[^>]*>\s*<matrix[^>]*nTranslateBits=")\d+', r"\g<1>17", xml, count=1)
    return xml, missing


# SkyUI's startmenu.swf instances that show Bethesda's own things over our plate (measured in its XML and its
# StartMenu class, walk 128): Logo_mc the Bethesda Game Studios logo (StartMenu.as locks it bottom left),
# MessageOfTheDay_mc the "Skyrim Updates" panel, and the Anniversary banner (bg_Sky10, Sky10Text,
# Sky10SelectionHint_mc in MainListHolder). Each placement is renamed, so the class's references to it are undefined
# and it never shows or moves it, and set far off the stage.
START_HIDE = ("Logo_mc", "MessageOfTheDay_mc", "bg_Sky10", "Sky10Text", "Sky10SelectionHint_mc")
OFF_STAGE = -400000   # twips: 20,000 px left of the stage
# The dark panels behind the saves and the add-ons (DefineShape3 292 and 350: a plain fill and an upright line at each
# side, 834.65 stage px tall, measured) are cut for a 16:9 screen, so on a taller one their ends showed. Each is drawn
# PANEL_TIMES as tall, PANEL_UP heights of it above where it stood and one below: past both ends of any screen to 9:16.
PANELS, PANEL_TALL, PANEL_TIMES, PANEL_UP = ("292", "350", "361"), 16693, 5, 3


def start_recipe(xml: str) -> tuple[str, list[str]]:
    """The start menu's XML (JPEXS swf2xml) with Bethesda's logo, the updates panel and the Anniversary banner taken
    off the stage. Returns the XML and the instances it did not find (a changed file stops the build)."""
    missing = []
    for name in START_HIDE:
        m = re.search(r'(<item type="PlaceObject[23]Tag"[^>]*?name=")' + name + r'("[^>]*>\s*<matrix [^>]*?)'
                      r'nTranslateBits="\d+"([^>]*?)translateX="-?\d+"', xml)
        if not m:
            missing.append(name)
            continue
        xml = (xml[:m.start()] + m.group(1) + "ArgHidden_" + name + m.group(2) + 'nTranslateBits="21"' + m.group(3)
               + f'translateX="{OFF_STAGE}"' + xml[m.end():])
    for cid in PANELS:
        m = re.search(r'(<item type="PlaceObject2Tag" characterId="' + cid + r'"[^>]*>\s*)<matrix [^>]*?translateX="(-?\d+)" '
                      r'translateY="(-?\d+)"\s*/>', xml)
        if not m:
            missing.append(f"the panel {cid}")
            continue
        y = int(m.group(3)) - PANEL_UP * PANEL_TALL
        xml = (xml[:m.start()] + m.group(1).replace('placeFlagHasMatrix="false"', 'placeFlagHasMatrix="true"')
               + '<matrix type="MATRIX" hasRotate="false" hasScale="true" nRotateBits="0" nScaleBits="20" nTranslateBits="18" '
               f'rotateSkew0="0.0" rotateSkew1="0.0" scaleX="1.0" scaleY="{PANEL_TIMES}.0" translateX="{m.group(2)}" '
               f'translateY="{y}"/>' + xml[m.end():])
    return xml, missing


# Every menu of the home screen and what opens from it, set in the menu face (owner, #131, 2026-12-27: "Wrong old
# Skyrim font on menus on home screen - only correct for very first screen but then wrong if e.g. you click through
# Load"). A movie's text fields take their face from the names it imports from gfxfontlib.swf, which the fontconfig maps
# to faces; each name of menus.json `menu_face.names` becomes $StartMenuFont, in the import and in the fields' own HTML,
# in every movie of `menu_face.movies`. The fontconfig's maps of those names stand, for the menus of play (the
# inventory, the map, talk), which are not in the list.
MENU_FACE = "$StartMenuFont"
IMPORTS, EDIT_TEXT = (57, 71), 37


def _imports(t) -> tuple[bytes, list[tuple[int, str]]]:
    """An ImportAssets tag as its head (the library's path and the version bytes) and its (id, name) pairs."""
    import struct
    at = t.data.index(b"\0") + (3 if t.code == 71 else 1)
    n, o, out = struct.unpack_from("<H", t.data, at)[0], at + 2, []
    for _ in range(n):
        e = t.data.index(b"\0", o + 2)
        out.append((struct.unpack_from("<H", t.data, o)[0], t.data[o + 2:e].decode("latin-1"))); o = e + 1
    return t.data[:at], out


def _field(d: bytes) -> dict:
    """A DefineEditText's id, box width and letters: height in twips, letter spacing in px."""
    import struct
    from tools.ui_theme import swf
    rd = swf.BitReader(d, 2); x0, x1, _, _ = swf.read_rect(rd); o = rd.align()
    ls = re.search(rb'letterSpacing="([^"]*)"', d)
    return {"id": struct.unpack_from("<H", d)[0], "box": (x1 - x0) / 20 - 4,      # Flash's 2 px gutter each side
            "height": struct.unpack_from("<H", d, o + 4)[0] if d[o] & 1 else 0, "spacing": float(ls.group(1)) if ls else 0.0}


def text_width(font, text: str, height: float, spacing: float) -> float:
    """Stage px a line takes in a DefineFont3 (advances in 1/20480 em) at `height` twips."""
    return sum(font.glyphs[ord(c)].advance for c in text if ord(c) in font.glyphs) / 20480 * height / 20 + spacing * len(text)


def menu_font(lib: bytes, name: str):
    from tools.ui_theme import swf
    return next(f for f in (swf.parse_define_font3(t.data) for t in swf.read(lib).tags if t.code == 75) if f.name == name)


def fit_sizes(blob: bytes, longest: dict, font) -> dict[int, float]:
    """Each field of `longest` -> the factor its letters take so that text fits its box, never above 1."""
    from tools.ui_theme import swf
    out = {}
    for t in swf.read(blob).tags:
        if t.code == EDIT_TEXT and str((f := _field(t.data))["id"]) in longest:
            text = longest[str(f["id"])]; sp = f["spacing"] * len(text)
            out[f["id"]] = min(1.0, 0.98 * (f["box"] - sp) / (text_width(font, text, f["height"], 0) or 1))
    return out


def set_face(blob: bytes, names, sizes: dict | None = None) -> bytes:
    """The movie with every text field that asks for one of `names` asking for the menu face, its height times
    its factor in `sizes`. The face is imported once: a movie that asked for several of `names` keeps the first import's id for it,
    and every field that used another's points to that one."""
    import struct
    from tools.ui_theme import swf
    m = swf.read(blob); ours = []
    for t in m.tags:
        if t.code in IMPORTS and b"gfxfontlib.swf\0" in t.data:
            head, pairs = _imports(t)
            kept = []
            for i, n in pairs:
                if n in names:
                    ours.append(i)
                    if len(ours) == 1:
                        kept.append((i, MENU_FACE))
                else:
                    kept.append((i, n))
            pairs = kept
            t.data = head + struct.pack("<H", len(pairs)) + b"".join(struct.pack("<H", i) + n.encode() + b"\0" for i, n in pairs)
    m.tags = [t for t in m.tags if not (t.code in IMPORTS and b"gfxfontlib.swf\0" in t.data and not _imports(t)[1])]
    for t in m.tags:
        if t.code == EDIT_TEXT:
            t.data = _field_face(t.data, ours, names, (sizes or {}).get(struct.unpack_from("<H", t.data)[0], 1.0)); t.long = True
    return m.to_bytes()


def _field_face(d: bytes, ids: list, names, size: float) -> bytes:
    import struct
    o = 2 + (5 + 4 * (d[2] >> 3) + 7) // 8        # past the id and the bounds, to the two flag bytes
    if d[o] & 1 and struct.unpack_from("<H", d, o + 2)[0] in ids:      # HasFont: its id, then its height
        d = d[:o + 2] + struct.pack("<HH", ids[0], int(struct.unpack_from("<H", d, o + 4)[0] * size)) + d[o + 6:]
    def tag(mt):
        f = mt.group(0)
        if not any(f'face="{n}"'.encode() in f for n in names):
            return f
        for n in names:
            f = f.replace(f'face="{n}"'.encode(), f'face="{MENU_FACE}"'.encode())
        return re.sub(rb'size="(\d+)"', lambda x: b'size="%d"' % int(int(x.group(1)) * size), f)
    return re.sub(rb"<font [^>]*>", tag, d)


def other_faces(blob: bytes, names) -> list[str]:
    """What still shows in another face: each of `names` the movie imports or a field's HTML asks for, and each text
    field drawn with a face embedded in the movie."""
    import struct
    from tools.ui_theme import swf
    m = swf.read(blob); out = []
    for t in m.tags:
        if t.code in IMPORTS:
            out += [f"imports {n}" for _, n in _imports(t)[1] if n in names]
    held = {struct.unpack_from("<H", t.data)[0] for t in m.tags if t.code in (10, 48, 75)}
    for t in m.tags:
        if t.code == EDIT_TEXT:
            cid = struct.unpack_from("<H", t.data)[0]; o = 2 + (5 + 4 * (t.data[2] >> 3) + 7) // 8
            out += [f"field {cid} asks for {n}" for n in names if f'face="{n}"'.encode() in t.data]
            if t.data[o] & 1 and struct.unpack_from("<H", t.data, o + 2)[0] in held:
                out.append(f"field {cid} is drawn with a face of the movie's own")
    return out


def start_menu(scene=None, title=None) -> bytes:
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "in.swf").write_bytes(skyui_interface("startmenu.swf"))
        jpexs("-swf2xml", str(d / "in.swf"), str(d / "in.xml"))
        xml, missing = start_recipe((d / "in.xml").read_text(encoding="utf-8"))
        if missing:
            raise SystemExit("menus: the start menu is not the file measured: no " + ", ".join(missing))
        (d / "out.xml").write_text(xml, encoding="utf-8")
        jpexs("-xml2swf", str(d / "out.xml"), str(d / "out.swf"))
        out = (d / "out.swf").read_bytes()
    sel = spec().get("selector", {})
    if sel.get("mark"):
        from PIL import Image
        out = swap_selector(out, selector_mark(Image.open(source(sel["mark"])), tuple(sel.get("colour", (255, 255, 255)))))
    if sel.get("colour"):
        out = recolour_list(out, sel["colour"])
    if spec().get("list", {}).get("names"):
        out = rename_entries(out, spec()["list"]["names"])
    if scene is None:
        return out
    cv = spec()["cover"]
    return menu_cover.add_cover(out, scene, tuple(cv["menu_focus"]), title, cv["title"])


# The list's selector (owner, #128, 2026-12-18: "we should have our own version of the selector icon"): SkyUI's
# startmenu.swf draws it as DefineShape 358, a white vector 29 x 30.75 stage px at (0,0), the only shape of sprite 359,
# placed as SelectionArrow (measured). The swap replaces that one shape with a bitmap-filled shape of the same id and
# bounds, so the sprite, its placement and the class's tinting stand. menus.json `selector.mark` names the mark
# (a white-on-alpha PNG in the sources); empty leaves SkyUI's shape (nothing is in the game until he chooses).
LICENCES = "interface/licences"
SELECTOR_ID, SELECTOR_TWIPS = 358, (580, 615)
SELECTOR_PX = (116, 123)   # the mark's bitmap: four pixels to the stage pixel, the shape's aspect


def selector_mark(im, colour=(255, 255, 255)):
    """A generated mark (light on dark) as the selector's bitmap: `colour`, alpha from its lightness, trimmed and
    fitted evenly into SELECTOR_PX, centred."""
    import numpy as np
    from PIL import Image
    lum = np.asarray(im.convert("L"), "f4")
    a = np.clip((lum - 40) * 255 / 160, 0, 255).astype("u1")
    ys, xs = np.nonzero(a > 24)
    a = Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    W, H = SELECTOR_PX; k = min((W - 4) / a.width, (H - 4) / a.height)
    a = a.resize((max(1, round(a.width * k)), max(1, round(a.height * k))), Image.LANCZOS)
    out = Image.new("L", SELECTOR_PX, 0); out.paste(a, ((W - a.width) // 2, (H - a.height) // 2))
    rgba = np.zeros((H, W, 4), "u1"); rgba[..., :3] = colour; rgba[..., 3] = np.asarray(out)
    return rgba


WHITE_PUSH = b"\x07\xff\xff\xff\x00"   # ActionPush int32 0xFFFFFF, the list text's white
# SkyUI's lists set their entries' colour in code (measured, startmenu.swf decompiled): Shared.BSScrollingList's
# SetEntryText pushes 16777215 twice (enabled and not-disabled entries) and Shared.CenteredScrollingList's SetEntry once;
# the unchosen entries are dimmed by the entry clip's _alpha (60 on PC, 100 chosen), and a disabled entry is 6316128.
LIST_PUSHES = {"Shared.BSScrollingList": 2, "Shared.CenteredScrollingList": 1}


def _list_tags(m) -> dict:
    """The DoInitAction of each list class, by name (Centered extends BS, so it holds both names)."""
    out = {}
    for t in m.tags:
        if t.code == 59 and b"textColor" in t.data and b"BSScrollingList" in t.data:
            out["Shared.CenteredScrollingList" if b"CenteredScrollingList" in t.data else "Shared.BSScrollingList"] = t
    return out


def recolour_list(blob: bytes, rgb) -> bytes:
    """The start menu with its lists' entry text in `rgb` in place of white; their _alpha dimming and the disabled
    grey stand."""
    from tools.ui_theme import swf
    m = swf.read(blob)
    tags = _list_tags(m)
    push = b"\x07" + (rgb[0] << 16 | rgb[1] << 8 | rgb[2]).to_bytes(4, "little")
    for name, n in LIST_PUSHES.items():
        if name not in tags or tags[name].data.count(WHITE_PUSH) != n:
            raise SystemExit(f"menus: {name} does not push white {n} times, not the file measured")
        tags[name].data = tags[name].data.replace(WHITE_PUSH, push)
    return m.to_bytes()


def list_pushes(blob: bytes, rgb) -> int:
    """How many times the lists' code gives their entries' text the colour `rgb`."""
    from tools.ui_theme import swf
    push = b"\x07" + (rgb[0] << 16 | rgb[1] << 8 | rgb[2]).to_bytes(4, "little")
    return sum(t.data.count(push) for t in _list_tags(swf.read(blob)).values())


def rename_entries(blob: bytes, names: dict) -> bytes:
    """The start menu with its list's entry texts replaced: each "$KEY" in StartMenu's one constant pool (measured:
    the pool opens StartMenu's DoInitAction and its $KEYs are read only as list entries) becomes the plain text given,
    which the game shows as written, untranslated."""
    import struct
    from tools.ui_theme import swf
    m = swf.read(blob)
    tag = next((t for t in m.tags if t.code == 59 and b"setupMainMenu" in t.data), None)
    if tag is None or tag.data[2] != 0x88:
        raise SystemExit("menus: StartMenu's code does not open with its constant pool, not the file measured")
    n, count = struct.unpack_from("<HH", tag.data, 3)
    pool = tag.data[7:5 + n].split(b"\0")[:count]
    for key in names:
        if pool.count(key.encode()) != 1:
            raise SystemExit(f"menus: {key} is not once in StartMenu's constant pool, not the file measured")
    pool = [names.get(p.decode("latin-1"), p.decode("latin-1")).encode("utf-8") for p in pool]
    body = struct.pack("<H", count) + b"".join(p + b"\0" for p in pool)
    tag.data = tag.data[:2] + b"\x88" + struct.pack("<H", len(body)) + body + tag.data[5 + n:]
    return m.to_bytes()


def entry_names(blob: bytes) -> set:
    """The strings of StartMenu's constant pool."""
    import struct
    from tools.ui_theme import swf
    tag = next(t for t in swf.read(blob).tags if t.code == 59 and b"setupMainMenu" in t.data)
    n, count = struct.unpack_from("<HH", tag.data, 3)
    return {p.decode("utf-8", "replace") for p in tag.data[7:5 + n].split(b"\0")[:count]}


def swap_selector(blob: bytes, rgba) -> bytes:
    """The start menu with DefineShape 358 drawn by the mark (rgba array), same id and bounds."""
    import struct
    from tools.ui_theme import swf
    m = swf.read(blob)
    at = [i for i, t in enumerate(m.tags) if t.code in (2, 22, 32, 83) and struct.unpack_from("<H", t.data)[0] == SELECTOR_ID]
    if len(at) != 1 or swf.read_rect(swf.BitReader(m.tags[at[0]].data, 2)) != (0, SELECTOR_TWIPS[0], 0, SELECTOR_TWIPS[1]):
        raise SystemExit("menus: the start menu is not the file measured: no DefineShape 358 of 29 x 30.75 px")
    bid = menu_cover.free_ids(m, 1)[0]
    h, w = rgba.shape[:2]
    m.tags[at[0]:at[0] + 1] = [menu_cover.lossless_tag(bid, rgba),
                               menu_cover.bitmap_shape(SELECTOR_ID, bid, w, h, SELECTOR_TWIPS)]
    return m.to_bytes()


def selector_swapped(blob: bytes) -> bool:
    """Whether shape 358 is the bitmap-filled swap (its one fill style is a clipped smoothed bitmap, 0x41)."""
    import struct
    from tools.ui_theme import swf
    m = swf.read(blob)
    for t in m.tags:
        if t.code in (2, 22, 32, 83) and struct.unpack_from("<H", t.data)[0] == SELECTOR_ID:
            r = swf.BitReader(t.data, 2); swf.read_rect(r); o = r.align()
            return t.data[o:o + 2] == b"\x01\x41"
    return False


def jpexs(*args) -> None:
    r = subprocess.run(["java", "-jar", str(FFDEC), *args], capture_output=True, text=True, timeout=600)
    if r.returncode:
        raise SystemExit(f"menus: JPEXS {args[0]} failed: {(r.stderr or r.stdout).strip()[-300:]}")


def loading_menu(lm: dict, scene=None) -> bytes:
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "in.swf").write_bytes(skyui_interface("loadingmenu.swf"))
        jpexs("-swf2xml", str(d / "in.swf"), str(d / "in.xml"))
        xml, missing = loading_recipe((d / "in.xml").read_text(encoding="utf-8"), lm)
        if missing:
            raise SystemExit("menus: the loading menu is not the file measured: " + "; ".join(missing))
        (d / "out.xml").write_text(xml, encoding="utf-8")
        jpexs("-xml2swf", str(d / "out.xml"), str(d / "out.swf"))
        out = (d / "out.swf").read_bytes()
    out, found = menu_cover.unlock_text(out)
    if not found:
        raise SystemExit("menus: the loading menu is not the file measured: no single Lock(\"BR\") on the fact's fader")
    if scene is None:
        return out
    return menu_cover.add_cover(out, scene, tuple(spec()["cover"]["load_focus"]))


# --- build, check, render --------------------------------------------------------------------------------------------

def stamp() -> str:
    h = hashlib.sha256(SPEC.read_bytes())
    for f in (Path(__file__), Path(menu_cover.__file__), Path(face_of.__file__), *(ROOT / "tools" / "ui_theme" / n for n in ("avm1.py", "fontlib.py", "swf.py"))):
        h.update(f.read_bytes())
    s = spec()
    for n in (s["mock_loading"], s["mock_menu"], *("fonts/" + v for v in s["fonts"]["faces"].values()),
              "fonts/" + s["lettering"]["title_font"], *("fonts/" + v for v in s["fonts"].get("licences", {}).values()), *[m for m in [s.get("selector", {}).get("mark")] if m]):
        h.update(source(n).read_bytes())
    return h.hexdigest()[:16]


def _write(f: Path, raw: bytes) -> None:
    f.parent.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(f.suffix + ".tmp")
    tmp.write_bytes(raw); os.replace(tmp, f)


def build(root: Path | None = None, force: bool = False) -> str:
    from PIL import Image
    from tools.places.hist_states import dds
    base = folder(root); st = stamp(); sp = base / ".stamp"
    if not force and sp.exists() and json.loads(sp.read_text()).get("stamp") == st:
        return "kept"
    tmpd = base.with_name(FOLDER + ".new"); shutil.rmtree(tmpd, ignore_errors=True)
    s = spec(); size = s["texture"]
    lp, mp = loadplate(), menuplate()
    scene, title = menu_split(mp)
    _write(tmpd / TEX_LOAD, dds(to_texture(lp, size))); _write(tmpd / TEX_MENU, dds(to_texture(scene, size)))
    _write(tmpd / NORMAL, dds(Image.new("RGB", (4, 4), (128, 128, 255))))
    pl, pm = s["planes"]["load"], s["planes"]["menu"]
    write_plane(tmpd / LOADPLATE_NIF, pl["width"], pl["height"], pl["centre"], TEX_LOAD)
    for p in LOGOS:
        write_plane(tmpd / p, pm["width"], pm["height"], pm["centre"], TEX_MENU)
    lib, counts = font_library(s["fonts"]["faces"], s["fonts"]["same_as"])
    _write(tmpd / "interface" / s["fonts"]["library"], lib)
    fc = fontconfig(vanilla_interface("fontconfig.txt").decode("utf-8-sig"), s["fonts"]["library"], s["fonts"]["maps"])
    _write(tmpd / "interface" / "fontconfig.txt", fc.encode("utf-8"))
    for lic in s["fonts"].get("licences", {}).values():   # the OFL asks that its text travel with the font
        _write(tmpd / LICENCES / lic, source("fonts/" + lic).read_bytes())
    _write(tmpd / "interface" / "loadingmenu.swf", loading_menu(s["loading_menu"], lp))
    _write(tmpd / "interface" / "startmenu.swf", start_menu(scene, title))
    mf = s["menu_face"]
    font = menu_font(lib, s["fonts"]["maps"][MENU_FACE])
    for name in mf["movies"]:
        f = tmpd / "interface" / name
        blob = f.read_bytes() if f.exists() else skyui_interface(name)      # the start menu is built above
        blob = face_of.exchange(blob, font, s["fonts"]["face"], s["fonts"]["kept_faces"])
        _write(f, set_face(blob, mf["names"], fit_sizes(blob, mf["longest"].get(name, {}), font)))
    for path, raw in face_of.made(s, font, menu_cover.translation_table(), mf["movies"] + ["loadingmenu.swf"]).items():
        _write(tmpd / "interface" / path, raw)
    _write(tmpd / "interface" / "skyui" / "config.txt", list_headings(skyui_interface("skyui/config.txt"), s["play"]["header"]))
    for path, raw in menus_without_a_movie(s).items():
        _write(tmpd / path, raw)
    meas = {"stamp": st, "glyphs": counts, "r_gaps": r_gaps(mp, s["lettering"]["r_gap"])}
    _write(tmpd / ".stamp", json.dumps(meas, indent=1).encode())
    shutil.rmtree(base, ignore_errors=True); tmpd.rename(base)
    return "made"


def marks(im, box, lift: float = 8.0) -> int:
    """Pixels in `box` lighter than the box's smoothed ground by `lift`: the type inpaint lifts (0 once lifted)."""
    import numpy as np
    from scipy import ndimage
    x0, y0, x1, y1 = box
    lum = np.asarray(im.convert("L"), "f4")[y0:y1, x0:x1]
    return int((lum > ndimage.median_filter(lum, size=25) + lift).sum())


def plate_measures() -> dict:
    """The plates' bars: no mark left where the fact text, the level bar, the list, the version and the old name
    stood (each against what the approved mock-up had there); the R's junction has no gap."""
    from PIL import Image
    s = spec(); c = s["clean"]
    lp, mp = loadplate(), menuplate()
    ld, mn = Image.open(source(s["mock_loading"])), Image.open(source(s["mock_menu"]))
    out = {}
    for k, im, mock in (("loading_text", lp, ld), ("level_bar", lp, ld), ("menu_list", mp, mn), ("version", mp, mn)):
        out[k] = {"before": marks(mock, c[k]), "after": marks(im, c[k])}
    out["r_gaps"] = r_gaps(mp, s["lettering"]["r_gap"])
    return out


def swf_body(f: Path) -> bytes:
    from tools.ui_theme import swf
    return swf.read(f.read_bytes()).body()


def list_headings(config: bytes, want: dict) -> bytes:
    """SkyUI's config.txt with its lists' headings (`defaults.label.textFormat`) at `want`: the headings are the game's
    capitals in columns a share of the list wide, which his wider face ran out of."""
    text = config.decode("utf-8-sig")
    for k, v in want.items():
        text, n = re.subn(rf"(?m)^(defaults\.label\.textFormat\.{k}\s*=\s*)[\d.]+", rf"\g<1>{v}", text)
        if n != 1:
            raise SystemExit(f"menus: SkyUI's config.txt does not set defaults.label.textFormat.{k} once, not the file measured")
    return config[:3] * config.startswith(b"\xef\xbb\xbf") + text.encode("utf-8")


def menus_without_a_movie(s: dict) -> dict[str, bytes]:
    """The .ttf files and the ini the menus drawn by plugins read (menus.json `fonts.files`), each only where the load
    order holds the one it takes the place of."""
    r, w = face_of.load_order(), s["fonts"]["files"]
    ttf = source("fonts/" + s["fonts"]["faces"][s["fonts"]["face"]]).read_bytes()
    out = {p: ttf for p in w["in_place_of"] if r.read(p.replace("/", "\\").lower())}
    if ini := r.read(w["framework_ini"].replace("/", "\\").lower()):
        text, n = re.subn(rb"(?m)^(PrimaryFont\s*=\s*)[^\r\n]*", lambda m: m.group(1) + Path(w["framework_font"]).name.encode(), ini)
        if n != 1:
            raise SystemExit("menus: SKSE Menu Framework's ini does not set PrimaryFont once, not the file measured")
        out |= {w["framework_ini"]: text, w["framework_font"]: ttf}
    return out


def one_face_faults(base: Path, s: dict) -> list[str]:
    """Every text of the game in his face (fonts.faults), the facts of the loading screens too, and the menus no movie draws."""
    lib = (base / "interface" / s["fonts"]["library"]).read_bytes()
    built = {str(f.relative_to(base / "interface")): f.read_bytes() for f in (base / "interface").rglob("*.swf") if f.name != s["fonts"]["library"]}
    built |= {str(f.relative_to(base / "interface")): f.read_bytes() for f in (base / "interface").rglob("*.gfx")}
    out = face_of.faults(s, built, (base / "interface" / "fontconfig.txt").read_text(encoding="utf-8"),
                         menu_cover.library_faces(base / "interface" / s["fonts"]["library"])[0],
                         menu_font(lib, s["fonts"]["face"]), menu_cover.translation_table())
    if f'face="{s["loading_menu"]["face"]}"'.encode() not in swf_body(base / "interface" / "loadingmenu.swf"):
        out.append(f"loadingmenu.swf: the fact field does not ask for {s['loading_menu']['face']}")
    out += [f"{p}: not his letters" for p, raw in menus_without_a_movie(s).items() if not (base / p).exists() or (base / p).read_bytes() != raw]
    return out


def face_faults(base: Path, s: dict) -> list[str]:
    """Every menu of `menu_face.movies` as built shows in the menu face alone, and the fontconfig maps that face to
    the one he chose, which our library holds."""
    mf, out = s["menu_face"], []
    for name in mf["movies"]:
        f = base / "interface" / name
        if not f.exists():
            out.append(f"missing interface/{name}")
            continue
        blob = f.read_bytes(); font = menu_font((base / "interface" / s["fonts"]["library"]).read_bytes(), s["fonts"]["maps"][MENU_FACE])
        out += [f"{name}: field {i}: {mf['longest'][name][str(i)]!r} does not fit its box" for i, k in
                fit_sizes(blob, mf["longest"].get(name, {}), font).items() if k < 0.98]
        out += [f"{name}: {w}, not {MENU_FACE}: it shows in Skyrim's own face" for w in other_faces(blob, mf["names"])]
    maps = menu_cover.fontconfig_maps(base / "interface" / "fontconfig.txt",
                                      menu_cover.library_faces(base / "interface" / s["fonts"]["library"])[0])
    if maps.get(MENU_FACE) != s["fonts"]["maps"][MENU_FACE]:
        out.append(f"fontconfig: {MENU_FACE} reaches {maps.get(MENU_FACE)}, not {s['fonts']['maps'][MENU_FACE]}")
    return out


def menu_strings() -> str:
    """Every character the menus in the menu face show: the game's English text of each $KEY in their movies."""
    from tools.newart import menu_cover
    blob = b"".join(swf_body_bytes(skyui_interface(n)) for n in spec()["menu_face"]["movies"])
    return "".join(v for k, v in menu_cover.translation_table().items() if k.encode() + b"\0" in blob)


def swf_body_bytes(raw: bytes) -> bytes:
    from tools.ui_theme import swf
    return swf.read(raw).body()


def glyph_faults(s: dict) -> list[str]:
    """The start menu's face holds a glyph for every character the menu shows (owner, chat, 2026-12-18: the menu in
    IM Fell Double Pica)."""
    from fontTools.ttLib import TTFont
    face = s["fonts"]["maps"]["$StartMenuFont"]
    cmap = TTFont(source("fonts/" + s["fonts"]["faces"][face])).getBestCmap()
    missing = sorted({c for c in menu_strings() if not c.isspace() and ord(c) not in cmap})
    return [f"{face} has no glyph for {''.join(missing)!r}, which the start menu shows"] if missing else []


def shapes(out: Path, root: Path | None = None) -> list[str]:
    """Both menus as built, drawn off the game at every screen shape (menu_cover.SHAPES): a fault for any pixel the
    picture leaves uncovered and for a loading screen whose fact puts no text on the screen."""
    faults = []
    rows = menu_cover.render_shapes(folder(root), out)
    for r in rows:
        if r["uncovered_px"]:
            faults.append(f"{r['menu']} at {r['shape']}: {r['uncovered_px']} pixels not covered by the picture")
        if r["menu"] == "loadingmenu" and r["text_px"] < 500:
            faults.append(f"loadingmenu at {r['shape']}: the fact shows no text on the screen ({r['text_px']} px)")
    print(json.dumps([{k: v for k, v in r.items()} for r in rows]))
    return faults


def check(root: Path | None = None) -> list[str]:
    base = folder(root); faults = []
    s = spec()
    for p in (TEX_LOAD, TEX_MENU, NORMAL, LOADPLATE_NIF, *LOGOS, "interface/" + s["fonts"]["library"],
              "interface/fontconfig.txt", "interface/loadingmenu.swf", "interface/startmenu.swf"):
        if not (base / p).exists():
            faults.append(f"missing {p}")
    if faults:
        return faults
    for t in (TEX_LOAD, TEX_MENU):
        raw = (base / t).read_bytes()
        h, w, mips = (int.from_bytes(raw[o:o + 4], "little") for o in (12, 16, 28))
        if raw[:4] != b"DDS " or mips != max(w, h).bit_length():
            faults.append(f"{t}: not a DDS with its full mip chain")
    fc = (base / "interface/fontconfig.txt").read_text(encoding="utf-8")
    for k, v in s["fonts"]["maps"].items():
        if f'map "{k}" = "{v}" Normal' not in fc:
            faults.append(f"fontconfig: {k} is not mapped to {v}")
    if f'fontlib "Interface\\{s["fonts"]["library"]}"' not in fc:
        faults.append("fontconfig: our library is not loaded")
    stp = json.loads((base / ".stamp").read_text())
    if stp.get("r_gaps"):
        faults.append(f"the R's junction still has {stp['r_gaps']} dark pixels")
    for f in ("loadingmenu.swf", "startmenu.swf"):
        if (base / "interface" / f).read_bytes()[:3] not in (b"FWS", b"CWS", b"GFX", b"CFX"):
            faults.append(f"{f} is not a movie")
    if menu_cover.locked_text((base / "interface/loadingmenu.swf").read_bytes()):
        faults.append("loadingmenu.swf: the fact's fader is still pinned to the bottom right (Lock BR): the fact is "
                      "drawn below the screen")
    faults += one_face_faults(base, s)
    for face, lic in s["fonts"].get("licences", {}).items():
        if not (base / LICENCES / lic).exists():
            faults.append(f"{face}: its licence text {lic} is not sent with the font")
    faults += glyph_faults(s)
    colour = s.get("selector", {}).get("colour")
    if colour and list_pushes((base / "interface" / "startmenu.swf").read_bytes(), colour) != sum(LIST_PUSHES.values()):
        faults.append(f"the list's text is not {tuple(colour)}, the colour selector.colour asks for")
    names = s.get("list", {}).get("names", {})
    if names:
        held = entry_names((base / "interface" / "startmenu.swf").read_bytes())
        faults += [f"the list entry {k} is not shown as {v!r}" for k, v in names.items() if k in held or v not in held]
    faults += face_faults(base, s)
    want = bool(s.get("selector", {}).get("mark"))
    if selector_swapped((base / "interface/startmenu.swf").read_bytes()) != want:
        faults.append("startmenu.swf: the selector is " + ("SkyUI's, not our mark" if want else "swapped, but menus.json names no mark"))
    for f in ("loadingmenu.swf", "startmenu.swf"):
        if bad := menu_cover.undrawn((base / "interface" / f).read_bytes()):
            faults.append(f"{f}: bitmap {bad} is a JPEG tag or over {menu_cover.TILE} px: not known to draw in the game")
        if b"ArgoniaPicture\0" not in swf_body(base / "interface" / f):
            faults.append(f"{f}: the picture that covers the screen is not in the movie")
    for k in (TEX_LOAD.replace("/", "\\"),):
        if k.encode() not in (base / LOADPLATE_NIF).read_bytes():
            faults.append(f"{LOADPLATE_NIF} does not name {k}")
    m = plate_measures()
    for k in ("loading_text", "level_bar", "menu_list", "version"):
        if m[k]["after"] > 0.02 * max(1, m[k]["before"]):
            faults.append(f"the plate's {k}: {m[k]['after']} marks left of {m[k]['before']}")
    if m["r_gaps"]:
        faults.append(f"the R's junction has {m['r_gaps']} dark pixels")
    print(json.dumps({"stamp": stp.get("stamp"), "glyphs": stp.get("glyphs"), **m}))
    return faults


def render(out: Path) -> dict:
    """Stills of both screens at 1600 x 900, made outside the game: the plates as built, the main menu's list set in
    the menu face where startmenu.swf puts it (right, 5% from the edge), a fact set in the loading face where the
    recipe puts the field. The game's own text layout is Scaleform's; the walker checks it against these."""
    from PIL import Image, ImageDraw, ImageFont
    s = spec(); out.mkdir(parents=True, exist_ok=True); k = 1600 / 1280
    mp = menuplate(); d = ImageDraw.Draw(mp)
    mf = ImageFont.truetype(str(source("fonts/" + s["fonts"]["faces"][s["fonts"]["maps"]["$StartMenuFont"]])), 30)
    y = 500
    c = tuple(s.get("selector", {}).get("colour") or (255, 255, 255))
    for i, item in enumerate(("Continue", "New", "Load", "Creations", "Credits", "Quit")):
        # the chosen entry at full strength, the others at SkyUI's _alpha 60 over the plate
        mask = Image.new("L", mp.size); ImageDraw.Draw(mask).text((1600 - 0.05 * 1600, y), item, font=mf, fill=255, anchor="ra")
        mp.paste(Image.new("RGB", mp.size, c), mask=mask if i == 1 else mask.point(lambda v: v * 60 // 100))
        y += 40
    mp.save(out / "main-menu.png")
    lp = loadplate(); d = ImageDraw.Draw(lp); lm = s["loading_menu"]
    lf = ImageFont.truetype(str(source("fonts/" + s["fonts"]["faces"][s["fonts"]["face"]])), round(lm["size"] * k * 1.05))
    facts = json.loads((ROOT / "story" / "lore" / "loading-facts.json").read_text())["facts"]
    text = next(f["text"] for f in facts if f["id"] == "fact.hist-one-mind")
    words, lines, cur = text.split(), [], ""
    for w in words:
        if lf.getlength((cur + " " + w).strip()) > lm["width"] * k:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = lm["top"] * k + 30
    for ln in lines:
        d.text((lm["centre_x"] * k, y), ln, font=lf, fill=tuple(int(lm["colour"][i:i + 2], 16) for i in (1, 3, 5)), anchor="ma")
        y += lm["size"] * k * 1.75
    lp.save(out / "loading.png")
    return {"main-menu": str(out / "main-menu.png"), "loading": str(out / "loading.png")}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("build", "check", "render", "shapes", "screens"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--out", type=Path, default=ROOT / "out" / "menus")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        print(f"menus: {build(force=a.force)} ({folder()})"); return 0
    if a.cmd == "screens":
        print("\n".join(menu_cover.render_screens(folder(), a.out / "screens"))); return 0
    if a.cmd in ("check", "shapes"):
        faults = check() if a.cmd == "check" else shapes(a.out / "shapes")
        for f in faults:
            print("FAIL", f)
        return 1 if faults else 0
    print(json.dumps(render(a.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

