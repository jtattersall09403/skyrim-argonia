"""Outlines: every place of the province as the black shape a player sees against the sky, drawn from its
masses at one scale and compared pair by pair.

A place's `outline` (its record's `made`, docs/design/place-record.md) is a short text of masses, `;` between them:
a letter for the form, then x, width, height and what the form needs, in metres (x is the middle; the last base
height `z` is what the mass stands on; `-` in front cuts the form out). The forms are in FORMS below.

The comparison is made at the distance a player first sees a place: anything thinner than THIN metres is taken
away first (an oar, a pole, a rope), so two places are told apart by mass, height and roof line and never by an
ornament. The two shapes are then brought to one area, slid and mirrored for the best fit, and the share of their
joined area that they have in common is the likeness (1.0 is the same shape).

tools/newworld/place_designs.py reads the designs and runs the comparison over them (check, closest, sheets).
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PX = 4                     # pixels a metre when a shape is drawn
THIN = 1.25                # metres: thinner than this is not read from the distance a place is first seen at
SIDE = 64                  # pixels of the square two shapes are compared in
SLIDE = 16                 # pixels each way that a shape is slid to find the best fit
AREA = 760                 # pixels that every shape is brought to in that square


def _arc(cx, w, h, z, n=24, a0=0.0, a1=math.pi):
    return [(cx - w / 2 * math.cos(a0 + (a1 - a0) * i / n), z + h * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def _rect(x, w, h, z=0.0, lean=0.0):
    return [(x - w / 2, z), (x - w / 2 + lean, z + h), (x + w / 2 + lean, z + h), (x + w / 2, z)]


def _deck(x, w, h, z=0.0):
    n = max(2, int(w // 4) + 1)
    legs = [_rect(x - w / 2 + .3 + i * (w - .6) / (n - 1), .5, h, z) for i in range(n)]
    return [*legs, _rect(x, w, .7, z + h - .7)]


def _boat(x, w, h, z=0.0, lean=0.0):
    a = [(-.36, 0), (-.5, 1), (-.4, .78), (.4, .78), (.5, 1), (.36, 0)]
    return [[(x + u * w + lean * v, z + v * h) for u, v in a]]


def _steps(x, w, h, n, z=0.0):
    n = int(n)
    return [_rect(x, w * (1 - .72 * i / n), h / n + .01, z + i * h / n) for i in range(n)]


def _stair(x, w, h, n, z=0.0, down=False):
    n = int(n)
    out = []
    for i in range(n):
        k = n - 1 - i if down else i
        out.append(_rect(x - w / 2 + (i + .5) * w / n, w / n + .05, h * (k + 1) / n, z))
    return out


def _tree(x, w, h, trunk=1.0, z=0.0):
    crown = [(x + w / 2 * math.cos(t) * (1 + .09 * math.sin(5 * t)), z + h * .68 + h * .32 * math.sin(t))
             for t in (2 * math.pi * i / 40 for i in range(40))]
    return [[(x - trunk * .8, z), (x - trunk / 2, z + h * .7), (x + trunk / 2, z + h * .7), (x + trunk * .8, z)], crown]


def _hill(x, w, h, z=0.0):
    return [[(x - w / 2 + w * i / 30, z + h * (.5 - .5 * math.cos(2 * math.pi * i / 30)) ** .8) for i in range(31)]]


def _ring(x, w, h, thick=1.0, z=0.0):
    return [_arc(x, w, h, z) + _arc(x, w - 2 * thick, h - thick, z)[::-1]]


def _arch(x, w, h, z=0.0):
    o, top = w * .56, h * .74
    r = min(o / 2, top)
    inner = [(x - o / 2, z), *[(px, py) for px, py in _arc(x, o, r, z + top - r)], (x + o / 2, z)]
    return [[(x - w / 2, z), *inner, (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)]]


def _fence(x, w, h, z=0.0, lean=0.0):
    n = max(3, int(w / 1.6))
    pts = [(x - w / 2, z)]
    for i in range(n):
        x0 = x - w / 2 + i * w / n
        pts += [(x0 + lean * .8, z + h * .8), (x0 + w / n / 2 + lean, z + h * (1 if i % 2 else .92)), (x0 + w / n + lean * .8, z + h * .8)]
    return [[*pts, (x + w / 2, z)]]


def _frame(x, w, h, z=0.0):
    t = .8
    return [[(x - w / 2, z), (x - t / 2, z + h), (x + t / 2, z + h), (x - w / 2 + t, z)],
            [(x + w / 2, z), (x + t / 2, z + h), (x - t / 2, z + h), (x + w / 2 - t, z)], _rect(x, w * .5, t, z + h * .45)]


def _gable(x, w, h, z=0.0):
    return [[(x - w / 2, z), (x - w / 2, z + h * .5), (x, z + h), (x + w / 2, z + h * .5), (x + w / 2, z)]]


def _long(x, w, h, z=0.0):
    e = min(1.0, w * .05)
    return [[(x - w / 2, z), (x - w / 2, z + h * .42), (x - w / 2 - e, z + h * .42), (x - w * .4, z + h),
             (x + w * .4, z + h), (x + w / 2 + e, z + h * .42), (x + w / 2, z + h * .42), (x + w / 2, z)]]


def _wave(x, w, h, z=0.0):
    return [[(x - w, z), (x - w * .4, z + h * .55), (x - w * .1, z + h * .9), (x + w * .25, z + h), (x + w * .55, z + h * .82),
             (x + w * .6, z + h * .6), (x + w * .35, z + h * .74), (x + w * .1, z + h * .62), (x + w * .05, z)]]


FORMS = {
    "b": lambda x, w, h, z=0: [_rect(x, w, h, z)],                                  # a block
    "k": _deck,                                                                    # a deck on legs
    "p": lambda x, h, z=0: [_rect(x, .4, h, z)],                                    # a pole
    "q": lambda x, w, h, z=0, lean=0: [[(x - w / 2, z), (x - w / 4 + lean, z + h), (x + w / 4 + lean, z + h), (x + w / 2, z)]],  # a post or spire
    "L": lambda x, w, h, z=0, lean=0: [_rect(x, w, h, z, lean)],                    # a leaning block
    "G": _gable, "g": _long,                                                       # a gable end; a long roof
    "c": lambda x, w, h, z=0: [[(x - w / 2, z), (x, z + h), (x + w / 2, z)]],       # a cone
    "d": lambda x, w, h, z=0: [_arc(x, w, h, z)],                                   # a dome
    "m": lambda x, w, h, z=0: [_arc(x, w, h, z)],                                   # a low mound
    "M": _hill,
    "e": lambda x, w, h, z=0: [_arc(x, w, h / 2, z + h / 2, a1=2 * math.pi)],       # a ball
    "a": _arch, "A": _ring,                                                        # a pierced block; a bare arch
    "R": lambda x, w, h, z=0: _ring(x, w, h, 1.3, z),                               # a pair of ribs
    "T": _tree,
    "y": _fence,                                                                   # a palisade
    "F": _frame,                                                                   # crossed legs
    "X": lambda x, w, h, z=0: [_rect(x - w / 2, .8, h, z, w), _rect(x + w / 2, .8, h, z, -w)],
    "U": _boat,
    "H": lambda x, w, h, z=0: [[(x - w * .4, z), (x - w / 2, z + h * .35), (x - w * .36, z + h * .86), (x - w * .1, z + h),
                               (x + w * .1, z + h), (x + w * .36, z + h * .86), (x + w / 2, z + h * .35), (x + w * .4, z)]],  # a hull keel up
    "z": _steps,                                                                   # a stepped pyramid
    "s": _stair, "S": lambda x, w, h, n, z=0: _stair(x, w, h, n, z, True),
    "v": lambda x, w, h, z=0: [[(x - w * .3, z), (x - w / 2, z + h), (x + w / 2, z + h), (x + w * .3, z)]],  # wider at its top
    "V": lambda x, w, h, z=0: [[(x - w / 2, z + h), (x - w * .4, z + h * .35), (x - w * .15, z), (x + w * .15, z),
                               (x + w * .4, z + h * .35), (x + w / 2, z + h)]],     # a bowl
    "W": lambda x, w, h, z=0: [[(x - w / 2, z), (x + w / 2, z + h), (x + w / 2, z)]] if w > 0 else [],
    "Y": lambda x, w, h, n, z=0: [[(x - w / 2, z)] + [q for i in range(int(n)) for q in
                                  ((x - w / 2 + i * w * .6 / n, z + (i + 1) * h / n), (x - w / 2 + (i + 1) * w * .6 / n, z + (i + 1) * h / n))]
                                  + [(x + w * .1, z + h), (x + w * .2, z)]],        # half a stepped pyramid
    "B": lambda x, w, h, z=0: [[(x - w / 2, z), (x - w * .32, z + h * .3), (x - w * .27, z + h * .8), (x - w * .1, z + h),
                               (x + w * .1, z + h), (x + w * .27, z + h * .8), (x + w * .32, z + h * .3), (x + w / 2, z)]],  # a bell
    "f": lambda x, w, h, z=0: [_rect(x, .6, h * .4, z), [(x, z + h * .25), (x - w / 2, z + h * .6), (x, z + h), (x + w / 2, z + h * .6)]],  # a leaf vane
    "P": lambda x, w, h, z=0: [[(x - w / 2, z), (x - w * .62, z + h * .7), (x - w * .3, z + h), (x + w * .3, z + h), (x + w * .62, z + h * .7), (x + w / 2, z)]],  # a ship's stern
    "D": lambda x, w, h, z=0: [[(x - w / 2, z), (x - w / 2, z + h), (x, z + h), *_arc(x, w, h, z)[12:]]],  # a block worn round on one side
    "Q": lambda x, w, h, z=0: [[(x - w / 2, z), (x - w * .45, z + h * .6), (x - w * .2, z + h), (x + w / 2, z + h * .9), (x + w * .1, z + h * .5), (x + w * .1, z)]],  # an open hood
    "C": _wave,
}
_PART = re.compile(r"(-?)([A-Za-z])(-?[\d.]+(?:,-?[\d.]+)*)$")


def polygons(text: str, band: bool = False):
    """(cut out?, polygon) for each mass of the outline, in order; `band` fills in the space between a deck's posts."""
    for part in text.split(";"):
        m = _PART.match(part.strip())
        if not m or m.group(2) not in FORMS:
            raise ValueError(f"outline part {part!r}: want a form letter of FORMS and its numbers")
        for poly in FORMS["b" if band and m.group(2) == "k" else m.group(2)](*[float(v) for v in m.group(3).split(",")]):
            yield bool(m.group(1)), poly


