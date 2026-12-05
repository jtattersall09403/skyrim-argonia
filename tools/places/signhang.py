"""`python -m tools.places signhang rehang <place> [--only <ids>] [--dry]`: every banner of a place hung again plumb
and clear of its post through its swing (rehang_place).

`python -m tools.places signhang <place> <sign key> [--kind disc|banner|flat|walldisc] [--rod] --on <ref id>
--at x,y,z --facing deg --why "<why>" [--tag T] [--space S] [--scale s] [--out ops.json]`: a sign or banner hung as
place-dressing hangs it, by the real triangles of what it hangs from, as the studio's own ref.add ops for
`look <place> op <ops.json>`.

disc: the woven trade disc on a beam. banner: a trade banner as a blade sign, on a rod tied under the same beam.
flat: a banner (a faction's, a hanging, a trade banner) flat on a wall, its back on the wall's face, its top at z;
with --rod, on a rod let into the wall or a post's front, its top on the rod's middle at z, two ties over the rod.
walldisc: the woven disc laid flat on a wall or post, painted face out, picture upright, its centre at z.

The hanging (newworld/sources/art/trade-marks.json, build.disc.hang): King of the Murkmire's short beam at 0.6 let into
the post or wall it hangs from, its top at z; two painted discs back to back under its outer end, 12 cm below it on two
ties of the game's hanging rope; Mud Mother Grove's bone chime under its inner end. The beam's seat is measured on the
real triangles of the ref named by --on (never its box): rays along the beam's line through each corner of the beam's
end face onto the post's mesh; the end goes SET_IN past the innermost hit, so no part of it stands clear of the post.

--at is a point on the post's surface where the beam goes in (x, y) and the beam's top height (z); --facing is the
compass heading the beam points out along (0 north, 90 east), the game's own Z angle. Coordinates are game units.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

from tools.places import xform

UNITS_PER_M = 70.0
HUNG = "clutter"   # what hangs (a disc, a cloth, its ties, a chime) is filed as the source's own hangings are (bunting,
                   # banners): never a solid a thing stands in; the beam and the rod that carry it stay statics
BEAM = "King of the Murkmire.esp:05557C"          # CypressStockadeWoodbeam04: argonia/stockades/stockadewoodbeamshort01.nif
ROPE = "Skyrim.esm:05AD42"                        # MineScaffoldFreeRope01: hangs from its origin, 62 units down
CHIME = "ArgonianLakeHouse.esl:00002D"            # 00GV_ArgonianBoneChimes01
BEAM_SCALE, DISC_SCALE, ROPE_SCALE, CHIME_SCALE = 0.6, 1.69, 0.9, 0.15
SET_IN = 0.03 * UNITS_PER_M                       # the beam's end let into the post beyond its innermost surface point
TIE = 0.12 * UNITS_PER_M                          # the ties' drop from the beam to the disc's top
TIE_APART = 0.22 * UNITS_PER_M                    # each tie this far along the beam from the disc's centre
EDGE_IN = 0.02 * UNITS_PER_M                      # the disc's outer edge this far inside the beam's outer end
CHIME_OUT = 0.05 * UNITS_PER_M                    # the chime's inner end this far out from the post
ROD_MARGIN = 0.16 * UNITS_PER_M                   # a trade banner's rod a hand longer than the banner is wide
TIE_IN = 0.05 * UNITS_PER_M                       # a trade banner's ties this far in from its edges


def frame(facing_deg: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """out (along the beam), side (across it, to the right looking out), up."""
    h = math.radians(facing_deg)
    return np.array([math.sin(h), math.cos(h), 0.0]), np.array([math.cos(h), -math.sin(h), 0.0]), np.array([0.0, 0.0, 1.0])


def seat_depth(tris_world: np.ndarray, at: np.ndarray, out: np.ndarray, end_pts: np.ndarray) -> float:
    """How far out from `at` (along out) the beam's inner end goes: the innermost surface hit of rays cast inward along
    -out through each end-face point (given relative to `at`), less SET_IN. Raises when a ray misses the post."""
    hits = []
    for p in end_pts:
        o = at + p + out * 200.0
        t = _ray_mesh(o, -out, tris_world)
        if t is None:
            raise ValueError(f"the beam's end point {np.round(p, 1).tolist()} misses the post: move --at onto its surface")
        hits.append(200.0 - t)                      # the surface's distance out from `at` along this ray
    return min(hits) - SET_IN


def _ray_mesh(o: np.ndarray, d: np.ndarray, T: np.ndarray) -> float | None:
    """Nearest hit distance of a ray on triangles T (n, 3, 3), both faces (Moller-Trumbore)."""
    v0, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    p = np.cross(np.broadcast_to(d, e2.shape), e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    s = o - v0
    u = np.einsum("ij,ij->i", s, p) * inv
    q = np.cross(s, e1)
    v = (q @ d) * inv
    t = np.einsum("ij,ij->i", e2, q) * inv
    m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
    return float(t[m].min()) if m.any() else None


def _row(rid: str, base: str, kind: str, pos, R: np.ndarray, scale: float, why: str) -> dict:
    m = [[R[i][0] * scale, R[i][1] * scale, R[i][2] * scale, float(pos[i])] for i in range(3)] + [[0, 0, 0, 1]]
    p, rot, _ = xform.decompose(m)
    return {"id": rid, "base": base, "kind": kind, "pos": [round(v, 2) for v in p],
            "rot": [round(a % (2 * math.pi), 5) for a in rot], "scale": scale, "layer": "place", "flags": [],
            "seat": {"mode": "free", "dz": 0.0}, "why": why, "tier": "AGENT_INVENTED"}


def _beam(place: str, tag: str, at, facing: float, depth: float, bounds: dict, why: str):
    """The beam let into the post: its row, its length, its underside's height, its inner end and its turn."""
    out, _, _ = frame(facing)
    at = np.asarray(at, float)
    blo, bhi = (np.asarray(v, float) for v in bounds[BEAM])        # long along model Y
    blen = (bhi[1] - blo[1]) * BEAM_SCALE
    bbot = at[2] - (bhi[2] - blo[2]) * BEAM_SCALE
    inner = at + out * depth
    Rb = np.array(xform.rotation([0.0, 0.0, math.radians(facing)]))
    centre = inner + out * blen / 2
    centre[2] = (at[2] + bbot) / 2
    row = _row(f"{place}.SIGN{tag}BEAM", BEAM, "static", centre - BEAM_SCALE * Rb @ ((blo + bhi) / 2), Rb, BEAM_SCALE, why)
    return row, blen, bbot, inner, Rb


