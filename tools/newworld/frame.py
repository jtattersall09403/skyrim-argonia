"""The map frame of the new world: Project Tamriel's Black Marsh map (`newworld/sources/maps/PT3-map-Black_Marsh.png`,
3521 x 2841 px) against Morrowind's exterior grid, which the new world keeps (one map cell is one Morrowind cell,
8192 units a side, so two Skyrim cells a side).

Measured on the map: the grid lines fall every 40 px from the image edge; the column of cell x = 0 starts at px 1640
and the row of cell y = -53 (its north edge the line y = -52 cells) starts at px 160. The rulers print the absolute value of a negative
coordinate (the "39" left of 0 is x = -39; every row number is a negative y). World units: x east, y north,
so a pixel row grows southwards and y falls.

    from tools.newworld import frame as f
    f.px_to_world(px, py) -> (x, y) units;  f.world_to_px(x, y);  f.px_to_cell(px, py) -> (cx, cy)
    f.cell_px_box(cx, cy) -> (left, top, right, bottom) px
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "newworld"
MAPS = ROOT / "sources" / "maps"
BASE_MAP = MAPS / "PT3-map-Black_Marsh.png"
REGION_MAP = MAPS / "PT3-map-Black_Marsh_Regions.png"
KEY_IMAGE = MAPS / "PT3-key-Hammerfell-High-Rock.png"
OUT = REPO / "out" / "newworld"
SMALL = REPO / "tools" / "cloud_data" / "map"     # the small files a clone reads where OUT has none (tools/cloud_inputs.py map)
_SAID: set[Path] = set()


def made(name: str) -> Path:
    """The file `name` (its path under out/newworld) that an earlier step made: this machine's own under OUT wherever
    it is there, else the small committed copy, with one line on stderr that says so. With neither, the command stops
    and says which file is missing."""
    own, small = OUT / name, SMALL / name
    if own.exists():
        return own
    if not small.exists():
        raise SystemExit(f"{own} is missing, and there is no small copy of it at {small}: the step that makes it has "
                         "not run here (`python -m tools.cloud_inputs map` writes the small copies on the build machine)")
    if small not in _SAID:
        _SAID.add(small)
        print(f"{own} is not here: read the small copy {small}", file=sys.stderr)
    return small


WIDTH_PX, HEIGHT_PX = 3521, 2841
FRAME_PX = 42                          # the ruler band (and its white rule) on every edge: no ground
PX_PER_CELL = 40
CELL_UNITS = 8192                      # a Morrowind exterior cell
UNITS_PER_PX = CELL_UNITS / PX_PER_CELL  # 204.8
UNITS_PER_METRE = 70.0                  # Skyrim's (and near enough Morrowind's) scale
SKYRIM_CELL_UNITS = 4096
SOURCE_X0_PX = 1640                    # on the map: west edge of the map's cell column x = 0
Y52_PX = 160                           # on the map: the line y = -52 cells, the north edge of cell row y = -53
SOURCE_Y0_PX = Y52_PX - 52 * PX_PER_CELL  # where the map's line y = 0 would fall (-1920 px)

# The world's origin (docs/design/world-origin.md): the worldspace's origin sits SHIFT Skyrim cells west and south
# of the map's own (0, 0), so every world position is the map's plus SHIFT * 4096 units and every cell number the
# map's plus SHIFT. Moved only by `python -m tools.newworld.origin`. Both are even, so a map cell stays two cells.
ORIGIN_FILE = ROOT / "sources" / "world_origin.json"


def _shift() -> tuple[int, int]:
    try:
        s = json.loads(ORIGIN_FILE.read_text())["shift_cells"]
    except FileNotFoundError:
        return 0, 0
    dx, dy = int(s[0]), int(s[1])
    if dx % 2 or dy % 2:
        raise ValueError(f"{ORIGIN_FILE}: shift {dx}, {dy} is not even (a map cell is two Skyrim cells)")
    return dx, dy


SHIFT = _shift()
SHIFT_UNITS = (SHIFT[0] * SKYRIM_CELL_UNITS, SHIFT[1] * SKYRIM_CELL_UNITS)
PX_PER_SKYRIM_CELL = PX_PER_CELL // 2


def px_origin(shift: tuple[int, int]) -> tuple[int, int]:
    """(X0_PX, Y0_PX) of a world whose origin is `shift` Skyrim cells from the map's own."""
    return SOURCE_X0_PX - shift[0] * PX_PER_SKYRIM_CELL, SOURCE_Y0_PX + shift[1] * PX_PER_SKYRIM_CELL


