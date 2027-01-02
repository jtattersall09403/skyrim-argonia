"""Every text of the game in the one face the owner chose (owner, #131, 2027-01-02: "Change all font everywhere to the one
I chose."; docs/design/menus.md, "One face everywhere"). tools/newart/menus.py builds it from menus.json `fonts` and `play`.

How a text of the game gets its face, read from the load order's files (2027-01-02):
  - a movie's field or code asks for a name ($EverywhereMediumFont, $SkyrimBooks), which interface/fontconfig.txt maps to
    a face of a library. Books ask in their own text (<font face='$HandwrittenFont'>). So the map decides nearly all;
  - a few movies carry a face inside them (`embedded`): each that draws Latin letters is exchanged for his in place;
  - the two menus drawn with no movie (SKSE Menu Framework's, Community Shaders') read a .ttf file (`files`).
A face kept as it is stands in menus.json `fonts.kept`, with why: handwriting, and the scripts and signs that are not ordinary letters.

IM Fell is wider than the Futura it takes the place of, so a field that neither grows nor shrinks with its text has its
letters set at the size its longest text fits at: a field that shows a $KEY by the game's own English for it, any other
by `play.longest`. Where the old face already ran over, the new one runs over no further."""
from __future__ import annotations

import functools
import re
import struct

LIBRARIES = re.compile(r"interface\\(fonts_[a-z]+|gfxfontlib)\.swf$")     # what the fontconfig loads, not a screen
NAME = re.compile(rb"\$(?:[A-Za-z_]*Font[A-Za-z_]*|SkyrimBooks[A-Za-z_]*)|ControllerButtons(?:Inverted)?")
FACE = re.compile(rb"face\s*=\s*\\?[\"']([^\"'\\]{1,60})[\"'\\]", re.I)
FONT_TAGS, ZONES, FONT_NAME, IMPORTS, EDIT_TEXT, STATIC = (48, 75), 73, 88, (57, 71), 37, (11, 33)
GUTTER = 2             # px Flash leaves at each side of a field


@functools.lru_cache(maxsize=1)
def load_order():
    """The load order without what this tree makes (a build must never read its own last output)."""
    from tools.places.assets.resolve import Resolver
    return Resolver(derived=None)


def movies() -> list[str]:
    """Every movie the load order holds, the libraries apart."""
    r = load_order()
    keys = {k for k in r.loose if k.startswith("interface\\")}
    for _, a in r.archives():
        keys |= {k.replace("/", "\\") for k in a.files if k.startswith("interface/")}
    return sorted(k for k in keys if k.endswith((".swf", ".gfx")) and not LIBRARIES.match(k))


def key_of(path: str) -> str:
    return "interface\\" + path.replace("/", "\\")


# --- what a movie asks for -------------------------------------------------------------------------------------------

def asked(blob: bytes) -> set[str]:
    """Every font name a movie imports, a field's text asks for, or its code gives."""
    from tools.ui_theme import swf
    out = set()
    for t in swf.read(blob).tags:
        if t.code in IMPORTS and b"gfxfontlib.swf\0" in t.data:
            at = t.data.index(b"\0") + (3 if t.code == 71 else 1)
            n, o = struct.unpack_from("<H", t.data, at)[0], at + 2
            for _ in range(n):
                e = t.data.index(b"\0", o + 2); out.add(t.data[o + 2:e].decode("latin-1")); o = e + 1
        elif t.code in (EDIT_TEXT, 12, 26, 39, 59):
            out |= {m.decode("latin-1") for m in (*NAME.findall(t.data), *(FACE.findall(t.data)))}
    return {n for n in out if n}


def carried(tag):
    """A face a movie carries, as swf.Font; one with no letters is a name the player's machine is asked for."""
    from tools.ui_theme import swf
    d = tag.data; n = 5 + d[4]
    if struct.unpack_from("<H", d, n)[0]:
        return swf.parse_define_font3(d)
    return swf.Font(struct.unpack_from("<H", d)[0], d[5:n].rstrip(b"\0").decode("latin-1"), {}, 0, 0, 0)


def shows_letters(font) -> bool:
    return not font.glyphs or any(c in font.glyphs for c in range(65, 91))


def embedded(blob: bytes) -> list[tuple[int, str, bool]]:
    """(id, name, whether it shows ordinary letters) of each face a movie carries."""
    from tools.ui_theme import swf
    return [(f.font_id, f.name, shows_letters(f)) for f in (carried(t) for t in swf.read(blob).tags if t.code in FONT_TAGS)]


def shows_text(blob: bytes) -> bool:
    """Whether a movie has anything that could draw a letter: a text field, static text, or code that gives a font."""
    from tools.ui_theme import swf
    return any(t.code in (EDIT_TEXT, *STATIC) or (t.code in (12, 39, 59) and (b"TextFormat" in t.data or FACE.search(t.data)))
               for t in swf.read(blob).tags)