def draw(text: str, band: bool = False) -> Image.Image:
    """The shape in black on white, PX pixels a metre, cropped to its width, the ground at the bottom edge."""
    polys = list(polygons(text, band))
    solid = [p for cut, p in polys if not cut]
    x0 = min(x for p in solid for x, _ in p) - 1
    x1 = max(x for p in solid for x, _ in p) + 1
    top = max(y for p in solid for _, y in p) + 1
    im = Image.new("L", (int((x1 - x0) * PX) + 1, int(top * PX) + 1), 255)
    d = ImageDraw.Draw(im)
    for cut, p in polys:
        d.polygon([((x - x0) * PX, im.height - 1 - y * PX) for x, y in p], fill=255 if cut else 0)
    return im


def from_mesh(path: Path, turn: float = 0.0, up: str = "z", metre: float = 1.0) -> Image.Image:
    """The shape of a laid-out place, from one mesh file of it (Wavefront .obj) looked at along a level line: `turn`
    in degrees round the upright axis, `metre` the file's units in a metre. Everything below the height 0 is ground."""
    v, faces = [], []
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            if ln.startswith("v "):
                v.append([float(q) for q in ln.split()[1:4]])
            elif ln.startswith("f "):
                k = [int(q.split("/")[0]) for q in ln.split()[1:]]
                faces.append([q - 1 if q > 0 else len(v) + q for q in k])
    if not faces:
        raise ValueError(f"{path}: no faces")
    a = np.asarray(v) / metre
    side, deep, high = (a[:, 0], a[:, 1], a[:, 2]) if up == "z" else (a[:, 0], -a[:, 2], a[:, 1])
    t = math.radians(turn)
    x = side * math.cos(t) + deep * math.sin(t)
    x, y = x - x.min() + 1, np.maximum(high, 0.0)
    im = Image.new("L", (int((x.max() + 1) * PX) + 1, int((y.max() + 1) * PX) + 1), 255)
    d = ImageDraw.Draw(im)
    for face in faces:
        d.polygon([(x[i] * PX, im.height - 1 - y[i] * PX) for i in face], fill=0)
    return im


