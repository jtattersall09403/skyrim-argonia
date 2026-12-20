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


BAND = 8   # vertices over which the kit's height falls to our untouched ground, from the nearest grounded foot


def land_change(land: dict, region: set, ours, feet: set, band: int = BAND) -> dict[tuple[int, int], float]:
    """{(gx, gy): change in units, on the 8-unit step} of the kit's ground (skill place-kit-intake, The ground):
    LAND.npz's height blended by its weight (`land`: arrays z, weight, x, y) at every vertex under a grounded kit foot
    (`feet`, global vertices, all the kit places' together), falling linearly to our untouched ground (`ours(gx, gy)`)
    over `band` vertices from the nearest foot, and only inside the kit's patch region (`region`, terrain_delta's
    nonzero change). One formula on one grid: every place gets the same value at a shared vertex."""
    from scipy.ndimage import distance_transform_edt
    x0, y0 = int(land["x"][0]) // STEP, int(land["y"][0]) // STEP
    shape = land["z"].shape
    core = np.ones(shape, bool)
    for gx, gy in feet:
        j, i = y0 - gy, gx - x0
        if 0 <= j < shape[0] and 0 <= i < shape[1]:
            core[j, i] = False
    d = distance_transform_edt(core)
    out = {}
    for gx, gy in region:
        j, i = y0 - gy, gx - x0
        if not (0 <= j < shape[0] and 0 <= i < shape[1]) or d[j, i] > band:
            continue
        h0 = ours(gx, gy)
        if h0 is None:
            continue
        f = 1.0 - d[j, i] / (band + 1)
        v = round(f * float(land["weight"][j, i]) * (float(land["z"][j, i]) - h0) / 8.0) * 8.0
        if v:
            out[(gx, gy)] = v
    return out


def grounded_feet(place: str, land: dict) -> set[tuple[int, int]]:
    """The grid vertices under each grounded foot of one place's kit pieces: each piece's lowest 64 units of real
    geometry, where it stands within 200 units of LAND.npz's height (not a deck, a wall top or a pile in water)."""
    from tools.places import surfaces
    from tools.places.look.scene import Scene
    x0, y0 = int(land["x"][0]) // STEP, int(land["y"][0]) // STEP
    shape = land["z"].shape
    sc = Scene(place, None, space="exterior")
    feet = set()
    for p in sc.pieces:
        if "argonia/gideon/" not in str(p.get("model", "")).lower():
            continue
        shapes = [t for _, t in surfaces._shapes(p, sc.bases)]
        if not shapes:
            continue
        V = np.concatenate(shapes).reshape(-1, 3)
        foot = V[V[:, 2] < V[:, 2].min() + 64]
        for x, y, z in foot[:: max(1, len(foot) // 400)]:
            j, i = y0 - int(round(y / STEP)), int(round(x / STEP)) - x0
            if not (0 <= j < shape[0] and 0 <= i < shape[1]) or abs(z - float(land["z"][j, i])) > 200:
                continue
            fx, fy = int(np.floor(x / STEP)), int(np.floor(y / STEP))
            feet |= {(fx, fy), (fx + 1, fy), (fx, fy + 1), (fx + 1, fy + 1)}
    return feet


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_ground")
    ap.add_argument("npz", type=Path)
    ap.add_argument("--pin", nargs=3, action="append", required=True, metavar=("PLACE", "X", "Y"))
    ap.add_argument("--write", action="store_true", help="write each place's land.jsonl (its kit rows replaced)")
    ap.add_argument("--only", nargs="*", help="write only these places (the others' cells are still given away)")
    ap.add_argument("--land", type=Path, help="ProjectDraft/LAND.npz: the kit's heights; npz is then the region")
    ap.add_argument("--feet", nargs="*", type=Path, default=[], help="json lists of grounded-foot vertices [gx, gy]")
    ap.add_argument("--feet-of", nargs="*", default=[], help="places of this tree whose kit pieces' feet to read")
    ap.add_argument("--band", type=int, default=BAND)
    a = ap.parse_args(argv)
    z = np.load(a.npz)
    pins = {p: (float(x), float(y)) for p, x, y in a.pin}
    if a.land:
        land = dict(np.load(a.land))
        region = {(int(round(x / STEP)), int(round(y / STEP))) for x, y, d in
                  zip(np.ravel(z["X"]), np.ravel(z["Y"]), np.ravel(z["applied"])) if np.isfinite(d) and round(d * UNITS / 8.0)}
        feet = set()
        for f in a.feet:
            feet |= {tuple(v) for v in json.loads(f.read_text())}
        for place in a.feet_of:
            feet |= grounded_feet(place, land)
        from tools.navmesh import world
        from tools.places.build import WORLD_DIR
        W = world.Land.load(WORLD_DIR)
        g, H = W.grid, np.array(W.heights(), np.float32)
        ours = lambda gx, gy: float(H[g.cy_top * 32 + 32 - gy, gx - g.cx0 * 32])   # noqa: E731 - units
        ch = land_change(land, region, ours, feet, a.band)
        keys = sorted(ch)
        got = rows_by_place([k[0] * STEP for k in keys], [k[1] * STEP for k in keys], [ch[k] / UNITS for k in keys], pins)
    else:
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