def unmapped(names, maps: dict[str, str], face: str, kept: dict) -> list[str]:
    """Each name that reaches neither his face nor one kept on purpose. The game reads a name in any case."""
    low = {k.lower(): (k, v) for k, v in maps.items()}
    out = []
    for n in sorted(names):
        k, v = low.get(n.lower(), (None, None))
        if v is None:
            if n != face:
                out.append(f"{n} is asked for and nothing maps it")
        elif v != face and k not in kept:
            out.append(f"{n} shows in {v}, not {face}, and is not kept on purpose")
    return out


def maps_of(text: str) -> dict[str, str]:
    return dict(re.findall(r'^map "([^"]+)" = "([^"]+)"', text, re.M))


# --- a face inside a movie ---------------------------------------------------------------------------------------------

def _static(data: bytes, widths: dict[int, list[int]]) -> bytes:
    """A DefineText with each letter's advance taken from the new face (`widths`: font id -> advances by glyph, 1/20480 em)."""
    from tools.ui_theme import swf
    r = swf.BitReader(data, 2); swf.read_rect(r); o = r.align()
    r = swf.BitReader(data, o)
    for _ in range(2):                                  # the matrix's scale and turn
        if r.u(1):
            n = r.u(5); r.s(n); r.s(n)
    n = r.u(5); r.s(n); r.s(n); o = r.align()
    gb, ab = data[o], data[o + 1]
    runs, o, font, height = [], o + 2, None, 0
    while data[o]:
        f, s = data[o], o; o += 1
        if f & 8:
            font = struct.unpack_from("<H", data, o)[0]; o += 2
        o += 3 if f & 4 else 0                           # DefineText's colour has no alpha
        o += (2 if f & 1 else 0) + (2 if f & 2 else 0)
        if f & 8:
            height = struct.unpack_from("<H", data, o)[0]; o += 2
        n = data[o]; o += 1; head = data[s:o]
        r = swf.BitReader(data, o); ids = []
        for _ in range(n):
            ids.append((r.u(gb), r.s(ab)))
        o = r.align()
        runs.append((head, [(g, round(widths[font][g] * height / 20480) if font in widths else a) for g, a in ids]))
    ab = max([ab, *(swf.sbits(a) for _, run in runs for _, a in run)])
    start = swf.BitReader(data, 2); swf.read_rect(start); at = start.align()
    r = swf.BitReader(data, at)
    for _ in range(2):
        if r.u(1):
            n = r.u(5); r.s(n); r.s(n)
    n = r.u(5); r.s(n); r.s(n)
    out = data[:r.align()] + bytes([gb, ab])
    for head, run in runs:
        w = swf.BitWriter()
        for g, a in run:
            w.u(g, gb); w.s(a, ab)
        out += head + w.flush()
    return out + b"\0"


def exchange(blob: bytes, font, face: str, kept: dict) -> bytes:
    """The movie with each face it carries that draws Latin letters exchanged for `font` (swf.Font) under the same id, so
    every field, export and line of code that used it shows his. A face that static text draws by glyph number keeps its
    own count and order of letters."""
    from tools.ui_theme import swf
    if not any(latin and n != face and n not in kept for _, n, latin in embedded(blob)):
        return blob
    m = swf.read(blob)
    by_number = {struct.unpack_from("<H", t.data)[0] for t in m.tags if t.code == ZONES} if any(t.code in STATIC for t in m.tags) else set()
    out, done, widths, names = [], set(), {}, {}
    for t in m.tags:
        if t.code in FONT_TAGS:
            old = carried(t)
            if old.name != face and old.name not in kept and shows_letters(old):
                codes = sorted(old.glyphs) if old.glyphs and old.font_id in by_number else sorted(font.glyphs)
                glyphs = [font.glyphs[c] for c in codes]
                t = swf.Tag(75, swf.define_font3(old.font_id, face, glyphs, font.ascent, font.descent, font.leading), True)
                done.add(old.font_id); names[old.name] = face
                widths[old.font_id] = [g.advance for g in glyphs]
        elif t.code in (ZONES, FONT_NAME) and struct.unpack_from("<H", t.data)[0] in done:
            continue                                     # the old face's hinting zones and copyright line
        elif t.code == 11 and done:
            t.data, t.long = _static(t.data, widths), True
        out.append(t)
    m.tags = out
    for t in m.tags:
        if t.code == EDIT_TEXT:
            for a in names:
                t.data = t.data.replace(f'face="{a}"'.encode(), f'face="{face}"'.encode()); t.long = True
    return m.to_bytes()


# --- the sizes ---------------------------------------------------------------------------------------------------------

