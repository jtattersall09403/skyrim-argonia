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
In the game `Stage.visibleRect` is the whole screen, whatever its shape: in his still of a 1280 x 1024 frame (#131,
2026-12-19) the title's capitals stand 131 stage px below the frame's top edge, as they do at 16:9.

A picture is carried as DefineBitsLossless2 tiles no larger than the title's bitmap, never as a JPEG tag. The game drew
nothing for one 1600 x 900 DefineBitsJPEG2 while the title beside it, a 700 x 160 lossless bitmap in the same holder,
stood in its place (his still of 2026-12-27, 1280 x 1024 frame): what showed was the scene's own plane (logo.nif, one
16:9 shape: spec `planes.menu`) with the scene's smoke over it, black above it and smoke below. The exe says "libjpeg
not included", "Jpeg System is not installed - can't load jpeg image data"; no movie in the load order holds a JPEG tag,
and their largest bitmap is 645 x 334. `undrawn` is the check on both.
Everything here is bytecode and tags we write into the player's movie (0014); nothing is compiled by Flash.

    python -m tools.newart.menu_cover render --out out/menus/shapes   # both menus at every shape, off the game
"""
from __future__ import annotations

from pathlib import Path
import struct

import numpy as np

from tools.ui_theme import swf
from tools.ui_theme.avm1 import GET_VARIABLE, SET_MEMBER, Asm, Ref

DEFINE_SHAPE, DEFINE_SPRITE, PLACE_OBJECT2, EXPORT_ASSETS = 2, 39, 26, 56
JPEG_TAGS = {6, 21, 35, 90}   # DefineBits, DefineBitsJPEG2, 3 and 4
TILE = (700, 160)             # the largest bitmap of ours seen drawn in the game (the title, px): no tile is larger
DO_ACTION, SHOW_FRAME, END = 12, 1, 0
DEFINE_TAGS = {2, 6, 10, 11, 13, 14, 20, 21, 22, 32, 33, 34, 35, 36, 37, 39, 46, 48, 60, 75, 83, 84, 87, 90, 91}
SUB, MUL, DIV, DEFINE_LOCAL, EQUALS2, CALL_METHOD, POP = 0x0B, 0x0C, 0x0D, 0x3C, 0x49, 0x52, 0x17
BACK = "ArgoniaBack"          # the root clip that holds the picture and the title, under everything of the menu
START = "_root.MenuHolder.Menu_mc"   # the start menu's own object
# the start menu's states with a panel over the title and the list (StartMenu.as, its timeline's labels): the characters,
# the saves, the add-ons, their confirm texts, the quit and new-game question and the login. Each ends in "Main" by an EndAnim, in which the title and the
# list come back; the EndAnims here go back to a panel.
PANEL_STATES = (*(s + a for s in ("MainConfirm", "CharacterLoad", "CharacterSelection", "SaveLoad", "SaveLoadConfirm",
                                  "DeleteSaveConfirm", "DLC", "MarketplaceConfirm", "Login") for a in ("", "StartAnim")),
                "CharacterLoadEndAnim", "SaveLoadEndAnim", "SaveLoadConfirmEndAnim", "DeleteSaveConfirmEndAnim",
                "MarketplaceConfirmEndAnim")
BACK_DEPTH = -16384           # the lowest depth a script may use; the movie's own placements start at -16383

# the shapes the off-game proof draws: name, width, height. inner-screen: what the Honor Magic V5 asks the stream for,
# unfolded (sunshine-prep.log); inner-on-5x4: the desktop its first streams were given; cover-screen: the phone folded
SHAPES = (("4x3", 1600, 1200), ("near-square", 1400, 1300), ("inner-screen", 2340, 2160), ("inner-on-5x4", 1280, 1024),
          ("cover-screen", 2376, 1060), ("16x9", 1920, 1080), ("21x9", 2520, 1080),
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


def undrawn(blob: bytes) -> list[int]:
    """The ids of the movie's bitmaps not known to draw in the game: every JPEG tag, and in a clip of ours (an id from
    65000) every bitmap over TILE."""
    out = []
    for t in swf.read(blob).tags:
        if t.code in JPEG_TAGS:
            out.append(struct.unpack_from("<H", t.data)[0])
        elif t.code in (20, 36):
            i, _, w, h = struct.unpack_from("<HBHH", t.data)
            if i >= 65000 and (w > TILE[0] or h > TILE[1]):
                out.append(i)
    return out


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


def tiles(w: int, h: int) -> list[tuple[int, int, int, int]]:
    """The picture cut into boxes (x0, y0, x1, y1) no larger than TILE, each running 2 px under its right and lower
    neighbours, so no seam shows where smoothed edges meet."""
    nx, ny = -(-w // (TILE[0] - 2)), -(-h // (TILE[1] - 2))
    xs, ys = [w * i // nx for i in range(nx + 1)], [h * i // ny for i in range(ny + 1)]
    return [(xs[i], ys[k], min(xs[i + 1] + 2, w), min(ys[k + 1] + 2, h)) for k in range(ny) for i in range(nx)]


def sprite(char_id: int, shapes: list[tuple[int, int, int]]) -> swf.Tag:
    """DefineSprite holding each shape (id, x, y in px): PlaceObject2 (character, matrix) a depth each, ShowFrame, End."""
    places = b""
    for depth, (shape, x, y) in enumerate(shapes, 1):
        m = swf.BitWriter(); nb = swf.sbits(x * 20, y * 20)
        m.u(0, 1); m.u(0, 1); m.u(nb, 5); m.s(x * 20, nb); m.s(y * 20, nb)      # no scale, no rotation; translation
        places += swf.Tag(PLACE_OBJECT2, bytes([0x06]) + struct.pack("<HH", depth, shape) + m.flush()).encode()
    body = struct.pack("<HH", char_id, 1) + places + swf.Tag(SHOW_FRAME, b"").encode() + swf.Tag(END, b"").encode()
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
    of the picture) held at the same fraction of the screen; the title pinned to the visible right, `right` stage px in,
    at `top` of 720 of the screen's height and `scale`, shrunk only where the screen is narrower than it; the menu
    raised by `list_up` of the height a screen has over 720."""
    W, H = pic; fx, fy = focus
    b = Asm()
    b.push("r").path("Stage.visibleRect").op(DEFINE_LOCAL)
    b.path("r").push(None).op(EQUALS2).jump("done", cond=True)              # not drawn yet
    for k in ("x", "y", "width", "height"):
        _local(b, {"x": "rx", "y": "ry", "width": "rw", "height": "rh"}[k], "@r." + k)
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
        _member(b, "t", "_y", "@ry", "@rh", 720, "/", title["top"], "*", "+")
        # the menu hangs from the bottom right corner as Lock("BR") pins it; on a taller screen it is raised whole, so
        # that the list's middle stands at the same fraction of the height as at 16:9 (his #131 note: "oddly far
        # down"). The whole holder and never the list alone: the list's own timeline scrolls it and fades it
        _member(b, "_root.MenuHolder", "_y", "@ry", "@rh", "+", "@Stage.safeRect.y", "-", 720, "@rh", "-", title["list_up"], "*", "+")
        # the title fades with the menu, and gives way with the list while a panel is open over them
        _local(b, "m", "@" + START)
        _member(b, "t", "_alpha", "@m._alpha")
        _local(b, "open", "," + ",".join(PANEL_STATES) + ",")
        _local(b, "state", ",", "@m.strCurrentState", "+", ",", "+")
        b.push("clear").call("open", "indexOf", Ref("state"), keep=True).push(-1).op(EQUALS2).op(DEFINE_LOCAL)
        _member(b, "t", "_visible", "@clear")
        _member(b, "m.MainListHolder", "_visible", "@clear")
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
    w, h = picture.size
    cut = tiles(w, h); ids = free_ids(movie, 6 + 2 * len(cut)); more = ids[6:]
    rgba = np.dstack([np.asarray(picture.convert("RGB")), np.full((h, w), 255, "u1")]); tags = []
    for k, (x0, y0, x1, y1) in enumerate(cut):
        tags += [lossless_tag(more[2 * k], rgba[y0:y1, x0:x1].copy()), bitmap_shape(more[2 * k + 1], more[2 * k], x1 - x0, y1 - y0)]
    # drawn last to first, so each tile's own edge lies over its neighbours' 2 px
    tags.append(sprite(ids[2], [(more[2 * k + 1], cut[k][0], cut[k][1]) for k in reversed(range(len(cut)))]))
    pairs = [(ids[2], "ArgoniaPicture")]
    if title_rgba is not None:
        th, tw = title_rgba.shape[:2]
        tags += [lossless_tag(ids[3], title_rgba), bitmap_shape(ids[4], ids[3], tw, th), sprite(ids[5], [(ids[4], 0, 0)])]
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


