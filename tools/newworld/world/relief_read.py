"""The ground every height reader reads: the base, or the base with the relief layer on it.

When the relief layer (tools/newworld/world/relief_layer.py) is on, `derive` writes beside it
(`<out>/relief/read/`) the arrays a reader of heights needs over the new hills, computed from the base by the base's
own formulas, and every reader asks `path(...)` for its array instead of opening the base's file:

    heightmap.npy  the terrain heights (units) + the layer (steps x 8)       base: <out>/terrain/heightmap.npy
    limited.npy    the limited VHGT steps + the layer                        base: <out>/plugin/land/limited.npy
    slope.npy      degrees, landcover's rule (gaussian 1.5, gradient)        base: <out>/landcover/slope.npy
    relief.npy     dm, landcover's micro relief                              base: <out>/landcover/relief.npy
    habitat.npy    the base's habitats, with cliff_face where landcover's cliff rule now holds on land
                   (slope >= 29 + 3 x the _band field)                       base: <out>/landcover/habitat.npy

Off (no manifest, or enabled false), `path` gives the base's file and nothing changes to the byte.

    python3 -m tools.newworld.world.relief_derive [--out out/newworld]   # run by road-levels and ground-patch
"""
from __future__ import annotations

import collections
import json
from pathlib import Path

import numpy as np

STEP_UNITS = 8.0
NAMES = {"heightmap": "terrain/heightmap.npy", "limited": "plugin/land/limited.npy", "slope": "landcover/slope.npy",
         "relief": "landcover/relief.npy", "habitat": "landcover/habitat.npy"}
BAND = 512      # rows worked at once
HALO = 40       # rows each side: the micro relief's gaussian (sigma 6) reaches 4 sigma


def manifest(out: Path) -> dict | None:
    p = Path(out) / "relief/manifest.json"
    if not p.exists():
        return None
    m = json.loads(p.read_text())
    return m if m.get("enabled") else None


def on(out: Path) -> bool:
    d = Path(out) / "relief/read/done.json"
    return manifest(out) is not None and d.exists() and json.loads(d.read_text()).get("key") is not None


class StaleGround(RuntimeError):
    """The hills are on and the heights over them are not derived yet: no reader may take the base's in their place."""


def path(out: Path, name: str) -> Path:
    """The file a reader opens for `name` (one of NAMES): the relief's while it is on, the base's while it is off. While
    the hills on disk are newer than the heights derived over them it refuses, never giving the ground without them: a
    bed cut on that ground lies metres off the land the game draws."""
    out = Path(out)
    m = manifest(out)
    if m is None:
        return out / NAMES[name]
    done = out / "relief/read/done.json"
    d = json.loads(done.read_text()) if done.exists() else {}
    if d.get("key") == m["key"] or m.get("content") and d.get("content") == m["content"]:
        return out / "relief/read" / f"{name}.npy"
    raise StaleGround(f"{out}: the hills changed since the ground every reader takes was derived over them: run the "
                      "road-levels or ground-patch stage first (relief_derive.derive), never read the base in its place")


def heightmap_of(man: dict) -> Path:
    """For a reader holding the land manifest: the relief's heights when on, else the manifest's own heightmap (the
    world's out folder is the nearest folder above it that holds the landcover)."""
    hm = Path(man["heightmap"])
    out = next((p for p in hm.parents if (p / "landcover").is_dir()), None)
    if out is not None and manifest(out) is not None:
        return path(out, "heightmap")
    return hm


def lc(lc_dir: Path, name: str) -> Path:
    """For a reader of a landcover array: the relief's slope, relief or habitat when on, else the landcover's own."""
    if name in ("slope", "relief", "habitat"):
        return path(Path(lc_dir).parent, name)
    if name in ("road", "roadcls", "flags"):               # beside a road that has been moved (tools/newworld/road_move.py)
        p = Path(lc_dir).parent / "roads/read" / f"{name}.npy"
        if p.exists():
            return p
    return Path(lc_dir) / f"{name}.npy"


def road_cells(out: Path) -> list[tuple[int, int]]:
    """The cells beside the roads that have been moved since the base was painted."""
    p = Path(out) / "roads/read/cells.json"
    return [tuple(c) for c in json.loads(p.read_text())["cells"]] if p.exists() else []


