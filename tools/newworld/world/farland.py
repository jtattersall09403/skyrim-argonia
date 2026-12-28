"""The far landscape once made: its record, an edit of it, and the check that nothing else of it moved.

The far landscape (distant land, far trees and buildings, far grass, the world map) is made once. From then on it is
used as it was made, whatever tool, version, setting, world file or place has changed since, and it is changed only by
an edit, which makes again the files over the edited cells and no other (the skill `world-lod`).

    python -m tools.newworld.world.farland begin  --home H --esm E [--places P] --lods A.lod,...
        the id every step of the one make is marked with (H/begun.json): a stopped make is carried on under it. Refuses
        when the world file or the places are not the ones it was begun over, and when the landscape is already made
    ... accept --home H --hashes F --export D --esm E [--places P] --lods ...
        the made landscape recorded: every file's digest (F: the machine's listing of the laid folder), what stood in
        every cell, and the tools' own export files (D), which an edit is made from. Refuses over a record
    ... moved --home H --esm E [--places P]
        the cells whose own ground, paint or far things are not as they were made, with no edit made for them
    ... order --home H --esm E [--places P] --why W --out D (--moved | --cells World:x,y ... --kind ground|paint|things|road |
        --model <a mesh edited in place> | --redo <a base whose billboard or rule is wanted anew>)
        one edit written to D: edit.json (its exact files) and the tools' inputs for them
    ... merge --home H --order D --export N
        the lines of a thing new to the far landscape, taken from the export N of its one TexGen and DynDOLOD run
    ... take --home H --order D --hashes F --esm E [--places P]
        the edit's files read back: refuses, by file, one changed outside the edit or missing from it; then recorded
    ... check --home H --hashes F        every file as made, or as its edit left it; exit 1 names each that is not
    ... store --home H | fetch --home H      the record and the exports into the private bucket, or back from it
    ... restore --home H --hashes F --out D [--from DIR]      every file that is not as made, fetched into D from the
        stored files (one tar of the make, one an edit), each proven by its digest; D/added.txt lists the files that
        were never made
    ... trial-world --home H --esm E --out X      the small world with one cell's ground raised and one far thing moved,
        and a base drawn by its billboard: what `lod.sh trial` makes its two edits for
    ... whole --home H --export D --out X      LODGen's inputs for every object tile of an export, a level a run: what the
        trial holds an edit's tiles against (DynDOLOD's own run of every level at once cuts buried triangles unevenly)
    ... compare A B --home H   two laid far folders by content: every ground file byte for byte, each object tile of the
        recorded edits by its triangles (LODGen writes a tile's shapes in another order from run to run)

An edit's files. A tile of level L covers L x L cells from the world's south-west corner (its .lod). Measured on the
small world with LODGen itself (docs/design/lod.md):
  ground moved in a cell   its mesh and two textures at 4, 8, 16 and 32; the object tiles over it at 4, 8 and 16, whose
                           buried triangles are cut by the ground; those of the things that reach into it
  paint, land texture      its two textures at 4, 8, 16 and 32, and the level-4 object tile (its far grass)
  road                     its level-32 textures (what the map draws)
  a far thing moved, added,
  taken out, scaled        the object tiles at 4, 8 and 16 over its old and its new cell
A level-4 object tile holds its far grass, so the grass of all its cells is grown for the edit.
A thing with no far form changes no file here.
"""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import time
import zlib
from pathlib import Path

import numpy as np

from tools.newworld.world import maptrees
from tools.newworld.world.lodkeys import COMPRESSED, MARKER_BASES, _subs

GROUND = (4, 8, 16, 32)
OBJECTS = (4, 8, 16)
CELL = 4096.0
KINDS = ("ground", "paint", "things", "road")
STORE = "s3://argonia-private-050977237313/nw/farland"    # the record, the exports and every made file, by digest
DRY = -2147483648.0               # the water height of a cell with none, as the ground export has it
FAR_FLAG = 0x8000                 # a reference's Visible When Distant, which DynDOLOD writes into its line's flags


def _h(*parts: bytes) -> int:
    return int.from_bytes(hashlib.blake2b(b"\0".join(parts), digest_size=8).digest(), "little")


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def norm(path: str) -> str:
    return path.strip().replace("/", "\\").lower()


# ---- what stands in the cells ---------------------------------------------------------------------------------------

class Look:
    """What the far landscape is made from, cell by cell: `cells` {(world, x, y): (ground, paint, land textures)},
    `refs` {reference: (world, x, y, base, hash, place)}, `ltex` {land texture: hash}, `bases` {base: (editor id,
    hash of its models, type)}, `worlds` {name: form key}, `heights` {(world, x, y): [water height, land flags, VHGT]}."""

    def __init__(self):
        self.cells, self.refs, self.ltex, self.bases, self.worlds, self.heights = {}, {}, {}, {}, {}, {}

    def save(self, p: Path) -> None:
        doc = {"worlds": self.worlds, "ltex": self.ltex, "bases": self.bases,
               "cells": [[*k, v[0], v[1], sorted(v[2])] for k, v in self.cells.items()],
               "refs": [[k, *v[:5]] for k, v in self.refs.items()]}
        p.parent.mkdir(parents=True, exist_ok=True)
        t = p.with_name(p.name + ".part")
        with gzip.open(t, "wt", compresslevel=4) as f:
            json.dump(doc, f, separators=(",", ":"))
        t.replace(p)

    @staticmethod
    def load(p: Path) -> "Look":
        with gzip.open(p, "rt") as f:
            d = json.load(f)
        k = Look()
        k.worlds, k.ltex, k.bases = d["worlds"], d["ltex"], d["bases"]
        k.cells = {(w, x, y): (g, pt, set(tx)) for w, x, y, g, pt, tx in d["cells"]}
        k.refs = {r[0]: tuple(r[1:]) for r in d["refs"]}
        return k


def _cell_of(v: float) -> int:
    return math.floor(v / CELL)


BASES = (b"STAT", b"TREE", b"MSTT", b"ACTI", b"FLOR", b"FURN", b"CONT", b"DOOR")
SHAPE = (b"MODL", b"MODS", b"MNAM")               # what a base is drawn from: its model, its texture swaps, its far models
WANTED = {b"WRLD", b"CELL", b"LAND", b"REFR", b"LTEX", b"TXST", *BASES}


