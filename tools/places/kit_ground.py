"""The ground a kit-built place stands on, as land rows of our place files (skill place-kit-ground, The heights).

The kit's `tools/terrain_delta.py`, run on a window of our live ground (`out/newworld/relief/read/heightmap.npy`),
finds the smallest patch the built things need and blends it into the world with its skirt. Its applied change on the
world's own LAND points (`terrain-applied.npz`: X, Y world units, applied metres) becomes `land.jsonl` rows `by: "kit"`.

Every cell the patch touches is given to exactly one place, the one whose pin is nearest the cell's middle, so no cell
is overridden by two places' LAND records; a vertex on the edge of two cells is written in both with the same change.
A cell that a kit place outside the run holds stays that place's, and our edge beside it takes its heights (`beside`).

    python -m tools.places.kit_ground <terrain-applied.npz> --pin gideon X Y --pin giovesse X Y ... [--write]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CELL, STEP, UNITS = 4096, 128, 70.0
WHY = "the ground the kit-built place stands on: the kit's terrain patch over our live ground, blended by its skirt"


def nearest(pins: dict[str, tuple[float, float]], x: float, y: float) -> str:
    """The place whose pin is nearest (x, y), ties to the first by name: who holds a cell's land, and who carries its
    walking mesh in a group of neighbouring places (navgroup.owners)."""
    return min(sorted(pins), key=lambda p: (pins[p][0] - x) ** 2 + (pins[p][1] - y) ** 2)


def rows_by_place(X, Y, applied_m, pins: dict[str, tuple[float, float]], why: str = WHY,
                  held: dict | None = None) -> dict[str, list[dict]]:
    """{place: land rows}. dz in units rounded to the 8-unit height step; zero changes left out. A cell one place's
    kit rows already hold stays that place's (`held`: {cell: place}), as navgroup.owners gives it, so a rerun for one
    place never hands a cell to a neighbour whose rows are not rewritten; only an unheld cell goes to the nearest pin."""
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
        owner = (held or {}).get((cx, cy)) or nearest(pins, mx, my)
        out[owner].append({"cell": [cx, cy], "verts": [[r, c, v] for (r, c), v in sorted(verts.items())],
                           "why": why, "by": "kit"})
    return out


def held_cells(pins: dict, places: Path | None = None) -> dict[tuple[int, int], str]:
    """{cell: place} for each cell exactly one of the pinned places' land.jsonl holds by kit rows."""
    seen: dict[tuple[int, int], set] = {}
    for p in pins:
        f = (places or ROOT / "newworld" / "places") / p / "land.jsonl"
        for line in (f.read_text().splitlines() if f.exists() else []):
            r = json.loads(line) if line.strip() else {}
            if r.get("by") == "kit":
                seen.setdefault(tuple(r["cell"]), set()).add(p)
    return {c: next(iter(h)) for c, h in seen.items() if len(h) == 1}


def beside(got: dict[str, list[dict]], places: Path | None = None) -> tuple[dict[str, list[dict]], dict]:
    """`got` fitted to the kit places of this tree that are no part of the run: a cell one of them holds by its kit rows
    is left to it, and a vertex on the line with such a cell takes that place's height there, in every cell of ours that
    holds it. Returns the rows and {cell left out: the place that holds it}."""
    from tools.places.draft.landshare import _read, summed
    from tools.places import variant
    theirs, z = {}, {}
    for f in (d / "land.jsonl" for d in variant.place_folders(places)):
        if f.parent.name in got or not f.exists():
            continue
        rows = _read(f)
        cells = {tuple(r["cell"]) for r in rows if r.get("by") == "kit"}
        theirs |= {c: f.parent.name for c in cells}
        for cx, cy in cells:       # the whole rim of a cell they hold, nought where they change nothing
            for i in range(33):
                for gx, gy in ((cx * 32 + i, cy * 32), (cx * 32 + i, cy * 32 + 32), (cx * 32, cy * 32 + i), (cx * 32 + 32, cy * 32 + i)):
                    z.setdefault((gx, gy), 0.0)
        z.update({g: v[c] for g, v in summed(rows).items() for c in v if c in cells})
    out, left = {}, {}
    for place, rows in got.items():
        out[place] = []
        for r in rows:
            cx, cy = c = tuple(r["cell"])
            if c in theirs:
                left[c] = theirs[c]
                continue
            v = {(row, col): h for row, col, h in r["verts"]}
            for row in range(33):
                for col in range(33) if row in (0, 32) else (0, 32):
                    g = (cx * 32 + col, cy * 32 + row)
                    if g in z:
                        v[(row, col)] = z[g]
            if v := {k: h for k, h in v.items() if h}:
                out[place].append({**r, "verts": [[*k, h] for k, h in sorted(v.items())]})
    return out, left


