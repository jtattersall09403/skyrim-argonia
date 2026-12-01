"""`python -m tools.places signhang <place> <sign key> [--kind disc|banner|flat|walldisc] [--rod] --on <ref id>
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
    from tools.places.look.scene import fill_from_catalogue
    miss = [k for k in keys if k not in bases]
    if miss:
        fill_from_catalogue(bases, miss)
    return {k: bases[k]["bounds"] for k in keys}


def main(argv: list[str]) -> int:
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
    ap.add_argument("--lean", type=float, default=27.0, help="banner, flat: the Incaendo model's lean at rest, taken out")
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
    said = {}
    if a.kind == "walldisc":
        got = wall_disc(a.place, a.tag, a.sign, at, a.facing, Tw, bounds, a.why, a.scale or WALL_DISC_SCALE)
        rows, said = [got["row"]], {"wall_spread": got["wall_spread"]}
    elif a.kind == "flat" and a.rod:
        rows = flat_on_rod(a.place, a.tag, a.sign, outline.model_tris(bases[a.sign]["model"]), a.lean, at, a.facing, Tw,
                           bounds, a.why, a.scale or 1.0)
    elif a.kind == "flat":
        got = flat(a.place, a.tag, a.sign, outline.model_tris(bases[a.sign]["model"]), a.lean, at, a.facing, Tw, a.why,
                   a.scale or 1.0)
        rows, said = [got["row"]], {"wall_spread": got["wall_spread"]}
    else:
        out, _, _ = frame(a.facing)
        depth = seat_depth(Tw, at, out, end_face(bounds, a.facing))
        said = {"seat_depth": round(depth, 1)}
        if a.kind == "disc":
            rows = hanging(a.place, a.tag, a.sign, at, a.facing, depth, bounds, a.why)
        else:
            rows = trade_banner(a.place, a.tag, a.sign, outline.model_tris(bases[a.sign]["model"]), a.lean, at,
                                a.facing, depth, bounds, a.why, a.scale or 0.55)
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
