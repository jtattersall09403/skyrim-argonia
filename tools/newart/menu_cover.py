"""The menus' picture covers the whole screen at any shape (owner, #128, 2026-12-18: "Do want our main menu screen to
always cover full screen whatever the viewport shape"; "Don't want to resize the image as it'll stretch it").

How Skyrim's menus meet a screen that is not 16:9, read from the player's files (SkyUI's startmenu.swf and
loadingmenu.swf, Shared/GlobalFunc.as, StartMenu.as, LoadingMenu.as): a menu is a 1280 x 720 stage; Bethesda pins each
part to a corner of `Stage.visibleRect` (the part of the stage the screen shows, in stage pixels) less
`Stage.safeRect` by `MovieClip.Lock`; the loading menu sets `Stage.scaleMode = "showAll"`. A picture drawn by the 3D
scene behind the movie (the logo model, a loading screen's model) is one fixed shape and leaves bars on another
screen (his phone's near-square screen showed the old menu above and below ours).

So the picture is drawn by the movie itself: a clip at the bottom of the root, scaled evenly each frame until it
fills `Stage.visibleRect` both ways (cover: cropped, never stretched, never letterboxed), its focus point kept in
view; the menu's title is its own clip pinned to the visible top right as Bethesda pins the list to the bottom right.
Everything here is bytecode and tags we write into the player's movie (0014); nothing is compiled by Flash.

    python -m tools.newart.menu_cover render --out out/menus/shapes   # both menus at every shape, off the game
"""
from __future__ import annotations

import io
from pathlib import Path
import struct

from tools.ui_theme import swf
from tools.ui_theme.avm1 import GET_VARIABLE, SET_MEMBER, Asm, Ref

DEFINE_SHAPE, DEFINE_BITS_JPEG2, DEFINE_SPRITE, PLACE_OBJECT2, EXPORT_ASSETS = 2, 21, 39, 26, 56
DO_ACTION, SHOW_FRAME, END = 12, 1, 0
DEFINE_TAGS = {2, 6, 10, 11, 13, 14, 20, 21, 22, 32, 33, 34, 35, 36, 37, 39, 46, 48, 60, 75, 83, 84, 87, 90, 91}
SUB, MUL, DIV, DEFINE_LOCAL, EQUALS2, CALL_METHOD, POP = 0x0B, 0x0C, 0x0D, 0x3C, 0x49, 0x52, 0x17
LESS2, NOT, RETURN = 0x48, 0x12, 0x3E
BACK = "ArgoniaBack"          # the root clip that holds the picture and the title, under everything of the menu
BACK_DEPTH = -16384           # the lowest depth a script may use; the movie's own placements start at -16383

# the shapes the off-game proof draws: name, width, height
SHAPES = (("4x3", 1600, 1200), ("near-square", 1400, 1300), ("phone", 2352, 2172), ("16x9", 1920, 1080), ("21x9", 2520, 1080),
          ("tall-9x16", 1080, 1920))


def used_ids(movie: swf.Movie) -> set[int]:
    return {struct.unpack_from("<H", t.data)[0] for t in movie.tags if t.code in DEFINE_TAGS and len(t.data) >= 2}


def free_ids(movie: swf.Movie, n: int) -> list[int]:
    used, out, k = used_ids(movie), [], 65000
    while len(out) < n:
        if k not in used:
            out.append(k)
        k += 1
    return out


def jpeg_tag(char_id: int, im, quality: int = 90) -> swf.Tag:
    b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=quality, optimize=True)
    return swf.Tag(DEFINE_BITS_JPEG2, struct.pack("<H", char_id) + b.getvalue(), True)


def lossless_tag(char_id: int, rgba) -> swf.Tag:
    return swf.Tag(swf.DEFINE_BITS_LOSSLESS2, swf.encode_lossless2(swf.Bitmap(char_id, rgba)), True)


