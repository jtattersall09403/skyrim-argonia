"""The road's paint kept to the water's edge: a local patch of the ground paint over the fixed base.

    python3 -m tools.newworld.world.roadpatch apply --plugin out/newworld/plugin
    python3 -m tools.newworld.world.roadpatch check --plugin out/newworld/plugin

The base's paint (tools/newworld/world/texture.py) fades a road out toward water (ROAD_WATER: no road paint at the
waterline, the whole road 8.9 m inland), so the last metres of a road before a ford, a bank or a causeway's end carry
the bank's grassy materials and their grass. The patch rule: a road keeps its grassless paint to the water's edge.
Every vertex on a road's surface (the landcover's road distance within the class's half width, roadpaint.HALF_M,
less the ramp's inset PULL_E[0]), on
land (shore distance 0 or more) and inside the base's fade (shore under ROAD_WATER[1]) is painted wholly with the
quadrant's road materials, in the shares the base gives them there (the nearest such vertex's shares, or the road
set's common track, when the base gives the road nothing there); every other layer's opacity at that vertex is 0.
Any other vertex of the walked corridor (roadpatch.corridor: the half width plus a grass blade's reach,
GRASS_REACH_M) whose grassy materials pass GRASS_MAX is repainted the same way, so no grass grows on the
road or close enough beside it to lean over it.

The base (`<plugin>/tex/`) is pinned and never rewritten. Out: `<plugin>/patch/tex/<shard>` for each row of cells the
rule changes (the base's row, byte for byte, with the changed quadrants rewritten) and `<plugin>/patch/tex/manifest.json`
(the base's key, the quadrants changed, the rows written). The world file's writer reads a patched row in place of the
base's (tools/ArgoniaPlugin/NewWorld.cs TexRow). `check` proves every written row is the base's outside the patched
quadrants, that applying the rule again writes the same bytes, and that no road-surface vertex on land the rule reaches
keeps a grassy material's opacity, nor any vertex of the walked corridor (roadclear.paint_faults, over the patched rows).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

from tools.newworld.world import roadpaint as rp
from tools.newworld.world import texture as tx

Q = tx.Q
GRASS_MAX = 0.05  # the grassy materials' opacity a road-surface vertex may keep
# How far a grass blade reaches sideways from the point it grows on: the widest land grass the ground grows, its OBND
# half extent x (1 + its height range), measured by tools/newworld/world/grasscheck.py (the widest are TundraGrass01
# and FrozenMarshGrass01, 57 x 1.30 = 74 units). A road or a walk is grassless to its half width plus this (its walked
# corridor), so no blade grown beside it stands over it: the world's roads here, a place's paths in the places build
# (tools/places/build.py plan_paths) and the studio (path_paint.js GRASS_REACH_M).
GRASS_REACH_M = 1.06


def _atomic(p: Path, data: bytes) -> None:
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, p)


def quads(a: np.ndarray, nx: int) -> np.ndarray:
    """A row of cells' 33 vertex rows (y from the south) -> [nx, 4, Q, Q] (the shard's quadrant order)."""
    out = np.zeros((nx, 4, Q, Q) + a.shape[2:], a.dtype)
    for q in range(4):
        qy, qx = divmod(q, 2)
        for i in range(nx):
            out[i, q] = a[qy * 16:qy * 16 + Q, i * 32 + qx * 16:i * 32 + qx * 16 + Q]
    return out


class Fields:
    """The landcover's road, class and shore fields, read a row of cells at a time (y from the south)."""

    def __init__(self, lc: Path, grid: dict):
        self.g = grid
        self.road = np.load(lc / "road.npy", mmap_mode="r")
        self.cls = np.load(lc / "roadcls.npy", mmap_mode="r")
        self.shore = np.load(lc / "shore.npy", mmap_mode="r")
        self.flags = np.load(lc / "flags.npy", mmap_mode="r")

    def row(self, cy: int):
        n = (self.g["cy_top"] - cy) * 32
        nx = self.g["cells_x"]
        rd = quads(np.asarray(self.road[n:n + 33], np.float32)[::-1] / 10, nx)
        rc = quads(np.asarray(self.cls[n:n + 33])[::-1], nx)
        sh = quads(np.asarray(self.shore[n:n + 33], np.float32)[::-1] / 10, nx)
        land = quads((np.asarray(self.flags[n:n + 33])[::-1] & 1) == 0, nx)
        return rd, rc, sh, land


