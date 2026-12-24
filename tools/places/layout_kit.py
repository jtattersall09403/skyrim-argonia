"""The kit's side of `python -m tools.places layout`: run by the kit's own python from a kit work folder, never
imported by us. It places a whole room's things the way the owner's city kit places its own parts, and then judges
the room the way the kit's agents judge theirs, with the kit's own code (`clearance`, `roomcheck`, Recast).

The kit knows its space before it puts a part there: measured coordinates in local frames under their parents'
(kits/blackwood/homestead.py: a bay on its wall, the stair at its datum, a check point half a tread in), sockets,
reserves with their access, what each part is for; candidates for a slot are filtered by the measured room and the
best margin taken within a bounded adjustment (kits/core/ground_dress.py, furnish); the whole assembly is checked at
once and a correction goes back into the generator (House.fit_occupancy). Here a thing is placed the same way: the
room's free space is measured first (the wall faces against a free-space grid, the room's taken space in three
dimensions), the thing is given a relation to the room's real faces or to another thing, and its place is found in
that free space where the real triangles of the two meet. The kit reserves a box for a thing it has not chosen; we
have the chosen piece, so every thing is placed, judged, walked round and drawn as its real triangles, never the box
round it. Every word said of a thing has a kind and a code (Said); a thing's result is read from those, never from
the wording.

stdin: {"shell" (a kit room) or "name" + "tris" + "arrival" (any other room), "things": [...], "shapes": npz of each
thing's own triangles in metres about its footprint's middle and underside (by id), "extra": npz of what already
stands there, "keep_free", "work", "out", "plan"}. A thing carries exactly one relation:

    "fills": "<role>"                       the kit's own reserve of that role: its place and turn
    "walls": {"n": 0.0} or two walls        backed to the wall (n, e, s, w), that far off it; two walls is a corner
        "near": "<datum>", "run": "nearest" | "centre"    which free run of the wall: the free run for this thing's
                                            own shape nearest the datum, or the middle of that run
    "at": {"of": "<thing>", "side": "s", "gap": 0.0}    at that side of another thing, drawn in to its real shape
    "on": "<thing>", "where": [u, v] | "before": "<thing>"   resting on its real top: fractions across it (west to
                                            east, south to north), or at the edge before a seat
    "from": {"of": "<datum>", "d": [dx, dy]}    free-standing, that far from a datum

A datum is "arrival", "check:<name>", "kit:<role>", "view:<name>", "centre" or a thing's id. "facing": n, e, s, w or
a thing's id turns its front that way (a wall thing faces off its wall, an `at` thing faces its neighbour, unless
said); "front": "+y" where a piece's front is its +Y side. "users": ["front", "n", ...] where its users stand.
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
import clearance as C  # noqa: E402 - the kit's own
import roomcheck as nav  # noqa: E402
from headroom import HEIGHT, RADIUS  # noqa: E402

job = json.load(sys.stdin)
shell = job.get("shell") or job["name"]
city = None
if job.get("shell"):   # a room the kit built: its own baked triangles (drawn and collision) and its own programme
    root = Path("atlas/rooms")
    room = next(r for r in nav.read(root / "index.json").values() if r["shell"].replace(".", "_") == shell)
    atlas = root / shell / "atlas"
    city = nav.read(atlas / "city.json")
    T = {m: np.asarray(nav.geometry(atlas, city, m)) for m in ("render", "collision")}
else:   # any other room: its real triangles as our scene holds them, its doors' arrivals the stations
    _room = np.load(job["tris"])
    T = {"render": _room["tris"].astype("f")}
    OBJ = _room["obj"] if "obj" in _room else None   # per triangle: which piece of the scene it is
    LABEL = _room["label"] if "label" in _room else None   # per triangle: 0 a bed, else a kept piece's number
    N_SHELL = int(_room["n_shell"]) if "n_shell" in _room else None   # its architecture comes first, then what stands
    room = dict(arrival=job["arrival"], checks=job.get("checks") or {}, routes={}, reserves=[])
    room.update(job.get("room") or {})   # a room's own programme: reserves, reserve, objects, as the kit writes them
if job.get("shell"):
    LABEL = N_SHELL = OBJ = None
# the room's own fabric, before what stands in it: a kit room's baked shell; any other room's architecture
SHELL_SAID = ""
if N_SHELL == 0:   # no piece of it is known as architecture: nothing to tell its walls from what stands in it
    N_SHELL = None
    OBJ = None
    SHELL_SAID = ("no piece of this room is known as its architecture: every piece standing in it was read as its "
                  "fabric, so a face may be a cupboard's side and no standing piece can be named or placed by")
N_ROOM = len(T["render"]) if N_SHELL is None else N_SHELL
if job.get("extra"):
    _extra = np.load(job["extra"])
    got = _extra["tris"].astype("f")
    if len(got):
        OBJ = np.concatenate((np.zeros(len(T["render"]), np.int32),
                              _extra["obj"] if "obj" in _extra else np.zeros(len(got), np.int32)))
        T["render"] = np.concatenate((T["render"], got))
if OBJ is None or len(OBJ) != len(T["render"]):   # no piece told apart: all that stands is one
    OBJ = np.zeros(len(T["render"]), np.int32)
OBJ = np.where(np.arange(len(T["render"])) < N_ROOM, 0, OBJ + 1)   # 0: the room's own fabric
B = {m: (t.min(1), t.max(1)) for m, t in T.items()}
SHAPES = np.load(job["shapes"]) if job.get("shapes") else {}


def cloud(tri, step=0.03, most=60):
    """Points over the triangles' faces, about a step apart (a side is cut into `most` parts at most)."""
    e = np.maximum(np.linalg.norm(tri[:, 1] - tri[:, 0], axis=1), np.linalg.norm(tri[:, 2] - tri[:, 0], axis=1))
    n = np.clip(np.ceil(e / step).astype(int), 1, most)
    out = []
    for k in np.unique(n):
        G = tri[n == k]
        ij = [(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]
        u = np.array([a for a, _ in ij])[None, :, None]
        v = np.array([b for _, b in ij])[None, :, None]
        out.append((G[:, None, 0] * (1 - u - v) + G[:, None, 1] * u + G[:, None, 2] * v).reshape(-1, 3))
    return np.concatenate(out) if out else np.zeros((0, 3))


def clouds(tri, step=0.03, most=60, part=1000):
    """cloud() a part of the triangles at a time: a whole room's points are never held at once."""
    for a in range(0, len(tri), part):
        yield cloud(tri[a:a + part], step, most)


def by_cell(parts, levels):
    """Of a cloud read in parts: the metre squares holding a point near a person's height over one of `levels`, and
    each metre square's own least and most x and y."""
    occ, span = set(), {}
    for P in parts:
        cell, at = np.unique(np.floor(P[:, :2]).astype(int), axis=0, return_inverse=True)
        at = at.reshape(-1)
        band = np.zeros(len(P), bool)
        for lv in levels:
            band |= (P[:, 2] > lv - 0.3) & (P[:, 2] < lv + 1.9)
        occ |= {tuple(int(v) for v in cell[i]) for i in np.unique(at[band])}
        lo, hi = np.full((len(cell), 2), np.inf), np.full((len(cell), 2), -np.inf)
        np.minimum.at(lo, at, P[:, :2])
        np.maximum.at(hi, at, P[:, :2])
        for c, a, b in zip(cell, lo, hi):
            c = (int(c[0]), int(c[1]))
            was = span.get(c)
            span[c] = (a, b) if was is None else (np.minimum(a, was[0]), np.maximum(b, was[1]))
    return occ, span


def rays_of(tri):
    """The kit's ray caster (Embree, as kits/core/ground_dress.reach uses it) over a set of triangles."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    sc = EmbreeScene()
    TriangleMesh(sc, np.ascontiguousarray(tri, "f"))
    return sc


def sight(sc, origins, d, limit):
    """How far each point sees along d before a face, infinity past the limit."""
    o = np.ascontiguousarray(origins, "f")
    h = sc.run(o, np.ascontiguousarray(np.tile(np.asarray(d, "f"), (len(o), 1))), output=1)
    ng = h["Ng"]
    edge_on = np.abs(ng @ np.asarray(d, "f")) < 0.05 * np.linalg.norm(ng, axis=1).clip(1e-12)
    t = np.where((h["geomID"] >= 0) & ~edge_on, h["tfar"], np.inf)   # a face slid along is not a face met
    t[t > limit] = np.inf
    return t


ROOM = rays_of(np.concatenate(list(T.values())))
# the shell alone, for surveying its wall faces: a face is the same face whatever stands before it
BARE = ROOM if N_ROOM == len(T["render"]) else rays_of(np.concatenate(
    [T["render"][:N_ROOM]] + [t for m, t in T.items() if m != "render"]))
# what stands in the room, piece by piece, alone: a thing put inside one crosses no face of it
STOOD = rays_of(T["render"][N_ROOM:]) if N_ROOM < len(T["render"]) else None
SIX = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], "f")
SEEN: dict = {}   # each placed thing's own triangles, for rays
BASE = 0.003   # the kit's own allowance for an uneven floor under a volume
TOL = 0.012    # an edge this far through a face on both sides crosses it; a thing resting on a face does not
DIRS = {"n": (0.0, 1.0), "e": (1.0, 0.0), "s": (0.0, -1.0), "w": (-1.0, 0.0)}
OWN = {"-y": (0.0, -1.0), "+x": (1.0, 0.0), "+y": (0.0, 1.0), "-x": (-1.0, 0.0)}   # a thing's own sides


class Said(str):
    """What the tool says of a thing, with its kind and a code that never changes with the wording. A thing is placed
    only where nothing said of it is of a kind in STOPS; any other word is told and decides nothing."""
    def __new__(cls, kind, code, text):
        o = super().__new__(cls, text)
        o.kind, o.code = kind, code
        return o


STOPS = ("refused", "unsupported", "input", "error")


def no(code, text):
    """No place satisfies what was asked of the thing."""
    return Said("refused", code, text)


def un(code, text):
    """Nothing carries the thing where it would stand."""
    return Said("unsupported", code, text)


def stopped(notes, code=None):
    return any(getattr(n, "kind", None) in STOPS and (code is None or n.code == code) for n in notes)


def result_of(notes, optional):
    """The thing's one result, and the reasons for it."""
    kinds = {getattr(n, "kind", None) for n in notes}
    res = "INTERNAL_ERROR" if "error" in kinds else "INVALID_INPUT" if "input" in kinds \
        else "OPTIONAL_OMITTED" if optional and kinds & {"refused", "unsupported"} \
        else "UNSUPPORTED" if "unsupported" in kinds else "UNSATISFIED" if "refused" in kinds else "PLACED"
    return res, [dict(code=n.code, kind=n.kind, text=str(n)) for n in notes if getattr(n, "kind", None) in STOPS]


def turned(v, a):
    """A direction of a thing's own frame as it stands in the room."""
    c, sn = math.cos(a), math.sin(a)
    return (c * v[0] - sn * v[1], sn * v[0] + c * v[1])


def world(s):
    """The thing's real triangles in the room, from its position."""
    x, y, z, a = s["position"]
    c, sn = math.cos(a), math.sin(a)
    R = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]])
    return (s["local"].reshape(-1, 3) @ R.T + [x, y, z]).reshape(-1, 3, 3)


def around(lo3, hi3, reach):
    """The room's triangles within reach of a box of space: work near one spot reads these, not the whole room."""
    out = {}
    for m, t in T.items():
        lo, hi = B[m]
        ids = np.flatnonzero(((lo <= hi3 + reach) & (hi >= lo3 - reach)).all(1))
        out[m] = t[ids]
    return out


def pierce(E0, E1, tri, tol):
    """How many edges E0->E1 pass through a triangle of tri with both ends at least tol off its plane: one mesh's edge
    through another's face, never a face lying on a face."""
    if not len(E0) or not len(tri):
        return 0
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    N = np.cross(b - a, c - a)
    L = np.linalg.norm(N, axis=1)
    ok = L > 1e-12
    a, b, c, N = a[ok], b[ok], c[ok], N[ok] / L[ok][:, None]
    n = 0
    for s in range(0, len(E0), 512):
        p0, p1 = E0[s:s + 512], E1[s:s + 512]
        d0 = np.einsum("ijk,jk->ij", p0[:, None, :] - a[None], N)
        d1 = np.einsum("ijk,jk->ij", p1[:, None, :] - a[None], N)
        cand = (d0 * d1 < 0) & (np.minimum(np.abs(d0), np.abs(d1)) >= tol)
        if not cand.any():
            continue
        i, j = np.nonzero(cand)
        t = d0[i, j] / (d0[i, j] - d1[i, j])
        X = p0[i] + t[:, None] * (p1[i] - p0[i])
        v0, v1, v2 = c[j] - a[j], b[j] - a[j], X - a[j]
        d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
        d02, d12 = (v0 * v2).sum(1), (v1 * v2).sum(1)
        den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
        u, w = (d11 * d02 - d01 * d12) / den, (d00 * d12 - d01 * d02) / den
        n += int(((u >= 0) & (w >= 0) & (u + w <= 1)).sum())
    return n


def edges(tri):
    return (np.concatenate([tri[:, 0], tri[:, 1], tri[:, 2]]), np.concatenate([tri[:, 1], tri[:, 2], tri[:, 0]]))


