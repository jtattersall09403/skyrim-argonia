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
number and that no stage of the rebuild makes (STORES, and docs/design/world-origin.md): the one constant
(`newworld/sources/world_origin.json`, read by frame.py, from which the database and everything drawn from map
pixels follow), the fixed base ground's origin fields and cell keys, the held-ground and patch sources, every
drafted place's files and the owner's studio saves, notes and autosaves. Every stage after the base reads those and
is made stale by them, so the rebuild makes its output again; seeds, identities, sort keys and band thresholds read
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
                "mx": self.dx // 2, "my": self.dy // 2}[kind]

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


def m_land(e, d, path):             # plugin/land/manifest.json
    _grid(e, d["grid"], path + ".grid")
    mk = d.get("marker")
    if isinstance(mk, dict):
        e.num(mk["x"], "x", path + ".marker.x")
        e.num(mk["y"], "y", path + ".marker.y")
        _pair(e, mk.get("cell"), path + ".marker.cell", ("cx", "cy"))


def m_texcheck(e, d, path):         # plugin/tex/check.json: where each worst case lies, [cx, cy(, k)]
    for k, v in d.items():
        if k.endswith("_at") or k.endswith("_at_cell"):
            _pair(e, v, f"{path}.{k}", ("cx", "cy"))


def m_cells(e, d, path):            # plugin/cells.json: "cx,cy" -> the cell's water and region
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
POS_KEYS = {"pos", "arrival", "points", "outline", "polygon", "line", "anchor", "to"}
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


@dataclass(frozen=True)
class Store:
    name: str
    root: str          # "out" (a build's out/newworld), "repo", "autosave" (the studio's out/places/autosave)
    glob: str
    mover: object
    jsonl: bool = False
    rows: str = ""     # a row-sharded folder whose shard names move with their rows ("cy" or "")
    how: str = ""