def surface(rd, rc, sh, land) -> np.ndarray:
    """Road-surface vertices on land: where the base paints the whole road (within the class's half width less the
    ramp's inset, roadpaint.PULL_E[0], as texcheck reads the surface), shore distance 0 or more."""
    half = np.where(rc == 1, rp.HALF_M["major"], rp.HALF_M["minor"]) + rp.PULL_E[0]
    return (rc > 0) & (rd < half) & land & (sh >= 0)


def corridor(rd, rc, sh, land) -> np.ndarray:
    """The walked corridor on land: the class's half width plus the reach of a grass blade (GRASS_REACH_M),
    shore distance 0 or more. No grass may grow here: a blade rooted at its edge leans no further than the surface."""
    half = np.where(rc == 1, rp.HALF_M["major"], rp.HALF_M["minor"]) + GRASS_REACH_M
    return (rc > 0) & (rd < half) & land & (sh >= 0)


def targets(rd, rc, sh, land) -> np.ndarray:
    """The vertices the rule repaints: the road's surface on land inside the base's fade toward water."""
    return surface(rd, rc, sh, land) & (sh < tx.ROAD_WATER[1])


def patch_quad(row: np.ndarray, maxl: int, slots: int, road_m: np.ndarray, common: int, T: np.ndarray,
               S: np.ndarray | None = None, grassy: np.ndarray | None = None) -> np.ndarray | None:
    """One quadrant's bytes with the target vertices T [Q, Q] painted wholly road, and every other surface vertex S
    whose grassy materials' opacity passes GRASS_MAX; None when it cannot show a road."""
    row = row.copy()
    n = int(row[0])
    mats = row[1:1 + maxl].astype(int)
    al = row[1 + maxl:].reshape(maxl - 1, Q * Q).astype(np.float32) / 255
    W = np.zeros((maxl, Q * Q), np.float32)
    W[1:n] = al[:n - 1]
    W[0] = np.clip(1 - W[1:n].sum(0), 0, 1)
    if S is not None and grassy is not None:
        gw = (W[:n] * grassy[mats[:n]][:, None]).sum(0).reshape(Q, Q)
        T = T | (S & (gw > GRASS_MAX))
        if not T.any():
            return row
    isroad = np.array([k < n and road_m[mats[k]] for k in range(maxl)])
    if not isroad.any():
        if n >= min(maxl, slots):
            return None
        mats[n] = common
        row[1 + n] = common
        isroad[n] = True
        n += 1
        row[0] = n
    t = T.reshape(-1)
    rw = np.where(isroad[:, None], W, 0)
    tot = rw.sum(0)
    have = tot > 1e-3
    share = np.zeros_like(rw)
    share[:, have] = rw[:, have] / tot[have]
    # a vertex the base gives the road nothing takes the nearest road vertex's shares, else the first road layer
    src = np.flatnonzero(have)
    first = int(np.flatnonzero(isroad)[0])
    for v in np.flatnonzero(t & ~have):
        if src.size:
            vy, vx = divmod(v, Q)
            sy, sx = np.divmod(src, Q)
            share[:, v] = share[:, src[np.argmin((sy - vy) ** 2 + (sx - vx) ** 2)]]
        else:
            share[first, v] = 1.0
    alpha = row[1 + maxl:].reshape(maxl - 1, Q * Q)
    for k in range(1, maxl):
        alpha[k - 1, t] = np.rint(share[k, t] * 255).astype(np.uint8) if k < n else 0
    row[1 + maxl:] = alpha.reshape(-1)
    return row