def cross(ta, tb, tol=TOL, floor=None):
    """Edges of either mesh through a face of the other, within their shared box. `floor`: what lies under this
    height is the face the thing rests on, and is not counted."""
    lo = np.maximum(ta.reshape(-1, 3).min(0), tb.reshape(-1, 3).min(0)) - tol
    hi = np.minimum(ta.reshape(-1, 3).max(0), tb.reshape(-1, 3).max(0)) + tol
    if floor is not None:
        lo[2] = max(lo[2], floor)
    if (lo > hi).any():
        return 0
    A = ta[((ta.max(1) >= lo) & (ta.min(1) <= hi)).all(1)]
    Bt = tb[((tb.max(1) >= lo) & (tb.min(1) <= hi)).all(1)]
    if floor is not None:
        A = A[A[:, :, 2].max(1) > floor]
        Bt = Bt[Bt[:, :, 2].max(1) > floor]
    if not len(A) or not len(Bt):
        return 0
    return pierce(*edges(A), Bt, tol) + pierce(*edges(Bt), A, tol)


def buried(tri, near):
    """Room triangles inside the middle of the thing (its box shrunk to half): a thing stood whole inside a block
    crosses no face of it, and is caught here by the kit's own box test."""
    P = tri.reshape(-1, 3)
    c, r = (P.min(0) + P.max(0)) / 2, (P.max(0) - P.min(0)) / 4
    n = 0
    for t in near.values():
        if len(t):
            t = t[((t.max(1) >= c - r) & (t.min(1) <= c + r)).all(1)]
            n += int(C.triangles(t - c, r).sum()) if len(t) else 0
    return n


def inside(s):
    """How many of the thing's points lie inside a piece that stands in the room: a point that sees the same piece
    on five sides or all six. Over half of them, or none: a thing in a cupboard, a crate or a vat is not placed."""
    if STOOD is None:
        return 0
    P = points(s)
    P = np.ascontiguousarray(P[np.linspace(0, len(P) - 1, min(len(P), 60)).astype(int)], "f")
    if not len(P):
        return 0
    seen = np.zeros((len(P), 6), np.int64)
    for k, d in enumerate(SIX):
        h = STOOD.run(P, np.ascontiguousarray(np.tile(d, (len(P), 1)), "f"), output=1)
        hit = (h["geomID"] >= 0) & (h["tfar"] <= 6.0)
        seen[:, k] = np.where(hit, OBJ[N_ROOM:][np.where(hit, h["primID"], 0)], -1 - k)
    n = 0
    for row in seen:
        ids, counts = np.unique(row[row > 0], return_counts=True)
        n += bool(len(counts) and counts.max() >= 5)
    return n if n > 0.5 * len(P) else 0


VOX: list = []
VCELL = 0.05


