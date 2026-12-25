"""The town ware built with the kit's own steps, and looked at.

    python -m tools.places.ware build [--only Name ...]    made, read back, set among our own models; with --only a trial that
                                                           sets nothing, unless --install is given as well
    python -m tools.places.ware sheet [--out JPG]          every piece drawn with its size and its triangles

Runs in the kit's interpreter. What it writes is derived (~/.argonia/derived/argonia-gideon, never committed): the
models share the textures the city's own houses wear, so a room of ours draws with the materials it has loaded.
"""
from __future__ import annotations

import itertools
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KIT = Path(os.environ.get("ARGONIA_KIT", "/home/ubuntu/codex-city-kit-builder"))
PY = KIT / ".venv" / "bin" / "python"
SITE = KIT / "work" / "Gideon"
WRITER = KIT / "work" / "scratch" / "nifwrite"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
NAMESPACE = "townware"
OUT = DERIVED / f"argonia-{NAMESPACE}"
MADE = Path.home() / ".argonia" / "cache" / "ware"


# clay, cloth, basketry and iron round over their facets; past this angle between two faces an edge is an edge
ROUNDED = dict(glaze=50, fired=48, smoked=48, ivory=62, wicker=48, rush=60, straw=62, cord=70, iron=40, madder=70, linen=62, indigo=70, fleece=70)

# cloths the kit has no map for: its ivory cloth steeped in a colour the vertices carry (the kit's own stain, finish.py),
# so a dye costs no texture. deep and worn are linear, 0 to 255
DYES = dict(linen={"substrate": "ivory", "deep": [138, 111, 84], "worn": [168, 140, 110]},
            indigo={"substrate": "ivory", "deep": [16, 33, 52], "worn": [30, 54, 74]},
            fleece={"substrate": "ivory", "deep": [45, 30, 21], "worn": [70, 50, 36]})


def kit_path():
    for p in (SITE / "src",):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    if str(ROOT) not in sys.path:
        sys.path.append(str(ROOT))
    import finish
    finish.STAINS.update(DYES)


