"""How tall the grass the engine grows on our painted ground stands, sample by sample, so a small animal is put where a
walker can see it (docs/design/ecology.md, Seen, not only there).

The painted ground is the world's texture shards (out/newworld/plugin/tex, texture.py's layout: per cell four 17x17
quadrants, a base material and up to five alpha layers); each material's grass list is materials.json's; each grass's
blades stand between its mesh's top and that times (1 + its height range) (newworld/sources/ecology/grass_heights.json,
measured from the meshes). A sample's grass height is the density-weighted median blade over the materials painted
there, weighted by their opacity.

    python -m tools.newworld.ecology.grass measure OUT.json   # the grass table, on the build VM (meshes and resolver)
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
TEX = REPO / "out/newworld/plugin/tex"
TABLE = REPO / "newworld/sources/ecology/grass_heights.json"
Q, MAXL = 17, 6
QB = 1 + MAXL + (MAXL - 1) * Q * Q      # bytes a quadrant (texture.py QBYTES)
BINS = np.arange(0, 400, 2.0)           # blade heights, 2-unit bins
CELL = 4096.0
STEP = 128.0                            # units between vertices


@lru_cache(maxsize=1)
def _setup(tex: str = str(TEX)):
    t = Path(tex)
    grid = json.loads((t.parent / "land/manifest.json").read_text())["grid"]
    mats = json.loads((t / "materials.json").read_text())
    gr = json.loads(TABLE.read_text())["grasses"]
    by_edid = {k.split(":", 1)[1]: v for k, v in gr.items()}   # a Tropical Skyrim override keys a Skyrim.esm grass

    def hist(g: str) -> np.ndarray:
        v = gr.get(g) or by_edid.get(g.split(":", 1)[1])
        if not v or v.get("under_water"):     # under the surface: hides nothing a walker looks for there
            return np.zeros(len(BINS))
        lo, hi = v["zmax"], v["zmax"] * (1 + v["height_range"])
        h = np.clip(np.minimum(BINS + 2, hi) - np.maximum(BINS, lo), 0, None) if hi > lo else \
            ((BINS <= lo) & (lo < BINS + 2)).astype(float)
        return v["density"] * h / max(h.sum(), 1e-9)
    H = np.stack([sum((hist(g) for g in m.get("grass", [])), np.zeros(len(BINS))) for m in mats])
    return grid["cx0"], len(mats), H


def _weights(cx: int, cy: int, tex: Path) -> np.ndarray | None:
    """[33*33, materials] opacity of each material at each vertex, y from the south, as the engine adds the layers."""
    cx0, nm, _ = _setup(str(tex))
    f = tex / f"cy{cy:+04d}.bin"
    if not f.exists():
        return None
    with f.open("rb") as fh:
        fh.seek((cx - cx0) * 4 * QB)
        b = fh.read(4 * QB)
    if len(b) < 4 * QB:
        return None
    mat = np.full((33, 33, MAXL), 255, np.int16)
    w = np.zeros((33, 33, MAXL), np.float32)
    for qi, (qy, qx) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):   # BL, BR, TL, TR
        o = qi * QB
        al = np.frombuffer(b, np.uint8, (MAXL - 1) * Q * Q, o + 1 + MAXL).reshape(MAXL - 1, Q, Q) / 255.0
        sl = (slice(qy * 16, qy * 16 + Q), slice(qx * 16, qx * 16 + Q))
        for k in range(b[o]):
            mat[sl + (k,)] = b[o + 1 + k]
            if k:
                w[sl + (k,)] = al[k - 1]
        w[sl + (0,)] = np.clip(1 - w[sl][..., 1:].sum(-1), 0, 1)
    W = np.zeros((33 * 33, nm), np.float32)
    m, ww = mat.reshape(-1, MAXL), w.reshape(-1, MAXL)
    for k in range(MAXL):
        ok = m[:, k] != 255
        np.add.at(W, (np.nonzero(ok)[0], m[ok, k]), ww[ok, k])
    return W


@lru_cache(maxsize=4096)
def cell(cx: int, cy: int, tex: str = str(TEX)) -> np.ndarray | None:
    """[33, 33] the median blade height (units) at each vertex of the cell, row 0 the south edge; 0 where no grass."""
    W = _weights(cx, cy, Path(tex))
    if W is None:
        return None
    M = W @ _setup(tex)[2]
    tot = M.sum(1)
    c = np.cumsum(M, 1) / np.maximum(tot[:, None], 1e-12)
    p = BINS[np.minimum((c < 0.5).sum(1), len(BINS) - 1)] + 1.0
    p[tot < 1e-9] = 0.0
    return p.reshape(33, 33)


def at(x: np.ndarray, y: np.ndarray, tex: str = str(TEX)) -> np.ndarray:
    """The median blade height at world points, between the four vertices round each; 0 where the ground is not
    painted."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = np.zeros(x.shape)
    cxs, cys = np.floor(x / CELL).astype(int), np.floor(y / CELL).astype(int)
    for cx, cy in set(zip(cxs.ravel().tolist(), cys.ravel().tolist())):
        g = cell(cx, cy, tex)
        if g is None:
            continue
        m = (cxs == cx) & (cys == cy)
        fi = np.clip((x[m] - cx * CELL) / STEP, 0, 32)
        fj = np.clip((y[m] - cy * CELL) / STEP, 0, 32)
        i0, j0 = np.minimum(fi.astype(int), 31), np.minimum(fj.astype(int), 31)
        ti, tj = fi - i0, fj - j0
        out[m] = (g[j0, i0] * (1 - ti) * (1 - tj) + g[j0, i0 + 1] * ti * (1 - tj)
                  + g[j0 + 1, i0] * (1 - ti) * tj + g[j0 + 1, i0 + 1] * ti * tj)
    return out


def measure(out: Path) -> None:
    """Each grass our materials carry: density, mesh top and height range (needs the meshes and the resolver)."""
    import struct
    from tools.argonia_world.esm import Plugin
    from tools.newworld.world import grasscheck as gc, texture as tx
    from tools.places.assets import nifglb
    from tools.places.assets.resolve import Resolver
    res, census = Resolver(), {g["edid"]: g for g in json.loads(Path(gc.CENSUS).read_text())["grasses"]}
    plugins, rows = {}, {}
    for k in sorted({g for m in tx.material_rows() for g in m["grass"]}):
        c = census.get(k.split(":", 1)[1])
        if not c or not c["mesh"]:
            continue
        zs = [(np.asarray(s["P"], float) @ np.asarray(s["m"], float).reshape(3, 4)[:, :3].T
               + np.asarray(s["m"], float).reshape(3, 4)[:, 3])[:, 2].max()
              for s in nifglb.dump(res.read(c["mesh"]))["shapes"] if not s.get("hidden") and s["verts"]]
        if c["winner"] not in plugins:
            plugins[c["winner"]] = {r.edid: r for r in Plugin.read(gc.DATA / c["winner"], {"GRAS"}).records("GRAS")}
        d = plugins[c["winner"]][c["edid"]].sub("DATA")
        if zs:
            rows[k] = {"density": d[0], "zmax": round(float(max(zs)), 1),
                       "height_range": round(struct.unpack_from("<f", d, 16)[0], 3)}
    about = json.loads(TABLE.read_text())["about"] if TABLE.exists() else ""
    Path(out).write_text(json.dumps({"about": about, "grasses": rows}, indent=1) + "\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["measure"] and len(sys.argv) == 3:
        sys.path.insert(0, str(REPO))
        measure(Path(sys.argv[2]))
    else:
        print(__doc__)