def plan(plugin: Path, lc: Path = tx.LC) -> tuple[dict[str, bytes], list, list]:
    """{shard: the base's row with the patched quadrants rewritten}, [patched (cx, cy, q)], [quadrants that cannot]."""
    from tools.newworld.world import texcheck as tc
    man = json.loads((plugin / "tex/manifest.json").read_text())
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    mats = json.loads((plugin / "tex/materials.json").read_text())
    road_m = np.array([bool(m.get("road")) for m in mats])
    grassy = np.array([bool(m["grass"]) for m in mats])
    ids = [m["id"] for m in mats]
    common = ids.index(rp.COMMON_TRACK) if rp.COMMON_TRACK in ids else int(np.flatnonzero(road_m)[0])
    maxl = int(man["max_layers"])
    qb = int(man["quad_bytes"])
    F = Fields(lc, g)
    nx = g["cells_x"]
    shards, done, cannot = {}, [], []
    for name in man["shards"]:
        cy = int(name[2:-4])
        fields = F.row(cy)
        T, Sf = targets(*fields), corridor(*fields)
        if not Sf.any():
            continue
        base = (plugin / "tex" / name).read_bytes()
        a = np.frombuffer(base, np.uint8).reshape(-1, qb).copy()
        changed = False
        for i in range(nx):
            for q in range(4):
                if not Sf[i, q].any():
                    continue
                new = patch_quad(a[i * 4 + q], maxl, tc.SLOTS, road_m, common, T[i, q], Sf[i, q], grassy)
                if new is None:
                    cannot.append((g["cx0"] + i, cy, q))
                elif not np.array_equal(new, a[i * 4 + q]):
                    a[i * 4 + q] = new
                    done.append((g["cx0"] + i, cy, q))
                    changed = True
        if changed:
            shards[name] = a.tobytes()
    return shards, done, cannot


def apply(plugin: Path, lc: Path = tx.LC) -> dict:
    shards, done, cannot = plan(plugin, lc)
    out = plugin / "patch/tex"
    out.mkdir(parents=True, exist_ok=True)
    for name, data in shards.items():
        p = out / name
        if not p.exists() or p.read_bytes() != data:
            _atomic(p, data)
    for p in out.glob("cy*.bin"):
        if p.name not in shards:
            p.unlink()
    man = json.loads((plugin / "tex/manifest.json").read_text())
    doc = {"base_key": man["key"], "rule": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16],
           "quadrants": [list(c) for c in done], "cannot": [list(c) for c in cannot], "shards": sorted(shards)}
    _atomic(out / "manifest.json", json.dumps(doc).encode())
    print(f"road paint patch: {len(done)} quadrants repainted to the water's edge in {len(shards)} rows of cells; "
          f"{len(cannot)} quadrants hold no free layer for a road")
    return doc


def check(plugin: Path, lc: Path = tx.LC) -> list[str]:
    from tools.newworld.world import roadclear
    man = json.loads((plugin / "tex/manifest.json").read_text())
    qb = int(man["quad_bytes"])
    out = plugin / "patch/tex"
    faults = []
    doc = json.loads((out / "manifest.json").read_text())
    if doc["base_key"] != man["key"]:
        faults.append(f"the road paint patch was laid on base {doc['base_key']}, the base is {man['key']}")
    want, done, _ = plan(plugin, lc)
    on_disk = {p.name for p in out.glob("cy*.bin")}
    if on_disk != set(want):
        faults.append(f"rows on disk {sorted(on_disk ^ set(want))[:4]} are not the patch's rows")
    g = json.loads((plugin / "land/manifest.json").read_text())["grid"]
    ok = {(c[0], c[1], c[2]) for c in done}
    for name in sorted(on_disk & set(want)):
        data = (out / name).read_bytes()
        if data != want[name]:
            faults.append(f"{name}: applying the patch again writes other bytes")
        base = (plugin / "tex" / name).read_bytes()
        cy = int(name[2:-4])
        for j in range(len(data) // qb):
            i, q = divmod(j, 4)
            if (g["cx0"] + i, cy, q) not in ok and data[j * qb:(j + 1) * qb] != base[j * qb:(j + 1) * qb]:
                faults.append(f"{name}: quadrant {g['cx0'] + i},{cy},{q} differs from the base outside the patch")
    faults += roadclear.paint_faults(plugin, lc)
    print(f"road paint patch check: {len(done)} quadrants, {len(on_disk)} rows: " + ("PASS" if not faults else "FAIL"))
    for f in faults[:20]:
        print(f"  FAIL {f}")
    return faults


def tex_row(plugin: Path, name: str) -> bytes:
    """The paint row the world file writes: the patch's when one is written, else the base's."""
    p = plugin / "patch/tex" / name
    return (p if p.exists() else plugin / "tex" / name).read_bytes()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("apply", "check"))
    ap.add_argument("--plugin", type=Path, default=Path("out/newworld/plugin"))
    ap.add_argument("--landcover", type=Path, default=tx.LC)
    a = ap.parse_args(argv)
    if a.cmd == "apply":
        apply(a.plugin, a.landcover)
        return 0
    return 1 if check(a.plugin, a.landcover) else 0


if __name__ == "__main__":
    sys.exit(main())
