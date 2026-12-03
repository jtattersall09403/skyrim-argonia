"""`python -m tools.places look tiles <image> [...]`: every still cut into enlarged tiles to be read one by one.

Beside each image, in a folder `<image stem>-tiles/`: six tiles (a 3 by 2 grid, 40 px of overlap, each enlarged 3x
with LANCZOS) named `t-r<row>c<col>.png`, and for an image over 1600 px wide nine more (a 3 by 3 grid) named
`n-r<row>c<col>.png`. A still of the game carries a caption strip under the picture (its sidecar json holds the
caption and its lines, tools/ingame/state.py): the strip is kept out of the grid and its text printed. Prints one
JSON object per image: the tile paths, the grids and the caption."""
from __future__ import annotations

import json
import sys
from pathlib import Path

OVERLAP = 40
SCALE = 3
WIDE = 1600   # an image wider than this is cut in nine as well


def caption_strip(image: Path) -> tuple[int, str]:
    """(strip height in px, caption text) of an in-game still, from the sidecar the caption was burnt with; (0, "")
    for a studio still."""
    side = image.with_suffix(".json")
    try:
        d = json.loads(side.read_text())
    except (OSError, ValueError):
        return 0, ""
    if not isinstance(d, dict) or not d.get("caption"):
        return 0, ""
    lines = [d["caption"]] + ([d["reads"]] if d.get("reads") else []) + ([f"REFUSED: {d['refused']}"] if d.get("refused") else [])
    return 8 + 16 * len(lines), "\n".join(lines)


def boxes(w: int, h: int, cols: int, rows: int, overlap: int = OVERLAP) -> list[tuple[int, int, int, int]]:
    """The cols x rows grid over w x h, neighbours sharing `overlap` px, row by row."""
    tw, th = (w + (cols - 1) * overlap) / cols, (h + (rows - 1) * overlap) / rows
    out = []
    for r in range(rows):
        for c in range(cols):
            x0, y0 = round(c * (tw - overlap)), round(r * (th - overlap))
            out.append((x0, y0, min(w, round(x0 + tw)), min(h, round(y0 + th))))
    return out


def cut(image: Path) -> dict:
    from PIL import Image
    im = Image.open(image).convert("RGB")
    strip, text = caption_strip(image)
    if strip >= im.height:
        strip, text = 0, ""
    pic = im.crop((0, 0, im.width, im.height - strip)) if strip else im
    folder = image.parent / f"{image.stem}-tiles"
    folder.mkdir(exist_ok=True)
    grids = [("t", 3, 2)] + ([("n", 3, 3)] if im.width > WIDE else [])
    tiles = []
    for tag, cols, rows in grids:
        for i, b in enumerate(boxes(pic.width, pic.height, cols, rows)):
            t = pic.crop(b)
            t = t.resize((t.width * SCALE, t.height * SCALE), Image.LANCZOS)
            p = folder / f"{tag}-r{i // cols + 1}c{i % cols + 1}.png"
            t.save(p)
            tiles.append(str(p))
    return {"image": str(image), "size": [im.width, im.height], "caption_strip_px": strip, "caption": text, "tiles": tiles}


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    bad = [a for a in argv if not Path(a).is_file()]
    if bad:
        print("no such image: " + ", ".join(bad), file=sys.stderr)
        return 2
    for a in argv:
        print(json.dumps(cut(Path(a)), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