def look(plugins: list[Path]) -> Look:
    """The world file and the plugins after it, read raw in load order: a later plugin's record wins."""
    out = Look()
    names: dict[str, str] = {}                        # a world's form key -> its editor id
    waters: dict[str, float] = {}
    paints: dict[tuple, tuple] = {}
    head, form = struct.Struct("<4sIII8x"), struct.Struct("<I")
    for esm in plugins:
        data = memoryview(esm.read_bytes())
        world = cell = None
        own, masters, i, size = esm.name.lower(), [], 0, len(data)

        def key(fid: int) -> str:
            m = fid >> 24
            return f"{masters[m] if m < len(masters) else own}:{fid & 0xFFFFFF:06x}"
        while i < size:
            sig, n, flags, fid = head.unpack_from(data, i)
            if sig == b"GRUP":
                if fid == 0:                            # a top group: only those this reads are walked
                    world = cell = None
                    if bytes(data[i + 8:i + 12]) not in WANTED:
                        i += n
                        continue
                i += 24
                continue
            at, i = i + 24, i + 24 + n
            if sig == b"TES4":
                masters = [d.rstrip(b"\0").decode("latin-1").lower() for s, d in _subs(bytes(data[at:i])) if s == b"MAST"]
                continue
            if sig not in WANTED or (sig == b"REFR" and not world):
                continue
            raw = bytes(data[at:i])
            if flags & COMPRESSED:
                raw = zlib.decompress(raw[4:])
            sub = list(_subs(raw))
            one: dict[bytes, bytes] = {}
            for s, d in sub:
                one.setdefault(s, d)
            if sig == b"REFR":
                if len(one.get(b"DATA", b"")) < 24 or len(one.get(b"NAME", b"")) != 4:
                    continue
                base = form.unpack(one[b"NAME"])[0]
                if base in MARKER_BASES:
                    continue
                k = key(fid)
                if flags & 0x820:                     # deleted, or not there at the start: nothing far
                    out.refs.pop(k, None)
                    continue
                pos = struct.unpack_from("<6f", one[b"DATA"])
                scale = struct.unpack("<f", one[b"XSCL"])[0] if b"XSCL" in one else 1.0
                b, far = key(base), flags & FAR_FLAG
                out.refs[k] = (world, _cell_of(pos[0]), _cell_of(pos[1]), b,
                               _h(b.encode(), one[b"DATA"][:24], struct.pack("<fI", scale, far)), (*pos, scale, far))
            elif sig in BASES:
                out.bases[key(fid)] = [one.get(b"EDID", b"").rstrip(b"\0").decode("latin-1"),
                                       _h(*(s + d for s, d in sub if s in SHAPE), form.pack(flags & 0x8040)), sig.decode()]
            elif sig in (b"LTEX", b"TXST"):
                out.ltex[key(fid)] = [_h(raw), key(form.unpack(one[b"TNAM"])[0]) if len(one.get(b"TNAM", b"")) == 4 else ""]
            elif sig == b"WRLD":
                k = key(fid)
                if b"EDID" in one:
                    names[k] = one[b"EDID"].rstrip(b"\0").decode("latin-1")
                world, cell = names.get(k), None
                if world:
                    out.worlds[world] = k
                    if len(one.get(b"DNAM", b"")) == 8:
                        waters[world] = struct.unpack("<ff", one[b"DNAM"])[1]
            elif sig == b"CELL":
                cell = None
                if world and len(one.get(b"XCLC", b"")) >= 8 and not flags & 0x400:       # not the world's persistent cell
                    grid = one[b"XCLC"]
                    cell = (world, *struct.unpack_from("<ii", grid))
                    w = struct.unpack("<f", one[b"XCLW"])[0] if b"XCLW" in one else None
                    if w is None or abs(w) > 1e9:
                        w = waters.get(world, 0.0)
                    if not one.get(b"DATA", b"\0")[0] & 2:
                        w = DRY
                    was = out.heights.get(cell)
                    out.heights[cell] = [w, form.unpack_from(grid, 8)[0] if len(grid) >= 12 else 0, was[2] if was else None]
            elif cell:                                # LAND
                out.heights[cell][2] = one.get(b"VHGT", b"")[:1096] or None
                tex, painted = set(), []
                for s, d in sub:
                    if s in (b"BTXT", b"ATXT"):
                        t = key(form.unpack_from(d)[0])
                        tex.add(t)
                        painted.append(s + t.encode() + d[4:])
                    elif s in (b"VTXT", b"VCLR"):
                        painted.append(s + d)
                paints[cell] = (_h(*painted), tex)
    for c, (w, lf, v) in out.heights.items():
        out.cells[c] = (_h(struct.pack("<fI", w, lf), (v or b"")[:1093]), *paints.get(c, (0, set())))
    return out


def far_moves(made: Look, now: Look, drawn: set[str]) -> dict[str, tuple | None]:
    """Each reference with a far form that is not as it was made: {reference: what it is now, None when it is gone}.
    `drawn`: the bases the far landscape draws."""
    out = {}
    turned = {b for b in made.bases if b in now.bases and made.bases[b][1] != now.bases[b][1]}
    for k in made.refs.keys() | now.refs.keys():
        a, b = made.refs.get(k), now.refs.get(k)
        if ((a[4] if a else None) != (b[4] if b else None) or b[3] in turned) and ((a and a[3] in drawn) or (b and b[3] in drawn)):
            out[k] = b
    return out


def moved(made: Look, now: Look, drawn: set[str]) -> dict[str, set]:
    """{kind: cells} whose own ground, paint or far things are not as they were made."""
    out = {k: set() for k in ("ground", "paint", "things")}

    def tex(look_: Look, t: str):
        r = look_.ltex.get(t)
        return (r[0], (look_.ltex.get(r[1]) or [0])[0]) if r else None
    turned = {t for t in made.ltex if t in now.ltex and tex(made, t) != tex(now, t)}
    for c, (g, p, tx) in now.cells.items():
        was = made.cells.get(c)
        if was is None or was[0] != g:
            out["ground"].add(c)
        if was is None or was[1] != p or tx & turned:
            out["paint"].add(c)
    out["ground"] |= made.cells.keys() - now.cells.keys()
    for k in far_moves(made, now, drawn):
        out["things"] |= {tuple(r[:3]) for r in (made.refs.get(k), now.refs.get(k)) if r}
    return {k: v for k, v in out.items() if v}


# ---- the tiles of an edit -------------------------------------------------------------------------------------------

def corner(lod: Path) -> tuple[int, int]:
    """The world's south-west cell, of its .lod file."""
    return struct.unpack_from("<hh", lod.read_bytes())


def tile(sw: tuple[int, int], level: int, x: int, y: int) -> tuple[int, int]:
    return (x - sw[0]) // level * level + sw[0], (y - sw[1]) // level * level + sw[1]


def ground_files(world: str, level: int, t: tuple[int, int], mesh: bool = True, texture: bool = True) -> list[str]:
    w = world.lower()
    s = f"{w}.{level}.{t[0]}.{t[1]}"
    return ([f"meshes\\terrain\\{w}\\{s}.btr"] if mesh else []) + ([f"textures\\terrain\\{w}\\{s}{x}.dds" for x in ("", "_n")] if texture else [])


def object_file(world: str, level: int, t: tuple[int, int]) -> str:
    w = world.lower()
    return f"meshes\\terrain\\{w}\\objects\\{w}.{level}.{t[0]}.{t[1]}.bto"


def area(corners: dict[str, tuple[int, int]], edits: dict[str, set], reaching=lambda world, x, y: (), grass: bool = True) -> dict:
    """The exact tiles of an edit: {"meshes", "textures", "objects": sorted [(world, level, x, y)], "files": [...]}.
    edits: {kind: {(world, x, y)}}; reaching(world, x, y): the cells of the far things that reach into that cell."""
    sets = {k: set() for k in ("meshes", "textures", "objects")}

    def add(what, levels, c):
        for lv in levels:
            sets[what].add((c[0], lv, *tile(corners[c[0]], lv, c[1], c[2])))
    for c in edits.get("ground", ()):
        add("meshes", GROUND, c)
        add("textures", GROUND, c)
        add("objects", OBJECTS, c)
        for x, y in reaching(*c):
            add("objects", OBJECTS, (c[0], x, y))
    for c in edits.get("paint", ()):
        add("textures", GROUND, c)
        if grass:
            add("objects", (4,), c)
    for c in edits.get("road", ()):
        add("textures", (32,), c)
    for c in edits.get("things", ()):
        add("objects", OBJECTS, c)
    out = {k: sorted(v) for k, v in sets.items()}
    files = [f for w, lv, x, y in out["meshes"] for f in ground_files(w, lv, (x, y), texture=False)]
    files += [f for w, lv, x, y in out["textures"] for f in ground_files(w, lv, (x, y), mesh=False)]
    files += [object_file(w, lv, (x, y)) for w, lv, x, y in out["objects"]]
    return {**out, "files": sorted(files)}


# ---- the tools' own export, one line a thing --------------------------------------------------------------------------

def export_file(folder: Path, world: str) -> Path:
    return folder / f"LODGen_SSE_Export_{world}.txt"


def read_export(p: Path) -> tuple[list[str], list[list[str]]]:
    head, rows = [], []
    for ln in p.read_bytes().decode("latin-1").splitlines():
        (rows.append(ln.split("\t")) if "\t" in ln else head.append(ln))
    return head, [r for r in rows if len(r) > 12]


def _num(v: float) -> str:
    return f"{v:.6f}"