def hanging(place: str, tag: str, sign: str, at, facing: float, depth: float, bounds: dict, why: str) -> list[dict]:
    """The six rows of one hung disc. `depth`: the beam's inner end's distance out from `at` (seat_depth). `bounds`:
    model-space bounds by base key (beam, disc sign, rope, chime)."""
    out, side, up = frame(facing)
    beam, blen, bbot, inner, Rb = _beam(place, tag, at, facing, depth, bounds, why)
    rows = [beam]
    # the discs: model plate in XY, thin along Z, its back at the low Z; model X -> out, Y -> up, Z -> side (and the
    # back-to-back twin Z -> -side, X -> -out), so each painted face looks across the street
    dlo, dhi = (np.asarray(v, float) for v in bounds[sign])
    rad = max(dhi[0] - dlo[0], dhi[1] - dlo[1]) * DISC_SCALE / 2
    centre = inner + out * (blen - EDGE_IN - rad)
    centre[2] = bbot - TIE - rad
    for k, (zx, zz) in enumerate(((out, side), (-out, -side))):
        R = np.column_stack([zx, up, zz])
        local = np.array([(dlo[0] + dhi[0]) / 2, (dlo[1] + dhi[1]) / 2, dlo[2]])
        rows.append(_row(f"{place}.SIGN{tag}DISC{'AB'[k]}", sign, HUNG, centre - DISC_SCALE * R @ local, R, DISC_SCALE, why))
    for k, a in enumerate((-TIE_APART, TIE_APART)):
        top = centre + out * a
        top[2] = bbot + 1.0                            # the tie's knot a unit up inside the beam
        rows.append(_row(f"{place}.SIGN{tag}TIE{'AB'[k]}", ROPE, HUNG, top, Rb, ROPE_SCALE, why))
    clo, chi = (np.asarray(v, float) for v in bounds[CHIME])        # long along model X
    Rc = np.column_stack([out, -side, up])                          # model X -> out (a proper turn: Y = up x out = -side)
    cmid = inner + out * (CHIME_OUT + (chi[0] - clo[0]) * CHIME_SCALE / 2)
    cmid[2] = bbot - chi[2] * CHIME_SCALE
    cpos = cmid - CHIME_SCALE * Rc @ np.array([(clo[0] + chi[0]) / 2, (clo[1] + chi[1]) / 2, 0.0])
    rows.append(_row(f"{place}.SIGN{tag}CHIME", CHIME, HUNG, cpos, Rc, CHIME_SCALE, why))
    return rows


