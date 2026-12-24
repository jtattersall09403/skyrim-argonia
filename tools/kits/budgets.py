"""What Skyrim's own meshes and cells cost, measured from the game's files, and a kit held against it.

    python -m tools.kits.budgets measure [--json out.json]     every family of Skyrim's own pieces, whole buildings,
                                                               furniture, rocks and plants
    python -m tools.kits.budgets cells [--json out.json]       what one interior, and one loaded 5 by 5 square of
                                                               cells of a town, costs: refs, triangles, draws, lights
    python -m tools.kits.budgets kit <folder of nifs> [--json out.json]   a kit's meshes beside those figures
    python -m tools.kits.budgets place <place id>...           our built places' kit pieces, by the heaviest 5 by 5

Skyrim's figures are read from its own archives ("Skyrim - Meshes", "Skyrim - Textures"), never through the mod
profile, where a mod's file may stand over the game's. The figures and what they mean for a kit are written up in
docs/design/skyrim-asset-methods.md.

A "draw" is one shape of one placed reference: the count before the game batches or culls anything."""
from __future__ import annotations

import argparse
import functools
import hashlib
import inspect
import json
import re
import statistics
import struct
import zlib
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import lz4.frame
import numpy as np
from scipy.spatial import ConvexHull, QhullError

from tools.navmesh import nif as cnif
from tools.places.assets import nifglb, resolve
from tools.places.plugin_parts import _subs

UNITS = 70.0
DATA = Path.home() / "games" / "skyrimse" / "Data"
KEPT = Path.home() / ".argonia" / "cache" / "kit-budgets.jsonl"
SKIP = re.compile(r"(_lod(_\d+)?\.nif$|/lod/|marker|collision|_far\.nif$)")
FAMILIES = {  # name -> path pattern
    "Whiterun pieces and houses": r"^meshes/architecture/whiterun/",
    "Riften pieces and houses": r"^meshes/architecture/riften/",
    "Solitude pieces and houses": r"^meshes/architecture/solitude/",
    "Windhelm pieces and houses": r"^meshes/architecture/windhelm/",
    "Markarth pieces and houses": r"^meshes/architecture/markarth/",
    "Farmhouse set": r"^meshes/architecture/farmhouse/",
    "Imperial fort kit": r"^meshes/dungeons/imperial/",
    "Nordic ruin kit": r"^meshes/dungeons/nordic/",
    "Dwemer ruin kit": r"^meshes/dungeons/dwemer/",
    "Cave kit": r"^meshes/dungeons/caves/",
    "Mine kit": r"^meshes/dungeons/mines/",
    "Furniture": r"^meshes/furniture/",
    "Clutter": r"^meshes/clutter/",
    "Rocks and cliffs": r"^meshes/landscape/(rocks|mountains)/",
    "Plants": r"^meshes/landscape/(plants|grass)/",
    "Trees": r"^meshes/landscape/trees/",
}
WHOLE = re.compile(  # a closed building of one mesh, walls and roof together, as Skyrim ships it
    r"^meshes/architecture/(whiterun/wrbuildings/wr(?!.*(int|door|sign|fence|stair|wall))[a-z]+\d*[a-z]?|"
    r"farmhouse/(farmhouse|inn|stable|mill|barn|longhouse|lumber)[a-z]*\d*|"
    r"riften/rt[a-z]*(house|inn|temple|orphan|bee|thane|keep|warehouse|meadery|store)[a-z]*\d*|"
    r"solitude/(?!.*int)[a-z]*(house|inn|store|shop|hall|temple|palace|college)[a-z]*\d*|"
    r"windhelm/(?!.*int)wh[a-z]*(house|inn|shop|hall|temple|palace|home|tavern)[a-z]*\d*)\.nif$")
BAD = (nifglb.MeshError, ValueError, struct.error, IndexError, UnicodeDecodeError)