STORES = (
    Store("terrain build", "out", "terrain/build.json", m_build, how="origin_world_x, origin_world_y (units)"),
    Store("landcover legend", "out", "landcover/legend.json", m_legend, how="origin_world (units)"),
    Store("land manifest", "out", "plugin/land/manifest.json", m_land,
          how="grid origin (units), cx0/cx1/cy_top/cy_bottom, the start marker; shards renamed by row"),
    Store("land rows", "out", "plugin/land", None, rows="cy", how="cy+NNN.bin renamed, bytes kept"),
    Store("paint rows", "out", "plugin/tex", None, rows="cy", how="cy+NNN.bin/.json renamed, bytes kept"),
    Store("paint check", "out", "plugin/tex/check.json", m_texcheck, how="each *_at cell"),
    Store("cells", "out", "plugin/cells.json", m_cells, how='"cx,cy" keys'),
    Store("scope", "out", "scope_cells.json", m_mapcell_list, how="[mx, my] map cells"),
    Store("margin", "out", "margin_cells.json", m_mapcell_list, how="[mx, my] map cells"),
    Store("regions by cell", "out", "cell_region.json", m_mapcell_keys, how='"mx,my" keys'),
    Store("flow cells", "out", "water_flow_cells.json", m_flow, how="cell [cx, cy]"),
    Store("the origin", "repo", "newworld/sources/world_origin.json", m_origin, how="shift_cells += (dx, dy)"),
    Store("held ground", "repo", "newworld/sources/terrain_held.json", m_held, how="each place's cells"),
    Store("ground patches", "repo", "newworld/sources/ground_patches.jsonl", m_cellrow, jsonl=True, how="cell"),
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
# Made again by the rebuild or the place builds from the stores above, never moved (docs/design/world-origin.md):
# the database (frame.py), every stage after the base, out/places bundles, shards and plans, the held-ground cache,
# the Atlas, the story explorer and the LOD.


def roots(a) -> dict:
    return {"out": Path(a.out), "repo": Path(a.repo), "autosave": Path(a.autosave) if a.autosave else None}


def files(st: Store, rt: dict) -> list[Path]:
    base = rt[st.root]
    if base is None or not base.exists():
        return []
    if st.rows:
        return []
    if any(c in st.glob for c in "*?["):
        return sorted(p for p in base.glob(st.glob) if p.is_file())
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
    return e


def row_files(st: Store, rt: dict) -> list[Path]:
    d = rt[st.root] / st.glob
    return sorted(p for p in d.glob("cy*") if re.match(r"cy[+-]\d{3}\.", p.name)) if d.is_dir() else []


def row_name(name: str, dy: int) -> str:
    return f"cy{int(name[2:6]) + dy:+04d}{name[6:]}"


def plan(rt: dict, shift: Shift):
    """[(store, path, Edits | None, new_name | None)]: everything one move changes, read, nothing written."""
    out = []
    for st in STORES:
        if st.rows:
            for p in row_files(st, rt):
                out.append((st, p, None, row_name(p.name, shift.dy)))
            continue
        for p in files(st, rt):
            text = p.read_text(encoding="utf-8")
            e = edits_of(st, text, shift, str(p.relative_to(rt[st.root])))
            out.append((st, p, e, None))
    # the shard lists in the row folders' manifests name the rows
    for mf in ("plugin/land/manifest.json", "plugin/tex/manifest.json"):
        p = rt["out"] / mf
        if p.is_file():
            text = p.read_text(encoding="utf-8")
            e = next((x[2] for x in out if x[1] == p), None)
            if e is None:
                e = Edits(shift)
                out.append((Store("paint manifest", "out", mf, None), p, e, None))
            for m in re.finditer(r'"(cy[+-]\d{3}\.[a-z]+)"', text):
                e.items.append((m.start(1), m.end(1), m.group(1), row_name(m.group(1), shift.dy), "name", mf + ".shards"))
    return out


def apply(rt: dict, shift: Shift) -> dict:
    """Rewrite every store in place (each file written whole, then renamed into place; a row folder's shards
    renamed in an order that never overwrites). Returns counts."""
    n = {"files": 0, "numbers": 0, "renamed": 0}
    todo = plan(rt, shift)
    for st, p, e, new in todo:
        if e is not None and e.items:
            text = p.read_text(encoding="utf-8")
            tmp = p.with_name(p.name + ".origin-tmp")
            tmp.write_text(e.apply(text), encoding="utf-8")
            os.replace(tmp, p)
            n["files"] += 1
            n["numbers"] += len(e.items)
    moves = [(p, p.with_name(new)) for st, p, e, new in todo if new]
    for p, q in moves:                      # two steps, so a row never lands on one not yet moved
        os.replace(p, p.with_name(q.name + ".origin-tmp"))
    for p, q in moves:
        os.replace(p.with_name(q.name + ".origin-tmp"), q)
        n["renamed"] += 1
    return n


def dump(rt: dict) -> dict:
    """{file: {"sha": ..., "values": [[path, kind, text], ...]}} of every store: the positions and cell numbers a
    move would change (read with a zero move), every file's digest, and every row shard's digest by name."""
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


def box_check(rt: dict, box=(-1_100_000, -300_000)) -> list[str]:
    """While the world lies wholly south of y = -300,000 (as the map's frame puts it), any number in that band is a
    world y and nothing else is: every such number the stores hold must be one the move changes as a y, and every y
    it changes must be one. The cross-check of the movers' field rules against the data as it stands."""
    zero = Shift(0, 0)
    bad = []

    def inband(text):
        return {m.start(2) for m in re.finditer(r'("(?:[^"\\]|\\.)*")|(-\d{6,7}(?:\.\d+)?)(?![\w.])', text)
                if m.group(2) and box[0] <= float(m.group(2)) <= box[1]}
    covered = set()
    for st, p, e, new in plan(rt, zero):
        covered.add(p.resolve())
        if e is None:
            continue
        text = p.read_text(encoding="utf-8")
        moved = {s for s, _, _, _, k, _ in e.items if k in ("x", "y")}
        moved_y = {s for s, _, _, _, k, _ in e.items if k == "y"}
        rel = f"{st.root}:{p.relative_to(rt[st.root])}"
        held = inband(text)
        for s in sorted(held - moved)[:3]:
            bad.append(f"{rel}: {text[s:s + 12]} at {s} is a world y the move leaves")
        for s in sorted(moved_y - held)[:3]:
            bad.append(f"{rel}: {text[s:s + 12]} at {s} is moved as a y but lies outside the world")
    # a file no store covers, where the move's own sources and the studio keep their files, holds no world y
    for base in (rt["repo"] / "newworld/places", rt["repo"] / "newworld/sources", rt["autosave"]):
        for p in sorted(base.rglob("*.json*")) if base is not None and base.exists() else []:
            if p.resolve() in covered or p.suffix not in (".json", ".jsonl"):
                continue
            if p.name in UNMOVED:
                continue
            if inband(p.read_text(encoding="utf-8")):
                bad.append(f"{p}: holds world positions and no store moves it")
    return bad


# files that hold world positions in words or as a record of the past, which a move leaves as they were written
UNMOVED = {"timelog.jsonl"}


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


def tree_digest(rt: dict) -> dict:
    """{root:relpath: sha256} of every file the stores cover (for the round trip)."""
    zero = Shift(0, 0)
    return {f"{st.root}:{p.relative_to(rt[st.root])}": hashlib.sha256(p.read_bytes()).hexdigest()
            for st, p, e, new in plan(rt, zero)}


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
    main = {REPO / "out/newworld", REPO, REPO / "out/places/autosave"}
    import subprocess
    git = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         capture_output=True, text=True)
    if git.returncode == 0 and git.stdout.strip():
        common = Path(git.stdout.strip()).parent
        main |= {common / "out/newworld", common, common / "out/places/autosave"}
    return any(v is not None and v.resolve() in {m.resolve() for m in main if m.exists()} for v in rt.values())


