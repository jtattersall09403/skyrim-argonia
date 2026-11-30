"""The Argonian room kit's shells measured as units (place-rooms, Each household its own room, step 1).

A shell is one unit with the pieces its source cell lays over it to be a room (the floor boards over a pod's dirt
bowl, a fixed stair): the unit's `with` list. Its true walking height (`floor_z`), its walkable outline
(`floor_shape`), whether it has an upper level and where its source door lands one (`door`) are measured from the
real triangles of the shell and those pieces by casting down at a grid, never from bounds. The layouts are then
laid inside that outline: each partition run ends on a wall, each doorway stays clear of the door's arrival.

    python -m tools.places.kit.floor [--write]      measure every shell and re-lay its layouts
"""
from __future__ import annotations

import glob
import json
import math
import sys
from pathlib import Path

import numpy as np

from tools.places.kit import geometry, turn, world_tris

ROOT = Path(__file__).resolve().parents[3]
KIT = ROOT / "newworld/sources/rooms/argonian-kit.json"
BUNDLES = ROOT / "out/places/bundles"
CATALOGUE = ROOT / "out/places/catalogue/bases.jsonl"
STEP = 24.0                 # the casting grid
HEAD = 150.0                # headroom a person stands under
CLEAR_DOOR = 100.0          # a doorway keeps this far from the shell door's arrival (about 1.4 m)
SCALE = (0.9, 1.12)         # a partition run's uniform scale
OVERLAP = 12.0              # a run's ends go this far into the wall
UNITS_M2 = 71.4 ** 2


def catalogue() -> dict:
    out = {}
    for line in CATALOGUE.open():
        r = json.loads(line)
        out[r["key"]] = r
    return out


_MESH: dict = {}


def mesh(model: str):
    from tools.places.assets.nifglb import dump
    from tools.places.assets.resolve import default, norm
    if model not in _MESH:
        b = default().read(norm(model, "meshes"))
        try:
            _MESH[model] = geometry(dump(b)) if b else None
        except ValueError:
            _MESH[model] = None
    return _MESH[model]


def source_cell(shell: dict, cat: dict) -> dict | None:
    """The cell that lays this shell (a shell ref at a quarter turn) with the most refs: {bundle, space, refs, shell}."""
    best = None
    for f in glob.glob(str(BUNDLES / "src.*/spaces/*/refs.jsonl")):
        txt = Path(f).read_text()
        pat = f'"base":"{shell["key"]}"'
        if pat not in txt:
            continue
        refs = [json.loads(line) for line in txt.splitlines() if line.strip()]
        sh = [r for r in refs if r["base"] == shell["key"]]
        if not sh:
            continue
        rz = sh[0]["rot"][2]
        if abs((rz / (math.pi / 2)) - round(rz / (math.pi / 2))) > 0.02:
            continue
        cand = {"file": f, "refs": refs, "shell": sh[0]}
        cand["n"] = len(unit_pieces(cand, cat, shell["bounds"]))
        # the plainest laying: fewest floor and stair pieces over the shell (a player home stacks levels), at least one
        # when any cell lays one, then the fewest refs
        key = (cand["n"] == 0, cand["n"], len(refs))
        if best is None or key < best["key"]:
            best = dict(cand, key=key)
    return best


def to_local(shell_ref: dict, pos, rot_z: float) -> tuple[list, float]:
    """A world pose in the cell as local to the shell at its origin, heading 0."""
    rz = shell_ref["rot"][2]
    d = np.asarray(pos, float) - np.asarray(shell_ref["pos"], float)
    c, s = math.cos(rz), math.sin(rz)       # the inverse of the cell's clockwise turn
    x, y = d[0] * c - d[1] * s, d[0] * s + d[1] * c
    return [round(float(x), 1), round(float(y), 1), round(float(d[2]), 1)], rot_z - rz