def line_of(ref: str, at: tuple, tail: list[str], index: str) -> list[str]:
    """A reference's line: its own place, turn (degrees) and size, then its base's columns (measured: the small
    world's 242 lines are each its reference's DATA and XSCL and one tail a base)."""
    x, y, z, rx, ry, rz, scale, far = at
    flags = int(tail[0], 16) & ~FAR_FLAG | far
    return [index + ref.split(":")[1].upper(), f"{flags:08X}", *(_num(v) for v in (x, y, z)), *(_num(math.degrees(v)) for v in (rx, ry, rz)),
            _num(scale), *tail[1:]]


def _tail(r: list[str]) -> tuple:
    return (r[1], *r[9:])


class Lines:
    """The lines of one world's export, by reference (`rows`: a reference may have several), and what each base's
    references read as past their place (`tails`)."""

    def __init__(self, folder: Path, world: str, made: Look):
        self.world = world
        self.head, rows = read_export(export_file(folder, world))
        by_id: dict[int, list[str]] = {}
        for k, r in made.refs.items():
            if r[0] == world:
                by_id.setdefault(int(k.split(":")[1], 16), []).append(k)
        self.index: dict[str, str] = {}               # a plugin's load order byte, as the tool wrote it
        votes: dict[str, collections.Counter] = {}
        for r in rows:
            for k in by_id.get(int(r[0], 16) & 0xFFFFFF, ()):
                votes.setdefault(r[0][:2], collections.Counter())[k.split(":")[0]] += 1
        for byte, c in votes.items():
            self.index[c.most_common(1)[0][0]] = byte
        plug = {b: p for p, b in self.index.items()}
        self.rows: dict[str, list[list[str]]] = {}
        for r in rows:
            self.rows.setdefault(f"{plug.get(r[0][:2], r[0][:2])}:{r[0][2:].lower()}", []).append(r)
        self.tails: dict[str, set[tuple]] = {}
        for k, rs in self.rows.items():
            if k in made.refs:
                self.tails.setdefault(made.refs[k][3], set()).add(tuple(_tail(r) for r in rs))
        self.base = {k: made.refs[k][3] for k in self.rows if k in made.refs}

    def tail(self, ref: str, base: str, far: int) -> tuple | None:
        """What follows a reference's place: its own as made; for one new here its base's, where every line of the base
        with its landmark flag reads alike. None: only the tool can say."""
        if ref in self.rows and self.base.get(ref) == base and all(int(r[1], 16) & FAR_FLAG == far for r in self.rows[ref]):
            return tuple(_tail(r) for r in self.rows[ref])
        alike = {t for t in self.tails.get(base, ()) if all(int(x[0], 16) & FAR_FLAG == far for x in t)}
        return alike.pop() if len(alike) == 1 else None

    def set(self, ref: str, now: tuple | None, tool: bool = False) -> str | None:
        """The reference's lines made what it is now; returns its base when only a run of the tool can write them (`tool`:
        its base is drawn from another model now)."""
        if now is None or now[0] != self.world:
            self.rows.pop(ref, None)
            return None
        plug, base, at = ref.split(":")[0], now[3], now[5]
        tails = None if tool or plug not in self.index else self.tail(ref, base, at[7])
        self.rows.pop(ref, None)
        if tails is None:
            return base
        self.rows[ref] = [line_of(ref, at, list(t), self.index[plug]) for t in tails]
        return None

    def text(self, head: list[str]) -> bytes:
        return ("\r\n".join([*head, *("\t".join(r) for rs in self.rows.values() for r in rs)]) + "\r\n").encode("latin-1")


def settings(head: list[str], level: int, tiles: list[tuple[int, int]], kept: str, out: str, grass: str) -> list[str]:
    """The export's own settings for one level of one edit: its files where they are kept, only these tiles made. One
    level a run: a run of several clears a level's ground while tiles of it are still being cut (measured)."""
    lines = []
    for ln in head:
        k, _, v = ln.partition("=")
        if k == "PathOutput":
            v = out
        elif k == "PathGrass":
            v = grass
        elif "\\export\\" in v.lower():
            v = kept + v.rsplit("\\", 1)[1]
        elif k.startswith("LimitCoords"):
            continue
        lines.append(f"{k}={v}" if _ else ln)
    return [*lines, *([f"LimitCoords{level}={';'.join(f'{x},{y}' for x, y in tiles)}"] if tiles else [])]


def cut_ground(raw: bytes, heights: dict[tuple[int, int], list], edited: set[tuple[int, int]]) -> bytes:
    """The export's ground (a cell: x, y, water height, land flags, VHGT) with the edited cells' as they are now. The
    cells nobody edited must read as the world file's, or the file is not what it is taken for. A cell with no water
    has the tool's own figure for it, taken from another dry cell of the file."""
    step = 16 + 1096
    if len(raw) % step:
        raise SystemExit(f"farland: the kept ground export is {len(raw)} bytes, no whole number of cells of {step}")
    at = {struct.unpack_from("<ii", raw, o): o for o in range(0, len(raw), step)}
    dry = None
    for c, o in at.items():
        h = heights.get(c)
        if c in edited or h is None or not h[2]:
            continue
        w, lf = struct.unpack_from("<fi", raw, o + 8)
        if h[0] == DRY:
            dry = w
        elif w != h[0]:
            raise SystemExit(f"farland: the kept ground export has water at {w} in cell {c}, the world file at {h[0]}: not patched")
        if lf != h[1] or raw[o + 16:o + 16 + 1093] != h[2][:1093]:
            raise SystemExit(f"farland: the kept ground export's cell {c} does not read as the world file's: not patched")
    out = bytearray(raw)
    for c in sorted(edited):
        h = heights.get(c)
        if h is None or not h[2]:
            continue
        if c not in at:
            raise SystemExit(f"farland: the kept ground export has no cell {c}")
        if h[0] == DRY and dry is None:
            raise SystemExit(f"farland: cell {c} is dry now and no cell of the kept ground export shows how the tool writes one")
        out[at[c]:at[c] + step] = struct.pack("<iifi", *c, dry if h[0] == DRY else h[0], h[1]) + h[2].ljust(1096, b"\0")
    return bytes(out)


# ---- the record -------------------------------------------------------------------------------------------------------

class Home:
    """The folder a made far landscape's record lives in: made.json, look.json.gz, export/, crowns/."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.made, self.look, self.export, self.begun, self.crowns = (self.path / n for n in ("made.json", "look.json.gz", "export", "begun.json", "crowns"))

    def record(self) -> dict:
        if not self.made.exists():
            raise SystemExit(f"farland: no far landscape is recorded as made in {self.path}")
        return json.loads(self.made.read_text())

    def write(self, doc: dict) -> None:
        self.path.mkdir(parents=True, exist_ok=True)
        t = self.made.with_name("made.json.part")
        t.write_text(json.dumps(doc, indent=1, sort_keys=True))
        t.replace(self.made)


def read_hashes(p: Path) -> dict[str, str]:
    """`<sha256>  <path>` a line, the laid far folder's files."""
    out = {}
    for ln in Path(p).read_text(encoding="latin-1").splitlines():
        m = re.fullmatch(r"([0-9a-fA-F]{64})\s+(.+)", ln.strip())
        if m:
            out[norm(m[2])] = m[1].lower()
    return out


def _over(plugins: list[Path]) -> dict:
    return {p.name: _sha(p) for p in plugins}


def begin(home: Home, plugins: list[Path]) -> str:
    if home.made.exists():
        raise SystemExit("farland: the far landscape is made; it is changed by an edit (lod.sh edit), never made again")
    now = _over(plugins)
    if home.begun.exists():
        b = json.loads(home.begun.read_text())
        if b["over"] != now:
            ch = sorted(k for k in b["over"].keys() | now.keys() if b["over"].get(k) != now.get(k))
            raise SystemExit(f"farland: the make {b['id']} was begun over other game files ({', '.join(ch)} changed since): finish it over"
                             f" those (LOD_PLUGIN, LOD_PLACES), or give it up by deleting {home.begun}")
        return b["id"]
    home.path.mkdir(parents=True, exist_ok=True)
    b = {"id": time.strftime("far-%Y%m%d-%H%M%S", time.gmtime()), "over": now}
    home.begun.write_text(json.dumps(b, indent=1))
    return b["id"]


