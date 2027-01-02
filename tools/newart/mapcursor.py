"""The world map's cursor in the style of our map markers (owner, #131, 2027-01-02: "Make an icon in the style of our other
icons to replace the cursor on the world map.").

The one mouse cursor of the game is interface/cursormenu.swf (the game's own, no mod of ours ships one): a clip
`mc_Cursor` that holds one shape, its point at the clip's own origin, moved to the mouse by the movie. map.swf draws no
cursor. So the clip is given two frames: 1, where it stops, our pointer; 2, Skyrim's arrow. Our SKSE plugin
(skse/ArgoniaLocalMap) shows 1 while the world map is open and 2 over every other menu; without it ours shows everywhere.

The drawing is newworld/art/map-markers/cursor/Pointer.svg, a knapped spear point on its shaft, drawn by the markers'
own code (mapmarkers.layers, bone finish: pale fill, dark rim at EDGE, narrow glow), as large as Skyrim's arrow, and its
point on Skyrim's. Built and checked with the markers (`mapmarkers build` and `built`), into the same folder:
<derived>/argonia-mapmarkers/interface/cursormenu.swf.

  python -m tools.newart.mapcursor sheet OUT.png     # ours beside the markers and Skyrim's, as the built files draw them
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

from tools.newart import mapmarkers as mm

SVG = mm.ART / "cursor" / "Pointer.svg"
SHOWN_ON_MAP, SHOWN_ELSEWHERE = 1, 2        # mc_Cursor's frames; skse/ArgoniaLocalMap/core/localmap.h holds the same two
STOP = b"\x07\x00"


def source() -> bytes:
    """The game's own cursormenu.swf, as the load order gives it without ours."""
    from tools.newart.fonts import load_order
    return load_order().read("interface\\cursormenu.swf")


def skyrims(movie) -> tuple[int, int, tuple]:
    """(the clip's sprite, the shape it places, that shape's box) of the movie's mc_Cursor."""
    from tools.ui_theme import swf
    sid = next(struct.unpack_from("<H", t.data, 3)[0] for t in movie.tags if t.code == 26 and t.data.endswith(b"mc_Cursor\0"))
    by = {struct.unpack_from("<H", t.data)[0]: t for t in movie.tags if t.code in (2, 22, 32, 39)}
    shape = mm._placed(by[sid].data)[-1]
    return sid, shape, swf.read_rect(swf.BitReader(by[shape].data, 2))


def pointer(box) -> list:
    """(glow, rim, glyph) in twips: as large as `box` by the longer side, the point of the rim at the clip's origin."""
    from shapely import affinity
    parts = mm.layers(mm.parse(SVG), box)
    tip = min(parts[1].exterior.coords, key=lambda p: p[0] + p[1])
    return [affinity.translate(g, -tip[0], -tip[1]) for g in parts]


def shapes(box, ids) -> list:
    pale, dark = mm.FINISHES[mm.FINISH]
    g, rim, f = pointer(box)
    return [mm.shape_tag(ids[0], g, (0, 0, 0), mm.GLOW_ALPHA), mm.shape_tag(ids[1], rim, dark), mm.shape_tag(ids[2], f, pale)]


def clip(sid: int, ours, skyrim: int):
    """mc_Cursor: our three shapes and a stop on frame 1, Skyrim's shape on frame 2."""
    from tools.ui_theme import swf
    place = b"".join(swf.Tag(26, b"\x06" + struct.pack("<HH", d, i) + b"\0").encode() for d, i in enumerate(ours, 1))
    take = b"".join(swf.Tag(28, struct.pack("<H", d)).encode() for d in range(1, len(ours) + 1))
    last = swf.Tag(26, b"\x06" + struct.pack("<HH", 1, skyrim) + b"\0").encode()
    show = swf.Tag(1, b"").encode()
    return swf.Tag(39, struct.pack("<HH", sid, 2) + place + swf.Tag(12, STOP).encode() + show + take + last + show + swf.Tag(0, b"").encode(), True)


def patched(blob: bytes) -> bytes:
    from tools.ui_theme import swf
    m = swf.read(blob)
    sid, shape, box = skyrims(m)
    first = 1 + max(struct.unpack_from("<H", t.data)[0] for t in m.tags if t.code in (2, 22, 32, 39))
    ids = [first, first + 1, first + 2]
    k = next(i for i, t in enumerate(m.tags) if t.code == 39 and struct.unpack_from("<H", t.data)[0] == sid)
    m.tags[k:k + 1] = [*shapes(box, ids), clip(sid, ids, shape)]
    return m.to_bytes()