def bitmap_shape(char_id: int, bitmap_id: int, w: int, h: int, twips: tuple[int, int] | None = None) -> swf.Tag:
    """DefineShape: a w x h pixel rectangle at (0,0) filled by the bitmap, one bitmap pixel to one stage pixel
    (clipped, smoothed fill 0x41; its matrix scales the bitmap's pixels to twips), or stretched over `twips`
    (width, height) when given."""
    W, H = twips or (w * 20, h * 20)
    sx, sy = (W << 16) // w, (H << 16) // h
    out = struct.pack("<H", char_id) + swf.rect(0, W, 0, H)
    m = swf.BitWriter()
    m.u(1, 1); nb = swf.sbits(sx, sy); m.u(nb, 5); m.s(sx, nb); m.s(sy, nb)   # HasScale: twips per bitmap pixel
    m.u(0, 1); m.u(0, 5)                                                                     # no rotation, no translation
    out += b"\x01\x41" + struct.pack("<H", bitmap_id) + m.flush() + b"\x00"                  # one fill, no lines
    r = swf.BitWriter()
    r.u(1, 4); r.u(0, 4)                                  # NumFillBits 1, NumLineBits 0
    r.u(0, 1); r.u(0, 1); r.u(0, 1); r.u(1, 1); r.u(0, 1); r.u(1, 1)   # style change: FillStyle1, MoveTo
    nb = swf.sbits(0); r.u(nb, 5); r.s(0, nb); r.s(0, nb); r.u(1, 1)   # move to (0,0); FillStyle1 = 1
    for dx, dy in ((W, 0), (0, H), (-W, 0), (0, -H)):
        nb = max(2, swf.sbits(dx, dy))
        r.u(1, 1); r.u(1, 1); r.u(nb - 2, 4); r.u(0, 1)    # straight edge, not general
        r.u(1 if dx == 0 else 0, 1); r.s(dy if dx == 0 else dx, nb)
    r.u(0, 6)                                              # end of shape
    return swf.Tag(DEFINE_SHAPE, out + r.flush(), True)


def sprite(char_id: int, shape_id: int) -> swf.Tag:
    """DefineSprite holding the shape at (0,0): PlaceObject2 (character, depth 1), ShowFrame, End."""
    po = swf.Tag(PLACE_OBJECT2, bytes([0x02]) + struct.pack("<HH", 1, shape_id))
    body = struct.pack("<HH", char_id, 1) + po.encode() + swf.Tag(SHOW_FRAME, b"").encode() + swf.Tag(END, b"").encode()
    return swf.Tag(DEFINE_SPRITE, body, True)


def export(pairs: list[tuple[int, str]]) -> swf.Tag:
    return swf.Tag(EXPORT_ASSETS, struct.pack("<H", len(pairs)) + b"".join(struct.pack("<H", i) + n.encode() + b"\0"
                                                                            for i, n in pairs), True)


def _ex(a: Asm, *tokens) -> Asm:
    """Push a postfix expression: numbers, "@path" reads, + - * / and "max" (Math.max of the top two)."""
    ops = {"-": SUB, "*": MUL, "/": DIV, "+": 0x47}
    for t in tokens:
        if isinstance(t, str) and t.startswith("@"):
            a.path(t[1:])
        elif t in ops:
            a.op(ops[t])
        elif t == "max":
            a.push(2).path("Math").push("max").op(CALL_METHOD)
        else:
            a.push(t)
    return a


def _local(a: Asm, name: str, *tokens) -> None:
    a.push(name); _ex(a, *tokens); a.op(DEFINE_LOCAL)


def _member(a: Asm, obj: str, member: str, *tokens) -> None:
    a.path(obj).push(member); _ex(a, *tokens); a.op(SET_MEMBER)


