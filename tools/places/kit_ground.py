"""The ground a kit-built place stands on, as land rows of our place files (skill place-kit-intake, The ground).

The kit's `tools/terrain_delta.py`, run on a window of our live ground (`out/newworld/relief/read/heightmap.npy`),
finds the smallest patch the built things need and blends it into the world with its skirt. Its applied change on the
world's own LAND points (`terrain-applied.npz`: X, Y world units, applied metres) becomes `land.jsonl` rows `by: "kit"`.

Every cell the patch touches is given to exactly one place, the one whose pin is nearest the cell's middle, so no cell
is overridden by two places' LAND records; a vertex on the edge of two cells is written in both with the same change.

    python -m tools.places.kit_ground <terrain-applied.npz> --pin gideon X Y --pin giovesse X Y ... [--write]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CELL, STEP, UNITS = 4096, 128, 70.0
WHY = "the ground the kit-built place stands on: the kit's terrain patch over our live ground, blended by its skirt"


def nearest(pins: dict[str, tuple[float, float]], x: float, y: float) -> str:
    """The place whose pin is nearest (x, y), ties to the first by name: who holds a cell's land, and who carries its
    walking mesh in a group of neighbouring places (navgroup.owners)."""
    return min(sorted(pins), key=lambda p: (pins[p][0] - x) ** 2 + (pins[p][1] - y) ** 2)


def rows_by_place(X, Y, applied_m, pins: dict[str, tuple[float, float]], why: str = WHY) -> dict[str, list[dict]]:
    """{place: land rows}. dz in units rounded to the 8-unit height step; zero changes left out."""
    dz = np.round(np.asarray(applied_m) * UNITS / 8.0) * 8.0
    cells: dict[tuple[int, int], dict[tuple[int, int], float]] = {}
    for gx_f, gy_f, d in zip(np.ravel(X), np.ravel(Y), np.ravel(dz)):
        if not np.isfinite(d) or d == 0:
            continue
        gx, gy = int(round(gx_f / STEP)), int(round(gy_f / STEP))
        for cx in {gx // 32, (gx - 1) // 32}:
            for cy in {gy // 32, (gy - 1) // 32}:
                col, row = gx - cx * 32, gy - cy * 32
                if 0 <= col <= 32 and 0 <= row <= 32:
                    cells.setdefault((cx, cy), {})[(row, col)] = float(d)
    out: dict[str, list[dict]] = {p: [] for p in pins}
    for (cx, cy), verts in sorted(cells.items()):
        mx, my = (cx + 0.5) * CELL, (cy + 0.5) * CELL
        owner = nearest(pins, mx, my)
        out[owner].append({"cell": [cx, cy], "verts": [[r, c, v] for (r, c), v in sorted(verts.items())],
                           "why": why, "by": "kit"})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_ground")
    ap.add_argument("npz", type=Path)
    ap.add_argument("--pin", nargs=3, action="append", required=True, metavar=("PLACE", "X", "Y"))
    ap.add_argument("--write", action="store_true", help="write each place's land.jsonl (its kit rows replaced)")
    ap.add_argument("--only", nargs="*", help="write only these places (the others' cells are still given away)")
    a = ap.parse_args(argv)
    z = np.load(a.npz)
    pins = {p: (float(x), float(y)) for p, x, y in a.pin}
    got = rows_by_place(z["X"], z["Y"], z["applied"], pins)
    for place, rows in got.items():
        n = sum(len(r["verts"]) for r in rows)
        print(f"{place}: {len(rows)} cells, {n} vertices changed")
        if a.write and (not a.only or place in a.only):
            from tools.places.hands import write_rows
            f = ROOT / "newworld" / "places" / place / "land.jsonl"
            kept = [json.loads(line) for line in f.read_text().splitlines() if line.strip()] if f.exists() else []
            write_rows(f, [r for r in kept if r.get("by") != "kit"] + rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
