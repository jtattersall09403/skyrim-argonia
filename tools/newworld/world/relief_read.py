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
    return Path(lc_dir) / f"{name}.npy"


def cells(out: Path) -> list[tuple[int, int]]:
    """The cells the relief changes, while it is on; none while it is off."""
    m = manifest(out)
    return [tuple(c) for c in m.get("cells", [])] if m else []


class Lift:
    """The relief's added height (game units) at world points, bilinear on the LAND grid, for things that ride up
    with their ground."""

    def __init__(self, out: Path):
        out = Path(out)
        self.d = np.load(out / "relief/delta.npy", mmap_mode="r") if manifest(out) else None
        if self.d is None:
            return
        leg = json.loads((out / "landcover/legend.json").read_text())
        self.ox, self.oy = leg["origin_world"]
        self.s = float(leg["sample_units"])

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