def prove(rt: dict, shift: Shift, scratch: Path) -> int:
    """Copy the stores to `scratch`, move them by `shift`, prove the move, move them back, prove the round trip."""
    if scratch.exists():
        shutil.rmtree(scratch)
    zero = Shift(0, 0)
    copy = {}
    for k, base in rt.items():
        copy[k] = scratch / k if base is not None else None
    for st, p, e, new in plan(rt, zero):
        q = copy[st.root] / p.relative_to(rt[st.root])
        q.parent.mkdir(parents=True, exist_ok=True)
        if not q.exists():
            shutil.copyfile(p, q)
    box = box_check(copy)
    print("field rules against the data: every world y is moved, nothing else" if not box else
          f"field rules against the data: {len(box)} faults")
    for b in box[:20]:
        print("  FAULT", b)
    before, digests = dump(copy), tree_digest(copy)
    n = apply(copy, shift)
    after = dump(copy)
    bad = compare(before, after, shift)
    values = sum(len(v.get("values", [])) for v in before.values())
    print(f"moved by ({shift.dx}, {shift.dy}) cells: {n['files']} files rewritten, {n['numbers']} numbers and keys, "
          f"{n['renamed']} row shards renamed; {len(before)} files, {values} positions and cell numbers dumped")
    for b in bad[:20]:
        print("  FAULT", b)
    print(("every difference is the offset, and nothing else differs" if not bad else f"{len(bad)} faults"))
    apply(copy, shift.inverse())
    back = tree_digest(copy)
    trip = [k for k in digests if digests[k] != back.get(k)] + sorted(set(back) - set(digests))
    print("round trip: byte-identical" if not trip else f"round trip: {len(trip)} files differ: {trip[:5]}")
    shutil.rmtree(scratch)
    return 1 if bad or trip or box else 0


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


def compare_builds(a: Path, b: Path, shift: Shift, skip=("rebuild/", "verify/", "cut.json", "holds.json")) -> dict:
    """Two builds of one world, `b` made from `a`'s stores moved by `shift`: every file of `a` is in `b` under its
    moved name, every binary file is byte-identical, and in every JSON file every number is the same or differs by
    exactly the offset (a world x or y, a cell, a map cell), every "x,y" key is the same or moved, and nothing else
    differs. Returns {"files", "same", "faults": [...], "moved": {path pattern: count}}."""
    offsets = {shift.by(k): k for k in ("x", "y", "cx", "cy", "mx", "my")}
    res = {"files": 0, "same_bytes": 0, "faults": [], "moved": {}, "numbers": 0, "stamps": 0}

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
            if k is None:
                res["faults"].append(f"{rel}: {path} {u} -> {v} (by {d})")
            else:
                note(path, k)
        elif u != v:
            res["faults"].append(f"{rel}: {path} {str(u)[:60]!r} -> {str(v)[:60]!r}")

    def stamp(path: str) -> bool:     # a stage's key, a time: they name the code and the clock, not the content
        last = path.rsplit(".", 1)[-1]
        return last == "key" or last.endswith("_key") or last == "seconds" or ".times." in path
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
        if not p.is_file() or any(rel.startswith(s) for s in skip) or p.name == "key.txt" or p.suffix == ".key":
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
        sa, sb = list(E.subrecords(x.data)), list(E.subrecords(y.data))
        if [s for s, _ in sa] != [s for s, _ in sb]:
            res["faults"].append(f"{key[0].decode()} {key[1]:08X}: subrecords differ")
            continue
        for (sig, p0), (_, p1) in zip(sa, sb):
            if p0 == p1:
                continue
            name = f"{key[0].decode()}.{sig.decode()}"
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
    for c in ("dump", "apply", "prove", "extent", "stores"):
        s = sub.add_parser(c)
        if c in ("apply", "prove", "extent"):
            s.add_argument("dx", type=int)
            s.add_argument("dy", type=int)
        if c != "stores":
            s.add_argument("--out", default=str(REPO / "out/newworld"), help="a build's out/newworld")
            s.add_argument("--repo", default=str(REPO), help="the tree holding newworld/sources and newworld/places")
            s.add_argument("--autosave", default=None, help="the studio's out/places/autosave")
        if c == "apply":
            s.add_argument("--the-owner-said-go", action="store_true")
        if c == "prove":
            s.add_argument("--scratch", required=True)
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
    print(json.dumps(apply(rt, shift)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