def polyfill(width: int, height: int) -> Asm:
    """Ruffle has no Stage.visibleRect or Stage.safeRect: the render sets them as the game gives them (the part of the
    stage the whole screen shows; no safe margin)."""
    a = Asm()
    a.set("Stage", "scaleMode", "showAll")
    a.set("Stage", "visibleRect", visible_rect(width, height))
    a.set("Stage", "safeRect", {"x": 0, "y": 0, "width": 1280, "height": 720})
    return a


def vanilla_fonts() -> bytes:
    """The game's own interface/fonts_en.swf, the library its fontconfig names."""
    from tools.places.assets.resolve import default
    return default().read("interface/fonts_en.swf")


def _face(t: swf.Tag) -> str:
    return t.data[5:5 + t.data[4]].rstrip(b"\0").decode("latin-1")


def render_fonts(menus_dir, into) -> Path:
    """gfxfontlib for Ruffle, which reads no fontconfig: the faces of our library and of the game's own, each exported
    under every $-name the built fontconfig maps to it, so a field shows the face the game would give it (Futura for a
    name nobody mapped to ours)."""
    d = Path(menus_dir) / "interface"
    m = swf.read((d / "fonts_argonia.swf").read_bytes())
    fonts = {_face(t): t for t in m.tags if t.code == 75}
    nid = max(struct.unpack_from("<H", t.data)[0] for t in fonts.values()) + 1
    for t in swf.read(vanilla_fonts()).tags:
        if t.code == 75 and _face(t) not in fonts:
            fonts[_face(t)] = swf.Tag(75, struct.pack("<H", nid) + t.data[2:], True); nid += 1
    maps = fontconfig_maps(d / "fontconfig.txt", *library_faces(d / "fonts_argonia.swf"))
    pairs = [(struct.unpack_from("<H", fonts[v].data)[0], n) for k, v in maps.items() for n in {k, v}]
    head = [t for t in m.tags if t.code in (69, 9)]
    m.tags = head + list(fonts.values()) + [export(pairs), swf.Tag(SHOW_FRAME, b""), swf.Tag(END, b"")]
    out = Path(into) / "fonts_render.swf"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(m.to_bytes())
    return out


