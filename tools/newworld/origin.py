"""Move the new world's origin by a whole, even number of Skyrim cells: a relabel, never a regeneration.

    python -m tools.newworld.origin extent DX DY                 # what lies within 64 cells after the move
    python -m tools.newworld.origin stores                       # every store the move rewrites, and how
    python -m tools.newworld.origin dump --out O --repo R [--autosave A] > d.json   # every position and cell number
    python -m tools.newworld.origin apply DX DY --out O --repo R [--autosave A] [--the-owner-said-go]
    python -m tools.newworld.origin prove DX DY --out O --repo R [--autosave A]    # in a scratch copy: see below

The worldspace's origin sits where the source map put it (frame.py), far south of the province. Moving it by
(DX, DY) cells adds (4096 DX, 4096 DY) units to every stored world position and (DX, DY) to every cell number
(DX/2, DY/2 to a map cell, which is two Skyrim cells a side: so both are even). Heights, textures, landcover and
every other byte stay as they are; a cell's content keeps its bytes under its new number.

What the move rewrites is the short list of stores that hold a copy of the origin, a world position or a cell
number and that no step of the world makes (STORES, and docs/design/world-origin.md): the one constant
(`newworld/sources/world_origin.json`, read by frame.py, from which the database and everything drawn from map
pixels follow), the fixed base ground's origin fields and cell keys, the held-ground and patch sources, every
drafted place's files and the owner's studio saves, notes and autosaves. Every stage after the base reads those and
is written out again after them; seeds, identities, sort keys and band thresholds read
the map's frame (frame.source_cell), so it makes the same content at the new numbers.

Numbers are edited as the text they are stored as (decimal arithmetic on the token, every other byte kept), so a
move by (a, b) and then (-a, -b) gives the files back byte for byte. `prove` makes that true of a scratch copy:
before and after dumps differ by exactly the offset at every position and cell number and nowhere else, the round
trip is byte-identical, and the shards that move by name keep their bytes.

`apply` refuses the main tree's own build, sources and places unless --the-owner-said-go: the move is the owner's
call (docs/phases/owner-108.md, row Z1, has the run).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CELL = 4096
LIMIT = 64   # cells from the origin the game plays well within (docs/research/modding-skills/WORLD-ORIGIN.md)


@dataclass(frozen=True)
class Shift:
    dx: int
    dy: int

    def __post_init__(self):
        if self.dx % 2 or self.dy % 2:
            raise SystemExit(f"origin: a shift of ({self.dx}, {self.dy}) cells is not even: a map cell is two Skyrim "
                             "cells, and the scope, the regions and the database count map cells")

    def by(self, kind: str) -> int:
        return {"x": self.dx * CELL, "y": self.dy * CELL, "cx": self.dx, "cy": self.dy,
                "mx": self.dx // 2, "my": self.dy // 2,
                "px": -20 * self.dx, "py": 20 * self.dy}[kind]   # the map frame's origin pixel: 20 a cell

    def inverse(self) -> "Shift":
        return Shift(-self.dx, -self.dy)


# ---- JSON as text: numbers and keys edited in place --------------------------------------------------------------

_TOK = re.compile(r'\s*(?:("(?:[^"\\]|\\.)*")|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|([{}\[\]:,])|(true|false|null))')


class Num:
    __slots__ = ("text", "start", "end")

    def __init__(self, text, start, end):
        self.text, self.start, self.end = text, start, end

    @property
    def value(self) -> Decimal:
        return Decimal(self.text)


class Key(str):
    """A dict key that remembers where its quoted text lies."""
    span: tuple


def parse(text: str, pos: int = 0):
    """A JSON value whose numbers are Num and whose dict keys are Key (with their spans): (value, end)."""
    def tok(p):
        m = _TOK.match(text, p)
        if not m:
            raise ValueError(f"not JSON at {p}: {text[p:p + 30]!r}")
        return m

    def val(p):
        m = tok(p)
        s, n, punct, lit = m.groups()
        if s is not None:
            return json.loads(s), m.end()
        if n is not None:
            return Num(n, m.start(2), m.end(2)), m.end()
        if lit is not None:
            return {"true": True, "false": False, "null": None}[lit], m.end()
        if punct == "[":
            out, p = [], m.end()
            m2 = tok(p)
            if m2.group(3) == "]":
                return out, m2.end()
            while True:
                v, p = val(p)
                out.append(v)
                m2 = tok(p)
                p = m2.end()
                if m2.group(3) == "]":
                    return out, p
        if punct == "{":
            out, p = {}, m.end()
            m2 = tok(p)
            if m2.group(3) == "}":
                return out, m2.end()
            while True:
                mk = tok(p)
                k = Key(json.loads(mk.group(1)))
                k.span = (mk.start(1), mk.end(1))
                p = tok(mk.end()).end()          # the colon
                v, p = val(p)
                out[k] = v
                m2 = tok(p)
                p = m2.end()
                if m2.group(3) == "}":
                    return out, p
        raise ValueError(f"unexpected {punct!r} at {p}")
    return val(pos)


class Edits:
    """The numbers and keys of one text that a move changes, each with its kind; applied, or dumped."""

    def __init__(self, shift: Shift):
        self.shift, self.items = shift, []   # (start, end, old, new, kind, path)

    def num(self, n, kind: str, path: str) -> None:
        if not isinstance(n, Num):
            return
        if "e" in n.text.lower():
            raise ValueError(f"{path}: {n.text} is written with an exponent; the move keeps text exactly and refuses it")
        new = n.value + self.shift.by(kind)
        self.items.append((n.start, n.end, n.text, _dec(new), kind, path))

    def vec(self, v, path: str, kinds=("x", "y")) -> None:
        """[x, y] or [x, y, z]: x and y move, z stays."""
        if isinstance(v, list) and len(v) >= 2 and all(isinstance(a, Num) for a in v[:2]):
            for a, k in zip(v, kinds):
                self.num(a, k, path)

    def set(self, n, value: int, kind: str, path: str) -> None:
        """A number the move makes again by its rule, not by the offset (the LOD's grid: mapdata.lod_settings)."""
        if isinstance(n, Num):
            self.items.append((n.start, n.end, n.text, str(value), kind, path))

    def key(self, k: Key, kinds: tuple, path: str) -> None:
        a, b = (int(t) for t in k.split(","))
        new = f"{a + self.shift.by(kinds[0])},{b + self.shift.by(kinds[1])}"
        self.items.append((k.span[0] + 1, k.span[1] - 1, str(k), new, "key:" + kinds[0][0], path))

    def apply(self, text: str) -> str:
        out, last = [], 0
        for s, e, _, new, _, _ in sorted(self.items):
            out.append(text[last:s])
            out.append(new)
            last = e
        out.append(text[last:])
        return "".join(out)


def _dec(d: Decimal) -> str:
    s = str(d)
    return "0" if s == "-0" else s


# ---- what moves in each kind of store ----------------------------------------------------------------------------

def _pair(e: Edits, v, path, kinds):
    if isinstance(v, list) and len(v) >= 2 and all(isinstance(a, Num) and "." not in a.text for a in v[:2]):
        e.num(v[0], kinds[0], path)
        e.num(v[1], kinds[1], path)


def m_build(e, d, path):            # terrain/build.json: the heightmap's north-west corner
    e.num(d["origin_world_x"], "x", path + ".origin_world_x")
    e.num(d["origin_world_y"], "y", path + ".origin_world_y")


def m_legend(e, d, path):           # landcover/legend.json
    e.vec(d["origin_world"], path + ".origin_world")


def _grid(e, g, path):
    e.num(g["origin_x"], "x", path + ".origin_x")
    e.num(g["origin_y"], "y", path + ".origin_y")
    for k in ("cx0", "cx1"):
        if k in g:
            e.num(g[k], "cx", f"{path}.{k}")
    for k in ("cy_top", "cy_bottom"):
        if k in g:
            e.num(g[k], "cy", f"{path}.{k}")


def m_land(e, d, path):             # out/newworld/plugin/land/manifest.json
    _grid(e, d["grid"], path + ".grid")
    mk = d.get("marker")
    if isinstance(mk, dict):
        e.num(mk["x"], "x", path + ".marker.x")
        e.num(mk["y"], "y", path + ".marker.y")
        _pair(e, mk.get("cell"), path + ".marker.cell", ("cx", "cy"))


def m_patched(e, d, path):          # out/newworld/plugin/patch/land/manifest.json: the cells the patches reach (patches.py)
    for c in d.get("cells") or []:
        _pair(e, c, path + ".cells[]", ("cx", "cy"))


def m_patched_tex(e, d, path):      # out/newworld/plugin/patch/tex/manifest.json: the quadrants the road paint patch repaints (roadpatch.py)
    for k in ("quadrants", "cannot"):
        for c in d.get(k) or []:
            _pair(e, c, f"{path}.{k}[]", ("cx", "cy"))


def m_texcheck(e, d, path):         # out/newworld/plugin/tex/check.json: where each worst case lies, [cx, cy(, k)]
    for k, v in d.items():
        if k.endswith("_at") or k.endswith("_at_cell"):
            _pair(e, v, f"{path}.{k}", ("cx", "cy"))


def m_cells(e, d, path):            # out/newworld/plugin/cells.json: "cx,cy" -> the cell's water and region
    for k in d["cells"]:
        e.key(k, ("cx", "cy"), path + ".cells")


def m_mapcell_list(e, d, path):     # scope_cells.json, margin_cells.json: [mx, my] map cells
    for v in d:
        _pair(e, v, path + "[]", ("mx", "my"))


def m_mapcell_keys(e, d, path):     # cell_region.json: "mx,my" -> region
    for k in d:
        e.key(k, ("mx", "my"), path)


def m_flow(e, d, path):             # water_flow_cells.json: {"cell": [cx, cy], ...}
    for r in d:
        _pair(e, r.get("cell"), path + "[].cell", ("cx", "cy"))


def m_origin(e, d, path):           # newworld/sources/world_origin.json: the constant itself
    _pair(e, d["shift_cells"], path + ".shift_cells", ("cx", "cy"))


def m_held(e, d, path):             # newworld/sources/terrain_held.json: each place's held cells
    for pid, p in d.get("places", {}).items():
        for c in p.get("cells", []):
            _pair(e, c, f"{path}.places.{pid}.cells[]", ("cx", "cy"))


def m_cellrow(e, d, path):          # a row with a "cell": [cx, cy] and cell-local verts (land.jsonl, ground patches)
    _pair(e, d.get("cell"), path + ".cell", ("cx", "cy"))


# A place's files and the studio's edits: every vector under a position key moves when the space it lies in is the
# exterior. The space is the nearest enclosing "space" (a door's far end: "to_space"); a place's own rows are the
# exterior unless they say otherwise. What is in the source place's own frame (the fit's pivot, the districts' `at`,
# a room's cut, a seat's footprint) never moves.
POS_KEYS = {"pos", "arrival", "points", "outline", "polygon", "line", "anchor", "to", "face"}
LINKS = {"room", "door"}   # a door's or a room link's own "space" names where it leads; its arrival is this side's
NOT_WORLD = {"wholesale", "cut", "seat", "pivot", "source", "src", "foot", "box", "rot"}


def _vecs(e, v, path):
    if isinstance(v, list) and v and isinstance(v[0], list):
        for i, p in enumerate(v):
            _vecs(e, p, f"{path}[]")
    else:
        e.vec(v, path)


def m_place_tree(e, d, path, space="exterior", link=False):
    if isinstance(d, list):
        for v in d:
            m_place_tree(e, v, path + "[]", space)
        return
    if not isinstance(d, dict):
        return
    if d.get("interior") is False and isinstance(d.get("x"), Num) and isinstance(d.get("y"), Num):
        e.num(d["x"], "x", path + ".x")         # the quest form's `at` outside (a station's post): world units
        e.num(d["y"], "y", path + ".y")
    sp = d.get("space", space) if not link else space
    sp = space if not isinstance(sp, str) else sp
    for k, v in d.items():
        p = f"{path}.{k}"
        if k in NOT_WORLD:
            continue
        if k == "to_pos":
            if d.get("to_space", "exterior") == "exterior":
                e.vec(v, p)
        elif k == "cell" and "verts" in d:
            _pair(e, v, p, ("cx", "cy"))
        elif k in POS_KEYS and isinstance(v, list):
            if sp == "exterior":
                _vecs(e, v, p)
        elif k == "at" and isinstance(v, list):            # a note's camera
            if sp == "exterior":
                e.vec(v, p)
        elif k in ("x", "y") and isinstance(v, Num) and "face" in d:   # arrival.json
            e.num(v, k, p)
        elif k == "fit" and isinstance(v, dict):
            for kk in ("anchor",):
                if kk in v:
                    e.vec(v[kk], f"{p}.{kk}")
            for cid, c in (v.get("clusters") or {}).items():
                for kk in ("to", "rejoined_from"):     # where a cluster was laid, and where it was rejoined from
                    if isinstance(c, dict) and kk in c:
                        e.vec(c[kk], f"{p}.clusters.{cid}.{kk}")
        elif isinstance(v, (dict, list)):
            m_place_tree(e, v, p, sp, link=k in LINKS)


def m_space_refs(e, d, path):       # spaces/<space>/refs.jsonl: the exterior's rows whole, a room's doors out
    if path.split("/")[-2] == "exterior":
        return m_place_tree(e, d, path)
    door = d.get("door")
    if isinstance(door, dict) and door.get("to_space", "exterior") == "exterior" and "to_pos" in door:
        e.vec(door["to_pos"], path + ".door.to_pos")


def m_refs(e, d, path):
    """A generated row and whatever it nests (placed and edited refs, mist, creatures, critters, harvest, dressing,
    an edit's before and after): `x` and `y` beside a `z`, every `pos`, every `cell` pair. Ids, form ids, bases,
    rotations and heights stay."""
    if isinstance(d, list):
        for i, v in enumerate(d):
            m_refs(e, v, f"{path}[]")
        return
    if not isinstance(d, dict):
        return
    if isinstance(d.get("x"), Num) and isinstance(d.get("y"), Num) and "z" in d:
        e.num(d["x"], "x", path + ".x")
        e.num(d["y"], "y", path + ".y")
    for k, v in d.items():
        if k in ("x", "y", "rot", "rx", "ry", "rz", "seat"):
            continue
        if k == "pos":
            e.vec(v, f"{path}.pos")
        elif k in ("cell", "place_cell"):
            _pair(e, v, f"{path}.cell", ("cx", "cy"))
        elif isinstance(v, (dict, list)):
            m_refs(e, v, f"{path}.{k}")


def lod_of(bounds: list[int]) -> tuple:
    """mapdata.lod_settings from the map's bounds [x0, y0, x1 + 1, y_top + 1] (the land grid's cells)."""
    from tools.newworld.world import mapdata
    from tools.newworld.world import units as su
    x0, y0, x1, y1 = bounds
    g = su.Grid("-", (x1 - x0) * 32 + 1, (y1 - y0) * 32 + 1, x0 * 4096.0, y1 * 4096.0, 0.0)
    return mapdata.lod_settings(g)


def m_map(e, d, path):              # out/newworld/plugin/map/map.json: its boxes of cells, and the LOD grid made again from them
    for k, kinds in (("land_cells", ("cx", "cx", "cy", "cy")), ("province_cells", ("cx", "cx", "cy", "cy")),
                     ("bounds", ("cx", "cy", "cx", "cy")), ("nw", ("cx", "cy")), ("se", ("cx", "cy"))):
        for n, kind in zip(d.get(k) or [], kinds):
            e.num(n, kind, f"{path}.{k}")
    b = [int(n.text) for n in d["bounds"]]
    moved = [b[0] + e.shift.dx, b[1] + e.shift.dy, b[2] + e.shift.dx, b[3] + e.shift.dy]
    for n, v in zip(d.get("lod") or [], lod_of(moved)):
        e.set(n, v, "lod", f"{path}.lod")


def m_cell_counts(e, d, path):      # counts.json: {"cx,cy": n} (or under "cells")
    for k, v in d.items():
        if re.fullmatch(r"-?\d+,-?\d+", k):
            e.key(k, ("cx", "cy"), path)
        elif k == "cells" and isinstance(v, dict):
            for kk in v:
                e.key(kk, ("cx", "cy"), path + ".cells")


def m_nav_report(e, d, path):       # the navmesh's build.json and check.json: its box of cells and every spot it names
    if isinstance(d, list):
        for v in d:
            m_nav_report(e, v, path + "[]")
        return
    if not isinstance(d, dict):
        return
    for k, v in d.items():
        p = f"{path}.{k}"
        if k == "box" and isinstance(v, list) and len(v) == 4:
            for a, kind in zip(v, ("cx", "cy", "cx", "cy")):
                e.num(a, kind, p)
        elif k == "at":
            e.vec(v, p)
        elif k == "road" and isinstance(v, list):
            for q in v:
                e.vec(q, p + "[]")
        elif isinstance(v, (dict, list)):
            m_nav_report(e, v, p)


# ---- the encoded navmesh: NAVM records (NVNM) and the NAVI (NVMI) in base64 --------------------------------------

def _f32_moved(a, off):
    import numpy as np
    return (np.asarray(a, dtype=np.float64) + off).astype(np.float32)


def navm_moved(b64: str, shift: Shift) -> str:
    """One NAVM record moved: its NVNM's cell header by (dx, dy), its vertices and its lookup grid's bounds by the
    offset in units (each the float32 nearest the moved value); triangles, links, doors, cover and the grid's cells
    as they were, the record's header and every other subrecord byte for byte."""
    import base64
    import struct
    from tools.navmesh import esm as E, nvnm
    raw = base64.b64decode(b64)
    head, data = raw[:24], raw[24:]
    out = b""
    for sig, payload in E.subrecords(data):
        if sig == b"NVNM":
            n = nvnm.decode(payload)
            if n.grid_xy is None:
                raise ValueError("an interior NVNM in the world's navmesh")
            n.grid_xy = (n.grid_xy[0] + shift.dx, n.grid_xy[1] + shift.dy)
            v = n.verts.astype("<f4").copy()
            v[:, 0] = _f32_moved(v[:, 0], shift.by("x"))
            v[:, 1] = _f32_moved(v[:, 1], shift.by("y"))
            n.verts = v
            import numpy as np
            bd = np.asarray(n.bounds, dtype=np.float32).copy()     # min x, y, z, max x, y, z
            bd[[0, 3]] = _f32_moved(bd[[0, 3]], shift.by("x"))
            bd[[1, 4]] = _f32_moved(bd[[1, 4]], shift.by("y"))
            n.bounds = bd
            payload = nvnm.encode(n)
        out += E.pack_subrecord(sig, payload)
    head = head[:4] + struct.pack("<I", len(out)) + head[8:]
    return base64.b64encode(head + out).decode("ascii")


def navi_moved(b64: str, shift: Shift) -> str:
    """The NAVI moved: each NVMI's approximate location by the offset (float32) and its pathing cell by (dx, dy);
    NVER, NVPP and every link as they were. An NVMI with island data is refused (the builder writes none)."""
    import base64
    import struct
    from tools.navmesh import esm as E
    raw = base64.b64decode(b64)
    head, data = raw[:24], raw[24:]
    out = b""
    for sig, p in E.subrecords(data):
        if sig == b"NVMI":
            navm, flags, x, y, z, pref = struct.unpack_from("<II3ff", p, 0)
            o = 24
            n = struct.unpack_from("<I", p, o)[0]; o += 4 + 4 * n          # edge links
            n = struct.unpack_from("<I", p, o)[0]; o += 4 + 4 * n          # preferred edge links
            n = struct.unpack_from("<I", p, o)[0]; o += 4 + 8 * n          # door links
            if p[o] != 0:
                raise ValueError(f"NVMI {navm:06X}: island data, which the move does not know")
            crc, world, gy, gx = struct.unpack_from("<IIhh", p, o + 1)
            if o + 13 != len(p):
                raise ValueError(f"NVMI {navm:06X}: {len(p) - o - 13} bytes after the pathing cell")
            mx, my = (float(v) for v in (_f32_moved([x], shift.by("x"))[0], _f32_moved([y], shift.by("y"))[0]))
            p = (struct.pack("<II3ff", navm, flags, mx, my, z, pref) + p[24:o + 1]
                 + struct.pack("<IIhh", crc, world, gy + shift.dy, gx + shift.dx))
        out += E.pack_subrecord(sig, p)
    head = head[:4] + struct.pack("<I", len(out)) + head[8:]
    return base64.b64encode(head + out).decode("ascii")


def t_navm_rows(raw: bytes, shift: Shift) -> bytes:
    """navmesh/navm/cy+NNN.jsonl.gz: each line's record moved and its cell x, y; gzip as the stitch writes it."""
    import gzip
    import io
    lines = []
    for ln in gzip.decompress(raw).decode("ascii").splitlines():
        r = json.loads(ln)
        r.update(navm=navm_moved(r["navm"], shift), x=r["x"] + shift.dx, y=r["y"] + shift.dy)
        lines.append(json.dumps(r))
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0, filename="") as z:
        z.write(("\n".join(lines) + "\n").encode("ascii"))
    return buf.getvalue()


