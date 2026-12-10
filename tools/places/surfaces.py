"""What a room's shell is drawn in: the share of its structure in stone and in plain glaze, measured from the
meshes' own triangles, and the glazed wall planes a hand must face.

A plan whose shell is stone breaks "no stone but the Xanmeer"; a plan whose walls are plain glaze (the ceramic01
plaster, one flat colour) breaks "no plain single-colour surface". Both are read before a plan is carried, and the
glazed planes say where facing goes once it is.

    python -m tools.places interiors <place> surfaces [--space S] [--planes] [--open] [--session]
    python -m tools.places interiors <place> surfaces --plan <source id>/<cell> ...   (a plan before it is carried)

Structure is every static piece whose box is wall-sized; each of its shapes counts by its triangles' true area, posed
by the piece's own matrix (scale and every rotation)."""
from __future__ import annotations

import math
import functools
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
    b = cat.get(p.get("base") or "") or {}
    # the base's own swap of the model's textures (a "Beige" partition draws its panels in the glaze) is read by
    # its key always, as the studio draws it
    meta = assets.mesh_info(p["model"], 0, b.get("bounds"), b.get("key") or p.get("base")) or {}
    path = meta.get("glb")
    if not path or not Path(path).exists():
        return
    diff = {m["shape"]: m.get("diffuse") or "" for m in meta.get("materials") or []}
    j, buf = _glb(str(path), Path(path).stat().st_mtime_ns)
    yield from _posed(j, buf, np.array(p["m"], float), diff)


@functools.lru_cache(maxsize=512)
def _glb(path: str, mtime_ns: int) -> tuple:
    """A model's glb read once a run (the glazes' rule read each piece's model again: 50,137 reads on Helstrom); a
    run does not change the model cache it reads."""
    from tools.places.assets import glb
    return glb.read(Path(path).read_bytes())


def _posed(j: dict, buf: bytes, M: np.ndarray, diff: dict):
    """Each drawn shape of a glb, its vertices through its node's own matrix (a door's hinge, a shape's offset) and then
    the piece's: a mesh no node draws is not drawn."""
    from tools.places.assets import glb
    for node in j.get("nodes", []):
        if "mesh" not in node:
            continue
        mesh = j["meshes"][node["mesh"]]
        d = diff.get(mesh.get("name"))
        if d is None:
            continue
        N = np.array(node["matrix"], float).reshape(4, 4).T if node.get("matrix") else np.eye(4)
        W4 = M @ N
        for prim in mesh["primitives"]:
            P = glb.accessor(j, buf, prim["attributes"]["POSITION"]).astype(float)
            idx = glb.accessor(j, buf, prim["indices"]).reshape(-1, 3)
            W = P @ W4[:3, :3].T + W4[:3, 3]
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


STEP = 24                  # glaze is sampled on a grid of this spacing
REACH = 60                 # a sample is covered when something lies within this distance in front of it
CELL = 32


def _samples(T: np.ndarray):
    """Points spread over each triangle about STEP apart, each with the triangle's unit normal and its share of the
    triangle's area."""
    for t in T:
        n = np.cross(t[1] - t[0], t[2] - t[0])
        ln = np.linalg.norm(n)
        if ln < 1e-6:
            continue
        k = max(1, int(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1])) // STEP))
        pts = [(a, b) for a, b in (((i + 1 / 3) / (k + 1), (j + 1 / 3) / (k + 1)) for i in range(k + 1)
                                   for j in range(k + 1 - i)) if a + b < 1]
        for a, b in pts:
            yield t[0] + a * (t[1] - t[0]) + b * (t[2] - t[0]), n / ln, ln / 2 / len(pts)


def _hits(o: np.ndarray, d: np.ndarray, T: np.ndarray, reach: float) -> bool:
    """Whether the segment o + s d (0.5 < s <= reach) meets the drawn face of any of triangles T (Moller-Trumbore): a
    face is drawn on its front side only, so a triangle turned toward the wall hides nothing from the room."""
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = det < -1e-9                     # the front (counter-clockwise) face looks back along d, at the room
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - T[:, 0]
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * d).sum(1) * inv
    t = (e2 * q).sum(1) * inv
    return bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.5) & (t <= reach)).any())


def open_glaze(pieces: list[dict], cat: dict) -> list[dict]:
    """Glaze a player can still see: every glazed face of the structure sampled on a grid, each sample open when no
    triangle of any piece (facing, furniture, structure) lies within REACH in front of it. Open samples are grouped by
    the way they face and where they stand: the face ('+x' looks east, '-z' a ceiling seen from below), the plane's
    coordinate, its extent along the other two axes, and its area in m2."""
    glazed, cover = [], []
    for p in pieces:
        if not p.get("model"):
            continue
        for d, T in _shapes(p, cat):
            (glazed if kind_of(d) == "glaze" and _structural(p) else cover).append(T)
    if not glazed:
        return []
    C = np.concatenate(cover) if cover else np.zeros((0, 3, 3))
    grid = defaultdict(list)
    lo = np.floor(C.min(1) / CELL).astype(int)
    hi = np.floor(C.max(1) / CELL).astype(int)
    for i, (a, b) in enumerate(zip(lo, hi)):
        for x in range(a[0], b[0] + 1):
            for y in range(a[1], b[1] + 1):
                for z in range(a[2], b[2] + 1):
                    grid[(x, y, z)].append(i)
    groups = defaultdict(list)
    for o, n, w in _samples(np.concatenate(glazed)):
        if _hidden(o, n, C, grid):
            continue
        a = int(np.argmax(np.abs(n)))
        groups[(a, 1 if n[a] > 0 else -1, int(round(o[a] / 16)))].append([*o, w])
    out = []
    for (a, side, _), pts in groups.items():
        u, v = [k for k in range(3) if k != a]
        for P in _patches(np.array(pts), u, v):
            if len(P) < 3:
                continue
            out.append({"faces": ("+" if side > 0 else "-") + "xyz"[a], "at": round(float(P[:, a].mean())),
                        "xyz"[u]: [round(float(P[:, u].min())), round(float(P[:, u].max()))],
                        "xyz"[v]: [round(float(P[:, v].min())), round(float(P[:, v].max()))],
                        "m2": round(float(P[:, 3].sum()) / 1e4, 2)})
    return sorted(out, key=lambda r: -r["m2"])


