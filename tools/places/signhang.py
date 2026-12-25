"""`python -m tools.places signhang rehang <place> [--only <ids>] [--dry]`: every banner of a place hung again plumb
and clear of its post through its swing (rehang_place).

`python -m tools.places signhang <place> <sign key> [--kind disc|banner|flat|walldisc] [--rod] --on <ref id>
--at x,y,z --facing deg --why "<why>" [--tag T] [--space S] [--scale s] [--out ops.json]`: a sign or banner hung as
place-interiors hangs it, by the real triangles of what it hangs from, as the studio's own ref.add ops for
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
import re
import struct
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
    W = np.asarray(W, float).reshape(-1, 3, 3)
    pts = [W.reshape(-1, 3)]
    e1, e2 = W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]
    ns = np.minimum(120, np.maximum(1, np.maximum(np.linalg.norm(e1, axis=1), np.linalg.norm(e2, axis=1)) // step))
    for n in np.unique(ns[ns > 1]).astype(int):
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1))
        k = (u + v) <= 1
        u, v = u[k], v[k]
        sel = ns == n
        P = W[sel, 0][:, None, :] + u[None, :, None] * e1[sel][:, None, :] + v[None, :, None] * e2[sel][:, None, :]
        pts.append(P.reshape(-1, 3))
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
    from tools.places import kit_intake
    out = []
    for r in refs:
        b = bases.get(r.get("base")) or {}
        if r.get("removed") or not r.get("pos") or not is_banner(b) or kit_intake.untouched(r):
            continue   # a kit banner at the intake's pose is the owner's, hung as he authored it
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


TOUCH = 3.0          # two meshes meet when their surfaces (sampled 2 apart) come this near: a fixing let into a post
WALL_SPAN = 128.0     # a static filed as clutter by its folder (a ship's partition wall) spanning this in two of its
                     # mesh's extents is a wall a sign hangs from, as a building piece is
FLOAT = 30.0         # a sign farther than this from every surface hangs in the air
POST_CLEAR = 24.0    # a sign on its own post: its post and what hangs from it this clear of a building beside it
HEAD = 135.0         # a blade sign's lowest edge over the ground under it: a walker (128 tall) and a hand
GROUND_CLEAR = 4.0   # a banner's sweep kept this far over the ground
SIGN_PIECE = ("sign", "banner", "wallhanging")    # what says something: a sign, a banner, a woven disc
SIGN_PART = ("rope", "chime")                      # what a sign hangs by or carries: its ties, its chime
OWED = "signs_owed.jsonl"


def _text(base: dict) -> str:
    return f"{base.get('edid') or ''} {base.get('model') or ''}".lower()


def _is_sign(r: dict, base: dict) -> bool:
    return ".SIGN" in r["id"] or any(w in _text(base) for w in SIGN_PIECE)


def _is_part(r: dict, base: dict) -> bool:
    return _is_sign(r, base) or any(w in _text(base) for w in SIGN_PART)


def _gap(A: np.ndarray, B: np.ndarray, step: float = 2.0) -> float:
    """The least distance between two meshes' surfaces (world triangles), each sampled `step` apart, read where their
    reaches overlap (TOUCH + FLOAT): inf when they are farther apart than that. A, the sign's own mesh, is sampled once a
    run; of B, a wall or a hull, only the faces near the overlap are."""
    (amin, amax), (bmin, bmax) = _tri_box(A), _tri_box(B)
    lo = np.maximum(amin.min(0), bmin.min(0)) - FLOAT
    hi = np.minimum(amax.max(0), bmax.max(0)) + FLOAT
    if (lo > hi).any():
        return math.inf
    pa = _pts(A, step)
    pa = pa[((pa >= lo) & (pa <= hi)).all(axis=1)]
    if not len(pa):
        return math.inf
    # a nearest point farther than the reach is never needed: the search stops there, and only the faces of B that near
    # the overlap are sampled (a whole wall's or hull's cloud each held 3 GB at one outpost, 2026-12-25)
    reach = 2 * FLOAT
    near = B[((bmax >= lo - reach) & (bmin <= hi + reach)).all(axis=1)]
    if not len(near):
        return math.inf
    from scipy.spatial import cKDTree
    return float(cKDTree(_cloud(near, step)).query(pa, distance_upper_bound=reach)[0].min())


_CLOUD: dict[tuple, tuple] = {}


def _pts(T: np.ndarray, step: float) -> np.ndarray:
    k = (id(T), step)
    if k not in _CLOUD:
        _CLOUD[k] = (T, _cloud(T, step))
    return _CLOUD[k][1]


_BOX: dict[int, tuple] = {}


def _tri_box(T: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each triangle's least and greatest corner, kept for the mesh array while it lives."""
    k = id(T)
    got = _BOX.get(k)
    if got is None or got[0] is not T:
        got = _BOX[k] = (T, T.min(axis=1), T.max(axis=1))
    return got[1], got[2]