def cells(out: Path) -> list[tuple[int, int]]:
    """The cells the relief changes, while it is on; none while it is off."""
    m = manifest(out)
    return [tuple(c) for c in m.get("cells", [])] if m else []


def hand_rows(out: Path) -> list[dict]:
    """The rows of ground laid by hand (newworld/sources/ground_patches.jsonl) that the world holds. As built, those of the
    last edit that laid any (`built/ground_rows.jsonl`, written by the ground-patch layer); in an edit, the source's
    rows in its own cells and the laid ones elsewhere, so a row landed for another edit waits for that edit."""
    from tools.newworld import edited
    out = Path(out)

    def read(p: Path) -> list[dict]:
        return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []
    own = out / "ground_patches.jsonl"                 # a test world's own; the province's is a committed source
    src = own if own.exists() or out.name != "newworld" else out.parents[1] / "newworld/sources/ground_patches.jsonl"
    laid, mine = out / "built/ground_rows.jsonl", edited.cells()
    if mine is not None:
        return [r for r in read(laid) if tuple(r["cell"]) not in mine] + [r for r in read(src) if tuple(r["cell"]) in mine]
    if (out / "built/ground-patch.json").exists():         # a world held to its record: a row no edit has laid is not ground yet
        return read(laid)
    return read(src)


def hand_cells(out: Path) -> list[tuple[int, int]]:
    """The cells those rows change: each row's own, and the neighbour that shares a vertex of its edge."""
    got = set()
    for r in hand_rows(out):
        (cx, cy), v = r["cell"], r.get("verts") or []
        got |= {(cx + i, cy + j) for row, col, _ in v for i in {0, -(col == 0), int(col == 32)} for j in {0, -(row == 0), int(row == 32)}}
    return sorted(got)


def patch_of(given: list[dict], shape, x0: int, y0: int) -> np.ndarray:
    """The patch rows' change of each vertex, in units: a cell's rows add, and of the cells sharing a vertex the most stands."""
    per: dict = {}
    for r in given:
        cx, cy = r["cell"]
        for (i, j), dz in {(y0 - cy * 32 - row, cx * 32 + col - x0): dz for row, col, dz in r.get("verts") or []}.items():
            per.setdefault((i, j), collections.Counter())[cx, cy] += dz
    a = np.zeros(shape, np.float32)
    for (i, j), d in per.items():
        if 0 <= i < shape[0] and 0 <= j < shape[1]:
            a[i, j] = max(d.values(), key=abs)
    return a


def hand_steps(out: Path, shape: tuple, ox: float, oy: float) -> np.ndarray | None:
    """The hand rows' height on the LAND grid (whose north-west corner is ox, oy), in the engine's steps, or None where there are none."""
    rows = hand_rows(out)
    return np.rint(patch_of(rows, shape, round(ox / 128.0), round(oy / 128.0)) / STEP_UNITS).astype(np.int32) if rows else None


class Lift:
    """The added height (game units) of the relief and of the ground laid by hand at world points, bilinear on the LAND
    grid, for things that ride up with their ground."""

    def __init__(self, out: Path):
        out = Path(out)
        self.d = np.load(out / "relief/delta.npy", mmap_mode="r") if manifest(out) else None
        if self.d is None:
            return
        leg = json.loads((out / "landcover/legend.json").read_text())
        self.ox, self.oy = leg["origin_world"]
        self.s = float(leg["sample_units"])
        h = hand_steps(out, self.d.shape, self.ox, self.oy)
        if h is not None:
            self.d = np.asarray(self.d, np.int32) + h

    def __call__(self, x: float, y: float) -> float:
        if self.d is None:
            return 0.0
        r, c = (self.oy - y) / self.s, (x - self.ox) / self.s
        r0, c0 = int(np.floor(r)), int(np.floor(c))
        if not (0 <= r0 < self.d.shape[0] - 1 and 0 <= c0 < self.d.shape[1] - 1):
            return 0.0
        fr, fc = r - r0, c - c0
        q = np.asarray(self.d[r0:r0 + 2, c0:c0 + 2], np.float64) * STEP_UNITS
        return float(q[0, 0] * (1 - fr) * (1 - fc) + q[0, 1] * (1 - fr) * fc + q[1, 0] * fr * (1 - fc) + q[1, 1] * fr * fc)