def unit_pieces(cell: dict, cat: dict, bounds=None) -> list[dict]:
    """The floor statics and fixed stairs the cell lays over the shell: thin wide upward things low in the shell, and
    stairs, within its footprint."""
    sh = cell["shell"]
    out = []
    for r in cell["refs"]:
        c = cat.get(r["base"]) or {}
        if r is sh or r["kind"] not in ("building", "static") or not c.get("bounds") or not c.get("model"):
            continue
        (x0, y0, z0), (x1, y1, z1) = c["bounds"]
        thin = (z1 - z0) <= 45 and (x1 - x0) >= 150 and (y1 - y0) >= 150
        stair = "stair" in (c.get("edid") or "").lower() or "stair" in c["model"].lower()
        if not (thin or stair):
            continue
        pos, rot = to_local(sh, r["pos"], r["rot"][2])
        if bounds is not None:       # over this shell: inside its footprint and its lower half
            (bx0, by0, bz0), (bx1, by1, bz1) = bounds
            if not (bx0 <= pos[0] <= bx1 and by0 <= pos[1] <= by1 and bz0 <= pos[2] <= bz0 + (bz1 - bz0) / 2):
                continue
        out.append({"base": r["base"], "edid": c.get("edid"), "model": c["model"], "pos": pos, "rot_z": round(rot, 4),
                    "scale": r.get("scale", 1.0), "why": "floor" if thin and not stair else "stair"})
    return out


def unit_tris(shell: dict, pieces: list[dict]) -> np.ndarray:
    got = []
    for model, pos, rz, sc in [(shell["model"], [0, 0, 0], 0.0, 1.0)] + [(p["model"], p["pos"], p["rot_z"], p["scale"]) for p in pieces]:
        m = mesh(model)
        if m is not None:
            got.append(world_tris(*m, pos, rz, sc))
    return np.concatenate(got)