def in_parts(t, step=0.03):
    """The triangles' points about a step apart, a part at a time (which triangles, their points): a big room's
    points are never all held at once."""
    for a in range(0, len(t), 4000):
        part = t[a:a + 4000]
        e = np.maximum(np.linalg.norm(part[:, 1] - part[:, 0], axis=1), np.linalg.norm(part[:, 2] - part[:, 0], axis=1))
        n = np.clip(np.ceil(e / step).astype(int), 1, 2000)
        for k in np.unique(n):
            sel = np.flatnonzero(n == k)
            most = max(1, 400000 // ((k + 1) * (k + 2) // 2))
            ij = [(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]
            u = np.array([q for q, _ in ij], "f")[None, :, None]
            v = np.array([q for _, q in ij], "f")[None, :, None]
            for b in range(0, len(sel), most):
                idx = sel[b:b + most]
                G = part[idx]
                yield a + idx, G[:, None, 0] * (1 - u - v) + G[:, None, 1] * u + G[:, None, 2] * v


def vox():
    """The room's taken space, found once from every real triangle of its fabric and of what stands in it: a 5 cm
    grid in three dimensions, each cell empty (0), the room's fabric (1) or a standing piece (its number + 1). The
    quick first answer to `is this place free`; the exact answer is the triangles' own (hits_room)."""
    if VOX:
        return VOX[0]
    t = T["render"]
    lo = t.reshape(-1, 3).min(0) - 0.1
    shape = tuple(np.ceil((t.reshape(-1, 3).max(0) + 0.1 - lo) / VCELL).astype(int) + 1)
    g = np.zeros(shape, np.uint16)
    fab = np.zeros(shape, bool)
    for idx, P in in_parts(t):
        c = np.floor((P - lo) / VCELL).astype(int)
        g[c[..., 0], c[..., 1], c[..., 2]] = np.broadcast_to((OBJ[idx] + 1)[:, None], c.shape[:2])
        own_ = OBJ[idx] == 0   # the fabric apart: a cell a cupboard shares with its wall is still wall
        fab[c[own_][..., 0], c[own_][..., 1], c[own_][..., 2]] = True
    VOX.append((g, lo, fab))
    return VOX[0]


def taken(s):
    """What the thing's own shape, drawn in 7 cm from its outside (so a face it stands flush to is not counted),
    would share space with here: the numbers of the grid's cells its points fall in, most first."""
    g, lo, _ = vox()
    P = points(s)
    c0 = (P.min(0) + P.max(0)) / 2
    half = ((P.max(0) - P.min(0)) / 2).clip(1e-6)
    core = c0 + (P - c0) * ((half - 0.07).clip(0.0) / half)
    core = core[core[:, 2] > s["position"][2] + 0.05]
    c = np.floor((core - lo) / VCELL).astype(int)
    ok = ((c >= 0) & (c < np.array(g.shape))).all(1)
    ids, counts = np.unique(g[c[ok, 0], c[ok, 1], c[ok, 2]], return_counts=True)
    return [int(i) for i, n in sorted(zip(ids, counts), key=lambda q: -q[1]) if i > 0]


def piece_name(i):
    names = job.get("pieces") or []
    return "the room itself" if i == 1 else names[i - 2] if 0 <= i - 2 < len(names) else "a piece standing in the room"


def hits_room(s, near=None):
    """The thing's real triangles through the room's fabric and what already stands there."""
    tri = world(s)
    P = tri.reshape(-1, 3)
    lo, hi = P.min(0) - 0.05, P.max(0) + 0.05
    if near is None:
        near = around(lo, hi, 0.0)
    else:   # only what reaches the thing's own box is read
        near = {m: t[((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)] for m, t in near.items()}
    floor = s["position"][2] + 0.02
    return sum(cross(tri, t, floor=floor) for t in near.values() if len(t)) + buried(tri, near) + inside(s)


def box_hits(slot, base=BASE):
    """Room triangles inside a box (the kit's test, clearance.triangles): a person's standing room."""
    c, r, R = C.box(slot)
    r = r - C.EPS
    bounds = np.abs(R) @ r
    n = 0
    for m, t in T.items():
        lo, hi = B[m]
        ids = np.flatnonzero(((lo <= c + bounds) & (hi >= c - bounds)).all(1))
        if not len(ids):
            continue
        local = (t[ids] - c) @ R
        fl = min(base, 2 * r[2])
        d = np.array([0, 0, 0.5 * fl])
        n += int(C.triangles(local - d, r - d).sum())
    return n


def surface(t, x, y, z, w, d, a, bounds=None, nearest=False):
    """The face of t under the footprint's centre and four inner corners: the highest not over 0.3 m above z, or
    with `nearest` the resting face nearest z (within 0.3 m of it): a board's top, never its underside or the board
    above; with nearest="top" the highest resting face under each point (a basket's floor under what is put in it). A resting face is one with nothing of t in the 8 cm over it, whichever way its triangle is wound."""
    lo, hi = bounds if bounds is not None else (t.min(1), t.max(1))
    c, s = math.cos(a), math.sin(a)
    r = math.hypot(w, d) / 2
    ids = np.flatnonzero((lo[:, 0] <= x + r) & (hi[:, 0] >= x - r) & (lo[:, 1] <= y + r) & (hi[:, 1] >= y - r)
                         & (lo[:, 2] <= z + 0.4) & (hi[:, 2] >= z - 0.6))
    A, Bv, Cv = t[ids, 0], t[ids, 1], t[ids, 2]
    e1, e2 = Bv - A, Cv - A
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    ok = np.abs(det) > 1e-12
    det = np.where(ok, det, 1.0)
    out = []
    for i, j in ((0, 0), (-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3)):
        px, py = x + c * i * w - s * j * d, y + s * i * w + c * j * d
        u = ((px - A[:, 0]) * e2[:, 1] - (py - A[:, 1]) * e2[:, 0]) / det
        v = (e1[:, 0] * (py - A[:, 1]) - e1[:, 1] * (px - A[:, 0])) / det
        h = A[:, 2] + u * e1[:, 2] + v * e2[:, 2]
        hs = h[ok & (u >= 0) & (v >= 0) & (u + v <= 1)]
        if nearest:
            hs = np.unique(np.round(hs, 4))
            tops = [float(q) for q in hs if (abs(q - z) <= 0.3 if nearest is True else q <= z + 0.3)
                    and not ((hs > q + 0.001) & (hs <= q + 0.08)).any()]
            out.append((min(tops, key=lambda q: abs(q - z)) if nearest is True else max(tops)) if tops else None)
            continue
        zs = hs[hs <= z + 0.3]
        out.append(float(zs.max()) if len(zs) else None)
    return out


FLOOR = None
FLOOR_B = None   # its triangles' reach, measured once: an outdoor space holds a million of them


def under(x, y, z, w, d, a):
    """The room's floor under a footprint."""
    global FLOOR, FLOOR_B
    if FLOOR is None:   # the faces that look up: a floor, a slab, a tread, a counter's top
        t = T["render"]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        FLOOR = t[np.abs(n[:, 2]) > 0.7 * np.linalg.norm(n, axis=1).clip(1e-12)]
        FLOOR_B = (FLOOR.min(1), FLOOR.max(1))
    return surface(FLOOR, x, y, z, w, d, a, FLOOR_B)


def person(name, p):
    return dict(id=name, role=name, position=[float(p[0]), float(p[1]), float(p[2]) + 0.03, 0.0],
                extent=[2 * RADIUS, 2 * RADIUS, HEIGHT - 0.06], kind="actor", advisory=True, sillLift=0)


def in_box(tri, q):
    """The thing's real triangles inside a person's or a reserve's box (the kit's box and triangle test)."""
    c, r, R = C.box(q)
    r = r - C.EPS
    return int(C.triangles((tri - c) @ R, r).sum()) if len(tri) else 0


def box_mesh(w, d, h):
    """A thing with no piece chosen yet: the box of the size given, as triangles."""
    import itertools
    cube = np.array(list(itertools.product([-.5, .5], repeat=3))) * [w, d, h] + [0, 0, h / 2]
    f = [(0, 2, 6, 4), (1, 5, 7, 3), (2, 3, 7, 6), (0, 4, 5, 1), (0, 1, 3, 2), (4, 6, 7, 5)]
    return np.array([[cube[i] for i in t] for a, b, c, d2 in f for t in ((a, b, c), (c, d2, a))])


# ---- the room's fixed volumes: the kit's reserves, where people stand and walk, where the kit looks from
# every reserve the room's programme holds, whichever way it is written (reserves with their access, reserve,
# objects), each with the kit's own id, its kind (a thing's or a person's) and its sill lift
kit = [dict(q, key=q["id"], id="kit:" + q["role"]) for q in C.reservations(room)]
if not job.get("shell"):   # our own stations stand on the surface truly under them (paving over land, a deck)
    def _snap(p):
        top = None   # the highest surface within a step of the point: paving over the land it lies on
        for h in np.arange(0.0, 0.95, 0.15):
            sup = [v for v in under(p[0], p[1], p[2] + float(h), 0.3, 0.3, 0.0) if v is not None]
            if sup and (top is None or max(sup) > top):
                top = max(sup)
        return [p[0], p[1], p[2] if top is None else top]
    room["arrival"] = _snap(room["arrival"])
    room["checks"] = {k: _snap(v) for k, v in room["checks"].items()}
LEVEL = 0.12 if job.get("outdoors") else 0.03   # how far a footprint's bed may vary: paving and earth, or a floor
STAND = 0.15 if job.get("outdoors") else 0.02   # the uneven bed a person's standing room allows under it
WALL_OF: dict = {}


def nearest_wall(p):
    """The direction into the nearest standing wall from a point, square to its face: outdoors a wall runs at any
    angle, so it is found by rays all round at two heights and its face's own direction measured."""
    best = None
    for k in range(72):
        a = k * math.pi / 36
        d = (math.cos(a), math.sin(a), 0.0)
        r = sight(ROOM, np.array([[p[0], p[1], p[2] + 0.5], [p[0], p[1], p[2] + 1.1]]), d, 14.0)
        if np.isfinite(r).all() and abs(r[0] - r[1]) < 0.12 and (best is None or r.mean() < best[0]):
            best = (float(r.mean()), a)
    if best is None:
        if job.get("timing"):
            for k in range(0, 72, 6):
                a = k * math.pi / 36
                r = sight(ROOM, np.array([[p[0], p[1], p[2] + 0.5], [p[0], p[1], p[2] + 1.1]]),
                          (math.cos(a), math.sin(a), 0.0), 14.0)
                print(f"  wall rays from {[round(v, 2) for v in p]} at {k * 5} deg: {r}", file=sys.stderr)
        return None
    hits = []
    for a in (best[1] - 0.07, best[1] + 0.07):
        r = float(sight(ROOM, np.array([[p[0], p[1], p[2] + 0.8]]), (math.cos(a), math.sin(a), 0.0), 14.0)[0])
        if not np.isfinite(r):
            return (math.cos(best[1]), math.sin(best[1]))
        hits.append((p[0] + math.cos(a) * r, p[1] + math.sin(a) * r))
    tx, ty = hits[1][0] - hits[0][0], hits[1][1] - hits[0][1]
    n = math.hypot(tx, ty) or 1.0
    d = (ty / n, -tx / n)
    return d if d[0] * math.cos(best[1]) + d[1] * math.sin(best[1]) > 0 else (-d[0], -d[1])


def own_walls(it):
    """`wall` in a thing's walls is the nearest standing wall to its datum (its neighbour's wall for a thing placed
    at another): given its own direction under a key of its own."""
    named = next((w for w in (it.get("walls") or {}) if w in FACES), None)
    if named and not it.get("near") and not it.get("at"):
        it["near"] = named   # a surveyed face is its own datum: the run nearest its middle
    if "wall" not in (it.get("walls") or {}):
        return
    of = (it.get("at") or {}).get("of")
    key = WALL_OF.get(of)
    if key is None:
        d = nearest_wall(datum(it.get("near") or of or "centre"))
        if d is None:
            raise SystemExit(f"layout: {it['id']}: no standing wall within 14 m of its datum")
        key = f"wall:{it['id']}"
        DIRS[key] = d
    WALL_OF[it["id"]] = key
    it["walls"] = {(key if w == "wall" else w): g for w, g in it["walls"].items()}


FACES: dict = {}
LEVELS: list = []   # the room's floor levels, from where its people stand
CELL = 0.05
OPEN: dict = {}


def open_space(lv):
    """The room's free space at one floor level, found first, from the shell's real triangles: a 5 cm plan grid of
    where there is floor within 0.3 m of the level and nothing of the shell from the shin (0.25 m) to 0.9 m (a thing
    stands under a stair's soffit where a person does not; a thing too tall for it is refused by its own shape), kept
    where it joins a spot a person stands at on that level (the arrival, a check point, a route). Returns the grid
    and its corner."""
    if lv in OPEN:
        return OPEN[lv]
    from scipy import ndimage
    t = T["render"][:N_ROOM]
    g, vlo, fab = vox()   # the room's taken space: the fabric's cells in the band are the solid
    lo, shape = vlo[:2], g.shape[:2]
    k0, k1 = (np.floor((np.array([lv + 0.25, lv + 0.9]) - vlo[2]) / VCELL).astype(int)).clip(0, g.shape[2] - 1)
    solid = fab[:, :, k0 + 1:k1 + 1].any(2)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    z0, z1 = t[:, :, 2].min(1), t[:, :, 2].max(1)
    up = (np.abs(n[:, 2]) > 0.7 * np.linalg.norm(n, axis=1).clip(1e-12)) & (z1 > lv - 0.3) & (z0 < lv + 0.3)
    floor = np.zeros(shape, bool)
    for _, P in in_parts(t[up]):
        P = P.reshape(-1, 3)
        P = P[np.abs(P[:, 2] - lv) <= 0.3]
        ij = np.floor((P[:, :2] - lo) / CELL).astype(int)
        floor[ij[:, 0], ij[:, 1]] = True
    lab, _ = ndimage.label(floor & ~solid)
    marks = [room["arrival"]] + list((room.get("checks") or {}).values()) \
        + [q for line in (room.get("routes") or {}).values() for q in line]
    ids = set()
    for m in marks:
        if abs(float(m[2]) - lv) > 0.75:
            continue
        i, j = np.floor((np.asarray(m[:2], float) - lo) / CELL).astype(int)
        near = lab[max(i - 4, 0):i + 5, max(j - 4, 0):j + 5]
        ids |= set(np.unique(near[near > 0]).tolist())
    # and any other free space a person could stand in (a cell behind its gate, a vault past a shut door): 0.6 m
    # clear across somewhere in it, which the inside of a wall's solid never is
    wide = ndimage.distance_transform_edt(lab > 0) * CELL >= 0.3
    air, _ = ndimage.label(~solid)   # but never the ground outside the walls: what the grid's rim reaches round
    rim = set(np.unique(np.concatenate([air[0], air[-1], air[:, 0], air[:, -1]])).tolist()) - {0}   # the solid
    outside = np.isin(air, sorted(rim))
    ids |= set(np.unique(lab[wide]).tolist()) - set(np.unique(lab[outside & (lab > 0)]).tolist())
    OPEN[lv] = (np.isin(lab, sorted(ids - {0})), lo)
    return OPEN[lv]


def open_at(lv, x, y, r=1):
    """Whether a spot (and the cells round it) is the room's free space at that level."""
    g, lo = open_space(lv)
    i, j = np.floor((np.array([x, y]) - lo) / CELL).astype(int)
    if i - r < 0 or j - r < 0 or i + r >= g.shape[0] or j + r >= g.shape[1]:
        return False
    return bool(g[i - r:i + r + 1, j - r:j + r + 1].all())
SITE = None    # the kit's own survey of the place's outdoors (layout_site.py), set below once the room is measured
KEPT = "the kit keeps it free: a reserved pitch (`fills`), a yard's or court's open paving, or open ground; " \
       "`on_ways` where the plan truly has it there"


def bed_under(s):
    """The kept piece a floor thing would be resting on (a lane with its pavement, a stoop, a stair, a cover), by
    rays straight down from points over its real outline to the first face under each: None on a bed."""
    if LABEL is None or not job.get("kept_names"):
        return None
    if "cloud" not in s:
        points(s)
    x, y, z, a = s["position"]
    c, sn = math.cos(a), math.sin(a)
    Q = s["cloud"][np.linspace(0, len(s["cloud"]) - 1, 96).astype(int)][:, :2]
    o = np.column_stack((x + c * Q[:, 0] - sn * Q[:, 1], y + sn * Q[:, 0] + c * Q[:, 1], np.full(len(Q), z + 0.35)))
    h = ROOM.run(np.ascontiguousarray(o, "f"), np.ascontiguousarray(np.tile((0, 0, -1), (len(o), 1)), "f"), output=1)
    hit = (h["geomID"] >= 0) & (np.abs(h["tfar"] - 0.35) <= LEVEL + 0.06) & (h["primID"] < len(LABEL))
    got = LABEL[h["primID"][hit]]
    got = got[got > 0]
    if not len(got):
        return None
    return job["kept_names"][int(np.bincount(got).argmax()) - 1]


def kept_free(it, s):
    """Why a floor thing may not stand here by the kit's own knowledge of the place, or None: what it would bed on,
    then what the kit's ground dressing keeps clear, against the thing's real outline."""
    if it.get("on") or it.get("hung") or it["id"] in job.get("on_ways", []):
        return None
    name = bed_under(s)
    if name:   # the kit packs its built work into batches named Fixed...: the name says nothing to a reader
        return "it would stand on " + ("the kit's built work (a stoop, a door's flags, a plinth, a cover)"
                                       if name.startswith("Fixed") else f"a {name}" if name.startswith("street")
                                       else f"the kit's {name}")
    if SITE is not None:
        if "plan" not in s:
            s["plan"] = LS.outline(s["local"])
        hit = SITE.blocked(LS.standing(s["plan"], s["position"]))
        if hit:
            return f"it stands in the clear ground of {LS.plain(hit[0])} ({hit[1]:.2f} m in)"
    return None


def wall_faces():
    """The room surveyed: every standing wall face a thing can be backed to, from the room's real triangles, each
    with its ends, its length and the way it looks. An alcove's back and returns, a chimney breast's cheeks, a
    partition's two sides, a stair enclosure and a post's faces are each a face of their own; nothing is wrapped."""
    t = T["render"][:N_ROOM].astype(float)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(n, axis=1)
    floor = T["render"][:N_ROOM][np.abs(n[:, 2]) > 0.7 * ln.clip(1e-12)]   # the shell's own floors, bare
    floor_b = (floor.min(1), floor.max(1))
    zs = sorted([float(room["arrival"][2])] + [float(v[2]) for v in (room.get("checks") or {}).values()])
    levels = []
    for z in zs:   # a face is read with its floor within 0.3 m of a level: a floor half a metre up or down (a cell's
        if not levels or z - levels[-1] > 0.25:   # raised slab, a ladder's head) is a level of its own
            levels.append(z)
    LEVELS[:] = levels
    found = []
    for lv in levels:
        m = (ln > 1e-5) & (np.abs(n[:, 2]) < 0.25 * ln) & (t[:, :, 2].max(1) > lv + 0.3) & (t[:, :, 2].min(1) < lv + 1.7)
        tt = t[m]
        ang = np.arctan2(n[m][:, 1], n[m][:, 0]) % math.pi
        ab = np.round(ang / (math.pi / 36)).astype(int) % 36
        for b in np.unique(ab):
            a = b * math.pi / 36
            nx, ny = math.cos(a), math.sin(a)
            tx, ty = -ny, nx
            sel = tt[ab == b]
            offs = (sel[:, :, 0] * nx + sel[:, :, 1] * ny).mean(1)
            ob = np.round(offs / 0.06).astype(int)
            for o in np.unique(ob):
                g = sel[ob == o]
                d_off = float(offs[ob == o].mean())
                along = g[:, :, 0] * tx + g[:, :, 1] * ty
                lo_, hi_ = along.min(1), along.max(1)
                z0, z1 = g[:, :, 2].min(1).clip(lv, lv + 1.9), g[:, :, 2].max(1).clip(lv, lv + 1.9)
                segs = []
                for i in np.argsort(lo_):
                    if segs and lo_[i] <= segs[-1][1] + 0.08:
                        segs[-1][1] = max(segs[-1][1], float(hi_[i]))
                        segs[-1][2] = min(segs[-1][2], float(z0[i]))
                        segs[-1][3] = max(segs[-1][3], float(z1[i]))
                    else:
                        segs.append([float(lo_[i]), float(hi_[i]), float(z0[i]), float(z1[i])])
                for s0, s1, za, zb in segs:
                    if s1 - s0 < 0.6 or zb - za < 0.9:
                        continue
                    for sg in (1, -1):   # the side that looks into the room, read every quarter metre along it:
                        def read(q, sg=sg, wall_only=False):   # floor before it and the face's own front, or None
                            fx = tx * q + nx * d_off + sg * 0.35 * nx
                            fy = ty * q + ny * d_off + sg * 0.35 * ny
                            sup = [lv] if wall_only else [v for v in surface(floor, fx, fy, lv + 0.3, 0.2, 0.2, 0.0,
                                                                             floor_b) if v is not None]
                            o = np.ascontiguousarray([[fx, fy, lv + h] for h in (0.3, 1.0, 1.6)], "f")
                            dv = np.ascontiguousarray(np.tile((-sg * nx, -sg * ny, 0.0), (3, 1)), "f")
                            h = BARE.run(o, dv, output=1)
                            rr = np.where((h["geomID"] >= 0) & (h["tfar"] <= 1.0), h["tfar"], np.inf)
                            r = float(rr[1])   # a wall from the shin to the chest, not a rail, a stringer or a ledge
                            # and its front, seen from the room: never a face looked at from inside the wall's solid
                            # the spot before it is the room's free space, joined to where people stand: never a
                            # face looked at from inside a wall's solid, a breast or the wall it runs into
                            front = np.isfinite(r) and (wall_only or open_at(lv, fx, fy))
                            if sup and abs(max(sup) - lv) <= 0.3 and np.isfinite(rr[:2]).all() and front \
                                    and abs(r - 0.35) <= 0.12 and abs(float(rr[0]) - r) <= 0.2:
                                return (float(q), r, bool(np.isfinite(rr[2]) and abs(float(rr[2]) - r) <= 0.2))
                            return None

                        def end(good, bad):   # where the run truly ends, to a centimetre
                            while abs(bad - good) > 0.01:
                                m = (good + bad) / 2
                                good, bad = (m, bad) if read(m) else (good, m)
                            return good
                        runs, cur = [], []
                        for q in np.arange(s0 + 0.12, s1 - 0.1, 0.25):
                            got = read(q)
                            if got:
                                cur.append(got)
                            elif cur:
                                runs.append(cur)
                                cur = []
                        if cur:
                            runs.append(cur)
                        def on(e, way):   # a sample reads 0.2 wide: the end goes on its last 0.1 m only where
                            fx = tx * e + nx * d_off + sg * 0.35 * nx   # the wall itself goes on (never over a
                            fy = ty * e + ny * d_off + sg * 0.35 * ny   # post or a jamb, never into a side wall)
                            h = BARE.run(np.ascontiguousarray([[fx, fy, lv + 0.6]], "f"),
                                         np.ascontiguousarray([[way * tx, way * ty, 0.0]], "f"), output=1)
                            far = float(h["tfar"][0]) if h["geomID"][0] >= 0 else 1.0
                            for k in range(min(10, int(far / 0.01)), 0, -1):
                                if all(read(e + way * 0.01 * j, wall_only=True) for j in range(1, k + 1)):
                                    return e + way * 0.01 * k
                            return e
                        def parts(q0, q1, sg=sg):   # the run cut where a post or a pier too narrow for the
                            qs = np.arange(q0 + 0.02, q1 - 0.01, 0.04)   # quarter-metre reading stands proud of it
                            if not len(qs):
                                return [(q0, q1)]
                            o = np.ascontiguousarray([[tx * q + nx * d_off + sg * 0.35 * nx,
                                                       ty * q + ny * d_off + sg * 0.35 * ny, lv + 1.0] for q in qs], "f")
                            dv = np.ascontiguousarray(np.tile((-sg * nx, -sg * ny, 0.0), (len(qs), 1)), "f")
                            h = BARE.run(o, dv, output=1)
                            ok = (h["geomID"] >= 0) & (np.abs(h["tfar"] - 0.35) <= 0.12)
                            out, a0 = [], None
                            for q, good in zip(qs, ok):
                                if good and a0 is None:
                                    a0 = q0 if q == qs[0] else float(q) - 0.02
                                elif not good and a0 is not None:
                                    out.append((a0, float(q) - 0.02))
                                    a0 = None
                            if a0 is not None:
                                out.append((a0, q1))
                            return out
                        spans = []
                        for run in runs:
                            q0 = on(end(run[0][0], max(run[0][0] - 0.25, s0 - 0.02)), -1)
                            q1 = on(end(run[-1][0], min(run[-1][0] + 0.25, s1 + 0.02)), 1)
                            q0, q1 = max(q0, s0), min(q1, s1)
                            for q0, q1 in parts(q0, q1):
                                if q1 - q0 >= 0.6:
                                    spans.append((q0, q1, run))
                        for q0, q1, run in spans:
                            off = d_off + sg * (0.35 - float(np.median([r for _, r, _ in run])))
                            sm = (q0 + q1) / 2
                            found.append(dict(level=round(lv, 2), into=(-sg * nx, -sg * ny), length=round(q1 - q0, 2),
                                              a=[round(tx * q0 + nx * off, 2), round(ty * q0 + ny * off, 2)],
                                              b=[round(tx * q1 + nx * off, 2), round(ty * q1 + ny * off, 2)],
                                              mid=[round(tx * sm + nx * off, 2), round(ty * sm + ny * off, 2),
                                                   round(lv, 2)], tan=(tx, ty), tall=all(t for _, _, t in run)))
    found.sort(key=lambda f: -f["length"])
    kept = []
    for f in found:   # one face once: the same face read at a neighbouring offset is dropped
        def same(k, f=f):   # looking the same way, in the same plane, over the same stretch
            if abs(k["level"] - f["level"]) > 0.6 or k["into"][0] * f["into"][0] + k["into"][1] * f["into"][1] < 0.98:
                return False
            rel = (f["mid"][0] - k["mid"][0], f["mid"][1] - k["mid"][1])
            if abs(rel[0] * k["into"][0] + rel[1] * k["into"][1]) > 0.15:
                return False
            c = rel[0] * k["tan"][0] + rel[1] * k["tan"][1]   # f's middle along k
            return abs(c) < k["length"] / 2 + f["length"] / 2 - 0.5 * f["length"]
        if not any(same(k) for k in kept):
            kept.append(f)
    cx, cy = (RLO[0] + RHI[0]) / 2, (RLO[1] + RHI[1]) / 2
    kept.sort(key=lambda f: (f["level"], -math.atan2(f["mid"][0] - cx, f["mid"][1] - cy) % (2 * math.pi)))
    for i, f in enumerate(kept):
        FACES[f"w{i + 1}"] = f
        DIRS[f"w{i + 1}"] = f["into"]


stations = [person("kit: arrival", room["arrival"])] + [person("kit: check " + k, v)
                                                         for k, v in room.get("checks", {}).items()]
for k, line in room.get("routes", {}).items():
    for p, q in zip(line, line[1:]):
        n = max(1, int(math.dist(p[:2], q[:2]) / 0.4))
        stations += [person(f"kit: route {k}", [p[j] + (q[j] - p[j]) * t / n for j in range(3)]) for t in range(n + 1)]
for k, v in (room.get("views") or {}).items():   # the kit judges the room from these eyes: nothing stands in one
    sup = [h for h in under(v[0][0], v[0][1], v[0][2] - 1.3, 0.3, 0.3, 0) if h is not None]
    if sup:
        q = person("kit: view " + k, [v[0][0], v[0][1], min(sup)])
        q["extent"] = [0.3, 0.3, v[0][2] - min(sup) + 0.15]
        stations.append(q)
for p in job.get("keep_free") or []:
    stations.append(person("way: " + str(p.get("name") or "way"), p["at"]))
RLO, RHI = T["render"][:N_ROOM].reshape(-1, 3).min(0), T["render"][:N_ROOM].reshape(-1, 3).max(0)
if not job.get("outdoors"):
    wall_faces()
ZONES: dict = {}
PITCHES: list = []
WINDOWS = []   # the kit's own daylight sockets: where its windows are
if city is not None:
    for key, x, y, z, a, *_ in city["layout"]:
        c0, s0 = math.cos(a), math.sin(a)
        for role, *pose in city["pieces"][key].get("sockets", []):
            if role == "daylight":
                WINDOWS.append([x + c0 * pose[0] - s0 * pose[1], y + s0 * pose[0] + c0 * pose[1], z + pose[2]])


def before_window(s, d):
    """Whether the thing, backed along d, stands before a window and reaches above its sill."""
    x, y, z, _ = s["position"]
    tx, ty = -d[1], d[0]
    w = (s["extent"][0] if abs(d[1]) > abs(d[0]) else s["extent"][1]) / 2
    for wx, wy, wz in WINDOWS:
        along, out = (wx - x) * tx + (wy - y) * ty, (wx - x) * d[0] + (wy - y) * d[1]
        if abs(along) < w + 0.45 and 0 < out < 1.6 and z + s["extent"][2] > wz - 0.75 and z < wz + 0.6:
            return True
    return False

slots: list[dict] = []
FILLED: set = set()   # reserves a placed thing fills, each by its own key (a role may be reserved more than once)


def slot_of(role):
    """The first reserve of that role not yet filled, or None."""
    return next((q for q in kit if q["role"] == role and q.get("key", q["id"]) not in FILLED), None)
users: list[dict] = []
WT: dict[str, np.ndarray] = {}
BY: dict[str, dict] = {}


def roles_of(s):
    """The reserves a thing stands for: the one it fills where the kit set it, and any it takes from another place
    in the room (a real bed on a wall takes the kit's `bed`: that reserve is then no longer kept empty)."""
    t = s.get("takes") or []
    return ([str(s["fills"])] if s.get("fills") else []) + ([t] if isinstance(t, str) else list(t))


SHARED: dict = {}


def shared(role):
    """The people's boxes the kit itself drew over a reserve (its own access, a check point beside it): what stands
    for the reserve may share space with them as the reserve does."""
    if role not in SHARED:
        q = next((k for k in kit if k["id"] == "kit:" + role), None)
        got = {"kit:" + role + "Access"}
        if q is not None:
            c, r, R = C.box(q)
            g = np.array([[a, b, d] for a in np.linspace(-1, 1, 7) for b in np.linspace(-1, 1, 7) for d in (-1, 0, 1)])
            P = c + (g * r) @ np.asarray(R).T
            for o in kit + stations:
                co, ro, Ro = C.box(o)
                if o["id"] != q["id"] and (np.abs((P - co) @ Ro) <= ro).all(1).any():
                    got.add(o["id"])
        SHARED[role] = got
    return SHARED[role]


def own(s, o):
    """Volumes a thing may share space with: what it stands on, what stands on it, the reserve it stands for and
    what the kit drew over that reserve."""
    if s.get("on") == o["id"] or o.get("on") == s["id"]:
        return True
    for role in roles_of(s):
        if (o["id"] == "kit:" + role and o.get("key", o["id"]) == s.get("slot", o.get("key", o["id"]))) \
                or o["id"] == f"kit: attendant of {role}" or o["id"] in shared(role):
            return True   # who attends a filled pitch stands at the thing's own front
    if roles_of(s) and o["id"].startswith("kit: check "):
        return True   # a check point by a reserve: whether a person still stands there is the walk's body test

    return False


def nested(s, o):
    """Two things in one place whose faces never cross: one standing where the other stands (most of its points on
    the other's own faces), or one wholly inside the other (most of its points see the other on five sides or all
    six). Returns how many of its points say so, or 0."""
    from scipy.spatial import cKDTree
    P = points(s)
    P = P[np.linspace(0, len(P) - 1, min(len(P), 400)).astype(int)]
    Q = points(o)
    if len(P) and len(Q):
        same = int((cKDTree(Q).query(P, distance_upper_bound=0.008)[0] < 0.008).sum())
        if same > 0.5 * len(P):
            return same
    if o["id"] not in SEEN or not len(P):
        return 0
    P = P[np.linspace(0, len(P) - 1, min(len(P), 60)).astype(int)]
    hit = np.zeros(len(P), int)
    for d in SIX:
        hit += np.isfinite(sight(SEEN[o["id"]], P, d, 6.0))
    inside = int((hit >= 5).sum())
    return inside if inside > 0.5 * len(P) else 0


def clashes(s, tri=None, first=False, people=True, skip=()):
    """What the thing's real triangles meet: other placed things' real triangles, and the boxes kept for people."""
    tri = WT[s["id"]] if tri is None else tri
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    out = []
    for o in slots:
        if o["id"] == s["id"] or o["id"] in skip:
            continue
        ot = WT[o["id"]]
        if (ot.reshape(-1, 3).min(0) > hi).any() or (ot.reshape(-1, 3).max(0) < lo).any():
            continue
        floor = max(s["position"][2], o["position"][2]) + 0.02 if own(s, o) else None
        n = cross(tri, ot, floor=floor)
        if not n and not own(s, o):   # faces that never cross: the same place taken twice, or one inside the other
            n = nested(s, o) or nested(o, s)
        if n:
            out.append((o["id"], n))
            if first:
                return out
    for q in (kit + users + stations) if people else ():
        if own(s, q) or q["id"].startswith(s["id"] + " user") or q.get("key", q["id"]) in FILLED:
            continue
        qx, qy, qz, _ = q["position"]
        qr = math.hypot(q["extent"][0], q["extent"][1]) / 2
        if qx - qr > hi[0] or qx + qr < lo[0] or qy - qr > hi[1] or qy + qr < lo[1] or qz > hi[2] \
                or qz + q["extent"][2] < lo[2]:
            continue
        n = in_box(tri, q)
        if n:
            out.append((q["id"], n))
            if first:
                return out
    return out


def datum(name):
    """A named point of the room or of a placed thing: [x, y, z]."""
    name = str(name)
    if name in BY:
        return list(BY[name]["position"][:3])
    if name in FACES:   # a surveyed wall face: the floor before its middle
        f = FACES[name]
        return [f["mid"][0], f["mid"][1], f["mid"][2]]
    if name in ("arrival", "door"):
        return [float(v) for v in room["arrival"][:3]]
    if name == "centre":
        return [float((RLO[0] + RHI[0]) / 2), float((RLO[1] + RHI[1]) / 2), float(room["arrival"][2])]
    kind, _, key = name.partition(":")
    if kind == "zone" and key in ZONES:   # a named space of the kit's: where a person arrives in it
        return [float(v) for v in ZONES[key]["at"]]
    if kind == "check" and key in room.get("checks", {}):
        return [float(v) for v in room["checks"][key][:3]]
    if kind == "kit":
        q = next((q for q in kit if q["role"] == key), None)
        if q:
            return list(q["position"][:3])
    if kind == "view" and key in (room.get("views") or {}):
        v = room["views"][key][0]
        return [v[0], v[1], v[2] - 1.5]
    raise SystemExit(f"layout: no datum '{name}' (arrival, centre, check:<name>, kit:<role>, view:<name> or a thing "
                     f"placed before this one; this room's checks {sorted(room.get('checks', {}))}, reserves "
                     f"{sorted(q['role'] for q in kit)})")


def own_size(s):
    """The thing's width and depth in its own frame (its footprint before it is turned)."""
    L = s["local"].reshape(-1, 3)
    e = L.max(0) - L.min(0)
    return float(e[0]), float(e[1])


DIP = 0.06   # how far under a thing's bed a part of the floor may fall: a gutter, a joint, a worn flag


def rest_on(ok):
    """The height a footprint rests at: its highest floor, where the rest of the floor under it falls no more than a
    gutter's depth below (it bridges the gutter, never sinks into it); at a real step, the lower floor (and the
    step above it then refuses the spot)."""
    return max(ok) if max(ok) - min(ok) <= DIP else max(v for v in ok if v <= min(ok) + LEVEL)


def seat(s):
    """The thing's underside set on the floor under its footprint; notes on what it stands over."""
    x, y, z, a = s["position"]
    sup = under(x, y, z + (0.5 if job.get("outdoors") else 0.1), *own_size(s), a)   # outdoors the ground rises
    ok = [v for v in sup if v is not None]
    if job.get("timing"):
        print(f"  seat {s['id']} at {[round(v, 2) for v in s['position'][:3]]}: under it {sup}", file=sys.stderr)
    if not ok:
        return [un("NO_SUPPORT", "nothing under it")]
    s["position"][2] = rest_on(ok) + 0.004
    if len(ok) < 5:
        return [un("PART_SUPPORT", "part of it stands over nothing")]
    return ["stands by a step"] if max(ok) - min(ok) > 0.03 else []


def stands(s):
    x, y, z, a = s["position"]
    sup = under(x, y, z + 0.1, *own_size(s), a)
    return all(v is not None and -DIP <= v - (z - 0.004) <= LEVEL for v in sup)


def points(s):
    """Points over the thing's real shape where it stands, its feet's last 2 cm left out (they rest on the floor)."""
    if "cloud" not in s:
        c = cloud(s["local"], 0.03)
        if len(c) > 9000:
            c = c[np.random.default_rng(7).choice(len(c), 9000, replace=False)]
        s["cloud"] = np.concatenate((c, s["local"].reshape(-1, 3)))
    x, y, z, a = s["position"]
    c, sn = math.cos(a), math.sin(a)
    P = s["cloud"] @ np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]]).T + [x, y, z]
    up = P[P[:, 2] > z + 0.02]
    return up if len(up) else P   # a thing under 2 cm tall (scattered hay, a rug, a flat tray) is all of its points


