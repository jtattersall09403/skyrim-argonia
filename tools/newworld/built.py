"""What of the world is built, unit by unit, and the record that holds it so (the skill world-build).

What has been built stays built, and a change is an edit (owner, 2026-12-26). LAYERS names every built layer of the
world and where its output lies. A layer is made of units: a cell for most, a road for the kit roads' models. The
record `out/newworld/built/<layer>.json` holds the digest of every unit and of the files beside them; the pin
`newworld/sources/built_world.json` (committed) holds each record's own digest and the edit that last moved it.

    python3 -m tools.newworld.built check            # exit 1 where a built layer is not as its record holds it
    python3 -m tools.newworld.built accept --first   # the first record of a layer that has none; never a second

Only tools/newworld/edit.py changes a built layer: it says which cells or roads it edits, runs the layers' tools, and
`keep_outside` puts back every unit outside the edit as it was, byte for byte. Nothing else decides that a layer is made.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PIN = "newworld/sources/built_world.json"
RECORDS = "built"                           # under out/newworld/
BUCKET = "s3://argonia-private-050977237313/nw/built"
LAID_EDITS = "built/edit_rows.jsonl"         # the rows of placed_edits.jsonl the world holds
LAID_CREATURES = "built/ecology_rows.jsonl"  # the rows of ecology_patches.jsonl the world holds
UNITS = 4096.0
LAND_CELL, TEX_CELL = 4360, 4 * 1452        # bytes of a cell in a row of the ground, of the paint
# reports a check writes, and records of what a tool read: no part of what is built
NOT_BUILT = ("check.json", "edits_check.json", "critter_audit.json", "rows.json")


class Clash(ValueError):
    """What the edit made and what was built cannot stand together."""


@dataclass(frozen=True)
class Part:
    """One folder or file of a layer. `kind`: lines (a file of rows a cell row), row (one file of rows), bytes (a cell row as
    fixed cells of `size` bytes, a row absent where nothing differs from `base`), heights (a grid of land vertices),
    mesh (the walking mesh, gzipped rows), roads (a folder a road). `ring`: how far past the edit's own cells the tool
    may truly reach (a normal reads the next cell's vertices, a seam the cells two out)."""
    path: str
    kind: str
    size: int = 0
    base: tuple = ()
    ring: int = 0


@dataclass(frozen=True)
class Layer:
    name: str
    parts: tuple
    whole: bool = False      # its units cannot be mixed from two makings: a unit moved outside the edit refuses the edit


def _lines(p: str, ring: int = 0) -> Part:
    return Part(p, "lines", ring=ring)


LAYERS: dict[str, Layer] = {x.name: x for x in (
    Layer("road-lines", (Part("roads/read/road.npy", "heights", ring=1), Part("roads/read/roadcls.npy", "heights", ring=1),
                         Part("roads/read/flags.npy", "heights", ring=1))),
    Layer("relief-layer", (Part("relief/delta.npy", "heights", ring=1),)),
    Layer("road-levels", (Part("roadkit/ground_patches.jsonl", "row", ring=1),)),
    Layer("ground-patch", (Part("plugin/patch/land", "bytes", LAND_CELL, ("plugin/land",), ring=1),)),
    Layer("flora-patch", (_lines("plugin/patch/flora"),)),
    Layer("edits", (_lines("plugin/refs/flora"),)),
    Layer("signposts", (_lines("plugin/refs/signs"),)),
    Layer("caches", (_lines("plugin/refs/caches"),)),
    Layer("road-pieces", (_lines("plugin/refs/roads"),)),
    Layer("road-kit", (_lines("plugin/refs/roadkit"), Part("roadkit", "roads"))),
    Layer("road-verge", (_lines("plugin/refs/roadverge"),)),
    Layer("relief-paint", (Part("plugin/patch/relief-tex", "bytes", TEX_CELL, ("plugin/tex",), ring=1),)),
    Layer("road-paint", (Part("plugin/patch/tex", "bytes", TEX_CELL, ("plugin/patch/relief-tex", "plugin/tex"), ring=1),)),
    Layer("mist", (_lines("plugin/refs/mist"), _lines("plugin/refs/shore"))),
    Layer("navmesh", (Part("plugin/navmesh/navm", "mesh", ring=2),), whole=True),
    Layer("ecology-patch", (_lines("plugin/ecology"), _lines("plugin/ecology/critters"), _lines("plugin/ecology/harvest"),
                            _lines("plugin/ecology/landing"))),
    Layer("dressing", (_lines("plugin/dressing"),)),
)}


@dataclass
class Area:
    """What an edit names: cells, and roads where the layer is a road's."""
    cells: set = field(default_factory=set)
    roads: set = field(default_factory=set)

    def holds(self, unit: str, ring: int = 0) -> bool:
        if unit.startswith("road:"):
            return unit[5:] in self.roads
        x, y = (int(v) for v in unit.split(","))
        if not ring:
            return (x, y) in self.cells
        return any((x + i, y + j) in self.cells for i in range(-ring, ring + 1) for j in range(-ring, ring + 1))


# ---- reading units -------------------------------------------------------------------------------------------------

_CELL = re.compile(r'"cell":\s*\[\s*(-?\d+),\s*(-?\d+)\]')
_XY = re.compile(r'"x":\s*(-?[\d.eE+-]+),\s*"y":\s*(-?[\d.eE+-]+)')


def cell_of(line: str) -> str:
    m = _CELL.search(line)
    if m:
        return f"{m[1]},{m[2]}"
    m = _XY.search(line)
    if not m:
        raise Clash(f"a row with no cell and no place: {line[:120]}")
    return f"{int(float(m[1]) // UNITS)},{int(float(m[2]) // UNITS)}"


def _h(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:16]


def grid(out: Path) -> dict:
    return json.loads((out / "plugin/land/manifest.json").read_text())["grid"]


def rows_by_cell(lines: list[str]) -> dict[str, list[str]]:
    got: dict[str, list[str]] = {}
    for ln in lines:
        if ln.strip():
            got.setdefault(cell_of(ln), []).append(ln)
    return got


def shard_files(d: Path, p: Part) -> list[Path]:
    if p.kind == "lines":
        return sorted(d.glob("cy*.jsonl"))
    if p.kind == "bytes":
        return sorted(d.glob("cy*.bin"))
    if p.kind == "mesh":
        return sorted(d.glob("cy*.jsonl.gz"))
    return [d] if d.is_file() else []


def _road_unit(d: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(x for x in (d / "ProjectDraft").rglob("*") if x.is_file()):
        h.update(str(f.relative_to(d)).encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()[:16]


def _file_units(f: Path, p: Part, g: dict) -> dict[str, str]:
    """{unit: digest} of one file."""
    if p.kind in ("lines", "row"):
        return {c: _h("\n".join(ls).encode()) for c, ls in rows_by_cell(f.read_text(encoding="utf-8").splitlines()).items()}
    if p.kind == "mesh":
        got = {}
        for ln in gzip.decompress(f.read_bytes()).decode().splitlines():
            r = json.loads(ln)
            got[f"{r['x']},{r['y']}"] = _h(ln.encode())
        return got
    if p.kind == "bytes":
        b, cy = f.read_bytes(), int(f.stem[2:])
        return {f"{g['cx0'] + i},{cy}": _h(b[i * p.size:(i + 1) * p.size]) for i in range(len(b) // p.size)}
    raise ValueError(p.kind)


def _height_units(f: Path, g: dict) -> dict[str, str]:
    import numpy as np
    a = np.load(f, mmap_mode="r")
    got = {}
    for cy in range(g["cy_bottom"], g["cy_top"] + 1):
        n = (g["cy_top"] - cy) * 32
        band = np.asarray(a[n:n + 33])
        for i in range(g["cells_x"]):
            c = band[:, i * 32:i * 32 + 33]
            if c.any():
                got[f"{g['cx0'] + i},{cy}"] = _h(np.ascontiguousarray(c).tobytes())
    return got


def beside(layer: Layer, out: Path) -> dict[str, Path]:
    """The files beside a layer's units (its base records, its manifest): held whole."""
    got = {k: out / k for k in ("built/road_lines.json", "roads/read/cells.json") if layer.name == "road-lines" and (out / k).exists()}
    for p in layer.parts:
        d = out / p.path
        if p.kind in ("lines", "bytes") and d.is_dir():
            got.update({f"{p.path}/{f.name}": f for f in sorted(d.iterdir())
                        if f.is_file() and f.suffix == ".json" and f.name not in NOT_BUILT})
        if p.kind == "mesh":
            got.update({f"plugin/navmesh/{n}": d.parent / n for n in ("navi.json",) if (d.parent / n).exists()})
    return got


class Cache:
    """Each file's units kept under its size, inode and times, so a check reads only what was touched."""
    def __init__(self, out: Path):
        self.p = out / RECORDS / "units.cache.json"
        try:
            self.d = json.loads(self.p.read_text())
        except (OSError, ValueError):
            self.d = {}
        self.new: dict = {}

    def get(self, key: str, files: list[Path], fn):
        h = hashlib.sha256()
        for f in files:
            s = f.stat()
            h.update(f"{f}|{s.st_ino}|{s.st_size}|{s.st_mtime_ns}|{s.st_ctime_ns}\n".encode())
        k = h.hexdigest()[:24]
        old = self.d.get(key)
        v = old[1] if old and old[0] == k else fn()
        self.new[key] = [k, v]
        return v

    def save(self) -> None:
        self.p.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.p.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps({**self.d, **self.new}))
        os.replace(tmp, self.p)


def units(name: str, out: Path, cache: Cache | None = None) -> dict:
    """{"units": {part path: {unit: digest}}, "files": {file: digest}} of a layer as it stands on disk."""
    layer, got = LAYERS[name], {"units": {}, "files": {}}
    g = grid(out) if any(p.kind in ("bytes", "heights") for p in layer.parts) else {}

    def held(key, files, fn):
        return cache.get(key, files, fn) if cache else fn()
    for p in layer.parts:
        d, u = out / p.path, {}
        if p.kind == "heights":
            u = held(p.path, [d], lambda: _height_units(d, g)) if d.exists() else {}
        elif p.kind == "roads":
            for r in sorted(x for x in d.iterdir() if (x / "ProjectDraft").is_dir()) if d.is_dir() else []:
                u[f"road:{r.name}"] = held(f"{p.path}/{r.name}", sorted(x for x in (r / "ProjectDraft").rglob("*") if x.is_file()),
                                           lambda r=r: _road_unit(r))
        else:
            files = shard_files(d, p)
            with ThreadPoolExecutor(2) as ex:
                for part in ex.map(lambda f: held(f"{p.path}/{f.name}", [f], lambda: _file_units(f, p, g)), files):
                    u.update(part)
        got["units"][p.path] = u
    for k, f in beside(layer, out).items():
        got["files"][k] = held(k, [f], lambda f=f: _h(f.read_bytes()))
    return got


# ---- the record ----------------------------------------------------------------------------------------------------

def record_path(name: str, out: Path) -> Path:
    return out / RECORDS / f"{name}.json"


def digest(doc: dict) -> str:
    return _h(json.dumps({k: doc[k] for k in ("units", "files")}, sort_keys=True).encode())


def read(name: str, out: Path) -> dict | None:
    try:
        return json.loads(record_path(name, out).read_text())
    except (OSError, ValueError):
        return None


def pin(repo: Path) -> dict:
    p = repo / PIN
    return json.loads(p.read_text())["layers"] if p.exists() else {}


def write(name: str, out: Path, doc: dict, edit: str) -> None:
    p = record_path(name, out)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({"layer": name, "edit": edit, **doc}, sort_keys=True))
    os.replace(tmp, p)


def write_pin(repo: Path, out: Path, names, edit: str) -> None:
    layers = pin(repo)
    for n in names:
        doc = read(n, out)
        layers[n] = {"digest": digest(doc), "units": sum(len(u) for u in doc["units"].values()), "edit": edit}
    p = repo / PIN
    p.write_text(json.dumps({"about": "The world as built: the digest of each built layer's record (tools/newworld/built.py) and the "
                                      "edit that last changed it. Written only by tools/newworld/edit.py.",
                             "layers": dict(sorted(layers.items()))}, indent=1) + "\n")


def moved(was: dict, now: dict) -> dict[str, list[str]]:
    """{part or file: the units that differ}."""
    got = {}
    for p in sorted(set(was["units"]) | set(now["units"])):
        a, b = was["units"].get(p, {}), now["units"].get(p, {})
        d = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
        if d:
            got[p] = d
    for f in sorted(set(was["files"]) | set(now["files"])):
        if was["files"].get(f) != now["files"].get(f):
            got[f] = ["the file"]
    return got


def fault(name: str, out: Path, repo: Path, cache: Cache | None = None) -> str | None:
    """Why a built layer is not as its record holds it, or None."""
    rec, held = read(name, out), pin(repo).get(name)
    if rec is None:
        return "it has no record" + (f", and the pin says it was built (edit {held['edit']}): bring the record back from the bucket" if held else "")
    if held and digest(rec) != held["digest"]:
        return f"its record is not the one {PIN} holds (edit {held['edit']})"
    m = moved(rec, units(name, out, cache))
    if not m:
        return None
    part, us = next(iter(m.items()))
    return (f"{sum(map(len, m.values()))} units are not as built, with no edit asked for: {part}: {', '.join(us[:6])}"
            + (" and more" if len(us) > 6 or len(m) > 1 else ""))


def check(out: Path, repo: Path, names=None, log=print) -> list[str]:
    cache, bad = Cache(out), []
    for n in names or LAYERS:
        why = fault(n, out, repo, cache)
        if why:
            bad.append(f"{n}: {why}")
    cache.save()
    for b in bad:
        log(f"  FAIL {b}")
    log(f"built world: {len(names or LAYERS)} layers against their records: {'PASS' if not bad else 'FAIL'}")
    return bad


# ---- an edit's own part kept, everything else put back ---------------------------------------------------------------

def paths(name: str, out: Path) -> list[Path]:
    """What a layer's tool may write of the built layer: what a copy before the edit holds."""
    got = []
    for p in LAYERS[name].parts:
        d = out / p.path
        got.append(d.parent / "navi.json" if p.kind == "mesh" else d)
        if p.kind == "mesh":
            got += [d, d.parent / "build.json"]
    if name == "edits":
        got.append(out / LAID_EDITS)
    if name == "road-lines":
        got += [out / "built/road_lines.json", out / "roads/read/cells.json"]
    if name == "ground-patch":
        got.append(out / "built/ground_rows.jsonl")
    if name == "relief-layer":
        got += [out / "relief/manifest.json", out / "relief/roads.npz"]
    if name == "ecology-patch":
        got += [out / LAID_CREATURES, out / "ecology-cells.json", out / "ecology-places.json", out / "ecology-fids.json"]
    return got


def shipped(out: Path, road: str) -> set[Path]:
    """The folders a road's models are shipped from (roadkit.lay copies them out of its draft), each that road's alone."""
    root = Path(os.environ.get("ARGONIA_ROADS_DERIVED") or Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia/derived")) / "argonia-roads") / "meshes"
    f = out / "roadkit" / road / "ProjectDraft/bases.json"
    models = [b["model"].replace("\\", "/") for b in json.loads(f.read_text()).values()] if f.exists() else []
    return {root / Path(m).parent for m in models if len(Path(m).parts) > 2}


def copy_before(name: str, out: Path, to: Path, area: Area) -> None:
    for p in paths(name, out):
        dst = to / name / p.relative_to(out)
        if name == "road-kit" and p == out / "roadkit":       # a road's folder is large: only the edited ones can move
            for r in sorted(area.roads):
                if (p / r).is_dir():
                    shutil.copytree(p / r, dst / r, dirs_exist_ok=True)
                for i, d in enumerate(sorted(shipped(out, r))):
                    if d.is_dir():
                        shutil.copytree(d, to / name / "shipped" / r / str(i), dirs_exist_ok=True)
        elif p.is_dir():
            shutil.copytree(p, dst, dirs_exist_ok=True)
        elif p.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)


def put_back(name: str, out: Path, frm: Path, area: Area) -> None:
    """The layer whole, as it was before the edit."""
    for p in paths(name, out):
        src = frm / name / p.relative_to(out)
        if name == "road-kit" and p == out / "roadkit":
            for r in sorted(area.roads):
                for d in shipped(out, r):
                    shutil.rmtree(d, ignore_errors=True)
                shutil.rmtree(p / r, ignore_errors=True)
                if (src / r).is_dir():
                    shutil.copytree(src / r, p / r)
                for i, d in enumerate(sorted(shipped(out, r))):
                    if (frm / name / "shipped" / r / str(i)).is_dir():
                        shutil.copytree(frm / name / "shipped" / r / str(i), d)
            continue
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
        if src.is_dir():
            shutil.copytree(src, p)
        elif src.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, p)


def _atomic(p: Path, data: bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, p)


def _road_of(ln: str) -> str | None:
    m = re.search(r'"road":\s*"([^"]+)"', ln)
    return m[1] if m else None


def mix_lines(old: list[str], new: list[str], inside) -> list[str]:
    """The rows of one file: those outside the edit as they were and where they were, the edit's own as made, each
    cell's together where that cell's first row stood."""
    b, got, put = rows_by_cell(new), [], set()
    for ln in old:
        if not ln.strip():
            continue
        c = cell_of(ln)
        if not inside(c):
            got.append(ln)
        elif c not in put:
            put.add(c)
            got += b.get(c, [])
    return got + [ln for c, ls in b.items() if inside(c) and c not in put for ln in ls]


def _mix_road_lines(old: list[str], new: list[str], roads: set) -> list[str]:
    """The rows of one file of roads: every other road's as they were and where they were, an edited road's own as made, in
    the places its rows there had, any more of them at the end."""
    fresh: dict[tuple, list[str]] = {}
    for ln in new:
        if ln.strip() and _road_of(ln) in roads:
            fresh.setdefault((_road_of(ln), cell_of(ln)), []).append(ln)
    got = []
    for ln in old:
        if not ln.strip():
            continue
        if _road_of(ln) not in roads:
            got.append(ln)
        else:
            mine = fresh.get((_road_of(ln), cell_of(ln)))
            got += [mine.pop(0)] if mine else []
    return got + [ln for ls in fresh.values() for ln in ls]


_ID = ("ref", "key", "name", "edid", "id")


def union(old, new):
    """Two makings' list of records as one: the old one's kept as they were, the new one's own added."""
    if not (isinstance(old, list) and isinstance(new, list)) or not all(isinstance(x, dict) for x in [*old, *new]):
        return new
    k = next((i for i in _ID if all(i in x for x in [*old, *new])), None)
    if k is None:
        return new
    have = {x[k] for x in old}
    return old + [x for x in new if x[k] not in have]


def _mix_beside(name: str, p: Part, was: Path, d: Path, area: Area) -> None:
    """The files beside the units, true of the mixed layer: base records of both, lists of cells of each side."""
    def inside(c):
        return area.holds(f"{int(c[0])},{int(c[1])}", p.ring)
    h, n = hashlib.sha256(), 0
    for f in shard_files(d, p):
        b = f.read_bytes()
        h.update(b)
        n += b.count(b"\n") if p.kind == "lines" else 0
    for f in sorted(d.glob("*.json")):
        o = was / f.name
        if f.name in NOT_BUILT or not o.exists():
            continue
        new, old = json.loads(f.read_text()), json.loads(o.read_text())
        if not (isinstance(new, dict) and isinstance(old, dict)):
            continue
        if f.name == "counts.json":
            a, b = old.get("cells", old), new.get("cells", new)
            c = {k: (b if area.holds(k, p.ring) else a).get(k) for k in a.keys() | b.keys() if "," in k}
            c = {k: v for k, v in sorted(c.items()) if v is not None}
            new = {**new, "cells": c} if "cells" in new else c
        elif f.name == "clear.json":            # the plants each road has cleared: {"roads": {road: [plant]}, "rows": {plant: row}}
            roads = {**{k: v for k, v in old["roads"].items() if k not in area.roads}, **{k: v for k, v in new["roads"].items() if k in area.roads}}
            row_of = {**new["rows"], **old["rows"]}
            new = {**new, "roads": dict(sorted(roads.items())), "rows": {i: row_of[i] for v in roads.values() for i in v}}
        elif f.name == "manifest.json":
            for k in ("cells", "quadrants", "cannot"):
                if isinstance(new.get(k), list) and isinstance(old.get(k), list) and all(isinstance(c, list) for c in new[k] + old[k]):
                    new[k] = sorted([c for c in old[k] if not inside(c)] + [c for c in new[k] if inside(c)])
            if "shards" in new and isinstance(new["shards"], list):
                new["shards"] = sorted(x.name for x in shard_files(d, p))
            if "shard_sha256" in new:
                new["shard_sha256"] = h.hexdigest()[:len(new["shard_sha256"])]
            if isinstance(new.get("refs"), int):
                new["refs"] = n
        else:
            new = {k: union(old.get(k), v) for k, v in new.items()}
        _atomic(f, o.read_bytes() if new == old else json.dumps(new, indent=1).encode())


def keep_outside(name: str, out: Path, before: Path, area: Area) -> dict[str, list[str]]:
    """After the layer's tool has run: every unit outside the edit is what it was before it. {part: the units put back}."""
    layer, rec = LAYERS[name], read(name, out)
    m = moved(rec, units(name, out))
    back: dict[str, list[str]] = {}
    g = grid(out) if any(p.kind in ("bytes", "heights") for p in layer.parts) else {}
    for p in layer.parts:
        d, was = out / p.path, before / name / p.path
        by_road = p.kind == "lines" and name in ("road-pieces", "road-kit", "road-verge") and bool(area.roads)
        away = [u for u in m.get(p.path, []) if by_road or not area.holds(u, p.ring)]
        if by_road:
            back_now = 0
            for fn in sorted({f.name for x in (d, was) for f in shard_files(x, p)}):
                o, n = ((x / fn).read_text(encoding="utf-8").splitlines() if (x / fn).exists() else [] for x in (was, d))
                got = _mix_road_lines(o, n, area.roads)
                if [x for x in n if x.strip()] != got:
                    back_now += 1
                    _atomic(d / fn, ("\n".join(got) + "\n").encode()) if got else (d / fn).unlink(missing_ok=True)
            if back_now:
                back[p.path] = [f"{back_now} rows of cells"]
                _mix_beside(name, p, was, d, area)
            continue
        if not away:
            continue
        if layer.whole:
            raise Clash(f"{name}: {len(away)} cells outside the edit came out different ({', '.join(away[:6])}): what they are "
                        "made from changed outside the cells named. Name those cells too, or take that change back")
        back[p.path] = away
        if p.kind == "heights":
            import numpy as np
            a, o = np.load(d), np.load(was, mmap_mode="r")
            keep = np.zeros(a.shape, bool)
            for x, y in area.cells:
                n, w = (g["cy_top"] - y) * 32, (x - g["cx0"]) * 32
                keep[max(n, 0):max(n + 33, 0), max(w, 0):max(w + 33, 0)] = True
            np.save(d, np.where(keep, a, o))
        elif p.kind == "row":
            o, n = (x.read_text(encoding="utf-8").splitlines() if x.exists() else [] for x in (was, d))
            _atomic(d, ("\n".join(mix_lines(o, n, lambda c: area.holds(c, p.ring))) + "\n").encode())
        elif p.kind == "roads":
            raise Clash(f"{name}: a road's models outside the edit were made again: {', '.join(away[:6])}")
        elif p.kind == "lines":
            for cy in sorted({int(u.split(",")[1]) for u in away}):
                fn = next((f.name for x in (was, d) for f in shard_files(x, p) if int(f.name[2:].split(".")[0]) == cy), None)
                if fn is None:
                    continue
                o, n = ((x / fn).read_text(encoding="utf-8").splitlines() if (x / fn).exists() else [] for x in (was, d))
                got = mix_lines(o, n, lambda c: area.holds(c, p.ring))
                _atomic(d / fn, ("\n".join(got) + "\n" if got else "").encode())
            _mix_beside(name, p, was, d, area)
        else:                                # bytes: a row of cells absent is its base's
            def row(folder: Path, fn: str) -> bytes | None:
                return (folder / fn).read_bytes() if (folder / fn).exists() else None
            for cy in sorted({int(u.split(",")[1]) for u in away}):
                fn = f"cy{cy:+04d}.bin"
                o, n = row(was, fn), row(d, fn)
                under = next(b for b in (row(out / x, fn) for x in p.base) if b is not None)
                got = bytearray(o if o is not None else under)
                src = n if n is not None else under
                for i in range(len(got) // p.size):
                    if area.holds(f"{g['cx0'] + i},{cy}", p.ring):
                        got[i * p.size:(i + 1) * p.size] = src[i * p.size:(i + 1) * p.size]
                if o is None and bytes(got) == under:
                    (d / fn).unlink(missing_ok=True)
                else:
                    _atomic(d / fn, bytes(got))
            _mix_beside(name, p, was, d, area)
    left = [u for p in layer.parts for u in moved(rec, units(name, out)).get(p.path, [])
            if not area.holds(u, p.ring) and not (p.kind == "lines" and area.roads)]
    if left:
        raise Clash(f"{name}: {len(left)} units outside the edit are still not as built ({', '.join(left[:6])})")
    twice = ids_twice(layer, out)
    if twice:
        raise Clash(f"{name}: a form id given to two things, one inside the edit and one outside: {', '.join(twice[:4])}")
    return back


def keep_things(name: str, out: Path, was: Path, area: Area, ours) -> int:
    """Of a layer of things, only those the edit is about as its tool made them (`ours(row)`), every other as it stood in `was`,
    its neighbours in the same cell among them. The number of things the edit changed."""
    n = 0
    for p in LAYERS[name].parts:
        d, w = out / p.path, was / p.path
        for fn in sorted({f.name for x in (d, w) for f in shard_files(x, p)}):
            old, new = ([ln for ln in (x / fn).read_text(encoding="utf-8").splitlines() if ln.strip()] if (x / fn).exists() else [] for x in (w, d))
            if old == new:
                continue
            made = {json.loads(ln)["id"]: ln for ln in new}
            got, seen = [], set()
            for ln in old:
                o = json.loads(ln)
                seen.add(o["id"])
                m = made.get(o["id"])
                if ln != m and (ours(o) or m is not None and ours(json.loads(m))):
                    n += 1
                    got += [m] if m is not None else []
                else:
                    got.append(ln)
            for i, ln in made.items():
                if i not in seen and ours(json.loads(ln)):
                    n += 1
                    got.append(ln)
            if got != new:
                _atomic(d / fn, ("\n".join(got) + "\n" if got else "").encode())
        _mix_beside(name, p, w, d, area)
    twice = ids_twice(LAYERS[name], out)
    if twice:
        raise Clash(f"{name}: a form id given to two things: {', '.join(twice[:4])}")
    return n


def ids_twice(layer: Layer, out: Path) -> list[str]:
    seen, bad = set(), []
    for p in layer.parts:
        for f in shard_files(out / p.path, p) if p.kind == "lines" else []:
            for i in re.findall(r'"fid":\s*"([0-9A-Fa-f]+)"', f.read_text(encoding="utf-8")):
                bad += [i] if i in seen else []
                seen.add(i)
    return bad


def things_changed(name: str, out: Path, before: Path) -> str:
    """Of a layer of things: how many the edit took out, put in and changed where they stand, for whoever reads the edit."""
    def by_id(root: Path) -> dict:
        got: dict = {}
        for p in LAYERS[name].parts:
            for f in shard_files(root / p.path, p) if p.kind == "lines" else ():
                for ln in f.read_text(encoding="utf-8").splitlines():
                    if ln.strip():
                        m = re.search(r'"id":\s*"([^"]+)"', ln)
                        got.setdefault((p.path, m[1] if m else ln), []).append(ln)
        return got
    if not any(p.kind == "lines" for p in LAYERS[name].parts):
        return ""
    a, b = by_id(before / name), by_id(out)
    n = (len(a.keys() - b.keys()), len(b.keys() - a.keys()), sum(a[k] != b[k] for k in a.keys() & b.keys()))
    return "{} taken out, {} put in, {} changed".format(*n) if any(n) else ""


# ---- what stands on ground that moved ----------------------------------------------------------------------------------

def carry(name: str, out: Path, area: Area, was, now, g: dict) -> int:
    """Every thing of a layer inside the edit carried up or down with the ground at its spot; its number. `was` and `now`: the
    land's heights in units on its grid. A thing over water (its ground was under the water level) stays: it stands by the surface."""
    def at(a, x: float, y: float) -> float:
        c, r = x / 128.0 - g["origin_x"] / 128.0, g["origin_y"] / 128.0 - y / 128.0
        i, j = min(max(int(r), 0), a.shape[0] - 2), min(max(int(c), 0), a.shape[1] - 2)
        fr, fc = r - i, c - j
        return float(a[i, j] * (1 - fr) * (1 - fc) + a[i, j + 1] * (1 - fr) * fc + a[i + 1, j] * fr * (1 - fc) + a[i + 1, j + 1] * fr * fc)
    n = 0
    for p in LAYERS[name].parts:
        for f in shard_files(out / p.path, p) if p.kind == "lines" else ():
            if not any(y == int(f.stem[2:]) for _, y in area.cells):
                continue
            got, hit = [], 0
            for ln in f.read_text(encoding="utf-8").splitlines():
                if ln.strip() and area.holds(cell_of(ln)):
                    o = json.loads(ln)
                    x, y = o["x"], o["y"]
                    z0 = at(was, x, y)
                    dz = at(now, x, y) - z0
                    if z0 >= 0 and abs(dz) >= 0.05:
                        o["z"] = round(o["z"] + dz, 3 if "pos" in o else 1)
                        if "pos" in o:
                            o["pos"][2] = round(o["pos"][2] + dz, 3)
                        if "ground" in o:
                            o["ground"] = round(o["ground"] + dz, 1)
                        ln, hit = json.dumps(o, separators=None if '": ' in ln else (",", ":")), hit + 1
                got.append(ln)
            if hit:
                _atomic(f, ("\n".join(got) + "\n").encode())
                n += hit
    return n


# ---- the faults that stand -------------------------------------------------------------------------------------------------

def fault_lines(lines: list[str]) -> list[str]:
    """The lines of a check's output that each name a fault, less its totals (a total moves with every other fault)."""
    return [ln.strip() for ln in lines if re.search(r"\bFAIL\b|fault:|FAULT", ln) and not re.search(r"\bFAIL$|: FAIL\b", ln.strip())]


def totals(lines: list[str]) -> list[str]:
    """The lines a check sums itself up by: where it names only the first of many faults, their number still tells a new one."""
    return [ln.strip() for ln in lines if re.search(r"\bFAIL$|: FAIL\b|\b\d+ faults?\b", ln.strip()) and not re.search(r"^\s*FAIL\b", ln)]


# ---- the bucket's copy ------------------------------------------------------------------------------------------------

def _bucket(name: str, dig: str) -> str:
    return f"{BUCKET}/{name}/{dig}.tar.zst"


def _members(name: str, out: Path) -> list[str]:
    got = [str(p.relative_to(out)) for p in paths(name, out) if p.exists() and p != out / "roadkit"]
    if name == "road-kit":        # of a road's folder, what is shipped and what its laying reads; never the kit's own workings
        got += [str(f.relative_to(out)) for d in sorted((out / "roadkit").iterdir()) if d.is_dir()
                for f in (d / "ProjectDraft", *sorted(d.glob("*.json"))) if f.exists()]
    return got


def store(out: Path, names=None, log=print) -> None:
    """Each layer kept in the bucket under its record's digest: a layer the bucket holds is not sent again."""
    sent = []
    for n in names or LAYERS:
        doc = read(n, out)
        if doc is None:
            continue
        url = _bucket(n, digest(doc))
        if subprocess.run(["aws", "s3", "ls", url], capture_output=True).returncode == 0:
            continue
        with tempfile.TemporaryDirectory(dir=out / RECORDS) as t:
            f = Path(t) / "layer.tar.zst"
            subprocess.run(["tar", "--zstd", "-cf", str(f), "-C", str(out), str(record_path(n, out).relative_to(out)), *_members(n, out)], check=True)
            subprocess.run(["aws", "s3", "cp", "--only-show-errors", str(f), url], check=True)
        sent.append(n)
    log(f"built world: the bucket holds every layer as recorded; sent now: {', '.join(sent) or 'none'}")


def fetch(out: Path, repo: Path, names, log=print) -> int:
    """Each named layer put back from the bucket as the pin holds it."""
    for n in names:
        held = pin(repo).get(n)
        if not held:
            log(f"{n}: the pin holds no such layer")
            return 1
        (out / RECORDS).mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out / RECORDS) as t:
            f = Path(t) / "layer.tar.zst"
            subprocess.run(["aws", "s3", "cp", "--only-show-errors", _bucket(n, held["digest"]), str(f)], check=True)
            subprocess.run(["tar", "--zstd", "-xf", str(f), "-C", t], check=True)
            f.unlink()
            for p in LAYERS[n].parts:            # rows of cells the kept layer does not hold go
                for old in shard_files(out / p.path, p) if (out / p.path).is_dir() and p.kind != "roads" else []:
                    old.unlink()
            shutil.copytree(t, out, dirs_exist_ok=True)
    return 1 if check(out, repo, names, log) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("check", "accept", "store", "fetch"))
    ap.add_argument("--first", action="store_true", help="the first record of each layer that has none")
    ap.add_argument("--out", type=Path, default=REPO / "out/newworld")
    ap.add_argument("--repo", type=Path, default=REPO)
    ap.add_argument("layers", nargs="*")
    a = ap.parse_intermixed_args(argv)
    if a.cmd == "check":
        if not (a.out / "plugin/land/manifest.json").exists():
            print("built world: no world is built in this tree: nothing to check")
            return 0
        return 1 if check(a.out, a.repo, a.layers or None) else 0
    if a.cmd == "store":
        store(a.out, a.layers or None)
        return 0
    if a.cmd == "fetch":
        if not a.layers:
            print(f"name the layers to bring back: {', '.join(LAYERS)}", file=sys.stderr)
            return 2
        return fetch(a.out, a.repo, a.layers)
    if not a.first:
        print("refused: a built layer's record moves only by an edit (tools/newworld/edit.sh); `--first` records a layer that has none",
              file=sys.stderr)
        return 2
    names = [n for n in (a.layers or LAYERS) if n not in pin(a.repo) and read(n, a.out) is None]
    if "road-lines" in names:        # where each road stands now: what a moved one is moved from (road_move.py)
        from tools.newworld import road_move
        _atomic(a.out / road_move.LINES, json.dumps(road_move.lines_of(a.repo / "newworld/story/data/db"), sort_keys=True, separators=(",", ":")).encode())
        for n in road_move.NAMES:            # and the ground's own arrays of it, the base's until a road moves
            dst = a.out / road_move.READ / f"{n}.npy"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(a.out / f"landcover/{n}.npy", dst)
    if "edits" in names:             # the rows of single things laid now: a later row is what a `thing` edit is about
        src = a.repo / "newworld/sources/placed_edits.jsonl"
        _atomic(a.out / LAID_EDITS, src.read_bytes() if src.exists() else b"")
    if "ecology-patch" in names:
        src = a.repo / "newworld/sources/ecology_patches.jsonl"
        _atomic(a.out / LAID_CREATURES, src.read_bytes() if src.exists() else b"")
    if "ground-patch" in names:      # the rows of ground the world holds now: a later row waits for its edit (relief_read.hand_rows)
        src = a.repo / "newworld/sources/ground_patches.jsonl"
        _atomic(a.out / "built/ground_rows.jsonl", src.read_bytes() if src.exists() else b"")
    if "navmesh" in names:           # the code the standing caches of the walking mesh were made under (edited.kept_code)
        from tools.navmesh import placed, stitch
        (a.out / RECORDS / "code.json").write_text(json.dumps({"navmesh-rows": placed.row_code_key(), "navmesh-stitch": stitch._code()}))
    for n in names:
        write(n, a.out, units(n, a.out), "first")
    write_pin(a.repo, a.out, names, "first")
    print(f"recorded as built: {', '.join(names) or 'none: every layer has its record'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
