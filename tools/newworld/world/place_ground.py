"""The ground under the built places, held and compared: the world run moves none of it without an order.

python3 -m tools.newworld.world.place_ground compare [--keep]
python3 -m tools.newworld.world.place_ground hold

The heights the game draws are the base, the hills and the patches (`heights`). `compare`, the world run's own last step,
sets them against the heights of the world file before (`out/newworld/place_ground/before.npz`) in every built place's own
cells and the four round them, and fails on a place whose ground moved with no row of
`newworld/sources/ground_ordered.jsonl` for it: {"place", "before": the digest of the heights the order was made against,
"up_to_m", "vertices", "why", "under_things": true where the order is for ground its things stand on}. An order is spent by the
run that carries it out: the next run's heights before have another digest. With `--keep` the heights that passed become the ones before.

`hold` writes `newworld/sources/roads/place_ground.jsonl`: the patch each vertex under a built place keeps whatever bed a
road's level line asks there, so the ground its things were set on stays. A road's bed passes through a place by its line
even where the place's own ground carries the walk and no road piece is laid; there the bed has no use. The held ground
eases into the bed over FEATHER vertices, and gives way within PIECE of a laid road piece, whose seat the bed is.
`roadkit.ground_patches` reads it.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import os
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HELD = REPO / "newworld/sources/roads/place_ground.jsonl"
ORDERED = REPO / "newworld/sources/ground_ordered.jsonl"
GRID, CELL, UPM, STEP = 128.0, 4096.0, 70.0, 8.0      # units: a vertex, a cell, a metre, a step of the land's heights
ROUND = 4               # cells round a place's own that are compared with it
FEATHER = 3             # vertices over which held ground eases into a road's bed
DECK = 1.2 * UPM        # a road piece this far over the land stands on its own posts
PIECE = 4.0 * UPM       # a laid road piece's reach: half its body across, and a little


def rows(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()] if p.exists() else []


def grid(out: Path) -> tuple[int, int, int, int]:
    """(rows, columns, the west edge and the north edge in vertices)."""
    g = json.loads((out / "plugin/land/manifest.json").read_text())["grid"]
    return g["height"], g["width"], round(g["origin_x"] / GRID), round(g["origin_y"] / GRID)


def patch(files, shape, x0: int, y0: int) -> np.ndarray:
    """The patch rows' change of each vertex, in units: a cell's rows add, and of the cells sharing a vertex the most stands."""
    per: dict = {}
    for f in files:
        for r in rows(Path(f)):
            cx, cy = r["cell"]
            for (i, j), dz in {(y0 - cy * 32 - row, cx * 32 + col - x0): dz for row, col, dz in r.get("verts") or []}.items():
                per.setdefault((i, j), collections.Counter())[cx, cy] += dz
    a = np.zeros(shape, np.float32)
    for (i, j), d in per.items():
        if 0 <= i < shape[0] and 0 <= j < shape[1]:
            a[i, j] = max(d.values(), key=abs)
    return a


def heights(out: Path, repo: Path = REPO, patched: bool = True) -> np.ndarray:
    """The land's heights in steps of 8 units, as the world file holds them (`patched` false: less every patch)."""
    H, W, x0, y0 = grid(out)
    a = np.array(np.load(out / "plugin/land/limited.npy", mmap_mode="r"), np.float32)
    if (out / "relief/delta.npy").exists():
        a += np.load(out / "relief/delta.npy", mmap_mode="r")
    if patched:
        a += patch((repo / "newworld/sources/ground_patches.jsonl", out / "roadkit/ground_patches.jsonl"), (H, W), x0, y0) / STEP
    return np.rint(a).astype(np.int32)


def digest(a: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(a, np.int32).tobytes()).hexdigest()[:16]


def places(repo: Path = REPO) -> list[str]:
    from tools.places import variant
    return list(variant.game_places(repo / "newworld/places"))


def under(pdir: Path) -> set[tuple[int, int]]:
    """The global vertices under a place: the corners of each quad a thing of it stands on, and its own land's vertices."""
    v: set = set()
    for r in rows(pdir / "spaces/exterior/refs.jsonl"):
        if r.get("pos") and not r.get("removed"):
            a, b = math.floor(r["pos"][0] / GRID), math.floor(r["pos"][1] / GRID)
            v |= {(a, b), (a + 1, b), (a, b + 1), (a + 1, b + 1)}
    for r in rows(pdir / "land.jsonl"):
        cx, cy = r["cell"]
        v |= {(cx * 32 + col, cy * 32 + row) for row, col, _ in r.get("verts") or []}
    return v


def laid(out: Path) -> np.ndarray:
    """Where the laid road pieces stand, in plan: those on the land, not a deck clear of it by DECK, which no bed seats."""
    H, W, x0, y0 = grid(out)
    z = heights(out) * STEP
    p = []
    for d in ("roads", "roadkit"):
        for f in sorted((out / "plugin/refs" / d).glob("cy*.jsonl")):
            for r in rows(f):
                i, j = y0 - round(r["y"] / GRID), round(r["x"] / GRID) - x0
                if d == "roadkit" or not (0 <= i < H and 0 <= j < W) or r["z"] - z[i, j] < DECK:
                    p.append((r["x"], r["y"]))
    return np.array(p, float).reshape(-1, 2)