def travel(s, d, things=True, only=None, reach=8.0):
    """How far the thing's real shape can go along d before it meets the room (and, with `things`, what is placed;
    `only`: that one thing alone): every point of it looks along d, and the nearest face seen is where it meets.
    The kit seats its own stock the same way, by rays to the wall behind (ground_dress.furnish)."""
    P = points(s)
    d3 = (d[0], d[1], 0.0)
    if only is not None:
        return float(sight(SEEN[only], P, d3, reach).min())
    k = float(sight(ROOM, P, d3, reach).min())
    if things:
        for oid, sc in SEEN.items():
            if oid != s["id"] and oid != s.get("on"):
                k = min(k, float(sight(sc, P, d3, reach).min()))
    return k


def push(s, d, near=None, things=True, only=None, reach=8.0):
    """The thing moved along d until its real shape meets what is there, left a centimetre short: the place where
    the two faces meet, measured, not chosen. Returns how far it went, or None where nothing is met."""
    k = travel(s, d, things, only, reach)
    if not np.isfinite(k):
        return None
    k = max(0.0, k - 0.01)
    s["position"][0] += d[0] * k
    s["position"][1] += d[1] * k
    return k


def backing(s, d, reach=8.0):
    """The wall behind the thing, as the kit reads the wall behind a seat: six rays from its middle plane, at three
    places across its width and two heights. Standing fabric, flat to 40 mm, or it is no backing (a window bay, a
    doorway, a post beside a recess)."""
    x, y, z, _ = s["position"]
    tx, ty = -d[1], d[0]
    ow, od = own_size(s)   # its own width along the wall, whatever angle the wall runs at
    ux, uy = turned((tx, ty), -s["position"][3])
    w = abs(ux) * ow + abs(uy) * od
    h = s["extent"][2]
    o = [[x + tx * u * w, y + ty * u * w, z + f * h] for u in (-0.35, 0.0, 0.35) for f in (0.3, 0.8)]
    wall = sight(ROOM, np.array(o), (d[0], d[1], 0.0), reach)
    return bool(np.isfinite(wall).all() and np.ptp(wall) <= (0.2 if job.get("outdoors") else 0.04))   # outdoors a wall has a plinth at its foot