class Vanilla:
    """Skyrim's own archives by data path."""

    def __init__(self):
        self.at: dict = {}
        for name, a in resolve.default().archives():
            if name.lower().startswith("skyrim - "):
                for k in a.files:
                    self.at.setdefault(k, (a, k))
        self.heads: dict = {}

    def read(self, key: str) -> bytes | None:
        hit = self.at.get(key.lower())
        return resolve._decompress(*hit) if hit else None

    def start(self, key: str) -> bytes | None:
        """The first bytes of a file, without unpacking the rest: a texture's size and format are in its first 148."""
        hit = self.at.get(key.lower())
        if not hit:
            return None
        arc, k = hit
        off, size, comp = arc.files[k]
        for part in (1 << 17, 1 << 23):  # one packed block can be as long as 4 MB, and gives nothing until it is whole
            b = arc.read(off, min(size, part))
            if arc.flags & 0x100:
                b = b[1 + b[0]:]
            b = lz4.frame.LZ4FrameDecompressor().decompress(b[4:], max_length=256) if comp else b[:256]
            if len(b) >= 148:
                return b
        return None

    def texture(self, path: str) -> tuple[int, int, str] | None:
        """width, height and block format"""
        p = nifglb.tex_uri(path)
        if p not in self.heads:
            self.heads[p] = dds_head(self.start(p)) if p else None
        return self.heads[p]


def dds_head(b: bytes | None) -> tuple[int, int, str] | None:
    if not b or b[:4] != b"DDS ":
        return None
    h, w = struct.unpack_from("<II", b, 12)
    four = b[84:88]
    fmt = {b"DXT1": "BC1", b"DXT3": "BC2", b"DXT5": "BC3", b"ATI2": "BC5"}.get(four)
    if four == b"DX10":
        fmt = {71: "BC1", 72: "BC1", 77: "BC3", 78: "BC3", 83: "BC5", 98: "BC7", 99: "BC7"}.get(
            struct.unpack_from("<I", b, 128)[0], "other")
    return w, h, fmt or "uncompressed"


def _hull(pts: np.ndarray, whole: bool = False) -> np.ndarray:
    try:
        return pts[ConvexHull(pts).simplices]
    except (QhullError, ValueError):
        return np.zeros((0, 3, 3))


def collision_tris(data: bytes) -> np.ndarray:
    """The collision's triangles; its convex hulls by qhull, since the walking mesh reader's own takes minutes on a
    hull of a hundred points and only the count and shape are wanted here."""
    was, cnif._hull_tris = cnif._hull_tris, _hull
    try:
        return cnif.collision(data).tris
    finally:
        cnif._hull_tris = was


def piece(data: bytes, texture) -> dict | None:
    """One mesh's figures, or None for a mesh with nothing drawn."""
    shapes = [s for s in nifglb.dump(data)["shapes"] if not s["hidden"] and s["tris"]]
    if not shapes:
        return None
    for s in shapes:  # a shape may carry no shader at all
        s.setdefault("shader", {})
        s.setdefault("tex", [])
    lit = [s for s in shapes if s["shader"].get("type") == "BSLightingShaderProperty"]
    pts, area, dens, uvmax = [], 0.0, [], 0.0
    names, fmts, big = set(), Counter(), 0
    for s in shapes:
        m = np.asarray(s["m"], float).reshape(3, 4)
        P = s["P"] @ m[:, :3].T + m[:, 3]
        pts.append(P)
        T = P[s["I"]]
        a = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1).sum() / UNITS ** 2
        area += a
        heads = [texture(x) if x else None for x in s["tex"][:2]]
        if s["tex"]:
            names.add(s["tex"][0].lower())
        for role, q in zip(("diffuse", "normal"), heads, strict=False):
            if q:
                fmts[f"{role} {q[2]}"] += 1
        t = heads[0] if heads else None
        if t and s["UV"] is not None and a > 0.05:
            big = max(big, t[0], t[1])
            uv = np.nan_to_num(np.asarray(s["UV"], float), posinf=0, neginf=0)
            U = uv[s["I"]] * np.array(s["shader"].get("uv_scale", [1, 1]))
            A, B = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
            ua = 0.5 * np.abs(A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0]).sum()
            uvmax = max(uvmax, float(np.ptp(uv, axis=0).max()))
            if ua > 0:
                dens.append((float(np.sqrt(ua * t[0] * t[1] / a)), a))
    kinds = [t for t in cnif.Nif(data).types if t.startswith("bhk") and t.endswith("Shape")]
    try:
        ct = len(collision_tris(data))
    except Exception:  # noqa: BLE001  a collision kind our reader does not know counts as unread
        ct = None
    tris = sum(s["tris"] for s in shapes)
    return {"tris": tris, "verts": sum(s["verts"] for s in shapes), "shapes": len(shapes), "textures": len(names),
            "texmax": big, "area": round(float(area), 2), "size_m": round(float(np.ptp(np.vstack(pts), axis=0).max()) / UNITS, 2),
            "px_m": round(float(sum(d * a for d, a in dens) / sum(a for _, a in dens)), 1) if dens else None,
            "tiled": uvmax > 1.05,
            "vcol": round(sum(s["tris"] for s in shapes if s["shader"].get("vertex_colors")) / tris, 2),
            "two_sided": any(s["shader"].get("two_sided") for s in lit),
            "alpha_test": any(s.get("alpha", {}).get("flags", 0) & nifglb.ALPHA_TEST for s in shapes),
            "env": any(s["shader"].get("env") for s in lit), "glow": any(s["shader"].get("glow") for s in lit),
            "effect": len(shapes) - len(lit), "coll": ct,
            "coll_kind": "mesh" if any("Mopp" in k or "CompressedMesh" in k for k in kinds)
            else "simple" if kinds else "none",
            "formats": dict(fmts), "bytes": len(data),
            "tex": sorted({nifglb.tex_uri(x) for s in shapes for x in s["tex"] if nifglb.tex_uri(x)}),
            "flags": sorted({(s["shader"].get("flags1", 0), s["shader"].get("flags2", 0), s["shader"].get("shader_type", 0)) for s in lit})}