def compare(before: np.ndarray, now: np.ndarray, x0: int, y0: int, ids: list[str], repo: Path = REPO) -> tuple[list[str], list[str]]:
    """(the places whose ground moved with no order for it, one line for each place whose ground moved)."""
    d, bad, said = now - before, [], []
    dig = digest(before)
    orders = {r["place"]: r for r in rows(repo / ORDERED.relative_to(REPO)) if r.get("before") == dig}
    for pid in ids:
        v = under(repo / "newworld/places" / pid)
        if not v:
            continue
        cells = {((a) // 32 + i, (b) // 32 + j) for a, b in v for i in range(-ROUND, ROUND + 1) for j in range(-ROUND, ROUND + 1)}
        m = np.zeros_like(d, bool)
        for cx, cy in cells:
            i, j = y0 - (cy + 1) * 32, cx * 32 - x0
            m[max(i, 0):max(i + 33, 0), max(j, 0):max(j + 33, 0)] = True
        ch = np.abs(d[m])
        n, up = int((ch > 0).sum()), float(ch.max(initial=0)) * STEP / UPM
        if not n:
            continue
        own = [abs(int(d[y0 - b, a - x0])) for a, b in v if 0 <= y0 - b < d.shape[0] and 0 <= a - x0 < d.shape[1]]
        t, tu = sum(x > 0 for x in own), max(own, default=0) * STEP / UPM
        o = orders.get(pid)
        ok = o and n <= o["vertices"] and up <= o["up_to_m"] + 0.01 and (not t or o.get("under_things"))
        said.append(f"{pid}: {n} heights moved in its cells and {ROUND} round, at most {up:.2f} m; under its things and own land {t}, "
                    f"at most {tu:.2f} m: " + (f"ordered ({o['why']})" if ok else "NOT ORDERED"))
        if not ok:
            bad.append(pid)
    return bad, said


def hold(before: np.ndarray, out: Path, ids: list[str], repo: Path = REPO) -> list[dict]:
    """The held rows: {place, verts: [[x, y, the patch in units, how far it stands over the bed (1 whole)]]}. Written from the
    layer as the level lines alone make it, so run `roadkit patches` with no held file first."""
    from scipy.spatial import cKDTree
    H, W, x0, y0 = grid(out)
    free, now = heights(out, repo, patched=False), heights(out, repo)
    pieces = laid(out)
    near = cKDTree(pieces) if len(pieces) else None
    keep: dict = {}
    every: set = set()      # a vertex under any place is held or as it was, never eased
    for pid in ids:
        v = under(repo / "newworld/places" / pid)
        every |= v
        for a, b in v:
            i, j = y0 - b, a - x0
            if 0 <= i < H and 0 <= j < W and before[i, j] != now[i, j]:
                keep[a, b] = (int(before[i, j] - free[i, j]) * int(STEP), pid)
    got: dict = {}
    for (a, b), (dz, pid) in keep.items():
        for i in range(-FEATHER, FEATHER + 1):
            for j in range(-FEATHER, FEATHER + 1):
                k = (a + i, b + j)
                w = 1.0 if not (i or j) else round(1 - math.hypot(i, j) / (FEATHER + 1), 2)
                if w > 0 and (k not in every or not (i or j)) and w > got.get(k, (0, 0))[1]:
                    got[k] = (dz, w, pid)
    by = collections.defaultdict(list)
    for (a, b), (dz, w, pid) in sorted(got.items()):
        if near is None or near.query([a * GRID, b * GRID])[0] > PIECE:
            by[pid].append([a, b, dz, w])
    return [{"place": p, "why": "the ground its things stand on, which no road's bed moves", "verts": v} for p, v in sorted(by.items())]


def held(path: Path = HELD) -> dict[tuple[int, int], tuple[float, float]]:
    """Each held vertex: (its patch in units, its share over the bed's)."""
    return {(a, b): (dz, w) for r in rows(path) for a, b, dz, w in r["verts"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("compare", "hold"))
    ap.add_argument("--out", type=Path, default=REPO / "out/newworld")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args(argv)
    f = a.out / "place_ground/before.npz"
    if not f.exists():
        print(f"place ground: no heights of the world file before ({f}): nothing to compare with", flush=True)
        if a.cmd == "compare" and a.keep:
            f.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(f, heights=heights(a.out))
        return int(a.cmd == "hold")
    before = np.load(f)["heights"]
    _, _, x0, y0 = grid(a.out)
    if a.cmd == "hold":
        got = hold(before, a.out, places())
        HELD.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in got))
        print("place ground: held", {r["place"]: len(r["verts"]) for r in got})
        return 0
    now = heights(a.out)
    bad, said = compare(before, now, x0, y0, places())
    print(f"place ground: against the world file before ({digest(before)}), {int((now != before).sum())} heights moved in the world")
    for s in said:
        print("  " + s)
    print(f"place ground: {'FAIL: ' + ', '.join(bad) if bad else 'PASS'}", flush=True)
    if bad:
        return 1
    if a.keep and (now != before).any():
        tmp = f.with_name("next.npz")
        np.savez_compressed(tmp, heights=now)
        os.replace(tmp, f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