def against(shape: Image.Image, outlines: dict[str, str]) -> dict[str, float]:
    """How alike one drawn shape is to each outline (decks compared both ways, the greater likeness stands)."""
    one = _compared(shape).astype(np.float32)
    turned = np.stack([np.roll(m, dx, 1) for m in (one, one[:, ::-1]) for dx in range(-SLIDE, SLIDE + 1)]).reshape(-1, one.size)
    out = {}
    for i, text in outlines.items():
        out[i] = 0.0
        for band in (False, True):
            g = _compared(text, band).astype(np.float32).ravel()
            both = turned @ g
            out[i] = max(out[i], float((both / (one.sum() + g.sum() - both)).max()))
    return out


def _compared(text: str | Image.Image, band: bool = False) -> np.ndarray:
    """The shape as it is compared: thin things gone (`band`: each deck on posts read as a solid band), brought to one area, its foot on the square's foot."""
    im = draw(text, band) if isinstance(text, str) else text
    pad = Image.new("L", (im.width + 40, im.height + 40), 255)
    pad.paste(im, (20, 20))
    k = int(THIN * PX) | 1
    pad.paste(0, (0, 20 + im.height, pad.width, pad.height))                       # the ground goes on below
    seen = pad.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k)).crop((20, 20, 20 + im.width, 20 + im.height))
    a = np.asarray(seen) < 128
    if a.sum() < 40:                                                               # nothing but thin things: they are what is seen
        a = np.asarray(im) < 128
        seen = im
    scale = math.sqrt(AREA / a.sum())
    w, h = max(1, round(im.width * scale)), max(1, round(im.height * scale))
    small = np.asarray(seen.resize((w, h), Image.BOX)) < 128
    out = np.zeros((SIDE * 2, SIDE * 5), bool)
    h, w = min(h, SIDE * 2), min(w, SIDE * 5)
    cut = small[-h:, (small.shape[1] - w) // 2:][:, :w]
    left = (out.shape[1] - w) // 2
    out[-h:, left:left + w] = cut
    return out


def pairs(outlines: dict[str, str]) -> list[tuple[float, str, str]]:
    """Every pair with its likeness, the closest first. Each pair is compared twice, as it is drawn and with its
    decks filled in, as a row of posts reads from far off, and the greater likeness stands."""
    from scipy.sparse import csr_matrix     # a shape fills one pixel in fifty of its square: only the filled ones are multiplied

    ids = sorted(outlines)
    best = np.zeros((len(ids), len(ids)), np.float32)
    for band in (False, True):
        grid = np.stack([_compared(outlines[i], band) for i in ids])
        n, rows, cols = np.nonzero(grid)
        size = grid.reshape(len(ids), -1).sum(1).astype(np.float32)
        wide = grid.shape[2] + 2 * SLIDE

        def flat(c):
            return csr_matrix((np.ones(len(n), np.float32), (n, rows * wide + c + SLIDE)), shape=(len(ids), grid.shape[1] * wide))
        still = flat(cols)
        for c in (cols, grid.shape[2] - 1 - cols):
            for dx in range(-SLIDE, SLIDE + 1, 2):
                both = (still @ flat(c + dx).T).toarray()
                best = np.maximum(best, both / (size[:, None] + size[None] - both))
    best = np.maximum(best, best.T)
    out = [(float(best[i, j]), ids[i], ids[j]) for i in range(len(ids)) for j in range(i + 1, len(ids))]
    return sorted(out, reverse=True)


def _font(size: int, bold=False):
    from PIL import ImageFont
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", size)


def sheet(rows: list[tuple[str, str]], title: str, out: Path, width: int = 1600, scale: float | None = None) -> Path:
    """The named shapes side by side at one scale (pixels a metre), a man's height drawn at the end of each row."""
    ims = [(name, draw(text)) for name, text in rows]
    if scale is None:
        scale = min(5.0, max(1.5, (width - 60) * 2.2 / (sum(i.width / PX for _, i in ims) + 12 * len(ims))),
                    (width - 80) / max(i.width / PX for _, i in ims))
    big, small, gap = _font(26, True), _font(15), 26
    lines, x = [[]], 30
    for name, im in ims:
        w = round(im.width / PX * scale)
        cell = max(w, int(small.getlength(name)) + 4)
        if x + cell > width - 30 and lines[-1]:
            lines.append([])
            x = 30
        lines[-1].append((x, cell, name, im.resize((max(1, w), max(1, round(im.height / PX * scale))), Image.LANCZOS)))
        x += cell + gap
    heights = [max(i.height for *_, i in line) + 62 for line in lines]
    page = Image.new("RGB", (width, 84 + sum(heights)), (238, 232, 217))
    d = ImageDraw.Draw(page)
    d.text((30, 20), title, font=big, fill=(40, 36, 30))
    note = "one scale; the bar is 20 metres"
    d.text((width - 60 - 20 * scale - small.getlength(note), 28), note, font=small, fill=(90, 84, 74))
    d.rectangle((width - 40 - 20 * scale, 34, width - 40, 38), fill=(150, 60, 40))
    y = 84
    for line, h in zip(lines, heights):
        foot = y + h - 40
        d.line((20, foot, width - 20, foot), fill=(150, 142, 126))
        for x, cell, name, im in line:
            page.paste((34, 38, 36), (x + (cell - im.width) // 2, foot - im.height), im.convert("L").point(lambda v: 255 - v))
            d.text((x + (cell - small.getlength(name)) / 2, foot + 6), name, font=small, fill=(40, 36, 30))
        y += h
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out, quality=88)
    return out


def floating(text: str) -> float:
    """Square metres of the shape that nothing carries: masses with no way down to the ground through the drawing."""
    im = draw(text).filter(ImageFilter.MinFilter(3))
    im.paste(0, (0, im.height - 3, im.width, im.height))
    ImageDraw.floodfill(im, (0, im.height - 1), 128)
    return np.count_nonzero(np.asarray(im) == 0) / PX ** 2