_vanilla: Vanilla | None = None


def vanilla() -> Vanilla:
    global _vanilla
    if _vanilla is None:
        _vanilla = Vanilla()
    return _vanilla


def _read(data: bytes, texture) -> dict | None:
    """One mesh's figures; None when the mesh itself cannot be read. A reader that ran out of time on a busy machine
    is asked again, and never written down as an unreadable mesh."""
    for go in range(4):
        try:
            return piece(data, texture)
        except nifglb.NotNow:
            if go == 3:
                raise
        except BAD:
            return None
    return None


def _one(key: str) -> dict | None:
    r = _read(vanilla().read(key), vanilla().texture)
    return r and {"k": key, **r}


@functools.lru_cache(maxsize=None)
def _kit_texture(data: Path, p: str, fall_back: bool = True) -> tuple[int, int, str] | None:
    f = data
    for part in nifglb.tex_uri(p).split("/"):  # a kit's folders keep their capitals
        f = next((x for x in f.iterdir() if x.name.lower() == part), f / part) if f.is_dir() else f / part
    if f.is_file():
        with open(f, "rb") as h:
            return dds_head(h.read(148))
    return vanilla().texture(p) if fall_back else None


def _file(path: str) -> dict | None:
    root = Path(path)
    while root.name.lower() != "meshes" and root != root.parent:
        root = root.parent

    r = _read(Path(path).read_bytes(), lambda p: _kit_texture(root.parent, p))
    return r and {"k": path, **r}


def pooled(fn, keys: list, jobs: int = 3) -> list[dict]:
    """The figures of each mesh, kept as they are made: a stopped run goes on from there, a changed mesh or reader is
    read again."""
    code = hashlib.sha256((inspect.getsource(piece) + inspect.getsource(Vanilla) + inspect.getsource(_kit_texture)).encode()).hexdigest()[:12]
    stamp = {k: f"{code}:{Path(k).stat().st_mtime_ns if fn is _file else 0}:{k}" for k in keys}
    KEPT.parent.mkdir(parents=True, exist_ok=True)
    have = dict(json.loads(x) for x in KEPT.read_text().splitlines()) if KEPT.exists() else {}
    owed = [k for k in keys if stamp[k] not in have]
    with KEPT.open("a") as f, ProcessPoolExecutor(jobs) as ex:
        for k, r in zip(owed, ex.map(fn, owed, chunksize=8), strict=True):
            have[stamp[k]] = r
            f.write(json.dumps([stamp[k], r]) + "\n")
            f.flush()
    return [have[stamp[k]] for k in keys if have[stamp[k]]]


def quant(v: list, p: float):
    v = sorted(x for x in v if x is not None)
    return v[min(len(v) - 1, int(p * len(v)))] if v else None