MAGENTA = (255, 0, 255)


def library_faces(lib: Path) -> tuple[set, set]:
    """The faces the two libraries of the built fontconfig hold: ours and the game's."""
    return ({_face(t) for t in swf.read(lib.read_bytes()).tags if t.code == 75},
            {_face(t) for t in swf.read(vanilla_fonts()).tags if t.code == 75})


def fontconfig_maps(fontconfig: Path, *held: set) -> dict[str, str]:
    """The built fontconfig's maps whose face a library holds ({"$StartMenuFont": "IM Fell Double Pica", ...})."""
    import re
    held = set().union(*held)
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


def draw(src, out, script: Asm, width: int, height: int, bare: bool, fontlib, table: dict | None = None,
         frame: int = 60) -> None:
    """One still by Ruffle's exporter. The menus' root timelines play their own fades and stop (the loading menu's
    root is its fade), so flash_still's appended capture frames are never reached: the driving script runs in frame
    1 instead, and the text is hidden (bare) by a clip's onEnterFrame, every frame, so it holds whatever the movie
    does after. The still is the 60th frame, or the one asked for."""
    import shutil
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
        for part in Path(src).parent.glob("skyui/*.swf"):   # what a menu loads beside itself (the journal's config page)
            (t / "skyui").mkdir(exist_ok=True); shutil.copyfile(part, t / "skyui" / part.name)
        (t / "gfxfontlib.swf").write_bytes(Path(fontlib).read_bytes())
        r = fs.export([str(fs.EXPORTER), str(t / Path(src).name.lower()), str(Path(tmp) / "shot.png"), "--silent",
                       "--frames", "1", "--skipframes", str(frame), "--width", str(width), "--height", str(height)], t)
        if "argonia: driven" not in r.stderr or not (Path(tmp) / "shot.png").is_file():
            raise RuntimeError(f"menu_cover: the still was not drawn: {r.stderr[-600:]}")
        Path(out).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(Path(tmp) / "shot.png", out)