def fit_function(pic: tuple[int, int], focus: tuple[float, float], title: dict | None) -> Asm:
    """__argoniaFit(): the picture (pic px) scaled evenly to cover Stage.visibleRect with its focus point (fractions
    of the picture) held at the same fraction of the screen; the title pinned to the visible top right, `right` and
    `top` stage px in from that corner, at `scale`, shrunk only where the screen is narrower than it."""
    W, H = pic; fx, fy = focus
    b = Asm()
    b.push("r").path("Stage.visibleRect").op(DEFINE_LOCAL)
    b.path("r").push(None).op(EQUALS2).jump("done", cond=True)              # not drawn yet
    # The screen's own shape, a = iSize W / iSize H, read through SKSE's skse.GetINISetting: in the game the
    # menu's Stage.visibleRect is the centred 16:9 part of a taller screen (his 2352 x 2172 still, #131), while the
    # movie draws past it. Without SKSE or the setting, a is visibleRect's own shape and nothing changes.
    _local(b, "a", "@r.width", "@r.height", "/")
    b.path("_global.skse").push(None).op(EQUALS2).jump("shaped", cond=True)
    b.push("sw").push("iSize W:Display", 1).path("_global.skse").push("GetINISetting")
    b.op(CALL_METHOD).op(DEFINE_LOCAL)
    b.push("sh").push("iSize H:Display", 1).path("_global.skse").push("GetINISetting").op(CALL_METHOD).op(DEFINE_LOCAL)
    _local(b, "q", "@sw", "@sh", "/")
    b.push(0).path("q").op(LESS2).op(NOT).jump("shaped", cond=True)        # not a number above 0
    _local(b, "a", "@q")
    b.label("shaped")
    _local(b, "rw", "@r.width", "@r.height", "@a", "*", "max")
    _local(b, "rh", "@r.height", "@r.width", "@a", "/", "max")
    _local(b, "rx", "@r.x", "@r.width", "@rw", "-", 2, "/", "+")
    _local(b, "ry", "@r.y", "@r.height", "@rh", "-", 2, "/", "+")
    _local(b, "s", "@rw", W, "/", "@rh", H, "/", "max")
    _local(b, "p", "@" + BACK + ".P")
    b.push("p").op(GET_VARIABLE).push("_xscale"); _ex(b, "@s", 100, "*"); b.op(SET_MEMBER)
    b.push("p").op(GET_VARIABLE).push("_yscale"); _ex(b, "@s", 100, "*"); b.op(SET_MEMBER)
    _member(b, "p", "_x", "@rx", "@rw", W, "@s", "*", "-", fx, "*", "+")
    _member(b, "p", "_y", "@ry", "@rh", H, "@s", "*", "-", fy, "*", "+")
    if title:
        tw = title["width"] * title["scale"]
        # k = min(scale, scale * (visible width - 2 * right) / tw): Math.min through max of negatives
        _local(b, "k", 0, title["scale"], "-", 0, "@rw", 2 * title["right"], "-", title["scale"], "*", tw, "/",
               "-", "max")
        _local(b, "k", 0, "@k", "-")
        _local(b, "t", "@" + BACK + ".T")
        b.push("t").op(GET_VARIABLE).push("_xscale"); _ex(b, "@k", 100, "*"); b.op(SET_MEMBER)
        b.push("t").op(GET_VARIABLE).push("_yscale"); _ex(b, "@k", 100, "*"); b.op(SET_MEMBER)
        _member(b, "t", "_x", "@rx", "@rw", "+", title["right"], "-", title["width"], "@k", "*", "-")
        _member(b, "t", "_y", "@ry", title["top"], "+")
        # the list, as StartMenu.InitExtensions' Lock("BR") pins it, on the screen's corner instead of visibleRect's
        _member(b, "_root.MenuHolder", "_x", "@rx", "@rw", "+", "@Stage.safeRect.x", "-")
        _member(b, "_root.MenuHolder", "_y", "@ry", "@rh", "+", "@Stage.safeRect.y", "-")
    b.label("done")
    return Asm().function("__argoniaFit", [], b)