def summary(rows: list[dict]) -> dict:
    n = len(rows)
    out: dict = {"meshes": n}
    for k in ("tris", "shapes", "textures", "texmax", "px_m", "coll", "size_m"):
        out[k] = [quant([r[k] for r in rows], p) for p in (.1, .5, .9, 1)]
    dense = [r["tris"] / r["area"] for r in rows if r["area"] > 1]
    out["tris_per_m2"] = [round(quant(dense, p) or 0, 1) for p in (.1, .5, .9, 1)]
    ratio = [r["coll"] / r["tris"] for r in rows if r["coll"]]
    out["coll_share"] = round(statistics.median(ratio), 3) if ratio else None
    for k in ("two_sided", "alpha_test", "env", "glow", "tiled"):
        out[k] = round(sum(bool(r[k]) for r in rows) / n, 2) if n else None
    out["vcol"] = round(sum(r["vcol"] > .5 for r in rows) / n, 2) if n else None
    out["coll_kind"] = dict(Counter(r["coll_kind"] for r in rows))
    f: Counter = Counter()
    for r in rows:
        f.update(r["formats"])
    out["formats"] = dict(f.most_common(8))
    out["heaviest"] = [(r["k"], r["tris"]) for r in sorted(rows, key=lambda r: -r["tris"])[:3]]
    return out


def table(fams: dict) -> str:
    out = ["| Set | Meshes | Triangles: middle / nine in ten under / most | Shapes: middle / nine in ten | Textures | Widest texture | "
           "Pixels a metre: one in ten under / middle / nine in ten | Triangles a square metre | Collision triangles | Longest side, m |",
           "|" + "---|" * 10]
    for k, s in fams.items():
        t, p = s["tris"], s["px_m"]
        out.append(f"| {k} | {s['meshes']} | {t[1]:,} / {t[2]:,} / {t[3]:,} | {s['shapes'][1]} / {s['shapes'][2]} | {s['textures'][1]} / {s['textures'][2]} | "
                   f"{s['texmax'][1]} | {p[0]} / {p[1]} / {p[2]} | {s['tris_per_m2'][1]} / {s['tris_per_m2'][2]} | {s['coll'][1]} | {s['size_m'][1]} |")
    return "\n".join(out)


def measure() -> dict:
    keys = sorted(k for k in vanilla().at if k.startswith("meshes/") and k.endswith(".nif") and not SKIP.search(k))
    rows = {r["k"]: r for r in pooled(_one, [k for k in keys if any(re.search(p, k) for p in FAMILIES.values())])}
    fams = {n: summary([r for k, r in rows.items() if re.search(p, k)]) for n, p in FAMILIES.items()}
    whole = [r for k, r in rows.items() if WHOLE.search(k) and r["size_m"] > 6]
    fams["Whole buildings of one mesh"] = summary(whole)
    return {"families": fams, "whole": [{k: r[k] for k in ("k", "tris", "shapes", "textures", "size_m", "px_m", "area", "coll")}
                                        for r in whole]}


# cells

ROOM, PORTAL, OCCLUDER, MULTIBOUND = 0x1F, 0x20, 0x17, 0x15
MARK = {ROOM: "rooms", PORTAL: "portals", OCCLUDER: "occluders", MULTIBOUND: "bounds"}
SHADOW = 0x400 | 0x800 | 0x1000  # a light's hemisphere, spot and all-round shadow flags
COSTS = ("refs", "tris", "draws", "models", "textures", "texture_mb", "uses_a_model", "lights", "shadow_lights", "rooms", "portals", "occluders")
NOT_WORLD = {b"DIAL", b"QUST", b"NAVI", b"NPC_", b"INFO", b"PACK", b"SCEN", b"IDLE"}