def trade_banner(place: str, tag: str, banner: str, tris: np.ndarray, lean: float, at, facing: float, depth: float,
                 bounds: dict, why: str, scale: float = 0.55) -> list[dict]:
    """The five rows of a trade banner hung as a blade sign: the beam let into the post; a rod (the beam's own log at
    the scale that makes it the banner's width and a hand more) under its outer end on two short ties; the banner
    (Incaendo's model, turned upright as in `flat`) hanging from the rod, its face across the beam. `tris`: the
    banner model's triangles."""
    out, side, up = frame(facing)
    beam, blen, bbot, inner, Rb = _beam(place, tag, at, facing, depth, bounds, why)
    Ry = _upright(tris, lean)
    P = tris.reshape(-1, 3) @ Ry.T * scale
    W = np.column_stack([side, out, up])                     # model X (through the cloth) -> side, Y (its width) -> out
    lo, hi = P.min(0), P.max(0)
    width = hi[1] - lo[1]
    blo, bhi = (np.asarray(v, float) for v in bounds[BEAM])
    rod_scale = round((width + ROD_MARGIN) / (bhi[1] - blo[1]), 3)
    rod_d = (bhi[2] - blo[2]) * rod_scale
    mid = inner + out * (blen - EDGE_IN - (width + ROD_MARGIN) / 2)
    rod_c = mid.copy()
    rod_c[2] = bbot - TIE - rod_d / 2
    rod = _row(f"{place}.SIGN{tag}ROD", BEAM, "static", rod_c - rod_scale * Rb @ ((blo + bhi) / 2), Rb, rod_scale, why)
    c = W @ np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2]])
    pos = np.array([mid[0], mid[1], rod_c[2]]) - c        # the banner's top edge wrapped on the rod's middle
    rows = [beam, rod, _row(f"{place}.SIGN{tag}BANNER", banner, HUNG, pos, W @ Ry, scale, why)]
    rlo, rhi = (np.asarray(v, float) for v in bounds[ROPE])
    tie_scale = round((TIE + rod_d / 2 + 2.0) / (rhi[2] - rlo[2]), 3)   # from inside the beam to the rod's middle
    for k, a in enumerate((-1, 1)):
        p = mid + out * a * (width / 2 - TIE_IN)
        p[2] = bbot + 1.0
        rows.append(_row(f"{place}.SIGN{tag}TIE{'AB'[k]}", ROPE, HUNG, p, Rb, tie_scale, why))
    return rows


def end_face(bounds: dict, facing: float) -> np.ndarray:
    """The beam's end face corners and middle, relative to its top-centre at the post, in world axes."""
    out, side, up = frame(facing)
    blo, bhi = (np.asarray(v, float) for v in bounds[BEAM])
    w, h = (bhi[0] - blo[0]) * BEAM_SCALE / 2, (bhi[2] - blo[2]) * BEAM_SCALE
    return np.array([side * sx * w * 0.8 - up * h * f for sx in (-1, 0, 1) for f in (0.1, 0.5, 0.9)])


def flat(place: str, tag: str, banner: str, tris: np.ndarray, lean: float, at, facing: float, wall_tris: np.ndarray,
         why: str, scale: float = 1.0, clear: float = -math.inf, need: float = 0.8) -> dict:
    """A banner hung flat on a wall, its back on the wall's real face: Incaendo's banner model (every faction banner on
    it) hangs from its origin with its cloth along model Y and down -Z, its face toward -X, leaning `lean` degrees at
    rest; turned upright, model -X -> out, Y -> side, Z -> up, its top at at.z. The wall's depth is read by rays
    inward over the banner's whole back (its upright triangles' outermost points), the banner set GAP off the face.
    `need`: the share of the back that must meet the wall; a cloth carried by a rod (`flat_on_rod`) needs none, as on a
    pole narrower than the cloth it is the rod that holds it, and only what stands behind it is cleared."""
    out, side, up = frame(facing)
    Ry = _upright(tris, lean)
    P = tris.reshape(-1, 3) @ Ry.T * scale
    back = P[:, 0].max()                                     # its back, toward the wall, after the turn upright
    top = P[:, 2].max()
    at = np.asarray(at, float)
    W = np.column_stack([-out, side, up])                    # model axes to world
    pts = [P[i] for i in np.linspace(0, len(P) - 1, 40).astype(int)]
    deps = []
    for p in pts:
        w = W @ np.array([0.0, p[1], p[2] - top])           # each point's spot on the wall plane, relative to at
        t = _ray_mesh(at + w + out * 200.0, -out, wall_tris)
        if t is not None:
            deps.append(200.0 - t)
    if len(deps) < len(pts) * need:
        raise ValueError(f"only {len(deps)} of {len(pts)} points of the banner's back meet the wall: move --at")
    d = max(max(deps, default=-math.inf) + GAP, clear)                           # clear of the wall's outermost point behind it (and of a rod)
    R = W @ Ry
    origin = at + out * (d + back)                           # model origin so that back -> d out, top -> at.z
    origin[2] = at[2] - top
    return {"row": _row(f"{place}.SIGN{tag}BANNER", banner, HUNG, origin, R, scale, why),
            "wall_spread": round(max(deps) - min(deps), 1) if deps else 0.0}


GAP = 0.5
# a banner model's lean at rest is measured from the cloth as the game shows it (cloth_tris, lean_of): the cloth's
# best-fit plane against plumb. A skinned banner (Incaendo_Banner32 and the hide banner 00GV_Banner01 are both Skyrim's
# GenericBannerRed01: bones, a skin and its DBBannerAnim01) is posed by its bones and hangs plumb at no tilt, as Bethesda
# places it (rot x and y 0 on every GenericBannerRed01 ref); its stored bind pose leans 27 degrees and is not what the
# game draws. A record tilt "taking out" the bind pose's lean leans the cloth 27 degrees in the game, through its post.
LEAN_DEFAULT = 27.0
SWING_DEG = 39.0      # a swaying (MSTT) cloth's swing either way about its top edge; a skinned banner's own animation
                      # flutters it in place, flat against the wall Bethesda hangs it on, and takes no swing