def install_script(pic, focus, title) -> bytes:
    """Frame 1 of the root: the holder clip at the lowest depth, the picture (and the title) attached in it, and the
    fit run on every frame, so a change of screen or of Stage.visibleRect is followed at once."""
    a = Asm()
    a.out += fit_function(pic, focus, title).out
    a.call("_root", "createEmptyMovieClip", BACK, BACK_DEPTH)
    a.call(Ref(BACK), "attachMovie", "ArgoniaPicture", "P", 1)
    if title:
        a.call(Ref(BACK), "attachMovie", "ArgoniaTitle", "T", 2)
    a.set(BACK, "onEnterFrame", Ref("__argoniaFit"))
    a.callf("__argoniaFit")
    return a.bytes()


def add_cover(blob: bytes, picture, focus=(0.5, 0.5), title_rgba=None, title: dict | None = None) -> bytes:
    """The movie with the picture (a PIL image) drawn under everything it shows, covering the screen, and the title
    (RGBA array, placement dict: width px, scale, right, top) pinned to the visible top right."""
    movie = swf.read(blob)
    if movie.version < 6:
        raise SystemExit("menu_cover: the movie is older than SWF 6")
    ids = free_ids(movie, 6)
    w, h = picture.size
    tags = [jpeg_tag(ids[0], picture), bitmap_shape(ids[1], ids[0], w, h), sprite(ids[2], ids[1])]
    pairs = [(ids[2], "ArgoniaPicture")]
    if title_rgba is not None:
        th, tw = title_rgba.shape[:2]
        tags += [lossless_tag(ids[3], title_rgba), bitmap_shape(ids[4], ids[3], tw, th), sprite(ids[5], ids[4])]
        pairs.append((ids[5], "ArgoniaTitle"))
        title = {**title, "width": tw}
    tags += [export(pairs), swf.Tag(DO_ACTION, install_script((w, h), focus, title if title_rgba is not None else None),
                                    True)]
    first_show = next(i for i, t in enumerate(movie.tags) if t.code == SHOW_FRAME)
    movie.tags[first_show:first_show] = tags
    return movie.to_bytes()


def unlock_text(blob: bytes) -> tuple[bytes, bool]:
    """The loading menu with the fact's fader left where the recipe puts it: LoadingMenu.InitExtensions calls
    `LoadingTextFader.Lock("BR")`, which moves the fader to the visible bottom right and so carried the centred fact
    below the screen (16:9: its top at 764 - safeRect.y of 720). The class's "BR" constant (used by that call alone)
    becomes "--", which Lock matches to no corner; the level meter's "TR" is kept. Same length: no offset moves.
    Returns the movie and whether the constant was found exactly once in the class."""
    movie = swf.read(blob)
    for t in movie.tags:
        if t.code == 59 and b"\0LoadingTextFader\0" in t.data and b"\0Lock\0" in t.data:   # DoInitAction
            if t.data.count(b"\0BR\0") != 1:
                return blob, False
            t.data = t.data.replace(b"\0BR\0", b"\0--\0")
            return movie.to_bytes(), True
    return blob, False


def locked_text(blob: bytes) -> bool:
    """True while the loading menu's class still pins the fact's fader to a corner (the check's half)."""
    movie = swf.read(blob)
    return any(t.code == 59 and b"\0LoadingTextFader\0" in t.data and b"\0BR\0" in t.data for t in movie.tags)


# --- the off-game proof --------------------------------------------------------------------------------------------

def visible_rect(width: int, height: int, stage=(1280, 720)) -> dict:
    """What showAll shows of the stage on a width x height screen, in stage pixels (the stage fitted whole and
    centred; the rest of the screen is the stage's surround)."""
    sw, sh = stage
    k = min(width / sw, height / sh)
    vw, vh = width / k, height / k
    return {"x": (sw - vw) / 2, "y": (sh - vh) / 2, "width": vw, "height": vh}