def scan(path: Path) -> tuple[dict, dict, list]:
    """bases: form id -> (sig, model) or ("LIGH", flags); cells: form id -> (editor id, world or ""); refs: (cell, base, x, y)"""
    blob = path.read_bytes()
    bases, cellrec, refs, worlds = {}, {}, [], {}

    def text(d, sig):
        return d.get(sig, b"").rstrip(b"\0").decode("latin-1")

    def record(i, sig, size, world, cell):
        fl, fid = struct.unpack_from("<II", blob, i + 8)
        if sig in (b"TES4", b"LAND", b"NAVM", b"ACHR", b"PGRE", b"PHZD") or (sig == b"REFR" and fl & (0x20 | 0x800)):
            return  # nothing drawn, or a reference deleted or disabled at the start
        b = blob[i + 24:i + 24 + size]
        d = dict(_subs(zlib.decompress(b[4:]) if fl & 0x40000 else b))
        if sig == b"REFR":
            if b"NAME" in d and b"DATA" in d:
                refs.append((cell, struct.unpack("<I", d[b"NAME"])[0], *struct.unpack_from("<2f", d[b"DATA"])))
        elif sig == b"CELL":
            cellrec[fid] = (text(d, b"EDID"), world)
        elif sig == b"WRLD":
            worlds[fid] = text(d, b"EDID")
        elif sig == b"LIGH":
            bases[fid] = ("LIGH", struct.unpack_from("<I", d.get(b"DATA", bytes(16)), 12)[0])
        elif b"MODL" in d:
            bases[fid] = (sig.decode(), "meshes/" + text(d, b"MODL").replace("\\", "/").lower())

    def walk(i, end, world, cell):
        while i < end:
            sig, size = blob[i:i + 4], struct.unpack_from("<I", blob, i + 4)[0]
            if sig == b"GRUP":
                gt, lab = struct.unpack_from("<i", blob, i + 12)[0], struct.unpack_from("<I", blob, i + 8)[0]
                if not (gt == 0 and blob[i + 8:i + 12] in NOT_WORLD):
                    walk(i + 24, i + size, lab if gt == 1 else world, lab if gt in (6, 8, 9) else cell)
                i += size
            else:
                record(i, sig, size, world, cell)
                i += 24 + size
    walk(24 + struct.unpack_from("<I", blob, 4)[0], len(blob), 0, 0)
    return bases, {k: (e, worlds.get(w, "?") if w else "") for k, (e, w) in cellrec.items()}, refs


def weight(head: tuple | None) -> float:
    """A texture's megabytes in memory with its smaller copies: half a byte a pixel for BC1, one for the others."""
    if not head:
        return 0.0
    return head[0] * head[1] * {"BC1": .5, "uncompressed": 4}.get(head[2], 1) * 4 / 3 / 2**20


def cost(refs: list, bases: dict, mesh: dict, head=None) -> dict:
    c = Counter(dict.fromkeys(("refs", "tris", "draws", "lights", "shadow_lights", *MARK.values()), 0))
    models: Counter = Counter()
    for b in refs:
        kind = bases.get(b)
        if b in MARK:
            c[MARK[b]] += 1
        elif kind and kind[0] == "LIGH":
            c["lights"] += 1
            c["shadow_lights"] += bool(kind[1] & SHADOW)
        elif kind and kind[1] in mesh:
            c["refs"] += 1
            c["tris"] += mesh[kind[1]]["tris"]
            c["draws"] += mesh[kind[1]]["shapes"]
            models[kind[1]] += 1
    top = models.most_common(1)
    tex = {t for m in models for t in mesh[m]["tex"]}
    c["textures"], c["texture_mb"] = len(tex), round(sum(weight((head or vanilla().texture)(t)) for t in tex))
    return {**c, "models": len(models), "uses_a_model": round(c["refs"] / len(models), 1) if models else 0,
            "most_used": list(top[0]) if top else None}


def spread(rows: list[dict]) -> dict:
    return {"count": len(rows), **{k: [quant([r[k] for r in rows], p) for p in (.1, .5, .9, 1)] for k in COSTS}}