def built(root: Path | None = None) -> Path:
    return mm.built_swf(root).parents[1] / "cursormenu.swf"


def faults(f: Path, skyrim: bytes | None = None) -> list[str]:
    """The built cursor is ours, byte for byte what the drawing gives, with its point where Skyrim's is."""
    from tools.ui_theme import swf
    if not f.exists():
        return [f"the map's cursor: {f}: not built"]
    want, have = swf.read(patched(skyrim or source())), swf.read(f.read_bytes())
    if [(t.code, t.data) for t in want.tags] != [(t.code, t.data) for t in have.tags]:
        return [f"the map's cursor: not the one {SVG.name} gives"]
    return []


def build(root: Path | None = None) -> Path:
    f = built(root); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(patched(source()))
    return f


def still(f: Path, frame: int, out: Path, zoom: float = 1.0, back=(122, 108, 78)):
    """The built cursor's clip on one of its frames, drawn by Ruffle with its origin at 20, 20 px of a 100 px square."""
    import subprocess
    from PIL import Image
    from tools.ui_theme import swf
    from tools.ui_theme.flash_still import EXPORTER
    m = swf.read(f.read_bytes()); sid, _, _ = skyrims(m)
    on = next(t for t in m.tags if t.code == 26 and t.data.endswith(b"mc_Cursor\0"))
    r = swf.BitReader(on.data, 5)
    k = 1.0
    if r.u(1):
        k = r.s(r.u(5)) / 65536
    m.frame = swf.rect(0, 2000, 0, 2000) + m.frame[-4:-2] + b"\x01\0"
    sprite = next(t for t in m.tags if t.code == 39 and struct.unpack_from("<H", t.data)[0] == sid)
    groups, now = [], []
    for c, d in mm._sub(sprite.data):
        if c == 1:
            groups.append(now); now = []
        elif c == 26:
            now.append(d)
    w = swf.BitWriter(); n = round(k * 65536); b = swf.sbits(n); w.u(1, 1); w.u(b, 5); w.s(n, b); w.s(n, b)
    w.u(0, 1); w.u(11, 5); w.s(400, 11); w.s(400, 11); mat = w.flush()
    m.tags = [t for t in m.tags if t.code in (2, 32, 69)] + [swf.Tag(9, bytes(back))] + [swf.Tag(26, d[:5] + mat) for d in groups[frame - 1]] \
        + [swf.Tag(1, b""), swf.Tag(0, b"")]
    out.parent.mkdir(parents=True, exist_ok=True); s = out.with_suffix(".swf"); s.write_bytes(m.to_bytes())
    px = str(round(100 * zoom))
    subprocess.run([str(EXPORTER), str(s), str(out), "--silent", "--frames", "1", "--width", px, "--height", px], check=True, capture_output=True)
    s.unlink()
    return Image.open(out).convert("RGB")


def sheet(out: Path) -> Path:
    """Large, then at a 1080 and a 720 line screen's size: Skyrim's arrow, ours, and markers of ours, the cross at each
    cursor's point."""
    from PIL import Image, ImageDraw
    f = built(); names = ("City", "Cave", "Camp", "Shack", "Town", "Fort", "Settlement", "Docks")
    W = Image.new("RGB", (1500, 640), (122, 108, 78)); d = ImageDraw.Draw(W)
    for i, frame in enumerate((SHOWN_ELSEWHERE, SHOWN_ON_MAP)):
        for zoom, y in ((4, 0), (1.5, 420), (1, 570)):
            im = still(f, frame, out.with_name(f"cursor-{frame}.png"), zoom)
            x = i * 260
            W.paste(im.crop((int(10 * zoom), int(10 * zoom), int(70 * zoom), int(70 * zoom))), (x, y))
    kinds = list(mm.NUMBER)
    for px, y in ((160, 20), (48, 435), (32, 590)):        # the markers as the built file draws them
        grid = Image.open(mm.drawn(out.parent, px=px)).convert("RGB")
        for i, n in enumerate(names):
            k = 2 * kinds.index(n); x0, y0 = k % 14 * px, k // 14 * px
            W.paste(grid.crop((x0, y0, x0 + px, y0 + px)), (540 + i % 5 * 180, y + i // 5 * 190) if px == 160 else (540 + i * 118, y))
    d.text((4, 626), "Skyrim's arrow, then ours, then markers of ours", fill=(240, 235, 220))
    W.save(out)
    return out


if __name__ == "__main__":
    print(sheet(Path(sys.argv[2])))