def polyfill(width: int, height: int, skse: bool = True) -> Asm:
    """Ruffle has no Stage.visibleRect, Stage.safeRect or SKSE: the render sets them as the game gives them. In the
    game the menu's visibleRect is the 1280 x 720 stage itself, the screen's centred 16:9 part, whatever the screen's
    shape (his 2352 x 2172 still, #131: the title pinned to visibleRect's top and the list to its bottom sit at that
    band's edges, the list drawn past it), with a safe margin of 0; SKSE's skse.GetINISetting gives the screen's
    iSize W and iSize H. skse=False draws the movie as a game without SKSE would, his still's fault."""
    a = Asm()
    a.set("Stage", "scaleMode", "showAll")
    a.set("Stage", "visibleRect", {"x": 0, "y": 0, "width": 1280, "height": 720})
    a.set("Stage", "safeRect", {"x": 0, "y": 0, "width": 1280, "height": 720})
    if skse:
        body = Asm().path("n").push("iSize W:Display").op(EQUALS2).jump("w", cond=True)
        body.push(height).op(RETURN).label("w").push(width).op(RETURN)
        a.out += Asm().function("__argoniaIni", ["n"], body).out
        a.set("_global", "skse", {"GetINISetting": Ref("__argoniaIni")})
    return a


def render_fonts(menus_dir, into) -> Path:
    """gfxfontlib for Ruffle: our library with Alegreya Italic exported as $ArgoniaLoadingFont (what our fontconfig
    maps it to), and under the menus' other $-names (flash_still exports the first font so), so only a field that asks
    for $StartMenuFont, which as_fontconfig maps to its face, shows the menu face, as in the game."""
    from pathlib import Path
    m = swf.read((Path(menus_dir) / "interface" / "fonts_argonia.swf").read_bytes())
    fonts = [t for t in m.tags if t.code == 75]
    ids = [struct.unpack_from("<H", t.data)[0] for t in fonts]
    names = [t.data[5:5 + t.data[4]].rstrip(b"\0").decode("latin-1") for t in fonts]
    maps = fontconfig_maps(Path(menus_dir) / "interface" / "fontconfig.txt", Path(menus_dir) / "interface" / "fonts_argonia.swf")
    italic = ids[names.index(maps["$ArgoniaLoadingFont"])]
    # a field asking for any other $-name gets the italic, never the menu face: a list in the wrong face shows so
    order = [t for t in m.tags if t.code == 75 and struct.unpack_from("<H", t.data)[0] == italic]
    rest = [t for t in m.tags if t not in order]
    m.tags = [t for t in rest if t.code == 9] + order + [t for t in rest if t.code != 9]
    endi = next(i for i, t in enumerate(m.tags) if t.code == END)
    m.tags.insert(endi - 1, export([(italic, "$ArgoniaLoadingFont")]))
    out = Path(into) / "fonts_render.swf"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(m.to_bytes())
    return out


MAGENTA = (255, 0, 255)


def fontconfig_maps(fontconfig: Path, lib: Path) -> dict[str, str]:
    """The built fontconfig's maps whose face our library holds ({"$ArgoniaLoadingFont": "Alegreya Italic", ...})."""
    import re
    held = {t.data[5:5 + t.data[4]].rstrip(b"\0").decode("latin-1")
            for t in swf.read(lib.read_bytes()).tags if t.code == 75}
    out = {}
    for ln in fontconfig.read_text(encoding="utf-8").splitlines():
        m = re.match(r'map "([^"]+)" = "([^"]+)"', ln)
        if m and m.group(2) in held:
            out[m.group(1)] = m.group(2)
    return out


def as_fontconfig(m: swf.Movie, maps: dict[str, str]) -> int:
    """What Scaleform's fontconfig does, done to the render's copy (Ruffle reads no fontconfig): every text field's
    face "$Name" mapped to its font, and those fonts imported from the library by name. Returns fields changed."""
    n = 0
    for t in m.tags:
        if t.code == 37:
            d = t.data
            for k, v in maps.items():
                d = d.replace(f'face="{k}"'.encode(), f'face="{v}"'.encode())
            if d != t.data:
                t.data, t.long, n = d, True, n + 1
    names = sorted(set(maps.values()))
    ids = free_ids(m, len(names))
    body = b"gfxfontlib.swf\0\x01\x00" + struct.pack("<H", len(names))
    body += b"".join(struct.pack("<H", i) + v.encode() + b"\0" for i, v in zip(ids, names))
    at = max((k for k, t in enumerate(m.tags) if t.code == 71), default=1) + 1
    m.tags.insert(at, swf.Tag(71, body, True))
    return n