# setupMainMenu's flags the engine would pass, all on but the entries the game was seen not to show (walk record,
# main menu at game start: New, Load, Creations, Credits, Quit): 5 add-ons, 6 help, 7 the mod manager (a second Creations)
STAND_IN_OFF = (5, 6, 7)


def render_shapes(menus_dir, out, shapes=SHAPES, fact: str = FACT) -> list[dict]:
    """Both menus as built (menus_dir/interface) drawn by Ruffle at each screen shape, Stage.visibleRect set as
    showAll gives it: the start menu on its main list, the loading menu with a fact. Returns, per still, how much
    of the screen the picture leaves uncovered and how many light text pixels the fact puts on the screen."""
    from pathlib import Path
    from PIL import Image
    menus_dir, out = Path(menus_dir), Path(out); out.mkdir(parents=True, exist_ok=True)
    lib = render_fonts(menus_dir, out / "_fonts")
    movies = out / "_movies" / "interface"; movies.mkdir(parents=True, exist_ok=True)
    maps = fontconfig_maps(menus_dir / "interface" / "fontconfig.txt",
                           *library_faces(menus_dir / "interface" / "fonts_argonia.swf"))
    table = translation_table()
    for menu in ("startmenu", "loadingmenu"):   # the screen behind the movie painted magenta: a pixel left so is bare
        m = swf.read((menus_dir / "interface" / f"{menu}.swf").read_bytes())
        # a bitmap the game's player cannot read is not drawn here either (Ruffle reads JPEG tags, the game does not)
        m.tags = [t for t in m.tags if t.code != 9 and t.code not in JPEG_TAGS]
        m.tags.insert(1 if m.tags[0].code == 69 else 0, swf.Tag(9, bytes(MAGENTA)))   # after FileAttributes
        as_fontconfig(m, maps)
        (movies / f"{menu}.swf").write_bytes(m.to_bytes())
    rows = []
    for name, w, h in shapes:
        for menu in ("startmenu", "loadingmenu"):
            for bare in (False, True):
                a = polyfill(w, h)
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


# --- the screens behind the first, off the game --------------------------------------------------------------------



def _start_open(a: Asm) -> None:
    a.call("_root", "InitExtensions")
    a.call(START, "SetPlatform", 0, False)
    a.set(START + ".SaveLoadListHolder", "platform", 0)
    a.call(START, "StartState", "Main")
    a.call(START, "setupMainMenu", *[i not in STAND_IN_OFF for i in range(14)])