SWING_CLEAR = 2.0     # the cloth's swept volume kept this clear of its post or wall (beyond SAMPLE)
SAMPLE = 3.0          # cloth and post surfaces sampled this far apart: nearer than this, the cloth crosses
BANNER_WORDS = ("banner",)
WALL_REACH = 64.0     # a banner's post or wall: the nearest solid whose mesh comes this near its cloth's top
WALL_KINDS = {"building", "static", "furniture", "container", "door", "activator", "rock", "tree"}
MAX_PUSH = 160.0


_SKINNED: dict[str, bool] = {}


def _nif_bytes(model: str) -> bytes | None:
    from tools.places import assets
    try:
        return assets.resolver().read(assets.norm(model, "meshes"))
    except Exception:  # noqa: BLE001  an unreadable model is read as unskinned
        return None


def skinned(base: dict) -> bool:
    """The model's cloth is skinned to bones (NiSkinInstance or BSSkin::Instance in its nif): the game poses it by
    its bones, not as its stored vertices stand."""
    m = str(base.get("model") or "").lower()
    if not m:
        return False
    if m not in _SKINNED:
        raw = _nif_bytes(m) or b""
        _SKINNED[m] = b"NiSkinInstance" in raw or b"BSSkin::Instance" in raw
    return _SKINNED[m]


def _measured_lean(T: np.ndarray) -> float:
    P = T.reshape(-1, 3)
    n = np.linalg.svd(P - P.mean(0))[2][2]
    return round(math.degrees(math.asin(min(1.0, abs(float(n[2]))))), 1)


def cloth_tris(base: dict) -> np.ndarray | None:
    """The banner's triangles in its own frame as the game draws it at no tilt: a skinned cloth's bind pose turned
    plumb about its top edge (its bones hang it plumb), any other model as its mesh stands. None when unread."""
    from tools.places.look.outline import model_tris
    T = model_tris(base.get("model"))
    if T is None or not len(T) or not skinned(base):
        return T
    return (T.reshape(-1, 3) @ _upright(T, _measured_lean(T)).T).reshape(T.shape)


def lean_of(base: dict) -> float:
    """The lean a banner model carries at rest as the game draws it at no tilt, measured: the angle between its
    cloth's best-fit plane (cloth_tris) and plumb, in degrees (a skinned banner: none); LEAN_DEFAULT when the mesh
    cannot be read."""
    T = cloth_tris(base)
    if T is None or not len(T):
        return LEAN_DEFAULT
    return _measured_lean(T)


def is_banner(base: dict) -> bool:
    return any(w in f"{base.get('edid') or ''} {base.get('model') or ''}".lower() for w in BANNER_WORDS)


def sways(base: dict) -> bool:
    return str(base.get("type") or "").upper() == "MSTT" and not skinned(base)


def _world(row: dict, T: np.ndarray, R: np.ndarray | None = None, pos=None) -> np.ndarray:
    if R is None:
        m = np.asarray(xform.matrix(row["pos"], row.get("rot") or [0, 0, 0], row.get("scale", 1.0)), float)
        return T.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    return T.reshape(-1, 3) @ (R * row.get("scale", 1.0)).T + np.asarray(pos, float)


def cloth_poses(row: dict, base: dict, T: np.ndarray, R: np.ndarray | None = None, pos=None) -> list[np.ndarray]:
    """The cloth's points (over its whole faces, SAMPLE apart) at rest and, for a swaying banner, swung SWING_DEG
    either way about its top edge."""
    P = _cloud(_world(row, T, R, pos).reshape(-1, 3, 3), SAMPLE)
    out = [P]
    if sways(base):
        Rm = np.asarray(xform.rotation(row.get("rot") or [0, 0, 0]), float) if R is None else R
        axis = Rm[:, 1] / np.linalg.norm(Rm[:, 1])           # along the cloth's width (model Y)
        top = P[P[:, 2] >= P[:, 2].max() - 1.0].mean(axis=0)
        for sgn in (1, -1):
            a = math.radians(SWING_DEG) * sgn
            K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
            Rs = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
            out.append((P - top) @ Rs.T + top)
    return out


def _cloud(W: np.ndarray, step: float = 3.0) -> np.ndarray:
    """Points over the triangles' faces about `step` apart (their corners, edges and insides)."""
    pts = [W.reshape(-1, 3)]
    for t in W:
        n = int(min(120, max(1, max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0])) // step)))
        if n > 1:
            u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1))
            k = (u + v) <= 1
            pts.append(t[0] + np.outer(u[k], t[1] - t[0]) + np.outer(v[k], t[2] - t[0]))
    return np.concatenate(pts)


