"""What a room's shell is drawn in: the share of its structure in stone and in plain glaze, measured from the
meshes' own triangles, and the glazed wall planes a hand must face.

A plan whose shell is stone breaks "no stone but the Xanmeer"; a plan whose walls are plain glaze (the ceramic01
plaster, one flat colour) breaks "no plain single-colour surface". Both are read before a plan is carried, and the
glazed planes say where facing goes once it is.

    python -m tools.places interiors <place> surfaces [--space S] [--planes]
    python -m tools.places interiors <place> surfaces --plan <source id>/<cell> ...   (a plan before it is carried)

Structure is every static piece whose box is wall-sized; each of its shapes counts by its triangles' true area, posed
by the piece's own matrix (scale and every rotation)."""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

STONE = re.compile(r"stone|brick|cobble|masonry|castle|imperial|impcity|oldimp|ruins(?!.*lamp)|(?<!chopping)block|marble"
                   r"|flagst|dwemer", re.I)
GLAZE = re.compile(r"ceramic01", re.I)
WALL_AREA = 40000          # a piece whose largest box face is under this is clutter, not structure
MIN_PLANE = 15000          # 1.5 m2: smaller glazed planes are trim


def kind_of(diffuse: str) -> str:
    if GLAZE.search(diffuse):
        return "glaze"
    if STONE.search(diffuse):
        return "stone"
    return "other"


def _structural(p: dict) -> bool:
    lo, hi = p.get("lo"), p.get("hi")
    if not lo or not hi or not p.get("model"):
        return False
    d = [max(h - l, 1) for l, h in zip(lo, hi)]
    return max(d[0] * d[2], d[1] * d[2], d[0] * d[1]) >= WALL_AREA


def _shapes(p: dict, cat: dict):
    """(diffuse, world triangles (n,3,3)) per shape of a piece, or nothing when its mesh is not held."""
    from tools.places import assets
    from tools.places.assets import glb
    b = cat.get(p.get("base") or "") or {}
    meta = assets.mesh_info(p["model"], 0, b.get("bounds"), b["key"] if b.get("alt_tex") else None) or {}
    path = meta.get("glb")
    if not path or not Path(path).exists():
        return
    diff = {m["shape"]: m.get("diffuse") or "" for m in meta.get("materials") or []}
    j, buf = glb.read(Path(path).read_bytes())
    M = np.array(p["m"], float)
    for mesh in j.get("meshes", []):
        d = diff.get(mesh.get("name"))
        if d is None:
            continue
        for prim in mesh["primitives"]:
            P = glb.accessor(j, buf, prim["attributes"]["POSITION"]).astype(float)
            idx = glb.accessor(j, buf, prim["indices"]).reshape(-1, 3)
            W = P @ M[:3, :3].T + M[:3, 3]
            yield d, W[idx]


def tri_area(T: np.ndarray) -> np.ndarray:
    return np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2


def planes(tris: np.ndarray) -> list[dict]:
    """Glazed triangles grouped into wall planes: the axis the wall faces along, its coordinate (grouped to 8 u), the side
    its face looks to, its extent along the wall and in height, and its area in m2. Floors and ceilings are left out:
    they are listed by share, not as planes."""
    if not len(tris):
        return []
    N = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(N, axis=1)
    keep = ln > 1e-6
    tris, N = tris[keep], N[keep] / ln[keep, None]
    ax = np.argmax(np.abs(N), axis=1)
    groups = defaultdict(list)
    for t, a, n in zip(tris, ax, N):
        if a == 2:
            continue
        groups[(int(a), int(round(float(t[0, a]) / 8) * 8), 1 if n[a] > 0 else -1)].append(t)
    out = []
    for (a, at, side), ts in groups.items():
        T = np.array(ts)
        area = float(tri_area(T).sum())
        if area < MIN_PLANE:
            continue
        run = 1 - a
        out.append({"faces": ("+" if side > 0 else "-") + "xy"[a], "at": round(float(T[:, :, a].mean())),
                    "along": [round(float(T[:, :, run].min())), round(float(T[:, :, run].max()))],
                    "z": [round(float(T[:, :, 2].min())), round(float(T[:, :, 2].max()))], "m2": round(area / 1e4, 1)})
    return sorted(out, key=lambda r: -r["m2"])


def room(pieces: list[dict], cat: dict, with_planes: bool = False) -> dict:
    by = Counter()
    tex = defaultdict(Counter)
    glazed = []
    for p in pieces:
        if not _structural(p):
            continue
        for d, T in _shapes(p, cat):
            k = kind_of(d)
            a = float(tri_area(T).sum())
            by[k] += a
            tex[k][d.replace("\\", "/").split("/")[-1].lower()] += a
            if k == "glaze" and with_planes:
                glazed.append(T)
    tot = sum(by.values()) or 1
    r = {"stone": round(100 * by["stone"] / tot), "glaze": round(100 * by["glaze"] / tot),
         "stone_tex": [t for t, _ in tex["stone"].most_common(3)], "glaze_tex": [t for t, _ in tex["glaze"].most_common(3)]}
    if with_planes:
        r["planes"] = planes(np.concatenate(glazed)) if glazed else []
    return r


def source_pieces(copy_of: str, cat: dict) -> list[dict]:
    """A source cell's pieces as the scene poses them, for a plan not yet carried."""
    from tools.places import xform
    from tools.places.draft import io
    sid, cell = copy_of.split("/", 1)
    sp = io.load(f"src.{sid}").spaces[cell]
    out = []
    for r in sp.refs:
        b = cat.get(r.get("base") or "")
        if not b or not r.get("pos"):
            continue
        lo, hi = b.get("bounds") or [[0, 0, 0], [0, 0, 0]]
        out.append({"id": r.get("id"), "base": r["base"], "model": b.get("model"), "lo": lo, "hi": hi,
                    "m": xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1))})
    return out