def near_of(s, reach):
    W = world(s).reshape(-1, 3)
    return around(W.min(0) - [reach, reach, 0], W.max(0) + [reach, reach, 0], 0.05)


def free(s, near=None):
    return stands(s) and not clashes(s, world(s), first=True)


def off_wall(c, ws):
    """Whether the thing's real shape stands clear of the room here, backed off its walls a centimetre at a time
    (rays are 3 cm apart: a skirting or a brace between them is cleared so), 8 cm at most."""
    for _ in range(9):
        if not hits_room(c):
            return True
        for w in ws:
            c["position"][0] -= DIRS[w][0] * 0.01
            c["position"][1] -= DIRS[w][1] * 0.01
    return False


GROUP_WHY: dict = {}


def group_ok(it, c):
    """Whether everything placed at this thing (its arrangement) fits with it standing as c: an arrangement moves
    as one, and a spot that holds the table but not its chairs is no spot."""
    members = [t for t in job["things"] if (t.get("at") or {}).get("of") == it["id"] and not t.get("loose")]
    if not members:
        return True
    keep = (BY.get(c["id"]), WT.get(c["id"]), SEEN.get(c["id"]))
    BY[c["id"]], WT[c["id"]] = c, world(c)
    SEEN[c["id"]] = rays_of(WT[c["id"]])
    made, ok = [], True
    try:
        for t in members:
            m = new_slot(t)
            place(dict(t), m)
            why = "has no floor" if not stands(m) else "is in the room's fabric" \
                if not off_wall(m, list(t.get("walls") or {})) else "meets something" \
                if clashes(m, world(m), first=True, skip=(c["id"],)) else kept_free(t, m)
            if why and job.get("timing"):
                print(f"  group: {c['id']} at {[round(v, 2) for v in c['position']]}: {t['id']} at "
                      f"{[round(v, 2) for v in m['position']]} {why} ({hits_room(m)})", file=sys.stderr)
            if why:
                GROUP_WHY[f"{t['id']} {why}"] = GROUP_WHY.get(f"{t['id']} {why}", 0) + 1
                ok = False
                break
            BY[m["id"]], WT[m["id"]] = m, world(m)
            slots.append(m)
            made.append(m)
            for u in t.get("users") or []:   # and the room its user stands in
                q = person(f"{m['id']} user", user_spot(t, m, u))
                if box_hits(q, base=STAND):
                    GROUP_WHY[f"{t['id']} user has no room"] = GROUP_WHY.get(f"{t['id']} user has no room", 0) + 1
                    ok = False
                    break
            if not ok:
                break
    finally:
        for m in made:
            slots.remove(m)
            BY.pop(m["id"], None)
            WT.pop(m["id"], None)
        for d_, v in zip((BY, WT, SEEN), keep):
            if v is None:
                d_.pop(c["id"], None)
            else:
                d_[c["id"]] = v
    return ok


def on_face(c, f):
    """Why the thing, pushed to its wall, does not stand on this surveyed face (within the face's own length, its back
    at the face's plane), or nothing where it does."""
    P = world(c).reshape(-1, 3)
    tx, ty = f["tan"]
    al = (P[:, 0] - f["mid"][0]) * tx + (P[:, 1] - f["mid"][1]) * ty
    deep = ((P[:, 0] - f["mid"][0]) * f["into"][0] + (P[:, 1] - f["mid"][1]) * f["into"][1]).max()
    if al.min() < -f["length"] / 2 - 0.05 or al.max() > f["length"] / 2 + 0.05:
        return "past this face's end"
    return "" if abs(deep) <= 0.25 else "something stands before the face"


def yaw_to(d, front):
    """The turn that points the piece's front (one of its own four sides, -y where none is given) along d."""
    f = OWN.get(front) or OWN["-y"]
    return math.atan2(d[1], d[0]) - math.atan2(f[1], f[0])