def _clearance(poses: list[np.ndarray], post: np.ndarray) -> float:
    """The least distance from the cloth's points to the post's surface (both sampled SAMPLE apart: a sheet that
    crosses the surface comes within SAMPLE of it). Only the post's triangles near the cloth are sampled."""
    from scipy.spatial import cKDTree
    allp = np.concatenate(poses)
    lo, hi = allp.min(0) - 70.0, allp.max(0) + 70.0
    V = post.reshape(-1, 3, 3)
    near = V[((V.max(axis=1) >= lo) & (V.min(axis=1) <= hi)).all(axis=1)]
    if not len(near):
        return math.inf
    tree = cKDTree(_cloud(near, SAMPLE))
    return float(min(tree.query(p)[0].min() for p in poses))


def post_of(row: dict, refs: list[dict], bases: dict, T: np.ndarray):
    """The solid a banner hangs by: the nearest piece (not another hanging) whose mesh comes within WALL_REACH of the
    cloth's top, never the banner's own rod, beam or ties (rows of its SIGN<tag> set). -> (row, its world triangles)
    or None."""
    from tools.places.look.outline import model_tris
    P = _world(row, T)
    top = P[P[:, 2] >= P[:, 2].max() - 1.0].mean(axis=0)
    own = row["id"][:-len("BANNER")] if row["id"].endswith("BANNER") else None   # its own rod, beam and ties
    best = None
    for r in refs:
        if r is row or r.get("removed") or not r.get("pos") or r.get("kind") not in WALL_KINDS:
            continue
        if own and r["id"].startswith(own):
            continue
        b = bases.get(r.get("base")) or {}
        if is_banner(b) or math.dist(r["pos"][:2], top[:2]) > 1500:
            continue
        M = model_tris(b.get("model"))
        if M is None or not len(M):
            continue
        W = _world(r, M).reshape(-1, 3, 3)
        lo, hi = W.reshape(-1, 3).min(0) - WALL_REACH, W.reshape(-1, 3).max(0) + WALL_REACH
        if not ((lo <= top) & (top <= hi)).all():
            continue
        d = _clearance([top[None, :]], W)
        if d <= WALL_REACH and (best is None or d < best[0]):
            best = (d, r, W)
    return None if best is None else (best[1], best[2])


TILT_OK = 0.02   # radians: a skinned banner's row tilts no more than this (about one degree)


def faults(refs: list[dict], bases: dict) -> list[str]:
    """A banner whose cloth, at rest or at its swing, crosses the post or wall it hangs by, and a skinned banner
    whose row carries a tilt."""
    out = []
    for r in refs:
        b = bases.get(r.get("base")) or {}
        if r.get("removed") or not r.get("pos") or not is_banner(b):
            continue
        rx, ry = (list(r.get("rot") or [0, 0, 0]) + [0, 0])[:2]
        if skinned(b) and max(abs(rx), abs(ry)) > TILT_OK:
            # the game poses a skinned cloth by its bones at no tilt: a record tilt leans it through its post
            out.append(f"banner {r['id']}: a skinned cloth tilted {math.degrees(max(abs(rx), abs(ry))):.0f} degrees "
                       f"leans so in the game; hang it plumb (`python -m tools.places signhang rehang <place> --only {r['id']}`)")
            continue
        T = cloth_tris(b)
        if T is None or not len(T):
            continue
        got = post_of(r, refs, bases, T)
        if got is None:
            continue
        d = _clearance(cloth_poses(r, b, T), got[1])
        if d < SAMPLE:
            out.append(f"banner {r['id']}: its cloth {'at its swing ' if sways(b) else ''}crosses {got[0]['id']}, the "
                       f"post or wall it hangs by")
    return out


def plumb(row: dict, base: dict, T: np.ndarray) -> np.ndarray:
    """The banner's turn hung plumb: its present heading (the way its face looks) kept, its model's lean taken out."""
    R = np.asarray(xform.rotation(row.get("rot") or [0, 0, 0]), float)
    face = R[:, 0].copy()
    face[2] = 0.0
    if np.linalg.norm(face) < 1e-6:
        face = np.array([1.0, 0.0, 0.0])
    face /= np.linalg.norm(face)
    h = math.atan2(face[1], face[0])
    Rz = np.array([[math.cos(h), -math.sin(h), 0], [math.sin(h), math.cos(h), 0], [0, 0, 1]])
    return Rz @ _upright(T, lean_of(base))