def _mesh(r: dict, bases: dict) -> np.ndarray | None:
    from tools.places.look.outline import model_tris
    b = bases.get(r.get("base")) or {}
    T = cloth_tris(b) if is_banner(b) else model_tris(b.get("model"), wood=r.get("kind") == "tree")
    return None if T is None or not len(T) else _world(r, T).reshape(-1, 3, 3)


def read_rows(refs: list[dict], bases: dict) -> list[dict]:
    """The rows `sign_faults` reads: the hangings, what they may hang from (WALL_KINDS and the static clutter) and the
    pieces they are seated on. A plant, a light or a loose thing is none of them."""
    from tools.places import kit_intake
    live = [r for r in refs if not r.get("removed") and r.get("pos")]
    part = [r for r in live if _is_part(r, bases.get(r.get("base")) or {}) and not kit_intake.untouched(r)]
    if not part:
        return []
    ids = {r["id"] for r in part} | {(r.get("seat") or {}).get("carrier") for r in part}
    return [r for r in live if r["id"] in ids or r.get("kind") in WALL_KINDS
            or r.get("kind") == "clutter" and (bases.get(r.get("base")) or {}).get("type") in ("Static", "STAT")]


def kept_faults(name: str, refs: list[dict], bases: dict, ground, only: set[str] | None = None) -> list[str]:
    """`sign_faults`, kept (draft/rowcache.py) by what it reads: `read_rows`, their bases and meshes, and the ground
    round the hangings, so a change of anything else in the place does not read every sign again."""
    from tools.places.draft import rowcache
    from tools.places.look import piecekeep
    rows = read_rows(refs, bases)
    if not rows:
        return []
    known = {b: bases.get(b) or {} for b in sorted({r["base"] for r in rows if r.get("base")})}
    part = [r["pos"] for r in rows if _is_part(r, known.get(r.get("base")) or {})]
    lo, hi = ([f(p[k] for p in part) for k in (0, 1)] for f in (min, max))
    ids = {r["id"] for r in rows}
    args = [piecekeep.row(rows), piecekeep.row(known), [piecekeep.mesh_key(b) for b in known.values()],
            None if only is None else sorted(only & ids),
            None if ground is None else piecekeep.ground_key(ground, [v - 4096 for v in lo], [v + 4096 for v in hi])]
    return rowcache.cached(f"draft-signs/{name}", lambda: sign_faults(rows, known, ground, only), args=args)