def planned(doc: dict, seen: Look) -> set[str]:
    """The bases lodplan.json gives a far form, as this module writes a base: a master's by its form key, ours by its
    editor id."""
    ours = {v[0].lower(): k for k, v in seen.bases.items()}
    out = set()
    for r in doc["bases"]:
        if r["mech"] == "none":
            continue
        if r["key"]:
            fid, plug = r["key"].split(":", 1)
            out.add(f"{plug.lower()}:{fid.lower()}")
        elif r["edid"].lower() in ours:
            out.add(ours[r["edid"].lower()])
    return out


def _drawn(lines: dict, plan: Path | None, seen: Look) -> set[str]:
    """The bases the far landscape draws: those of the export's lines, and those the plan gives a far form."""
    out = set().union(*(ln.tails.keys() for ln in lines.values()))
    return out | planned(json.loads(plan.read_text()), seen) if plan and plan.exists() else out


def accept(home: Home, hashes: dict[str, str], export: Path, plugins: list[Path], corners: dict[str, tuple[int, int]]) -> dict:
    if home.made.exists():
        raise SystemExit("farland: a made far landscape is recorded already; it is changed by an edit")
    if not hashes:
        raise SystemExit("farland: the listing of the made files is empty")
    now = look(plugins)
    for w in corners:
        if not export_file(export, w).exists():
            raise SystemExit(f"farland: no {export_file(export, w).name} in {export}: an edit could not be made without it")
    if home.export.exists():
        shutil.rmtree(home.export)
    shutil.copytree(export, home.export)
    now.save(home.look)
    begun = json.loads(home.begun.read_text()) if home.begun.exists() else {}
    doc = {"id": begun.get("id", ""), "made": time.strftime("%Y-%m-%d", time.gmtime()), "over": _over(plugins),
           "corners": {k: list(v) for k, v in corners.items()}, "files": hashes, "edits": []}
    home.write(doc)
    home.begun.unlink(missing_ok=True)
    return doc


def altered(was: dict[str, str], now: dict[str, str], allowed: set[str] = frozenset()) -> list[tuple[str, str]]:
    """Every file that is not as made and is no file of the edit: (altered | lost | added, file)."""
    out = []
    for f in sorted(was.keys() | now.keys()):
        if f not in allowed and was.get(f) != now.get(f):
            out.append(("lost" if f not in now else "added" if f not in was else "altered", f))
    return out


def _reach(lines: dict[str, Lines], extent) -> object:
    """reaching(world, x, y): the cells of the far things whose far model reaches into that cell."""
    held: dict[str, list] = {}
    for w, ls in lines.items():
        for r in (r for rs in ls.rows.values() for r in rs):
            m = next((c for c in (*r[13:], r[12]) if c.lower().endswith(".nif") and not maptrees.CROWN.match(c)), None)
            rad = (extent(m) if m else 0.0) * float(r[8])
            held.setdefault(w, []).append((float(r[2]), float(r[3]), rad))
    arr = {w: np.array(v) for w, v in held.items()}

    def reaching(world, x, y):
        a = arr.get(world)
        if a is None:
            return []
        dx = np.maximum(np.maximum(x * CELL - a[:, 0], a[:, 0] - (x + 1) * CELL), 0)
        dy = np.maximum(np.maximum(y * CELL - a[:, 1], a[:, 1] - (y + 1) * CELL), 0)
        hit = a[np.hypot(dx, dy) <= a[:, 2]]
        return sorted({(_cell_of(p[0]), _cell_of(p[1])) for p in hit})
    return reaching


def model_radius(read=None):
    """The farthest a model's drawn triangles reach from its origin, level with the ground: read from the mesh."""
    seen: dict[str, float] = {}
    if read is None:
        from tools.places.assets import resolve
        r = resolve.default()
        read = lambda m: r.read(resolve.norm(m, "meshes"))  # noqa: E731

    def radius(model: str) -> float:
        if model not in seen:
            from tools.places.assets import nifglb
            raw, far = read(model), CELL      # one that cannot be read here is taken to reach a whole cell
            if raw is not None:
                try:
                    far = 0.0
                    for s in nifglb.dump(raw)["shapes"]:
                        if s["verts"]:
                            m = np.asarray(s["m"], float).reshape(3, 4)
                            p = np.asarray(s["P"], float) @ m[:, :3].T + m[:, 3]
                            far = max(far, float(np.linalg.norm(p, axis=1).max()))
                except (nifglb.MeshError, ValueError):
                    far = CELL
            seen[model] = far
        return seen[model]
    return radius


def _as_planned(lines: dict, rules: list[dict], base: str) -> set[tuple[str, int, int]]:
    """The export's lines of a base given the far model its row of the plan names, at the levels it names; the cells they stand
    in."""
    row = next((r for r in rules if r["edid"].lower() == base.lower() and r["mech"] in ("object", "lodmodel")), None)
    if row is None:
        raise SystemExit(f"farland order: the plan draws no {base} from a model")
    far = "meshes\\" + norm(row.get("lod_model") or row["model"])
    want = [far if on else "" for on in (row.get("lod4", True), row.get("lod8"), row.get("lod16"))]
    at = set()
    for w, ln in lines.items():
        for k, rs in ln.rows.items():
            if any(r[9].lower() == base.lower() and r[13:16] != want for r in rs):
                ln.rows[k] = [[*r[:13], *want, *r[16:]] if r[9].lower() == base.lower() else r for r in rs]
                at |= {(w, _cell_of(float(r[2])), _cell_of(float(r[3]))) for r in rs}
    if not at:
        raise SystemExit(f"farland order: every {base} is drawn as planned")
    return at


def _owed(lines: dict, doc: dict, now: Look, give: bool = False) -> set[tuple[str, int, int]]:
    """The cells of what the plan puts on the map and the export's lines do not: a place's tree drawn as a tree of the forest
    (the plan's stand_ins), and a place's building the plan draws at level 16 whose lines have nothing there. `give`: the
    lines are given it."""
    at = set()
    named = {w: {} for w in lines}
    for w, ln in lines.items():             # by the editor id its lines carry: a place's file may hold a copy of the tree
        for ts in ln.tails.values():
            for t in ts:
                named[w].setdefault(t[0][1].lower(), set()).add(t)
    for s in doc.get("stand_ins", ()):
        k, was = s["ref"], now.refs.get(s["ref"])
        ln = lines.get(was[0]) if was else None
        if ln is None:
            continue
        tails = sorted(named[was[0]].get(s["as"].lower(), ()), key=lambda t: not any(x[7].lower().endswith(".nif") for x in t if len(x) > 7))
        plug = k.split(":")[0]
        if not tails or plug not in ln.index:
            raise SystemExit(f"farland order: {s['edid']} is drawn as {s['as']}, which the far landscape does not hold")
        row = [line_of(k, was[5], list(t), ln.index[plug]) for t in tails[0]]
        old = ln.rows.get(k, [])
        if old != row and not (old and all(r[15:16] > [""] and all(abs(float(a) - float(b)) < 0.1 for a, b in zip(r[2:9], row[0][2:9])) for r in old)):       # one drawn on the map already is left
            at.add(tuple(was[:3]))
            if give:
                ln.rows[k] = row
    far = {r["edid"].lower(): "" if r["mech"] == "own" else "meshes\\" + norm(r.get("lod_model") or r["model"])
           for r in doc["bases"] if r.get("cls") == "place" and r.get("lod16") is True and r["mech"] in ("own", "object", "lodmodel")}
    for w, ln in lines.items():
        for rs in ln.rows.values():
            for r in rs:
                h = [*r[13:16], "", "", ""][:3]
                if not h[2] and (m := far.get(r[9].lower())) is not None and (m := m or h[0]).lower().endswith(".nif"):
                    at.add((w, _cell_of(float(r[2])), _cell_of(float(r[3]))))
                    if give:
                        r[13:16] = [h[0], h[1], m]
    return at