def field(d: bytes) -> dict:
    """A DefineEditText: id, the box less its gutters (px), letter height (px), letter spacing, whether it breaks its
    lines, its text as plain letters, and the font names and id it asks for."""
    import html
    from tools.ui_theme import swf
    r = swf.BitReader(d, 2); x0, x1, y0, y1 = swf.read_rect(r); o = r.align()
    f, g = d[o], d[o + 1]; q = o + 2; fid, h = None, 0
    if f & 1:
        fid = struct.unpack_from("<H", d, q)[0]; q += 2
    if g & 128:
        q = d.index(0, q) + 1
    if f & 1:
        h = struct.unpack_from("<H", d, q)[0] / 20; q += 2
    q += (4 if f & 4 else 0) + (2 if f & 2 else 0) + (9 if g & 32 else 0)
    q = d.index(0, q) + 1
    raw = d[q:-1].decode("latin-1") if f & 128 else ""
    ls = re.search(r'letterSpacing="([-\d.]*)"', raw)
    size = re.search(r'size="(\d+)"', raw)
    return {"id": struct.unpack_from("<H", d)[0], "w": (x1 - x0) / 20 - 2 * GUTTER, "h": (y1 - y0) / 20 - 2 * GUTTER,
            "size": float(size.group(1)) if size else h, "spacing": float(ls.group(1)) if ls else 0.0, "wraps": bool(f & 64),
            "text": html.unescape(re.sub(r"<[^>]*>", "", raw)), "faces": re.findall(r'face="([^"]*)"', raw), "font": fid}


def fields(blob: bytes) -> list[dict]:
    from tools.ui_theme import swf
    return [field(t.data) for t in swf.read(blob).tags if t.code == EDIT_TEXT]


def width(font, text: str, size: float, spacing: float = 0.0) -> float:
    return sum(font.glyphs[ord(c)].advance for c in text if ord(c) in font.glyphs) / 20480 * size + spacing * len(text)


def line_height(font, size: float) -> float:
    return (font.ascent + font.descent + font.leading) / 20480 * size


def lines(font, text: str, size: float, spacing: float, box: float) -> int:
    n = 0
    for para in text.split("\n"):
        at, n = 0.0, n + 1
        for word in re.findall(r"\S+\s*", para):
            w = width(font, word.rstrip(), size, spacing)
            if at and at + w > box:
                n, at = n + 1, 0.0
            at += width(font, word, size, spacing)
    return n


def fit(f: dict, text: str, font, old) -> float:
    """What the field's letters are multiplied by so that `text` in `font` takes no more than its box, or than it took in
    the old face where that ran over the box already. Never above 1."""
    size, sp = f["size"], f["spacing"]
    if f["wraps"] and f["h"] >= 1.6 * size:
        room = max(f["h"], lines(old, text, size, sp, f["w"]) * line_height(old, size))
        for k in range(100, 49, -1):
            s = int(size * k / 100)
            if lines(font, text, s, sp, f["w"]) * line_height(font, s) <= room + 1:
                return k / 100
        return 0.5
    room = max(f["w"], width(old, text, size, sp)) - sp * len(text)
    return min(1.0, 0.985 * room / (width(font, text, size) or 1))


def whole_sizes(f: dict, k: float) -> float:
    """The factor that gives the letters a whole size no larger than asked (a field's HTML holds whole sizes)."""
    return 1.0 if k >= 1 else max(1, int(f["size"] * k)) / f["size"]


def sizes(blob: bytes, play: dict, path: str, table: dict, font, olds: dict) -> dict[int, float]:
    """Field id -> factor, for each field whose letters must be smaller (menus.json `play`: its longest text, the room its
    box gains, the row it keeps one size with). `olds`: font name -> the game's own face for it."""
    longest, widen = (play.get(k, {}).get(path, {}) for k in ("longest", "widen"))
    out, size = {}, {}
    for f in fields(blob):
        shown = f["text"].strip()
        text = longest.get(str(f["id"])) or (table.get(shown) if shown.startswith("$") else None)
        old = olds.get(f["faces"][0] if f["faces"] else "", olds["$EverywhereMediumFont"])
        size[f["id"]] = f["size"]
        if text and f["size"] and old:
            out[f["id"]] = whole_sizes(f, fit(f | {"w": f["w"] + abs(widen.get(str(f["id"]), 0))}, text, font, old))
    for row in play.get("same", {}).get(path, []):
        least = min(size[i] * out.get(i, 1.0) for i in row)
        out |= {i: min(1.0, least / size[i]) for i in row}
    return {i: k for i, k in out.items() if k < 1}


def widened(blob: bytes, by: dict[str, float]) -> bytes:
    """The movie with each field of `by` wider by so many px: to the right, or to the left where below 0."""
    from tools.ui_theme import swf
    m = swf.read(blob)
    for t in m.tags:
        if t.code == EDIT_TEXT and (px := by.get(str(struct.unpack_from("<H", t.data)[0]))):
            r = swf.BitReader(t.data, 2); x0, x1, y0, y1 = swf.read_rect(r)
            box = (x0 + min(0, px) * 20, x1 + max(0, px) * 20, y0, y1)
            t.data, t.long = t.data[:2] + swf.rect(*box) + t.data[r.align():], True
    return m.to_bytes()