def translation_table() -> dict[str, str]:
    """The game's English interface strings ("$CONTINUE" -> "CONTINUE"): the load order's winning
    interface/translate_english.txt (the game's), and SkyUI's (measured: no translations/skyrim_english.txt)."""
    from tools.places.assets.resolve import default
    raw = b"".join((default().read(p) or b"").decode("utf-16", "replace").encode("utf-8") + b"\n"
                   for p in ("interface/translations/skyui_se_english.txt", "interface/translate_english.txt"))
    out = {}
    for line in raw.decode("utf-8").splitlines():
        k, _, v = line.partition("\t")
        if k.startswith("$") and v:
            out[k.strip()] = v.strip()
    return out


def merge_imports(m: swf.Movie) -> None:
    """Ruffle's exporter never runs a movie past a second ImportAssets2 of the same library (the loading menu has
    two from gfxfontlib.swf, measured: its first frame never ran): for the render only, the second's names join
    the first."""
    seen = {}
    for k, t in list(enumerate(m.tags)):
        if t.code != 71:
            continue
        url = t.data[:t.data.index(b"\0")]
        head = len(url) + 3
        n = struct.unpack_from("<H", t.data, head)[0]
        if url not in seen:
            seen[url] = t
            continue
        first = seen[url]; fh = head
        n0 = struct.unpack_from("<H", first.data, fh)[0]
        first.data = first.data[:fh] + struct.pack("<H", n0 + n) + first.data[fh + 2:] + t.data[head + 2:]
        t.code, t.data = 0xFFFF, b""
    m.tags = [t for t in m.tags if t.code != 0xFFFF]
FACT = ("The Hist are one mind with many trees; a hatchling who licks the sap at the Naming hears the whole "
        "of it for a breath and spends a life remembering.")


def draw(src, out, script: Asm, width: int, height: int, bare: bool, fontlib, table: dict | None = None) -> None:
    """One still by Ruffle's exporter. The menus' root timelines play their own fades and stop (the loading menu's
    root is its fade), so flash_still's appended capture frames are never reached: the driving script runs in frame
    1 instead, and the text is hidden (bare) by a clip's onEnterFrame, every frame, so it holds whatever the movie
    does after. The still is the 60th frame."""
    import shutil
    import subprocess
    import tempfile
    from pathlib import Path
    from tools.ui_theme import flash_still as fs
    from tools.ui_theme.avm1 import hide_text_function
    m = swf.read(Path(src).read_bytes())
    a = Asm(); a.out += script.out
    if table:   # Scaleform shows a "$KEY" text through the game's translation file; Ruffle shows it raw
        from tools.ui_theme.avm1 import translate_function
        a.out += translate_function(table).out
        a.call("_root", "createEmptyMovieClip", "__tr_mc", 1047000)
        a.out += Asm().function("__trTick", [], Asm().callf("__translate", Ref("_root"))).out
        a.set("_root.__tr_mc", "onEnterFrame", Ref("__trTick"))
    if bare:
        a.out += hide_text_function().out
        a.call("_root", "createEmptyMovieClip", "__bare", 1048000)
        b = Asm().callf("__hideText", Ref("_root"))
        a.out += Asm().function("__bareTick", [], b).out
        a.set("_root.__bare", "onEnterFrame", Ref("__bareTick"))
    a.push("argonia: driven").op(0x26)
    first_show = next(i for i, t in enumerate(m.tags) if t.code == SHOW_FRAME)
    m.tags.insert(first_show, swf.Tag(DO_ACTION, a.bytes(), True))
    fs.STAGE_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=fs.STAGE_DIR) as tmp:
        t = Path(tmp) / "interface"; t.mkdir()
        (t / Path(src).name.lower()).write_bytes(m.to_bytes())
        (t / "gfxfontlib.swf").write_bytes(fs.font_library(Path(fontlib)))
        r = subprocess.run([str(fs.EXPORTER), str(t / Path(src).name.lower()), str(Path(tmp) / "shot.png"), "--silent",
                            "--frames", "1", "--skipframes", "60", "--width", str(width), "--height", str(height)],
                           capture_output=True, text=True, timeout=300, cwd=t)
        if "argonia: driven" not in r.stderr or not (Path(tmp) / "shot.png").is_file():
            raise RuntimeError(f"menu_cover: the still was not drawn: {r.stderr[-600:]}")
        Path(out).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(Path(tmp) / "shot.png", out)