def sign_faults(refs: list[dict], bases: dict, ground, only: set[str] | None = None) -> list[str]:
    """Every sign and banner fixed to something, read from the real triangles (never a box), outside (`ground` the
    place's ground as built) or in a room (`ground` None: its floor is one of its solids):
    - each sign set (the sign or banner and the beam, rod, post, ties and chime that carry it, joined where their meshes
      meet) touches a solid that is not itself a hanging: a wall, post, beam, roof, or for a post or a board sign's own
      upright the ground; one that touches nothing is "not fixed" (within FLOAT of a surface) or "in the air";
    - a piece of a set that meets none of the rest of its set hangs apart from it;
    - a blade sign (one carried by a beam out over the street) has its lowest edge HEAD over the ground under it;
    - a banner's cloth, swung to its full length in any direction from its top, stays GROUND_CLEAR over the ground, and
      swung SWING_DEG either way about its top edge and across it, meets no wall, roof or other solid but the one it
      hangs by (which `faults` reads at rest and at its sway).
    `only`: the rows whose sets are judged (a room's rows of ours; the source's own hangings in it are its maker's),
    every row still a surface they may hang from."""
    live = [r for r in refs if not r.get("removed") and r.get("pos")]
    from tools.places import kit_intake
    part = [r for r in live if _is_part(r, bases.get(r.get("base")) or {}) and not kit_intake.untouched(r)]
    if only is not None:
        mine = [r["pos"] for r in part if r["id"] in only]
        part = [r for r in part if any(math.dist(r["pos"], q) < 800 for q in mine)]
    W = {r["id"]: w for r in part if (w := _mesh(r, bases)) is not None}
    part = [r for r in part if r["id"] in W]
    if not part:
        return []
    ids = {r["id"] for r in part}
    lo_all = np.min([W[r["id"]].reshape(-1, 3).min(0) for r in part], axis=0) - 400
    hi_all = np.max([W[r["id"]].reshape(-1, 3).max(0) for r in part], axis=0) + 400
    solids = []
    for r in live:
        b = bases.get(r.get("base")) or {}
        static_clutter = r.get("kind") == "clutter" and b.get("type") in ("Static", "STAT")
        if r["id"] in ids or (r.get("kind") not in WALL_KINDS and not static_clutter):
            continue
        if not ((lo_all[:2] - 4000 <= r["pos"][:2]) & (r["pos"][:2] <= hi_all[:2] + 4000)).all():
            continue                                   # a wall piece's origin may lie far from its faces
        if (w := _mesh(r, bases)) is not None:
            wl, wh = w.reshape(-1, 3).min(0), w.reshape(-1, 3).max(0)
            if static_clutter and np.sort(wh - wl)[-2] < WALL_SPAN:
                continue                               # a small static of a clutter folder: not a wall to hang from
            if (wl <= hi_all).all() and (wh >= lo_all).all():      # its real reach meets the signs'
                solids.append((r, w, wl, wh))

    def near_solids(w: np.ndarray, reach: float):
        a, b = w.reshape(-1, 3).min(0) - reach, w.reshape(-1, 3).max(0) + reach
        return [s for s in solids if (s[2] <= b).all() and (s[3] >= a).all()]

    def ground_low(w: np.ndarray) -> float:
        if ground is None:                             # a room: its floor is one of its solids
            return math.inf
        P = w.reshape(-1, 3)
        k = np.argsort(P[:, 2])[:64]
        return min(float(p[2] - ground.height(p[0], p[1])) for p in P[k])

    # the sets: parts joined where their meshes meet
    par = {r["id"]: r["id"] for r in part}

    def root(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for k, a in enumerate(part):
        for b in part[k + 1:]:
            if math.dist(a["pos"], b["pos"]) < 800 and _gap(W[a["id"]], W[b["id"]]) <= TOUCH:
                par[root(a["id"])] = root(b["id"])
    sets: dict[str, list[dict]] = {}
    for r in part:
        sets.setdefault(root(r["id"]), []).append(r)
    tags = {}
    for r in part:
        if ".SIGN" in r["id"]:
            tags.setdefault(re.sub(r"(BEAM|ROD|POLE|BANNER|DISC[AB]?|TIE[AB]|CHIME|ARM|BOARD)$", "", r["id"]), set()).add(
                root(r["id"]))
    out = []
    for members in sets.values():
        if not any(_is_sign(r, bases.get(r.get("base")) or {}) for r in members):
            continue
        if only is not None and not any(r["id"] in only for r in members):
            continue                                   # a rope or chime of a lantern or a household's: not ours here
        names = ", ".join(sorted(r["id"] for r in members)[:4]) + (" ..." if len(members) > 4 else "")
        best, by = math.inf, None
        for r in members:
            b = bases.get(r.get("base")) or {}
            w = W[r["id"]]
            stands = not (is_banner(b) or any(x in _text(b) for x in ("wallhanging", "rope", "chime")))
            if stands and (g := ground_low(w)) < best:
                best, by = max(g, 0.0), "the ground"
            for s, sw, _, _ in near_solids(w, FLOAT):
                if (d := _gap(w, sw)) < best:
                    best, by = d, s["id"]
            if best <= TOUCH:
                break
        if best > FLOAT:
            out.append(f"sign {names}: hangs in the air, touching nothing (the nearest surface "
                       f"{'over ' + str(round(FLOAT)) if by is None else str(round(best)) + ' off, ' + by})")
        elif best > TOUCH:
            out.append(f"sign {names}: not fixed, its nearest surface {best:.0f} off ({by}): set its beam, rod or "
                       f"post into that surface")
        if any(r["id"].endswith(("POST", "POLE")) for r in members):
            # a sign on its own post stands clear of the buildings beside it: its post in no wall, its cloth or discs
            # pressed against none
            for r in members:
                own_post = r["id"].endswith(("POST", "POLE"))
                if not own_post and not _is_sign(r, bases.get(r.get("base")) or {}):
                    continue
                for s, sw, _, _ in near_solids(W[r["id"]], POST_CLEAR):
                    if s.get("kind") == "building" and (d := _gap(W[r["id"]], sw)) < POST_CLEAR:
                        out.append(f"sign {names}: its {'post stands' if own_post else 'hanging ' + r['id'] + ' stands'} "
                                   f"{d:.0f} from {s['id']}, a building it does not hang by (a sign on its own post "
                                   f"stands {POST_CLEAR:.0f} clear): set the post out from the wall")
                        break
        if best <= TOUCH:                              # fixed to something: by its mount, never by its face
            out += [f"sign {names}: {x}" for x in mount_faults(members, W, bases, near_solids, live)]
        if any(r["id"].endswith("BEAM") for r in members):
            hung = [r for r in members if not r["id"].endswith(("BEAM", "POST", "POLE"))]   # what hangs, not what stands
            low = min((ground_low(W[r["id"]]) for r in hung), default=math.inf)
            if low < HEAD:
                out.append(f"sign {names}: its lowest edge is {low:.0f} over the ground, under a walker's head "
                           f"({HEAD:.0f}): raise its beam")
    for tag, roots in tags.items():
        if len(roots) > 1:
            groups = sorted("+".join(sorted(r["id"][len(tag):] or r["id"] for r in sets[k])) for k in roots)
            out.append(f"sign {tag}: pieces apart, its set in {len(roots)} groups that do not meet "
                       f"({'; '.join(groups)}): a piece hangs apart from the rest of its set")
    for r in part:
        b = bases.get(r.get("base")) or {}
        if not is_banner(b) or (only is not None and r["id"] not in only):
            continue
        w = W[r["id"]]
        deg = swing_of(b)
        L = float(np.ptp(w.reshape(-1, 3)[:, 2]))
        if deg is None:                       # the animation not read: the cloth may swing its length any way
            swept, deg = _sweep_points(w), SWING_DEG
            how = "swung its full length any way from its top (its animation not read)"
        else:
            swept = np.concatenate(_swings(w, deg))
            how = f"through its sway ({deg:.0f} degrees, read from its animation)" if deg else "at rest (it does not sway)"
        probe = np.concatenate([swept[np.argsort(swept[:, 2])[:200]], swept[::7]])   # its lowest points, and the rest
        under = math.inf if ground is None else min(float(p[2] - ground.height(p[0], p[1])) for p in probe)
        if under < GROUND_CLEAR:
            out.append(f"banner {r['id']}: its cloth, {L:.0f} long, {how}, reaches {under:.0f} over the ground "
                       f"(it needs {GROUND_CLEAR:.0f}): hang it higher or take a shorter cloth")
        got = post_of(r, refs, bases, cloth_tris(b))
        own = r["id"][:-len("BANNER")] if r["id"].endswith("BANNER") else r["id"]
        lines = _cloth_lines(w, deg)
        for s, sw, _, _ in near_solids(w, L * math.sin(math.radians(deg)) + TOUCH):
            if (got and s["id"] == got[0]["id"]) or s["id"].startswith(own):
                continue
            if any(_seg_hits(a, b, sw) for a, b in lines):
                out.append(f"banner {r['id']}: its cloth {how} crosses {s['id']}, a wall, roof or solid it does not "
                           f"hang by")
                break
    _BOX.clear()
    _CLOUD.clear()
    return out


MOUNT = ("BEAM", "ROD", "ARM")   # the piece a hung sign is fixed by: its mount end is let into a post, beam or wall
MOUNT_END = 20.0                 # the mount's end: its last 20 units, where a beam let 3 cm into a post meets its surface


def _ends(w: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A long piece's two end faces (its points within MOUNT_END of each end of its long axis, read by the spread of
    its real points) and that axis."""
    P = w.reshape(-1, 3)
    c = P.mean(axis=0)
    axis = np.linalg.svd(P - c)[2][0]
    t = (P - c) @ axis
    return P[t <= t.min() + MOUNT_END], P[t >= t.max() - MOUNT_END], axis


def mount_faults(members: list[dict], W: dict, bases: dict, near_solids, refs: list[dict] | None = None) -> list[str]:
    """A sign hangs by its mount, read from the real triangles: the beam or arm of its set reaching out from a post or
    wall has one end let into (or touching) it, a rod laid across a pole's top meets the pole along its length, and the
    disc or board it carries does not touch the post in place of the bar (a disc pressed against its post hangs by its
    face, the mount's end left in the air); a banner's cloth may rest on the pedestal, wall or stand it is mounted on,
    and a set carried from its source or standing where the piece it replaced stood hangs as the source hung it. A set
    with no mount (a disc laid on a wall,
    a banner laid flat) hangs by its back and is read by the rest of `sign_faults`."""
    from scipy.spatial import cKDTree
    mounts = [r for r in members if r["id"].endswith(MOUNT)]
    if not mounts or any(r.get("src") or r.get("swapped_src") for r in members):
        return []                                      # a source's own sitting, or a swap standing where it stood
    out = []
    by_id = {r["id"]: r for r in refs or []}
    for m in mounts:
        a, b, _ = _ends(W[m["id"]])
        best, by = math.inf, None
        # what it may be let into: the place's solids, the set's own post or pole, and the piece it is seated on
        targets = list(near_solids(W[m["id"]], FLOAT))
        targets += [(r, W[r["id"]], None, None) for r in members if r["id"].endswith(("POST", "POLE"))]
        car = by_id.get((m.get("seat") or {}).get("carrier"))
        if car is not None and (cw := _mesh(car, bases)) is not None:
            targets.append((car, cw, None, None))
        for s, sw, _, _ in targets:
            if m["id"].endswith("ROD"):                # a crossbar laid across a pole's top: met anywhere along it
                if (d := _gap(W[m["id"]], sw)) < best:
                    best, by = d, s["id"]
                continue
            tree = cKDTree(_cloud(sw, 2.0))            # a beam or arm reaching out: met by its end
            for end in (a, b):
                if (d := float(tree.query(end)[0].min())) < best:
                    best, by = d, s["id"]
        if best > TOUCH:
            out.append(f"its {m['id'][-4:].lstrip('.')} {m['id']} has neither end let into a post, beam or wall "
                       f"(nearest end {'none within ' + str(round(FLOAT)) if by is None else str(round(best)) + ' off ' + by}): "
                       f"hang it by `signhang` so the mount's end meets the post")
    for r in members:
        b = bases.get(r.get("base")) or {}
        if r["id"].endswith(MOUNT + ("TIEA", "TIEB", "CHIME", "POST", "POLE")) or not _is_sign(r, b) or is_banner(b):
            continue                                   # a banner's cloth may rest on what it is mounted on
        for s, sw, _, _ in near_solids(W[r["id"]], TOUCH):
            if (d := _gap(W[r["id"]], sw)) <= 1.0:
                out.append(f"its {r['id']} lies against {s['id']} ({d:.1f} off): a sign hangs clear below its mount, "
                           f"never by its face on the post")
                break
    return out


def _cloth_lines(W: np.ndarray, deg: float) -> list[tuple[np.ndarray, np.ndarray]]:
    """The cloth as a net of lines over its sheet (seven down its length, seven across it), at rest and, when it sways,
    swung `deg` either way about its top edge and across it: a line that passes through a solid's triangles is the
    cloth through it, where a cloth laid flat a hair off a wall crosses nothing."""
    P = W.reshape(-1, 3)
    c = P.mean(axis=0)
    _, _, vt = np.linalg.svd(P - c)
    a, b = vt[0], vt[1]
    pa, pb = (P - c) @ a, (P - c) @ b
    segs = []
    for f in np.linspace(0.02, 0.98, 7):
        x = pa.min() + f * np.ptp(pa)
        segs.append((c + a * x + b * pb.min(), c + a * x + b * pb.max()))
        y = pb.min() + f * np.ptp(pb)
        segs.append((c + b * y + a * pa.min(), c + b * y + a * pa.max()))
    if deg < 0.5:
        return segs
    top = P[P[:, 2] >= P[:, 2].max() - 1.0]
    tc = top.mean(axis=0)
    wv = top[np.argmax(np.linalg.norm(top - tc, axis=1))] - tc
    wv[2] = 0.0
    wv = wv / max(np.linalg.norm(wv), 1e-9)
    out = list(segs)
    for axis in (wv, np.cross([0.0, 0.0, 1.0], wv)):
        K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        for sgn in (1, -1):
            t = math.radians(deg) * sgn
            Rs = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
            out += [((p - tc) @ Rs.T + tc, (q - tc) @ Rs.T + tc) for p, q in segs]
    return out


def _seg_hits(p: np.ndarray, q: np.ndarray, T: np.ndarray) -> bool:
    """Whether the segment p-q passes through any of the triangles T."""
    d = q - p
    n = float(np.linalg.norm(d))
    if n < 1e-6:
        return False
    lo, hi = np.minimum(p, q) - 1.0, np.maximum(p, q) + 1.0
    near = T[((T.max(axis=1) >= lo) & (T.min(axis=1) <= hi)).all(axis=1)]
    if not len(near):
        return False
    t = _ray_mesh(p, d / n, near)
    return t is not None and t < n


def _swings(W: np.ndarray, deg: float) -> list[np.ndarray]:
    """The cloth's points at rest and, when it sways, swung `deg` either way about its top edge and across it."""
    P = _cloud(W, SAMPLE)
    out = [P]
    if deg < 0.5:
        return out
    top = P[P[:, 2] >= P[:, 2].max() - 1.0]
    c = top.mean(axis=0)
    w = top[np.argmax(np.linalg.norm(top - c, axis=1))] - c
    w[2] = 0.0
    w = w / max(np.linalg.norm(w), 1e-9)
    n = np.cross([0.0, 0.0, 1.0], w)
    for axis in (w, n):
        K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        for sgn in (1, -1):
            a = math.radians(deg) * sgn
            Rs = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
            out.append((P - c) @ Rs.T + c)
    return out


_SWING: dict[str, float | None] = {}


def swing_of(base: dict) -> float | None:
    """How far the banner's cloth swings in the game, in degrees, read from its model's own animation: the widest
    span of any bone's keyed rotation (NiTransformData, quaternion or XYZ keys) through its cycle; an unskinned
    swaying cloth (an MSTT, `sways`) SWING_DEG; 0 for a model with no animation; None when the model or its keys
    cannot be read. Skyrim's GenericBannerRed01 and the banners copied from it key every bone to one pose: they hang
    still."""
    if sways(base):
        return SWING_DEG
    m = str(base.get("model") or "").lower()
    if m not in _SWING:
        raw = _nif_bytes(m)
        try:
            _SWING[m] = None if raw is None else nif_swing(raw)
        except (struct.error, ValueError, IndexError, UnicodeDecodeError):
            _SWING[m] = None
    return _SWING[m]


def nif_swing(raw: bytes) -> float:
    """The widest span, in degrees, of any keyed rotation in a NIF's NiTransformData blocks (20.2.0.7: blocks found by
    the header's sizes)."""
    i = raw.index(b"\n") + 1
    i += 5
    _, nblocks, _ = struct.unpack_from("<III", raw, i)
    i += 12
    for _ in range(3):
        i += 1 + raw[i]
    ntypes, = struct.unpack_from("<H", raw, i)
    i += 2
    types = []
    for _ in range(ntypes):
        n, = struct.unpack_from("<I", raw, i)
        types.append(raw[i + 4:i + 4 + n].decode())
        i += 4 + n
    bt = struct.unpack_from(f"<{nblocks}H", raw, i)
    i += 2 * nblocks
    sizes = struct.unpack_from(f"<{nblocks}I", raw, i)
    i += 4 * nblocks
    nstr, _ = struct.unpack_from("<II", raw, i)
    i += 8
    for _ in range(nstr):
        n, = struct.unpack_from("<I", raw, i)
        i += 4 + n
    ngroups, = struct.unpack_from("<I", raw, i)
    i += 4 + 4 * ngroups
    span = 0.0
    for k in range(nblocks):
        if types[bt[k] & 0x7FFF] in ("NiTransformData", "NiKeyframeData"):
            span = max(span, _key_span(raw, i))
        i += sizes[k]
    return round(span, 1)


def _key_span(raw: bytes, i: int) -> float:
    n, = struct.unpack_from("<I", raw, i)
    i += 4
    if not n:
        return 0.0
    kind, = struct.unpack_from("<I", raw, i)
    i += 4
    if kind == 4:                                            # XYZ: three float key groups, one per axis
        span = 0.0
        for _ in range(3):
            m, = struct.unpack_from("<I", raw, i)
            i += 4
            if not m:
                continue
            it, = struct.unpack_from("<I", raw, i)
            i += 4
            vals = []
            for _ in range(m):
                vals.append(struct.unpack_from("<f", raw, i + 4)[0])
                i += 8 + (8 if it == 2 else 12 if it == 3 else 0)
            span = max(span, math.degrees(max(vals) - min(vals)))
        return span
    q = []
    for _ in range(n):
        q.append(np.array(struct.unpack_from("<4f", raw, i + 4)))
        i += 20 + (12 if kind == 3 else 0)
    return max(2 * math.degrees(math.acos(min(1.0, abs(float(np.dot(a, b)))))) for a in q for b in q)


def _sweep_points(W: np.ndarray) -> np.ndarray:
    """Points along every line of the cloth's length from its top edge in any direction at or below level (16 headings,
    plumb up to level in 15 degree steps): a cloth whose animation is not read, taken to swing its full length any way."""
    P = W.reshape(-1, 3)
    ztop = P[:, 2].max()
    L = float(ztop - P[:, 2].min())
    tops = P[P[:, 2] >= ztop - 1.0]
    tops = tops[np.argsort(tops @ np.array([1.0, 0.37, 0.0]))][[0, len(tops) // 2, -1]]
    dirs = [np.array([0.0, 0.0, -1.0])]
    for el in range(-75, 1, 15):
        e = math.radians(el)
        dirs += [np.array([math.cos(e) * math.cos(h), math.cos(e) * math.sin(h), math.sin(e)])
                 for h in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    ts = np.linspace(0.0, L, max(2, int(L // 6) + 1))
    return np.concatenate([t0 + np.outer(ts, d) for t0 in tops for d in dirs])


def owed(pdir: Path) -> dict[str, dict]:
    f = Path(pdir) / OWED
    if not f.exists():
        return {}
    return {(r := json.loads(line))["key"]: r for line in f.read_text().splitlines() if line.strip()}


BANNERS = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "art" / "faction-banners.json"
KEY = re.compile(r"[\w' ]+\.es[mpl]:[0-9A-F]{6}")


def palette_missed(spaces: dict[str, list[dict]], palette: list[dict] | None = None) -> list[str]:
    """Every ref still on a banner base a palette banner replaces, in a place that hangs that palette banner
    (`spaces`: each space's refs as the game gets them, a room's carried refs with its own rows over them): the
    banner the swap pass missed, named before the walk finds it. A palette piece's `replaces` names the held bases
    it stands in for by their keys."""
    if palette is None:
        palette = json.loads(BANNERS.read_text())["pieces"] if BANNERS.exists() else []
    hung = {r.get("base") for refs in spaces.values() for r in refs}
    swap = {k: p for p in palette if p.get("key") in hung for k in KEY.findall(p.get("replaces") or "")}
    return [f"banner {r['id']} (in {sp}): still {r['base']}, which {swap[r['base']]['key']} "
            f"({swap[r['base']].get('name')}) replaces in this place: swap it like for like"
            for sp, refs in sorted(spaces.items()) for r in refs if r.get("base") in swap and not r.get("removed")]


PALETTE = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "art" / "sign-palette.json"
KEPT = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "art" / "banners-kept.jsonl"
BANNER = re.compile(r"banner(?!anchor|bar)", re.I)   # a banner's cloth, never the bare anchor or bar it hangs from


def banner_unlisted(spaces: dict[str, list[dict]], bases: dict, kept: dict | None = None,
                    palette: set | None = None) -> list[str]:
    """Every banner hung in a place (a base whose editor id or model names a banner) is a palette piece (the faction
    banners and the sign palette) or a source's banner listed in banners-kept.jsonl as looked at and kept, with what
    was seen: a source mod's banner of another culture that no palette row replaces is otherwise caught by nothing
    (item 118.33: the owner's two unknown banners, blue with a red slash and a sun, at Helstrom's arrival)."""
    if palette is None:
        palette = {p["key"] for f in (BANNERS, PALETTE) if f.exists() for p in json.loads(f.read_text())["pieces"]}
    if kept is None:
        kept = {json.loads(ln)["base"]: json.loads(ln) for ln in KEPT.read_text().splitlines() if ln.strip()} \
            if KEPT.exists() else {}
    out = []
    for sp, refs in sorted(spaces.items()):
        for r in refs:
            k = r.get("base")
            b = bases.get(k) or {}
            if r.get("removed") or not k or k in palette or k in kept or str(k).startswith("ArgoniaOwn.esp:"):
                continue
            if BANNER.search(f"{b.get('edid') or ''} {b.get('model') or ''}"):
                out.append(f"banner {r['id']} (in {sp}): {b.get('edid') or k} is no palette piece and no source banner "
                           f"looked at and kept (banners-kept.jsonl): swap it for the palette piece of whoever runs "
                           f"the spot, or look at it and list it with what was seen")
    return out


def key_of(fault: str) -> str:
    """A finding's key: its pieces and the first words of what is wrong, without the measured numbers (they move as a
    sign is mended)."""
    head, _, rest = fault.partition(": ")
    words = re.sub(r"[-\d.,]+", " ", rest).split()[:3]
    return f"{head}: {' '.join(words)}"


def ratchet(found: list[str], pdir: Path) -> list[str]:
    """The findings not owed in the place's signs_owed.jsonl (each row a finding's key and why it waits)."""
    o = owed(pdir)
    if o:
        print(f"  signs (15): {sum(key_of(f) in o for f in found)} owed finding(s) left in {OWED}")
    return [f for f in found if key_of(f) not in o]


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
    """`signhang rehang <place> [--only <id>,...] [--dry]`: each banner of the place (or those named) that hangs by a
    wall or post of its own (never one carried by its set's rod or beam, which is hung again whole) hung plumb (its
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
        own = r["id"][:-len("BANNER")] if r["id"].endswith("BANNER") else None
        if own and any(q["id"] in (own + "ROD", own + "BEAM") and not q.get("removed") for q in st.ext):
            log(f"signhang rehang {place}: {r['id']}: hung by its own rod or beam, left on it (hang the set again "
                f"with `signhang --kind flat --rod` or `--kind banner`)")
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


def near_wall(tris: np.ndarray, at, facing: float, off: float = 40.0) -> np.ndarray:
    """A room is one shell, floor, beams and the wall opposite with it: only what stands within `off` of the wall's face is what
    a hanging hangs on."""
    out, _, _ = frame(facing)
    return tris[((tris - np.asarray(at, float)) @ out < off).all(1)]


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
    """A hanging laid on a wall or a post's front on a rod: the rod (the beam's log, along the wall, at ROD_SCALE or
    scaled up to a hand longer than the cloth is wide, ROD_MARGIN past each edge) let SET_IN into the wall's outermost point along its
    length, its middle at at.z; the cloth turned upright as `flat`, its top on the rod's middle and its back GAP off
    the rod's front (and off the wall below it); two ties over the rod at the cloth's top corners."""
    out, side, up = frame(facing)
    at = np.asarray(at, float)
    blo, bhi = (np.asarray(v, float) for v in bounds[BEAM])
    P = tris.reshape(-1, 3) @ _upright(tris, lean).T * scale
    width = np.ptp(P[:, 1])
    rod_scale = max(ROD_SCALE, (width + 2 * ROD_MARGIN) / (bhi[1] - blo[1]))   # a hand longer than the cloth is wide
    rod_half_out = (bhi[0] - blo[0]) * rod_scale / 2
    rod_d = (bhi[2] - blo[2]) * rod_scale
    rod_len = (bhi[1] - blo[1]) * rod_scale
    deps = _wall_depth(wall_tris, at, out, [side * s + up * u for s in np.linspace(-rod_len / 2, rod_len / 2, 9)
                                            for u in (-rod_d / 2, 0.0, rod_d / 2)])
    if len(deps) < 3:                                        # a post narrower than the rod: its middle meets it
        raise ValueError(f"only {len(deps)} of 27 points along the rod meet the wall or post: move --at")
    rod_c = at + out * (max(deps) - SET_IN + rod_half_out)
    Rr = np.column_stack([-out, side, up])                   # model X -> -out, Y (its length) -> side, Z -> up
    rod = _row(f"{place}.SIGN{tag}ROD", BEAM, "static", rod_c - rod_scale * Rr @ ((blo + bhi) / 2), Rr,
               round(rod_scale, 3), why)
    front = max(deps) - SET_IN + 2 * rod_half_out
    # the cloth's top band (as deep as the rod) rests on the rod's front: a cloth that bellies lower down hangs its
    # belly nearer the wall, never its head off the rod
    band = P[P[:, 2] >= P[:, 2].max() - rod_d]
    got = flat(place, tag, banner, tris, lean, at, facing, wall_tris, why, scale,
               clear=front + GAP - (P[:, 0].max() - band[:, 0].max()), need=0.0)
    rlo, rhi = (np.asarray(v, float) for v in bounds[ROPE])
    tie_scale = round((rod_d + 6.0) / (rhi[2] - rlo[2]), 3)  # over the rod's top and down past its underside
    cloth_front = front + GAP + np.ptp(band[:, 0]) + 1.0          # the ties over the cloth's top band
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
    drafted = root / "bases.jsonl"         # a worktree that never drafted the place reads its bases from the catalogue (_bounds)
    for line in open(drafted) if drafted.exists() else ():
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
    if a.space != "exterior":
        Tw = near_wall(Tw, at, a.facing)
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
