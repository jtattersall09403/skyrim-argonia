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


def _init(legend, g, plugin_tex, wants):
    from tools.newworld.world import texture as tx
    _W.update(p=tx.Painter(legend), g=g, tex=Path(plugin_tex), wants=wants)


def _paint(cy: int) -> tuple[int, bytes]:
    """One row of cells painted again, spliced into the base's row: the cells' quadrants only."""
    from tools.newworld.world import texture as tx
    g, qb = _W["g"], _W["qb"]
    data, _ = tx.encode_row(_W["p"], g, cy)
    row = bytearray((_W["tex"] / f"cy{cy:+04d}.bin").read_bytes())
    for cx in _W["wants"][cy]:
        o = (cx - g["cx0"]) * 4 * qb
        row[o:o + 4 * qb] = data[o:o + 4 * qb]
    return cy, bytes(row)


# the stage's memory: one painting process held 2.4 GB at its peak on the province (measured 2026-12-16, one process
# painting the relief's rows); the pool is sized so the stage stays within BUDGET_GB, the admission's charge for it
PER_WORKER_GB, BUDGET_GB = 2.4, 6.0


def pool_size() -> int:
    return max(1, min(tx_workers(), int(BUDGET_GB // PER_WORKER_GB)))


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
    rows = sorted(wants)
    n = pool_size() if workers is None else workers
    if n <= 1:
        _init_pool(legend, g, str(plugin / "tex"), wants, qb)
        results = map(_paint, rows)
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(n, initializer=_init_pool, initargs=(legend, g, str(plugin / "tex"), wants, qb)) as ex:
            results = list(ex.map(_paint, rows))
    return {f"cy{cy:+04d}.bin": data for cy, data in results}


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
           "rule": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]}
    _atomic(d / "manifest.json", json.dumps(doc).encode())
    print(f"relief paint: {len(doc['cells'])} cells painted again in {len(rows)} rows of cells")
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