def cast(tris: np.ndarray) -> dict:
    """{(i, j): (ups, any)}: per grid cell the upward surfaces' heights and every surface's, in order."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    n = np.cross(b - a, c - a)
    ln = np.linalg.norm(n, axis=1)
    nz = n[:, 2] / np.maximum(ln, 1e-9)
    cells: dict = {}
    for k in np.nonzero(ln > 1e-6)[0]:
        A, B, C = tris[k]
        lo, hi = np.minimum(np.minimum(A, B), C), np.maximum(np.maximum(A, B), C)
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-9:
            continue
        for i in range(int(np.floor(lo[0] / STEP)), int(np.floor(hi[0] / STEP)) + 1):
            for j in range(int(np.floor(lo[1] / STEP)), int(np.floor(hi[1] / STEP)) + 1):
                x, y = (i + 0.5) * STEP, (j + 0.5) * STEP
                l1 = ((B[1] - C[1]) * (x - C[0]) + (C[0] - B[0]) * (y - C[1])) / d
                l2 = ((C[1] - A[1]) * (x - C[0]) + (A[0] - C[0]) * (y - C[1])) / d
                if min(l1, l2, 1 - l1 - l2) < -1e-6:
                    continue
                z = float(l1 * A[2] + l2 * B[2] + (1 - l1 - l2) * C[2])
                e = cells.setdefault((i, j), ([], []))
                e[1].append(z)
                if nz[k] > 0.5:
                    e[0].append(z)
    return cells


def hull(pts: list) -> list:
    P = sorted(set(map(tuple, pts)))
    if len(P) < 3:
        return [list(p) for p in P]

    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    lo, up = half(P), half(P[::-1])
    return [list(p) for p in lo[:-1] + up[:-1]]


def area(poly: list) -> float:
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2


def inside(poly: list, x: float, y: float, margin: float = 0.0) -> bool:
    """Point in a convex counter-clockwise polygon, `margin` units in from every edge (a negative margin lets it out)."""
    for i in range(len(poly)):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % len(poly)]
        ex, ey = bx - ax, by - ay
        if (ex * (y - ay) - ey * (x - ax)) / max(math.hypot(ex, ey), 1e-9) < margin:
            return False
    return True


def measure(shell: dict, cat: dict) -> dict:
    cell = source_cell(shell, cat)
    pieces = unit_pieces(cell, cat, shell["bounds"]) if cell else []
    tris = unit_tris(shell, pieces)
    cells = cast(tris)
    low: dict = {}
    levels = 0
    for key, (ups, anyz) in cells.items():
        anyz = sorted(anyz)
        valid = []
        for z in sorted(ups):
            nxt = next((q for q in anyz if q > z + 3), None)
            if nxt is not None and nxt - z >= HEAD:
                valid.append(z)
        if valid:
            low[key] = valid[0]
            if valid[-1] - valid[0] >= 80:
                levels += 1
    zs = np.array(list(low.values()))
    mode = np.bincount(np.round((zs - zs.min()) / 4).astype(int)).argmax() * 4 + zs.min()
    floor_z = float(np.median(zs[np.abs(zs - mode) <= 12]))
    on = {k for k, z in low.items() if abs(z - floor_z) <= 20}
    corners = [[(i + dx) * STEP, (j + dy) * STEP] for i, j in on for dx in (0, 1) for dy in (0, 1)]
    shape = hull(corners)
    out = {"with": [{k: p[k] for k in ("base", "edid", "pos", "rot_z", "scale", "why")} for p in pieces],
           "floor_z": round(floor_z, 1), "floor_shape": [[round(x), round(y)] for x, y in shape],
           "floor_area_m2": round(area(shape) / UNITS_M2, 1), "floor_cells_m2": round(len(on) * STEP * STEP / UNITS_M2, 1),
           "upper_levels": levels >= 20, "source_cell": None}
    out["_on"] = on
    if cell:
        out["source_cell"] = Path(cell["file"]).parent.parent.parent.name.removeprefix("src.") + "/" + Path(cell["file"]).parent.name
        doors = [r for r in cell["refs"] if r["kind"] == "door" and (r.get("door") or {}).get("to_space") == "exterior"]
        if doors:
            d = doors[0]
            pos, rot = to_local(cell["shell"], d["pos"], d["rot"][2])
            into = None
            for f in glob.glob(str(BUNDLES / "src.*/spaces/*/refs.jsonl")):
                t = Path(f).read_text()
                if d["id"] in t:
                    for line in t.splitlines():
                        if d["id"] in line:
                            r = json.loads(line)
                            if (r.get("door") or {}).get("to_ref") == d["id"] and r["door"].get("to_pos"):
                                into = r["door"]["to_pos"]
                    if into:
                        break
            if into:
                arr, _ = to_local(cell["shell"], into, 0.0)
            else:
                arr = [round(pos[0] - 128 * math.sin(rot), 1), round(pos[1] - 128 * math.cos(rot), 1), pos[2]]
            out["door"] = {"base": d["base"], "pos": pos, "rot_z": round(rot, 4), "arrival": arr}
    return out


# ---- the layouts, laid inside the outline ----

def column(on: set, axis: str, v: float) -> tuple[float, float] | None:
    """The longest floor stretch along the line axis=v ('y': a run along Y at x = v), cell edge to cell edge."""
    i = int(math.floor(v / STEP))
    cs = sorted(j for (a, j) in on if a == i) if axis == "y" else sorted(a for (a, j) in on if j == i)
    best, run = None, None
    for c in cs:
        if run and c == run[1] + 1:
            run[1] = c
        else:
            run = [c, c]
        if best is None or run[1] - run[0] > best[1] - best[0]:
            best = list(run)
    return None if best is None else (best[0] * STEP, (best[1] + 1) * STEP)


def door_clear(poly_pts: list, arrival, centre, along: str) -> bool:
    """The doorway segment (about 100 wide) at `centre` along the run keeps CLEAR_DOOR from the arrival."""
    if arrival is None:
        return True
    cx, cy = centre
    ax, ay = arrival[:2]
    if along == "y":
        dy = max(abs(ay - cy) - 50.0, 0.0)
        return math.hypot(ax - cx, dy) >= CLEAR_DOOR
    dx = max(abs(ax - cx) - 50.0, 0.0)
    return math.hypot(dx, ay - cy) >= CLEAR_DOOR


def lay_run(on: set, axis: str, v: float, arrival, with_door: bool, free_end: bool = False):
    """One run on the line: (pieces, doorway centre) or None. A door run is n equal pieces (one the door piece) from
    wall to wall, scaled uniformly within SCALE; a free-ended run is one unscaled wall from the wall farthest from
    the arrival, leaving a gap to walk through."""
    col = column(on, axis, v)
    if col is None:
        return None
    lo, hi = col[0] - OVERLAP, col[1] + OVERLAP
    L = hi - lo
    head = 90 if axis == "y" else 0
    z = None

    def row(c, door, s):
        pos = [round(v, 1), round(c, 1)] if axis == "y" else [round(c, 1), round(v, 1)]
        return {"piece": "MurkmireHousePartionIntWall03Door" if door else "MurkmireHousePartionIntWall03", "pos": pos + [z],
                "heading": head, "door": door, "scale": None}
    if free_end:
        far_lo = arrival is None or (abs(lo - (arrival[1] if axis == "y" else arrival[0])) >= abs(hi - (arrival[1] if axis == "y" else arrival[0])))
        c = lo + 128 if far_lo else hi - 128
        gap_c = (hi + (lo + 256)) / 2 if far_lo else (lo + (hi - 256)) / 2
        gap = L - 256
        centre = (v, gap_c) if axis == "y" else (gap_c, v)
        if gap < 150 or not door_clear(None, arrival, centre, axis):
            return None
        r = row(c, False, 1.0)
        r["scale"] = 1.0
        return [r], centre
    best = None
    for n in range(1, 9):
        s = L / (256.0 * n)
        if not (SCALE[0] <= s <= SCALE[1]):
            continue
        for k in range(n):         # the door piece's place in the run
            c = lo + (k + 0.5) * 256.0 * s
            centre = (v, c) if axis == "y" else (c, v)
            if not door_clear(None, arrival, centre, axis):
                continue
            score = (abs(s - 1.0), abs(k - (n - 1) / 2))
            if best is None or score < best[0]:
                best = (score, n, s, k)
    if best is None:
        return None
    _, n, s, k = best
    rows = []
    for i in range(n):
        r = row(lo + (i + 0.5) * 256.0 * s, i == k, round(s, 3))
        r["scale"] = round(s, 3)
        rows.append(r)
    c = lo + (k + 0.5) * 256.0 * s
    return rows, ((v, c) if axis == "y" else (c, v))


def relay(shell: dict, m: dict) -> tuple[list, list]:
    """The kept layouts (each laid inside the outline at floor_z) and the dropped, each with its reason."""
    on, z = m["_on"], m["floor_z"]
    arr = (m.get("door") or {}).get("arrival")
    xs = [p[0] for p in m["floor_shape"]]
    ys = [p[1] for p in m["floor_shape"]]
    axis = "y" if (max(xs) - min(xs)) >= (max(ys) - min(ys)) else "x"
    lo, hi = (min(xs), max(xs)) if axis == "y" else (min(ys), max(ys))
    kept, dropped = [], []
    olds = list(shell["layouts"]) + [{"name": d["name"], "rooms": d["rooms"], "pieces": [1]} for d in shell.get("layouts_dropped", [])]
    for old in olds:
        name, rooms = old["name"], old["rooms"]
        if not old["pieces"]:
            kept.append({"name": name, "rooms": rooms, "pieces": [], "doorways": [], "measured": "none needed"})
            continue
        fr = [0.38] if rooms == 2 else [0.30, 0.68] if rooms == 3 else [0.38]
        if "partion" in shell["edid"].lower() or "partitioned" in name:
            dropped.append({"name": name, "rooms": rooms, "why": "the shell's own mesh already holds its partitions; laying more would stack walls on walls"})
            continue
        free = name.startswith("screened")
        runs, doorways, why = [], [], None
        for f in fr:
            got = None
            for off in sorted(range(-160, 161, 16), key=abs):
                v = round((lo + (hi - lo) * f + off) / 16) * 16
                if runs and abs(v - runs[-1][1]) < 200:
                    continue
                if min(v - lo, hi - v) < 180:
                    continue
                got = lay_run(on, axis, v, arr, True, free_end=free)
                if got:
                    runs.append((got, v))
                    break
            if not got:
                why = (f"no partition line of the outline ends on walls with a doorway or gap at least 1 m from the arrival "
                       f"({'a free-ended wall' if free else 'a door run'} at {int(f * 100)}% across a {int(hi - lo)}-unit shell)")
                break
        if why:
            dropped.append({"name": name, "rooms": rooms, "why": why})
            continue
        pieces = []
        for (rows, centre), v in runs:
            for r in rows:
                r["pos"][2] = z
                pieces.append(r)
            doorways.append([round(centre[0], 1), round(centre[1], 1)])
        kept.append({"name": name, "rooms": rooms, "pieces": pieces, "doorways": doorways,
                     "measured": "laid inside floor_shape at floor_z from the real triangles; each run ends on a wall, each doorway "
                                 f"is {int(CLEAR_DOOR)}+ units from the door's arrival"})
    return kept, dropped


def main(argv: list[str]) -> int:
    kit = json.loads(KIT.read_text())
    cat = catalogue()
    table = []
    for s in kit["shells"]:
        m = measure(s, cat)
        kept, dropped = relay(s, m)
        on = m.pop("_on")
        for k in ("with", "floor_z", "floor_shape", "floor_area_m2", "floor_cells_m2", "upper_levels", "source_cell", "door"):
            s.pop(k, None)
        for k in ("floor_rect",):
            s.pop(k, None)
        s.update({k: v for k, v in m.items()})
        s["layouts"], s["layouts_dropped"] = kept, dropped
        table.append((s["edid"], m["floor_area_m2"], m["floor_z"], len(m["with"]), m["upper_levels"], len(kept), len(dropped)))
        print(f"{s['edid']:34} area {m['floor_area_m2']:6.1f} z {m['floor_z']:7.1f} with {len(m['with'])} upper {m['upper_levels']!s:5} kept {len(kept)} dropped {len(dropped)} door {bool(m.get('door'))}")
    cls = {"small": [], "medium": [], "large": []}
    for s in kit["shells"]:
        a = s["floor_area_m2"]
        cls["small" if a < 100 else "medium" if a < 200 else "large"].append(s)
    for c, ss in cls.items():
        print(c, "shells", len(ss), "plans", sum(len(s["layouts"]) for s in ss), "per place", sum(min(3, len(s["layouts"])) for s in ss))
    if "--write" in argv:
        kit["about"] = ("The Argonian room kit: paired one-piece interior shells (KotM, Cipactli, ArgonianLakeHouse) with the partitions that "
                        "subdivide them, indexed from the catalogue (out/places/catalogue/bases.jsonl) by model path. A shell is one unit with "
                        "the pieces its source cell lays over it (`with`: floor boards, fixed stairs; positions local to the shell at its origin, "
                        "heading 0). `floor_z` (the walking height), `floor_shape` (the walkable outline, a convex polygon), `upper_levels` and "
                        "`door` (the source door's spot and where one lands) are measured from the real triangles of shell and `with` pieces "
                        "(tools.places.kit.floor), never from bounds. Layout pieces are laid inside floor_shape at floor_z, each run ending on a "
                        "wall, each `doorways` point at least 100 units from the door's arrival; a layout that cannot be laid is listed in "
                        "`layouts_dropped` with why. Only the plain wall (Wall03) and its door piece (Wall03Door) are used as partitions; the "
                        "Wall02 and Wall01 pieces are parts of the partition shells and hang off their own origin. Positions are local to a "
                        "shell placed at its origin, heading 0; `heading` is clockwise from above; `scale` is uniform.")
        KIT.write_text(json.dumps(kit, indent=1) + "\n")
        print("written", KIT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