def place(it, s):
    """The thing put by its relation. Returns notes; s['position'] is set."""
    notes = []
    if it.get("hung"):
        it["walls"] = {it["hung"]["wall"]: 0}
    own_walls(it)
    front = it.get("front") or "-y"
    face = it.get("facing")

    def turn(d):
        s["position"][3] = yaw_to(d, front) if not it.get("yaw_set") else s["position"][3]
        P = world(dict(s, position=[0, 0, 0, s["position"][3]])).reshape(-1, 3)
        s["extent"] = (P.max(0) - P.min(0)).tolist()   # its footprint as it now stands, along the room's axes
    if face in DIRS:
        turn(DIRS[face])
    if it.get("fills"):
        any_q = next((q for q in kit if q["role"] == it["fills"]), None)
        q = slot_of(it["fills"]) or (any_q if any_q is None or any_q["kind"] != "object" else None)
        if q is None and any_q is not None:
            return [no("RESERVE_TAKEN", f"the reserve '{it['fills']}' is filled already: one thing fills a reserve")]
        off = next((p for p, _ in PITCHES if p["role"] == it["fills"] and p.get("on")), None)
        if q is None and off is not None:
            return [no("PITCH_KEPT_FREE", f"NO FREE place: the kit set the pitch '{it['fills']}' on a {off['on']}; {KEPT}")]
        if q is None:
            raise SystemExit(f"layout: {it['id']} fills '{it['fills']}', and the kit reserved no such role here "
                             f"({sorted(q['role'] for q in kit)})")
        if q["kind"] != "object":
            return [Said("input", "RESERVE_FOR_A_PERSON", f"'{it['fills']}' is where a person stands (the kit's "
                         "access, idle or marker box), never a place for a thing")]
        s["slot"] = q.get("key", q["id"])
        P0 = s["local"].reshape(-1, 3)
        e0 = P0.max(0) - P0.min(0)
        quarter = math.pi / 2 if (e0[0] > e0[1]) != (q["extent"][0] > q["extent"][1]) else 0.0
        s["position"] = [q["position"][0], q["position"][1], q["position"][2], q["position"][3] + quarter
                         + math.radians(float(it.get("turn") or 0.0))]   # its long side along the reserve's
        P = world(dict(s, position=[0, 0, 0, s["position"][3]])).reshape(-1, 3)
        s["extent"] = (P.max(0) - P.min(0)).tolist()
        if SITE is not None and it["id"] not in job.get("on_ways", []):
            # a pitch whose corner reaches the pavement: the thing stands in it clear of the pavement, moved straight
            # off the kept ground by exactly how far it reached in, never out of its pitch
            step = SITE.step_clear(LS.standing(s["plan"], s["position"]), LS.standing(
                LS.sh.box(-q["extent"][0] / 2, -q["extent"][1] / 2, q["extent"][0] / 2, q["extent"][1] / 2),
                q["position"]))
            if step and (step[0] or step[1]):
                s["position"][0] += step[0]
                s["position"][1] += step[1]
                notes.append(f"stood {math.hypot(*step):.2f} m off its pitch's middle, clear of what the kit keeps free")
        notes += seat(s)
        if min(e0[:2]) > min(q["extent"][:2]) + 0.12 or max(e0[:2]) > max(q["extent"][:2]) + 0.2:   # in its own frame
            notes.append(no("RESERVE_TOO_SMALL", f"it is {max(e0[:2]):.2f} x {min(e0[:2]):.2f} m and the reserve "
                            f"{max(q['extent'][:2]):.2f} x {min(q['extent'][:2]):.2f} m: a piece that size, or "
                            f"this one on a wall face near it with `takes: {it['fills']}`"))

        return notes
    if it.get("hung"):   # on a wall at a height: its back to the wall's real face, clear of the room and of things
        w = next(iter(it["walls"]))
        d0 = DIRS[w]
        if face is None:
            turn((-d0[0], -d0[1]))
        p = datum(it.get("near") or "centre")
        dx, dy = it.get("d") or [0, 0]
        back = 0.6 if it.get("near") in FACES or not it.get("near") else 0.0   # from a face's middle: before it
        s["position"][:3] = [p[0] + dx - d0[0] * back, p[1] + dy - d0[1] * back, p[2] + float(it["hung"]["height"])]
        s["hung"] = True
        if push(s, d0, things=False) is None:
            return [no("NO_WALL", "NO FREE place: no wall behind it here")]
        if not backing(s, d0, reach=0.3):
            return [no("WALL_NOT_FLAT", "NO FREE place: the wall is not flat behind it here (a window, a post, an opening)")]
        if not off_wall(s, [w]):
            return [no("CUTS_ROOM", "NO FREE place: it cuts the room here")]
        if clashes(s, world(s), first=True):
            return [no("TAKEN", "NO FREE place: something is there")]
        return notes
    if it.get("on") == "room":   # on a top the room itself has (a built counter, a hearth kerb, a sill, a ledge)
        p = datum(it.get("near") or "centre")
        dx, dy = it.get("d") or [0, 0]
        x, y = p[0] + dx, p[1] + dy
        if face in BY:
            turn((BY[face]["position"][0] - x, BY[face]["position"][1] - y))
        elif it.get("turn") is not None:
            s["position"][3] = math.radians(float(it["turn"]))
        sup = [h for h in under(x, y, p[2] + float(it.get("height") or 1.0) + 0.05, *own_size(s), s["position"][3])
               if h is not None]
        s["position"][:3] = [x, y, max(sup) + 0.003 if sup else p[2]]
        if len(sup) < 5 or max(sup) < p[2] + 0.15:
            return [no("NO_TOP", "NO FREE place: the room has no top under this whole spot below that height")]
        if max(sup) - min(sup) > 0.03:
            return [no("TOP_NOT_LEVEL", "NO FREE place: the top is not level under it here")]
        if hits_room(s):
            return [no("CUTS_ROOM", "NO FREE place: it cuts the room here (a jamb, a hood, a wall): a smaller piece or another "
                       "spot")]
        if clashes(s, world(s), first=True):
            return [no("TAKEN", "NO FREE place: something is there")]
        return notes
    if it.get("on"):
        o = BY[it["on"]]
        ot = WT[o["id"]]
        P = ot.reshape(-1, 3)
        lo, hi = P.min(0), P.max(0)
        if it.get("before"):   # at the top's edge before a seat: a place laid for its sitter, in the top's own frame
            oa = o["position"][3]
            L = o["local"].reshape(-1, 3)
            llo, lhi = L.min(0), L.max(0)
            bw = BY[it["before"]]["position"]
            bl = np.array(turned((bw[0] - o["position"][0], bw[1] - o["position"][1]), -oa))   # the seat, in it
            cl = np.array([(llo[0] + lhi[0]) / 2, (llo[1] + lhi[1]) / 2])
            out_ = np.array([max(llo[0] - bl[0], bl[0] - lhi[0], 0.0), max(llo[1] - bl[1], bl[1] - lhi[1], 0.0)])
            ax = int(out_[1] > out_[0]) if out_.any() else int(abs(bl[1] - cl[1]) > abs(bl[0] - cl[0]))
            own_e = own_size(s)
            quarter = it.get("yaw") is None and (own_e[ax] > own_e[1 - ax])   # its long side along that edge
            s["position"][3] = oa + (math.pi / 2 if quarter else 0.0)
            e_l = (own_e[1], own_e[0]) if quarter else own_e   # its size along the top's own axes
            half = (lhi[ax] - llo[ax]) / 2 - e_l[ax] / 2 - float(it.get("inset") or 0.12)
            c = cl.copy()
            c[ax] += math.copysign(half, bl[ax] - cl[ax])
            c[1 - ax] = min(max(bl[1 - ax], llo[1 - ax] + 0.2), lhi[1 - ax] - 0.2) + float(it.get("along") or 0.0)
            wx, wy = turned((float(c[0]), float(c[1])), oa)
            x, y = o["position"][0] + wx, o["position"][1] + wy
            Pq = world(dict(s, position=[0, 0, 0, s["position"][3]])).reshape(-1, 3)
            s["extent"] = (Pq.max(0) - Pq.min(0)).tolist()
        elif it.get("where_own"):   # across the supporter's own top, as a maker laid it (furniture_kit)
            L = o["local"].reshape(-1, 3)
            e = L.max(0) - L.min(0)
            u, v = it["where_own"]
            ox, oy = turned(((u - 0.5) * e[0], (v - 0.5) * e[1]), o["position"][3])
            x, y = o["position"][0] + ox, o["position"][1] + oy
        else:
            u, v = it.get("where") or [0.5, 0.5]
            x, y = float(lo[0] + u * (hi[0] - lo[0])), float(lo[1] + v * (hi[1] - lo[1]))
        if it.get("turn_own") is not None:
            s["position"][3] = o["position"][3] + math.radians(float(it["turn_own"]))
        if it.get("up") is not None:
            it = dict(it, z=o["position"][2] + float(it["up"]) + 0.05)
        if face in BY:
            turn((BY[face]["position"][0] - x, BY[face]["position"][1] - y))
        elif it.get("yaw") is not None:
            s["position"][3] = math.radians(float(it["yaw"]))
        top = it.get("z", float(hi[2]))   # the face of it nearest this height: a shelf board, or the top
        sup = [h for h in surface(ot, x, y, top, *own_size(s), s["position"][3],
                                  nearest=True if it.get("z") is not None else "top") if h is not None]
        if not sup:
            s["position"][:3] = [x, y, float(hi[2])]
            return [un("NO_SUPPORT", "nothing of it under this spot")]
        s["position"][:3] = [x, y, max(sup) + 0.003]
        if len(sup) < 5:
            notes.append(un("PART_SUPPORT", "overhangs its edge"))
        return notes
    if it.get("at"):
        r = it["at"]
        o = BY[r["of"]]
        d = turned(OWN[r["side"]], o["position"][3]) if r["side"] in OWN else DIRS[r["side"]]
        P = WT[o["id"]].reshape(-1, 3)
        lo, hi = P.min(0), P.max(0)
        if it.get("turn_own") is not None:   # turned against its anchor as its maker turned it
            s["position"][3] = o["position"][3] + math.radians(float(it["turn_own"]))
            Pq = world(dict(s, position=[0, 0, 0, s["position"][3]])).reshape(-1, 3)
            s["extent"] = (Pq.max(0) - Pq.min(0)).tolist()
        elif face is None and it.get("walls"):   # beside its neighbour on their wall: its back to that wall
            w0 = DIRS[next(iter(it["walls"]))]
            turn((-w0[0], -w0[1]))
        elif face is None and it.get("users"):
            turn((-d[0], -d[1]))   # what a person uses faces its neighbour; a crate or a barrel beside one does not turn
        if face in BY:
            turn((BY[face]["position"][0] - o["position"][0], BY[face]["position"][1] - o["position"][1]))
        def rest():   # seated where it ends up, and that seat's words alone
            return seat(s) if not o.get("on") else []
        off = float(r.get("along") or 0.0)
        # `along` runs the way the furniture kit measured it: for a thing's own side, its own +y (sides +x, -x) or
        # its own +x (sides +y, -y) from its middle; for a side of the room, to the left of the way out from it
        al = turned((0.0, 1.0) if r["side"] in ("+x", "-x") else (1.0, 0.0), o["position"][3]) if r["side"] in OWN \
            else (-d[1], d[0])
        start = max(hi[0] - lo[0], hi[1] - lo[1]) / 2 + max(s["extent"][:2]) / 2 + 0.3
        s["position"][0] = o["position"][0] + d[0] * start + al[0] * off
        s["position"][1] = o["position"][1] + d[1] * start + al[1] * off
        s["position"][2] = o["position"][2] if not o.get("on") else s["position"][2]
        seat(s)   # a height to measure from: where it starts says nothing of where it will stand
        if r.get("off") is not None:   # as its maker stood it: that far out from the anchor's side, then clear of it
            L = o["local"].reshape(-1, 3)
            e = L.max(0) - L.min(0)
            half = (e[0] if r["side"] in ("+x", "-x") else e[1]) / 2 if r["side"] in OWN else \
                ((hi[0] - lo[0]) if abs(d[0]) > abs(d[1]) else (hi[1] - lo[1])) / 2
            reach = half + float(r["off"])
            s["position"][0] = o["position"][0] + d[0] * reach + al[0] * off
            s["position"][1] = o["position"][1] + d[1] * reach + al[1] * off
            k = 0
            while cross(world(s), WT[o["id"]]) and k < 50:
                k += 1
                s["position"][0] += d[0] * 0.01
                s["position"][1] += d[1] * 0.01
            return notes + rest() + ([no("NOT_CLEAR", "could not be drawn clear of its neighbour")] if k >= 50 else [])
        k = push(s, (-d[0], -d[1]), only=o["id"], reach=start + 1.0)   # drawn in to its neighbour's real shape
        gap = float(r.get("gap") or 0.0)
        s["position"][0] += d[0] * gap
        s["position"][1] += d[1] * gap
        for w, dist in (it.get("walls") or {}).items():   # and kept to the wall they share
            push(s, DIRS[w], things=False)
            s["position"][0] -= DIRS[w][0] * float(dist)
            s["position"][1] -= DIRS[w][1] * float(dist)
        if k is None:   # its rays passed its neighbour (under a top, between legs): set at the neighbour's own edge
            half = ((hi[0] - lo[0]) if abs(d[0]) > abs(d[1]) else (hi[1] - lo[1])) / 2
            mine = (s["extent"][0] if abs(d[0]) > abs(d[1]) else s["extent"][1]) / 2
            cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
            s["position"][0] = cx + d[0] * (half + mine + 0.02 + gap) + al[0] * off
            s["position"][1] = cy + d[1] * (half + mine + 0.02 + gap) + al[1] * off
            n = 0
            while cross(world(s), WT[o["id"]]) and n < 40:
                n += 1
                s["position"][0] += d[0] * 0.01
                s["position"][1] += d[1] * 0.01
            if n >= 40:
                notes.append(no("NO_PLACE_BESIDE", "NO FREE place beside its neighbour on this side"))
        P1 = world(s).reshape(-1, 3)   # beside means beside: refused where it ends up away from its neighbour
        away = max(P1[:, 0].min() - hi[0], lo[0] - P1[:, 0].max(), P1[:, 1].min() - hi[1], lo[1] - P1[:, 1].max())
        if away > gap + float(it.get("tolerance") or 0.3):
            notes.append(no("NOT_BESIDE", f"NO FREE place beside its neighbour: the nearest it stands is {away:.2f} m off"))
        return notes + rest()
    if it.get("walls"):
        walls = list(it["walls"].items())
        d0 = DIRS[walls[0][0]]
        if face is None:
            turn((-d0[0], -d0[1]))   # its back to the wall named first
        p = datum(it.get("near") or "centre")
        face0 = FACES.get(walls[0][0])
        if face0 is not None and it.get("near") in FACES:   # from a face's middle: it starts before the face
            p = [p[0] - d0[0] * 0.6, p[1] - d0[1] * 0.6, p[2]]
        if face0 is not None:   # a wall thing stands on its face's own floor, whatever height its datum is at (a
            p = [p[0], p[1], face0["level"]]   # reserve's top, a view's eye, a thing on a table)
        elif LEVELS:
            p = [p[0], p[1], max([v for v in LEVELS if v <= p[2] + 0.5] or [min(LEVELS)])]
        s["position"][:3] = [p[0], p[1], p[2]]
        notes += [n for n in seat(s) if len(walls) == 2]   # one wall: each spot of the run is seated on its own floor
        if len(walls) == 2:   # a corner: to one wall, to the other, and to the first again
            (w1, g1), (w2, g2) = walls
            aim = (DIRS[w1][0] + DIRS[w2][0], DIRS[w1][1] + DIRS[w2][1])
            best = None
            for start in (p, [p[0] - aim[0] * 0.8, p[1] - aim[1] * 0.8, p[2]]):
                for order in ((w1, w2, w1), (w2, w1, w2)):
                    c = dict(s, position=[start[0], start[1], s["position"][2], s["position"][3]])
                    if not stands(c) or any(push(c, DIRS[w]) is None for w in order):
                        continue
                    for w, g in walls:
                        c["position"][0] -= DIRS[w][0] * float(g)
                        c["position"][1] -= DIRS[w][1] * float(g)
                    deep = c["position"][0] * aim[0] + c["position"][1] * aim[1]
                    if free(c) and (best is None or deep > best[0]) and off_wall(c, [w1, w2]) and group_ok(it, c):
                        best = (deep, c["position"])
            if best is None:
                return notes + [no("NO_FREE_CORNER", "NO FREE corner there for its shape: another corner, a smaller piece, or "
                                      "leave it out")]
            s["position"] = list(best[1])
            return notes
        # one wall: the free runs for this thing's own shape are found first, then it is put in one
        tx, ty = -d0[1], d0[0]
        dist = float(walls[0][1])
        base = list(s["position"])
        # the datum may lie nearer the wall than the thing is deep: it starts wholly on the room's side of the
        # wall, so every point of it looks at the wall's face from in front
        deep = (s["extent"][0] if abs(d0[0]) > abs(d0[1]) else s["extent"][1]) / 2 + 0.15
        seen = float(sight(ROOM, np.array([[base[0], base[1], base[2] + 0.5 * s["extent"][2]]]),
                           (d0[0], d0[1], 0.0), 8.0).min())
        if face0 is not None:   # a named face: it starts a hand's width before that face's own plane, found from
            P0 = world(dict(s, position=base)).reshape(-1, 3)   # the survey, wherever its datum lies in the room
            back = float(((P0[:, :2] - base[:2]) @ np.array(d0)).max())
            gap = (face0["mid"][0] - base[0]) * d0[0] + (face0["mid"][1] - base[1]) * d0[1] - back - 0.05
            base[0] += d0[0] * gap
            base[1] += d0[1] * gap
        elif np.isfinite(seen) and seen < deep:
            base[0] -= d0[0] * (deep - seen)
            base[1] -= d0[1] * (deep - seen)

        any_back = it.get("backing") == "any"

        def at_t(t):
            why = None
            for g in (0.0, 0.1, 0.2, 0.35, 0.5, 0.8):   # a free place to start from, found before the face: under a
                c = dict(s, position=[base[0] + tx * t - d0[0] * g, base[1] + ty * t - d0[1] * g, base[2], base[3]])
                seat(c)   # roof's slope it is farther out; each spot is seated on its own floor
                there = taken(c) if face0 is not None and stands(c) else []
                free = stands(c) and not there
                if free or not there or there[0] != 1:   # only the room's own slope or pier is stepped back from
                    break
            if not free:
                for i in there:
                    if i > 1:
                        in_way[piece_name(i)] = in_way.get(piece_name(i), 0) + 1
                why = "no floor" if not stands(c) else "something stands before the face" if there[0] > 1 \
                    else "the room itself stands before the face"
            elif (kf := kept_free(it, c)):
                why = "kept free: " + kf.split(" (")[0].replace("it would stand on ", "").replace(
                    "it stands in the clear ground of ", "")
            elif push(c, d0, things=False) is None:
                why = "no wall"
            elif face0 is not None and (off := on_face(c, face0)):
                why = off
            elif not any_back and not backing(c, d0):
                why = "wall not flat"
            elif not any_back and before_window(c, d0):
                why = "window"
            else:
                c["position"][0] -= d0[0] * dist
                c["position"][1] -= d0[1] * dist
                if not stands(c):
                    why = "no floor at wall"
                elif (hit := clashes(c, world(c), first=True)):
                    why = f"meets {hit[0][0]}"
                elif not off_wall(c, [walls[0][0]]):
                    why = "in the wall"
                elif not group_ok(it, c):
                    why = "its group does not fit"
            tried[why] = tried.get(why, 0) + 1
            return c if why is None else None
        tried: dict = {}
        in_way: dict = {}
        got, t_at = None, 0.0
        for k in range(0, 131):
            for t in ((0.0,) if k == 0 else (k * 0.05, -k * 0.05)):
                got = at_t(t)
                if got is not None:
                    t_at = t
                    break
            if got is not None:
                break
        if got is None:
            push(s, d0, things=False)
            said = ", ".join(f"{k} at {n} spots" for k, n in sorted(tried.items(), key=lambda kv: -kv[1]))
            if in_way:   # what a layout would have to replace or move to use this face
                said += "; standing there: " + ", ".join(sorted(in_way, key=lambda k: -in_way[k])[:4])
            if GROUP_WHY:
                said += "; of its group: " + ", ".join(f"{k} x{n}" for k, n in GROUP_WHY.items())
                GROUP_WHY.clear()
            return notes + [no("NO_FREE_RUN", f"NO FREE RUN on this wall for its shape ({said}): another wall, a "
                               "smaller piece, or leave it out")]
        if it.get("run") == "centre":   # the run's two ends found, and the thing stood in its middle
            ends = []
            for sign in (1, -1):
                t = t_at
                while abs(t - t_at) < 5.0 and at_t(t + sign * 0.05) is not None:
                    t += sign * 0.05
                ends.append(t)
            mid = at_t((ends[0] + ends[1]) / 2)
            if mid is not None:
                got = mid
                notes.append(f"middle of a free run {abs(ends[0] - ends[1]) + got['extent'][int(abs(ty) > 0.5)]:.2f} m long")
        s["position"] = got["position"]
        if abs(t_at) > 0.05:
            notes.append(f"free run {abs(t_at):.2f} m from {it.get('near') or 'centre'}")
        return notes
    if it.get("from"):
        p = datum(it["from"]["of"])
        dx, dy = it["from"].get("d") or [0, 0]
        s["position"][:3] = [p[0] + dx, p[1] + dy, p[2]]
        if face in BY:
            turn((BY[face]["position"][0] - s["position"][0], BY[face]["position"][1] - s["position"][1]))
        got = seat(s)
        k = 0
        while stopped(got, "NO_SUPPORT") and k < 8:   # the datum stood over the floor (a top, a
            k += 1                                    # reserve's middle): the floor under it
            s["position"][2] = p[2] - 0.5 * k
            got = seat(s)
        return notes + got
    raise SystemExit(f"layout: {it['id']} has no relation (fills, walls, at, on or from)")