def rehang(row: dict, base: dict, T: np.ndarray, refs: list[dict], bases: dict) -> dict | None:
    """The row hung plumb from the same top point, then out from its post along its face until its cloth's whole
    sweep (at rest and at its swing) stands SWING_CLEAR off the post. -> the new {pos, rot}, or None when it has no
    post within reach."""
    got = post_of(row, refs, bases, T)
    P0 = _world(row, T)
    top0 = P0[P0[:, 2] >= P0[:, 2].max() - 1.0].mean(axis=0)
    R = plumb(row, base, T)
    s = row.get("scale", 1.0)
    L = T.reshape(-1, 3) @ (R * s).T
    topL = L[L[:, 2] >= L[:, 2].max() - 1.0].mean(axis=0)
    pos = top0 - topL
    if got is not None:
        post = got[1]
        c = post.reshape(-1, 3).mean(axis=0)
        n = R[:, 0].copy()
        n[2] = 0.0
        n /= max(np.linalg.norm(n), 1e-9)
        if np.dot(top0[:2] - c[:2], n[:2]) < 0:
            n = -n                                               # out, away from the post
        step = 0.0
        while step <= MAX_PUSH:
            p = pos + n * step
            if _clearance(cloth_poses(row, base, T, R, p), post) >= SAMPLE + SWING_CLEAR:
                pos = p
                break
            step += 2.0
        else:
            return None
    m = [[R[i][0] * s, R[i][1] * s, R[i][2] * s, float(pos[i])] for i in range(3)] + [[0, 0, 0, 1]]
    p, rot, _ = xform.decompose(m)
    return {"pos": [round(v, 2) for v in p], "rot": [round(a % (2 * math.pi), 5) for a in rot]}


def rehang_place(place: str, only: set[str] | None = None, places=None, bundles=None, dry: bool = False,
                 log=print) -> dict:
    """`signhang rehang <place> [--only <id>,...] [--dry]`: each banner of the place (or those named) hung plumb (its
    model's own lean taken out, measured: lean_of) from the same top point and clear of its post through its whole swing (rehang),
    written as one agent draft-edit save of ref.move strokes (look/verbs.py write_agent_save, the path `look commit`
    takes), so the new hang is the hand's and no stage moves it back; a banner the owner's saves touched is left out
    and reported by the save."""
    from tools.places.draft import io
    from tools.places.draft.stages import Standing
    st = Standing(place, places or io.PLACES, bundles or io.BUNDLES)
    strokes, seen = [], 0
    for r in st.ext:
        b = st.bases.get(r.get("base")) or {}
        if r.get("removed") or not r.get("pos") or not is_banner(b):
            continue
        if only and not any(r["id"] == o or r["id"].endswith(o) for o in only):
            continue
        T = cloth_tris(b)
        if T is None or not len(T):
            continue
        seen += 1
        got = rehang(r, b, T, st.ext, st.bases)
        if got is None:
            log(f"signhang rehang {place}: {r['id']}: no clear hang within {MAX_PUSH:.0f} of its post; left")
            continue
        before = {"pos": r["pos"], "rot": r.get("rot") or [0.0, 0.0, 0.0], "seat": r.get("seat")}
        after = {"pos": got["pos"], "rot": got["rot"], "seat": {"mode": "free", "dz": 0.0}}
        turn = [abs((a - b + math.pi) % (2 * math.pi) - math.pi) for a, b in zip(after["rot"], before["rot"])]
        if max(abs(a - b) for a, b in zip(after["pos"], before["pos"])) < 0.05 and max(turn) < 1e-4 \
                and after["seat"] == before["seat"]:
            continue
        strokes.append([{"op": "ref.move", "space": "exterior", "id": r["id"], "before": before, "after": after}])
    log(f"signhang rehang {place}: {seen} banners, {len(strokes)} hung again plumb and clear of their posts")
    if dry or not strokes:
        return {"banners": seen, "moved": len(strokes), "strokes": strokes}
    from tools.places.look.verbs import write_agent_save
    got = write_agent_save(place, strokes, "banners hung plumb (each model's own lean taken out) and clear of the post "
                                           "each hangs by through its whole swing (signhang rehang)", places, bundles)
    return {"banners": seen, "moved": len(strokes), **got}


WALL_DISC_SCALE = 1.5                             # a disc laid on a wall: 71 cm across, under a low eave
ROD_SCALE = 0.4                                   # a flat hanging's rod: the beam's log at 57 units, 13 by 11 cm


def _wall_depth(wall_tris: np.ndarray, at: np.ndarray, out: np.ndarray, offsets) -> list[float]:
    """The wall's surface distance out from `at` along out, by rays inward through each offset point (world axes)."""
    deps = []
    for w in offsets:
        t = _ray_mesh(at + w + out * 200.0, -out, wall_tris)
        if t is not None:
            deps.append(200.0 - t)
    return deps