def _squares(objects: list, now: Look) -> list[list]:
    """One square of cells a world that covers its level-4 object tiles: [world, plugin, form id, x, y, cells each way]."""
    out = []
    for w in sorted({t[0] for t in objects}):
        at = [(x, y) for ww, lv, x, y in objects if ww == w and lv == 4]
        x0, x1 = min(x for x, _ in at), max(x for x, _ in at) + 3
        y0, y1 = min(y for _, y in at), max(y for _, y in at) + 3
        r = max((x1 - x0 + 1) // 2, (y1 - y0 + 1) // 2)
        plug, fid = now.worlds[w].split(":")
        out.append([w, plug, fid, x0 + (x1 - x0 + 1) // 2, y0 + (y1 - y0 + 1) // 2, r])
    return out


def order(home: Home, plugins: list[Path], out: Path, why: str, cells: dict[str, set] | None = None, machine: str = "C:\\argonia\\lod",
          plan: Path | None = None, extent=None, grass: bool = True, models: tuple[str, ...] = (), redo: tuple[str, ...] = (), crowns: bool = False,
          as_planned: tuple[str, ...] = ()) -> dict:
    """One edit: its files, and the tools' inputs for them, in `out`. cells None: every cell that is not as made.
    models: a mesh edited in place: the tiles that draw it. redo: a base (editor id or form key) whose billboard or rule
    is wanted anew: its things' lines and billboard by a run of the tools. crowns: every tree that still wears crossed cards
    at level 16 gets its crown there (maptrees.py): the level-16 tiles that hold one, and no other file; crowns drawn before
    their feet were trimmed have their drawings trimmed, the crowns' texture alone. as_planned: a base
    (editor id) the tools drew with another far model than its row of the plan says: its lines are given the plan's, and the
    tiles that hold it are made again."""
    if not why.strip():
        raise SystemExit("farland order: --why says what the edit is for")
    doc = home.record()
    corners = {k: tuple(v) for k, v in doc["corners"].items()}
    made, now = Look.load(home.look), look(plugins)
    lines = {w: Lines(home.export, w, made) for w in corners}
    drawn = _drawn(lines, plan, now)
    edits = moved(made, now, drawn) if cells is None else {k: set(v) for k, v in cells.items() if v}
    ids = {v[0].lower(): k for k, v in now.bases.items()}
    again = {ids.get(b.lower(), b.lower()) for b in redo}
    if lost := sorted(b for b in again if not any(r[3] == b for r in now.refs.values())):
        raise SystemExit(f"farland order: nothing placed is of {', '.join(lost)}")
    for m in (norm(m) for m in models):
        at = {(w, _cell_of(float(r[2])), _cell_of(float(r[3]))) for w, ln in lines.items() for rs in ln.rows.values() for r in rs
              if any(c.lower().endswith(m) for c in r[12:])}
        if not at:
            raise SystemExit(f"farland order: no far thing is drawn from {m}")
        edits.setdefault("things", set()).update(at)
    doc_ = json.loads(plan.read_text()) if plan and plan.exists() else {"bases": []}
    rules, stand = doc_["bases"], {s["ref"] for s in doc_.get("stand_ins", ())}
    if cells is None and (at := _owed(lines, doc_, now)):
        edits.setdefault("things", set()).update(at)
    for b in as_planned:
        edits.setdefault("things", set()).update(_as_planned(lines, rules, b))
    edits = {k: {c for c in v if c[0] in corners} for k, v in edits.items()}
    edits = {k: v for k, v in edits.items() if v}
    if not edits and not again and not crowns:
        raise SystemExit("farland order: every cell is as it was made: nothing to edit")
    things = far_moves(made, now, drawn)
    if cells is not None:         # a named cell brings the things that left it or came to it, and their other cell
        at = edits.get("things", set())
        things = {k: v for k, v in things.items() if any(r and tuple(r[:3]) in at for r in (made.refs.get(k), v))}
        for k in things:
            edits["things"] |= {tuple(r[:3]) for r in (made.refs.get(k), now.refs.get(k)) if r and r[0] in corners}
    for k, r in now.refs.items():
        if r[3] in again and r[0] in corners:
            things[k] = r
            edits.setdefault("things", set()).add(tuple(r[:3]))
    things = {k: v for k, v in things.items() if v is None or k not in stand}      # a stand-in's line is its forest tree's
    new: dict[str, set[str]] = {}
    turned = again | {b for b in made.bases if b in now.bases and made.bases[b][1] != now.bases[b][1]}
    for k, v in things.items():
        for w, ln in lines.items():
            if (base := ln.set(k, v, bool(v) and v[3] in turned)) is not None:
                new.setdefault(base, set()).add(k)
    if cells is None:
        _owed(lines, doc_, now, give=True)
    a = area(corners, edits, _reach(lines, extent or model_radius()) if edits.get("ground") else lambda *_: (), grass)
    if out.exists():
        shutil.rmtree(out)
    (out / "in").mkdir(parents=True)
    extra = out / "in" / "extra"            # the crowns the export's lines name: LODGen reads them from Data at every edit
    if home.crowns.exists():
        shutil.copytree(home.crowns, extra)
    if crowns:
        none = {r["edid"].lower() for r in rules if r["mech"] == "tree" and r.get("lod16") != "billboard"}     # kelp: nothing on the map
        for r in (r for ln in lines.values() for rs in ln.rows.values() for r in rs):
            if maptrees.crossed(r) and r[9].lower() in none:
                r[15] = ""
        bare = {w: [r for rs in ln.rows.values() for r in rs if maptrees.crossed(r)] for w, ln in lines.items()}
        if not any(bare.values()) and not maptrees.untrimmed(extra):
            raise SystemExit("farland order: no tree wears crossed cards at level 16")
        made_crowns = maptrees.build(extra, [r for v in bare.values() for r in v])
        at = sorted({(w, 16, *tile(corners[w], 16, _cell_of(float(r[2])), _cell_of(float(r[3])))) for w, v in bare.items() for r in v})
        for v in bare.values():
            maptrees.wear(v, made_crowns)
        a = {"meshes": [], "textures": [], "objects": at, "files": sorted([object_file(w, lv, (x, y)) for w, lv, x, y in at] + [norm(maptrees.TEXTURE)])}
        grass = False
    kept, dst = f"{machine}\\made\\export\\", f"{machine}\\edit\\objects\\"
    runs = []
    for w, ln in lines.items():
        ground = {c[1:] for c in edits.get("ground", ()) if c[0] == w}
        head = ln.head
        if ground:
            b = next((h.split("=", 1)[1].rsplit("\\", 1)[1] for h in head if h.startswith("TerrainData=")), None)
            if b and (home.export / b).exists():
                (out / "in" / b).write_bytes(cut_ground((home.export / b).read_bytes(), {c[1:]: h for c, h in now.heights.items() if c[0] == w}, ground))
                head = [f"TerrainData={machine}\\edit\\in\\{b}" if h.startswith("TerrainData=") else h for h in head]
        (out / "in" / export_file(home.export, w).name).write_bytes(ln.text(ln.head))        # what the edit leaves as the kept export
        for lv in OBJECTS:
            t = [(x, y) for ww, level, x, y in a["objects"] if ww == w and level == lv]
            if t:
                name = f"objects_{w}_{lv}.txt"
                (out / "in" / name).write_bytes(ln.text(settings(head, lv, t, kept, dst, f"{machine}\\edit\\grass\\")))
                runs.append({"settings": name, "level": lv, "tiles": len(t)})
    e = {"id": time.strftime("edit-%Y%m%d-%H%M%S", time.gmtime()), "why": why, "base": doc["id"], "edits_before": len(doc["edits"]),
         "over": _over(plugins), "cells": {k: sorted(map(list, v)) for k, v in edits.items()},
         "meshes": a["meshes"], "textures": a["textures"], "objects": a["objects"], "files": a["files"], "object_runs": runs,
         "grass": _squares(a["objects"], now) if grass else [],
         "roads": sorted({(w, x, y) for w, lv, x, y in a["textures"] if lv == 32}),
         "things": sorted(things), "new_bases": {b: sorted(v) for b, v in new.items()}}
    (out / "edit.json").write_text(json.dumps(e, indent=1))
    lists = {"files.txt": e["files"], "grass.txt": [";".join(map(str, g)) for g in e["grass"]],
             "billboards.txt": [f"{b.split(':')[0]};{b.split(':')[1].rjust(8, '0')}" for b in e["new_bases"]]}
    for n, rows in lists.items():
        if rows:
            (out / "in" / n).write_text("".join(f"{r}\r\n" for r in rows))
    return e


SIDE = re.compile(r"LODGen_SSE_(?:FlatTextures|AltTextures_|VC_|Grass_Map_).*\.txt", re.I)   # the lists an export's lines are read with


def merge(home: Home, out: Path, export: Path, plugins: list[Path], plan: Path | None = None) -> dict:
    """A thing new to the far landscape: its lines, and what the lists beside them say of it, from the one run of the
    tools made for it. The atlas and every other line stay as made: its texture is drawn from its own file."""
    e = json.loads((out / "edit.json").read_text())
    want = {k for v in e["new_bases"].values() for k in v}
    found: set[str] = set()
    now = look(plugins)
    extra, crowns = out / "in" / "extra", None
    if home.crowns.exists():             # a new leafy kind gets its crown with the edit that brings it
        fresh = [r for p in sorted((out / "in").glob("LODGen_SSE_Export_*.txt")) if export_file(export, p.stem[len("LODGen_SSE_Export_"):]).exists()
                 for k, rs in Lines(export, p.stem[len("LODGen_SSE_Export_"):], now).rows.items() if k in want for r in rs]
        had = len(json.loads((extra / "crowns.json").read_text())["kinds"])
        trims = maptrees.untrimmed(extra)
        crowns = maptrees.build(extra, fresh)
        if len(crowns["kinds"]) > had or trims:
            e["files"] = sorted({*e["files"], norm(maptrees.TEXTURE)})
            (out / "in" / "files.txt").write_text("".join(f"{r}\r\n" for r in e["files"]))
    for p in sorted((out / "in").glob("LODGen_SSE_Export_*.txt")):
        w = p.stem[len("LODGen_SSE_Export_"):]
        if not export_file(export, w).exists():
            continue
        fresh = Lines(export, w, now)
        add = {k: fresh.rows[k] for k in want if k in fresh.rows}
        if crowns:
            maptrees.wear([r for rs in add.values() for r in rs], crowns)
        if plan and plan.exists():
            fresh.rows = add
            _owed({w: fresh}, {"bases": json.loads(plan.read_text())["bases"]}, now, give=True)
        found |= add.keys()
        if not add:
            continue
        for f in [p, *(out / "in").glob(f"objects_{w}_*.txt")]:
            f.write_bytes(f.read_bytes() + "".join("\t".join(r) + "\r\n" for rs in add.values() for r in rs).encode("latin-1"))
    lists = {}
    for f in sorted(export.iterdir()):
        k = home.export / f.name
        if SIDE.fullmatch(f.name) and k.exists():
            have = k.read_bytes().splitlines()
            keys = {h.split(b"\t")[0].lower() for h in have}
            add = [x for x in f.read_bytes().splitlines() if x.split(b"\t")[0].lower() not in keys]
            if add:
                (out / "in" / f.name).write_bytes(b"\r\n".join([*have, *add]) + b"\r\n")
                lists[f.name] = len(add)
    for f in (out / "in").glob("objects_*.txt"):       # a list the edit added to is read from the edit's folder
        t = f.read_bytes()
        for n in lists:
            t = re.sub(rb"(?im)^(\w+=.*?)\\made\\export\\" + re.escape(n.encode()), lambda m, n=n: m[1] + b"\\edit\\in\\" + n.encode(), t)
        f.write_bytes(t)
    e["merged"] = {"lines": sorted(found), "lists": lists, "without": sorted(want - found)}
    (out / "edit.json").write_text(json.dumps(e, indent=1))
    return e["merged"]


def take(home: Home, out: Path, hashes: dict[str, str], plugins: list[Path]) -> dict:
    doc, e = home.record(), json.loads((out / "edit.json").read_text())
    if doc["edits"] and doc["edits"][-1]["id"] == e["id"]:       # recorded, and stopped before the caller knew it
        return doc["edits"][-1]
    if e["edits_before"] != len(doc["edits"]) or e["base"] != doc["id"]:
        raise SystemExit("farland take: another edit was recorded since this one was ordered: order it again")
    if e["over"] != _over(plugins):
        raise SystemExit("farland take: the game files are not the ones this edit was ordered over")
    if e["new_bases"] and "merged" not in e:
        raise SystemExit("farland take: the edit holds things new to the far landscape whose lines were never taken (merge)")
    ids = [f"_{b.split(':')[1].rjust(8, '0')}" for b in e["new_bases"]]       # TexGen's name for a base's billboard ends in its form id
    boards = {f for f in hashes.keys() | doc["files"].keys() if "\\lodgen\\" in f and any(i in f.rsplit("\\", 1)[1] for i in ids)}
    allowed = set(e["files"]) | boards
    bad = altered(doc["files"], hashes, allowed)
    bad += [("missing", f) for f in e["files"] if not f.endswith(".bto") and f not in hashes]      # an object tile may be left with nothing in it
    if bad:
        for how, f in bad:
            print(f"FAULT {how}: {f}" + ("" if how == "missing" else " (outside this edit's area)"))
        raise SystemExit(f"farland take: {len(bad)} far file(s) are not as this edit may leave them: nothing recorded")
    made, now = Look.load(home.look), look(plugins)
    cells = {k: {tuple(c) for c in v} for k, v in e["cells"].items()}
    for c in cells.get("ground", set()) | cells.get("paint", set()) | cells.get("road", set()):
        n, w = now.cells.get(c), made.cells.get(c)
        if n is None:
            made.cells.pop(c, None)
        else:
            made.cells[c] = (n[0] if c in cells.get("ground", ()) or w is None else w[0],
                             *(n[1:] if c in cells.get("paint", ()) or w is None else w[1:]))
            if c in cells.get("paint", ()):
                made.ltex.update({t: now.ltex[t] for t in n[2] if t in now.ltex})
    for k in made.refs.keys() | now.refs.keys():
        a, b = made.refs.get(k), now.refs.get(k)
        if any(r and tuple(r[:3]) in cells.get("things", ()) for r in (a, b)):
            made.refs.pop(k, None)
            if b:
                made.refs[k] = b
        if b and k in e["things"]:
            made.bases[b[3]] = now.bases.get(b[3], made.bases.get(b[3]))
    made.worlds = now.worlds
    made.bases = {k: v for k, v in ({**now.bases, **made.bases}).items() if v}
    was = doc["files"]
    n = sum(was.get(f) != hashes.get(f) for f in allowed)
    for f in allowed:
        was.pop(f, None)
        if f in hashes:
            was[f] = hashes[f]
    made.save(home.look)
    for f in (out / "in").iterdir():
        if (home.export / f.name).exists():
            shutil.copyfile(f, home.export / f.name)
    if norm(maptrees.TEXTURE) in e["files"]:
        if home.crowns.exists():
            shutil.rmtree(home.crowns)
        shutil.copytree(out / "in" / "extra", home.crowns)
    doc["edits"].append({k: e[k] for k in ("id", "why", "over", "cells", "files")} | {"changed": n})
    home.write(doc)
    return doc["edits"][-1]


def check(home: Home, hashes: dict[str, str]) -> int:
    doc = home.record()
    bad = altered(doc["files"], hashes)
    for how, f in bad:
        print(f"FAULT {how}: {f}")
    print(f"far landscape: {len(doc['files'])} files made ({doc['made']}, {len(doc['edits'])} edits since), {len(bad)} not as made")
    return 1 if bad else 0


def whole(home: Home, export: Path, out: Path, machine: str) -> list[str]:
    """The settings of every object tile of an export, one level a run, reading that export's own files."""
    (out / "in").mkdir(parents=True, exist_ok=True)
    names = []
    for f in export.iterdir():
        shutil.copyfile(f, out / "in" / f.name)
    if home.crowns.exists():
        shutil.copytree(home.crowns, out / "in" / "extra")
    for w in home.record()["corners"]:
        head, rows = read_export(export_file(export, w))
        if home.crowns.exists():
            maptrees.wear(rows, json.loads((home.crowns / "crowns.json").read_text()))
        grass = f"{machine}\\out\\grass\\Grass\\"      # the cache itself: Data's way to it is taken away when DynDOLOD ends
        for lv in OBJECTS:
            top = settings(head, lv, [], f"{machine}\\edit\\in\\", f"{machine}\\edit\\objects\\", grass)
            names.append(f"objects_{w}_{lv}.txt")
            (out / "in" / names[-1]).write_bytes(("\r\n".join([*top, *("\t".join(r) for r in rows)]) + "\r\n").encode("latin-1"))
    return names


# LODGen does not give the same tile twice from the same input: with a grass density under 100 % it draws the billboards kept by
# chance (their number stands to 3 in 140,000), and it cuts a few buried triangles more or fewer (up to 33 of 22,800, all their
# corners standing in the other file too; both measured 2026-12-27 on the small world's 48 tiles, made twice). So two tiles
# are alike when every corner of one stands in the other, and the level-4 billboards are as many.
NEAR, FAR, STRAY, COUNT = 64.0, 200.0, 0.001, 0.005


def _content(p: Path) -> dict[str, np.ndarray]:
    """{"billboards", "rest"} -> their triangles' corners [n, 3, 3] in the world's space, of one object tile."""
    from tools.places.assets import nifglb
    got = {"billboards": [np.zeros((0, 3, 3))], "rest": [np.zeros((0, 3, 3))]}
    for s in nifglb.dump(p.read_bytes())["shapes"]:
        if s["verts"]:
            m = np.asarray(s["m"], float).reshape(3, 4)
            at = np.asarray(s["P"], float).reshape(-1, 3) @ m[:, :3].T + m[:, 3]
            alpha = (s.get("tex") or [""])[0].lower().endswith("_alpha.dds")
            got["billboards" if alpha else "rest"].append(at[np.asarray(s["I"]).reshape(-1, 3)])
    return {k: np.concatenate(v) for k, v in got.items()}


def alike(a: dict[str, np.ndarray], b: dict[str, np.ndarray], grass: bool) -> bool:
    """Do two object tiles draw the same things? `grass`: the tile's billboards hold far grass, judged by their number."""
    from scipy.spatial import cKDTree
    for k in ("billboards", "rest"):
        if k == "billboards" and grass:
            if abs(len(a[k]) - len(b[k])) > max(COUNT * max(len(a[k]), len(b[k])), 4):
                return False
            continue
        for x, y in ((a[k], b[k]), (b[k], a[k])):
            if len(x):
                off = cKDTree(y.reshape(-1, 3)).query(x.reshape(-1, 3))[0].reshape(-1, 3).max(1) if len(y) else np.full(len(x), np.inf)
                if (off > FAR).any() or (off > NEAR).mean() > STRAY:
                    return False
    return True


def compare(a: Path, b: Path, only: set[str] | None = None) -> list[tuple[str, str]]:
    """[(what, file)] of two laid far folders that differ in content; of the object tiles those in `only`."""
    fa, fb = ({norm(str(p.relative_to(r))): p for p in r.rglob("*") if p.is_file()} for r in (a, b))
    out = []
    for f in sorted(fa.keys() | fb.keys()):
        if not f.endswith((".btr", ".bto", ".dds")) or only is not None and f.endswith(".bto") and f not in only:
            continue
        if f not in fa or f not in fb:
            out.append((f"only in {(a if f in fa else b).name}", f))
        elif f.endswith(".bto"):
            if not alike(_content(fa[f]), _content(fb[f]), f.rsplit("\\", 1)[-1].split(".")[1] == "4"):
                out.append(("what it draws differs", f))
        elif fa[f].read_bytes() != fb[f].read_bytes():
            out.append(("bytes differ", f))
    return out


def _records(d: bytes, fn) -> bytes:
    """Every record of a plugin through fn(sig, form id, body) -> body; the group sizes follow."""
    out, i = bytearray(), 0
    while i < len(d):
        n = struct.unpack_from("<I", d, i + 4)[0]
        if d[i:i + 4] == b"GRUP":
            c = _records(d[i + 24:i + n], fn)
            out += b"GRUP" + struct.pack("<I", 24 + len(c)) + d[i + 8:i + 24] + c
            i += n
            continue
        flags, fid = struct.unpack_from("<II", d, i + 8)
        raw = d[i + 24:i + 24 + n]
        if d[i:i + 4] in (b"REFR", b"LAND"):
            body = zlib.decompress(raw[4:]) if flags & COMPRESSED else raw
            new = fn(d[i:i + 4], fid & 0xFFFFFF, body)
            if new != body:
                raw = struct.pack("<I", len(new)) + zlib.compress(new) if flags & COMPRESSED else new
        out += d[i:i + 4] + struct.pack("<I", len(raw)) + d[i + 8:i + 24] + raw
        i += 24 + n
    return bytes(out)


def trial_world(home: Home, esm: Path, out: Path) -> dict:
    """The small world edited for the trial of the edit on the play machine: one far thing moved and its cell's ground
    raised, one edit. Returns also `redo`: a base of few things drawn by its billboard, for an edit that takes the
    tools' own path of a thing new to the far landscape."""
    doc, now = home.record(), look([esm])
    world = next(iter(doc["corners"]))
    ln = Lines(home.export, world, Look.load(home.look))
    far = [k for k in sorted(ln.rows) if k in now.refs and now.refs[k][0] == world and tuple(now.refs[k][:3]) in now.heights]
    if not far:
        raise SystemExit("farland trial-world: the small world draws nothing far off")
    raw, thing = esm.read_bytes(), far[len(far) // 2]
    cell, fid = tuple(now.refs[thing][:3]), int(thing.split(":")[1], 16)
    lands: dict[bytes, int] = {}

    def read(sig, f, b):
        if sig == b"LAND":
            lands.setdefault(next((d for s, d in _subs(b) if s == b"VHGT"), b"")[:1096], f)
        return b
    _records(raw, read)
    land = lands[now.heights[cell][2]]

    def change(sig, f, b):
        o = bytearray(b)
        if sig == b"REFR" and f == fid:
            i = b.index(b"DATA\x18\0") + 6
            x, y = struct.unpack_from("<2f", b, i)
            struct.pack_into("<2f", o, i, x - 600, y + 600)
        elif sig == b"LAND" and f == land:
            i = b.index(b"VHGT") + 6
            struct.pack_into("<f", o, i, struct.unpack_from("<f", b, i)[0] + 20)       # 160 units
        return bytes(o)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(_records(raw, change))
    many = collections.Counter(ln.base.values())
    board = {b for k, b in ln.base.items() if not any(c.lower().endswith(".nif") for r in ln.rows[k] for c in r[13:])}
    return {"thing": thing, "cell": cell, "redo": min(board or many, key=lambda b: (many[b], b))}


def store(home: Home, run=subprocess.run) -> None:
    """The record and the exports into the bucket; the made files themselves go there by lod.sh, one tar of the make
    and one an edit (files/<id>.tar)."""
    home.record()
    run(["aws", "s3", "sync", "--only-show-errors", "--exclude", "*.part", str(home.path), f"{STORE}/record/"], check=True)


def fetch(home: Home, run=subprocess.run) -> bool:
    """The stored record back into its folder where there is none; False when none is stored."""
    if home.made.exists():
        return True
    p = run(["aws", "s3api", "list-objects-v2", "--bucket", STORE.split("/")[2], "--prefix", STORE.split("/", 3)[3] + "/record/made.json",
             "--query", "KeyCount", "--output", "text"], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f"farland fetch: the store cannot be read: {p.stderr.strip()[:200]}")
    if p.stdout.split()[:1] in ([], ["0"], ["None"]):
        return False
    run(["aws", "s3", "sync", "--only-show-errors", f"{STORE}/record/", str(home.path)], check=True)
    return home.made.exists()


def _tars(src: str, ids: list[str]):
    """The stored tars of those ids, each as a stream."""
    for i in ids:
        if src.startswith("s3://"):
            p = subprocess.Popen(["aws", "s3", "cp", "--only-show-errors", f"{src}/{i}.tar", "-"], stdout=subprocess.PIPE)
            yield i, p.stdout
            p.stdout.close()
            p.wait()
        elif (Path(src) / f"{i}.tar").exists():
            with open(Path(src) / f"{i}.tar", "rb") as f:
                yield i, f


def restore(home: Home, hashes: dict[str, str], out: Path, src: str = f"{STORE}/files") -> list[str]:
    """Every file that is not as made or as its edit left it, out of the newest stored tar that holds it as recorded."""
    doc = home.record()
    bad = altered(doc["files"], hashes)
    want = {f for how, f in bad if how != "added"}
    out.mkdir(parents=True, exist_ok=True)
    (out / "added.txt").write_text("".join(f"{f}\r\n" for how, f in bad if how == "added"))
    done = []
    for i, stream in _tars(src, [e["id"] for e in reversed(doc["edits"])] + [doc["id"]]) if want else ():
        if not want:
            break
        with tarfile.open(fileobj=stream, mode="r|") as t:
            for m in t:
                f = norm(m.name.removeprefix("./"))
                if m.isfile() and f in want:
                    data = t.extractfile(m).read()
                    if hashlib.sha256(data).hexdigest() == doc["files"][f]:
                        p = out / "files" / Path(*f.split("\\"))
                        p.parent.mkdir(parents=True, exist_ok=True)
                        p.write_bytes(data)
                        want.discard(f)
                        done.append(f)
                        if not want:
                            break
    if want:
        raise SystemExit("\n".join(f"FAULT not stored as made: {f}" for f in sorted(want)))
    return done


def _cells(args: list[str]) -> set:
    out = set()
    for a in args:
        m = re.fullmatch(r"(\w+):(-?\d+),(-?\d+)", a)
        if not m:
            raise SystemExit(f"farland: a cell is World:x,y, not {a}")
        out.add((m[1], int(m[2]), int(m[3])))
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("begin", "accept", "moved", "order", "merge", "take", "check", "store", "fetch", "restore", "trial-world", "whole", "compare"))
    ap.add_argument("folders", nargs="*", help="compare: the two laid folders")
    ap.add_argument("--home", default="")
    ap.add_argument("--from", dest="src", default=f"{STORE}/files")
    ap.add_argument("--esm")
    ap.add_argument("--places", default="")
    ap.add_argument("--lods", default="", help="each world's .lod file, comma-separated")
    ap.add_argument("--hashes")
    ap.add_argument("--export")
    ap.add_argument("--plan", default="", help="lodplan.json: a base it gives a far form is a far thing, new ones too")
    ap.add_argument("--order", dest="folder", help="the edit's folder")
    ap.add_argument("--out", dest="folder")
    ap.add_argument("--why", default="")
    ap.add_argument("--moved", action="store_true")
    ap.add_argument("--cells", nargs="*", default=[])
    ap.add_argument("--model", action="append", default=[])
    ap.add_argument("--redo", action="append", default=[])
    ap.add_argument("--crowns", action="store_true")
    ap.add_argument("--planned", action="append", default=[], help="a base drawn with another far model than the plan's")
    ap.add_argument("--kind", choices=KINDS, action="append", default=[])
    ap.add_argument("--machine", default="C:\\argonia\\lod")
    ap.add_argument("--no-grass", action="store_true")
    a = ap.parse_intermixed_args(argv)
    home, plugins = Home(Path(a.home)), [Path(p) for p in (a.esm, a.places) if p]
    plan = Path(a.plan) if a.plan else None
    if a.cmd == "begin":
        print(begin(home, plugins))
    elif a.cmd == "accept":
        doc = accept(home, read_hashes(a.hashes), Path(a.export), plugins, {Path(p).stem: corner(Path(p)) for p in a.lods.split(",")})
        print(f"far landscape recorded as made: {len(doc['files'])} files")
    elif a.cmd == "moved":
        doc, made = home.record(), Look.load(home.look)
        now = look(plugins)
        lines = {w: Lines(home.export, w, made) for w in doc["corners"]}
        m = moved(made, now, _drawn(lines, plan, now))
        if plan and plan.exists() and (at := _owed(lines, json.loads(plan.read_text()), now)):
            m.setdefault("things", set()).update(at)
        for k, v in m.items():
            print(f"{k}: {len(v)} cell(s) not as made, no edit ordered: " + " ".join(f"{w}:{x},{y}" for w, x, y in sorted(v)[:40]) + (" ..." if len(v) > 40 else ""))
        print("every cell is as it was made" if not m else "lod.sh edit --moved --why '...' makes their files")
        return 3 if m else 0
    elif a.cmd == "order":
        if sum(map(bool, (a.moved, a.cells, a.model or a.redo or a.planned, a.crowns))) != 1:
            raise SystemExit("farland order: one of --moved, --cells with --kind, --model, --redo or --planned, --crowns")
        if a.cells and not a.kind:
            raise SystemExit("farland order: --cells needs --kind")
        e = order(home, plugins, Path(a.folder), a.why, None if a.moved else {k: _cells(a.cells) for k in a.kind}, a.machine, plan,
                  grass=not a.no_grass, models=tuple(a.model), redo=tuple(a.redo), crowns=a.crowns, as_planned=tuple(a.planned))
        print(f"{e['id']}: {len(e['files'])} files ({len(e['meshes'])} ground meshes, {2 * len(e['textures'])} ground textures, {len(e['objects'])} object tiles)"
              + (f"; {len(e['new_bases'])} base(s) new to the far landscape: one TexGen and one DynDOLOD run" if e["new_bases"] else ""))
    elif a.cmd == "merge":
        m = merge(home, Path(a.folder), Path(a.export), plugins, plan)
        print(f"taken: {len(m['lines'])} lines, {sum(m['lists'].values())} list entries; drawn by no rule: {len(m['without'])} reference(s) {m['without'][:5]}")
    elif a.cmd == "take":
        e = take(home, Path(a.folder), read_hashes(a.hashes), plugins)
        print(f"{e['id']}: recorded, {e['changed']} files changed of the {len(e['files'])} in its area, none outside")
    elif a.cmd == "check":
        return check(home, read_hashes(a.hashes))
    elif a.cmd == "store":
        store(home)
    elif a.cmd == "fetch":
        print("the record is here" if fetch(home) else "no far landscape is stored as made")
    elif a.cmd == "restore":
        got = restore(home, read_hashes(a.hashes), Path(a.folder), a.src)
        print(f"restored: {len(got)} files as made")
    elif a.cmd == "trial-world":
        print(json.dumps(trial_world(home, plugins[0], Path(a.folder))))
    elif a.cmd == "whole":
        print(f"{len(whole(home, Path(a.export), Path(a.folder), a.machine))} runs of LODGen")
    elif a.cmd == "compare":
        only = {f for e in home.record()["edits"] for f in e["files"]}
        diff = compare(Path(a.folders[0]), Path(a.folders[1]), only)
        for what, f in diff:
            print(f"FAULT {what}: {f}")
        print(f"compared: {len(diff)} files differ")
        return 1 if diff else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