def user_spot(it, s, name):
    """Where a user of the thing stands: before its front, or at a side of it, a person's width off its real shape."""
    if isinstance(name, (list, tuple)):
        return [float(name[0]), float(name[1]), s["position"][2]]
    a = s["position"][3]
    if name == "side":   # a seat is entered from its left or its right (its furniture marker's entry points):
        fr = OWN.get(it.get("front")) or OWN["-y"]   # either side free serves
        spots = [user_spot(dict(it, front=k), s, "front") for k, v in OWN.items() if abs(v[0] * fr[0] + v[1] * fr[1]) < 0.5]
        return next((q for q in spots if not box_hits(person("try", q), base=STAND)), spots[0])
    if name in ("front", "back"):   # before a cupboard's doors; behind a chair drawn up to a table
        f = turned(OWN.get(it.get("front")) or OWN["-y"], a)
        f = f if name == "front" else (-f[0], -f[1])
    elif name in DIRS:
        f = DIRS[name]
    else:
        raise SystemExit(f"layout: {it['id']} has a user at '{name}': front, back, side, n, e, s, w, a wall face's "
                         "name or a point [x, y]")
    P = WT[s["id"]].reshape(-1, 3)
    lo, hi = P.min(0), P.max(0)
    half = (hi[0] - lo[0]) / 2 if abs(f[0]) > abs(f[1]) else (hi[1] - lo[1]) / 2
    c = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
    r = half + RADIUS + 0.06
    return [c[0] + f[0] * r, c[1] + f[1] * r, s["position"][2]]


if job.get("site"):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import layout_site as LS  # noqa: E402 - ours, beside this file
    _b = job["box_m"]
    SITE = LS.Site(job["site"], _b[:2], _b[2:])
    ZONES = SITE.zones
    PITCHES = SITE.reserves()
    for _q, _actor in PITCHES:   # the kit's reserved pitches: reserves here, their attendants kept room
        _on = bed_under(dict(id=_q["id"], position=list(_q["position"]), local=box_mesh(*_q["extent"][:2], 0.5)))
        if _on:   # the kit beds a pitch on a pavement too; the owner keeps pavements free: said, and not offered
            _q["on"] = _on
            continue
        kit.append(_q)
        stations.append(person(f"kit: attendant of {_q['role']}", _actor))

# ---- every thing placed, each after what it is placed by
todo = list(job["things"])
for _t in todo:   # one user written as a word is a list of one
    if isinstance(_t.get("users"), str):
        _t["users"] = [_t["users"]]
ids = {t["id"] for t in todo}


def needs(t):
    out = {t.get("on"), (t.get("at") or {}).get("of"), (t.get("from") or {}).get("of"), t.get("near"),
           t.get("facing"), t.get("before")}
    return {n for n in out if n in ids}


def new_slot(it):
    local = SHAPES[it["id"]].astype(float) if it["id"] in SHAPES else box_mesh(*it["extent"])
    P = local.reshape(-1, 3)
    s = dict(id=it["id"], role=it.get("role") or it["id"], position=[0.0, 0.0, 0.0, 0.0],
             extent=(P.max(0) - P.min(0)).tolist(), local=local, kind="object", advisory=False, sillLift=0,
             on=it.get("on"), fills=it.get("fills"), takes=it.get("takes"))
    if it.get("yaw") is not None:
        s["position"][3] = math.radians(float(it["yaw"]))
        it["yaw_set"] = True
        P = world(s).reshape(-1, 3)
        s["extent"] = (P.max(0) - P.min(0)).tolist()
    points(s)   # its points and its outline are measured once, here: every trial spot is a copy of this slot
    if SITE is not None:
        s["plan"] = LS.outline(s["local"])
    return s


def stands_already(name):
    """A piece that already stands in the room, by its ref id (whole, or its last part) or the name the layout's
    scene gave it, as something a thing can be placed by: its real triangles, its own top, its real sides. It is
    never moved, written or judged; None where no such piece stands."""
    names = job.get("pieces") or []
    k = next((i for i, n in enumerate(names) if name in (n, n.split(" (")[0], n.split(" (")[0].split(".")[-1])), None)
    if k is None:
        return None
    tri = T["render"][N_ROOM:][OBJ[N_ROOM:] == k + 1].astype(float)
    if not len(tri):
        return None
    P = tri.reshape(-1, 3)
    c = [float((P[:, 0].min() + P[:, 0].max()) / 2), float((P[:, 1].min() + P[:, 1].max()) / 2), float(P[:, 2].min())]
    return dict(id=name, role=name, position=c + [0.0], extent=(P.max(0) - P.min(0)).tolist(), local=tri - c,
                kind="object", advisory=False, sillLift=0, on=None, fills=None, takes=None, existing=True)


for _t in todo:   # what the layout places things by that stands in the room already
    for _n in (_t.get("on"), (_t.get("at") or {}).get("of"), (_t.get("from") or {}).get("of"), _t.get("near"),
               _t.get("facing"), _t.get("before")):
        if isinstance(_n, str) and _n not in ids and _n not in BY and (_a := stands_already(_n)) is not None:
            BY[_n] = _a
            WT[_n] = world(_a)
            SEEN[_n] = rays_of(WT[_n])
report = []
while todo:
    ready = [t for t in todo if needs(t) <= set(BY)]
    if not ready:
        raise SystemExit(f"layout: {[t['id'] for t in todo]} are placed by each other in a ring")
    it = ready[0]
    todo.remove(it)
    s = new_slot(it)
    GROUP_WHY.clear()
    t0 = time.time()
    gone = [n for n in needs(it) if n in BY and n not in WT]
    odd = [u for u in it.get("users") or [] if isinstance(u, str) and u not in ("front", "back", "side") and u not in DIRS]
    if odd:
        notes = [Said("input", "INVALID_INPUT", f"a user at '{odd[0]}': front, back, side, n, e, s, w, a wall face's "
                      "name or a point [x, y]")]
    elif gone:
        notes = [no("DATUM_NOT_PLACED", f"NO FREE place: {gone[0]}, which it is placed by, was not placed")]
    else:
        try:
            notes = place(it, s)
        except SystemExit as e:   # a row the layout wrote wrongly is said of that thing; the rest is placed
            notes = [Said("input", "INVALID_INPUT", str(e))]
        except Exception as e:   # one thing the tool fails on is said with its cause; the rest of the room is placed
            import traceback
            at = traceback.extract_tb(e.__traceback__)[-1]
            notes = [Said("error", "INTERNAL_ERROR", f"the tool failed on this thing ({type(e).__name__}: {e}, "
                          f"layout_kit.py:{at.lineno} {at.name}): tell the placing-tool agent this line and the "
                          "thing's layout row")]
    k = 0
    while not it.get("on") and not stopped(notes) and hits_room(s) and k < 8:
        k += 1   # rays are 3 cm apart: a thin edge between them is cleared a centimetre at a time, off its wall
        for w in (it.get("walls") or {}):
            s["position"][0] -= DIRS[w][0] * 0.01
            s["position"][1] -= DIRS[w][1] * 0.01
        if not it.get("walls"):
            break
    if not stopped(notes) and (kf := kept_free(it, s)):
        notes = notes + [no("KEPT_FREE", f"NO FREE place: {kf}; {KEPT}")]
    if it.get("optional") and not stopped(notes):
        # a maker's member that does not stand clean here as he set it is left out and said, never forced
        tri = world(s)
        sup = WT.get(it.get("on")) if it.get("on") else None
        if hits_room(s) or clashes(s, tri, first=True) or (sup is not None and cross(tri, sup)):
            notes = notes + [no("NOT_AS_ITS_MAKER_SET_IT", "NO FREE place here as its maker set it: left out")]
    print(f"{it['id']}: placed in {time.time() - t0:.1f} s", file=sys.stderr, flush=True)
    s["position"] = [round(float(v), 4) for v in s["position"]]
    res, reasons = result_of(notes, bool(it.get("optional")))
    report.append(dict(id=s["id"], role=s["role"], position=s["position"], extent=s["extent"],
                       notes=[str(n) for n in notes], optional=bool(it.get("optional")), result=res, reasons=reasons))
    if res != "PLACED":
        report[-1]["unplaced"] = True
        BY[s["id"]] = s   # still a datum for what is placed by it
        continue
    slots.append(s)
    BY[s["id"]] = s
    WT[s["id"]] = world(s)
    SEEN[s["id"]] = rays_of(WT[s["id"]])
    if s.get("slot"):
        FILLED.add(s["slot"])
    for role in roles_of(it)[1 if it.get("fills") else 0:]:   # a reserve taken to another place in the room
        if (q := slot_of(role)) is not None:
            FILLED.add(q.get("key", q["id"]))
    for n, name in enumerate(it.get("users") or []):
        q = person(f"{s['id']} user {n + 1}", user_spot(it, s, name))
        sup = [v for v in under(q["position"][0], q["position"][1], q["position"][2], 0.9, 0.9, 0) if v is not None]
        if sup:
            q["position"][2] = round(max(v for v in sup if v <= min(sup) + 0.03) + 0.03, 4)
        users.append(q)

# ---- the whole room judged at once, as the kit's agents judge theirs
for r in report:
    r["contacts"] = 0 if r.get("unplaced") else hits_room(BY[r["id"]])
    if r["contacts"]:
        r["result"] = "UNSATISFIED"
        r["reasons"].append(dict(code="CUTS_ROOM", kind="refused", text=f"through the room's fabric ({r['contacts']})"))
pairs, seen = [], set()
for s in slots:
    for oid, n in clashes(s):
        key = frozenset((s["id"], oid))
        if key not in seen:
            seen.add(key)
            pairs.append(dict(a=s["id"], b=oid, edges=n))
badly = {p["a"] for p in pairs} | {p["b"] for p in pairs}
for r in report:   # two things that meet are neither of them placed
    for p in pairs:
        if r["id"] in (p["a"], p["b"]):
            r["result"] = "UNSATISFIED"
            other = p["b"] if p["a"] == r["id"] else p["a"]
            r["reasons"].append(dict(code="MEETS", kind="refused", text=f"meets {other} ({p['edges']})"))
blocked_users = [dict(id=q["id"], contacts=n) for q in users if (n := box_hits(q, base=STAND))]
for q in users:   # a user's standing room is also kept clear of every thing's real shape
    for s in slots:
        if not q["id"].startswith(s["id"] + " user") and in_box(WT[s["id"]], q):
            blocked_users.append(dict(id=q["id"], by=s["id"]))
res = dict(shell=shell, shell_said=SHELL_SAID, things=report, pairs=pairs, users=[dict(id=q["id"], position=q["position"]) for q in users],
           blocked_users=blocked_users, arrival=room["arrival"])