def wall_disc(place: str, tag: str, sign: str, at, facing: float, wall_tris: np.ndarray, bounds: dict, why: str,
              scale: float = WALL_DISC_SCALE) -> dict:
    """A woven disc laid flat on a wall or post, as Mud Mother Grove hangs its wall discs: its painted face (model +Z,
    the drum's top) out, the picture upright (model +Y up the wall, as the disc's painted mark reads), its centre at at, its back GAP off the wall's
    outermost point behind it (rays inward over the back's rim and middle)."""
    out, side, up = frame(facing)
    R = np.column_stack([-side, up, out])                    # model X -> -side, Y -> up, Z -> out (a proper turn)
    lo, hi = (np.asarray(v, float) for v in bounds[sign])
    rad = max(hi[0] - lo[0], hi[1] - lo[1]) * scale / 2
    at = np.asarray(at, float)
    ring = [side * rad * math.cos(a) + up * rad * math.sin(a) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    deps = _wall_depth(wall_tris, at, out, ring + [side * 0.0])
    if len(deps) < 14:
        raise ValueError(f"only {len(deps)} of 17 points of the disc's back meet the wall: move --at")
    d = max(deps) + GAP
    origin = at + out * d - scale * R @ np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    return {"row": _row(f"{place}.SIGN{tag}DISC", sign, HUNG, origin, R, scale, why), "wall_spread": round(max(deps) - min(deps), 1)}


def flat_on_rod(place: str, tag: str, banner: str, tris: np.ndarray, lean: float, at, facing: float,
                wall_tris: np.ndarray, bounds: dict, why: str, scale: float = 1.0) -> list[dict]:
    """A hanging laid on a wall or a post's front on a rod: the rod (the beam's log at ROD_SCALE, along the wall, a
    hand longer than the cloth is wide unless the beam is longer) let SET_IN into the wall's outermost point along its
    length, its middle at at.z; the cloth turned upright as `flat`, its top on the rod's middle and its back GAP off
    the rod's front (and off the wall below it); two ties over the rod at the cloth's top corners."""
    out, side, up = frame(facing)
    at = np.asarray(at, float)
    blo, bhi = (np.asarray(v, float) for v in bounds[BEAM])
    rod_half_out = (bhi[0] - blo[0]) * ROD_SCALE / 2
    rod_d = (bhi[2] - blo[2]) * ROD_SCALE
    rod_len = (bhi[1] - blo[1]) * ROD_SCALE
    deps = _wall_depth(wall_tris, at, out, [side * s + up * u for s in np.linspace(-rod_len / 2, rod_len / 2, 9)
                                            for u in (-rod_d / 2, 0.0, rod_d / 2)])
    if len(deps) < 9:
        raise ValueError(f"only {len(deps)} of 27 points along the rod meet the wall or post: move --at")
    rod_c = at + out * (max(deps) - SET_IN + rod_half_out)
    Rr = np.column_stack([-out, side, up])                   # model X -> -out, Y (its length) -> side, Z -> up
    rod = _row(f"{place}.SIGN{tag}ROD", BEAM, "static", rod_c - ROD_SCALE * Rr @ ((blo + bhi) / 2), Rr, ROD_SCALE, why)
    front = max(deps) - SET_IN + 2 * rod_half_out
    got = flat(place, tag, banner, tris, lean, at, facing, wall_tris, why, scale, clear=front + GAP, need=0.0)
    P = tris.reshape(-1, 3) @ _upright(tris, lean).T * scale
    width = np.ptp(P[:, 1])
    rlo, rhi = (np.asarray(v, float) for v in bounds[ROPE])
    tie_scale = round((rod_d + 6.0) / (rhi[2] - rlo[2]), 3)  # over the rod's top and down past its underside
    head = P[P[:, 2] > P[:, 2].max() - 0.1 * np.ptp(P[:, 2])]     # the cloth's top band, where the ties go over it
    cloth_front = front + GAP + np.ptp(head[:, 0]) + 1.0
    rows = [rod, got["row"]]
    for k, a in enumerate((-1, 1)):
        p = at + side * a * (width / 2 - TIE_IN) + out * cloth_front
        p[2] = at[2] + rod_d / 2 + 2.0
        rows.append(_row(f"{place}.SIGN{tag}TIE{'AB'[k]}", ROPE, HUNG, p, Rr, tie_scale, why))
    return rows


def _upright(tris: np.ndarray, lean: float) -> np.ndarray:
    """The turn about model Y that takes the lean out: of +lean and -lean, the one that makes the cloth thinnest."""
    return min((_ry(sgn * lean) for sgn in (1, -1)), key=lambda r: np.ptp(tris.reshape(-1, 3) @ r.T, axis=0)[0])


def _ry(deg: float) -> np.ndarray:
    a = math.radians(deg)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def _load(place: str, space: str, ref_id: str) -> tuple[dict, dict]:
    root = Path(__file__).resolve().parents[2] / "out" / "places" / "bundles" / f"draft.{place}"
    bases = {}
    for line in open(root / "bases.jsonl"):
        b = json.loads(line)
        bases[b["key"]] = b
    # the place's own files first (a piece placed and committed by `look commit` is there before the bundle is
    # rebuilt), then the draft bundle
    own = Path(__file__).resolve().parents[2] / "newworld" / "places" / place / "spaces" / space / "refs.jsonl"
    for f in (own, root / "spaces" / space / "refs.jsonl"):
        if not f.exists():
            continue
        for line in open(f):
            r = json.loads(line)
            if (r["id"] == ref_id or r["id"].endswith(ref_id)) and not r.get("removed") and "pos" in r:
                return r, bases
    raise SystemExit(f"{ref_id} is not a placed ref of {place}'s {space} (its files or its draft bundle)")


def _bounds(keys, bases: dict) -> dict:
    from tools.places.draft.io import real_bounds
    from tools.places.look.scene import fill_from_catalogue
    miss = [k for k in keys if k not in bases]
    if miss:
        fill_from_catalogue(bases, miss)
    bases.update(real_bounds({k: bases[k] for k in keys}))   # a model with no extent in its record (an MSTT) by its mesh
    return {k: bases[k]["bounds"] for k in keys}


def main(argv: list[str]) -> int:
    if argv[:1] == ["rehang"]:
        rp = argparse.ArgumentParser(prog="signhang rehang", description=rehang_place.__doc__.split("\n\n")[0])
        rp.add_argument("place")
        rp.add_argument("--only", help="the banner rows to hang again, by id or its last characters, comma separated")
        rp.add_argument("--dry", action="store_true", help="say what would move; write nothing")
        a = rp.parse_args(argv[1:])
        got = rehang_place(a.place, set(a.only.split(",")) if a.only else None, dry=a.dry)
        print(json.dumps({k: v for k, v in got.items() if k != "strokes"}))
        return 0
    ap = argparse.ArgumentParser(prog="signhang", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("sign", help="the sign's or banner's base key (search palette)")
    ap.add_argument("--kind", choices=("disc", "banner", "flat", "walldisc"), default="disc",
                    help="disc: a woven disc on a beam; banner: a trade banner on a rod under a beam; flat: a banner on "
                         "the wall (--rod: on a rod set into the wall or post, with ties); walldisc: a disc laid on the wall")
    ap.add_argument("--rod", action="store_true", help="flat: the hanging on a rod let into the wall or post, with two ties")
    ap.add_argument("--on", required=True, help="the post or wall it hangs from (a ref id or its last characters)")
    ap.add_argument("--at", required=True, help="x,y on the post's surface; z the beam's top (flat: the banner's top)")
    ap.add_argument("--facing", type=float, required=True, help="the heading out from the wall, degrees (0 north, 90 east)")
    ap.add_argument("--why", required=True)
    ap.add_argument("--tag", default="1", help="names the rows: <place>.SIGN<tag><PART>")
    ap.add_argument("--space", default="exterior")
    ap.add_argument("--out", help="write the ops here, for `look <place> op <file>`")
    ap.add_argument("--lean", type=float, default=None, help="banner, flat: the model's lean at rest, taken out (default: "
                    "its model's own, measured from its mesh)")
    ap.add_argument("--scale", type=float, help="the hung piece's scale (banner 0.55, flat 1.0, walldisc 1.5)")
    a = ap.parse_args(argv)
    from tools.places.look import outline
    post, bases = _load(a.place, a.space, a.on)
    _bounds([post["base"]], bases)
    T = outline.model_tris(bases[post["base"]]["model"])
    if T is None:
        raise SystemExit(f"{post['id']}'s model {bases[post['base']]['model']} has no triangles to seat on")
    m = np.asarray(xform.matrix(post["pos"], post["rot"], post.get("scale", 1.0)), float)
    Tw = T @ m[:3, :3].T + m[:3, 3]
    at = np.array([float(v) for v in a.at.split(",")])
    bounds = _bounds([BEAM, ROPE, CHIME, a.sign], bases)
    if a.lean is None:
        a.lean = lean_of(bases[a.sign])
    said = {}
    if a.kind == "walldisc":
        got = wall_disc(a.place, a.tag, a.sign, at, a.facing, Tw, bounds, a.why, a.scale or WALL_DISC_SCALE)
        rows, said = [got["row"]], {"wall_spread": got["wall_spread"]}
    elif a.kind == "flat" and a.rod:
        rows = flat_on_rod(a.place, a.tag, a.sign, cloth_tris(bases[a.sign]), a.lean, at, a.facing, Tw,
                           bounds, a.why, a.scale or 1.0)
    elif a.kind == "flat":
        got = flat(a.place, a.tag, a.sign, cloth_tris(bases[a.sign]), a.lean, at, a.facing, Tw, a.why,
                   a.scale or 1.0)
        rows, said = [got["row"]], {"wall_spread": got["wall_spread"]}
    else:
        out, _, _ = frame(a.facing)
        depth = seat_depth(Tw, at, out, end_face(bounds, a.facing))
        said = {"seat_depth": round(depth, 1)}
        if a.kind == "disc":
            rows = hanging(a.place, a.tag, a.sign, at, a.facing, depth, bounds, a.why)
        else:
            rows = trade_banner(a.place, a.tag, a.sign, cloth_tris(bases[a.sign]), a.lean, at,
                                a.facing, depth, bounds, a.why, a.scale or 0.55)
    for r in rows:   # the beam or rod let into the post or wall: that piece carries it
        if r["id"].endswith("BEAM") or (a.kind == "flat" and r["id"].endswith("ROD")):
            r["seat"]["carrier"] = post["id"]
    ops = [{"op": "ref.add", "space": a.space, "call": "fault", "ref": r} for r in rows]
    text = json.dumps(ops, indent=1)
    if a.out:
        Path(a.out).write_text(text)
    print(json.dumps({**said, "rows": [r["id"] for r in rows], "out": a.out}))
    if not a.out:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