BAND = 8   # vertices over which the kit's height falls to our untouched ground, from the nearest grounded foot


def land_change(land: dict, region: set, ours, feet: set, band: int = BAND, dyke: set = frozenset()) -> dict[tuple[int, int], float]:
    """{(gx, gy): change in units, on the 8-unit step} of the kit's ground (skill place-kit-ground, The heights):
    LAND.npz's height blended by its weight (`land`: arrays z, weight, x, y) at every vertex under a grounded kit foot
    (`feet`, global vertices, all the kit places' together), falling linearly to our untouched ground (`ours(gx, gy)`)
    over `band` vertices from the nearest foot, and only inside the kit's patch region (`region`, terrain_delta's
    nonzero change). One formula on one grid: every place gets the same value at a shared vertex. On the top edge of a
    raised piece the kit's height is the one `faces` gives; a dyke between two growing beds (`dyke`) is earth, no
    piece's top, and stands at the kit's own height, or the upper bed's edge hangs in the air over the lower one."""
    from scipy.ndimage import distance_transform_edt
    x0, y0 = int(land["x"][0]) // STEP, int(land["y"][0]) // STEP
    shape = land["z"].shape
    core = np.ones(shape, bool)
    for gx, gy in feet:
        j, i = y0 - gy, gx - x0
        if 0 <= j < shape[0] and 0 <= i < shape[1]:
            core[j, i] = False
    d = distance_transform_edt(core)
    top = faces(land["z"], feet - dyke, x0, y0)
    out = {}
    for gx, gy in region:
        j, i = y0 - gy, gx - x0
        if not (0 <= j < shape[0] and 0 <= i < shape[1]) or d[j, i] > band:
            continue
        h0 = ours(gx, gy)
        if h0 is None:
            continue
        f = 1.0 - d[j, i] / (band + 1)
        z = top.get((gx, gy), float(land["z"][j, i]))
        v = round(f * float(land["weight"][j, i]) * (z - h0) / 8.0) * 8.0
        if v:
            out[(gx, gy)] = v
    return out


FIELD = re.compile(r"Paddy|Field(?!Shelter)|SoilBed")     # a growing bed: the earth between two of them is a dyke
FACE = 128.0    # a drop in the kit's own ground steeper than this over one 128-unit step is a wall's face, not a slope


def corners(squares: set) -> set[tuple[int, int]]:
    """Every corner of every underside square: the grid vertices the kit's height is laid at."""
    return {v for a, b in squares for v in ((a, b), (a + 1, b), (a, b + 1), (a + 1, b + 1))}


def dykes(field: set, over: set, others: set) -> set[tuple[int, int]]:
    """The vertices beside a growing bed (`field`: the corners of its squares) that no piece covers (`over`) and no other
    piece stands beside (`others`): the kit's earth bank between two beds, whose height is the kit's own."""
    return field - over - others


def faces(Z, feet: set, x0: int, y0: int) -> dict[tuple[int, int], float]:
    """{foot vertex: height} for the feet on the top edge of a raised piece: a foot whose kit height stands more than
    FACE over a grid neighbour's (a podium, a quay or a terrace whose wall runs down to the ground below) is laid at the
    lowest of those low neighbours' heights (a step part way down a face is still the face), so the raised ground
    stays inside the wall and never slopes out past its face. The Spice market podium (784 over a 176 street in one 128-unit step) showed that slope as spikes in front."""
    out = {}
    for gx, gy in feet:
        j, i = y0 - gy, gx - x0
        if not (0 <= j < Z.shape[0] and 0 <= i < Z.shape[1]):
            continue
        low = [float(Z[j + dj, i + di]) for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1))
               if 0 <= j + dj < Z.shape[0] and 0 <= i + di < Z.shape[1] and Z[j, i] - Z[j + dj, i + di] > FACE]
        if low:
            out[(gx, gy)] = min(low)
    return out


