"""A still cut into six enlarged tiles, saved beside it: faults hide at whole-picture size (docs/design/agent-walks.md).

    python -m tools.ingame.tiles <still.jpg> [--note TEXT]

Three columns by two rows of the picture above its caption strip, each tile overlapping its neighbours by 40 px and
enlarged three times, written as <still>-t1.jpg .. -t6.jpg (row by row, left to right). --note burns a red line onto
the still and every tile (a bench still that holds test changes says so)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

COLS, ROWS, OVERLAP, ZOOM = 3, 2, 40, 3
CAPTION = 56   # the caption strip tools/ingame/state.py burns under the still


def boxes(w: int, h: int) -> list[tuple[int, int, int, int]]:
    out = []
    for r in range(ROWS):
        for c in range(COLS):
            x0, x1 = c * w // COLS - OVERLAP, (c + 1) * w // COLS + OVERLAP
            y0, y1 = r * h // ROWS - OVERLAP, (r + 1) * h // ROWS + OVERLAP
            out.append((max(0, x0), max(0, y0), min(w, x1), min(h, y1)))
    return out


def noted(im: Image.Image, note: str | None) -> Image.Image:
    if note:
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 22), fill=(0, 0, 0))
        d.text((6, 5), note, fill=(255, 70, 70))
    return im


def tiles(still: Path, note: str | None = None) -> list[Path]:
    im = Image.open(still).convert("RGB")
    h = im.height - CAPTION if im.height > CAPTION * 4 else im.height
    if note:
        noted(im, note).save(still, quality=92)
    pic = im.crop((0, 0, im.width, h))
    out = []
    for i, b in enumerate(boxes(pic.width, h), 1):
        t = pic.crop(b)
        t = t.resize((t.width * ZOOM, t.height * ZOOM), Image.LANCZOS)
        p = still.with_name(f"{still.stem}-t{i}.jpg")
        noted(t, note).save(p, quality=90)
        out.append(p)
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.ingame.tiles")
    ap.add_argument("still")
    ap.add_argument("--note")
    a = ap.parse_args(argv)
    for p in tiles(Path(a.still), a.note):
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