def _start_list(a: Asm, state: str, entries: list) -> None:
    _start_open(a)
    p = START + ".SaveLoadListHolder"
    a.set(p, "isSaving", False)
    a.set(p + ".List_mc", "entryList", entries)
    a.call(p + ".List_mc", "InvalidateData")
    a.call(START, "StartState", state)


def _characters(a: Asm) -> None:
    # the saves' own panel with its character flag set: the game opens it by way of its save files, which Ruffle has not
    _start_list(a, "SaveLoad", [{"text": n, "id": i, "flags": 0} for i, n in
                                enumerate(("Tsleeixth of Ash...", "Swims-In-Still-W...", "Prisoner"))])
    a.set(START + ".SaveLoadListHolder", "isShowingCharacterList", True)


def _saves(a: Asm) -> None:
    _start_list(a, "SaveLoad", [{"text": n, "fileNum": 900 + i, "name": "Tsleeixth", "raceName": "Argonian", "level": 24,
                                 "playTime": "103 h 41 m", "dateString": "27/12/2026 12:24"} for i, n in
                                enumerate(("Ashgate Landing", "Helstrom", "Gideon South Wat...", "Argonia", "Lilmoth",
                                           "Wild Kothringi C..."))])
    p = START + ".SaveLoadListHolder"
    a.set(p + ".List_mc", "selectedIndex", 0)
    for k, v in (("textField", "Tsleeixth, Argonian, Level 24"), ("PlayTimeText", "103 h 41 m"), ("DateText", "27/12/2026 12:24")):
        a.set(f"{p}.PlayerInfoText.{k}", "text", v)


def _late(*calls):
    """The start menu opened, then each (frame, method, arguments) of it called on that frame, as a player's presses come:
    one after the other's timeline has settled."""
    def script(a: Asm) -> None:
        _start_open(a)
        a.call("_root", "createEmptyMovieClip", "__late", 1046000)
        a.set("_root.__late", "n", 0)
        b = Asm(); _member(b, "this", "n", "@this.n", 1, "+")
        for i, (frame, method, *args) in enumerate(calls):
            b.path("this.n").push(frame).op(EQUALS2).op(0x12).jump(f"no{i}", cond=True)
            b.call(START, method, *args).label(f"no{i}")
        a.function("__lateTick", [], b)
        a.set("_root.__late", "onEnterFrame", Ref("__lateTick"))
    return script


def _message(a: Asm) -> None:
    # the focus is the game's controllers', which Ruffle has none of: its handler then searches without end (18 GB)
    a.set("_root.MessageMenu", "setFocusToButton", None)
    # Scaleform's numLines and getLineMetrics, by which the box takes its width from its text; Ruffle has neither
    a.function("__lineMetrics", [], Asm().value({"width": Ref("this.textWidth")}).op(0x3E))
    a.set("_root.MessageMenu.Message", "numLines", 1)
    a.set("_root.MessageMenu.Message", "getLineMetrics", Ref("__lineMetrics"))
    a.call("_root.MessageMenu", "InitExtensions")
    a.call("_root.MessageMenu", "SetMessage", "Are you sure you want to load this game? All unsaved progress will be lost.", False)
    a.call("_root.MessageMenu", "setupButtons", True, "Yes", "No")


def _map(a: Asm) -> None:
    # the map movie draws only its bar and the marker's card: the world behind it is the game's own 3D scene
    a.call("_root", "InitExtensions")
    a.call("_root", "SetPlatform", 0, False)
    a.call("_root.WorldMap", "onResize")   # its frame ran before the screen's shape was set: the bar is put again
    a.call("_root.WorldMap", "SetDateString", "Sundas, 12:44 AM, 27th of Last Seed, 4E 201")