def resize(blob: bytes, factors: dict[int, float]) -> bytes:
    from tools.ui_theme import swf
    m = swf.read(blob)
    for t in m.tags:
        if t.code == EDIT_TEXT and (k := factors.get(struct.unpack_from("<H", t.data)[0])):
            d = t.data; o = 2 + (5 + 4 * (d[2] >> 3) + 7) // 8
            if d[o] & 1 and not d[o + 1] & 128:
                h = struct.unpack_from("<H", d, o + 4)[0]
                d = d[:o + 4] + struct.pack("<H", round(h * k)) + d[o + 6:]
            t.data = re.sub(rb'size="(\d+)"', lambda x: b'size="%d"' % round(int(x.group(1)) * k), d); t.long = True
    return m.to_bytes()


def game_faces(maps: dict[str, str]) -> dict:
    """Font name -> the face the game's own fontconfig gives it, for measuring against."""
    from tools.ui_theme import swf
    r, held = load_order(), {}
    for lib in ("fonts_en.swf", "fonts_console.swf"):
        for t in swf.read(r.read("interface\\" + lib)).tags:
            if t.code in FONT_TAGS:
                f = swf.parse_define_font3(t.data); held.setdefault((f.name, bool(t.data[2] & 1)), f)
    return {n: held.get((v, "Bold" in n), held.get((v, False), held.get((v, True)))) for n, v in maps.items()}


# --- the build and its check ---------------------------------------------------------------------------------------------

def made(s: dict, font, table: dict, skip=()) -> dict[str, bytes]:
    """Path under interface/ -> bytes, for every movie that needs a change beyond the fontconfig's map: a face inside it
    exchanged, or letters set smaller. `skip`: the movies menus.py makes itself."""
    r = load_order(); fc = s["fonts"]; face = fc["face"]
    olds = game_faces(maps_of(r.read("interface\\fontconfig.txt").decode("utf-8-sig")))
    out = {}
    for k in movies():
        path = k[len("interface\\"):].replace("\\", "/")
        if path in skip:
            continue
        raw = r.read(k); blob = raw
        if shows_text(raw):
            blob = exchange(raw, font, face, fc["kept_faces"])
            if z := sizes(raw, s["play"], path, table, font, olds):
                blob = resize(blob, z)
            if w := s["play"]["widen"].get(path):
                blob = widened(blob, w)
        if blob is not raw:
            out[path] = blob
    return out


def faults(s: dict, built: dict[str, bytes], fontconfig: str, library: set, font, table: dict) -> list[str]:
    """What would show in another face or run out of its field, over every movie as the game will find it: `built` (path ->
    bytes) over the load order's own."""
    r = load_order(); fc = s["fonts"]; face = fc["face"]; maps = maps_of(fontconfig); out = []
    own = maps_of(r.read("interface\\fontconfig.txt").decode("utf-8-sig"))
    out += [f"fontconfig: {n}" for n in unmapped(maps, maps, face, fc["kept"])]
    out += [f"fontconfig: the name {n} of the game's own is gone" for n in own if n not in maps]
    out += [f"kept: {n}: no such name in the fontconfig" for n in fc["kept"] if n not in maps]
    if face not in library:
        out.append(f"our library holds no {face}")
    olds = game_faces(own)
    for k in movies():
        path = k[len("interface\\"):].replace("\\", "/")
        raw = r.read(k); blob = built.get(path, raw)
        if not shows_text(raw):
            continue
        out += [f"{path}: {w}" for w in unmapped(asked(blob), maps, face, fc["kept"])]
        out += [f"{path}: carries {n}, which is not {face}" for _, n, latin in embedded(blob) if latin and n != face and n not in fc["kept_faces"]]
        if path not in s["menu_face"]["movies"]:          # those fields' own check is menus.face_faults
            now, z = {f["id"]: f for f in fields(blob)}, sizes(raw, s["play"], path, table, font, olds)
            wide = s["play"]["widen"].get(path, {})
            out += [f"{path}: field {f['id']}: its longest text runs out of its box at {now[f['id']]['size']:g}, fits at {f['size'] * z[f['id']]:g}"
                    for f in fields(raw) if f["id"] in z and now[f["id"]]["size"] > f["size"] * z[f["id"]] + 0.01]
            out += [f"{path}: field {i} is not widened by {px} px" for i, px in wide.items()
                    if abs(now[int(i)]["w"] - abs(px) - next(f["w"] for f in fields(raw) if f["id"] == int(i))) > 0.1]
    return out