def t_navi(raw: bytes, shift: Shift) -> bytes:
    d = json.loads(raw)
    d["navi"] = navi_moved(d["navi"], shift)
    return (json.dumps(d, sort_keys=True) + "\n").encode()


def _db_fields(fields: dict):
    """A database table's row mover: each named column moved as its kind."""
    def m(e, d, path):
        for k, kind in fields.items():
            if isinstance(d.get(k), Num):
                e.num(d[k], kind, f"{path}.{k}")
    return m


DB_TABLES = {
    "place": {"world_x": "x", "world_y": "y", "cell_x": "mx", "cell_y": "my"},
    "road_vertex": {"world_x": "x", "world_y": "y"},
    "road_node": {"world_x": "x", "world_y": "y"},
    "border_vertex": {"world_x": "x", "world_y": "y"},
    "cell": {"x": "mx", "y": "my"},
    "place_encounter": {"cell_x": "mx", "cell_y": "my"},
    "terrain_build": {"origin_world_x": "x", "origin_world_y": "y"},
    "map_frame": {"cell_x0_px": "px", "cell_y0_px": "py"},
}


@dataclass(frozen=True)
class Store:
    name: str
    root: str          # "out" (a build's out/newworld), "repo", "autosave" (the studio's out/places/autosave)
    glob: str
    mover: object = None   # a JSON mover: numbers and keys edited in place as text
    jsonl: bool = False
    rows: bool = False     # the files are row shards (cy+NNN.*) renamed with their rows
    raw: object = None     # a file the move rewrites whole: (bytes, shift) -> bytes (an encoded record)
    how: str = ""
    made: bool = False     # a stage's output (a layer or a file written out), not a source