def faced_out(groups: dict, rays: int = 60000) -> tuple[dict, dict]:
    """The same faces, each turned to whoever looks at the piece: the game draws a face from its front alone, and one wound
    the other way is a hole. {material: vertices (x, y, z, nx, ny, nz, u, v), three to a face} -> (the same, {material: the
    square metres turned}). Read by looking at the piece from all round it: a face met from behind and never from before."""
    import numpy as np

    from tools.places.placing.geom import Rays
    T = np.concatenate([v[:, :3].reshape(-1, 3, 3) for v in groups.values()]).astype(float)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    area, g = np.linalg.norm(n, axis=1) / 2, np.random.default_rng(7)
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    way = g.normal(size=(rays, 3))
    way /= np.linalg.norm(way, axis=1)[:, None]
    at = T[g.choice(len(T), rays, p=(area + 1e-9) / (area + 1e-9).sum())].mean(1)      # every face is aimed at, the small as the large
    eye = at + way * (np.linalg.norm(hi - lo) + 1.0)
    _t, tri, _n = Rays(T.astype("f4")).cast(eye, -way)
    back = np.einsum("ij,ij->i", n[np.maximum(tri, 0)], -way) > 0
    behind = np.bincount(tri[(tri >= 0) & back], minlength=len(T))
    before = np.bincount(tri[(tri >= 0) & ~back], minlength=len(T))
    turn, out, said, a = (behind > 1) & (behind > 9 * before), {}, {}, 0
    for m, v in groups.items():
        k = turn[a:a + len(v) // 3]
        q = v.reshape(len(k), 3, -1).copy()
        q[k] = q[k][:, [0, 2, 1]]
        q[k, :, 3:6] *= -1
        out[m] = q.reshape(v.shape)
        if k.any():
            said[m] = round(float(area[a:a + len(k)][k].sum()), 3)
        a += len(k)
    return out, said


def make(only=None) -> dict:
    """The pieces built into MADE/stock-*, near and far, each NIF read back: {out, rows}. The kit's own steps are called
    one by one (`Fabric.pack`, `export.bake` with its detached bundle, `stock_build._readback`), without the source-detail
    master and the texture bake its `generate` makes each time: the textures stand already."""
    kit_path()
    import export
    import finish
    import numpy as np
    import stock_build
    from fabric import Fabric
    from tooling import smooth

    from .pieces import PIECES
    names = sorted(only or PIECES)
    meta = json.loads((SITE / "materials/index.json").read_text())
    meta.update(finish.surfaces(meta, DYES))
    out = Path(tempfile.mkdtemp(prefix="stock-", dir=_dir(MADE)))
    (out / "atlas").mkdir()
    pieces, blocks, res = {}, ([], []), []
    at = [0, 0]
    for key in names:
        for lod in (0, 1):
            f = Fabric(key, lod, profile="game")
            PIECES[key]["make"](f)
            if not lod:
                pieces[key] = dict(hulls=f.hulls, sockets=f.sockets)
            groups = pieces[key][str(lod)] = []
            packed, turned = faced_out({m: np.ascontiguousarray(v, dtype="<f4") for m, v in f.pack(meta, detail="site").items()})
            if turned and not lod:
                print(f"{key}: turned to face out, square metres: {turned}")
            for m, v in packed.items():
                v = np.ascontiguousarray(v, dtype="<f4").copy()
                if m in ROUNDED and not lod:
                    smooth(v, ROUNDED[m])
                groups.append([m, at[lod], len(v)])
                at[lod] += len(v) * 32
                blocks[lod].append(v)
    raw = [np.concatenate(b) for b in blocks]
    raw[0].tofile(out / "atlas/city0.bin")
    model = dict(pieces=pieces, surfaces=finish.surfaces(meta, sorted({m for p in pieces.values() for m, *_ in p["0"]})))
    (out / "atlas/city.json").write_text(json.dumps(model))
    folder = out / "meshes"
    for key in names:
        row = dict(piece=key, about=PIECES[key]["about"])
        for lod in (0, 1):
            name, shapes, verts, tris, col, _uv, size = export.bake(key, np.ones(3), lod, bundle=(model, lambda k: raw[k], folder, WRITER))
            want: dict = {}
            for m, _i, n in pieces[key][str(lod)]:
                want[m] = want.get(m, 0) + n // 3
            stock_build._readback(folder / (name + ".nif"), want)
            row.update({("far_" if lod else "") + k: v for k, v in dict(triangles=tris, shapes=shapes, solid=col, kb=size // 1024).items()})
        res.append(row)
    return dict(out=out, rows=res)


def seated(data: bytes, markers: list) -> bytes:
    """The model with a BSFurnitureMarkerNode on its root, as Skyrim's own chairs and beds carry theirs: without it
    nobody can sit there (tools/newart/still.py cuts and joins the file)."""
    import struct

    from tools.newart.still import _blocks, _join
    head, types, idx, strings, groups, blocks, foot = _blocks(data)
    if "BSXFlags" not in types:
        raise SystemExit("ware: a piece a person uses has no solid (f.hit): nobody could point at it, and all would walk through it")
    if b"FRN" not in strings:
        strings.append(b"FRN")
    types.append("BSFurnitureMarkerNode")
    blocks.append(bytearray(struct.pack("<iI", strings.index(b"FRN"), len(markers))
                            + b"".join(struct.pack("<4f2H", *map(float, m[:4]), *map(int, m[4:])) for m in markers)))
    idx.append(len(types) - 1)
    struct.pack_into("<I", blocks[idx.index(types.index("BSXFlags"))], 4, 0x82)      # as furniture/common/commonchair01.nif
    root = blocks[0]
    n = struct.unpack_from("<I", root, 4)[0]
    blocks[0] = root[:4] + struct.pack("<I", n + 1) + root[8:8 + 4 * n] + struct.pack("<i", len(blocks) - 1) + root[8 + 4 * n:]
    return _join(head, types, idx, strings, groups, blocks, foot)


def install(out: Path) -> int:
    """The models set among our derived files, and each a static of ours (the kit table, its key kept for life)."""
    from tools.navmesh.nif_bounds import bounds
    from tools.places import kit_intake
    from tools.places.assets.resolve import remade, to_write

    from .pieces import PIECES
    to_write(DERIVED)
    dest = _dir(OUT / "meshes/Argonia/Townware")
    bases = {}
    for f in sorted((out / "meshes").glob("*.nif")):
        name = f.stem.removeprefix("ARGGid")
        if name in PIECES:
            b = bounds(f.read_bytes())
            bases[name] = {"sig": "STAT", "model": f"Argonia\\Townware\\{name}.nif",
                           "obnd": [*(int(v // 1) for v in b["lo"]), *(int(-(-v // 1)) for v in b["hi"])]}
            use = PIECES[name]
            row = bases[name]
            row.update({k: use[k] for k in ("sig", "copy", "name") if k in use})
            if use.get("store"):
                bases[name + "Store"] = {**row, **use["store"]}
        near = PIECES.get(name, {})
        (dest / f"{name}.nif").write_bytes(seated(f.read_bytes(), near["markers"]) if near.get("markers") else f.read_bytes())
    remade(DERIVED)
    tmp = out / "bases.json"
    tmp.write_text(json.dumps(bases))
    kit_intake.statics(out, NAMESPACE, bases_file=tmp)
    return len(bases)


def _dir(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


def kit_file() -> Path:
    from tools.places import kit_intake
    return kit_intake.KIT_FILE


def main(argv: list[str]) -> int:
    if Path(sys.prefix) != PY.parent.parent:
        os.execv(str(PY), [str(PY), "-m", "tools.places.ware", *argv])
    only = list(itertools.takewhile(lambda a: not a.startswith("--"), argv[argv.index("--only") + 1:])) if "--only" in argv else None
    if argv[0] == "sheet":
        kit_path()
        from . import sheet
        print(sheet.sheet(SITE, MADE / "last", OUT / "maps", Path(argv[argv.index("--out") + 1]) if "--out" in argv else MADE / "sheet.jpg", only))
        return 0
    got = make(only)
    out = got["out"]
    for r in got["rows"]:
        print(f"{r['piece']:<20} {r['triangles']:>5} triangles, {r['shapes']} materials, solid {r['solid']}, far {r['far_triangles']}, {r['kb']} KB")
    if only is None or "--install" in argv:
        print(f"{install(out)} statics of ours in {kit_file()}")
    last = MADE / "last"
    if last.is_symlink() or last.exists():
        last.unlink()
    last.symlink_to(out)
    for old in sorted(MADE.glob("stock-*"), key=lambda p: p.stat().st_mtime)[:-3]:
        shutil.rmtree(old)
    return 0
