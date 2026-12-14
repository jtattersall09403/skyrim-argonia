"""What the scenes and quests builds read of the places plugin, as one digest: the key of those steps in place of the
whole plugin's hash, so a change of a place that moves nothing they read never rebuilds them.

They read (tools/questform/scenes.py built_places, compile.py _built_actors, baseindex, PlaceCheck.cs): every form
record by content (bases, containers, globals, levelled lists, cells), every placed actor whole (where a cast person
stands), every placed thing's base, and, in the cells where the scenes and quests plugins place things, every placed
record whole, and in the exterior squares round each of their placed things (the navmesh, ground and statics a
placement is checked against). Outside those cells a placed thing's
position, the navmesh and the ground are read by neither.

    python3 -m tools.questform.places_view <places esp> [<scenes or quests esp>...]   prints the 16-hex digest
"""
import hashlib
import struct
import sys
from pathlib import Path

from tools.argonia_world.esm import Plugin

PLACED = {"REFR", "ACHR", "PGRE", "PHZD", "NAVM", "LAND"}
CELL_GROUPS = (6, 8, 9, 10)


def _cell(r) -> int | None:
    return next((lab for t, lab in reversed(r.parents) if t in CELL_GROUPS), None)


def quest_cells(plugins: list[Path]) -> tuple[set[str], set[tuple[int, int]]]:
    """The cells (form keys) the scenes and quests plugins place a thing in, and the exterior grid squares round each
    placed thing (its own and the eight about it: the statics round a spot near a cell's edge)."""
    out, grid = set(), set()
    for p in plugins:
        if not p.exists():
            continue
        pl = Plugin.read(p)
        for r in pl.records():
            if r.sig in PLACED and (c := _cell(r)) is not None:
                out.add(pl.form_key(c))
                d = r.sub("DATA")
                if r.sig != "NAVM" and d and len(d) >= 8:
                    x, y = struct.unpack_from("<2f", d)
                    gx, gy = int(x // 4096), int(y // 4096)
                    grid |= {(gx + i, gy + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    return out, grid


def cell_grids(pl) -> dict[int, tuple[int, int]]:
    """Each exterior cell record's grid square (XCLC)."""
    return {r.formid: struct.unpack_from("<2i", r.sub("XCLC")) for r in pl.records("CELL") if r.sub("XCLC")}


def digest(esp: Path, built: list[Path]) -> str:
    h = hashlib.sha256()
    if not all(p.exists() for p in built) or not built:
        h.update(b"whole" + esp.read_bytes())   # no earlier build to scope by: the whole plugin
        return h.hexdigest()[:16]
    cells, grid = quest_cells(built)
    pl = Plugin.read(esp)
    grids = cell_grids(pl)
    for r in pl.records():
        c = _cell(r)
        if r.sig in PLACED and c is not None and r.sig != "ACHR" and pl.form_key(c) not in cells \
                and grids.get(c) not in grid:
            if r.sig in ("REFR", "PGRE", "PHZD"):
                h.update(f"{r.sig}{r.formid:08X}".encode() + (r.sub("NAME") or b""))
            continue
        h.update(f"{r.sig}{r.formid:08X}{r.flags}".encode())
        for s, d in r.subs:
            h.update(s.encode() + len(d).to_bytes(4, "little") + d)
    return h.hexdigest()[:16]


if __name__ == "__main__":
    print(digest(Path(sys.argv[1]), [Path(a) for a in sys.argv[2:]]))
