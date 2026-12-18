"""The ground paint over the new hills: a local patch of the fixed base's paint (tools/newworld/world/texture.py).

    python3 -m tools.newworld.world.relief_paint apply --plugin out/newworld/plugin
    python3 -m tools.newworld.world.relief_paint check --plugin out/newworld/plugin

While the relief layer is on, every cell whose ground it changes (the ground patch's cells, the ring whose normals
move among them) is painted again by the base's own painter and rule, reading the relief's slope, micro relief and
habitat (relief_read): the region's own ground on the tops and gentle slopes, rock where the slope calls for it, cliff
ground where landcover's cliff rule now holds. Every other cell keeps the base's bytes. Out:
`<plugin>/patch/relief-tex/<shard>` (the base's row with the cells' quadrants rewritten) and its manifest; the road
paint patch (roadpatch.py) reads these rows in place of the base's, so the road's rules lie over the new paint and the
world file reads the result from `<plugin>/patch/tex/`. Off, the folder is empty.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

from tools.newworld.world import relief_read as RR

OUT = "patch/relief-tex"


def _atomic(p: Path, data: bytes) -> None:
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, p)


def cells(plugin: Path) -> set[tuple[int, int]]:
    """The cells painted again: those the ground patch changed, while the relief is on."""
    if not RR.manifest(plugin.parent):
        return set()
    doc = json.loads((plugin / "patch/land/manifest.json").read_text())
    return {tuple(c) for c in doc["cells"]} & set(map(tuple, _relief_ring(plugin)))


def _relief_ring(plugin: Path):
    return [(cx + dx, cy + dy) for cx, cy in RR.cells(plugin.parent) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


_W: dict = {}


# A face the relief made steep is bare rock, as a cliff's is: the base's rule (texture.py, rock patches on slopes)
# mixes its own rock with rock_grass, a red-brown pebbled clay, and never reaches a whole share, so the new hills' faces
# read as dirt (walk of 2026-12-16, Tenmal's bank and the Vel-Sapha tower). Over STEEP_FROM degrees the relief's paint
# blends to dark rock alone, fully by STEEP_FULL; the base's painter and its rows are untouched.
STEEP_FROM, STEEP_FULL = 38.0, 45.0
STEEP_ROCK = {"rock": .5, "rock2": .5}


def painter(legend):
    """The base's painter with the relief's steep faces turned to rock."""
    import numpy as np
    from tools.newworld.world import texture as tx

    class ReliefPainter(tx.Painter):
        def __init__(self, legend):
            super().__init__(legend)
            self.steep_rock = tx.vec(STEEP_ROCK)

        def weights(self, r0, r1, c0, c1):
            out, pull, road_w = super().weights(r0, r1, c0, c1)
            slope = np.asarray(self.arr["slope"][r0:r1, c0:c1], np.float32)
            q = np.clip((slope - STEEP_FROM) / (STEEP_FULL - STEEP_FROM), 0, 1)[..., None]
            return out * (1 - q) + q * self.steep_rock, pull, road_w
    return ReliefPainter(legend)


def _init(legend, g, plugin_tex, wants):
    _W.update(p=painter(legend), g=g, tex=Path(plugin_tex), wants=wants)


def _paint(cy: int) -> tuple[int, bytes]:
    """One row of cells painted again, spliced into the base's row: the cells' quadrants only."""
    from tools.newworld.world import texture as tx
    g, qb = _W["g"], _W["qb"]
    row = bytearray((_W["tex"] / f"cy{cy:+04d}.bin").read_bytes())
    ix = sorted(cx - g["cx0"] for cx in _W["wants"][cy])
    for i0, i1 in runs(ix):
        data, _ = tx.encode_row(_W["p"], g, cy, (i0, i1))  # a window round the run: its bytes are the whole row's
        for i in ix:  # the wanted cells only: a gap cell inside the run keeps the base's bytes
            if i0 <= i <= i1:
                row[i * 4 * qb:(i + 1) * 4 * qb] = data[(i - i0) * 4 * qb:(i - i0 + 1) * 4 * qb]
    return cy, bytes(row)


def runs(ix: list[int], gap: int = 4, most: int = 16) -> list[tuple[int, int]]:
    """Sorted cell indices as (first, last) runs, joined across gaps of up to `gap` cells (a window's margin is about
    three cells wide, so painting a short gap costs less than a second window), none longer than `most` cells (a
    window's memory grows with its width: 4.6 GB for a 60-cell run, measured 2026-12-16)."""
    out: list[list[int]] = []
    for i in ix:
        if out and i - out[-1][1] <= gap + 1 and i - out[-1][0] < most:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [(a, b) for a, b in out]


# the stage's memory (measured 2026-12-16 on the province): a painter holds 0.68 GB at its peak painting windows of at
# most 16 cells (runs), the parent 0.3 GB; the pool is sized so the parent and its painters stay within BUDGET_GB
PER_WORKER_GB, PARENT_GB, BUDGET_GB = 0.75, 0.3, 6.0


def peak_gb() -> float:
    """The stage's charge at its peak, held as the bound: the parent's peak plus each painter at the largest one's."""
    import resource
    me = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    kid = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round((me + (pool_size() if kid else 0) * kid) / 2**20, 2)


def pool_size() -> int:
    return max(1, min(tx_workers(), int((BUDGET_GB - PARENT_GB) // PER_WORKER_GB)))


def tx_workers() -> int:
    from tools.newworld.world import texture as tx
    return tx.WORKERS


def plan(plugin: Path, workers: int | None = None) -> dict[str, bytes]:
    from tools.newworld.world import texture as tx
    want = cells(plugin)
    if not want:
        return {}
    man = json.loads((plugin / "tex/manifest.json").read_text())
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    qb = int(man["quad_bytes"])
    legend = json.loads((tx.LC / "legend.json").read_text())
    wants: dict[int, list[int]] = {}
    for cx, cy in sorted(want):
        if f"cy{cy:+04d}.bin" in man["shards"]:
            wants.setdefault(cy, []).append(cx)
    keys = row_keys(plugin, g, legend, wants)
    kept, rows = {}, []
    store = plugin / KEPT
    for cy in sorted(wants):           # a row whose inputs stand is the last run's bytes
        f = store / f"cy{cy:+04d}.bin"
        k = store / f"cy{cy:+04d}.key"
        if f.exists() and k.exists() and k.read_text() == keys[cy]:
            kept[cy] = f.read_bytes()
        else:
            rows.append(cy)
    print(f"relief paint: {len(rows)} of {len(wants)} rows painted, {len(kept)} as the last run left them "
          "(the same cells, ground and rule)", flush=True)
    n = pool_size() if workers is None else workers
    if n <= 1:
        _init_pool(legend, g, str(plugin / "tex"), wants, qb)
        results = map(_paint, rows)
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(n, initializer=_init_pool, initargs=(legend, g, str(plugin / "tex"), wants, qb)) as ex:
            results = []
            for k, r in enumerate(ex.map(_paint, rows), 1):
                results.append(r)
                if k % 10 == 0 or k == len(rows):
                    print(f"relief paint: {k} of {len(rows)} rows", flush=True)
    results = list(results)
    store.mkdir(parents=True, exist_ok=True)
    for cy, data in results:
        _atomic(store / f"cy{cy:+04d}.bin", data)
        _atomic(store / f"cy{cy:+04d}.key", keys[cy].encode())
    for q in store.glob("cy*"):
        if int(q.name[2:6]) not in wants:
            q.unlink()
    return {f"cy{cy:+04d}.bin": data for cy, data in [*results, *kept.items()]}


def adopt(plugin: Path) -> str:
    """Each standing painted row taken into the row store under its inputs' digest (rebuild rekey, the stage being
    current): the next run reads it rather than painting it again."""
    from tools.newworld.world import texture as tx
    want = cells(plugin)
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    legend = json.loads((tx.LC / "legend.json").read_text())
    wants: dict[int, list[int]] = {}
    for cx, cy in sorted(want):
        wants.setdefault(cy, []).append(cx)
    keys = row_keys(plugin, g, legend, wants)
    store = plugin / KEPT
    store.mkdir(parents=True, exist_ok=True)
    n = 0
    for cy, k in keys.items():
        f = plugin / OUT / f"cy{cy:+04d}.bin"
        if f.exists():
            _atomic(store / f.name, f.read_bytes())
            _atomic(store / f"cy{cy:+04d}.key", k.encode())
            n += 1
    return f"{n} of {len(keys)} rows taken into the store"


KEPT = "patch/relief-tex-rows"     # each painted row with the digest of what painted it
ARRAYS = ("habitat", "kind", "shore", "road", "roadcls", "slope", "region", "canopy", "relief")   # texture.Painter's
CODE = ("tools/newworld/world/relief_paint.py", "tools/newworld/world/texture.py", "tools/newworld/world/roadpaint.py",
        "tools/newworld/landcover.py", "tools/newworld/frame.py", "tools/newworld/world/relief_read.py")


def row_keys(plugin: Path, g: dict, legend: dict, wants: dict) -> dict:
    """Each row's digest of all its painting reads: its wanted cells, the base's row, the legend, the rule's code and
    the landcover arrays (with the relief's layers) over the sample rows its windows read (texture.encode_row's halo)."""
    import numpy as np
    from tools.newworld import codekey
    from tools.newworld.world import texture as tx
    base = hashlib.sha256(json.dumps(legend, sort_keys=True).encode())
    for c in CODE:
        base.update(codekey.code_digest((tx.REPO / c).read_bytes() if hasattr(tx, "REPO") else Path(c).read_bytes(), c))
    arr = {n: np.load(RR.lc(tx.LC, n), mmap_mode="r") for n in ARRAYS}
    out = {}
    for cy, xs in wants.items():
        h = base.copy()
        h.update(json.dumps([cy, sorted(xs), g]).encode())
        h.update((plugin / "tex" / f"cy{cy:+04d}.bin").read_bytes())
        north = (g["cy_top"] - cy) * 32
        r0, r1 = max(north - 40, 0), north + 33 + 40
        for n in ARRAYS:
            h.update(np.ascontiguousarray(arr[n][r0:r1]).tobytes())
        out[cy] = h.hexdigest()
    return out


def _init_pool(legend, g, tex, wants, qb):
    _init(legend, g, tex, wants)
    _W["qb"] = qb


def apply(plugin: Path) -> dict:
    rows = plan(plugin)
    d = plugin / OUT
    d.mkdir(parents=True, exist_ok=True)
    for name, data in rows.items():
        q = d / name
        if not q.exists() or q.read_bytes() != data:
            _atomic(q, data)
    for q in d.glob("cy*.bin"):
        if q.name not in rows:
            q.unlink()
    m = RR.manifest(plugin.parent)
    doc = {"relief_key": m["key"] if m else None, "cells": sorted(map(list, cells(plugin))), "shards": sorted(rows),
           "rule": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16], "peak_gb": peak_gb()}
    _atomic(d / "manifest.json", json.dumps(doc).encode())
    print(f"relief paint: {len(doc['cells'])} cells painted again in {len(rows)} rows of cells, peak {doc['peak_gb']} GB")
    return doc


def row(plugin: Path, name: str) -> bytes:
    """The paint row the road paint patch starts from: the relief's when one is written, else the base's."""
    q = plugin / OUT / name
    return (q if q.exists() else plugin / "tex" / name).read_bytes()


def check(plugin: Path) -> list[str]:
    man = json.loads((plugin / "tex/manifest.json").read_text())
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    qb = int(man["quad_bytes"])
    want, faults = cells(plugin), []
    d = plugin / OUT
    for q in sorted(d.glob("cy*.bin")):
        data, base, cy = q.read_bytes(), (plugin / "tex" / q.name).read_bytes(), int(q.name[2:-4])
        for i in range(len(data) // (4 * qb)):
            if (g["cx0"] + i, cy) not in want and data[i * 4 * qb:(i + 1) * 4 * qb] != base[i * 4 * qb:(i + 1) * 4 * qb]:
                faults.append(f"{q.name}: cell {g['cx0'] + i},{cy} differs from the base outside the relief")
    if not want and list(d.glob("cy*.bin")):
        faults.append("relief paint rows on disk while the relief is off")
    print(f"relief paint check: {len(want)} cells: " + ("PASS" if not faults else "FAIL"))
    for f in faults[:20]:
        print(f"  FAIL {f}")
    return faults


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("apply", "check"))
    ap.add_argument("--plugin", type=Path, default=Path("out/newworld/plugin"))
    a = ap.parse_args(argv)
    if a.cmd == "apply":
        apply(a.plugin)
        return 0
    return 1 if check(a.plugin) else 0


if __name__ == "__main__":
    sys.exit(main())