def namespace(place: str, places: Path | None = None) -> str:
    """The kit a place's models come from (`argonia/<namespace>/`), as its place.json says."""
    f = (places or ROOT / "newworld" / "places") / place / "place.json"
    return str((json.loads(f.read_text()).get("kit") or {}).get("namespace") or "gideon").lower()


def weighed(land: dict) -> set[tuple[int, int]]:
    """The patch region of a light kit's LAND.npz, which comes with no terrain_delta: every vertex its blend weighs."""
    j, i = np.nonzero(np.asarray(land["weight"]) > 0)
    return {(int(land["x"][b]) // STEP, int(land["y"][a]) // STEP) for a, b in zip(j.tolist(), i.tolist())}


def fine_change(land: dict, before) -> dict[tuple[int, int], float]:
    """{(gx, gy): change in units, on the 8-unit step} for a small place's LAND.npz that is our own ground measured on
    a fine grid (`x`, `y` rising, `z` units, no `weight`) with the kit's level floors eased into it. `before` is that
    ground as it was measured (heights.json beside it), in units: only what the kit changed is a change, read at each
    world vertex. Against our heights themselves the two samplings differ by a step on every slope."""
    x, y = (np.asarray(land[k], float) for k in "xy")
    d = np.asarray(land["z"], float) - np.asarray(before, float)
    out = {}
    for gx in range(int(np.ceil(x[0] / STEP)), int(np.floor(x[-1] / STEP)) + 1):
        for gy in range(int(np.ceil(y[0] / STEP)), int(np.floor(y[-1] / STEP)) + 1):
            i = min(int(np.searchsorted(x, gx * STEP, "right")) - 1, len(x) - 2)
            j = min(int(np.searchsorted(y, gy * STEP, "right")) - 1, len(y) - 2)
            u, v = (gx * STEP - x[i]) / (x[i + 1] - x[i]), (gy * STEP - y[j]) / (y[j + 1] - y[j])
            h = (1 - v) * ((1 - u) * d[j, i] + u * d[j, i + 1]) + v * ((1 - u) * d[j + 1, i] + u * d[j + 1, i + 1])
            if c := round(h / 8.0) * 8.0:
                out[(gx, gy)] = c
    return out


def grounded_feet(place: str, land: dict, dyke: set | None = None) -> set[tuple[int, int]]:
    """The grid vertices under one place's kit pieces wherever a piece meets the ground: the corners of every 128-unit
    square holding a cell of a piece's underside (shape.posed, the footing check's per-model field) within 200 units
    of LAND.npz's height there (not a deck, a wall top or a pile in water). `dyke`, a set, is given the dykes among them."""
    from tools.places import shape
    from tools.places.look import geom
    from tools.places.look.scene import Scene
    x0, y0 = int(land["x"][0]) // STEP, int(land["y"][0]) // STEP
    Z = land["z"]
    squares, ns, field, over = set(), namespace(place), set(), set()
    for p in Scene(place, None, space="exterior").pieces:
        if f"argonia/{ns}/" not in str(p.get("model", "")).lower() or not geom.solid(p):
            continue
        S = shape.posed(p)
        U = S.cells("under") if S is not None else np.zeros((0, 3))
        if not len(U):
            continue
        fx, fy = np.floor(U[:, 0] / STEP).astype(int), np.floor(U[:, 1] / STEP).astype(int)
        j, i = y0 - np.rint(U[:, 1] / STEP).astype(int), np.rint(U[:, 0] / STEP).astype(int) - x0
        ok = (j >= 0) & (j < Z.shape[0]) & (i >= 0) & (i < Z.shape[1])
        ok[ok] &= np.abs(U[ok, 2] - Z[j[ok], i[ok]]) <= 200
        mine = set(zip(fx[ok].tolist(), fy[ok].tolist()))
        (field if FIELD.search(str(p["model"]).rsplit("/", 1)[-1]) else squares).update(mine)
        on = np.abs(U[:, :2] - np.rint(U[:, :2] / STEP) * STEP).max(1) <= shape.CELL
        over |= {tuple(v) for v in np.rint(U[on, :2] / STEP).astype(int).tolist()}
    if dyke is not None:
        dyke |= dykes(corners(field), over, corners(squares))
    return corners(squares | field)


def merged(text: str, rows: list[dict]) -> tuple[str, int]:
    """The place's land.jsonl with its kit rows set to `rows`: a kit row whose cell and vertices are unchanged keeps its
    line byte for byte and its place in the file, a changed one is rewritten in place, a cell gone is dropped and a new
    cell appended; every other line is left as it is. (text, kit rows changed, added or dropped)."""
    new = {tuple(r["cell"]): r for r in rows}
    out, seen, changed = [], set(), 0
    for line in text.splitlines():
        r = json.loads(line) if line.strip() else None
        if not r or r.get("by") != "kit":
            out.append(line)
            continue
        c = tuple(r["cell"])
        seen.add(c)
        n = new.get(c)
        if n is None:
            changed += 1
        elif n["verts"] == r["verts"]:
            out.append(line)
        else:
            out.append(json.dumps(n, separators=(",", ":"), ensure_ascii=False))
            changed += 1
    for c, n in new.items():
        if c not in seen:
            out.append(json.dumps(n, separators=(",", ":"), ensure_ascii=False))
            changed += 1
    return "\n".join(out) + ("\n" if out else ""), changed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="kit_ground")
    ap.add_argument("npz", type=Path, nargs="?", help="terrain_delta's terrain-applied.npz; a light kit has none, its LAND's weight is the region")
    ap.add_argument("--pin", nargs=3, action="append", required=True, metavar=("PLACE", "X", "Y"))
    ap.add_argument("--write", action="store_true", help="write each place's land.jsonl (its kit rows replaced)")
    ap.add_argument("--only", nargs="*", help="write only these places (the others' cells are still given away)")
    ap.add_argument("--land", type=Path, help="ProjectDraft/LAND.npz: the kit's heights; npz is then the region")
    ap.add_argument("--feet", nargs="*", type=Path, default=[], help="json lists of grounded-foot vertices [gx, gy]")
    ap.add_argument("--feet-of", nargs="*", default=[], help="places of this tree whose kit pieces' feet to read")
    ap.add_argument("--band", type=int, default=BAND)
    a = ap.parse_args(argv)
    if not a.npz and not a.land:
        ap.error("give terrain-applied.npz, or --land for a light kit")
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock(f"places kit_ground {','.join(p for p, _, _ in a.pin)}", world="none"):   # the world's land read whole
        return _run(a)


def _run(a) -> int:
    z = np.load(a.npz) if a.npz else None
    pins = {p: (float(x), float(y)) for p, x, y in a.pin}
    if a.land:
        land = dict(np.load(a.land))
        fine = z is None and "weight" not in land
        region = set() if fine else weighed(land) if z is None else {(int(round(x / STEP)), int(round(y / STEP))) for x, y, d in
                  zip(np.ravel(z["X"]), np.ravel(z["Y"]), np.ravel(z["applied"])) if np.isfinite(d) and round(d * UNITS / 8.0)}
        feet, dyke = set(), set()
        for f in a.feet:
            feet |= {tuple(v) for v in json.loads(f.read_text())}
        for place in () if fine else a.feet_of:
            feet |= grounded_feet(place, land, dyke)
        from tools.navmesh import world
        from tools.places.build import WORLD_DIR
        W = world.Land.load(WORLD_DIR)
        g, H = W.grid, np.array(W.finished(), np.float32)
        ours = lambda gx, gy: float(H[g.cy_top * 32 + 32 - gy, gx - g.cx0 * 32])   # noqa: E731 - units
        ch = fine_change(land, UNITS * np.array(json.loads(a.land.with_name("heights.json").read_text())["z"], float)) if fine else land_change(land, region, ours, feet, a.band, dyke)
        keys = sorted(ch)
        got = rows_by_place([k[0] * STEP for k in keys], [k[1] * STEP for k in keys], [ch[k] / UNITS for k in keys], pins,
                            held=held_cells(pins))
    else:
        got = rows_by_place(z["X"], z["Y"], z["applied"], pins, held=held_cells(pins))
    got, left = beside(got)
    for c, p in sorted(left.items()):
        print(f"cell {c}: {p} holds it: left to it, our edge brought to its height")
    for place, rows in got.items():
        n = sum(len(r["verts"]) for r in rows)
        print(f"{place}: {len(rows)} cells, {n} vertices changed")
        if a.write and (not a.only or place in a.only):
            f = ROOT / "newworld" / "places" / place / "land.jsonl"
            text, changed = merged(f.read_text() if f.exists() else "", rows)
            if changed:
                f.write_text(text)
            print(f"{place}: {changed} kit rows changed, added or dropped; every other line kept byte for byte")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