SCREENS = (("start", "startmenu.swf", _start_open), ("load-characters", "startmenu.swf", _characters),
           ("load-saves", "startmenu.swf", _saves),
           *((f"state-{st}", "startmenu.swf", _late((8, "StartState", st)))
             for st in ("CharacterSelection", "DLC", "MarketplaceConfirm")),
           *((f"state-{st}", "startmenu.swf", _late((8, "StartState", "SaveLoad"), (25, "StartState", st)))
             for st in ("SaveLoadConfirm", "DeleteSaveConfirm")),
           ("quit", "startmenu.swf", _late((8, "ShowConfirmScreen", "Quit to desktop?  Any unsaved progress will be lost."))),
           ("back-quit", "startmenu.swf", _late((8, "ShowConfirmScreen", "Quit?"), (30, "EndState"))),
           ("back-characters", "startmenu.swf", _late((8, "StartState", "CharacterSelection"), (30, "EndState"))),
           ("back-add-ons", "startmenu.swf", _late((8, "StartState", "DLC"), (30, "EndState"))),
           ("faded", "startmenu.swf", _late((8, "FadeOutAndCall"))),
           ("message-box", "messagebox.swf", _message), ("system", "quest_journal.swf", "system-main"),
           ("system-settings", "quest_journal.swf", "system-settings"),
           ("system-load", "quest_journal.swf", "system-load"),
           ("map", "map.swf", _map),
           ("credits", "creditsmenu.swf", lambda a: None), ("login", "bethesdanetlogin.swf", lambda a: None))


def render_screens(menus_dir, out, shapes=SHAPES, only=()) -> list[str]:
    """Every menu in the menu face as built, opened as the game opens it, drawn at each screen shape,
    one exporter run at a time and one movie to a run, so no two menus are ever held together."""
    from tools.places.assets.resolve import default
    menus_dir, out = Path(menus_dir), Path(out)
    d = menus_dir / "interface"; lib = render_fonts(menus_dir, out / "_fonts")
    maps = fontconfig_maps(d / "fontconfig.txt", *library_faces(d / "fonts_argonia.swf"))
    movies = out / "_movies" / "interface"; movies.mkdir(parents=True, exist_ok=True)
    table, made = translation_table(), []
    (movies / "skyui").mkdir(exist_ok=True)
    (movies / "translate_english.txt").write_text("".join(f"{k}\t{v}\n" for k, v in table.items()), encoding="utf-16")
    for part in ("configpanel.swf", "buttonart.swf", "mapmarkerart.swf"):   # a movie whose import is missing never runs
        f = d / "skyui" / part
        m = swf.read(f.read_bytes() if f.exists() else default().read("interface/skyui/" + part))
        as_fontconfig(m, maps); merge_imports(m); (movies / "skyui" / part).write_bytes(m.to_bytes())
    for key, name, script in SCREENS:
        if only and key not in only:
            continue
        f = d / name
        m = swf.read(f.read_bytes() if f.exists() else default().read("interface/" + name))
        # the journal puts the mod configuration page and itself at one depth; Ruffle then draws only the first
        m.tags = [t for t in m.tags if t.code not in JPEG_TAGS and not (t.code == 26 and b"ConfigPanelFader" in t.data)]
        as_fontconfig(m, maps); merge_imports(m)
        (movies / name).parent.mkdir(parents=True, exist_ok=True); (movies / name).write_bytes(m.to_bytes())
        blob = m.body()
        for shape, w, h in shapes:
            png = out / f"{key}-{shape}.png"
            if isinstance(script, str):   # the journal plays on past its first frame, as flash_still drives it
                from tools.ui_theme import flash_still
                flash_still.render(movies / name, png, state=script, width=w, height=h, roots=[movies], gfxfontlib=lib)
                made.append(str(png))
                continue
            a = polyfill(w, h); script(a)
            draw(movies / name, png, a, w, h, False, lib, {k: v for k, v in table.items() if k.encode() in blob})
            made.append(str(png))
    return made