# setupMainMenu's flags the engine would pass, all on but the entries the game was seen not to show (walk record,
# main menu at game start: New, Load, Creations, Credits, Quit): 5 add-ons, 6 help, 7 the mod manager (a second Creations)
STAND_IN_OFF = (5, 6, 7)


def render_shapes(menus_dir, out, shapes=SHAPES, fact: str = FACT, skse: bool = True) -> list[dict]:
    """Both menus as built (menus_dir/interface) drawn by Ruffle at each screen shape, Stage.visibleRect set as
    showAll gives it: the start menu on its main list, the loading menu with a fact. Returns, per still, how much
    of the screen the picture leaves uncovered and how many light text pixels the fact puts on the screen."""
    import numpy as np
    from pathlib import Path
    from PIL import Image
    menus_dir, out = Path(menus_dir), Path(out); out.mkdir(parents=True, exist_ok=True)
    lib = render_fonts(menus_dir, out / "_fonts")
    movies = out / "_movies" / "interface"; movies.mkdir(parents=True, exist_ok=True)
    maps = fontconfig_maps(menus_dir / "interface" / "fontconfig.txt", menus_dir / "interface" / "fonts_argonia.swf")
    table = translation_table()
    for menu in ("startmenu", "loadingmenu"):   # the screen behind the movie painted magenta: a pixel left so is bare
        m = swf.read((menus_dir / "interface" / f"{menu}.swf").read_bytes())
        m.tags = [t for t in m.tags if t.code != 9]
        m.tags.insert(1 if m.tags[0].code == 69 else 0, swf.Tag(9, bytes(MAGENTA)))   # after FileAttributes
        as_fontconfig(m, maps)
        (movies / f"{menu}.swf").write_bytes(m.to_bytes())
    rows = []
    for name, w, h in shapes:
        for menu in ("startmenu", "loadingmenu"):
            for bare in (False, True):
                a = polyfill(w, h, skse)
                if menu == "startmenu":
                    a.call("_root", "InitExtensions")
                    a.call("_root.MenuHolder.Menu_mc", "StartState", "Main")
                    a.call("_root.MenuHolder.Menu_mc", "setupMainMenu", *[i not in STAND_IN_OFF for i in range(14)])
                else:
                    a.call("_root", "InitExtensions")
                    a.call("_root.Menu_mc", "SetLevelProgress", 7, 45, True)
                    a.call("_root.Menu_mc", "SetLoadingText", fact)
                    a.call("_root.Menu_mc", "FadeInMenu")
                f = out / f"{menu}-{name}{'-bare' if bare else ''}.png"
                blob = swf.read((movies / f"{menu}.swf").read_bytes()).body()   # the strings, uncompressed
                draw(movies / f"{menu}.swf", f, a, w, h, bare, lib,
                     {k: v for k, v in table.items() if k.encode() in blob})
            full = np.asarray(Image.open(out / f"{menu}-{name}.png").convert("RGB"), "f4")
            bare_ = np.asarray(Image.open(out / f"{menu}-{name}-bare.png").convert("RGB"), "f4")
            bare_px = int((np.abs(bare_ - np.array(MAGENTA, "f4")).sum(2) < 30).sum())
            text = int((np.abs(full - bare_).sum(2) > 60).sum())
            rows.append({"menu": menu, "shape": name, "w": w, "h": h, "uncovered_px": bare_px, "text_px": text,
                         "still": str(out / f"{menu}-{name}.png")})
    return rows