# the kit's own walking validator (Recast) with every floor-standing thing's real triangles solid
solid = [WT[s["id"]] for s in slots if not s.get("on")]
res["datums"] = dict(walls={k: dict(a=f["a"], b=f["b"], length=f["length"], floor=f["level"], tall=f["tall"],
                                    looks=round(math.degrees(math.atan2(-f["into"][0], -f["into"][1])) % 360))
                            for k, f in FACES.items()},
                     arrival=[round(float(v), 2) for v in room["arrival"][:3]],
                     checks={k: [round(float(x), 2) for x in v[:3]] for k, v in (room.get("checks") or {}).items()},
                     reserves={q["role"]: dict(at=[round(float(x), 2) for x in q["position"][:3]],
                                               size=[round(float(x), 2) for x in q["extent"][:3]],
                                               **({"zone": q["zone"]} if q.get("zone") else {})) for q in kit},
                     views={k: [round(float(x), 2) for x in v[0][:3]] for k, v in (room.get("views") or {}).items()},
                     zones={k: dict(at=[round(float(x), 2) for x in v["at"]], kind=v["kind"], purpose=v["purpose"])
                            for k, v in ZONES.items()},
                     kept_free=sorted(LS.plain(b[0]) for b in SITE.kept) if SITE is not None else [],
                     pitches_not_for_use={q["role"]: f"the kit set it on a {q['on']}" for q, _ in PITCHES if q.get("on")})
mesh = np.ascontiguousarray(np.concatenate([T["render"]] + solid), dtype="f")
if city is not None:
    marks, lines = nav.programme(room, city)
    for q in kit:
        if q["kind"] == "actor" and not any(np.allclose(p, q["position"][:3], atol=1e-6) for p in marks.values()):
            marks[q["id"]] = list(q["position"][:3])
else:
    marks, lines = {"arrival": [float(v) for v in room["arrival"][:3]]}, {}
    marks.update({k: [float(x) for x in v[:3]] for k, v in room.get("checks", {}).items()})
# a reserve taken to another place in the room (a real bed on a wall for the kit's bedroll) has no station where the
# reserve was: its user stands at the thing's own side, declared with the thing
moved = {r for sl in slots for r in ([sl["takes"]] if isinstance(sl.get("takes"), str) else sl.get("takes") or [])}
for role in moved:
    for k in (role, role + "Access", "kit:" + role, "kit:" + role + "Access"):
        marks.pop(k, None)
        lines.pop(k, None)
res["reserves_taken"] = sorted(moved)
marks.update({q["id"]: [q["position"][0], q["position"][1], q["position"][2] - 0.03] for q in users})
marks.update({"way: " + str(p.get("name") or n): [float(x) for x in p["at"][:3]]
              for n, p in enumerate(job.get("keep_free") or [])})
try:
    _, driver = nav.recast(Path(job["work"]))
    scan = nav.validate(mesh, driver, 4, marks, lines, shell)
    res["walking"] = dict(status="every station reached" if not scan["issues"] else "review", issues=scan["issues"],
                          stations=len(marks),
                          detail={k: v for k, v in scan.items() if k not in ("routes", "issues", "swept")},
                          routes={k: dict(error=r.get("error"), connected=r.get("connected"), at=r.get("at"))
                                  for k, r in (scan.get("routes") or {}).items()},
                          marks={k: [round(float(x), 2) for x in v] for k, v in marks.items()})
    if scan["issues"] and not job.get("outdoors"):   # what cuts a way: the check run again without each floor thing
        cut, base = {}, set(scan["issues"])
        floor_things = [s for s in slots if not s.get("on")]
        for s in floor_things:
            rest = [WT[q["id"]] for q in floor_things if q is not s]
            m = np.ascontiguousarray(np.concatenate([T["render"]] + rest), dtype="f")
            freed = base - set(nav.validate(m, driver, 4, marks, lines, shell)["issues"])
            if freed:
                cut[s["id"]] = sorted(freed)
        res["walking"]["cut_by"] = cut
except Exception as e:   # said, never passed over
    res["walking"] = dict(status="not run", why=f"{type(e).__name__}: {e}"[:400])
Path(job["out"]).write_text(json.dumps(res, indent=1))

if job.get("plan"):   # the measured plan: what is solid at knee and at chest height on each floor, every real shape
    from PIL import Image, ImageDraw

    az = float(room["arrival"][2])
    PT, PL = T["render"], LABEL
    PL_DRAWN = False
    if job.get("outdoors"):   # an outdoor space is its box: only what stands in it near a person's height is drawn
        _b = job["box_m"]
        _zs = [az] + [float(s["position"][2]) for s in slots] + [float(q["position"][2]) for q in kit]
        lo_, hi_ = B["render"]
        _m = (hi_[:, 0] >= _b[0] - 1) & (lo_[:, 0] <= _b[2] + 1) & (hi_[:, 1] >= _b[1] - 1) & (lo_[:, 1] <= _b[3] + 1) \
            & (hi_[:, 2] >= min(_zs) - 1.0) & (lo_[:, 2] <= max(_zs) + 2.2)
        PT, PL = PT[_m], (PL[_m[:len(PL)]] if PL is not None else None)
    # the room is what joins the way in: a stray piece far off (a view prop outside a window) is not drawn. Each
    # floor counts with what stands on it to a person's height, not a far plane: a wide hall's open floor joins its walls
    occ, span = by_cell(clouds(PT), LEVELS or [az])
    start = tuple(np.floor(np.asarray(room["arrival"][:2], float)).astype(int))
    seen, stack = set(), [min(occ, key=lambda c: (c[0] - start[0]) ** 2 + (c[1] - start[1]) ** 2)]
    while stack:
        c = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        stack += [(c[0] + i, c[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (c[0] + i, c[1] + j) in occ]
    xs, ys = [c[0] for c in seen], [c[1] for c in seen]
    if job.get("outdoors"):
        xs, ys = [math.floor(_b[0]), math.ceil(_b[2]) - 1], [math.floor(_b[1]), math.ceil(_b[3]) - 1]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1   # the metre squares drawn
    held = [v for c, v in span.items() if x0 <= c[0] <= x1 and y0 <= c[1] <= y1]
    lo, hi = np.min([v[0] for v in held], 0), np.max([v[1] for v in held], 0)
    levels = sorted({round(float(q["position"][2]) * 2) / 2
                     for q in kit + [s for s in slots if not s.get("on") and not s.get("hung")]}
                    | {round((float(q["position"][2]) - 0.03) * 2) / 2 for q in stations
                       if "route" not in q["id"]})
    floors = []
    for f in levels:   # a floor is a level a storey above the last
        if not floors or f - floors[-1] > 1.5:
            floors.append(f)
    S, pad = 110, 0.4
    W, H = int((hi[0] - lo[0] + 2 * pad) * S), int((hi[1] - lo[1] + 2 * pad) * S)

    def xy(x, y):
        return (x - lo[0] + pad) * S, H - (y - lo[1] + pad) * S

    def stamp(arr, Q, col):
        X = ((Q[:, 0] - lo[0] + pad) * S).astype(int)
        Y = (H - (Q[:, 1] - lo[1] + pad) * S).astype(int)
        ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
        arr[Y[ok], X[ok]] = col
    bad = {r["id"] for r in report if r["contacts"]} | badly
    sheet = Image.new("RGB", (W, H * len(floors)), "white")
    BANDS = ((-0.15, 0.2, (238, 228, 205)), (0.25, 0.9, (175, 175, 175)), (0.9, 1.9, (70, 70, 70)))
    drawn = np.zeros((len(floors), len(BANDS), H, W), bool)   # what the room fills at each height of each floor
    for P in clouds(PT):
        P = P[(P[:, 0] >= x0) & (P[:, 0] < x1 + 1) & (P[:, 1] >= y0) & (P[:, 1] < y1 + 1)]
        for fi, fz in enumerate(floors):
            for bi, (a0, b0, _) in enumerate(BANDS):
                stamp(drawn[fi, bi], P[(P[:, 2] > fz + a0) & (P[:, 2] < fz + b0)], True)
    for fi, fz in enumerate(floors):
        arr = np.full((H, W, 3), 255, np.uint8)
        for bi, (a0, _, col) in enumerate(BANDS):
            if a0 > 0 and PL is not None and PL.any():   # over the floor, under the walls: what no floor thing may
                no_bed = np.zeros((H, W), bool)           # bed on (a street with its pavement, a stoop, a stair)
                for Q in clouds(PT[:len(PL)][PL > 0], 0.04):
                    stamp(no_bed, Q[(Q[:, 2] > fz - 0.6) & (Q[:, 2] < fz + 0.6)], True)
                for _ in range(3):   # the points stand 4 cm apart: joined to a wash
                    no_bed = no_bed | np.roll(no_bed, 1, 0) | np.roll(no_bed, -1, 0) | np.roll(no_bed, 1, 1) \
                        | np.roll(no_bed, -1, 1)
                arr[no_bed] = (arr[no_bed] * 0.45 + np.array((240, 150, 150)) * 0.55).astype(np.uint8)
                PL, PL_DRAWN = None, True
            arr[drawn[fi, bi]] = col
        here = [s for s in slots if fz - 0.4 <= s["position"][2] < fz + 2.6]
        for s in sorted(here, key=lambda s: s["position"][2]):   # each thing as its real shape seen from above
            col = (225, 60, 60) if s["id"] in bad else ((70, 95, 200) if not s.get("on") else (20, 150, 150))
            stamp(arr, cloud(WT[s["id"]], 0.012), col)
        im = Image.fromarray(arr)
        d = ImageDraw.Draw(im)
        for gx in range(math.floor(lo[0]), math.ceil(hi[0]) + 1):
            d.line([xy(gx, lo[1] - pad), xy(gx, hi[1] + pad)], fill=(205, 222, 255))
            d.text(xy(gx + 0.03, hi[1] + pad - 0.02), str(gx), fill=(0, 0, 200))
        for gy in range(math.floor(lo[1]), math.ceil(hi[1]) + 1):
            d.line([xy(lo[0] - pad, gy), xy(hi[0] + pad, gy)], fill=(205, 222, 255))
            d.text(xy(lo[0] - pad + 0.03, gy + 0.2), str(gy), fill=(0, 0, 200))

        def box(q, col, label, fz=fz, d=d):
            x, y, z, a = q["position"]
            if not fz - 0.4 <= z < fz + 2.6:
                return
            w, dd, _ = q["extent"]
            c, s_ = math.cos(a), math.sin(a)
            cs = [xy(x + c * i * w / 2 - s_ * j * dd / 2, y + s_ * i * w / 2 + c * j * dd / 2)
                  for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            d.polygon(cs, outline=col)
            d.text((min(p[0] for p in cs) + 2, min(p[1] for p in cs) + 2), label, fill=col)
        for k, f in FACES.items():   # the surveyed wall faces, each by its name, drawn a hand's width into the room
            if abs(f["level"] - fz) < 0.75:
                pa = xy(f["a"][0] - f["into"][0] * 0.07, f["a"][1] - f["into"][1] * 0.07)
                pb = xy(f["b"][0] - f["into"][0] * 0.07, f["b"][1] - f["into"][1] * 0.07)
                d.line([pa, pb], fill=(200, 60, 0), width=2)
                d.text(xy(f["mid"][0] - f["into"][0] * 0.22, f["mid"][1] - f["into"][1] * 0.22), k, fill=(200, 60, 0))
        if SITE is not None:   # what the kit's ground dressing keeps clear, each with its clearance
            for _, shape, margin in SITE.kept:
                for ring in LS.sh.get_parts(LS.sh.get_rings(shape.buffer(margin))):
                    d.line([xy(*c) for c in ring.coords], fill=(235, 90, 90))
            for k, v in ZONES.items():
                d.text(xy(v["at"][0] + 0.1, v["at"][1] + 0.3), f"zone:{k}", fill=(150, 0, 0))
        for q in kit:
            box(q, (0, 140, 0), q["role"])
        if SITE is not None and not SITE.open.is_empty:   # where a thing may stand: the open ground left clear
            veil = Image.new("L", im.size, 0)
            dv = ImageDraw.Draw(veil)
            for part in LS.sh.get_parts(SITE.open):
                if part.geom_type == "Polygon":
                    dv.polygon([xy(*c) for c in part.exterior.coords], fill=70)
                    for hole in part.interiors:
                        dv.polygon([xy(*c) for c in hole.coords], fill=0)
            vm = np.asarray(veil).copy()
            if PL_DRAWN:
                vm[no_bed] = 0
            im.paste((60, 190, 90), mask=Image.fromarray(vm))
            d = ImageDraw.Draw(im)
        for q in users:
            box(q, (230, 140, 0), "")
        for q in stations:
            x, y, z, _ = q["position"]
            if fz - 0.4 <= z < fz + 2.6:
                a0, b0 = xy(x, y)
                d.ellipse([a0 - 4, b0 - 4, a0 + 4, b0 + 4], outline=(160, 0, 160))
        for s in here:
            if s.get("on"):
                continue
            x, y, z, a = s["position"]
            d.text((xy(x, y)[0] - 20, xy(x, y)[1] - 5), s["role"], fill=(0, 0, 0))
        d.text((6, 6), f"{shell}, floor at {fz} m. Cream: floor. Light grey: solid 0.25 to 0.9 m up. Dark: 0.9 to "
               "1.9 m. Blue: each thing's real shape from above (teal: on another; red: to mend). Green: the kit's "
               "reserves. Orange: a user's standing room. Purple: kept free. Pink: no bed for a thing (a street with its "
               "pavement, a stoop, a stair). Red lines: what the kit keeps clear. Green wash: the open ground of the kit's "
               "spaces left clear, where a thing may stand. North up, a square a metre.",
               fill=(0, 0, 0))
        sheet.paste(im, (0, fi * H))
    sheet.save(job["plan"])