O = "out"
STORES = (
    Store("terrain build", O, "terrain/build.json", m_build, how="origin_world_x, origin_world_y (units)"),
    Store("landcover legend", O, "landcover/legend.json", m_legend, how="origin_world (units)"),
    Store("land manifest", O, "plugin/land/manifest.json", m_land,
          how="grid origin (units), cx0/cx1/cy_top/cy_bottom, the start marker, the shard names"),
    Store("land rows", O, "plugin/land/cy*.bin", rows=True, how="renamed, bytes kept"),
    Store("paint manifest", O, "plugin/tex/manifest.json", lambda e, d, p: None, how="the shard names"),
    Store("paint rows", O, "plugin/tex/cy*.*", rows=True, how="renamed, bytes kept"),
    Store("paint check", O, "plugin/tex/check.json", m_texcheck, how="each *_at cell"),
    Store("cells", O, "plugin/cells.json", m_cells, how='"cx,cy" keys'),
    Store("scope", O, "scope_cells.json", m_mapcell_list, how="[mx, my] map cells"),
    Store("margin", O, "margin_cells.json", m_mapcell_list, how="[mx, my] map cells"),
    Store("regions by cell", O, "cell_region.json", m_mapcell_keys, how='"mx,my" keys'),
    Store("flow cells", O, "water_flow_cells.json", m_flow, how="cell [cx, cy]"),
    # the stages after the base: their outputs relabelled, so nothing is placed again
    Store("patched land", O, "plugin/patch/land/manifest.json", m_patched, made=True, how="the patched cells; the shard names"),
    Store("patched land rows", O, "plugin/patch/land/cy*.bin", rows=True, made=True, how="renamed, bytes kept"),
    Store("patched paint", O, "plugin/patch/tex/manifest.json", m_patched_tex, made=True, how="the repainted quadrants; the shard names"),
    Store("patched paint rows", O, "plugin/patch/tex/cy*.bin", rows=True, made=True, how="renamed, bytes kept"),
    Store("placed refs", O, "plugin/placed/flora/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True,
          how="x, y, pos, cell; renamed"),
    Store("placed counts", O, "plugin/placed/flora/counts.json", m_cell_counts, made=True, how='"cx,cy" keys'),
    Store("edited refs", O, "plugin/refs/flora/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True,
          how="x, y, pos, cell; renamed"),
    Store("edited counts", O, "plugin/refs/flora/counts.json", m_cell_counts, made=True, how='"cx,cy" keys'),
    Store("edits applied", O, "plugin/refs/flora/edits.json", m_refs, made=True, how="each edit's positions and cells"),
    Store("mist", O, "plugin/refs/mist/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y; renamed"),
    Store("shore sound", O, "plugin/refs/shore/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y; renamed"),
    Store("base creatures", O, "plugin/placed/ecology/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("base critters", O, "plugin/placed/ecology/critters/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("base harvest", O, "plugin/placed/ecology/harvest/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("creatures", O, "plugin/ecology/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("critters", O, "plugin/ecology/critters/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("landing", O, "plugin/ecology/landing/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("harvest", O, "plugin/ecology/harvest/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("dressing", O, "plugin/dressing/cy*.jsonl", m_refs, jsonl=True, rows=True, made=True, how="x, y, cell"),
    Store("map", O, "plugin/map/map.json", m_map, made=True, how="its boxes of cells; the LOD grid by its rule"),
    Store("markers", O, "plugin/map/markers.json", m_refs, made=True, how="x, y, cell"),
    Store("teleports", O, "plugin/map/teleports.json", m_refs, made=True, how="x, y, cell, place cell"),
    Store("navmesh build", O, "plugin/navmesh/build.json", m_nav_report, made=True, how="box, spots"),
    Store("navmesh check", O, "plugin/navmesh/check.json", m_nav_report, made=True, how="box, spots"),
    Store("navmeshes", O, "plugin/navmesh/navm/cy*.jsonl.gz", raw=t_navm_rows, rows=True, made=True,
          how="NVNM cell, vertices, bounds; renamed"),
    Store("navmesh index", O, "plugin/navmesh/navi.json", raw=t_navi, made=True, how="NVMI location and pathing cell"),
    # the world database, which the `db` stage makes from the map's frame: its positions and cells relabelled
    *(Store(f"db {t}", "db", f"{t}.jsonl", _db_fields(f), jsonl=True, made=True, how=", ".join(f))
      for t, f in DB_TABLES.items()),
    # the sources
    Store("the origin", "repo", "newworld/sources/world_origin.json", m_origin, how="shift_cells += (dx, dy)"),
    Store("held ground", "repo", "newworld/sources/terrain_held.json", m_held, how="each place's cells"),
    Store("ground patches", "repo", "newworld/sources/ground_patches.jsonl", m_cellrow, jsonl=True, how="cell"),
    Store("placed places", "repo", "newworld/sources/research/places/*.json",
          lambda e, d, p: [_db_fields(DB_TABLES["place"])(e, r["at"], f"{p}.records[].at")
                           for r in d.get("records", []) if isinstance(r.get("at"), dict)],
          how="a place the map does not mark, or one moved off its mark: its at's world_x/y and map cell"),
    Store("place needs", "repo", "newworld/sources/needs/*.json", m_place_tree, how="a need's spot (near.pos)"),
    Store("ways owed", "repo", "newworld/places/ways_owed.jsonl", m_place_tree, jsonl=True, how="each owed way's at"),
    Store("place files", "repo", "newworld/places/*/*.json", m_place_tree, how="exterior vectors (place.json fit, draft adds, arrival)"),
    Store("place rows", "repo", "newworld/places/*/*.jsonl", m_place_tree, jsonl=True,
          how="exterior vectors (paths, walks, people, quests, paint, clear), land rows' cell"),
    Store("refs", "repo", "newworld/places/*/spaces/*/refs.jsonl", m_space_refs, jsonl=True,
          how="the exterior's: pos, door arrival, to_pos; a room's: a door's to_pos when it leads out"),
    Store("agent edits", "repo", "newworld/places/*/agent-edits/*.json", m_place_tree, how="every exterior vector of every op"),
    Store("studio saves", "repo", "newworld/places/*/edits/*.json", m_place_tree, how="every exterior vector of every op"),
    Store("studio notes", "repo", "newworld/places/*/edits/*.jsonl", m_place_tree, jsonl=True, how="things' pos, the camera"),
    Store("studio autosaves", "autosave", "*.json", m_place_tree, how="every exterior vector (the owner's open session)"),
)
# the navmesh's working files (its raw cells, rasters and caches) are not relabelled: the move removes them, so a
# later navmesh run makes them again from the moved world instead of reading a stale row
NAV_WORK = ("plugin/navmesh/in", "plugin/navmesh/rows", "plugin/navmesh/cache", "plugin/navmesh/stitch",
            "plugin/navmesh/navm/rows.json")
# Written out again, never moved (docs/design/world-origin.md): the database (from the
# map frame), the map and teleports, the world file, out/places bundles, shards and plans, the held-ground cache,
# the Atlas, the story explorer and the LOD.


def roots(a) -> dict:
    db = Path(a.db) if getattr(a, "db", None) else Path(a.repo) / "newworld/story/data/db"
    return {"out": Path(a.out), "repo": Path(a.repo), "autosave": Path(a.autosave) if a.autosave else None, "db": db}


def files(st: Store, rt: dict) -> list[Path]:
    base = rt.get(st.root)
    if base is None or not base.exists():
        return []
    if any(c in st.glob for c in "*?["):
        got = sorted(p for p in base.glob(st.glob) if p.is_file())
        return [p for p in got if not st.rows or re.match(r"cy[+-]\d{3}\.", p.name)]
    p = base / st.glob
    return [p] if p.is_file() else []


def edits_of(st: Store, text: str, shift: Shift, rel: str) -> Edits:
    e = Edits(shift)
    if st.jsonl:
        pos, n = 0, 0
        for line in text.splitlines(keepends=True):
            if line.strip():
                v, _ = parse(text, pos)
                st.mover(e, v, f"{rel}:{n + 1}")
            pos += len(line)
            n += 1
    else:
        v, _ = parse(text)
        st.mover(e, v, rel)
        for m in re.finditer(r'"(cy[+-]\d{3}\.[a-z]+)"', text) if rel.endswith("manifest.json") else ():
            e.items.append((m.start(1), m.end(1), m.group(1), row_name(m.group(1), shift.dy), "name", rel + ".shards"))
    return e


def row_name(name: str, dy: int) -> str:
    return f"cy{int(name[2:6]) + dy:+04d}{name[6:]}"


@dataclass
class Unit:
    """One file the move changes: where it is, where it goes, and what it becomes."""
    store: Store
    path: Path
    new_path: Path
    rel: str

    def moved(self, shift: Shift, raw: bytes | None = None) -> tuple[bytes, Edits | None]:
        raw = self.path.read_bytes() if raw is None else raw
        st = self.store
        if st.raw is not None:
            return st.raw(raw, shift), None
        if st.mover is None:
            return raw, None
        e = edits_of(st, raw.decode("utf-8"), shift, self.rel)
        return e.apply(raw.decode("utf-8")).encode("utf-8"), e


def units(rt: dict, shift: Shift, made: bool = True):
    """Every file one move changes, store by store (`made`: with the stages' outputs)."""
    for st in STORES:
        if st.made and not made:
            continue
        for p in files(st, rt):
            q = p.with_name(row_name(p.name, shift.dy)) if st.rows else p
            yield Unit(st, p, q, f"{st.root}:{p.relative_to(rt[st.root])}")


def plan(rt: dict, shift: Shift):
    """[(store, path, Edits | None, new_name | None)]: the text stores' edits, for the dump and the checks."""
    out = []
    for u in units(rt, shift):
        e = None
        if u.store.mover is not None and u.store.raw is None:
            e = edits_of(u.store, u.path.read_text(encoding="utf-8"), shift, u.rel.split(":", 1)[1])
        out.append((u.store, u.path, e, u.new_path.name if u.new_path != u.path else None))
    return out


def digests_fixed(out: Path) -> list[Path]:
    """The digests a stage writes of its own shards, made again over the moved shards exactly as the stage makes
    them (place.py and edits.py: the shards' text north to south; ecology, harvest and dressing: name and bytes in
    the map frame's order; the navmesh: names and bytes as listed, with the NAVI). Returns the files rewritten."""
    from tools.newworld import frame as _f
    wrote = []

    def north_first(d: Path) -> list[Path]:
        return sorted(d.glob("cy*.jsonl"), key=lambda p: -int(p.name[2:6]))

    def replace(p: Path, text: str) -> None:   # a new file put in place: never written into (it may be a hard link)
        tmp = p.with_name(p.name + ".origin-tmp")
        tmp.write_text(text)
        os.replace(tmp, p)

    def put(p: Path, doc: dict, **dump) -> None:
        text = json.dumps(doc, **dump)
        if p.read_text() != text:
            replace(p, text)
            wrote.append(p)
    for d in ("placed/flora", "refs/flora"):
        man = out / "plugin" / d / "manifest.json"
        if man.exists():
            h = hashlib.sha256()
            for f in north_first(man.parent):
                h.update(f.read_bytes())
            doc = json.loads(man.read_text())
            indent = 1 if man.read_text().startswith("{\n") else None
            doc["shard_sha256"] = h.hexdigest()[:16]
            if d == "refs/flora" and isinstance(doc.get("placed"), dict):
                pm = out / "plugin/placed/flora/manifest.json"
                if pm.exists():
                    doc["placed"]["shard_sha256"] = json.loads(pm.read_text())["shard_sha256"]
            put(man, doc, indent=indent)
    for d, dirs in (("ecology", ("ecology", "ecology/critters", "ecology/landing")), ("ecology/harvest", ("ecology/harvest",)),
                    ("dressing", ("dressing",))):
        man = out / "plugin" / d / "manifest.json"
        if man.exists():
            h = hashlib.sha256()
            fs = [f for dd in dirs for f in (out / "plugin" / dd).glob("cy*.jsonl")]
            for f in sorted(fs, key=_f.source_path_key):
                h.update(f.name.encode() + f.read_bytes())
            doc = json.loads(man.read_text())
            doc["shard_sha256"] = h.hexdigest()
            put(man, doc, indent=1, sort_keys=d == "ecology")
    nav = out / "plugin/navmesh"
    if (nav / "build.json").exists() and (nav / "navi.json").exists():
        h = hashlib.sha256()
        for p in sorted((nav / "navm").glob("cy*.jsonl.gz")) + [nav / "navi.json"]:
            h.update(p.name.encode() + p.read_bytes())
        text = (nav / "build.json").read_text()
        doc = json.loads(text)
        doc["sha256"] = h.hexdigest()
        new = re.sub(r'("sha256":\s*")[0-9a-f]{64}(")', lambda m: m.group(1) + doc["sha256"] + m.group(2), text, count=1)
        if new != text:
            replace(nav / "build.json", new)
            wrote.append(nav / "build.json")
    return wrote


def apply(rt: dict, shift: Shift, made: bool = True) -> dict:
    """Rewrite every store: each file's new bytes written beside it first, then the renamed rows' old names
    removed, then every new file put in place; the stages' shard digests made again; the navmesh's working files
    removed. Returns counts."""
    n = {"files": 0, "numbers": 0, "renamed": 0}
    todo = []
    try:
        for u in units(rt, shift, made):
            new, e = u.moved(shift)
            if new == u.path.read_bytes() and u.new_path == u.path:
                continue
            tmp = u.new_path.with_name(u.new_path.name + ".origin-tmp")
            tmp.write_bytes(new)
            todo.append((u, tmp))
            n["files"] += 1
            n["numbers"] += len(e.items) if e is not None else 0
    except BaseException:                   # nothing is in place yet: the stores stand as they were
        for _, tmp in todo:
            tmp.unlink(missing_ok=True)
        raise
    for u, tmp in todo:
        if u.new_path != u.path:
            u.path.unlink()
            n["renamed"] += 1
    for u, tmp in todo:
        os.replace(tmp, u.new_path)
    if made and rt.get("out") is not None and rt["out"].exists():
        n["digests"] = len(digests_fixed(rt["out"]))
        for d in NAV_WORK:
            p = rt["out"] / d
            if p.is_file():
                p.unlink()
            if p.is_dir():
                for q in sorted(p.rglob("*"), reverse=True):
                    q.unlink() if q.is_file() else (q.rmdir() if not any(q.iterdir()) else None)
    return n


def dump(rt: dict) -> dict:
    """{file: {"sha": ..., "values": [[path, kind, text], ...], "masked": ...}} of every text store (a small tree:
    the tests' fixtures): the positions and cell numbers a move changes, and the rest blanked of them."""
    zero = Shift(0, 0)
    out = {}
    for st, p, e, new in plan(rt, zero):
        rel = f"{st.root}:{p.relative_to(rt[st.root])}"
        rec = out.setdefault(rel, {"sha": hashlib.sha256(p.read_bytes()).hexdigest()})
        if e is not None:
            rec.setdefault("values", []).extend([path, kind, old] for _, _, old, _, kind, path in sorted(e.items))
            rec["masked"] = hashlib.sha256(_masked(p.read_text(encoding="utf-8"), e).encode()).hexdigest()
    return out


def _masked(text: str, e: Edits) -> str:
    """The text with every value the move changes blanked: what must be identical before and after."""
    out, last = [], 0
    for s, t, _, _, kind, _ in sorted(e.items):
        out += [text[last:s], "\0"]
        last = t
    return "".join(out + [text[last:]])


BAND = (-1_100_000, -300_000)
_NUM = re.compile(r'("(?:[^"\\]|\\.)*")|(-\d{6,7}(?:\.\d+)?)(?![\w.])')


def _inband(text: str) -> set[int]:
    return {m.start(2) for m in _NUM.finditer(text) if m.group(2) and BAND[0] <= float(m.group(2)) <= BAND[1]}


def band_refusal(origin_file: Path | None = None) -> str | None:
    """Why the band proof cannot be made, or None. It is a second, independent proof that the stores' field lists
    name every world position, and holds only while the world lies wholly south of y = -300,000, which is while the
    origin is the map's own (shift 0, 0). Once the origin has moved the band says nothing; a later move needs a new
    independent proof, written first (docs/design/world-origin.md), and is refused until then."""
    from tools.newworld import frame
    try:
        shift = json.loads((origin_file or frame.ORIGIN_FILE).read_text())["shift_cells"]
    except FileNotFoundError:
        return None
    if [int(shift[0]), int(shift[1])] == [0, 0]:
        return None
    return (f"the origin is at shift {list(shift)}: the world no longer lies wholly south of y = -300,000, so the "
            "band proof of the field rules is void; write a new independent proof of the field lists "
            "(docs/design/world-origin.md, 'A later move') before any move")


def box_check(rt: dict, made: bool = True) -> list[str]:
    """While the world lies wholly south of y = -300,000 (as the map's frame puts it), any number in that band is a
    world y and nothing else is: every such number a text store holds must be one the move changes as a y, and
    every y it changes must be one; and no file of the sources, the places, the studio or the stages' outputs that
    no store covers may hold one. The cross-check of the movers' field rules against the data as it stands. Never
    skipped: once the band is void (band_refusal) it returns that as its fault."""
    why = band_refusal(rt["repo"] / "newworld/sources/world_origin.json")
    if why:
        return [why]
    zero = Shift(0, 0)
    bad = []
    covered = set()
    for u in units(rt, zero, made):
        covered.add(u.path.resolve())
        st = u.store
        if st.mover is None or st.raw is not None:
            continue
        text = u.path.read_text(encoding="utf-8")
        e = edits_of(st, text, zero, u.rel.split(":", 1)[1])
        moved = {s for s, _, _, _, k, _ in e.items if k in ("x", "y")}
        moved_y = {s for s, _, _, _, k, _ in e.items if k == "y"}
        held = _inband(text)
        for s in sorted(held - moved)[:3]:
            bad.append(f"{u.rel}: {text[s:s + 12]} at {s} is a world y the move leaves")
        for s in sorted(moved_y - held)[:3]:
            bad.append(f"{u.rel}: {text[s:s + 12]} at {s} is moved as a y but lies outside the world")
    bases = [rt["repo"] / "newworld/places", rt["repo"] / "newworld/sources", rt["autosave"]]
    if made and rt.get("out") is not None:
        bases += [rt["out"] / "plugin" / d for d in MADE_DIRS]
    for base in bases:
        for p in sorted(base.rglob("*.json*")) if base is not None and base.exists() else []:
            if p.resolve() in covered or p.name in UNMOVED or p.name.startswith("timelog-") or not re.search(r"\.jsonl?$", p.name):
                continue
            if any(str(p).startswith(str(rt["out"] / w)) for w in NAV_WORK) if rt.get("out") else False:
                continue                    # removed by the move
            if _inband(p.read_text(encoding="utf-8")):
                bad.append(f"{p}: holds world positions and no store moves it")
    return bad


# what the stages after the base write, searched whole for positions no store moves (the map and the world file
# are made again, not moved)
MADE_DIRS = ("placed", "refs", "ecology", "dressing", "navmesh", "patch", "smithing", "map")
# files that hold world positions in words or as a record of the past, which a move leaves as they were written
UNMOVED = {"timelog.jsonl"}


def is_frame_stamp(path: str) -> bool:
    """A field path naming a studio frame stamp's vector (`...frame.pos`, tools/places/studio/frames.py)."""
    return path.endswith(".frame.pos") or ".frame.pos[" in path


def field_extent_check(rt: dict, made: bool = True) -> list[str]:
    """What can still be checked at any origin: every position the stores' field lists name (kinds x and y, read as
    the stores hold them) lies inside the world's present extent, the map's image with a cell of margin."""
    from tools.newworld import frame
    x0, y1 = frame.px_to_world(0, 0)
    x1, y0 = frame.px_to_world(frame.WIDTH_PX, frame.HEIGHT_PX)
    lim = {"x": (x0 - frame.CELL_UNITS, x1 + frame.CELL_UNITS), "y": (y0 - frame.CELL_UNITS, y1 + frame.CELL_UNITS)}
    zero = Shift(0, 0)
    bad = []
    for u in units(rt, zero, made):
        st = u.store
        if st.mover is None or st.raw is not None:
            continue
        text = u.path.read_text(encoding="utf-8")
        e = edits_of(st, text, zero, u.rel.split(":", 1)[1])
        # a studio frame stamp (`frame.pos`, frames.py) is the origin's shift written as a vector: moved with the
        # positions it stamps, but never a place in the world
        out = [(s, old, k) for s, _, old, _, k, p in e.items if k in ("x", "y") and not is_frame_stamp(p)
               and not lim[k][0] <= float(old) <= lim[k][1]]
        for s, old, k in sorted(out)[:3]:
            bad.append(f"{u.rel}: {old} at {s} is a {k} outside the world")
    return bad


def compare(before: dict, after: dict, shift: Shift) -> list[str]:
    """Every way `after` is not `before` moved by `shift`: [] when the move changed exactly what it should."""
    bad = []

    def rn(rel):
        d, name = os.path.split(rel)
        return os.path.join(d, row_name(name, shift.dy)) if re.match(r"cy[+-]\d{3}\.", name) else rel
    moved = {rn(k): v for k, v in before.items()}
    if set(moved) != set(after):
        bad.append(f"files: {sorted(set(moved) ^ set(after))[:5]}")
    for rel, b in moved.items():
        a = after.get(rel)
        if a is None:
            continue
        if "values" not in b and "values" not in a:
            if a["sha"] != b["sha"]:
                bad.append(f"{rel}: bytes changed")
            continue
        if b.get("masked") != a.get("masked"):
            bad.append(f"{rel}: something other than a position or a cell number changed")
        bv, av = b.get("values", []), a.get("values", [])
        if len(bv) != len(av):
            bad.append(f"{rel}: {len(bv)} values before, {len(av)} after")
            continue
        for (p0, k0, v0), (p1, k1, v1) in zip(bv, av):
            if (p0, k0) != (p1, k1):
                bad.append(f"{rel}: {p0} {k0} became {p1} {k1}")
            elif k0 == "name":
                if row_name(v0, shift.dy) != v1:
                    bad.append(f"{rel}: {p0} {v0} -> {v1}")
            elif k0.startswith("key:"):
                kinds = ("cx", "cy") if k0 == "key:c" else ("mx", "my")
                a0, b0 = map(int, v0.split(","))
                if f"{a0 + shift.by(kinds[0])},{b0 + shift.by(kinds[1])}" != v1:
                    bad.append(f"{rel}: {p0} {v0} -> {v1}")
            elif Decimal(v1) - Decimal(v0) != shift.by(k0):
                bad.append(f"{rel}: {p0} {k0} {v0} -> {v1}, not +{shift.by(k0)}")
    return bad


_SHARD_DIGEST = re.compile(r'("(?:shard_sha256|sha256)":\s*)"[0-9a-f]{16,64}"')


def check_unit(u: Unit, before: bytes, after: bytes, shift: Shift) -> str | None:
    """Why `after` is not `before` moved, or None. A text store: the same text with its moved values blanked,
    every moved value the old one plus the offset, and the move back gives `before` byte for byte. An encoded
    navmesh: the move made again from `before` gives `after` byte for byte, and decoded, nothing but the cells,
    vertices, bounds and locations differs. A renamed row: its bytes."""
    st = u.store
    if st.raw is not None:
        if st.raw(before, shift) != after:
            return "not the move of what it was"
        return _nav_diff(u, before, after, shift)
    if st.mover is None:
        return None if before == after else "bytes changed"
    tb, ta = before.decode("utf-8"), after.decode("utf-8")
    if u.path.name in ("manifest.json", "build.json"):   # a digest of the stage's own shards, made again over them
        tb, ta = (_SHARD_DIGEST.sub(r'\1"-"', t) for t in (tb, ta))
    rel = u.rel.split(":", 1)[1]
    eb, ea = edits_of(st, tb, Shift(0, 0), rel), edits_of(st, ta, Shift(0, 0), rel)
    if _masked(tb, eb) != _masked(ta, ea):
        return "something other than a position or a cell number changed"
    if len(eb.items) != len(ea.items):
        return f"{len(eb.items)} values before, {len(ea.items)} after"
    for (_, _, v0, _, k0, p0), (_, _, v1, r1, k1, p1) in zip(sorted(eb.items), sorted(ea.items)):
        if k0 != k1:
            return f"{p0} {k0} became {k1}"
        if k0 == "lod":                     # the LOD grid as its rule makes it from the moved bounds
            ok = v1 == r1
        elif k0 == "name":
            ok = row_name(v0, shift.dy) == v1
        elif k0.startswith("key:"):
            kinds = ("cx", "cy") if k0 == "key:c" else ("mx", "my")
            a0, b0 = map(int, v0.split(","))
            ok = f"{a0 + shift.by(kinds[0])},{b0 + shift.by(kinds[1])}" == v1
        else:
            ok = Decimal(v1) - Decimal(v0) == shift.by(k0)
        if not ok:
            return f"{p0}: {v0} -> {v1} is not the offset"
    back = edits_of(st, ta, shift.inverse(), rel).apply(ta)
    return None if back == tb else "the move back is not what it was"


def _nav_diff(u: Unit, before: bytes, after: bytes, shift: Shift) -> str | None:
    """Decoded, an encoded navmesh differs from what it was only in its cells, vertices, bounds and locations,
    each the float32 nearest the moved value."""
    import base64
    import gzip
    import numpy as np
    from tools.navmesh import esm as E, nvnm
    if u.store.raw is t_navi:
        return None if json.loads(before).keys() == json.loads(after).keys() else "the NAVI's fields changed"
    for la, lb in zip(gzip.decompress(before).decode().splitlines(), gzip.decompress(after).decode().splitlines()):
        a, b = json.loads(la), json.loads(lb)
        if (b["x"] - a["x"], b["y"] - a["y"]) != (shift.dx, shift.dy) or a["formKey"] != b["formKey"]:
            return f"{a['formKey']}: its cell or form id"
        sa = dict(E.subrecords(base64.b64decode(a["navm"])[24:]))
        sb = dict(E.subrecords(base64.b64decode(b["navm"])[24:]))
        na, nb = nvnm.decode(sa[b"NVNM"]), nvnm.decode(sb[b"NVNM"])
        if (nb.grid_xy[0] - na.grid_xy[0], nb.grid_xy[1] - na.grid_xy[1]) != (shift.dx, shift.dy):
            return f"{a['formKey']}: its NVNM cell"
        d = nb.verts.astype(np.float64) - na.verts.astype(np.float64)
        if not (np.abs(d[:, 0] - shift.by("x")) <= 0.07).all() or not (np.abs(d[:, 1] - shift.by("y")) <= 0.07).all() \
                or not (d[:, 2] == 0).all():
            return f"{a['formKey']}: a vertex moved by other than the offset"
        for f in ("tris", "links", "doors", "cover"):
            if not np.array_equal(np.asarray(getattr(na, f)), np.asarray(getattr(nb, f))):
                return f"{a['formKey']}: its {f} changed"
        if [np.asarray(c).tobytes() for c in na.grid] != [np.asarray(c).tobytes() for c in nb.grid]:
            return f"{a['formKey']}: its lookup grid's cells changed"
        if set(sa) != set(sb) or any(sa[k] != sb[k] for k in sa if k != b"NVNM"):
            return f"{a['formKey']}: a subrecord other than NVNM changed"
    return None


def tree_digest(rt: dict) -> dict:
    """{root:relpath: sha256} of every file the stores cover (for the round trip)."""
    zero = Shift(0, 0)
    return {u.rel: hashlib.sha256(u.path.read_bytes()).hexdigest() for u in units(rt, zero)}


# ---- the extent ---------------------------------------------------------------------------------------------------

def extent(out: Path, db: Path, shift: Shift) -> dict:
    """What lies within LIMIT cells of the moved origin on both axes: land cells (a cell with a height sample above
    the water), the places of the database, the regions."""
    import numpy as np
    b = json.loads((out / "terrain/build.json").read_text())
    h = np.load(out / "terrain/heightmap.npy", mmap_mode="r")
    ny, nx = (h.shape[0] - 1) // 32, (h.shape[1] - 1) // 32
    dry = np.asarray(h[:ny * 32, :nx * 32]).reshape(ny, 32, nx, 32).max(axis=(1, 3)) > b["water_level_units"]
    cx0, cy0 = int(b["origin_world_x"]) // CELL, int(b["origin_world_y"]) // CELL - 1
    ys, xs = np.nonzero(dry)
    X, Y = xs + cx0 + shift.dx, cy0 - ys + shift.dy
    inside = (X >= -LIMIT) & (X < LIMIT) & (Y >= -LIMIT) & (Y < LIMIT)
    places = [json.loads(ln) for ln in (db / "place.jsonl").read_text().splitlines() if ln.strip()]
    out_p = []
    for p in places:
        x, y = int(p["world_x"] // CELL) + shift.dx, int(p["world_y"] // CELL) + shift.dy
        if not (-LIMIT <= x < LIMIT and -LIMIT <= y < LIMIT):
            out_p.append({"id": p["id"], "name": p["name"], "kind": p["place_kind_id"], "region": p["region_id"],
                          "cell": [x, y]})
    return {"shift": [shift.dx, shift.dy], "land_cells": int(dry.sum()), "land_inside": int(inside.sum()),
            "land_inside_share": round(float(inside.mean()), 3), "places": len(places), "places_outside": out_p}


# ---- commands -----------------------------------------------------------------------------------------------------

def _is_main(rt: dict) -> bool:
    # a git checkout's own build, sources and places (a plain copy, a rehearsal's scratch tree, is not one)
    main = {REPO / "out/newworld", REPO, REPO / "out/places/autosave", REPO / "newworld/story/data/db"} \
        if (REPO / ".git").exists() else set()
    import subprocess
    git = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         capture_output=True, text=True)
    if git.returncode == 0 and git.stdout.strip():
        common = Path(git.stdout.strip()).parent
        main |= {common / "out/newworld", common, common / "out/places/autosave", common / "newworld/story/data/db"}
    return any(v is not None and v.resolve() in {m.resolve() for m in main if m.exists()} for v in rt.values())


def _written(rt: dict, made: bool = True) -> list[Path]:
    """Every file a move may write: each store's file and each manifest whose shard digest it makes again."""
    out = [u.path for u in units(rt, Shift(0, 0), made)]
    if made and rt.get("out") is not None:
        out += [p for p in digests_fixed_paths(rt) if p.exists()]
    return out


def shared(rt: dict, made: bool = True) -> list[Path]:
    """The files a move may write that another name shares (a hard link: a lane's or a rehearsal's copy of a
    build). The move writes by replacing and never into a file, but a store it changes must be one file alone:
    it refuses while any is shared, naming them."""
    return [p for p in _written(rt, made) if p.stat().st_nlink > 1]


def _copy(rt: dict, scratch: Path, made: bool = True) -> dict:
    """A copy of every file a move may write, under `scratch`: real copies, never links (a rehearsal works on
    copies of anything a tool can write)."""
    copy = {k: (scratch / k if base is not None else None) for k, base in rt.items()}
    for p in _written(rt, made):
        # the nearest root: the database lies inside the repo and is a root of its own
        root = max((k for k, base in rt.items() if base is not None and p.is_relative_to(base)),
                   key=lambda k: len(rt[k].parts))
        q = copy[root] / p.relative_to(rt[root])
        q.parent.mkdir(parents=True, exist_ok=True)
        if not q.exists():
            shutil.copy2(p, q)
    return copy


def refuse_shared(rt: dict, made: bool = True) -> bool:
    got = shared(rt, made)
    for p in got[:10]:
        print(f"origin: {p} is shared with another name (a hard link); copy it, never link it", file=sys.stderr)
    if got:
        print(f"origin: {len(got)} files the move would write are shared; nothing moved", file=sys.stderr)
    return bool(got)


def verify_move(rt_before: dict, rt_after: dict, shift: Shift, made: bool = True) -> tuple[list[str], dict]:
    """Every store of `rt_after` against the same store in `rt_before` moved by `shift` (check_unit), file by file:
    (faults, counts)."""
    bad, n = [], {"files": 0, "values": 0, "renamed": 0}
    for u in units(rt_before, shift, made):
        after = rt_after[u.store.root] / u.new_path.relative_to(rt_before[u.store.root])
        if not after.exists():
            bad.append(f"{u.rel}: missing after the move")
            continue
        b, a = u.path.read_bytes(), after.read_bytes()
        why = check_unit(u, b, a, shift)
        n["files"] += 1
        n["renamed"] += u.new_path != u.path
        if why:
            bad.append(f"{u.rel}: {why}")
    return bad, n


def prove(rt: dict, shift: Shift, scratch: Path, made: bool = True) -> int:
    """In a scratch copy of every store: the field rules against the data; the stages' digests made as the stages
    make them; the move; every file against the old one moved (check_unit); the move back, byte for byte."""
    import time
    if scratch.exists():
        shutil.rmtree(scratch)
    t0 = time.time()
    if refuse_shared(rt, made):
        return 2
    copy = _copy(rt, scratch, made)
    box = box_check(copy, made)
    print("field rules against the data: every world y is moved, nothing else" if not box else
          f"field rules against the data: {len(box)} faults")
    for b in box[:20]:
        print("  FAULT", b)
    fixed = digests_fixed(copy["out"]) if made and copy.get("out") is not None and copy["out"].exists() else []
    print("the stages' shard digests, made again unmoved, are the stages' own" if not fixed else
          f"FAULT the stages' shard digests are not made as the stages make them: {[str(p) for p in fixed][:3]}")
    digests = tree_digest(copy)
    n = apply(copy, shift, made)
    t1 = time.time()
    bad, c = verify_move(rt, copy, shift, made)
    print(f"moved by ({shift.dx}, {shift.dy}) cells: {n['files']} files rewritten, {n['numbers']} numbers and keys, "
          f"{n['renamed']} row shards renamed, {n.get('digests', 0)} digests made again ({t1 - t0:.0f} s); "
          f"{c['files']} files checked against the old moved")
    for b in bad[:20]:
        print("  FAULT", b)
    print("every difference is the offset, and nothing else differs" if not bad else f"{len(bad)} faults")
    apply(copy, shift.inverse(), made)
    back = tree_digest(copy)
    trip = [k for k in digests if digests[k] != back.get(k)] + sorted(set(back) - set(digests))
    f32 = [k for k in trip if "navmesh/navm/" in k or k.endswith("navmesh/navi.json") or k.endswith("navmesh/build.json")]
    trip = [k for k in trip if k not in f32]
    print("round trip: byte-identical" + (f" (but {len(f32)} encoded navmesh files, whose float32 vertices come back "
                                          "within one float32 step)" if f32 else "") if not trip else
          f"round trip: {len(trip)} files differ: {trip[:5]}")
    print(f"time: {time.time() - t0:.0f} s")
    shutil.rmtree(scratch)
    return 1 if bad or trip or box or fixed else 0


# the stages whose outputs the move relabels, re-recorded once proven; every other stage the rebuild runs again
# The navmesh alone is made again: a place's build makes the world's navmesh again round the place and joins its own
# to it edge for edge, and its vertices made at the moved numbers are the float32 nearest those, which a relabel of
# the old float32 vertices is not always; made again, the world's navmesh is the same triangles and links moved (the
# world file's comparer proves it), and no stage but the world file and the read-back reads it.
RESTAMP = ("db", "db-water", "needs", "landings", "relief", "place", "edits", "ground-patch", "mist", "atmosphere",
           "height-fog", "map", "ecology", "dressing", "smithing")
RESTAMP_SMALL = ("cut", "land", "landcover", "cells", "paint", "place", "edits", "ground-patch", "mist", "map",
                 "ecology", "dressing", "smithing")


def move(rt: dict, shift: Shift, tree, names: tuple, scratch: Path, pin: bool) -> int:
    """The move of a built world, in one run: every stage named current first; the field rules against the data;
    the stores moved (a hard-linked copy of them as they were kept in `scratch` for the proof); every moved file
    proven against the old one moved; the base pinned again (`pin`, worldfile.pin_moved); each named stage
    re-recorded on that proof (worldfile.restamp_moved), each built layer recorded at its new numbers."""
    import time
    from tools.newworld import built, worldfile as R
    t0 = time.time()
    before = {}
    for name in names:
        s = tree.by_name[name]
        why = built.fault(name, rt["out"], tree.repo) if s.built and pin else None
        state, why = (("not as built", why) if why else ("current", "")) if s.built and pin else tree.own_state(s)
        before[name] = {"state": state, "stamp": tree.stamp(s), "inputs": tree.inputs(s),
                        "outputs": {w: tree.digest(w) for w in s.writes if tree.path_of(w) is not None}}
        if state != "current":
            print(f"origin: {name} is {state} ({why}): put that right first (tools/newworld/edit.sh state), then move", file=sys.stderr)
            return 2
    if refuse_shared(rt):
        return 2
    box = box_check(rt)
    if box:
        for b in box[:20]:
            print("  FAULT", b, file=sys.stderr)
        print(f"origin: the field rules miss {len(box)} positions; nothing moved", file=sys.stderr)
        return 2
    if scratch.exists():
        shutil.rmtree(scratch)
    was = _copy(rt, scratch)
    n = apply(rt, shift)
    t1 = time.time()
    bad, c = verify_move(was, rt, shift)
    print(f"moved by ({shift.dx}, {shift.dy}) cells: {n['files']} files rewritten, {n['numbers']} numbers and keys, "
          f"{n['renamed']} row shards renamed, {n.get('digests', 0)} digests made again in {t1 - t0:.0f} s; "
          f"{c['files']} files proven against the old moved in {time.time() - t1:.0f} s")
    if bad:
        for b in bad[:20]:
            print("  FAULT", b, file=sys.stderr)
        print(f"origin: {len(bad)} files are not the old moved; the stores as they were are in {scratch}: move "
              f"back with `apply {-shift.dx} {-shift.dy}`", file=sys.stderr)
        return 1
    proven = set()
    for u in units(was, shift):
        q = rt[u.store.root] / u.new_path.relative_to(was[u.store.root])
        proven |= {str(q), str(q.parent)}
    for p in digests_fixed_paths(rt):
        proven.add(str(p))
    stored = {str(rt[u.store.root] / u.new_path.relative_to(was[u.store.root])) for u in units(was, shift)}
    for p in digests_fixed_paths(rt):          # a manifest whose shard digest was made again: nothing else changed
        q = was["out"] / p.relative_to(rt["out"])
        if p.exists() and q.exists() and str(p) not in stored:
            a, b = json.loads(q.read_text()), json.loads(p.read_text())
            for d in (a, b):
                for k in ("shard_sha256", "sha256"):
                    d.pop(k, None)
                if isinstance(d.get("placed"), dict):
                    d["placed"].pop("shard_sha256", None)
            if a != b:
                print(f"origin: {p} changed beyond its shard digest", file=sys.stderr)
                return 1
    if pin:
        print(f"base pinned again: {R.pin_moved(tree, shift.dx, shift.dy)}")
    laid = [n for n in built.LAYERS if n != "navmesh" and n in tree.by_name and tree.by_name[n].built] if pin else []
    done = R.restamp_moved(tree, shift.dx, shift.dy, before, proven, tuple(n for n in names if n not in laid))
    for n in laid:             # each built layer recorded at its new numbers, on the proof above that it is the old one moved
        built.write(n, rt["out"], built.units(n, rt["out"]), f"origin moved by {shift.dx},{shift.dy}")
    if laid:
        built.write_pin(tree.repo, rt["out"], laid, f"origin moved by {shift.dx},{shift.dy}")
        done = [*done, *laid]
    print(f"moved and proven, re-recorded on the proof: {', '.join(done)}")
    print("walking mesh: not moved: a `mesh` edit over every cell lays it at the new numbers and writes the world file; "
          "then every place's game files and checks")
    shutil.rmtree(scratch)
    return 0


def digests_fixed_paths(rt: dict) -> list[Path]:
    out = rt.get("out")
    return [out / "plugin" / d / "manifest.json" for d in ("placed/flora", "refs/flora", "ecology", "ecology/harvest",
                                                           "dressing")] + [out / "plugin/navmesh/build.json"] if out else []


_ROW = re.compile(r"cy([+-]\d{3})")


def _row_moved(rel: str, dy: int) -> str:
    return _ROW.sub(lambda m: f"cy{int(m.group(1)) + dy:+04d}", rel)


def _load(p: Path):
    import gzip
    raw = gzip.decompress(p.read_bytes()) if p.name.endswith(".gz") else p.read_bytes()
    text = raw.decode("utf-8")
    if ".jsonl" not in p.name:
        try:
            return json.loads(text)
        except ValueError:          # a .json file of rows
            pass
    return [json.loads(ln) for ln in text.splitlines() if ln.strip()]


NAV_REPORTS = ("plugin/navmesh/build.json", "plugin/navmesh/check.json")


def _encoded_moved(u: str, v: str, shift: Shift, path: str) -> bool:
    """An encoded NAVM or NAVI `v` is `u` moved: the relabel exactly, or the navmesh made again at the moved
    numbers (the same triangles and links, each vertex within a float32 step)."""
    import base64
    import struct
    from tools.navmesh import esm as E
    if (navm_moved if path.endswith(".navm") else navi_moved)(u, shift) == v:
        return True
    a, b = base64.b64decode(u)[24:], base64.b64decode(v)[24:]
    if path.endswith(".navi"):
        head = struct.pack("<4sIIIIHH", b"NAVI", len(a), 0, 0, 0, 0, 0)
        want = base64.b64decode(navi_moved(base64.b64encode(head + a).decode(), shift))[24:]
        return _navi_close(want, b, 1.0)
    pa, pb = dict(E.subrecords(a)).get(b"NVNM"), dict(E.subrecords(b)).get(b"NVNM")
    return pa is not None and pb is not None and _nvnm_moved_ok(pa, pb, shift, 0.07) is None


def compare_builds(a: Path, b: Path, shift: Shift, skip=("rebuild/", "verify/", "cut.json", "holds.json")) -> dict:
    """Two builds of one world, `b` made from `a`'s stores moved by `shift`: every file of `a` is in `b` under its
    moved name, every binary file is byte-identical, and in every JSON file every number is the same or differs by
    exactly the offset (a world x or y, a cell, a map cell), every "x,y" key is the same or moved, and nothing else
    differs. Returns {"files", "same", "faults": [...], "moved": {path pattern: count}}."""
    offsets = {shift.by(k): k for k in ("x", "y", "cx", "cy", "mx", "my", "px", "py")}
    res = {"files": 0, "same_bytes": 0, "faults": [], "moved": {}, "numbers": 0, "stamps": 0, "remade": []}

    def note(path, kind):
        pat = re.sub(r"\[\d+\]", "[]", path)
        res["moved"][f"{pat} +{kind}"] = res["moved"].get(f"{pat} +{kind}", 0) + 1

    def key_moved(k: str) -> list[str]:
        m = re.fullmatch(r"(-?\d+),(-?\d+)", k)
        if not m:
            return [k]
        x, y = int(m.group(1)), int(m.group(2))
        return [k, f"{x + shift.dx},{y + shift.dy}", f"{x + shift.dx // 2},{y + shift.dy // 2}"]

    def walk(u, v, path, rel):
        if len(res["faults"]) > 100000:
            return
        if isinstance(u, dict) and isinstance(v, dict):
            left = dict(v)
            # a dict keyed by cells moves all its keys one way: the way that finds the most of them
            way = max(range(3), key=lambda i: sum(key_moved(k)[min(i, len(key_moved(k)) - 1)] in v for k in u))
            for k, x in u.items():
                c = key_moved(k)
                hit = c[min(way, len(c) - 1)]
                hit = hit if hit in left else None
                if hit is None:
                    res["faults"].append(f"{rel}: {path}.{k} has no counterpart")
                    continue
                if hit != k:
                    note(path + ".<key>", "cell")
                walk(x, left.pop(hit), f"{path}.{k}", rel)
            if left:
                res["faults"].append(f"{rel}: {path} gained {sorted(left)[:3]}")
        elif isinstance(u, list) and isinstance(v, list):
            if len(u) != len(v):
                res["faults"].append(f"{rel}: {path} has {len(u)} items, then {len(v)}")
                return
            for i, (x, y) in enumerate(zip(u, v)):
                walk(x, y, f"{path}[{i}]", rel)
        elif isinstance(u, (int, float)) and isinstance(v, (int, float)) and not isinstance(u, bool):
            res["numbers"] += 1
            if u == v:
                return
            d = v - u
            k = next((kind for off, kind in offsets.items() if off and abs(d - off) <= 1e-6 * max(1.0, abs(off))), None)
            if k is None and rel in NAV_REPORTS:    # the navmesh made again: its check's own figures
                res["remade"].append(f"{rel}: {path} {u} -> {v}")
            elif k is None:
                res["faults"].append(f"{rel}: {path} {u} -> {v} (by {d})")
            else:
                note(path, k)
        elif isinstance(u, str) and isinstance(v, str) and _row_moved(u, shift.dy) == v:
            note(path, "row name")
        elif isinstance(u, str) and path.endswith((".navm", ".navi")) and _encoded_moved(u, v, shift, path):
            note(path, "encoded record")
        elif u != v:
            res["faults"].append(f"{rel}: {path} {str(u)[:60]!r} -> {str(v)[:60]!r}")

    def stamp(path: str) -> bool:     # a stage's key, a time: they name the code and the clock, not the content
        last = path.rsplit(".", 1)[-1]
        # ...and what a stage derives of its own output: its shards' digest, its file's size, the LOD grid (its
        # rule over the moved bounds, proven by the move)
        return (last == "key" or last.endswith("_key") or last == "seconds" or ".times." in path
                or last in ("shard_sha256", "sha256", "bytes") or (last == "lod" and path.count(".") == 1))
    _walk = walk

    def walk(u, v, path, rel):        # noqa: F811 (the same walk, stamps passed over)
        if stamp(path):
            res["stamps"] += 1
            return
        if isinstance(u, dict) and isinstance(v, dict):
            for k in list(u):
                if stamp(f"{path}.{k}"):
                    res["stamps"] += 1
            u = {k: x for k, x in u.items() if not stamp(f"{path}.{k}")}
            v = {k: x for k, x in v.items() if not stamp(f"{path}.{k}")}
        _walk(u, v, path, rel)

    for p in sorted(a.rglob("*")):
        rel = str(p.relative_to(a))
        if not p.is_file() or any(rel.startswith(s) for s in skip) or p.name == "key.txt" or p.suffix == ".key" \
                or p.suffix == ".txt" or any(rel.startswith(w) for w in NAV_WORK):   # reports; the navmesh's working files
            continue
        q = b / _row_moved(rel, shift.dy)
        res["files"] += 1
        if not q.is_file():
            res["faults"].append(f"{rel}: missing as {q.relative_to(b)}")
            continue
        if p.read_bytes() == q.read_bytes():
            res["same_bytes"] += 1
            continue
        if re.search(r"\.json(l)?(\.gz)?$", p.name):
            walk(_load(p), _load(q), "", rel)
        else:
            res["faults"].append(f"{rel}: binary, bytes differ")
    return res


def _navi_close(a: bytes, b: bytes, tol: float) -> bool:
    """Two NAVI records the same but for each NVMI's approximate location, within `tol` (a navmesh made again at the
    moved numbers: its vertices, and so their mean, each the float32 nearest the moved value)."""
    import struct
    from tools.navmesh import esm as E
    sa, sb = list(E.subrecords(a)), list(E.subrecords(b))
    if [s for s, _ in sa] != [s for s, _ in sb]:
        return False
    for (sig, p), (_, q) in zip(sa, sb):
        if sig != b"NVMI":
            if p != q:
                return False
            continue
        if len(p) != len(q) or p[:8] != q[:8] or p[20:] != q[20:]:
            return False
        if any(abs(u - v) > tol for u, v in zip(struct.unpack_from("<3f", p, 8), struct.unpack_from("<3f", q, 8))):
            return False
    return True


def _nvnm_moved_ok(p0: bytes, p1: bytes, shift: Shift, tol: float) -> str | None:
    """Why NVNM `p1` is not `p0` moved: its cell by (dx, dy), its vertices and its grid's bounds in x and y by the
    offset (within a float32 step), everything else identical."""
    import numpy as np
    from tools.navmesh import nvnm
    a, b = nvnm.decode(p0), nvnm.decode(p1)
    if (b.grid_xy[0] - a.grid_xy[0], b.grid_xy[1] - a.grid_xy[1]) != (shift.dx, shift.dy):
        return "its cell"
    for va, vb in ((a.verts, b.verts), (np.asarray(a.bounds).reshape(2, 3), np.asarray(b.bounds).reshape(2, 3))):
        if va.shape != vb.shape:
            return f"{len(va)} vertices, then {len(vb)}"
        d = np.asarray(vb, np.float64) - np.asarray(va, np.float64)
        if not (np.abs(d[:, 0] - shift.by("x")) <= tol).all() \
                or not (np.abs(d[:, 1] - shift.by("y")) <= tol).all() or not (np.abs(d[:, 2]) <= tol).all():
            return "a vertex or its grid's bounds moved by other than the offset"
    for f in ("tris", "links", "doors", "cover"):
        if not np.array_equal(np.asarray(getattr(a, f)), np.asarray(getattr(b, f))):
            return f"its {f}"
    if (a.world, a.divisor, a.version, a.crc) != (b.world, b.divisor, b.version, b.crc) or \
            not np.array_equal(a.cell_size, b.cell_size) or len(a.grid) != len(b.grid):
        return "its header or its lookup grid's size"
    # the lookup grid files each triangle under the buckets it reaches: a vertex a float32 step over a bucket's line
    # files its triangle one bucket on; every triangle must still be filed, and only beside where it was
    ga, gb = [set(np.asarray(c).tolist()) for c in a.grid], [set(np.asarray(c).tolist()) for c in b.grid]
    if set().union(*ga) != set().union(*gb):
        return "its lookup grid lost a triangle"
    d = int(round(len(ga) ** 0.5))
    for i, (x, y) in enumerate(zip(ga, gb)):
        for t in x ^ y:
            near = {j for j in range(len(gb)) if abs(j // d - i // d) <= 1 and abs(j % d - i % d) <= 1}
            if not any(t in (gb[j] if t in x else ga[j]) for j in near):
                return "its lookup grid filed a triangle away from where it was"
    return None


def compare_esm(a: Path, b: Path, shift: Shift, tol: float = 0.07) -> dict:
    """Two world files, `b` built from `a`'s world moved by `shift`: the same records by type and form id, each
    with the same subrecords in the same order, every subrecord byte-identical or differing only in 4-byte words
    that are a float32 moved by a world offset (within `tol`, a float32 step at the province's size), an int32 moved
    by a cell offset, or a pair of int16 cell numbers moved by (dx, dy) (a cell's grid, a navmesh's cell, the map's
    corners). The groups' block and sub-block labels follow the cells by the engine's rule and are not compared."""
    import struct
    from tools.navmesh import esm as E
    ux, uy = shift.by("x"), shift.by("y")
    ints = {shift.dx, shift.dy, shift.dx // 2, shift.dy // 2}
    res = {"records": 0, "same": 0, "moved": {}, "faults": []}

    def word_ok(w0: bytes, w1: bytes) -> str | None:
        f0, f1 = struct.unpack("<f", w0)[0], struct.unpack("<f", w1)[0]
        for off, k in ((ux, "x"), (uy, "y")):
            if off and abs(f1 - f0 - off) <= tol and abs(f0) < 1e7:
                return "f" + k
        i0, i1 = struct.unpack("<i", w0)[0], struct.unpack("<i", w1)[0]
        if i1 - i0 in ints and i1 != i0:
            return "i32"
        h0, h1 = struct.unpack("<hh", w0), struct.unpack("<hh", w1)
        if {h1[0] - h0[0], h1[1] - h0[1]} <= ints | {0}:
            return "i16"
        return None

    def load(p):
        return {(r.sig, r.fid): r for r in E.records(p, None)}
    ra, rb = load(a), load(b)
    if set(ra) != set(rb):
        res["faults"].append(f"records: {len(set(ra) - set(rb))} only before, {len(set(rb) - set(ra))} only after")
    for key in sorted(set(ra) & set(rb)):
        res["records"] += 1
        x, y = ra[key], rb[key]
        if x.data == y.data:
            res["same"] += 1
            continue
        if key[0] == b"NAVI":               # its entries' pathing cells lie off the 4-byte words: decoded
            import base64
            head = struct.pack("<4sIIIIHH", b"NAVI", len(x.data), 0, x.fid, x.vcs1, x.version, x.vcs2)
            want = base64.b64decode(navi_moved(base64.b64encode(head + x.data).decode(), shift))[24:]
            if want == y.data or _navi_close(want, y.data, 1.0):   # an approximate location: the mean of float32 vertices
                res["moved"]["NAVI.NVMI"] = res["moved"].get("NAVI.NVMI", 0) + 1
            else:
                res["faults"].append(f"NAVI {key[1]:08X}: not the old NAVI moved")
            continue
        sa, sb = list(E.subrecords(x.data)), list(E.subrecords(y.data))
        if [s for s, _ in sa] != [s for s, _ in sb]:
            res["faults"].append(f"{key[0].decode()} {key[1]:08X}: subrecords differ")
            continue
        for (sig, p0), (_, p1) in zip(sa, sb):
            if p0 == p1:
                continue
            name = f"{key[0].decode()}.{sig.decode()}"
            if key[0] == b"TES4" and sig == b"HEDR" and p0[:4] + p0[8:] == p1[:4] + p1[8:]:
                res["moved"]["TES4.HEDR count (records and groups: the blocks follow the cells)"] = 1
                continue
            if sig == b"NVNM":                 # its triangles put the floats after them off the 4-byte words
                why = _nvnm_moved_ok(p0, p1, shift, tol)
                if why:
                    res["faults"].append(f"{name} {key[1]:08X}: {why}")
                else:
                    res["moved"][name] = res["moved"].get(name, 0) + 1
                continue
            if len(p0) != len(p1):
                res["faults"].append(f"{name} {key[1]:08X}: size {len(p0)} -> {len(p1)}")
                continue
            n = len(p0) // 4 * 4
            bad = [i for i in range(0, n, 4) if p0[i:i + 4] != p1[i:i + 4] and word_ok(p0[i:i + 4], p1[i:i + 4]) is None]
            if bad or p0[n:] != p1[n:]:
                i = bad[0] if bad else n
                res["faults"].append(f"{name} {key[1]:08X}: word at {i} {p0[i:i + 4].hex()} -> {p1[i:i + 4].hex()}")
            else:
                res["moved"][name] = res["moved"].get(name, 0) + 1
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.newworld.origin", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    cb = sub.add_parser("compare", help="two builds, the second made from the first's stores moved by DX DY")
    cb.add_argument("before")
    cb.add_argument("after")
    cb.add_argument("dx", type=int)
    cb.add_argument("dy", type=int)
    for c in ("dump", "apply", "prove", "extent", "stores", "move"):
        s = sub.add_parser(c)
        if c in ("apply", "prove", "extent", "move"):
            s.add_argument("dx", type=int)
            s.add_argument("dy", type=int)
        if c != "stores":
            s.add_argument("--out", default=str(REPO / "out/newworld"), help="a build's out/newworld")
            s.add_argument("--repo", default=str(REPO), help="the tree holding newworld/sources and newworld/places")
            s.add_argument("--autosave", default=None, help="the studio's out/places/autosave")
            s.add_argument("--db", default=None, help="the world database's folder (default: the tree's)")
        if c in ("apply", "move"):
            s.add_argument("--the-owner-said-go", action="store_true")
        if c in ("prove", "move"):
            s.add_argument("--scratch", required=True)
        if c == "move":
            s.add_argument("--small", action="store_true", help="the small test world (out/newworld-small) and its stages")
    a = ap.parse_args(argv)
    if a.cmd == "stores":
        for st in STORES:
            print(f"{st.name:18s} {st.root}:{st.glob:48s} {st.how}")
        return 0
    if a.cmd == "compare":
        sh = Shift(a.dx, a.dy)
        r = compare_builds(Path(a.before), Path(a.after), sh, skip=("rebuild/", "verify/", "cut.json", "holds.json",
                                                                    "plugin/ArgoniaNewWorld.esm"))
        print(f"files {r['files']}: {r['same_bytes']} byte-identical; {r['numbers']} numbers compared; {r['stamps']} stage keys and times passed over")
        for x in r["remade"][:20]:
            print("  navmesh made again:", x)
        for k, n in sorted(r["moved"].items()):
            print(f"  moved {n:8d}  {k}")
        faults = list(r["faults"])
        esm = Path(a.before) / "plugin/ArgoniaNewWorld.esm"
        if esm.exists():
            e = compare_esm(esm, Path(a.after) / "plugin/ArgoniaNewWorld.esm", sh)
            print(f"world file: {e['records']} records, {e['same']} byte-identical")
            for k, n in sorted(e["moved"].items()):
                print(f"  moved {n:8d}  {k}")
            faults += e["faults"]
        for f in faults[:40]:
            print("  FAULT", f)
        print(f"{len(faults)} faults" if faults else "every difference is the offset, and nothing else differs")
        return 1 if faults else 0
    rt = roots(a)
    if a.cmd == "dump":
        json.dump(dump(rt), sys.stdout, indent=0)
        return 0
    shift = Shift(a.dx, a.dy)
    if a.cmd == "extent":
        print(json.dumps(extent(rt["out"], Path(a.repo) / "newworld/story/data/db", shift), indent=1))
        return 0
    if a.cmd == "prove":
        return prove(rt, shift, Path(a.scratch))
    if _is_main(rt) and not a.the_owner_said_go:
        print("origin: this is the main tree's build, sources or places; the move is the owner's call "
              "(add --the-owner-said-go only on his word)", file=sys.stderr)
        return 2
    if a.cmd == "move":
        from tools.newworld import worldfile as R
        if a.small:
            from tools.newworld import small
            tree = small.tree()
            return move(rt, shift, tree, RESTAMP_SMALL, Path(a.scratch), pin=False)
        return move(rt, shift, R.Tree(), RESTAMP, Path(a.scratch), pin=True)
    if False:
        print("origin: this is the main tree's build, sources or places; the move is the owner's call "
              "(add --the-owner-said-go only on his word)", file=sys.stderr)
        return 2
    if refuse_shared(rt):
        return 2
    print(json.dumps(apply(rt, shift)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