def cells() -> dict:
    bases, cellrec, refs = scan(DATA / "Skyrim.esm")
    models = {b[1] for b in bases.values() if b[0] not in ("LIGH", "NPC_", "ARMO", "ARMA") and b[1] in vanilla().at}
    mesh = {r["k"]: r for r in pooled(_one, sorted(m for m in models if "marker" not in m))}
    inside, outside = defaultdict(list), defaultdict(list)
    for cell, base, x, y in refs:
        edid, world = cellrec.get(cell, ("", ""))
        if world:
            outside[world, int(x // 4096), int(y // 4096)].append(base)
        elif not re.search(r"(?i)^(test|warehouse|aaa|qasmoke|unowned|wi[a-z]*holding|dead)", edid):
            inside[edid].append(base)
    rooms = {k: r for k, v in inside.items() if (r := cost(v, bases, mesh))["refs"] >= 30}
    near: dict = {}
    for (w, cx, cy) in outside:
        near[w, cx, cy] = cost([b for dx in range(-2, 3) for dy in range(-2, 3)
                                for b in outside.get((w, cx + dx, cy + dy), ())], bases, mesh)
    worst: dict = {}
    for (w, cx, cy), r in near.items():
        if w not in worst or r["tris"] > worst[w]["tris"]:
            worst[w] = {"cell": [cx, cy], **r}
    by = lambda d, n: dict(sorted(d.items(), key=lambda x: -x[1]["tris"])[:n])  # noqa: E731
    return {"interiors": spread(list(rooms.values())), "interiors with room bounds": spread([r for r in rooms.values() if r["rooms"]]),
            "heaviest interiors": by(rooms, 8),
            "5 by 5 of Tamriel": spread([r for k, r in near.items() if k[0] == "Tamriel" and r["refs"] > 100]),
            "heaviest 5 by 5 of each world": by(worst, 14)}


def kit(folder: Path) -> dict:
    files = sorted(str(p) for p in folder.rglob("*.nif"))
    lod = [f for f in files if re.search(r"_lod(_\d+)?\.nif$", f.lower())]
    rows = pooled(_file, sorted(set(files) - set(lod)))
    return {"summary": summary(rows), "lod_models": len(lod), "unread": len(files) - len(lod) - len(rows), "rows": rows}


def place(ids: list[str]) -> dict:
    """The kit pieces of our places as they stand in the place files, by the heaviest 5 by 5 square of cells."""
    from tools.places.kit_intake import DERIVED, load
    root = Path(__file__).resolve().parents[2] / "newworld" / "places"
    rows = [json.loads(x) for i in ids for x in (root / i / "spaces" / "exterior" / "refs.jsonl").read_text().splitlines()]
    kits, model = load(), {}
    for r in rows:
        if k := kits.get(r["base"]):
            f = DERIVED / f"argonia-{k['namespace']}" / "meshes" / k["model"].removeprefix("meshes/")
            model[r["base"]] = ("STAT", str(f))
    mesh = {r["k"]: r for r in pooled(_file, sorted({m for _, m in model.values()}))}
    data = [d for d in DERIVED.iterdir() if d.is_dir()]

    def head(t):
        return next((h for d in data if (d / "textures").is_dir() and (h := _kit_texture(d, t, False))), None) or vanilla().texture(t)
    grid = defaultdict(list)
    for r in rows:
        if r["base"] in model:
            grid[int(r["pos"][0] // 4096), int(r["pos"][1] // 4096)].append(r["base"])
    near = {(cx, cy): cost([b for dx in range(-2, 3) for dy in range(-2, 3) for b in grid.get((cx + dx, cy + dy), ())], model, mesh, head)
            for cx, cy in grid}
    worst = max(near, key=lambda c: near[c]["tris"])
    each = Counter()
    for r in rows:
        if r["base"] in model:
            each[model[r["base"]][1]] += 1
    heavy = sorted(each, key=lambda f: -each[f] * mesh[f]["tris"])[:20]
    return {"places": ids, "all": cost([r["base"] for r in rows if r["base"] in model], model, mesh, head),
            "heaviest 5 by 5": {"cell": worst, **near[worst]},
            "heaviest models": [[Path(f).stem, each[f], mesh[f]["tris"], mesh[f]["shapes"]] for f in heavy]}


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("step", choices=["measure", "cells", "kit", "place"])
    a.add_argument("folder", nargs="*", type=str)
    a.add_argument("--json", type=Path)
    o = a.parse_args(argv)
    if o.step in ("kit", "place") and not o.folder:
        a.error("kit needs a folder of nifs, place the ids of places")
    r = (measure() if o.step == "measure" else cells() if o.step == "cells" else place(o.folder) if o.step == "place"
         else kit(Path(o.folder[0]).expanduser()))
    if o.json:
        o.json.write_text(json.dumps(r, indent=1))
    if o.step == "measure":
        print(table(r["families"]))
    elif o.step == "kit":
        print(table({Path(o.folder[0]).name: r["summary"]}))
        print(json.dumps({k: r["summary"][k] for k in ("heaviest", "coll_kind", "coll_share", "formats", "vcol", "tiled")}))
        print("far-off models", r["lod_models"], "unread", r["unread"])
    else:
        print(json.dumps(r)[:9000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