X0_PX, Y0_PX = px_origin(SHIFT)   # west edge of cell column x = 0 of the world; where the world's line y = 0 falls


def source_cell(cx: int, cy: int) -> tuple[int, int]:
    """A Skyrim cell of the world in the map's own numbering: what a seed, an identity, a sort key or a band
    threshold reads, so that moving the origin moves no draw and renames no reference."""
    return cx - SHIFT[0], cy - SHIFT[1]


def source_map_cell(mx: int, my: int) -> tuple[int, int]:
    """A map cell (two Skyrim cells a side) in the map's own numbering: what a place's id is named by."""
    return mx - SHIFT[0] // 2, my - SHIFT[1] // 2


def source_key(cx: int, cy: int) -> str:
    """'x,y' of a cell in the map's own numbering: the cell part of a placed reference's identity."""
    sx, sy = source_cell(cx, cy)
    return f"{sx},{sy}"


def seed_cell(cx: int, cy: int) -> tuple[int, int]:
    """The two seed words of a cell's draws (its map-frame numbers, 16 bits each)."""
    sx, sy = source_cell(cx, cy)
    return sx & 0xFFFF, sy & 0xFFFF


def source_xy(x: float, y: float) -> tuple[float, float]:
    """A world position in the map's own frame (see source_cell)."""
    return x - SHIFT_UNITS[0], y - SHIFT_UNITS[1]


def source_path_key(path) -> str:
    """Sort key of a `cy+NNN` / `cy-NNN` row shard: its path with the row named in the map's frame, so shards are
    read in the order they always were, whatever the origin."""
    p = Path(path)
    stem, rest = p.name[2:6], p.name[6:]
    return str(p.parent / f"cy{source_cell(0, int(stem))[1]:+04d}{rest}")


def px_to_world(px: float, py: float) -> tuple[float, float]:
    """A map pixel position (x right, y down; pixel centres at +0.5) to world units (x east, y north)."""
    return (px - X0_PX) * UNITS_PER_PX, -(py - Y0_PX) * UNITS_PER_PX


def world_to_px(x: float, y: float) -> tuple[float, float]:
    return x / UNITS_PER_PX + X0_PX, -y / UNITS_PER_PX + Y0_PX


def px_to_cell(px: float, py: float) -> tuple[int, int]:
    """The Morrowind cell holding a map pixel position."""
    x, y = px_to_world(px, py)
    return math.floor(x / CELL_UNITS), math.floor(y / CELL_UNITS)


def cell_px_box(cx: int, cy: int) -> tuple[int, int, int, int]:
    """(left, top, right, bottom) in px of a cell; right and bottom exclusive."""
    left = X0_PX + cx * PX_PER_CELL
    top = Y0_PX - (cy + 1) * PX_PER_CELL
    return left, top, left + PX_PER_CELL, top + PX_PER_CELL


def cell_range() -> tuple[range, range]:
    """Every cell wholly or partly on the image: (x range, y range)."""
    x_lo = math.floor((0 - X0_PX) / PX_PER_CELL)
    x_hi = math.floor((WIDTH_PX - 1 - X0_PX) / PX_PER_CELL)
    y_hi = -math.floor((0 - Y0_PX) / PX_PER_CELL) - 1
    y_lo = -math.floor((HEIGHT_PX - 1 - Y0_PX) / PX_PER_CELL) - 1
    return range(x_lo, x_hi + 1), range(y_lo, y_hi + 1)


def metres(units: float) -> float:
    return units / UNITS_PER_METRE