DOOR_NEAR = 125              # a door's surround: the wall within a half board's width of its frame
DOOR_MIN = 0.05              # m2: less open glaze than this by a door is the edge a board leaves


def _door_boxes(pieces: list[dict], cat: dict) -> list[dict]:
    """Each door of a room as its world box from its base's bounds and its pose ('m', as the scene draws it), with its
    leaf's normal turned to face the room (towards the middle of the room's pieces)."""
    mids = [(p["m"][0][3], p["m"][1][3]) for p in pieces if p.get("m")]
    if not mids:
        return []
    mid = np.array(mids).mean(0)
    out = []
    for p in pieces:
        b = (cat.get(p.get("base") or "") or {}).get("bounds")
        if p.get("kind") != "door" or not p.get("m") or not b:
            continue
        M = np.array(p["m"], float)
        corners = np.array([[x, y, z, 1.0] for x in (b[0][0], b[1][0]) for y in (b[0][1], b[1][1])
                            for z in (b[0][2], b[1][2])]) @ M[:3].T
        c = M[:2, 3]
        n = M[:2, 1] / (np.linalg.norm(M[:2, 1]) or 1.0)
        if float((mid - c) @ n) < 0:
            n = -n
        out.append({"id": p["id"], "c": c, "n": n, "lo": corners.min(0), "hi": corners.max(0)})
    return out


def by_doors(op: list[dict], pieces: list[dict], cat: dict) -> list[dict]:
    """Mark each open patch that lies in a door's surround ('door': its id): a wall patch on the room's side of the leaf
    (or up to a leaf's depth behind it) within DOOR_NEAR of the frame along the wall and in height. A reveal behind the
    leaf is the doorway's outside, never seen from the room."""
    D = _door_boxes(pieces, cat)
    for p in op:
        if p["faces"][1] == "z" or p["m2"] < DOOR_MIN:
            continue
        f = "xyz".index(p["faces"][1])
        for d in D:
            k = int(abs(d["n"][1]) > abs(d["n"][0]))           # the leaf's normal axis
            along = 1 - k
            if f == k:
                off = (p["at"] - d["c"][k]) * d["n"][k]
                if (p["faces"][0] == "+") != (d["n"][k] > 0) or not -40 <= off <= 80:
                    continue
                span = p["xyz"[along]]
            else:
                offs = [(v - d["c"][k]) * d["n"][k] for v in p["xyz"[k]]]
                if max(offs) <= 0 or min(offs) > 80 or abs(p["at"] - d["c"][along]) > \
                        (d["hi"][along] - d["lo"][along]) / 2 + DOOR_NEAR:
                    continue
                span = [p["at"], p["at"]]
            gap = lambda a, lo, hi: max(0.0, lo - a[1], a[0] - hi)   # noqa: E731
            if gap(span, d["lo"][along], d["hi"][along]) <= DOOR_NEAR and gap(p["z"], d["lo"][2], d["hi"][2]) <= DOOR_NEAR:
                p["door"] = d["id"]
                break
    return op


SLANT = math.radians(35)      # a player sees a wall from the side as well as straight on


def _views(n: np.ndarray) -> list[np.ndarray]:
    """The ways a player looks at a point of wall: straight on, and slanted left, right, up and down."""
    up = np.array([0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    side = np.cross(n, up)
    side /= np.linalg.norm(side)
    top = np.cross(side, n)
    c, s_ = math.cos(SLANT), math.sin(SLANT)
    return [n] + [c * n + s_ * t for t in (side, -side, top, -top)]


def _hidden(o: np.ndarray, n: np.ndarray, C: np.ndarray, grid: dict) -> bool:
    """Whether a point of wall is hidden from every way a player looks at it: something within REACH of the wall lies
    in front of it straight on and from each slant (plaster seen between rails laid across it is seen)."""
    for d in _views(n):
        reach = REACH / max(float(d @ n), 0.3)
        cells = {tuple(np.floor((o + d * s) / CELL).astype(int)) for s in np.arange(0, reach + 1, CELL // 2)}
        idx = sorted({i for c in cells for i in grid.get(c, ())})
        if not idx or not _hits(o, d, C[idx], reach):
            return False
    return True


def _patches(P: np.ndarray, u: int, v: int) -> list[np.ndarray]:
    """Points of one plane split into patches that touch (within two sample steps)."""
    key = {i: (int(p[u] // (2 * STEP)), int(p[v] // (2 * STEP))) for i, p in enumerate(P)}
    cells = defaultdict(list)
    for i, k in key.items():
        cells[k].append(i)
    seen, out = set(), []
    for start in cells:
        if start in seen:
            continue
        stack, members = [start], []
        seen.add(start)
        while stack:
            c = stack.pop()
            members += cells[c]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nb = (c[0] + dx, c[1] + dy)
                    if nb in cells and nb not in seen:
                        seen.add(nb)
                        stack.append(nb)
        out.append(P[members])
    return out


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
