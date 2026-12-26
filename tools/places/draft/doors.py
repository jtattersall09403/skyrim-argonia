"""The one door check (the skill place-doors): every door of every space of a place, outside and in, `draft check`
step 14d; the look session's `doors`, `seatdoor` and `restoredoor` ops; the sources' pairing of leaves and frames.

    python3 -m tools.places.draft.doors [place_id ...]          # each place's failing door findings, and those owed
    python3 -m tools.places.draft.doors --json [place_id ...]
    python3 -m tools.places.draft.doors --norm [bundle_id ...]  # the source places' own doors read the same way

Everything is read from the models' triangles in their real pose (shape.model's surface cloud), never a box. Two
readings of each leaf, in its own frame (u along its width, n out to the side it is entered from, z up):

- MEASURE, the leaf against a person and its building: the building it opens (the solid piece with the most surface
  beside it), the frame round it, the wall face, the EAVE over it, the FLOOR it is entered from (any piece's top, or
  the ground as the land brush leaves it) and so its sill, the headroom over the way in.
- OUTLINE, the leaf against its opening, square on (`outline`): where its frame, arch or wall crosses it with nothing
  in front to hide the crossing; the open space round it inside its opening (a round leaf in a square hole, a leaf
  narrower or shorter than its arch); no wall or frame round it at all (thin air); its face proud of the wall round
  it; ground in its doorway; something or rising ground where a person stands before it.

A finding the same leaf shows where its source place stands it is the building's door as it ships, never ours to
cure. A finding of a door that an open fault row of the place's walk holds is owed to that row (doors_owed.jsonl:
{door, fault, cure}); a cured or closed row owes nothing. The limits are the source places' own doors read the same
way (`--norm`): Skyrim's towns show no gap round a leaf at all, a proud face of at most 29, a crossing past its
leaf's outline only where a shut slab of the leaf's own shape stands behind it (taken as the leaf's backing).
"""
from __future__ import annotations

import functools
import json
import math
import re
from collections import defaultdict
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

# The limits (units; 70 a metre), from the norm (`--norm`): the house-sized outside load doors (leaf 140 to 260 tall)
# of Skyrim.esm's towns and the source mods' places as authored. The fit limits are that spread's 90th percentile (5th
# for headroom) plus the cloud's 8-unit error (head over eave 85, sill 2; leaf height 165 to 223, width 96 to 198;
# headroom 5th percentile 109). The outline limits are Skyrim's towns' own: no gap round a leaf (all 47 read 0), a
# proud face of 20 at the 90th percentile and 29 at most, so a leaf's outline against its opening's is held to two
# cells (the clouds' error), a face to 30.
HEAD_OVER = 93.0      # a door or frame head this far above the eave or lintel at its spot
CROSS_IN = 10.0       # a leaf crossed by its frame this far in from its edge, where nothing hides it
CROSS_CELLS = 4       # and over this many cells
GAP_IN = 10.0         # open space this far out from the leaf's edge inside its opening
GAP_CELLS = 8
FLOOR_OVER = 120.0    # a walked surface this far over a door's foot, just before it, is still the floor it opens onto
PROUD_MAX = 30.0      # a leaf's face this far out from the wall round its opening
SILL_MAX = 10.0       # a sill this high above the floor it is entered from
PERSON_H = 128.0      # the player standing: Skyrim's skeleton at race height 1.0 (a man's 1.83 m at 70 units a metre)
PERSON_W = 48.0       # the player's body across the shoulders
APPROACH = 128.0      # the way to the door: this far out past the wall face
HEIGHT_MIN, HEIGHT_MAX = 160.0, 232.0   # a door's leaf: the norm's 5th percentile to its tallest, less and plus 8
WIDTH_MIN, WIDTH_MAX = 88.0, 208.0
FILLED_MIN = PERSON_H + 8.0   # a leaf filling its own frame: taller than the player standing (Skyrim's smallest upright
#                               load leaf is 168, Windhelm's WHDoor01; a smaller house's frame holds a smaller leaf)
HEADROOM_MIN = 101.0  # the lowest built thing over the way in, above the floor: the norm's 5th percentile (109) less 8

STEP_NEAR = 400.0     # a loose piece this near may be the step a door is entered from
BUILT = {"building", "static"}   # what a door is set in and walked under (never clutter, a tree or furniture)
FRAME_RE = re.compile(r"doorway|doorframe|door_frame|frame|entrance|entr(?=ash|ance|$)|arghousedoor", re.I)
FRAME_NEAR = 160.0
NEAR = 1200.0
EAVE_REACH = 96.0      # the eave line: the lowest of the building in front of its wall face, this near it
WALL_SEEK = 192.0     # the wall is sought this far either side of the door's plane


def _pose_pts(ref: dict, base: dict) -> tuple[np.ndarray, np.ndarray] | None:
    """The ref's surface cloud and normals in the world, or None for a model with no readable mesh (kept for the run,
    by the ref's pose: a place's doors share their neighbours)."""
    key = (ref.get("id"), base.get("model"), tuple(ref.get("pos") or ()), tuple(ref.get("rot") or ()), ref.get("scale"))
    if key in _POSED:
        return _POSED[key]
    from tools.places import shape, xform
    from tools.places.draft import geom
    got = None
    if geom.solid(base):
        m = shape.model(base.get("model"))
        P, N = m.D if m.mesh else (np.zeros((0, 3)), None)
        if len(P):
            R = np.asarray(xform.rotation(ref.get("rot") or [0, 0, 0]), float)
            s = float(ref.get("scale") or 1.0)
            got = np.asarray(P, float) @ R.T * s + np.asarray(ref["pos"], float), np.asarray(N, float) @ R.T
    if len(_POSED) > 3000:
        _POSED.clear()
    _POSED[key] = got
    return got


_POSED: dict = {}


def _reach(ref: dict, base: dict) -> float:
    """How far from its origin a piece's surface reaches, from its model's points (0 when it has no mesh)."""
    model = base.get("model")
    if model not in _REACH:
        from tools.places import shape
        m = shape.model(model) if model else None
        P = m.D[0] if m is not None and m.mesh else np.zeros((0, 3))
        _REACH[model] = float(np.sqrt((np.asarray(P, float) ** 2).sum(1)).max()) if len(P) else 0.0
    return _REACH[model] * float(ref.get("scale") or 1.0)


_REACH: dict = {}


def _frame_of(door: dict, base: dict, dP: np.ndarray) -> tuple[np.ndarray, float, float]:
    """The door's frame: origin (its middle at the sill), the width axis u and the out axis n as yaws, both level."""
    from tools.places import xform
    R = np.asarray(xform.rotation(door.get("rot") or [0, 0, 0]), float)
    ext = dP.max(0) - dP.min(0)
    loc = (dP - np.asarray(door["pos"], float)) @ R     # back into the model frame (rotation is orthonormal)
    lext = loc.max(0) - loc.min(0)
    wide = 0 if lext[0] >= lext[1] else 1
    ax = R[:, wide].copy()
    ax[2] = 0
    ax /= max(np.linalg.norm(ax), 1e-9)
    del ext
    mid = dP.mean(0)
    return np.array([mid[0], mid[1], dP[:, 2].min()]), float(np.arctan2(ax[1], ax[0])), 0.0


def _wall_layers(n: np.ndarray) -> tuple[float, float] | None:
    """A wall's back and street faces from the out-coordinates of its surface beside the door: the densest 8-unit
    layers (a quarter of the densest or more) nearest the door's plane, as one slab."""
    bins = np.arange(-WALL_SEEK, WALL_SEEK + 8.1, 8.0)
    h, _ = np.histogram(n, bins)
    if h.max() < 4:
        return None
    dense = h >= max(4, 0.25 * h.max())
    idx = np.flatnonzero(dense)
    k = idx[np.argmin(np.abs(bins[idx] + 4))]        # the dense layer nearest the door's plane
    lo = hi = k
    while lo - 1 >= 0 and dense[lo - 1]:
        lo -= 1
    while hi + 1 < len(h) and dense[hi + 1]:
        hi += 1
    return float(bins[lo]), float(bins[hi + 1])


def _local(P: np.ndarray, o: np.ndarray, yaw: float) -> np.ndarray:
    c, s = np.cos(yaw), np.sin(yaw)
    d = P - o
    return np.stack([d[:, 0] * c + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * c, d[:, 2]], 1)


SIGN_RE = re.compile(r"banner|sign", re.I)


def hung_sign(r: dict, b: dict) -> bool:
    """A sign or banner, with its rod and ties, that says whose a building is (place-interiors): its rows are laid as one
    set (ids SIGN..., a banner's own pole POLE...), or its base is a banner or a sign."""
    rid = str(r.get("id") or "").rsplit(".", 1)[-1]
    return rid.startswith(("SIGN", "POLE")) or bool(SIGN_RE.search(f"{b.get('edid') or ''} {b.get('model') or ''}"))


def measure(door: dict, refs: list[dict], bases: dict, ground=None, out: float | None = None) -> dict | None:
    """The door's fit to its building, in units: None when the door's model cannot be read."""
    dbase = bases.get(door.get("base")) or {}
    got = _pose_pts(door, dbase)
    if got is None:
        return None
    dP, _ = got
    o, yaw, _ = _frame_of(door, dbase, dP)
    D = _local(dP, o, yaw)
    u0, u1 = np.percentile(D[:, 0], [1, 99])
    W, H = float(u1 - u0), float(np.percentile(D[:, 2], 99))
    nd = float(np.median(D[:, 1]))
    near, under_foot, frame, fname, frame_id = [], [], None, None, None
    for r in refs:
        if r is door or not r.get("pos") or r.get("door"):
            continue
        dist = np.hypot(r["pos"][0] - o[0], r["pos"][1] - o[1])
        if dist > NEAR or (r.get("kind") not in BUILT and dist > STEP_NEAR):
            continue
        b = bases.get(r.get("base")) or {}
        if hung_sign(r, b):     # the owner's sign or banner on the front beside the opening: never the doorway
            continue
        if dist > _reach(r, b) + W + WALL_SEEK + APPROACH:      # its surface never comes near the door
            continue
        g = _pose_pts(r, b)
        if g is None:
            continue
        L = _local(g[0], o, yaw)
        if r.get("kind") not in BUILT:     # a step stone, a rock or a crate: stood on at the threshold, never a wall
            under_foot.append((r, b, L, g[1]))
            continue
        name = f"{b.get('edid') or ''} {b.get('model') or ''}"
        if FRAME_RE.search(name) and np.hypot(r["pos"][0] - o[0], r["pos"][1] - o[1]) <= FRAME_NEAR:
            frame, fname, frame_id = (L, g[1]), b.get("edid") or b.get("model"), r["id"]
            continue
        near.append((r, b, L, g[1]))
    # the building: the most surface beside the door, in its plane, over its height
    def beside(L):
        return ((np.abs(L[:, 1] - nd) < WALL_SEEK) & (L[:, 2] > 0.2 * H) & (L[:, 2] < H)
                & (np.abs(L[:, 0] - (u0 + u1) / 2) < W / 2 + 128))
    best = max(near, key=lambda t: int(beside(t[2]).sum()), default=None)
    if best is None or beside(best[2]).sum() < 8:
        bld = None
    else:
        bld = best
    out_sign = 1.0
    arr = (door.get("door") or {}).get("arrival")
    if out is not None:
        out_sign, arr = out, None
    if arr and len(arr) >= 2:              # the street is where one steps out of the door
        a = _local(np.asarray([[arr[0], arr[1], arr[2] if len(arr) > 2 else o[2]]], float), o, yaw)[0]
        out_sign = 1.0 if a[1] > nd else -1.0
    elif out is not None:
        pass
    elif bld is not None:                  # else the side away from the building's mass
        out_sign = -1.0 if np.median(bld[2][:, 1]) > nd else 1.0
    m = {"door": door["id"], "door_model": dbase.get("edid") or dbase.get("model"), "frame": fname,
         "building": (bld[1].get("edid") or bld[1].get("model")) if bld else None,
         "width": round(W, 1), "height": round(H, 1),
         "depth": round(float(np.subtract(*np.percentile(D[:, 1], [99, 1]))), 1)}
    uc = (u0 + u1) / 2
    if bld is not None:
        L, N = bld[2].copy(), bld[3]
        L[:, 1] = (L[:, 1] - nd) * out_sign          # n: 0 at the door's plane, + out to the street
        c_, s_ = np.cos(yaw), np.sin(yaw)
        facing = np.abs(-s_ * N[:, 0] + c_ * N[:, 1]) > 0.6     # a surface facing the street or the room: a wall's face
        side = facing & (np.abs(L[:, 1]) < WALL_SEEK) & (L[:, 2] > 0.3 * H) & (L[:, 2] < 0.7 * H)
        side &= (np.abs(L[:, 0] - uc) > W / 2 + 8) & (np.abs(L[:, 0] - uc) < W / 2 + 96)
        layers = _wall_layers(L[side, 1]) if side.sum() >= 4 else None
        if layers:
            back, face = layers
            m["wall_thick"] = round(face - back, 1)
            m["plane_off"] = round(-face, 1)              # + : the door stands in front of the wall face
            band = (L[:, 1] > face - m["wall_thick"] - 8) & (L[:, 1] < face + 8)
            mid = band & (L[:, 2] > 0.3 * H) & (L[:, 2] < 0.7 * H)
            lefts, rights = L[mid & (L[:, 0] < uc), 0], L[mid & (L[:, 0] > uc), 0]
            if len(lefts) and len(rights):
                gap = float(rights.min() - lefts.max())
                if gap > 0.5 * W:
                    m["open_w"] = round(gap, 1)
                    m["open_mid"] = round((float(rights.min()) + float(lefts.max())) / 2 - uc, 1)
            mid_u = uc + float(m.get("open_mid") or 0.0)     # the opening's own middle: an arch's crown, never a jamb
            col = band & (np.abs(L[:, 0] - mid_u) < 12) & (L[:, 2] > 32)
            if col.any() and "open_w" in m:
                m["open_h"] = round(float(L[col, 2].min()), 1)
        else:
            face = 0.0
        under = (np.abs(L[:, 0] - uc) < W / 2) & (L[:, 1] > face + 8) & (L[:, 1] < face + EAVE_REACH) & \
            (L[:, 2] > 0.5 * H)
        if under.any():
            m["eave"] = round(float(L[under, 2].min()), 1)
        if frame is not None:
            F = frame[0].copy()
            F[:, 1] = (F[:, 1] - nd) * out_sign
            m["frame_head"] = round(float(np.percentile(F[:, 2], 99)), 1)
            m["frame_proud"] = round(float(np.percentile(F[:, 1], 99)) - face, 1)
    # the floor it is entered from: any piece's up-facing surface, or the ground, just in front
    tops = []
    for r, b, L, N in near + under_foot + ([(None, None, frame[0], frame[1])] if frame is not None else []):
        n = (L[:, 1] - nd) * out_sign
        # a floor over the door's foot is the floor (a tower's plinth the door is set down into), where a person standing
        # on it still fits under the door's head
        k = (N[:, 2] > 0.7) & (n > 16) & (n < 96) & (np.abs(L[:, 0] - uc) < W / 2) & (L[:, 2] < min(FLOOR_OVER, H - PERSON_H)) \
            & (L[:, 2] > -200)
        if k.any():
            tops.append(float(L[k, 2].max()))
    if ground is not None:
        c, s = np.cos(yaw), np.sin(yaw)
        for t in (32.0, 64.0):
            x = o[0] - s * t * out_sign
            y = o[1] + c * t * out_sign
            h = ground.height(x, y)
            if h is not None and h - o[2] < 48 and not any(t >= h - o[2] - 2 for t in tops):
                tops.append(float(h - o[2]))     # the land, where no built floor covers it
    if tops:
        m["sill"] = round(-max(tops), 1)               # + : a step up from the floor to the door's foot
    # the headroom a person has on the way to the door: the lowest of anything (a porch roof, an eave, a lintel, the
    # frame's head) over the approach, from the door's plane to APPROACH out, above the floor
    floor = -m.get("sill", 0.0)
    front = -8.0          # from the door's plane out: the lintel, a passage's soffit, a porch roof, an eave
    low = []
    for r, b, L, N in near + ([(None, None, frame[0], frame[1])] if frame is not None else []):
        n = (L[:, 1] - nd) * out_sign
        k = (n > front) & (n < front + APPROACH) & (np.abs(L[:, 0] - uc) < PERSON_W / 2) & (L[:, 2] > floor + 96)
        if k.any():
            low.append(float(L[k, 2].min()))
    if low:
        m["headroom"] = round(min(low) - floor, 1)
    m["_pose"] = {"yaw": yaw, "out": out_sign, "frame": frame_id, "o": [float(v) for v in o], "nd": nd,
                  "building": bld[0]["id"] if bld is not None else None}
    m["person"] = {"height_x": round(H / PERSON_H, 2), "width_x": round(W / PERSON_W, 2),
                   "headroom_x": round(m["headroom"] / PERSON_H, 2) if "headroom" in m else None}
    return m


# ---------- the leaf's outline against its opening's ----------
# Read square on to the door, in its own frame (u along its width, z up, n out to the side it is entered from), on a
# CELL-unit grid over the leaf and PAD round it. The LEAF's outline is every cell its surface covers, filled up each
# column; the SURROUND is every built piece near it (its frame, arch, wall, floor). A surround surface inside the
# leaf's outline, at the leaf's own depth, with nothing of the surround in front of the leaf there, is where the two
# are seen to cross (the leaf passes through its frame or arch, or its foot into the floor); a leaf's edge buried in
# its jamb behind the wall's face is not seen, as Skyrim's own leaves sit. A cell outside the leaf with nothing of the surround from just behind the leaf's back to WALL_AHEAD
# in front of its face (WALL_BEHIND behind it to WALL_AHEAD in front) is open: one sees past the leaf there (a recess, a hole, the room or the air). The OPENING is
# the open cells joined to the leaf's edge; it reaching the grid's top or sides is a leaf with no wall or frame round
# it (in thin air). Its cells are the gap between the leaf and its opening. The wall's FACE is the surround's
# street-most surface on the opening's rim.
CELL = 6.0
PAD = 72.0
WALL_AHEAD = 64.0
WALL_BEHIND = 48.0    # a surface this near behind the leaf's back reads as the frame or wall round it; deeper, a hole
FRONT_SKIN = 8.0      # a surface crossing the leaf is seen where it comes through the leaf's face; inside, the face hides it
EDGE_CELLS = 1        # a crossing counts this many cells in from the leaf's outline (the clouds' error is 10 units)
BACKING = 0.25
BACKED_GAP = 32.0     # a surface this near behind the leaf's back is the wall it stands on
BACKED_SHARE = 0.4    # over this share of the leaf's face (a dome's wall curves away above it): on a wall
CORE = 0.3            # the leaf's middle: cells further in from its outline than this share of its width
STAND = (16.0, 64.0, 32.0)   # where a person stands before a door: this far out from its face, from this high up
STAND_POINTS = 6
STEP_UP = 40.0        # the ground before a door rising more than a step over its sill
SUNK_MAX = 24.0       # a threshold this far under the floor, or ground this high up the leaf
FOOT = 10.0           # the leaf's lowest this much: the threshold, where it meets the floor (read by the sill)


def _cells(u, z, u_lo, z_lo, nu, nz):
    i = np.floor((u - u_lo) / CELL).astype(int)
    j = np.floor((z - z_lo) / CELL).astype(int)
    k = (i >= 0) & (i < nu) & (j >= 0) & (j < nz)
    return i, j, k


def outline(door: dict, refs: list[dict], bases: dict, ground=None, out: float | None = None) -> dict | None:
    """The leaf against its opening, from both meshes' triangles and the ground: {cross, cross_in, cross_at, gap,
    gap_in, gap_at, thin_air, proud, ground_in, ground_at, no_room, leaf_w, leaf_h, open_w, open_h}; None when the
    leaf's model cannot be read."""
    from scipy import ndimage
    dbase = bases.get(door.get("base")) or {}
    got = _pose_pts(door, dbase)
    if got is None:
        return None
    dP, _ = got
    o, yaw, _ = _frame_of(door, dbase, dP)
    D = _local(dP, o, yaw)
    u0, u1 = (float(v) for v in np.percentile(D[:, 0], [1, 99]))
    H = float(np.percentile(D[:, 2], 99))
    nd = float(np.median(D[:, 1]))
    out = out if out is not None else _out_sign(door, refs, bases, o, yaw, nd)
    u_lo, z_lo = u0 - PAD, -PAD / 2
    nu, nz = int((u1 - u0 + 2 * PAD) / CELL) + 1, int((H + PAD * 1.5) / CELL) + 1
    i, j, k = _cells(D[:, 0], D[:, 2], u_lo, z_lo, nu, nz)
    leaf = np.zeros((nu, nz), bool)
    leaf[i[k], j[k]] = True
    n_leaf = (D[:, 1] - nd) * out
    nlo = np.full(nu, np.inf)
    nhi = np.full(nu, -np.inf)
    np.minimum.at(nlo, i[k], n_leaf[k])
    np.maximum.at(nhi, i[k], n_leaf[k])
    for c in range(nu):              # each column filled from the leaf's foot to its top
        js = np.flatnonzero(leaf[c])
        if len(js):
            leaf[c, js.min():js.max() + 1] = True
    front, back = float(np.max(nhi[np.isfinite(nhi)])), float(np.min(nlo[np.isfinite(nlo)]))
    # the surround's surface in the grid, each piece's with the spacing its cloud was laid at (a great hall's is coarse)
    from tools.places import shape
    S, K = [], []
    blocker = None
    reach_d = float(np.hypot(max(abs(u0), abs(u1)) + PAD, H + PAD))   # the grid's own reach from the door
    for r in refs:
        if r is door or not r.get("pos") or r.get("kind") not in BUILT_AROUND:
            continue
        b_ = bases.get(r.get("base")) or {}
        if np.hypot(r["pos"][0] - o[0], r["pos"][1] - o[1]) > _reach(r, b_) + reach_d:
            continue
        if _is_leaf(r, bases):
            continue
        g = _pose_pts(r, bases.get(r.get("base")) or {})
        if g is None:
            continue
        L = _local(g[0], o, yaw)
        L[:, 1] = (L[:, 1] - nd) * out
        sel = (L[:, 0] > u_lo) & (L[:, 0] < u_lo + nu * CELL) & (L[:, 2] > z_lo) & (L[:, 2] < z_lo + nz * CELL) \
            & (L[:, 1] > back - WALL_SEEK) & (L[:, 1] < front + WALL_SEEK)
        stand = (L[:, 1] > STAND[0]) & (L[:, 1] < STAND[1]) & (np.abs(L[:, 0] - (u0 + u1) / 2) < PERSON_W / 2) \
            & (L[:, 2] > STAND[2]) & (L[:, 2] < PERSON_H)
        if int(stand.sum()) >= STAND_POINTS and blocker is None:
            blocker = (bases.get(r.get("base")) or {}).get("edid") or r.get("base")
        if sel.any():
            sp = float(getattr(shape.model((bases.get(r.get("base")) or {}).get("model")), "spacing", 8.0) or 8.0)
            S.append(L[sel])
            K.append(np.full(int(sel.sum()), max(1, int(np.ceil(sp * float(r.get("scale") or 1.0) / CELL)))))
    S = np.concatenate(S) if S else np.zeros((0, 3))
    K = np.concatenate(K) if K else np.zeros(0, int)
    si, sj, sk = _cells(S[:, 0], S[:, 2], u_lo, z_lo, nu, nz)
    si, sj, sn, sk_ = si[sk], sj[sk], S[sk, 1], K[sk]
    # the ground under each column of the grid, at the leaf's plane, and before the door where a person stands
    gz = None
    if ground is not None:
        c_, s_ = np.cos(yaw), np.sin(yaw)
        cu_ = u_lo + (np.arange(nu) + 0.5) * CELL
        def _gh(n_):
            hs = [ground.height(o[0] + u * c_ - n_ * out * s_, o[1] + u * s_ + n_ * out * c_) for u in cu_]
            return np.array([np.nan if h is None else h - o[2] for h in hs], float)
        gz = _gh(nd)
        stand_g = _gh(nd + out * (front + (STAND[0] + STAND[1]) / 2))
    # crossing: a surround surface inside the leaf's outline (an edge cell in from it) at the leaf's depth there
    inner = ndimage.binary_erosion(leaf, iterations=EDGE_CELLS)
    above_foot = np.arange(nz)[None, :] * CELL + z_lo >= FOOT
    at_depth = (sn >= nhi[si] - FRONT_SKIN) & (sn <= nhi[si] + 1.0)   # through the leaf's face: inside it, unseen
    crossed = np.zeros((nu, nz), bool)
    hit = at_depth & inner[si, sj]
    crossed[si[hit], sj[hit]] = True
    crossed &= above_foot
    # a crossing hidden behind a surface in front of the leaf (its edge buried in the jamb, behind the wall's face, as
    # Skyrim's own leaves sit) is never seen; one with nothing in front of it shows
    ahead = sn > nhi[si] + 2.0
    hidden = np.zeros((nu, nz), bool)
    hidden[si[ahead], sj[ahead]] = True
    crossed &= ~hidden
    core = ndimage.distance_transform_edt(leaf) * CELL > CORE * min(u1 - u0, H)
    if core.any() and (crossed & core).sum() > BACKING * core.sum():
        crossed[:] = False      # a plane across the leaf's middle at its depth: the shut slab of the leaf's own shape
        #                         Skyrim's houses carry behind their leaves, never a frame (a frame comes in from the edge)
    # open cells: nothing of the surround from just behind the leaf's back to WALL_AHEAD in front of its face
    # a leaf standing on a wall (its back on a surface over most of its face, as a door at the back of a porch or a
    # vestibule stands): any surface behind it is that wall, however it slopes away; only a hole through is open
    on_wall = np.zeros((nu, nz), bool)
    tight = (sn <= back + 2.0) & (sn >= back - BACKED_GAP)
    on_wall[si[tight], sj[tight]] = True
    on_wall = ndimage.binary_dilation(on_wall, iterations=1)     # a surface sampled 8 apart covers its cells
    backed = inner.any() and (on_wall & inner).sum() >= BACKED_SHARE * inner.sum()
    walled = np.zeros((nu, nz), bool)
    band = (sn >= back - (WALL_SEEK if backed else WALL_BEHIND)) & (sn <= front + WALL_AHEAD)
    for k_ in np.unique(sk_[band]):      # each surface closed over the spacing its points were laid at
        w = np.zeros((nu, nz), bool)
        b_ = band & (sk_ == k_)
        w[si[b_], sj[b_]] = True
        walled |= w if k_ <= 1 else (ndimage.binary_closing(np.pad(w, k_), iterations=int(k_) - 1)[k_:-k_, k_:-k_] | w)
    ground_c = np.broadcast_to(np.arange(nz)[None, :] * CELL + z_lo < FOOT, leaf.shape).copy()
    if gz is not None:
        zc = z_lo + (np.arange(nz) + 0.5) * CELL
        ground_c |= np.nan_to_num(gz, nan=-1e9)[:, None] > zc[None, :]
    openc = ~walled & ~leaf & ~ground_c
    seed = ndimage.binary_dilation(leaf, iterations=1) & openc
    lab, _ = ndimage.label(openc)
    ids = np.unique(lab[seed])
    gap = np.isin(lab, ids[ids > 0])
    top, sides = bool(gap[:, -1].sum() >= 3), int(gap[0, :].sum() >= 3) + int(gap[-1, :].sum() >= 3)
    thin_air = bool((top and sides) or sides == 2)      # nothing round it over its head and to a side, or either side
    m = {"door": door["id"], "leaf_w": round(u1 - u0, 1), "leaf_h": round(H, 1),
         "cross": int(crossed.sum()), "gap": int(gap.sum()), "thin_air": thin_air, "on_wall": bool(backed)}
    uc = (u0 + u1) / 2
    cu = u_lo + (np.arange(nu) + 0.5) * CELL - uc
    cz = z_lo + (np.arange(nz) + 0.5) * CELL
    dist_in = ndimage.distance_transform_edt(leaf) * CELL
    if m["cross"]:
        m["cross_in"] = round(float(dist_in[crossed].max()), 1)
        m["cross_at"] = _where(crossed, cu, cz, u1 - u0, H)
    if m["gap"] and not thin_air:
        dist_out = ndimage.distance_transform_edt(~leaf) * CELL
        m["gap_in"] = round(float(dist_out[gap].max()), 1)
        m["gap_at"] = _where(gap, cu, cz, u1 - u0, H)
        both = gap | leaf
        cols = np.flatnonzero(both.any(1))
        rows = np.flatnonzero(both.any(0))
        m["open_w"] = round(float((cols.max() - cols.min() + 1) * CELL), 1)
        m["open_h"] = round(float(cz[rows.max()] + CELL / 2), 1)
    if gz is not None:
        cols = np.flatnonzero(leaf.any(1))
        rise = gz[cols]
        k_ = np.isfinite(rise) & (rise > SUNK_MAX)
        if k_.any():
            m["ground_in"] = round(float(rise[k_].max()), 1)
            side = cu[cols][k_]
            m["ground_at"] = ("across its foot" if len(side) > 0.6 * len(cols) else
                              "its left side" if side.mean() < 0 else "its right side")
        mid = np.abs(cu) < PERSON_W / 2
        st_ = stand_g[mid]
        if np.isfinite(st_).any() and np.nanmax(st_) > STEP_UP:
            m["no_room"] = f"the ground rises {np.nanmax(st_):.0f} where one stands before it"
    if blocker is not None:
        m["no_room"] = (m.get("no_room", "") + "; " if m.get("no_room") else "") + f"{blocker} stands where one stands before it"
    rim = ndimage.binary_dilation(gap | leaf, iterations=2) & ~(gap | leaf) & walled
    if rim.any():
        face = np.full((nu, nz), -np.inf)
        ok = band & rim[si, sj]
        np.maximum.at(face, (si[ok], sj[ok]), sn[ok])
        f = face[np.isfinite(face)]
        if len(f):
            m["proud"] = round(front - float(np.median(f)), 1)
    if backed and tight.any():   # on a wall: proud of the wall it stands on, not of a dome curving away round it
        m["proud"] = round(front - float(np.median(sn[tight])), 1)
    if DEBUG:
        m["_grid"] = (leaf, walled, gap, crossed, u_lo - (u0 + u1) / 2, z_lo)
    return m


DEBUG = False


def _where(mask, cu, cz, W, H) -> str:
    """Where on the leaf a set of cells lies, in words: the head's corners, the head's middle, a side, the foot."""
    us, zs = np.nonzero(mask)
    parts = []
    for a, b in zip(us, zs):
        u, z = cu[a], cz[b]
        if z > 0.75 * H:
            parts.append("head corner" if abs(u) > W / 4 else "head middle")
        elif z < 0.15 * H:
            parts.append("foot")
        else:
            parts.append("side")
    from collections import Counter
    return ", ".join(f"{k} {v}" for k, v in Counter(parts).most_common())


def _out_sign(door, refs, bases, o, yaw, nd) -> float:
    """+1 when the side the door is entered from (its arrival, else away from its building's mass) is +n."""
    arr = (door.get("door") or {}).get("arrival")
    if arr and len(arr) >= 2:
        a = _local(np.asarray([[arr[0], arr[1], arr[2] if len(arr) > 2 else o[2]]], float), o, yaw)[0]
        return 1.0 if a[1] > nd else -1.0
    to = (door.get("door") or {}).get("to_pos")
    if to and (door.get("door") or {}).get("to_space") in (None, "exterior"):
        a = _local(np.asarray([to], float), o, yaw)[0]
        return 1.0 if a[1] > nd else -1.0
    return 1.0


def _is_leaf(r: dict, bases: dict) -> bool:
    """A door leaf, a load door or a static shut door (its model a door's, never a frame's or a doorway's)."""
    if r.get("kind") == "door":
        return True
    b = bases.get(r.get("base")) or {}
    name = f"{b.get('edid') or ''} {b.get('model') or ''}"
    return bool(LEAF_RE.search(name)) and not FRAME_RE.search(name)


BUILT_AROUND = {"building", "static", "furniture", "activator"}
LEAF_RE = re.compile(r"door", re.I)


# ---------- the sources' pairing of leaves and frames ----------
# Every source place sets a frame's leaf at one offset and turn in the frame's own axes, at a scale in one ratio to
# the frame's: Skyrim's own house doors stand in their houses' openings at 1.0 (45 of 57 load doors), one leaf base per
# house kit, its offset repeating to within a unit or two; the source mods' frames carry one or two leaf bases each
# (MudHutDoorway02B: MudHutLDoor02 43 times, ThatchHutDoor01 11), the offset repeating to within 2 units across the
# wall and along it, the leaf's scale the frame's times a fixed ratio. `pairs()` reads them all from the bundles.
PAIR_NEAR = 220.0


def frame_key(base: str) -> str:
    """A frame's base as the sources know it: our own copy of a source frame (own_bases) is that frame."""
    from tools.places import own_bases
    return (own_bases.STATICS.get(base) or {}).get("copy") or base


def pairs(bundles: Path | None = None) -> dict:
    """{frame base: [{leaf, off [x, y, z] in the frame's axes per unit of its scale, dyaw (radians), ratio (leaf
    scale / frame scale), n, srcs: {frame src id: leaf src id}}]}, most used first."""
    from tools.places.draft import io
    key = str(bundles or io.BUNDLES)
    if key in _PAIRS:
        return _PAIRS[key]
    from tools.places.draft import rowcache   # kept across runs by the bundles it read (437 files, 15 s a run)
    _PAIRS[key] = rowcache.cached("doors-pairs", lambda: _pairs(bundles), args=[key], pickled=True)
    return _PAIRS[key]


def _pairs(bundles: Path | None = None) -> dict:
    from tools.places import xform
    from tools.places.draft import io
    key = str(bundles or io.BUNDLES)
    acc: dict = {}
    root = bundles or io.BUNDLES
    # every space of every source, rooms too: a room's doorway frame and its leaf are paired by their maker as an
    # outside one is (King of the Murkmire's mud hut doorway holds its plank door 40 in, 87 down, at 1.075)
    spaces = [(bdir, f) for bdir in (sorted(root.iterdir()) if root.exists() else []) if bdir.name.startswith("src.")
              for f in sorted((bdir / "spaces").glob("*/refs.jsonl"))]
    for bdir, f in spaces:
        bf = bdir / "bases.jsonl"
        if not bf.exists():
            continue
        bases = {r["key"]: r for r in io.read_jsonl(bf)}
        refs = [r for r in io.read_jsonl(f) if r.get("pos")]
        frames = [r for r in refs if r.get("kind") in BUILT and FRAME_RE.search(
            f"{(bases.get(r['base']) or {}).get('edid') or ''} {(bases.get(r['base']) or {}).get('model') or ''}")]
        for d in refs:
            if d.get("kind") != "door":
                continue
            near = [(float(np.linalg.norm(np.subtract(d["pos"], s["pos"]))), s) for s in frames]
            near = [t for t in near if t[0] <= PAIR_NEAR]
            if not near:
                continue
            s = min(near, key=lambda t: t[0])[1]
            R = np.asarray(xform.rotation(s.get("rot") or [0, 0, 0]), float)
            fs = float(s.get("scale") or 1.0)
            off = (np.asarray(d["pos"], float) - np.asarray(s["pos"], float)) @ R / fs
            dyaw = (float(d["rot"][2]) - float(s["rot"][2])) % (2 * np.pi)
            k = (s["base"], d["base"])
            a = acc.setdefault(k, {"leaf": d["base"], "offs": [], "dyaw": [], "ratio": [], "srcs": {}, "each": {},
                                   "nordic": bool((bases.get(d["base"]) or {}).get("nordic"))})
            a["offs"].append(off)
            a["dyaw"].append(dyaw)
            a["ratio"].append(float(d.get("scale") or 1.0) / fs)
            a["srcs"][s["id"]] = d["id"]
            a["each"][s["id"]] = {"off": off.round(1).tolist(), "dyaw": dyaw, "ratio": float(d.get("scale") or 1.0) / fs}
    out: dict = {}
    for (fb, _), a in acc.items():
        out.setdefault(fb, []).append({"leaf": a["leaf"], "off": np.median(np.array(a["offs"]), 0).round(1).tolist(),
                                       "dyaw": float(np.median(a["dyaw"])), "ratio": round(float(np.median(a["ratio"])), 3),
                                       "n": len(a["offs"]), "srcs": a["srcs"], "each": a["each"],
                                       "nordic": a["nordic"]})
    for v in out.values():   # a mod other than Black Marsh & Valenwood first, where one uses the piece (owner, 2026-12-08)
        v.sort(key=lambda p: (all(is_bmv(k) for k in p["srcs"]), -p["n"]))
    del key
    return out


BMV = ("Black Marsh.esm", "Black Marsh North.esp", "Valenwood.esp")


def is_bmv(form: str) -> bool:
    """A form of Black Marsh & Valenwood: its pairings are followed only where no other mod uses the piece."""
    return str(form).split(":", 1)[0] in BMV

_PAIRS: dict = {}


def source_leaf(frame: dict, bases_pairs: dict | None = None) -> dict | None:
    """The leaf this frame's maker set in it, posed as the maker set it: {base, pos, rot, scale, why}. The frame's own
    source leaf, of whatever culture, where the frame was carried from a source that set one in it; else, for a frame
    we added, the maker's choice for its kind (MAKER_CHOICE), else the leaf its sources set in it most."""
    from tools.places import xform
    ps = (bases_pairs if bases_pairs is not None else pairs()).get(frame_key(frame.get("base")))
    if not ps:
        return None
    own = next((p for p in ps if frame.get("src") in p["srcs"]), None)
    if own is None and frame.get("src") and bases_pairs is None:
        own = own_door_of_frame(frame)    # its source's door further back along its way through (a tower's back wall)
    chosen = next((p for p in ps if p["leaf"] == MAKER_CHOICE.get(frame_key(frame.get("base")))), None)
    p = own or chosen or ps[0]
    if own and (own.get("each") or {}).get(frame["src"]):    # its own source's leaf at its own source's pose exactly
        p = dict(own, **own["each"][frame["src"]])
    R = np.asarray(xform.rotation(frame.get("rot") or [0, 0, 0]), float)
    fs = float(frame.get("scale") or 1.0)
    pos = (np.asarray(frame["pos"], float) + R @ (np.asarray(p["off"], float) * fs)).round(3).tolist()
    rot = [0.0, 0.0, round((float(frame["rot"][2]) + p["dyaw"]) % (2 * np.pi), 5)]
    return {"base": p["leaf"], "pos": pos, "rot": rot, "scale": round(fs * p["ratio"], 4),
            "why": ("the frame's own source leaf" if own else "its maker's choice for this frame" if chosen
                    else f"the leaf its sources set in this frame ({p['n']} times)")}


DEEP_NEAR = 360.0     # a door its frame's source sets this far behind the frame's origin, along its way through


def own_door_of_frame(frame: dict, bundles: Path | None = None) -> dict | None:
    """The door the frame's own source sets along the frame's way through, however far back (Black Marsh's tower
    entrance stands its Solitude house door on the dome's wall about 220 behind the arch; the pairing of leaves and
    frames reads only leaves within PAIR_NEAR): a pair row {leaf, off, dyaw, ratio, n, srcs, each}, or None where the
    source sets none (an arch its maker left open)."""
    from tools.places import xform
    hit = _built_index(bundles).get(frame.get("src") or "")
    if not hit:
        return None
    refs, _, _ = _source_space(*hit, bundles)
    sf = next((r for r in refs if r.get("id") == frame["src"]), None)
    if sf is None or frame_key(sf.get("base")) != frame_key(frame.get("base")):
        return None
    R = np.asarray(xform.rotation(sf.get("rot") or [0, 0, 0]), float)
    fs = float(sf.get("scale") or 1.0)
    best = None
    for d in refs:
        if d.get("kind") != "door" or not d.get("pos"):
            continue
        off = (np.asarray(d["pos"], float) - np.asarray(sf["pos"], float)) @ R / fs
        if float(np.linalg.norm(off)) > DEEP_NEAR or abs(off[0]) > 96:
            continue
        if best is None or np.linalg.norm(off) < np.linalg.norm(best[1]):
            best = (d, off)
    if best is None:
        return None
    d, off = best
    one = {"off": off.round(1).tolist(), "dyaw": (float(d["rot"][2]) - float(sf["rot"][2])) % (2 * np.pi),
           "ratio": float(d.get("scale") or 1.0) / fs}
    return {"leaf": d["base"], **one, "n": 1, "srcs": {sf["id"]: d["id"]}, "each": {sf["id"]: one}, "nordic": False}


def maker_src(d: dict, refs: list[dict], bases: dict, bundles: Path | None = None) -> str | None:
    """The source door a leaf put back by its maker stands as: the door its frame's own source sets along the frame's
    way through, where this leaf is that door at its pose (within PAIR_POSE); its findings are then read against that
    source door's own, as a carried door's are."""
    for f in refs:
        if not f.get("src") or not f.get("pos") or f.get("kind") not in BUILT \
                or float(np.linalg.norm(np.subtract(f["pos"][:2], d["pos"][:2]))) > DEEP_NEAR:
            continue
        b = bases.get(f.get("base")) or {}
        if not FRAME_RE.search(f"{b.get('edid') or ''} {b.get('model') or ''}"):
            continue
        own = own_door_of_frame(f, bundles)
        if not own or own["leaf"] != d.get("base"):
            continue
        sl = source_leaf(f)
        if sl and float(np.linalg.norm(np.subtract(sl["pos"], d["pos"]))) <= PAIR_POSE:
            return next(iter(own["srcs"].values()))
    return None

def makers_scale(d: dict, refs: list[dict], bases: dict) -> bool:
    """Whether a leaf stands at its maker's scale: its own source row's (a carried door, a cave mouth), the source door
    its maker sets on its frame's way through (a tower's back wall), or the leaf its frame's maker sets in it. Such a
    door is in scale by definition, however far its maker's size is from a town door's."""
    def near(a, b, tol=0.03):
        return abs(float(a) - float(b)) <= tol
    own = own_leaf(d) if d.get("src") else None
    if own and own["base"] == d.get("base") and near(own["scale"], d.get("scale") or 1.0):
        return True
    if maker_src(d, refs, bases):
        return True
    fr = frame_of(d, refs, bases)
    sl = source_leaf(fr) if fr else None
    if sl and sl["base"] == d.get("base") and near(sl["scale"], d.get("scale") or 1.0):
        return True
    return copies_seat(d, refs, bases) is not None     # held as its building's other copies hold it

def source_scales(base: str | None, bundles: Path | None = None) -> set:
    """Every scale any source sets this base at, rooms too."""
    from tools.places.draft import io
    if "scales" not in _SRC:
        sc: dict = {}
        root = bundles or io.BUNDLES
        for bdir in sorted(root.iterdir()) if root.exists() else []:
            if not bdir.name.startswith("src."):
                continue
            for f in sorted((bdir / "spaces").glob("*/refs.jsonl")):
                for r in io.read_jsonl(f):
                    if r.get("kind") == "door":
                        sc.setdefault(r.get("base"), set()).add(round(float(r.get("scale") or 1.0), 3))
        _SRC["scales"] = sc
    return _SRC["scales"].get(base, set())

# A frame we added (no source leaf of its own) takes the leaf its maker sets in that kind of frame where the maker set
# more than one: Black Marsh's mud dwelling entrance holds its Nordic ruin door ten times and Solitude's house door
# seven; the owner chose Solitude's (2026-12-08).
MAKER_CHOICE = {"Black Marsh.esm:1CE8D6": "Skyrim.esm:0453D8"}


def frame_of(door: dict, refs: list[dict], bases: dict) -> dict | None:
    """The frame a leaf stands in: the frame piece whose sources' leaf would stand nearest this one (within
    FRAME_FIT), else the nearest frame piece within PAIR_NEAR."""
    ps = pairs()
    best = None
    for r in refs:
        if r is door or not r.get("pos") or r.get("kind") not in BUILT or r.get("removed"):
            continue
        b = bases.get(r.get("base")) or {}
        if not FRAME_RE.search(f"{b.get('edid') or ''} {b.get('model') or ''}"):
            continue
        d0 = float(np.linalg.norm(np.subtract(r["pos"], door["pos"])))
        if d0 > PAIR_NEAR + 200:
            continue
        sl = source_leaf(r, ps)
        dd = float(np.linalg.norm(np.subtract(sl["pos"], door["pos"]))) if sl else None
        score = dd if dd is not None and dd <= FRAME_FIT else FRAME_FIT + d0
        if d0 <= PAIR_NEAR or (dd is not None and dd <= FRAME_FIT):
            if best is None or score < best[0]:
                best = (score, r)
    return best[1] if best else None


FRAME_FIT = 96.0


def frame_normal(frame: dict, bases: dict) -> float | None:
    """The yaw (radians) of a frame's way through: its model's thinner horizontal axis (an arch, a doorway or a
    vestibule is walked through along its shallower side), turned with the frame; None when it has no mesh."""
    from tools.places import shape
    b = bases.get(frame.get("base")) or {}
    m = shape.model(b.get("model")) if b.get("model") else None
    if m is None or not m.mesh or not len(m.P):
        return None
    P = np.asarray(m.P, float)
    ext = P.max(0) - P.min(0)
    axis = 0.0 if ext[0] <= ext[1] else np.pi / 2
    return -float((frame.get("rot") or [0, 0, 0])[2]) + axis     # a record's z turn is clockwise (xform.rotation)


def square_to(frame_yaw: float, leaf_normal: float) -> float:
    """The turn (radians, within a quarter turn either way) that sets a leaf's normal along its frame's way through."""
    return float((frame_yaw - leaf_normal + np.pi / 2) % np.pi - np.pi / 2)

def seat_shift(m: dict) -> list[float] | None:
    """The world move [dx, dy, dz] that seats a measured door (and its frame with it) in its building: its foot on
    the floor it is entered from, its plane on the wall face, its middle on the opening's middle; None when there is
    no building to seat it in."""
    if m.get("building") is None or "_pose" not in m:
        return None
    yaw, out = m["_pose"]["yaw"], m["_pose"]["out"]
    du = m.get("open_mid") or 0.0
    dn = -(m.get("plane_off") or 0.0)
    dz = -(m.get("sill") or 0.0)
    c, s = np.cos(yaw), np.sin(yaw)
    return [round(du * c - dn * out * s, 2), round(du * s + dn * out * c, 2), round(dz, 2)]


def limits() -> dict:
    return {"head_over": HEAD_OVER, "sill_max": SILL_MAX, "sunk_max": SUNK_MAX, "person_h": PERSON_H,
            "person_w": PERSON_W, "height": [HEIGHT_MIN, HEIGHT_MAX], "width": [WIDTH_MIN, WIDTH_MAX],
            "headroom_min": HEADROOM_MIN, "cross_in": CROSS_IN, "gap_in": GAP_IN, "proud": PROUD_MAX}


def findings(m: dict, ol: dict | None = None) -> list[str]:
    """The measured door's faults against the limits: `m` its fit to a person and its building (measure), `ol` its
    leaf against its opening (outline)."""
    out = []
    head = max(m["height"], m.get("frame_head") or 0.0)
    # a door mesh that carries its own porch or mouth (taller than any leaf, at its maker's size) is its own eave, its
    # own frame and its own opening: nothing round it is read against its whole outline (OWN_PORCH_KINDS)
    own_porch = m["height"] > HEIGHT_MAX and (m.get("depth") or 0) > PORCH_DEPTH \
        and (m.get("at_source_size") or m.get("own_source_size"))
    if "eave" in m and head - m["eave"] > HEAD_OVER and not own_porch:
        out.append(f"head {head:.0f} above the eave {m['eave']:.0f} by {head - m['eave']:.0f} (limit {HEAD_OVER:.0f})")
    if (m.get("sill") or 0) > SILL_MAX:
        out.append(f"sill {m['sill']:.0f} above the floor (limit {SILL_MAX:.0f})")
    if (m.get("sill") or 0) < -SUNK_MAX:
        out.append(f"sunk: its foot {-m['sill']:.0f} under the floor it is entered from (limit {SUNK_MAX:.0f})")
    fills = ol is not None and not ol.get("thin_air") and (ol.get("gap_in") or 0) <= GAP_IN \
        and (ol.get("cross_in") or 0) <= CROSS_IN and ol.get("gap") is not None
    low = FILLED_MIN if fills else HEIGHT_MIN     # a leaf that fills the frame its house ships is held to the frame
    if m.get("at_source_size"):   # a leaf at the size its sources ship it (a Xanmeer's or a keep's great door)
        low, high = 0.0, 1e9
    else:
        high = HEIGHT_MAX
    if m["height"] < low or m["height"] > high:
        out.append(f"door {m['height']:.0f} tall for a person {PERSON_H:.0f} tall (Skyrim's doors: {HEIGHT_MIN:.0f} to "
                   f"{HEIGHT_MAX:.0f})")
    if not m.get("at_source_size") and (m["width"] < WIDTH_MIN or m["width"] > WIDTH_MAX):
        out.append(f"door {m['width']:.0f} wide (Skyrim's doors: {WIDTH_MIN:.0f} to {WIDTH_MAX:.0f})")
    if "headroom" in m and m["headroom"] < HEADROOM_MIN:
        out.append(f"headroom {m['headroom']:.0f} on the way in, under a person's {PERSON_H:.0f} "
                   f"(limit {HEADROOM_MIN:.0f})")
    if ol is None:
        return out
    if ol.get("thin_air"):
        out.append(f"in thin air: no frame or wall round the leaf ({ol['gap']} open cells round it)")
    elif (ol.get("gap_in") or 0) > GAP_IN and ol["gap"] >= GAP_CELLS:
        out.append(f"smaller than its opening: open {ol['gap_in']:.0f} out from the leaf ({ol.get('gap_at')}; "
                   f"leaf {ol['leaf_w']:.0f} by {ol['leaf_h']:.0f}, opening {ol.get('open_w')} by {ol.get('open_h')}; "
                   f"limit {GAP_IN:.0f})")
    if (ol.get("cross_in") or 0) > CROSS_IN and ol["cross"] >= CROSS_CELLS:
        out.append(f"crosses its frame: {ol['cross_in']:.0f} in from the leaf's edge ({ol.get('cross_at')}; "
                   f"leaf {ol['leaf_w']:.0f} by {ol['leaf_h']:.0f}; limit {CROSS_IN:.0f})")
    if (ol.get("proud") or 0) > PROUD_MAX:
        out.append(f"proud of its wall: its face {ol['proud']:.0f} out from the wall round it (limit {PROUD_MAX:.0f})")
    if ol.get("ground_in"):
        out.append(f"ground in its opening: the ground rises {ol['ground_in']:.0f} up the leaf ({ol.get('ground_at')})")
    if ol.get("no_room"):
        out.append(f"no standing room before it: {ol['no_room']}")
    if own_porch:
        out = [f for f in out if f.split()[0] not in OWN_PORCH_KINDS]
    if m["height"] > HEIGHT_MAX and m.get("great_at_source_size"):
        # a great door (a Xanmeer's, a keep's) at a size its sources set it: its size, its head against an eave and the
        # portal its own mesh carries are its maker's, never a finding
        out = [f for f in out if f.split()[0] not in GREAT_KINDS]
    return out


def doors_of(refs: list[dict]) -> list[dict]:
    """Every door leaf of a space a player opens: a door ref with a model (never a teleport marker)."""
    return [r for r in refs if r.get("kind") == "door" and r.get("pos") and not r.get("removed")]


def load_doors(refs: list[dict]) -> list[dict]:
    """The outside load doors: a door ref that leads into a room."""
    return [r for r in refs if r.get("door") and (r["door"].get("to_space") or "exterior") != "exterior"]


def with_catalogue(refs: list[dict], bases: dict) -> dict:
    """The bases with any a ref places that the place's own lack (a piece added by hand from another source) read
    from the catalogue, so its mesh is measured."""
    want = {r.get("base") for r in refs if r.get("base")} - set(bases)
    if not want:
        return bases
    from tools.places.draft import io
    try:
        return {**io.catalogue_bases(want), **bases}
    except OSError:
        return bases


AS_SOURCE = 16.0      # a reading within this of the source's own for the same door is the source's arrangement


def _src_index(bundles: Path | None = None) -> dict:
    """Every source bundle's door refs by id: (bundle, space)."""
    from tools.places.draft import io
    if "ix" not in _SRC:
        from tools.places.draft import rowcache
        _SRC["ix"] = rowcache.cached("doors-src-index", lambda: _src_index_build(bundles), args=[str(bundles or io.BUNDLES)],
                                     pickled=True)
    return _SRC["ix"]


def _src_index_build(bundles: Path | None = None) -> dict:
    from tools.places.draft import io
    ix = {}
    root = bundles or io.BUNDLES
    for bdir in sorted(root.iterdir()) if root.exists() else []:
        if not bdir.name.startswith("src."):
            continue
        for f in sorted((bdir / "spaces").glob("*/refs.jsonl")):
            for r in io.read_jsonl(f):
                if r.get("kind") == "door" and r.get("id"):
                    ix.setdefault(r["id"], (bdir.name, f.parent.name))
    return ix


_SRC: dict = {}


def _built_index(bundles: Path | None = None) -> dict:
    """Every source bundle's built pieces (a frame, a wall) by id: (bundle, space)."""
    from tools.places.draft import io
    if "bx" not in _SRC:
        from tools.places.draft import rowcache
        _SRC["bx"] = rowcache.cached("doors-built-index", lambda: _built_index_build(bundles),
                                     args=[str(bundles or io.BUNDLES)], pickled=True)
    return _SRC["bx"]


def _built_index_build(bundles: Path | None = None) -> dict:
    from tools.places.draft import io
    ix = {}
    root = bundles or io.BUNDLES
    for bdir in sorted(root.iterdir()) if root.exists() else []:
        if not bdir.name.startswith("src."):
            continue
        for f in sorted((bdir / "spaces").glob("*/refs.jsonl")):
            for r in io.read_jsonl(f):
                if r.get("kind") in BUILT and r.get("id"):
                    ix.setdefault(r["id"], (bdir.name, f.parent.name))
    return ix


_SRC_SPACE: dict = {}
SRC_KEPT = 8   # source spaces held at once: each holds its bundle's bases and ground, and a check reads ~90 sources


def _source_space(bid: str, space: str, bundles: Path | None):
    """A source space's refs, bases and ground (exterior), the last SRC_KEPT read held: holding every source a place's
    doors were carried from (Helstrom: ~90 bundles, ~70 grounds) held them all to the end of the draft check."""
    from tools.places.draft import io
    key = (bid, space, str(bundles or io.BUNDLES))
    if key in _SRC_SPACE:
        _SRC_SPACE[key] = _SRC_SPACE.pop(key)
        return _SRC_SPACE[key]
    b = io.peek(bid, bundles or io.BUNDLES)
    refs = b.spaces[space].refs if space in b.spaces else []
    g = None
    if space == "exterior":
        try:
            g = b.ground
        except Exception:  # noqa: BLE001 - a bundle with no ground is measured on its pieces alone
            g = None
    _SRC_SPACE[key] = (refs, with_catalogue(refs, b.bases), g)
    while len(_SRC_SPACE) > SRC_KEPT:
        _SRC_SPACE.pop(next(iter(_SRC_SPACE)))
    return _SRC_SPACE[key]


def source_reading(door: dict, bundles: Path | None = None, out: float | None = None) -> tuple[dict | None, dict | None]:
    """The same leaf read where its source place stands it, among the source's own pieces, from the same side of the
    leaf as ours is read (`out`): (measure, outline), or (None, None) when it was not carried from a source or its
    source sets another leaf there."""
    hit = _src_index(bundles).get(door.get("src") or "")
    if not hit:
        return None, None
    refs, bases, g = _source_space(*hit, bundles)
    sd = next((r for r in refs if r.get("id") == door["src"]), None)
    if sd is None or sd.get("base") != door.get("base"):
        return None, None
    sm = measure(sd, refs, bases, g, out if out is not None else entered_from(sd, refs, bases, g, hit[1]))
    return sm, (outline(sd, refs, bases, g, sm["_pose"]["out"]) if sm else None)


def own_leaf(d: dict, bundles: Path | None = None) -> dict | None:
    """The leaf the door's own source row carries (a room's inner door, a ship's hatch, a Xanmeer's door): {base,
    scale, why, keeps_pose}; None for a door with no source row, or one already its source's."""
    hit = _src_index(bundles).get(d.get("src") or d.get("id") or "")
    if not hit:
        return None
    refs, _, _ = _source_space(*hit, bundles)
    sd = next((r for r in refs if r.get("id") == (d.get("src") or d.get("id"))), None)
    if sd is None:
        return None
    return {"base": sd["base"], "scale": float(sd.get("scale") or 1.0), "keeps_pose": True,
            "src_pos": list(sd["pos"]), "src_rot": list(sd.get("rot") or [0, 0, 0]),
            "why": "the door's own source leaf"}

def as_source(finding: str, m: dict, ol: dict | None, sm: dict | None, sol: dict | None, size: float = 1.0) -> bool:
    """A finding the source's own leaf shows the same where the source stands it (its reading within AS_SOURCE of
    ours): the building's door as it ships, never ours to cure."""
    if sm is None:
        return False
    k = finding.split()[0]
    pairs_ = {"head": lambda x, o: max(x["height"], x.get("frame_head") or 0) - x.get("eave", 1e9),
              "sill": lambda x, o: x.get("sill") or 0, "sunk:": lambda x, o: -(x.get("sill") or 0),
              "door": lambda x, o: 0.0, "headroom": lambda x, o: -(x.get("headroom") or 1e9),
              "crosses": lambda x, o: (o or {}).get("cross_in") or 0, "smaller": lambda x, o: (o or {}).get("gap_in") or 0,
              "proud": lambda x, o: (o or {}).get("proud") or 0, "in": lambda x, o: (o or {}).get("gap") or 0,
              "ground": lambda x, o: (o or {}).get("ground_in") or 0, "no": lambda x, o: 1.0 if (o or {}).get("no_room") else 0.0}
    f = pairs_.get(k)
    if f is None:
        return False
    if k == "in":
        return bool((sol or {}).get("thin_air"))
    if k in ("sunk:", "sill") and sm.get("sill") is None:
        return True     # the source reads no floor at its sill (its plinth over open land): its own pose is the measure
    # the source's reading at our size: a maker's leaf set at another scale than its source's keeps its proportions
    return float(f(m, ol)) - size * float(f(sm, sol)) <= AS_SOURCE


NARROW_MAX = 2 * GAP_IN   # a leaf this much narrower than the opening it stands in, wall to wall at its middle height
FOOT_FLOAT = 16.0         # an entrance's or frame's foot this far over the ground round the door
FOOT_STEP = 64.0          # an entrance on its own plinth: the plinth's edge over the ground, a step up
FOOT_DECK = 120.0         # higher than this it stands on a deck or stilts, whose own floor is read as its sill


def player_sees(d: dict, refs: list[dict], bases: dict, m: dict, ground=None) -> list[str]:
    """What a player sees wrong at a door from the street, whoever set it so (the maker's own arrangement included,
    never excused as the source's): a leaf narrower than its opening, wall to wall at its middle height; the foot of
    the entrance or frame it stands in standing over our ground, the ground showing under its edge (a frame on a deck
    or stilts stands on their floor, not the ground). Read outside, where `ground` is given."""
    out = []
    if ground is not None and m.get("open_w") and m["open_w"] - m["width"] > NARROW_MAX:
        out.append(f"narrower than its opening: the leaf {m['width']:.0f} wide in an opening {m['open_w']:.0f} wide "
                   f"(limit {NARROW_MAX:.0f} narrower)")
    if ground is None:
        return out
    fr = frame_of(d, refs, bases) or entrance_seat(d, refs, bases)
    got = _pose_pts(fr, bases.get(fr.get("base")) or {}) if fr else None
    if got is not None and len(got[0]):
        F = got[0]
        foot = F[F[:, 2] < float(F[:, 2].min()) + 8.0]
        arr = (d.get("door") or {}).get("arrival")
        if arr:     # the foot a player sees: the entrance's face on the side the door is walked up to
            v = np.subtract(arr[:2], d["pos"][:2])
            front = (foot[:, :2] - np.asarray(d["pos"][:2], float)) @ v > 0
            foot = foot[front] if front.any() else foot
        # the floor under each foot: the ground, or a built floor over it (a tower's plinth, a deck) the foot stands on
        under = []
        for r in refs:
            if r is fr or r is d or r.get("kind") not in BUILT or not r.get("pos") or r.get("removed"):
                continue
            if np.hypot(r["pos"][0] - fr["pos"][0], r["pos"][1] - fr["pos"][1]) > NEAR:
                continue
            g2 = _pose_pts(r, bases.get(r.get("base")) or {})
            if g2 is not None and g2[1] is not None and len(g2[0]):
                up = g2[1][:, 2] > 0.7
                under.append(g2[0][up])
        U = np.concatenate(under) if under else np.zeros((0, 3))
        over = []
        for p in foot[:: max(1, len(foot) // 64)]:
            h = ground.height(float(p[0]), float(p[1]))
            if h is None:
                continue
            if len(U):
                k = (np.hypot(U[:, 0] - p[0], U[:, 1] - p[1]) <= 24) & (U[:, 2] <= p[2] + 4) & (U[:, 2] > h)
                if k.any():
                    h = float(U[k, 2].max())
            over.append(float(p[2]) - h)
        # an entrance carrying its own floor at its foot (a dome tower's plinth) stands on it as on a step: its edge
        # over the ground is the step's height, as Skyrim's stone plinths stand, up to FOOT_STEP
        Nf = got[1]
        bottom = float(F[:, 2].min())
        plinth = Nf is not None and bool(((Nf[:, 2] > 0.7) & (F[:, 2] < bottom + 80) & (F[:, 2] > bottom + 4)).sum() > 32)
        limit = FOOT_STEP if plinth else FOOT_FLOAT
        if over and limit < float(np.median(over)) <= FOOT_DECK:
            out.append(f"foot over the ground: its {(bases.get(fr.get('base')) or {}).get('edid') or 'frame'} stands "
                       f"{float(np.median(over)):.0f} over the ground round the door (limit {limit:.0f})")
    return out


def entered_from(d: dict, refs: list[dict], bases: dict, ground=None, space: str = "exterior") -> float | None:
    """In a room, the side of a door it is entered from: the side with a floor at its foot (the smaller step to the
    floor in front, then the more headroom), as one stands at a door to open it (+1 along the leaf's n as measure
    reads it); None outside, or where its row gives its arrival."""
    if space == "exterior" or (d.get("door") or {}).get("arrival"):
        return None
    best = None
    for side in (1.0, -1.0):
        m = measure(d, refs, bases, ground, side)
        if m is None:
            return None
        key = (abs(m["sill"]) if m.get("sill") is not None else 1e9, -(m.get("headroom") or 0.0))
        if best is None or key < best[0]:
            best = (key, side)
    return best[1]


def at_source_size(d: dict) -> bool:
    """Whether a leaf stands at the one scale its sources place its base at (a monumental door its source ships at
    that size is held to its source, never to a town door's range)."""
    from tools.places.draft import scales
    try:
        s = scales.source_scale(d.get("base"))
    except OSError:
        return False
    return s is not None and abs(float(d.get("scale") or 1.0) - float(s)) <= 0.02

def read(d: dict, refs: list[dict], bases: dict, ground=None, bundles: Path | None = None,
         space: str = "exterior") -> dict | None:
    """One door read whole: its measure, its outline, the source's reading of the same leaf and its findings. In a
    room, the side it is entered from is the side the room's things stand on. A hatch in a floor and the ladder up to
    one are read as Skyrim sets them (blocks.md, A room below a hatch), never as a door in a wall."""
    kind = below_kind(d, bases)
    if kind:
        return read_below(d, refs, bases, kind)
    out = entered_from(d, refs, bases, ground, space)
    m = measure(d, refs, bases, ground, out)
    if m is None:
        return None
    m["at_source_size"] = at_source_size(d)
    m["great_at_source_size"] = any(abs(float(d.get("scale") or 1.0) - s_) <= 0.03 for s_ in source_scales(d.get("base")))
    own = own_leaf(d, bundles) if d.get("src") else None
    m["own_source_size"] = bool(own and own["base"] == d.get("base")
                                and abs(own["scale"] - float(d.get("scale") or 1.0)) <= 0.02)
    ol = outline(d, refs, bases, ground, m["_pose"]["out"])
    ms = d.get("src") or maker_src(d, refs, bases, bundles)
    sm, sol = source_reading(dict(d, src=ms), bundles, m["_pose"]["out"]) if ms else (None, None)
    got = findings(m, ol) + player_sees(d, refs, bases, m, ground if space == "exterior" else None)
    pair = paired_with(d, refs, bases)
    k = m["height"] / sm["height"] if sm and sm.get("height") else 1.0
    # the ground is ours, never the source's: a leaf hanging over our ground (a sill) is ours to cure however the
    # source stood it on its own; a foot under the ground is the maker's where its entrance buries it
    ours = ("sill",) if space == "exterior" and ground is not None else ()
    # a leaf's top crossing the arch it stands in is seen however its maker set it: the source's own reading never
    # excuses it (a frame's own leaf at the frame's origin, shipped so, fits by construction)
    ours += ("crosses",) if " head " in " ".join(f for f in got if f.startswith("crosses")) and not shipped(d, bundles) \
        and space == "exterior" and odd_in_model(d, refs, bases) else ()
    kept = [f for f in got if f.split()[0] in ours
            or (not as_source(f, m, ol, sm, sol, k) and not (pair and f.split()[0] in OUTLINE_KINDS))]
    return {"m": m, "ol": ol, "findings": kept, "as_source": [f for f in got if f not in kept], "pair": pair}


# a hatch by name: a word "hatch" or "trap door", or "Hatch" ending a CamelCase name ("ARGGidHatch", the city kit's);
# never the "hatch" of a "ThatchHut"
HATCH_RE = re.compile(r"(?i:trap ?door)|(?<![A-Za-z])(?i:hatch)(?![a-z])|(?<=[a-z0-9_])(?:Hatch|Lid)(?![a-z])")
LADDER_RE = re.compile(r"ladder", re.I)
HATCH_PROUD = 12.0     # a hatch's top over the floor round it (Skyrim's stand 3 to 8 over theirs)
LADDER_HEAD = 40.0     # the gap from a ladder's hatch to the ceiling over it


def below_kind(d: dict, bases: dict) -> str | None:
    """'ladder' for a load door that is a ladder up to a ceiling hatch (TrapdoorLadder01), 'hatch' for a trapdoor lying
    flat in a floor as posed (its real mesh under 30 units tall), else None."""
    e = str((bases.get(d.get("base")) or {}).get("edid") or "")
    if LADDER_RE.search(e):
        return "ladder"
    if HATCH_RE.search(e):
        got = _pose_pts(d, bases.get(d.get("base")) or {})
        if got is not None and float(np.ptp(got[0][:, 2])) < 30.0:     # lying flat as posed, by its real mesh
            return "hatch"
        if got is not None and float(np.ptp(got[0][:, 2])) >= 150.0:   # a trapdoor on its ladder (FarmBTrapdoor01)
            return "ladder"
    return None


def read_below(d: dict, refs: list[dict], bases: dict, kind: str) -> dict | None:
    """A hatch: its top against the floor it is laid in (flush or a few units proud, never sunk or standing up). A
    ladder: its foot on the floor and its hatch at the ceiling over it."""
    me = _pose_pts(d, bases.get(d.get("base")) or {})
    if me is None:
        return None
    lo, hi = me[0].min(0), me[0].max(0)
    floor = ceil = None
    o = np.asarray(d["pos"][:2], float)
    for r in refs:
        if r is d or r.get("id") == d.get("id") or not r.get("pos"):
            continue
        b = bases.get(r.get("base")) or {}
        if np.hypot(*(np.asarray(r["pos"][:2], float) - o)) > 300.0 + _reach(r, b):
            continue
        got = _pose_pts(r, b)
        if got is None or got[1] is None:
            continue
        Q, N = got
        inside = (Q[:, 0] >= lo[0]) & (Q[:, 0] <= hi[0]) & (Q[:, 1] >= lo[1]) & (Q[:, 1] <= hi[1])
        # a hatch's floor is the face it is laid in; a ladder's, the face its foot stands on (never a rock or a wall's
        # ledge risen beside its rungs higher up)
        top_z = hi[2] + 4 if kind == "hatch" else lo[2] + 60
        up = inside & (N[:, 2] > 0.7) & (Q[:, 2] <= top_z) & (Q[:, 2] >= lo[2] - 200)
        if up.any():
            floor = max(floor if floor is not None else -1e9, float(Q[up, 2].max()))
        dn = inside & (np.abs(N[:, 2]) > 0.5) & (Q[:, 2] >= hi[2] - 60)     # a dome's shell may face either way
        if dn.any():
            ceil = min(ceil if ceil is not None else 1e9, float(Q[dn, 2].min()))
    found = []
    if floor is None:
        found.append(f"{kind} over no floor")
    elif kind == "hatch":
        if hi[2] - floor > HATCH_PROUD:
            found.append(f"hatch {hi[2] - floor:.0f} proud of the floor it is laid in (limit {HATCH_PROUD:.0f})")
        if hi[2] < floor - 2:
            found.append(f"hatch sunk {floor - hi[2]:.0f} under the floor it is laid in")
    else:
        if abs(lo[2] - floor) > 12:
            found.append(f"ladder's foot {lo[2] - floor:.0f} off the floor")
        if ceil is None:
            found.append("ladder's hatch stands under no ceiling")
        elif ceil - hi[2] > LADDER_HEAD:
            found.append(f"ladder's hatch {ceil - hi[2]:.0f} under the ceiling (limit {LADDER_HEAD:.0f})")
    m = {"door": d.get("id"), "kind": kind, "floor": floor, "ceiling": ceil, "top": float(hi[2]), "foot": float(lo[2])}
    if d.get("src"):          # a carried hatch or ladder stands where its maker set it: its reading is the maker's
        return {"m": m, "ol": None, "findings": [], "as_source": found, "pair": None}
    return {"m": m, "ol": None, "findings": found, "as_source": [], "pair": None}


# a door mesh that is its own porch or cave mouth: its size, its outline against what stands round it and its head
# against an eave are its maker's, never a doorway's
GREAT_KINDS = {"door", "head", "in", "proud"}
PORCH_DEPTH = 160.0    # a leaf, however great, is a slab (a Xanmeer great door 75); a mesh this deep front to back carries its porch or mouth
OWN_PORCH_KINDS = {"crosses", "smaller", "in", "proud", "head", "door"}


# a leaf against its own frame (its outline, its face, its foot on the frame's sill, its size): a shipped pair fits by
# construction; the frame's own seating (ground in the doorway, standing room, headroom) is still read
OUTLINE_KINDS = {"crosses", "smaller", "in", "proud", "sill", "sunk:", "door"}
CO_ORIGIN = 2.0       # a leaf this near its frame's origin, turned with it, at its scale: modelled as one pair
HOST_RE = re.compile(r"frame|doorway|entrance|cage|jail|partition|door", re.I)   # a piece made to hold a leaf
PAIR_POSE = 8.0       # a leaf this near where its sources set it in its frame (their offset, turn and ratio)


def paired_with(d: dict, refs: list[dict], bases: dict) -> str | None:
    """The built piece a leaf ships with as a pair, or None. A kit models some leaves to share their frame's origin
    and turn (125 of the 1,907 source doors: Redoran door frames, Imperial jail doors and frames, Riften partitions,
    Skyrim's cage doors and cages); a frame's sources set others at one offset, turn and scale ratio (`pairs()`). A
    leaf standing so in its frame fits it by construction, and its outline against the frame is not read as a fault."""
    ps = None
    for r in refs:
        if r is d or not r.get("pos") or r.get("kind") not in BUILT_AROUND or r.get("removed"):
            continue
        dist = float(np.linalg.norm(np.subtract(r["pos"], d["pos"])))
        if dist > PAIR_NEAR + 200:
            continue
        dyaw = abs((float((r.get("rot") or [0, 0, 0])[2]) - float((d.get("rot") or [0, 0, 0])[2]) + np.pi)
                   % (2 * np.pi) - np.pi)
        same_scale = abs(float(r.get("scale") or 1) - float(d.get("scale") or 1)) <= 0.02
        b = bases.get(r.get("base")) or {}
        if dist <= CO_ORIGIN and dyaw <= 0.02 and same_scale and HOST_RE.search(f"{b.get('edid') or ''} {b.get('model') or ''}"):
            return r["id"]
        if ps is None:
            ps = pairs()
        for p in ps.get(frame_key(r.get("base")), []):
            if p["leaf"] != d.get("base"):
                continue
            want = source_leaf(r, {frame_key(r.get("base")): [p]})
            if want and float(np.linalg.norm(np.subtract(want["pos"], d["pos"]))) <= PAIR_POSE \
                    and abs((want["rot"][2] - float(d["rot"][2]) + np.pi) % (2 * np.pi) - np.pi) <= 0.035 \
                    and abs(want["scale"] - float(d.get("scale") or 1)) <= 0.03:
                return r["id"]
    return None


def faults(refs: list[dict], bases: dict, ground=None, bundles: Path | None = None, space: str = "exterior",
           frames: bool = True) -> list[str]:
    """The one door rule (place-doors; owner, 2026-12-09: doors as designed): every door is its building's source door,
    the same base at the same scale, place and turn against its building as its source placement set it, or, where
    that placement left the building closed, as one of its maker's own placements of the same building model sets it;
    and no building its maker made with a door stands closed. What makes a door work (its pair, its arrival, its
    lock and its link to the walking mesh) is checked apart; no fit of ours against the opening is judged."""
    bases = with_catalogue(refs, bases)
    out = []
    for d in doors_of(refs):
        f = seat_fault(d, refs, bases, bundles)
        if f:
            name = (bases.get(d.get("base")) or {}).get("edid") or d.get("base")
            to = (d.get("door") or {}).get("to_space") or "-"
            out.append(f"door {d['id']} ({name} in {space} to {to}): {f}")
    out += closed_buildings(refs, bases, space, bundles)
    if space == "exterior" and ground is not None:
        out += steep_ways_out(refs, ground)
    if space == "exterior":
        doors_, solid = [r for r in refs if r.get("kind") == "door"], [r for r in refs if r.get("kind") in BUILT]
        out += _kept_outside("draft-hidden-leaves", lambda: hidden_leaves(refs, bases, ground), doors_ + solid, bases, ground)
    if frames:
        out += empty_frames(refs, bases, space)
    return out


STEP_RISE = 32.0     # a step: the most the ground may climb in one metre (70 units) of a door's way out
WAY_RISE = 64.0      # and in its first 3 m: two steps, a graded way's even slope
WAY_OUT = 210.0      # the first 3 m out from a door's arrival, along the way from the door to it
WAY_WIDTH = 80.0     # read either side of the way's middle as well


EYE = 110.0          # the crosshair's height over a standing player's feet
SWUM = 120.0         # a swimmer's eye this far off a drowned leaf's face


def _kept_outside(name: str, fn, refs: list[dict], bases: dict, ground, *said) -> list[str]:
    """An outdoor rule's answer kept by the rows, bases, meshes and ground it reads (piecekeep.answer): a change in a room asks it
    nothing. Only inside the draft check (`piecekeep.kept`)."""
    from tools.places.look import piecekeep
    if not piecekeep.ON[0]:
        return fn()
    known = {b: bases.get(b) or {} for b in sorted({r["base"] for r in refs if r.get("base")})}
    return piecekeep.answer(name, fn, refs, known, *said, piecekeep.ground_about(ground, refs), models=[b.get("model") for b in known.values()])


def hidden_leaves(refs: list[dict], bases: dict, ground=None) -> list[str]:
    """Every outside load door whose leaf the crosshair cannot reach from its own approach: the line from the eye over
    its arrival to the middle of the leaf passes through another piece's real triangles (a pillar, a wall, a beam), so
    the game gives no prompt and the door cannot be opened. A door under the water is swum to (`ground.swum_to`) and
    its arrival is its way out at the surface: its leaf is read from SWUM off either face of it, and hidden only when
    neither sees it."""
    from tools.places import signhang
    out = []
    solid = [r for r in refs if r.get("kind") in BUILT and r.get("pos") and not r.get("removed")]
    for d in refs:
        a = (d.get("door") or {}).get("arrival")
        if d.get("kind") != "door" or d.get("removed") or not a or not d.get("pos"):
            continue
        got = _pose_pts(d, bases.get(d.get("base")) or {})
        if got is None or not len(got[0]):
            continue
        mid = got[0].mean(0)
        if ground is not None and ground.swum_to(d["pos"]):
            pts = np.asarray(got[0], float)
            n = np.linalg.svd(pts - mid, full_matrices=False)[2][2]     # the leaf's thin way: out of its face
            half = float(np.abs((pts - mid) @ n).max())
            eyes, off = [mid + n * SWUM, mid - n * SWUM], half + 6.0
        else:
            eyes, off = [np.asarray(a, float) + np.array([0.0, 0.0, EYE])], 6.0
        near = [(r, T) for r in solid if r is not d
                and float(np.linalg.norm(np.subtract(r["pos"][:2], d["pos"][:2]))) <= 1500
                and (T := signhang._mesh(r, bases)) is not None]
        tips = [mid + (eye - mid) / max(float(np.linalg.norm(eye - mid)), 1e-6) * off for eye in eyes]
        shut = [next((r for r, T in near if signhang._seg_hits(eye, tip, T)), None) for eye, tip in zip(eyes, tips)]
        if all(r is not None for r in shut):
            for r in shut[:1]:
                name = (bases.get(r.get("base")) or {}).get("edid") or r.get("base")
                out.append(f"door {d['id']}: its leaf is hidden from its approach behind {r['id']} ({name}): the "
                           f"crosshair cannot reach it from its arrival, so the game gives no prompt")
                break
    return out


def steep_ways_out(refs: list[dict], ground) -> list[str]:
    """Every outside load door whose way out climbs more than a step in a metre, or more than two steps in all, within
    its first 3 m: the ground in front of the arrival, along the line from the door through it, read at its middle
    and either side."""
    out = []
    for d in refs:
        a = (d.get("door") or {}).get("arrival")
        if d.get("kind") != "door" or d.get("removed") or not a or not d.get("pos"):
            continue
        v = np.subtract(a[:2], d["pos"][:2])
        if float(np.linalg.norm(v)) < 1:
            continue
        v = v / np.linalg.norm(v)
        s = np.array([-v[1], v[0]])
        under = ground.height(float(a[0]), float(a[1]))
        if under is None or a[2] - under > WAY_RISE:
            continue      # its arrival stands on a deck, a stair or a platform: the way out is that floor, not the land
        hs = []
        for t in np.arange(0.0, WAY_OUT + 1, 35.0):
            got = [ground.height(*(np.asarray(a[:2]) + v * t + s * w)) for w in (-WAY_WIDTH, 0.0, WAY_WIDTH)]
            got = [h for h in got if h is not None]
            hs.append(max(got) if got else None)
        known = [h for h in hs if h is not None]
        worst = max((hs[i + 2] - hs[i] for i in range(len(hs) - 2) if hs[i] is not None and hs[i + 2] is not None),
                    default=0.0)
        rise = (max(known) - known[0]) if known else 0.0
        if worst > STEP_RISE or rise > WAY_RISE:
            out.append(f"door {d['id']}: its way out climbs {rise:.0f} in its first 3 m, {worst:.0f} in its steepest "
                       f"metre (at most {WAY_RISE:.0f}, and a step of {STEP_RISE:.0f} in a metre): seat the building at the height its approach gives, or grade the way "
                       f"(`look land <x,y> <x,y> --grade`), never a heap at the door")
    return out


def closed_buildings(refs: list[dict], bases: dict, space: str = "exterior", bundles: Path | None = None) -> list[str]:
    """Every carried building whose source placement hung a door in it and has nothing at that door's seat: closed
    and unenterable. A door whose room was not carried stays shut: its maker's non-load twin, or the maker's static of
    the leaf, at its seat, never taken out."""
    if not any(r.get("kind") in BUILT and r.get("src") and not r.get("removed") for r in refs):
        return []          # no carried building here (a kit's room): no maker's placement to read
    withdoor = {p["frame"]: p for v in maker_placements(bundles).values() for p in v}
    held = {id(b) for b in (door_building(d, refs, bases) for d in doors_of(refs)) if b is not None}
    out = []
    for r in refs:
        if r.get("kind") in BUILT and not r.get("removed") and r.get("pos") and r.get("src") in withdoor \
                and id(r) not in held:
            p = withdoor[r["src"]]
            from tools.places import xform
            at = np.asarray(r["pos"]) + np.asarray(xform.rotation(r.get("rot") or [0, 0, 0]), float) @ (
                np.asarray(p["rel"]) * float(r.get("scale") or 1.0))
            if any(x is not r and x.get("pos") and not x.get("removed")
                   and float(np.linalg.norm(np.subtract(x["pos"], at))) <= SEAT_POS for x in refs):
                continue    # its maker's leaf, or the maker's static of it, stands at its seat
            name = (bases.get(r.get("base")) or {}).get("edid") or r.get("base")
            out.append(f"building {r['id']} ({name} in {space}): closed: its source placement hangs {p['leaf']} in it "
                       f"and no door stands in it here: carry that door at its source seat (barred where its room is "
                       f"not carried)")
    return out


SEAT_POS = 4.0      # a door this near its source seat, in its building's units
SEAT_TURN = 0.02    # turned this near it (radians)
SEAT_SCALE = 0.02   # at this near its source scale ratio


def maker_placements(bundles: Path | None = None) -> dict:
    """{building model path: [placement]} for every source placement of a building with its door: the door's base and
    its place, turn and scale ratio in the building's own axes, the source refs named (`frame`, `leaf`)."""
    if _PLACEMENTS.get(bundles) is not None:
        return _PLACEMENTS[bundles]
    from tools.places.draft import rowcache   # every source bundle read: kept on disk by what it read, shared by lanes
    _PLACEMENTS[bundles] = rowcache.cached("doors-maker-placements", lambda: _maker_placements(bundles),
                                           args=str(bundles or ""))
    return _PLACEMENTS[bundles]


def _maker_placements(bundles: Path | None) -> dict:
    from tools.places import xform
    out: dict = {}
    for _, lst in pairs(bundles).items():
        for p in lst:
            for fs, ls in p["srcs"].items():
                hit = _built_index(bundles).get(fs)
                if not hit:
                    continue
                sr, sb, _ = _source_space(*hit, bundles)
                f = next((r for r in sr if r.get("id") == fs), None)
                d = next((r for r in sr if r.get("id") == ls), None)
                if not f or not d:
                    continue
                R = np.asarray(xform.rotation(f.get("rot") or [0, 0, 0]), float)
                sc = float(f.get("scale") or 1.0)
                model = str((sb.get(f.get("base")) or {}).get("model") or "").lower()
                out.setdefault(model, []).append({
                    "frame": fs, "leaf": ls, "base": d.get("base"),
                    "rel": (R.T @ np.subtract(d["pos"], f["pos"]) / sc).tolist(),
                    "turn": float((d.get("rot") or [0, 0, 0])[2]) - float((f.get("rot") or [0, 0, 0])[2]),
                    "ratio": float(d.get("scale") or 1.0) / sc})
    return out


_PLACEMENTS: dict = {}


def door_building(d: dict, refs: list[dict], bases: dict) -> dict | None:
    """The piece whose opening the leaf stands in: a piece sharing the door's origin (a kit's snap), else of the frame
    and entrance pieces within ENTRANCE_REACH, the one
    whose real triangles stand on both sides of the leaf across its width at its middle height, nearest first; None
    where none does."""
    for r in refs:     # a kit's door and frame share one origin (Skyrim's cages and jail doors, Baan Malur's SOMR frames)
        if r is not d and r.get("pos") and r.get("kind") in BUILT and not r.get("removed") \
                and float(np.linalg.norm(np.subtract(r["pos"], d["pos"]))) < 0.5:
            return r
    D = _pose_pts(d, bases.get(d.get("base")) or {})
    if D is None:
        return None
    P = D[0]
    c = P.mean(0)
    span = P[:, :2] - c[:2]
    w, v = np.linalg.eigh(np.cov(span.T)) if len(P) > 2 else (None, None)
    across = v[:, -1] if v is not None else np.array([1.0, 0.0])
    zlo, zhi = float(P[:, 2].min()), float(P[:, 2].max())
    mid = (zlo + zhi) / 2
    half = float(np.abs(span @ across).max())
    found = []
    for r in refs:
        if r is d or not r.get("pos") or r.get("kind") not in BUILT or r.get("removed"):
            continue
        b = bases.get(r.get("base")) or {}
        if not FRAME_RE.search(f"{b.get('edid') or ''} {b.get('model') or ''}"):
            continue
        dist = float(np.hypot(r["pos"][0] - c[0], r["pos"][1] - c[1]))
        if dist > ENTRANCE_REACH:
            continue
        g = _pose_pts(r, b)
        if g is None or not len(g[0]):
            continue
        F = g[0]
        band = np.abs(F[:, 2] - mid) < (zhi - zlo) / 4
        a = (F[band, :2] - c[:2]) @ across
        if (a < -half * 0.6).any() and (a > half * 0.6).any():
            found.append((dist, r))
    if found:
        return min(found, key=lambda t: t[0])[1]
    return paired_building(d, refs, bases)


PAIRED_REACH = 2500.0   # a building this near a door, whose maker hangs this door on it at this seat, is its building


def paired_building(d: dict, refs: list[dict], bases: dict, bundles: Path | None = None) -> dict | None:
    """A building with no frame round the leaf (a longhouse, a temple whose door stands at its stair's foot) whose
    maker hangs this very door on it at this very seat in one of its placements; None where none does."""
    places = door_placements(str(d.get("base")), bundles)
    near = sorted((r for r in refs if r is not d and r.get("pos") and r.get("kind") in BUILT and not r.get("removed")),
                  key=lambda r: float(np.linalg.norm(np.subtract(r["pos"], d["pos"]))))
    for r in near:
        if float(np.linalg.norm(np.subtract(r["pos"], d["pos"]))) > PAIRED_REACH:
            break
        pool = places.get(str((bases.get(r.get("base")) or {}).get("model") or "").lower())
        got = _matches(d, r, pool) if pool else None
        if got and _around_present(d, refs, bases, got.get("around") or []):
            return r
    return None


AROUND_REACH = 400.0   # the built pieces round a door in its maker's placement, all of which must stand round ours
AROUND_TOL = 16.0


def _around_present(d: dict, refs: list[dict], bases: dict, around: list) -> bool:
    """Whether every built piece standing round the door in its maker's placement (a pillar pair, a wall either side)
    stands round ours at the same place in the door's own axes: a door matched to one kit piece of an arrangement
    that is not the maker's has no building."""
    from tools.places import xform
    Rd = np.asarray(xform.rotation(d.get("rot") or [0, 0, 0]), float)
    sc = float(d.get("scale") or 1.0)
    for model, rel in around:
        at = np.asarray(d["pos"]) + Rd @ (np.asarray(rel) * sc)
        if not any(str((bases.get(q.get("base")) or {}).get("model") or "").lower() == model and q.get("pos")
                   and not q.get("removed") and float(np.linalg.norm(np.subtract(q["pos"], at))) <= AROUND_TOL * max(sc, 1.0)
                   for q in refs if q is not d):
            return False
    return True


def door_placements(base: str, bundles: Path | None = None) -> dict:
    """{building model: [placement]} for every source placement of a load door of this base: each built piece within
    PAIRED_REACH of it in its source space, with the door's place, turn and scale ratio in that piece's axes."""
    from tools.places.draft import io
    if base in _DOOR_PLACEMENTS:
        return _DOOR_PLACEMENTS[base]
    out: dict = {}
    root = bundles or io.BUNDLES
    for bdir in sorted(root.iterdir()) if root.exists() else []:
        if not bdir.name.startswith("src."):
            continue
        try:
            b = io.load(bdir.name, root)
        except Exception:  # noqa: BLE001 - an unreadable bundle holds no placement
            continue
        sps = [b.exterior] if b.exterior is not None else []
        sps += list(b.spaces.values()) if isinstance(b.spaces, dict) else []
        for sp in sps:
            doors_here = [r for r in sp.refs if r.get("base") == base and r.get("door") and r.get("pos")]
            for d in doors_here:
                from tools.places import xform
                Rd = np.asarray(xform.rotation(d.get("rot") or [0, 0, 0]), float)
                around = [(str((b.bases.get(q.get("base")) or {}).get("model") or "").lower(),
                           (Rd.T @ np.subtract(q["pos"], d["pos"])).tolist())
                          for q in sp.refs if q is not d and q.get("kind") in BUILT and q.get("pos")
                          and float(np.linalg.norm(np.subtract(q["pos"], d["pos"]))) <= AROUND_REACH]
                for r in sp.refs:
                    if r is d or r.get("kind") not in BUILT or not r.get("pos") \
                            or float(np.linalg.norm(np.subtract(r["pos"], d["pos"]))) > PAIRED_REACH:
                        continue
                    rel, turn, ratio = _rel(d, r)
                    model = str((b.bases.get(r.get("base")) or {}).get("model") or "").lower()
                    out.setdefault(model, []).append({"frame": r["id"], "leaf": d["id"], "base": base,
                                                      "rel": rel.tolist(), "turn": turn, "ratio": ratio,
                                                      "around": around})
    _DOOR_PLACEMENTS[base] = out
    return out


_DOOR_PLACEMENTS: dict = {}


def _rel(d: dict, b: dict) -> tuple:
    """The door's place, turn and scale ratio in its building's own axes."""
    from tools.places import xform
    R = np.asarray(xform.rotation(b.get("rot") or [0, 0, 0]), float)
    sc = float(b.get("scale") or 1.0)
    return (R.T @ np.subtract(d["pos"], b["pos"]) / sc,
            float((d.get("rot") or [0, 0, 0])[2]) - float((b.get("rot") or [0, 0, 0])[2]),
            float(d.get("scale") or 1.0) / sc)


def _matches(d: dict, b: dict, pool: list[dict]) -> dict | None:
    """The placement of `pool` this door matches against building `b`, within SEAT_POS, SEAT_TURN and SEAT_SCALE."""
    rel, turn, ratio = _rel(d, b)
    for p in pool:
        if p["base"] == d.get("base") and np.abs(rel - np.asarray(p["rel"])).max() <= SEAT_POS \
                and abs((turn - p["turn"] + np.pi) % (2 * np.pi) - np.pi) <= SEAT_TURN \
                and abs(ratio - p["ratio"]) <= SEAT_SCALE:
            return p
    return None


def source_pair(d: dict, b: dict, bundles: Path | None = None) -> dict | None:
    """The door and its building as their own source rows stand together in one source space, in the building's
    axes; None where either has no source row or they stand in different spaces."""
    from tools.places import xform
    hd, hb = _src_index(bundles).get(d.get("src") or ""), _built_index(bundles).get(b.get("src") or "")
    if not hd or not hb or tuple(hd) != tuple(hb):
        return None
    sr = _source_space(*hd, bundles)[0]
    sd = next((r for r in sr if r.get("id") == d["src"]), None)
    sf = next((r for r in sr if r.get("id") == b["src"]), None)
    if not sd or not sf:
        return None
    R = np.asarray(xform.rotation(sf.get("rot") or [0, 0, 0]), float)
    sc = float(sf.get("scale") or 1.0)
    return {"frame": sf["id"], "leaf": sd["id"], "base": sd.get("base"),
            "rel": (R.T @ np.subtract(sd["pos"], sf["pos"]) / sc).tolist(),
            "turn": float((sd.get("rot") or [0, 0, 0])[2]) - float((sf.get("rot") or [0, 0, 0])[2]),
            "ratio": float(sd.get("scale") or 1.0) / sc}


def at_makers_seat(d: dict, refs: list[dict], bases: dict, bundles: Path | None = None) -> bool:
    """Whether a door stands in a building of its maker's at its maker's seat (no seat fault, a building found or
    its own source row), so its scale and a foot its maker buries are its maker's."""
    bases = with_catalogue(refs, bases)
    if seat_fault(d, refs, bases, bundles) is not None:
        return False
    return door_building(d, refs, bases) is not None or bool(d.get("src"))


WALL_BEHIND = 60.0      # a wall face this near the back of a leaf with its own surround holds it
WALL_REACH = 3000.0     # the buildings read for a wall behind a door (a temple's origin stands far from its face)


def wall_behind(d: dict, refs: list[dict], bases: dict) -> dict | None:
    """The built piece whose real triangles stand behind a door that carries its own surround (King of the Murkmire's
    Xanmeer door): within WALL_BEHIND of the back of the door's mesh, behind the middle of its width in its lower and
    upper halves, as his door stands in his Xanmeer's wall; None where the door stands free of every wall."""
    from tools.places import xform
    D = _pose_pts(d, bases.get(d.get("base")) or {})
    if D is None or not len(D[0]):
        return None
    R = np.asarray(xform.rotation(d.get("rot") or [0, 0, 0]), float)
    L = (D[0] - np.asarray(d["pos"], float)) @ R
    x0, x1, back = float(L[:, 0].min()), float(L[:, 0].max()), float(L[:, 1].max())
    z0, z1 = float(L[:, 2].min()), float(L[:, 2].max())
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    for r in sorted((r for r in refs if r is not d and r.get("pos") and r.get("kind") in BUILT and not r.get("removed")
                     and float(np.linalg.norm(np.subtract(r["pos"], d["pos"]))) <= WALL_REACH),
                    key=lambda r: float(np.linalg.norm(np.subtract(r["pos"], d["pos"])))):
        g = _pose_pts(r, bases.get(r.get("base")) or {})
        if g is None or not len(g[0]):
            continue
        W = (g[0] - np.asarray(d["pos"], float)) @ R
        m = (W[:, 0] > x0) & (W[:, 0] < x1) & (W[:, 2] > z0) & (W[:, 2] < z1) & (np.abs(W[:, 1] - back) <= WALL_BEHIND)
        if not m.any():
            continue
        W = W[m & (np.abs(W[:, 0] - xm) < (x1 - x0) / 5)]   # behind the leaf's middle, never its own side posts
        if (W[:, 2] < zm).any() and (W[:, 2] >= zm).any():
            return r
    return None


def seat_fault(d: dict, refs: list[dict], bases: dict, bundles: Path | None = None) -> str | None:
    """Whether a door is its building's source door at its source seat: its own source placement where the building's
    source had a door, else one of its maker's placements of the building's model; a door carried with no frame or
    entrance of its maker's (a room's own door, a gate) keeps its own source row's base and scale."""
    if d.get("serves") and any(r.get("id") == d["serves"] and "autoloadmarker" in str(
            (bases.get(r.get("base")) or {}).get("model") or "").lower() for r in refs):
        return None   # a kit door stood beside a maker's auto-load door no one can use (rule 6), its why says so
    from tools.places import kit_intake
    if kit_intake.untouched(d):
        return None   # an outdoor city-kit door at the pose the intake wrote: the kit built its building with it
    if (d.get("kit") or {}).get("slot"):
        return None   # a city-kit door: the kit hung it in its own building's slot, at its maker's pose (place-kit-intake)
    b = door_building(d, refs, bases)
    if b is not None and not b.get("src") and d.get("src"):
        b = None          # a carried door is held to its own source row, never to a piece of ours set around it
    if b is None and not d.get("src"):
        if HATCH_RE.search(f"{(bases.get(d.get('base')) or {}).get('edid') or ''} "
                           f"{(bases.get(d.get('base')) or {}).get('model') or ''}"):
            return None   # a hatch lies in a floor as its maker lays it, a whole door with no building round it
        if wall_behind(d, refs, bases) is not None:
            return None   # a door carrying its own surround, set in a building's wall face as its maker sets it
        return "a door of ours in no building of its maker's: carry the building it was made for, or hang it as a maker hangs it"
    if b is None:
        own = own_leaf(d, bundles) if d.get("src") else None
        def mdl(k):   # the same leaf made shut where its room was not carried (its maker's non-load twin) is itself
            b = bases.get(k) or {}
            return (str(b.get("model") or k).lower().replace("load", ""), re.sub(r"(?i)load", "", str(b.get("edid") or k)))
        same = lambda a, c: mdl(a)[0] == mdl(c)[0] or mdl(a)[1] == mdl(c)[1]
        if own and (not same(own["base"], d.get("base")) or abs(own["scale"] - float(d.get("scale") or 1.0)) > SEAT_SCALE):
            name = (bases.get(own["base"]) or {}).get("edid") or own["base"]
            return f"not its source door: its source row holds {name} at scale {own['scale']}"
        return None
    model = str((bases.get(b.get("base")) or {}).get("model") or "").lower()
    rel, turn, ratio = _rel(d, b)
    pair = source_pair(d, b, bundles)
    places = ([pair] if pair else []) + maker_placements(bundles).get(model, [])
    if not places:
        return None       # a building model its makers never hang a door on is no building of a door
    own = [pair] if pair else [p for p in places if p["frame"] == b.get("src")]
    pool = own or places
    if _matches(d, b, pool):
        return None
    best = min(pool, key=lambda p: float(np.linalg.norm(rel - np.asarray(p["rel"]))))
    name = (bases.get(best["base"]) or {}).get("edid") or best["base"]
    whose = "its building's source placement" if own else "any of its maker's placements of this building"
    return (f"not as {whose} sets it: {best['frame']} holds {name} at {np.round(best['rel'], 1).tolist()}, turned "
            f"{best['turn']:.3f}, ratio {best['ratio']:.3f}; this door is "
            f"{(bases.get(d.get('base')) or {}).get('edid') or d.get('base')} at {np.round(rel, 1).tolist()}, turned "
            f"{turn:.3f}, ratio {ratio:.3f} (restoredoor)")




SEAT_ODD = 24.0          # a leaf this far (in its building's own units) from where its building's other copies hold it
SEAT_ODD_RATIO = 0.08    # or at a scale ratio to its building this far from theirs, as a share of theirs
SEAT_MIN_COPIES = 3      # a building model held by this many doors of one leaf has a seat to compare with


def building_seats(refs: list[dict], bases: dict) -> list[dict]:
    """Each door with the entrance or frame piece it stands in (the nearest within ENTRANCE_REACH whose name is a
    frame's), and its seat in that piece's own axes: offset over the piece's scale, turn against it, scale ratio."""
    from tools.places import xform
    pieces = [r for r in refs if r.get("pos") and r.get("kind") in BUILT and not r.get("removed")
              and FRAME_RE.search(f"{(bases.get(r.get('base')) or {}).get('edid') or ''}")]
    out = []
    for d in doors_of(refs):
        if not d.get("pos"):
            continue
        near = [e for e in pieces if np.hypot(e["pos"][0] - d["pos"][0], e["pos"][1] - d["pos"][1]) <= ENTRANCE_REACH]
        if not near:
            continue
        e = min(near, key=lambda e: np.hypot(e["pos"][0] - d["pos"][0], e["pos"][1] - d["pos"][1]))
        R = np.asarray(xform.rotation(e.get("rot") or [0, 0, 0]), float)
        sc = float(e.get("scale") or 1.0)
        rel = R.T @ np.subtract(d["pos"], e["pos"]) / sc
        turn = (float((d.get("rot") or [0, 0, 0])[2]) - float((e.get("rot") or [0, 0, 0])[2])) % (2 * np.pi)
        out.append({"door": d, "piece": e, "key": (e.get("base"), d.get("base")), "rel": rel, "turn": turn,
                    "ratio": float(d.get("scale") or 1.0) / sc})
    return out


def shipped(d: dict, bundles: Path | None = None) -> bool:
    """Whether a leaf is carried as its source place set it: its source ref holds the same base at the same scale.
    That leaf is its maker's, whatever the frame's other uses are."""
    if not d.get("src"):
        return False
    hit = _src_index(bundles).get(d["src"])
    if not hit:
        return False
    srefs, _, _ = _source_space(*hit, bundles)
    sd = next((r for r in srefs if r.get("id") == d["src"]), None)
    return sd is not None and sd.get("base") == d.get("base") \
        and abs(float(sd.get("scale") or 1) - float(d.get("scale") or 1)) <= 0.03


ENTRANCE_REACH = 400.0   # an entrance piece whose maker's leaf stands on its back wall, this far from its origin


def entrance_seat(d: dict, refs: list[dict], bases: dict) -> dict | None:
    """The entrance piece (a dwelling's or a dome tower's, whose maker sets its leaf on the vestibule's back wall)
    holding this leaf at its maker's pose: base, place within PAIR_POSE, turn and scale as `source_leaf` gives them."""
    for r in refs:
        if r is d or not r.get("pos") or r.get("kind") not in BUILT or r.get("removed"):
            continue
        b = bases.get(r.get("base")) or {}
        if "entrance" not in f"{b.get('edid') or ''} {b.get('model') or ''}".lower():
            continue
        if np.hypot(r["pos"][0] - d["pos"][0], r["pos"][1] - d["pos"][1]) > ENTRANCE_REACH:
            continue
        sl = source_leaf(r)
        if sl is None or sl["base"] != d.get("base"):
            continue
        dyaw = abs((float(sl["rot"][2]) - float((d.get("rot") or [0, 0, 0])[2]) + np.pi) % (2 * np.pi) - np.pi)
        if float(np.linalg.norm(np.subtract(sl["pos"], d["pos"]))) <= PAIR_POSE and dyaw <= 0.035 \
                and abs(sl["scale"] - float(d.get("scale") or 1)) <= 0.03:
            return r
    return copies_seat(d, refs, bases)


def odd_in_model(d: dict, refs: list[dict], bases: dict) -> bool:
    """Whether a door stands in a building model held by SEAT_MIN_COPIES or more doors of its leaf, and is held unlike
    them (its source's own odd placement copied, as Helstrom's dwelling double door whose top ran into the arch)."""
    seats = building_seats(refs, bases)
    mine = next((s_ for s_ in seats if s_["door"].get("id") == d.get("id")), None)
    if mine is None or sum(1 for s_ in seats if s_["key"] == mine["key"]) < SEAT_MIN_COPIES:
        return False
    return copies_seat(d, refs, bases) is None


def copies_seat(d: dict, refs: list[dict], bases: dict) -> dict | None:
    """The entrance piece of an entrance model whose copies hold this leaf the same way (SEAT_MIN_COPIES or more, this
    one within SEAT_ODD of their median seat): a door set as its building's known copies hold it is at its seat."""
    seats = building_seats(refs, bases)
    mine = next((s_ for s_ in seats if s_["door"] is d or s_["door"].get("id") == d.get("id")), None)
    if mine is None or "entrance" not in str((bases.get(mine["piece"].get("base")) or {}).get("edid") or "").lower():
        return None
    g = [s_ for s_ in seats if s_["key"] == mine["key"]]
    if len(g) < SEAT_MIN_COPIES:
        return None
    med = np.median(np.array([s_["rel"] for s_ in g]), axis=0)
    mratio = float(np.median([s_["ratio"] for s_ in g]))
    if np.abs(mine["rel"] - med).max() <= SEAT_ODD and abs(mine["ratio"] / mratio - 1.0) <= SEAT_ODD_RATIO:
        return mine["piece"]
    return None


THROUGH_STEPS = (16.0, 48.0, 96.0)   # an empty frame's way through is read at these distances past each face
THROUGH_NEAR = 24.0     # within this of each point
THROUGH_FLOOR = 48.0    # a floor within this of the frame's foot at the furthest point
THROUGH_CLEAR = (40.0, 150.0)   # and nothing built over the way at a person's height (a wall behind the frame)


def opens_through(frame: dict, refs: list[dict], bases: dict) -> bool:
    """Whether an empty frame inside a room is an open doorway: on both sides of its way through, nothing built at a
    person's height for a stride past its face and a floor at its foot beyond. A frame onto void, or set against a
    wall, is not."""
    got = _pose_pts(frame, bases.get(frame.get("base")) or {})
    yaw = frame_normal(frame, bases)
    if got is None or yaw is None:
        return False
    F = got[0]
    foot = float(F[:, 2].min())
    c = F[:, :2].mean(0)
    u = np.array([np.cos(yaw), np.sin(yaw)])
    depth = float(np.abs((F[:, :2] - c) @ u).max())
    clouds = []
    for r in refs:
        if r is frame or not r.get("pos") or r.get("removed") or r.get("door"):
            continue
        if np.hypot(r["pos"][0] - c[0], r["pos"][1] - c[1]) > depth + max(THROUGH_STEPS) + 600:
            continue
        g = _pose_pts(r, bases.get(r.get("base")) or {})
        if g is not None and g[1] is not None and len(g[0]):
            clouds.append((g[0], g[1], r.get("kind") in BUILT))
    for side in (1.0, -1.0):
        floor = False
        for step in THROUGH_STEPS:
            p = c + u * side * (depth + step)
            for P, N, built in clouds:
                near = np.hypot(P[:, 0] - p[0], P[:, 1] - p[1]) <= THROUGH_NEAR
                if not near.any():
                    continue
                z = P[near, 2] - foot
                if built and ((z > THROUGH_CLEAR[0]) & (z < THROUGH_CLEAR[1])).any():
                    return False
                if step == THROUGH_STEPS[-1]:
                    floor |= bool(((np.abs(z) <= THROUGH_FLOOR) & (N[near, 2] > 0.7)).any())
        if not floor:
            return False
    return True


def empty_frames(refs: list[dict], bases: dict, space: str = "exterior") -> list[str]:
    """A frame its maker filled with a leaf (the frame's own source set one in it), standing with none: a frame its
    maker left open, as Black Marsh leaves most of its tower entrances, stays open."""
    ps = pairs()
    leaves = [r for r in refs if r.get("pos") and _is_leaf(r, bases)]
    out = []
    for r in refs:
        if not r.get("pos") or r.get("kind") not in BUILT or r.get("removed"):
            continue
        b = bases.get(r.get("base")) or {}
        if not FRAME_RE.search(f"{b.get('edid') or ''} {b.get('model') or ''}"):
            continue
        p = ps.get(frame_key(r.get("base")))
        if not p:
            continue
        if not any(r.get("src") in q["srcs"] for q in p):
            continue        # its maker left this frame open (an arch into the same outdoor space), or we added it
        posed = source_leaf(r, ps)
        at = posed["pos"] if posed else r["pos"]
        if any(np.hypot(q["pos"][0] - at[0], q["pos"][1] - at[1]) <= FRAME_NEAR and abs(q["pos"][2] - at[2]) <= 200
               for q in leaves):
            continue
        if space != "exterior" and opens_through(r, refs, bases):
            continue        # an inner doorway standing open between two floors of one room: no finding before the walk
        out.append(f"frame {r['id']} ({b.get('edid')} in {space}): stands empty; its maker sets "
                   f"{(bases.get((posed or {}).get('base')) or {}).get('edid') or (posed or {}).get('base')} in it")
    return out


def owed(pdir: Path) -> dict:
    """{door id: fault row} for each door the place's walk holds open in a fault row: doors_owed.jsonl rows
    {door, fault, cure}, each owed only while its fault row (or the owner's item, "#118.22") is open; a cured or
    closed row owes nothing, so its door's findings fail again."""
    f = pdir / OWED
    rows = [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()] if f.exists() else []
    if not rows:
        return {}
    wf = pdir / "walk-faults.jsonl"
    state = {}
    for ln in (wf.read_text().splitlines() if wf.exists() else []):
        if ln.strip():
            x = json.loads(ln)
            state[x["id"]] = x.get("state")
    items = _owner_items(pdir)
    return {r["door"]: r for r in rows if state.get(r.get("fault")) in OPEN_STATES
            or items.get(str(r.get("fault"))) not in (None, *ITEM_DONE)}


ITEM_DONE = ("done", "confirmed", "closed", "dropped")


def _owner_items(pdir: Path) -> dict:
    """{"#<issue>.<k>": state} of the owner's items (docs/owner-items.jsonl): a door owed to an item of his (a fault
    he raised with no walk row, "#118.22") is owed while the item is open."""
    f = pdir.parents[2] / "docs" / "owner-items.jsonl"
    out = {}
    for ln in (f.read_text().splitlines() if f.exists() else []):
        if ln.strip():
            x = json.loads(ln)
            if x.get("kind") == "item":
                out[f"#{x.get('issue')}.{x.get('k')}"] = x.get("state")
    return out


OPEN_STATES = {"seen", "open", "reopened", "new"}

def accepted_split(found: list[str], pdir: Path) -> tuple[list[str], list[str]]:
    """(failing, problems): a door finding the drafter accepted after looking (place.json `draft.accepted_checks` rows
    of check `doorfit`, each naming its door and the still it was judged from: `python -m tools.places accept`) no longer
    fails; a row that is invalid (no still, a reason under a sentence) or names no finding now (stale) is a problem."""
    from tools.places import accept
    from tools.places.check import WHY_WORDS
    try:
        rows = [r for r in ((json.loads((pdir / "place.json").read_text()).get("draft") or {}).get("accepted_checks") or [])
                if r.get("check") == "doorfit"]
    except (OSError, ValueError):
        rows = []
    out, problems = list(found), []
    for r in rows:
        ids, why = [str(i) for i in (r.get("ids") or [])], str(r.get("why") or "").strip()
        bad = accept.still_fault(r) or ("" if ids and len(why.split()) >= WHY_WORDS else "no ids or a reason under a sentence")
        if bad:
            problems.append(f"accepted entry doorfit {ids} is invalid: {bad}")
            continue
        hit = [f for f in out if all(re.search(rf"(?<![\w.:-]){re.escape(i)}(?![\w-])", f) for i in ids)]
        if not hit:
            problems.append(f"stale accepted entry doorfit {ids}: no door finding names them now; delete it")
        out = [f for f in out if f not in hit]
    return out, problems

OWED = "doors_owed.jsonl"


def owed_split(found: list[str], pdir: Path, stale: bool = False, also: list[str] = ()) -> tuple[list[str], list[str]]:
    """(failing, owed): a finding of a door a fault row holds open is owed to that row. With `stale` (once a check
    run, over every door finding: `also` the other checks' findings on doors, the arrivals'), a row no finding names
    fails as stale; a call over one check's findings alone never judges a row stale."""
    o = owed(pdir)
    bad, held = [], []
    moved = changed_ids(pdir) if any(MAKER_WORDS[0] in f or MAKER_WORDS[1] in f for f in found) else set()
    for f in found:     # a step-out point in its arch strands the rooms behind it: never held, whatever is owed
        fresh = (MAKER_WORDS[0] in f or MAKER_WORDS[1] in f) and (
            door_of(f) in moved or any(f"frame {i} " in f for i in moved))   # its surround changed in this change
        (held if door_of(f) in o and not fresh and not any(w in f for w in NEVER_OWED) else bad).append(f)
    # a row whose door no finding names, the draft's or the last built check's doors, is stale: its cure deletes it
    built = pdir.parents[2] / "out" / "places" / "shards" / pdir.name / "check_failures" / "doors.txt"
    if stale and built.exists():
        named = {door_of(f) for f in [*found, *also]} | {door_of(ln) for ln in built.read_text().splitlines()}
        from tools.places import owedlist
        bad += owedlist.stale(pdir.name, OWED, sorted(d for d in o if d not in named))
    return bad, held


MAKER_WORDS = ("not its maker's leaf", "stands empty")


def changed_ids(pdir: Path, base: str = "origin/main") -> set:
    """The row ids this change touches in the place's spaces (the working tree against `base`): a maker's-leaf finding
    on a door or frame among them is never held by an owed row, for its surround changed in this very change."""
    import os
    import subprocess
    base = os.environ.get("GATE_BASE") or base
    try:
        diff = subprocess.run(["git", "-C", str(pdir), "diff", base, "--", "spaces"], capture_output=True, text=True,
                              timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    out = set()
    for ln in diff.splitlines():
        if ln[:1] in "+-" and not ln.startswith(("+++", "---")):
            m = re.search(r'"id":\s*"([^"]+)"', ln)
            if m:
                out.add(m.group(1))
    return out


NEVER_OWED = ("step-out point", "lands on an island", "does not lead back", "writes back the row")


def door_of(finding: str) -> str | None:
    """The door (or frame) id a finding is about: `door <id> (...)`, `door <id>: ...` or `frame <id> (...)` (an id
    may hold spaces): every finding about a door that doors_owed.jsonl holds is owed, whichever check made it."""
    m = re.match(r"^(?:door|frame) (.+?)(?: \(|: )", finding)
    return m.group(1) if m else None


def body_free(ref: dict, at) -> bool:
    """Whether a body stands at `at` touching nothing of a piece, by its own collision: a kit joins a street, a porch
    and a hall into one piece, and a great tree of the country spreads its boughs, whose box holds open ground."""
    from tools.places import assets, build, seat
    from tools.places.placing.geom import tris_in_box
    tris = seat._collision_tris(ref["model"]) if ref.get("model") else None
    if tris is None:   # a paving's edge with no collision of its own stops nobody; a model we cannot read may
        return bool(ref.get("model")) and assets.resolver().read(assets.norm(ref["model"], "meshes")) is not None
    world = tris @ np.asarray(build.rotation(*(ref.get("rot") or [0, 0, 0]))).T * float(ref.get("scale") or 1.0) + np.asarray(ref["pos"], float)
    return not tris_in_box(world, [at[0], at[1], at[2] + 74.0], [14.0, 14.0, 48.0])


def built_faults(ctx) -> list[str]:
    """The door check read from the built game files: every load door's partner leads back, it is persistent, it
    has its navmesh door link in its own space, its arrival is on the walking mesh and inside no other body, every room
    has the location of the ground it is entered from, and a lived-in room's lock list."""
    from tools.newworld.place.openpad import BANKS   # the country's own mix, its great trees among it
    from tools.places.check import SOLID, lock_list_problems, mine, nav_index, stands_inside
    m = mine(ctx)
    refs = {**{r["fk"]: r for r in ctx["dump"]["refs"]}}
    idx = nav_index(ctx)
    solids: dict = defaultdict(list)  # per space: the bodies an arrival can stand in, each with its reach in plan
    for o in ctx["dump"]["refs"]:
        row = m["rows"].get(o["fk"])
        # an interior's shell holds the room: its buildings and statics are not bodies to stand in
        if row and o.get("bounds") and row.get("kind") in (SOLID if o["space"] == "exterior" else SOLID - {"building", "static"}):
            bb = o["bounds"]
            reach = math.sqrt(sum(max(abs(bb[i]), abs(bb[i + 3])) ** 2 for i in range(3))) * float(o.get("scale") or 1.0)
            solids[o["space"]].append((o, row, reach))
    bad = []
    navm_of: dict = defaultdict(set)   # the navmeshes of each space
    cells = ctx["dump"].get("cells") or []
    linked = any("location" in c for c in cells)   # a dump that reads door links and room locations
    rooms = {I.get("fk") for I in ctx["plan"].get("interiors") or []}   # this place's rooms, never another place's
    for c in cells:
        navm_of[c["space"]].update(c.get("navm") or [])
        # a room is in the location of the ground it is entered from (Write.cs RoomLocations), as Skyrim's are
        if linked and c["fk"] in rooms and not c.get("location"):
            bad.append(f"room {c.get('edid') or c['fk']}: no location (no door from the ground leads to it)")
        if c["fk"] in rooms and "public" in c:
            bad += lock_list_problems(c, refs, m["npcs"])
    for r in m["refs"].values():
        d = r.get("door")
        if not d:
            continue
        rid = m["rows"].get(r["fk"], {}).get("id", r["fk"])
        p = refs.get(d["to_ref"])
        if p is None or not p.get("door") or p["door"]["to_ref"] != r["fk"]:
            serves = (m["rows"].get(r["fk"]) or {}).get("serves")
            led = (m["rows"].get(p["door"]["to_ref"]) or {}).get("id") if p and p.get("door") else None
            if not (serves and serves == led):   # rule 6: the kit door leads in; the room leads out by the maker's door
                bad.append(f"door {rid}: its partner {d['to_ref']} does not lead back")
            continue
        if not r.get("persistent"):
            bad.append(f"door {rid}: a load door must be persistent")
        # its navmesh door link, as every load door of Skyrim's has: a mesh of its own space (people path through it)
        link = d.get("navlink")
        if not linked or r.get("base_type") != "DOOR" or (r.get("base_edid") or "").endswith("Marker"):
            pass   # a jail's or travel's teleport marker is no door: Skyrim's carry no link
        elif not link:
            bad.append(f"door {rid}: no navmesh door link (the navmesh names no door triangle for it)")
        elif r["space"] != "exterior" and link[0] not in navm_of.get(r["space"], set()):
            bad.append(f"door {rid}: its navmesh door link names {link[0]}, no navmesh of its own space")
        # the marker by this door (where one lands using the partner): on navmesh, out of every wall
        at = p["door"]["to_pos"]
        prow = m["rows"].get(p["fk"]) or {}
        want = prow.get("door") or {}
        if want.get("to_pos"):   # the game lands one where the rows' way out says, turned as it says
            far = math.dist(at[:2], want["to_pos"][:2])
            turn = abs(((float((p["door"].get("to_rot") or [0, 0, 0])[2]) - float((want.get("to_rot") or [0, 0, 0])[2])
                         + math.pi) % (2 * math.pi)) - math.pi)
            if far > 8 or math.degrees(turn) > 5:
                bad.append(f"door {prow.get('id', p['fk'])}: the game files land one {far:.0f} from its row's way out, "
                           f"turned {math.degrees(turn):.0f} degrees from it: the build must read the row's way out")
        space = r["space"]
        on_id = (m["rows"].get(r["fk"], {}).get("seat") or {}).get("on")
        on_row = next((x for x in m["rows"].values() if x.get("id") == on_id), None) if on_id else None
        # the thing the door stands on, every building of it (a ship's hull and its masts are one cluster)
        stands_on = {x["fk"] for x in m["rows"].values() if on_row is not None and (x is on_row or (
            x.get("kind") == "building" and on_row.get("cluster") is not None
            and x.get("cluster") == on_row.get("cluster")))}
        if idx.at(space, at) is None:
            bad.append(f"door {rid}: its arrival point {[round(v) for v in at]} is on no navmesh (facing a wall?)")
        for o, row, reach in solids.get(space, ()):
            if o["fk"] in stands_on or o["fk"] == r["fk"]:
                continue  # the thing the door stands on (its own building) holds the door, not the arrival
            if math.dist(at[:2], o["pos"][:2]) <= reach and stands_inside(
                    {**o, "walk": row.get("walk"), "kind": row.get("kind"), "model": o.get("model")}, at) \
                    and not ((row.get("kit") or row.get("layout") == BANKS) and body_free(o, at)):
                bad.append(f"door {rid}: its arrival point is inside {row.get('id', o['fk'])}")
    for r in m["refs"].values():   # an auto-load door loads when a walker's feet are inside its box
        why = autoload_unreached(r, ctx["navs"], refs) or autoload_beside_a_door(r, ctx["navs"], refs)
        if why:
            bad.append(f"door {m['rows'].get(r['fk'], {}).get('id', r['fk'])}: {why}")
    return bad


def autoload_unreached(r: dict, navs: dict, refs: dict) -> str | None:
    """Why an auto-load door never loads: no walked surface under its box lies within FEET under it or inside it, and
    no other door serves its room; None when it can load or is no auto-load door."""
    box = autoload_box(r)
    if not box or not r.get("door"):
        return None
    (cx, cy), half, zb, zt = box
    if any(math.dist(c[:2], (cx, cy)) <= half and zb - FEET <= c[2] <= zt
           for n in navs.values() if n.space == r["space"] for c in _tri_centres(n)):
        return None
    if served_by_another(r, refs.get(r["door"]["to_ref"]), refs):
        return None
    return (f"an auto-load door whose box ({zb:.0f} to {zt:.0f}) no walked surface under it reaches: a walker's feet "
            f"never enter it, so it never loads, and no other door serves its room")


def autoload_beside_a_door(r: dict, navs: dict, refs: dict) -> str | None:
    """Why an auto-load door must go: a walk reaches its box while another door, activated, leads into the same room
    (a boat boarded by its door: walking to the pier's end loaded MN05's Boatmen's Lodge, owner #128 item 74); None
    otherwise."""
    box = autoload_box(r)
    if not box or not r.get("door") or r.get("removed"):
        return None
    if not served_by_another(r, refs.get(r["door"]["to_ref"]), refs):
        return None
    (cx, cy), half, zb, zt = box
    if not any(math.dist(c[:2], (cx, cy)) <= half and zb - FEET <= c[2] <= zt
               for n in navs.values() if n.space == r["space"] for c in _tri_centres(n)):
        return None
    return (f"an auto-load door whose box ({zb:.0f} to {zt:.0f}) a walk reaches, beside an activated door into the same "
            "room: walking into it loads the room unasked; mark it removed and let the activated door lead in and out")


FEET = 8.0   # a walked surface this far under an auto-load door's box still puts a walker's feet in it


def autoload_box(r: dict):
    """An auto-load door's box (a door drawn by autoloadmarker01.nif, which loads by a walker's feet entering its
    bounds, as Skyrim's 319 do): ((x, y), the plan half-width it surely covers, bottom z, top z); None for any other."""
    if "autoloadmarker" not in str(r.get("model") or "").lower() or not r.get("bounds"):
        return None
    b, s = r["bounds"], float(r.get("scale") or 1.0)
    half = min(abs(b[0]), abs(b[1]), abs(b[3]), abs(b[4])) * s
    return (r["pos"][0], r["pos"][1]), half, r["pos"][2] + b[2] * s, r["pos"][2] + b[5] * s


def _tri_centres(n):
    import numpy as np
    v = np.asarray(n.verts, float).reshape(-1, 3)
    return v[np.asarray(n.tri, int)].mean(axis=1)


def served_by_another(r: dict, p: dict | None, refs: dict) -> bool:
    """The room an auto-load door leads into is served by another door of the same space that leads into it too (the
    maker's door kept where it cannot be used, a working door of the building's kit beside it: place-doors rule 6)."""
    if not p:
        return False
    return any(q is not r and q.get("space") == r.get("space") and (q.get("door") or {}).get("to_ref") == p["fk"]
               for q in refs.values())


def place_inputs(place_id: str, places: Path | None = None, bundles: Path | None = None, space: str = "exterior"):
    from tools.places.draft import io
    places, bundles = places or io.PLACES, bundles or io.BUNDLES
    pdir = places / place_id
    key = (str(pdir), str(bundles))
    if key not in _INPUTS:
        place = json.loads((pdir / "place.json").read_text())
        src = io.load(f"src.{place['source_id']}", bundles)
        grd = io.load(f"ground.{place_id}", bundles)
        _INPUTS.clear()
        _INPUTS[key] = (io.place_bases(src, grd, place), grd)
    base0, grd = _INPUTS[key]
    refs = io.read_jsonl(pdir / "spaces" / space / "refs.jsonl")
    if space != "exterior":
        refs, sbases = room_refs(pdir / "spaces" / space, refs, bundles)
        bases = with_catalogue(refs, {**sbases, **base0})
        return refs, _with_bundle_bases(refs, bases, bundles), None
    bases = with_catalogue(refs, base0)
    from tools.places.seat import Ground
    return refs, bases, with_land(Ground.load(grd.path), pdir)


_INPUTS: dict = {}


def room_refs(sdir: Path, rows: list[dict], bundles: Path) -> tuple[list[dict], dict]:
    """A copied room's refs as the build makes them (its source cell's kept room with the place's rows over it, and
    the rows the place adds), with its source bundle's bases: the room's own walls, frames and floors round its doors."""
    from tools.places.draft import interiors, io
    sj = sdir / "space.json"
    info = json.loads(sj.read_text()) if sj.exists() else {}
    copy_of = info.get("copy_of")
    if not copy_of or "/" not in copy_of:
        return [r for r in rows if not r.get("removed")], {}
    bid, cell = copy_of.split("/", 1)
    if bid not in _BUNDLES:
        try:
            _BUNDLES.clear() if len(_BUNDLES) > 1 else None
            _BUNDLES[bid] = io.load(f"src.{bid}", bundles)
        except FileNotFoundError:
            _BUNDLES[bid] = None
    b = _BUNDLES[bid]
    sp = b.spaces.get(cell) if b is not None else None
    keep = interiors.kept(copy_of, info.get("room"), info.get("cut"))
    built = [dict(r, src=r["id"]) for r in interiors.built_room(sp.refs if sp else [], keep, rows)]  # the source's own
    return built + [o for o in rows if not o.get("src") and not o.get("removed")], (b.bases if b is not None else {})


_BUNDLES: dict = {}

def _with_bundle_bases(refs: list[dict], bases: dict, bundles: Path) -> dict:
    """A room copied from another source names that source's bases: read them from any bundle that has them."""
    want = {r.get("base") for r in refs if r.get("base")} - set(bases)
    if not want:
        return bases
    held = _sources_bases(bundles)
    return {**{k: held[k] for k in sorted(want) if k in held}, **bases}


def _sources_bases(bundles: Path) -> dict:
    """{key: base} of every source bundle, the first that has it, read once a run (each of a city's rooms asked them all again:
    122 times) and noted as read by whoever asks."""
    from tools.places.draft import io, rowcache
    files = [f for b in sorted(bundles.glob("src.*")) if (f := b / "bases.jsonl").exists()]
    if bundles not in _SOURCES:
        got: dict = {}
        for f in files:
            for r in io.read_jsonl(f):
                got.setdefault(r.get("key"), r)
        _SOURCES[bundles] = got
    for f in files:
        rowcache.note(f)
    return _SOURCES[bundles]


_SOURCES: dict = {}


def spaces_of(place_id: str, places: Path | None = None) -> list[str]:
    from tools.places.draft import io
    d = (places or io.PLACES) / place_id / "spaces"
    return sorted(p.name for p in d.iterdir() if (p / "refs.jsonl").exists()) if d.exists() else []


def with_land(ground, pdir: Path):
    """The ground as the build lays it: every place's land brush (land.jsonl) that reaches it, this place's and its
    neighbours', applied over its ground bundle, so a door set on a mound the brush raised is read on that mound."""
    from tools.places import neighbour_land
    from tools.places.draft import io
    ground.apply_patches((io.read_jsonl(pdir / "land.jsonl") if (pdir / "land.jsonl").exists() else [])
                         + neighbour_land.rows_for(pdir.name, ground.cells, pdir.parent))
    return ground


def release() -> None:
    """Let go of what the door check held for its run (posed leaves and pieces, makers' placements, the place's inputs,
    source spaces): a Helstrom draft check held ~1 GB of them through every check after the doors."""
    from tools.places import shape
    for kept in (_POSED, _PLACEMENTS, _DOOR_PLACEMENTS, _INPUTS, _SOURCES, _SRC_SPACE, _ROOM, shape._POSED):
        kept.clear()


def place_faults(place_id: str, places: Path | None = None, bundles: Path | None = None,
                 spaces: set[str] | None = None) -> list[str]:
    """Every door of every space of the place: the exterior with its ground, each room on its own pieces. `spaces`:
    only those spaces' doors and the arrivals into them (the lane check's rows changed, tools/places/lanecheck.py)."""
    from tools.places.heavy_lock import heavy_lock
    out = []
    with heavy_lock("door-audit"):     # the meshes of a city's pieces: admitted by its measured peak, machine-wide
        for sp in spaces_of(place_id, places):
            if spaces is not None and sp not in spaces:
                continue
            refs, bases, ground = place_inputs(place_id, places, bundles, sp)
            out += faults(refs, bases, ground, bundles, space=sp)
            _POSED.clear()             # each space's clouds held only while it is read
    out += name_faults(place_id, places) + arrival_faults(place_id, places, bundles) \
        + pair_faults(place_id, places, bundles) + written_back(place_id, places) \
        + buried_hatches(place_id, places, spaces=spaces) + arrivals_in_rooms(place_id, places, spaces=spaces)
    _ROOM.clear()
    return out + arrivals_outside(place_id, places, bundles) \
        + _turns(place_id, places, bundles)


def _turns(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    """Every carried arrival not its maker's (arrivals.turn_faults), over the place's rows."""
    from tools.places.draft import arrivals, io
    rows = arrivals.rows_of((places or io.PLACES) / place_id)
    return arrivals.turn_faults(rows, bundles) + arrivals.derived_faults(rows)


def arrivals_outside(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    """Every arrival out of a room into the street with a piece within CLEAR_AHEAD in front of it at a body's height
    (30 to 120 over its feet, 25 either side of its line): the player steps out facing a wall, a post or a cart."""
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place_id
    refs, bases, ground = place_inputs(place_id, places, bundles)
    bases = with_catalogue(refs, bases)
    ways = [(f.parent.name, {"id": r["id"], "door": r["door"]}) for f in sorted((pdir / "spaces").glob("*/refs.jsonl")) if f.parent.name != "exterior"
            for r in io.read_jsonl(f) if (r.get("door") or {}).get("to_space") == "exterior" and r["door"].get("to_pos") and not r.get("removed")]
    near = [r for r in refs if r.get("kind") not in ("marker", "light", "actor", "plant")]
    return _kept_outside("draft-arrivals-outside", lambda: _faced(ways, near, bases, ground), near, bases, ground, ways)


def _faced(ways: list, refs: list[dict], bases: dict, ground) -> list[str]:
    """What `arrivals_outside` says, from the ways out of its rooms [(room, door row)] and the outdoors' rows that have a body."""
    by = {r["id"]: r for r in refs}
    spot = np.array([(r.get("pos") or [np.inf, np.inf])[:2] for r in refs], float).reshape(-1, 2)
    clouds: dict = {}
    out = []
    for room, r in ways:
        dd = r["door"]
        at = np.asarray(dd["to_pos"], float)
        h = float((dd.get("to_rot") or [0, 0, 0])[2])
        fwd, door = np.array([np.sin(h), np.cos(h)]), by.get(dd.get("to_ref"))
        under = ground.height(float(at[0]), float(at[1])) if ground is not None else None
        if under is not None and at[2] - under > WAY_RISE:
            continue      # out onto a deck (a ship's, a pier's): its masts and rails stand close by design
        if under is not None:
            bank = land_bank(ground, at, h)
            if bank is not None:
                out.append(f"door {r['id']} (out of {room}): on stepping out the player faces the land "
                           f"rising over the eye {bank:.0f} away (Skyrim's nearest is {BANK_NEAR:.0f}): turn the "
                           f"arrival along the way on")
        side = np.array([-fwd[1], fwd[0]])
        for q in (refs[i] for i in np.flatnonzero(np.hypot(*(spot - at[:2]).T) <= 800)):
            if q is door or q.get("removed"):
                continue
            if q["id"] not in clouds:
                c = _pose_pts(q, bases.get(q.get("base")) or {})
                clouds[q["id"]] = c[0] if c is not None and len(c[0]) else None
            Q = clouds[q["id"]]
            if Q is None:
                continue
            rel = Q[:, :2] - at[:2]
            ahead, across, up = rel @ fwd, np.abs(rel @ side), Q[:, 2] - at[2]
            if ((ahead > 5) & (ahead < CLEAR_AHEAD) & (across < 25) & (up > 30) & (up < 120)).any():
                out.append(f"door {r['id']} (out of {room}): on stepping out the player faces {q['id']} "
                           f"within {CLEAR_AHEAD:.0f}: turn the arrival toward the way on, or set it further out")
                break
    return out


# The land a player faces on stepping out, measured over Skyrim's own: 61 arrivals out of rooms into the open in 11
# Skyrim places (out/places/bundles/src.skyrim.*, 2026-12-12). Along the facing, and 10 and 20 degrees either side
# (the middle of the five read), the first point where the land stands BANK_EYE over the arrival's feet: 60 of the 61
# meet none within 1500, the nearest is 340 (a mountain fort's yard).
BANK_EYE = 110.0
BANK_NEAR = 340.0


def _bank_along(ground, at, heading: float, reach: float = BANK_NEAR) -> float | None:
    feet = ground.height(float(at[0]), float(at[1]))
    if feet is None:
        return None
    for s in range(10, int(reach), 10):
        z = ground.height(float(at[0]) + np.sin(heading) * s, float(at[1]) + np.cos(heading) * s)
        if z is not None and z > feet + BANK_EYE:
            return float(s)
    return None


def land_bank(ground, at, heading: float) -> float | None:
    """How far ahead the land rises over a player's eye on stepping out, when nearer than BANK_NEAR: the middle of
    the readings along the facing and 10 and 20 degrees either side; None when the way ahead is open."""
    got = [_bank_along(ground, at, heading + np.radians(a)) for a in (-20, -10, 0, 10, 20)]
    near = sorted(g for g in got if g is not None)
    return near[2] if len(near) >= 3 else None


HATCH_THIN = 30.0     # a door whose posed leaf is thinner than this in height lies flat: a hatch in a floor


def _over(p: dict, at, slack: float = 64.0) -> bool:
    """The spot lies within the plan of the piece's posed extent, or `slack` of it: a face of it can lie over the spot."""
    lo, hi, M = p.get("lo"), p.get("hi"), np.array(p["m"], float)
    if not lo or not hi:
        return True
    C = np.array([[x, y, z, 1.0] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ M[:2].T
    return bool(np.all(C.min(0) - slack <= at[:2]) and np.all(at[:2] <= C.max(0) + slack))


_ROOM: dict = {}


def _room_scene(place_id: str, sp: str):
    """A room's scene for its pieces alone, made once for the two rules that read every room's (`buried_hatches`, `arrivals_in_rooms`)."""
    from tools.places.look.scene import Scene
    if (place_id, sp) not in _ROOM:
        sc = Scene(place_id, None, space=sp, floor=False)
        _ROOM[place_id, sp] = SimpleNamespace(pieces=sc.pieces, bases=sc.bases)
    return _ROOM[place_id, sp]


def buried_hatches(place_id: str, places: Path | None = None, scene=None, spaces: set[str] | None = None) -> list[str]:
    """A hatch (a door whose leaf lies flat) whose top lies under the floor at its spot: the topmost upward face of
    the room's built pieces over its middle, read from their triangles, stands above the leaf, so the game draws
    floor where the hatch should be and gives no prompt."""
    from tools.places.draft import io
    from tools.places import surfaces
    pdir = (places or io.PLACES) / place_id
    out = []
    if scene is None and pdir.parent.resolve() != io.PLACES.resolve():
        return out      # the studio's scene draws only the project's own places (a test's fixture has none to draw)
    for sp in spaces_of(place_id, places):
        if spaces is not None and sp not in spaces:
            continue
        rows = io.read_jsonl(pdir / "spaces" / sp / "refs.jsonl") if (pdir / "spaces" / sp / "refs.jsonl").exists() else []
        if not any(r.get("kind") == "door" and not r.get("removed") for r in rows):
            continue
        if scene is None:
            sc = _room_scene(place_id, sp)
        else:
            sc = scene(sp)
        hatches = []
        carried = {r["id"] for r in rows if r.get("src")}       # a maker's door stands as its maker set it
        for p in sc.pieces:
            b = (sc.bases.get(p.get("base") or "") or {}).get("bounds")
            if p.get("kind") != "door" or not p.get("m") or not b:
                continue
            M = np.array(p["m"], float)
            C = np.array([[x, y, z, 1.0] for x in (b[0][0], b[1][0]) for y in (b[0][1], b[1][1])
                          for z in (b[0][2], b[1][2])]) @ M[:3].T
            lo, hi = C.min(0), C.max(0)
            if hi[2] - lo[2] < HATCH_THIN:
                hatches.append((p, (lo + hi) / 2, hi[2]))
            elif hi[2] - lo[2] < 150 and "trapdoor" in (p.get("edid") or "").lower() and p["id"] not in carried \
                    and not p.get("src"):
                # a leaf (not a ladder) we placed; a maker's own trapdoor stands as its maker set it
                # a floor trapdoor posed by the game's own bounds (OBND) stands on edge: the game draws its back face
                # to a person above it and nothing shows, though the prompt does (the studio's mesh may lie flat)
                out.append(f"door {p['id']} (in {sp}): the trapdoor {p.get('edid')} stands on edge by the game's own "
                           f"bounds ({hi[2] - lo[2]:.0f} tall): turn it as Bethesda lays it flat in a floor "
                           f"(docs/design/blocks.md, A room below a hatch)")
        if not hatches:
            continue
        for p, mid, top in hatches:
            o = np.array([mid[0], mid[1], top + 80.0])
            best = None
            for q in sc.pieces:
                if q is p or not q.get("model") or q.get("kind") in ("door", "clutter", "light", "actor") or not q.get("m"):
                    continue
                if abs(q["m"][0][3] - mid[0]) > 3000 or abs(q["m"][1][3] - mid[1]) > 3000:
                    continue
                if q.get("resolved") and not _over(q, mid):      # its model is not read when the spot lies off its extent
                    continue
                for _, T in surfaces._shapes(q, sc.bases):
                    z = _floor_over(T, o, top)
                    if z is not None and (best is None or z > best[0]):
                        best = (z, q.get("edid") or q["id"])
            if best and best[0] > top + 1.0:
                out.append(f"door {p['id']} (in {sp}): a hatch {best[0] - top:.0f} under the floor of {best[1]} at its "
                           f"spot (its top {top:.0f}, the floor {best[0]:.0f}): the game shows the floor and no prompt; "
                           f"raise it to lie on the floor")
    return out


BODY = 20.0          # a person's half-width: an arrival stands this clear of every wall at chest height
CLEAR_AHEAD = 120.0  # clear in front of a room's arrival at chest height: Skyrim's towns' rooms leave 126 or more (5th
                     # percentile of Whiterun's, Solitude's, Windhelm's and Markarth's, 2026-12-10)
STEP_OUT = (32.0, 160.0)   # an arrival this far from the room's door it came in by: Skyrim's 35 to 144 (10th to 90th)


# What a player sees on arriving in a room, measured over Skyrim's own: 71 arrivals into rooms of 11 Skyrim places
# (out/places/bundles/src.skyrim.*, 2026-12-12). From the arrival, at VIEW_Z over the feet, a ray every 10 degrees within
# 30 of the facing (the first frame); the deepest of them is what the room shows ahead. 62 of the 71 show VIEW_DEEP or
# more, or nothing within LIMIT_TURN of the way in that shows twice as deep; the 9 that do not are a ship's hold, a
# cellar and keeps, no town room. An arrival that faces a near wall while the room opens to its side is that fault.
VIEW_Z = 100.0
VIEW_DEEP = 400.0     # under this ahead (5.7 m) ...
VIEW_GAIN = 2.0       # ... while a heading within LIMIT_TURN of the way in shows this many times as deep
LIMIT_TURN = 60.0     # arrivals.LIMIT: how far from the way in an arrival may face
VIEW_REACH = 1500.0


def _first_hit(o: np.ndarray, d: np.ndarray, T: np.ndarray, reach: float = VIEW_REACH) -> float:
    """How far along o + s d the ray first meets any of triangles T (either face): reach when it meets none."""
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - T[:, 0]
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * d).sum(1) * inv
    t = (e2 * q).sum(1) * inv
    m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.5) & (t <= reach)
    return float(t[m].min()) if m.any() else reach


def _deepest(o: np.ndarray, heading: float, T: np.ndarray) -> float:
    """The deepest a player sees in the first frame facing `heading` (radians): the longest of the rays every 10
    degrees within 30 of it."""
    return max(_first_hit(o, np.array([np.sin(heading + np.radians(a)), np.cos(heading + np.radians(a)), 0.0]), T)
               for a in range(-30, 31, 10))


def room_view(at, heading: float, T: np.ndarray, to: dict) -> tuple[float, float, float] | None:
    """(what the arrival shows ahead, what the best heading within LIMIT_TURN of the way in shows, that heading in
    degrees) when the arrival faces a near wall while the room opens to its side, else None. The way in is the line
    from the drawn leaf of the door one came in by (`to`) to the arrival; T the room's triangles (real geometry)."""
    from tools.places.draft import arrivals
    if T is None or not len(T):
        return None
    at = np.asarray(at, float)
    leaf = arrivals.leaf_at(to)
    if float(np.hypot(at[0] - leaf[0], at[1] - leaf[1])) < arrivals.NEAR:
        return None
    o = at + np.array([0.0, 0.0, VIEW_Z])
    T = T[(T[:, :, 2].min(1) <= o[2] + 1) & (T[:, :, 2].max(1) >= o[2] - 1)]      # every ray is level: it meets only what crosses its height
    deep = _deepest(o, heading, T)
    if deep >= VIEW_DEEP or deep >= VIEW_REACH:
        return None
    way = float(np.arctan2(at[0] - leaf[0], at[1] - leaf[1]))
    best, toward = deep, heading
    for a in range(-int(LIMIT_TURN), int(LIMIT_TURN) + 1, 10):
        h = way + np.radians(a)
        got = _deepest(o, h, T)
        if VIEW_REACH > got > best:
            best, toward = got, h
    if best < VIEW_GAIN * deep:
        return None
    return deep, best, float(np.degrees(toward)) % 360


def makers_arrival(r: dict, room_doors: list[dict], at, bundles: Path | None = None) -> bool:
    """Whether a door's arrival into its room is its maker's own: the source door that leads to the room door's own
    source ref sets the same point (within SEAT_POS)."""
    to = next((x for x in room_doors if x.get("id") == (r.get("door") or {}).get("to_ref")), None)
    src = (to or {}).get("src") or (to or {}).get("id")
    if not src:
        return False
    from tools.places.draft import arrivals
    return any(float(np.linalg.norm(np.subtract(p_[:2], at[:2]))) <= SEAT_POS
               for p_, _ in arrivals.makers_arrivals(bundles).get(src, []))


def arrivals_in_rooms(place_id: str, places: Path | None = None, scene=None, spaces: set[str] | None = None) -> list[str]:
    """Every arrival into a room (a street door's to_pos) stands on the room's floor, read from its pieces' triangles
    (an upward face within 48 of its feet), with a body's room round it at chest height: an arrival on a
    door wall's plane stands in the wall, outside the shell, where the player is wedged and cannot walk; and what the
    room shows ahead on arriving (room_view), the maker's own arrival too."""
    from tools.places.draft import geom, io, rowcache
    from tools.places.look import piecekeep
    pdir = (places or io.PLACES) / place_id
    if scene is None and pdir.parent.resolve() != io.PLACES.resolve():
        return []       # the studio's scene draws only the project's own places (a test's fixture has none to draw)
    ext = pdir / "spaces" / "exterior" / "refs.jsonl"
    rows = [r for r in io.read_jsonl(ext) if (r.get("door") or {}).get("to_space") not in (None, "exterior")
            and (r.get("door") or {}).get("to_pos") and not r.get("removed")
            and (spaces is None or r["door"]["to_space"] in spaces)] if ext.exists() else []
    said: dict[str, list[str]] = {}
    for sp in dict.fromkeys(r["door"]["to_space"] for r in rows):
        if scene is None:
            try:
                sc = _room_scene(place_id, sp)
            except Exception:   # noqa: BLE001 - a room the scene cannot draw is the rooms check's
                continue
        else:
            sc = scene(sp)
        # what has a body (draft.geom.solid): a mist or a marker is no wall one faces or is wedged by
        built = [{k: p.get(k) for k in ("base", "model", "m")} for p in sc.pieces if p.get("model") and p.get("kind")
                 not in ("door", "clutter", "light", "actor") and geom.solid({"model": p["model"]})]
        leaves = [{k: p.get(k) for k in ("id", "pos", "m")} for p in sc.pieces if p.get("kind") == "door"]
        known = {b: sc.bases.get(b) or {} for b in sorted({p["base"] for p in built if p.get("base")})}
        f = pdir / "spaces" / sp / "refs.jsonl"
        try:
            composed = place_inputs(place_id, places, space=sp)[0]
        except (OSError, ValueError, KeyError):   # a place with no source to compose its room from
            composed = []
        held = composed + (io.read_jsonl(f) if f.exists() else [])
        ins = [r for r in rows if r["door"]["to_space"] == sp]
        given = {r["id"]: (next((x for x in held if x.get("id") == r["door"].get("to_ref") and x.get("pos")), None),
                           makers_arrival(r, held, np.asarray(r["door"]["to_pos"], float))) for r in ins}
        meshes = [piecekeep.mesh_key(p) for p in built]
        ask = functools.partial(_room_arrivals, sp, ins, built, leaves, known, given)
        said.update(ask() if scene is not None or None in meshes else rowcache.cached(
            f"draft-arrivals/{place_id}.{sp}", ask, args=[piecekeep.row(x) for x in (ins, built, leaves, known, given)] + meshes))
    return [t for r in rows for t in said.get(r["id"], [])]


def _room_arrivals(sp: str, rows: list[dict], built: list[dict], leaves: list[dict], bases: dict,
                   given: dict) -> dict[str, list[str]]:
    """What `arrivals_in_rooms` says of each door into one room, by the door's id, from its pieces with a body (`built`),
    its doors (`leaves`) and, for each door, its partner's row and whether the arrival is the maker's own (`given`): all it
    reads is handed to it, so its answer is kept by them."""
    from tools.places import surfaces
    ts = [t for p in built for _, t in surfaces._shapes(p, bases)]
    T = np.concatenate(ts) if ts else None
    said: dict[str, list[str]] = {}
    if T is None:
        return said
    for r in rows:
        at, out = np.asarray(r["door"]["to_pos"], float), said.setdefault(r["id"], [])
        near = T[(np.abs(T[:, :, 0].mean(1) - at[0]) < 400) & (np.abs(T[:, :, 1].mean(1) - at[1]) < 400)]
        fl = _floor_over(near, at + np.array([0.0, 0.0, 48.0]), at[2] - 48.0)
        if fl is None:
            out.append(f"door {r['id']} (to {sp}): its arrival {at[0]:.0f},{at[1]:.0f},{at[2]:.0f} stands over no "
                       f"floor of the room: the player lands outside its shell")
            continue
        rz = float((r["door"].get("to_rot") or [0, 0, 0])[2])
        fwd = np.array([np.sin(rz), np.cos(rz), 0.0])
        to_row, theirs = given[r["id"]]
        if to_row is not None:
            seen = room_view(at, rz, T, to_row)
            if seen is not None:
                deep, best, toward = seen
                out.append(f"door {r['id']} (to {sp}): on arriving the player faces a wall {deep:.0f} away while the "
                           f"room opens {best:.0f} away at heading {toward:.0f} (Skyrim's rooms show {VIEW_DEEP:.0f} or "
                           f"more ahead, or no deeper view within {LIMIT_TURN:.0f} degrees of the way in): turn the "
                           f"arrival toward the room or set it further in")
        if theirs:
            continue      # the maker's own arrival into its own room, carried with the room: kept as designed
        if surfaces._hits(at + np.array([0.0, 0.0, 100.0]), fwd, near, CLEAR_AHEAD):
            out.append(f"door {r['id']} (to {sp}): on arriving the player faces a wall within {CLEAR_AHEAD:.0f} at "
                       f"{at[0]:.0f},{at[1]:.0f} (Skyrim's rooms leave at least {CLEAR_AHEAD:.0f} clear ahead): turn "
                       f"the arrival into the room or set it further in")
        to = next((x for x in leaves if x.get("id") == r["door"].get("to_ref")), None)
        tp = to.get("pos") if to is not None else None
        if tp is None and to is not None and to.get("m") is not None:
            tp = [to["m"][0][3], to["m"][1][3], to["m"][2][3]]
        if tp is not None:
            step = float(np.hypot(*(at[:2] - np.asarray(tp[:2]))))
            if not STEP_OUT[0] <= step <= STEP_OUT[1]:
                out.append(f"door {r['id']} (to {sp}): its arrival stands {step:.0f} from the room's door (Skyrim's "
                           f"stand {STEP_OUT[0]:.0f} to {STEP_OUT[1]:.0f} from it): set it a step in from that door")
        for h in (100.0,):
            c = at + np.array([0.0, 0.0, h])       # the faces a body's width round the chest: no short ray meets another
            by = near[((near.min(1) <= c + [BODY + 1, BODY + 1, 1]) & (near.max(1) >= c - [BODY + 1, BODY + 1, 1])).all(1)]
            for a in range(0, 360, 45):
                d = np.array([np.sin(np.radians(a)), np.cos(np.radians(a)), 0.0])
                if surfaces._hits(at + np.array([0.0, 0.0, h]), d, by, BODY) or \
                        surfaces._hits(at + np.array([0.0, 0.0, h]) + d * BODY, -d, by, BODY):
                    out.append(f"door {r['id']} (to {sp}): its arrival {at[0]:.0f},{at[1]:.0f} has a wall within "
                               f"{BODY:.0f} at {h:.0f} high (heading {a}): the player is wedged; set it a step into "
                               f"the room on open floor")
                    break
            else:
                continue
            break
    return said


def _floor_over(T: np.ndarray, o: np.ndarray, top: float) -> float | None:
    """The highest upward face of triangles T straight under o, between `top` and o: a floor laid over a hatch."""
    d = np.array([0.0, 0.0, -1.0])
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    up = np.cross(e1, e2)[:, 2] > 0
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = up & (np.abs(det) > 1e-9)
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - T[:, 0]
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * d).sum(1) * inv
    t = (e2 * q).sum(1) * inv
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (o[2] - t >= top - 0.5)
    return float(o[2] - t[hit].min()) if hit.any() else None


def name_faults(place_id: str, places: Path | None = None, locations: Path | None = None) -> list[str]:
    """The name a door shows on the way out of a room: the game writes the world's name, and the door-names plugin
    (skse/ArgoniaDoorNames) puts the city's in its place when the door's destination stands in a cell of the city's
    location, read from the persistent destination's own location. So every door out of a room to the ground lands in
    a cell of its place's location (the world's map, locations.json) and its partner outside is persistent."""
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place_id
    lf = locations or (io.BUNDLES.parents[1] / "newworld" / "plugin" / "map" / "locations.json")
    if not lf.exists():
        return []
    loc = next((x for x in json.loads(lf.read_text()).get("locations", []) if x.get("place") == place_id), None)
    if loc is None:
        return []
    cells = {tuple(c) for c in loc.get("cells") or []}
    ext = {r["id"]: r for r in io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl")} \
        if (pdir / "spaces" / "exterior" / "refs.jsonl").exists() else {}
    out = []
    for sp in spaces_of(place_id, places):
        if sp == "exterior":
            continue
        for r in io.read_jsonl(pdir / "spaces" / sp / "refs.jsonl"):
            d = r.get("door") or {}
            if r.get("kind") != "door" or r.get("removed") or d.get("to_space") != "exterior" or not d.get("to_pos"):
                continue
            c = (int(np.floor(d["to_pos"][0] / 4096.0)), int(np.floor(d["to_pos"][1] / 4096.0)))
            if c not in cells:
                out.append(f"door {r['id']} (in {sp} to exterior): its name out reads the world's, not "
                           f"{loc.get('name')}: it lands in cell {c}, outside {loc.get('name')}'s location")
            partner = ext.get(d.get("to_ref"))
            # a pair of load doors is built persistent both sides (build.py, the door pairs); a partner that does not
            # lead back is built as a plain door and must carry the flag itself
            paired = (partner or {}).get("door", {}).get("to_ref") == r["id"] if partner is not None else False
            if partner is not None and "persistent" not in (partner.get("flags") or []) and not paired:
                out.append(f"door {r['id']} (in {sp} to exterior): its partner {partner['id']} outside is not "
                           f"persistent, so the game cannot read the city it stands in for its name")
    return out


def room_mesh(sdir: Path, bundles: Path) -> tuple[list, list]:
    """A copied room's carried walking mesh: (vertices, triangles), its room's part of a shared cell, else every
    navmesh of its source cell."""
    from tools.places.draft import interiors, io
    sj = sdir / "space.json"
    info = json.loads(sj.read_text()) if sj.exists() else {}
    copy_of = info.get("copy_of")
    if not copy_of or "/" not in copy_of:
        return [], []
    if info.get("room"):
        m = (interiors._partition(copy_of).get(info["room"]) or {}).get("mesh") or {}
        return list(m.get("verts") or []), [list(t)[:3] for t in m.get("tris") or []]
    bid, cell = copy_of.split("/", 1)
    f = bundles / f"src.{bid}" / "spaces" / cell / "navmesh.jsonl"
    V, T = [], []
    for n in io.read_jsonl(f) if f.exists() else []:
        off = len(V)
        V += n.get("verts") or []
        T += [[off + t[0], off + t[1], off + t[2]] for t in n.get("tris") or []]
    return V, T


def islands(V: list, T: list) -> list[int]:
    """Each triangle's island: triangles joined by a shared vertex (by position, across navmeshes)."""
    key = {}
    vid = [key.setdefault((round(v[0]), round(v[1]), round(v[2])), len(key)) for v in V]
    parent = list(range(len(key)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for t in T:
        a = find(vid[t[0]])
        for i in t[1:]:
            b = find(vid[i])
            if a != b:
                parent[b] = a
    return [find(vid[t[0]]) for t in T]


def island_at(V: list, T: list, isl: list[int], pos) -> int | None:
    """The island of the triangle a standing point is on (the nearest within the build's reach of a stop)."""
    best = None
    for k, t in enumerate(T):
        cx = sum(V[i][0] for i in t) / 3
        cy = sum(V[i][1] for i in t) / 3
        cz = sum(V[i][2] for i in t) / 3
        dd = math.hypot(cx - pos[0], cy - pos[1])
        if dd <= 2 * STAND_PLAN and abs(cz - pos[2]) <= STAND_Z and (best is None or dd + abs(cz - pos[2]) < best[0]):
            best = (dd + abs(cz - pos[2]), isl[k])
    return best[1] if best else None


STAND_PLAN, STAND_Z = 96.0, 128.0     # a standing point is on a mesh within these (the build's COVER_PLAN, COVER_Z)


DOOR_ABOVE_FLOOR = 16.0   # a room door's foot this far above its home floor stands on a step


def floor_z(V: list, T: list, isl: list[int], homes: set, pos) -> float | None:
    """The height of the room's home floor (an island holding its beds) nearest a point, within reach in plan."""
    best = None
    for k, t in enumerate(T):
        if isl[k] not in homes:
            continue
        cx = sum(V[i][0] for i in t) / 3
        cy = sum(V[i][1] for i in t) / 3
        cz = sum(V[i][2] for i in t) / 3
        dd = math.hypot(cx - pos[0], cy - pos[1])
        if dd <= 2 * STAND_PLAN and (best is None or dd + abs(cz - pos[2]) < best[0]):
            best = (dd + abs(cz - pos[2]), cz)    # the nearest floor: a room's upper storey is its own floor
    return best[1] if best else None

def pair_faults(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    """Every load door outside leads to our room and our room's door leads back to it: a door whose leaf was put back
    from its maker keeps the pair our place files give it, never the source's interior."""
    from tools.places.draft import io
    places, bundles = places or io.PLACES, bundles or io.BUNDLES
    pdir = places / place_id
    rooms = {sp: None for sp in spaces_of(place_id, places) if sp != "exterior"}
    out = []
    for r in io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl"):
        d = r.get("door") or {}
        sp = d.get("to_space")
        if r.get("kind") != "door" or r.get("removed") or sp in (None, "exterior"):
            continue
        if sp not in rooms:
            out.append(f"door {r['id']} (in exterior to {sp}): leads to {sp}, no room of ours")
            continue
        if rooms[sp] is None:     # the room's own rows hold its pairing (draft add writes it there)
            rooms[sp] = [q for q in io.read_jsonl(pdir / "spaces" / sp / "refs.jsonl") if not q.get("removed")]
        back = next((q for q in rooms[sp] if q.get("id") == d.get("to_ref") or
                     (q.get("door") or {}).get("to_ref") == r["id"]), None)
        to = (back.get("door") or {}).get("to_ref") if back else None
        if back is None or (to != r["id"] and r.get("serves") != to):   # rule 6: the room leads out by the maker's door
            out.append(f"door {r['id']} (in exterior to {sp}): our room's door does not lead back to it")
    return out

def arrival_faults(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    """Every way into a room lands on the island of its carried walking mesh that holds the room's beds: the in-room
    arrival of each door out (its row's `arrival`), the landing of each door in (the outside door's `to_pos`) and the
    door's own foot, where the build links it to the mesh. A door raised onto its threshold step links to the step's
    island, and nobody reaches a bed."""
    from tools.places.draft import interiors, io
    places, bundles = places or io.PLACES, bundles or io.BUNDLES
    pdir = places / place_id
    ext = io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl") if (pdir / "spaces" / "exterior" / "refs.jsonl").exists() else []
    out = []
    for sp in spaces_of(place_id, places):
        if sp == "exterior":
            continue
        V, T = room_mesh(pdir / "spaces" / sp, bundles)
        if not T:
            continue
        isl = islands(V, T)
        refs, sbases = room_refs(pdir / "spaces" / sp, io.read_jsonl(pdir / "spaces" / sp / "refs.jsonl"), bundles)
        rb = with_catalogue(refs, sbases)
        beds = [r for r in refs if r.get("pos") and r.get("kind") == "furniture" and interiors.is_bed(rb.get(r.get("base")) or {})]
        homes = {island_at(V, T, isl, b["pos"]) for b in beds} - {None}
        if not homes:
            continue
        lands = [(r["id"], (r.get("door") or {}).get("arrival")) for r in refs if r.get("kind") == "door"
                 and (r.get("door") or {}).get("arrival")]
        lands += [(r["id"], (r.get("door") or {}).get("to_pos")) for r in ext if (r.get("door") or {}).get("to_space") == sp]
        # the door itself: the build links it to the walking mesh at its foot; a door raised off the floor its home
        # island holds (onto a threshold step) is linked to the step's own mesh when the room is meshed again
        for r in refs:
            if r.get("kind") != "door" or not r.get("pos") or (r.get("door") or {}).get("to_space") != "exterior":
                continue
            got = _pose_pts(r, rb.get(r.get("base")) or {})
            foot = float(got[0][:, 2].min()) if got is not None else None
            fz = floor_z(V, T, isl, homes, r["pos"])
            if foot is not None and fz is not None and foot - fz > DOOR_ABOVE_FLOOR:
                out.append(f"door {r['id']} (in {sp}): its foot stands {foot - fz:.0f} above the floor of the room's "
                           f"walking mesh (limit {DOOR_ABOVE_FLOOR:.0f}): raised onto a step, the build links it to the "
                           f"step's mesh and nobody reaches the beds; seat it on the floor, its arrival on the floor")
        for did, at in lands:
            if not at or len(at) < 3:
                continue
            i = island_at(V, T, isl, at)
            if i is not None and i not in homes:
                out.append(f"door {did} (into {sp}): its arrival {[round(v) for v in at]} lands on an island of the room's "
                           f"walking mesh that holds none of its beds (a step or a ledge): set it on the room's floor")
    return out + (arch_arrivals(*place_inputs(place_id, places, bundles)[:2]) if ext else [])


def arch_arrivals(refs: list[dict], bases: dict) -> list[str]:
    """A door's step-out point stands out in front of its frame, on the street, never inside the arch round it: the
    walking mesh inside a vestibule's arch is cut off from the street's, so one stepping out there is stranded, and the
    rooms the door leads to are cut off with it (a ruin door put back on a vestibule's back wall took its arrival into
    the arch)."""
    out = []
    for d in refs:
        arr = (d.get("door") or {}).get("arrival")
        if d.get("kind") != "door" or d.get("removed") or not arr or not d.get("pos"):
            continue
        fr = frame_of(d, refs, bases)
        got = _pose_pts(fr, bases.get(fr.get("base")) or {}) if fr else None
        if got is None:
            continue
        n = np.subtract(arr[:2], d["pos"][:2])
        if float(np.linalg.norm(n)) < 1:
            continue
        n = n / np.linalg.norm(n)
        P = got[0]
        # the frame's front, along the way out, over the opening's width only (its own walls either side)
        z0 = float(arr[2])     # the arch's walls at a body's height, never a porch roof or eave over the step
        side = (np.abs((P[:, 0] - d["pos"][0]) * -n[1] + (P[:, 1] - d["pos"][1]) * n[0]) < PERSON_W + 24) \
            & (P[:, 2] > z0 + 16) & (P[:, 2] < z0 + PERSON_H)
        if not side.any():
            continue
        front = float(((P[side, :2] - np.asarray(d["pos"][:2])) @ n).max())
        ahead = float(np.dot(np.subtract(arr[:2], d["pos"][:2]), n))
        from tools.places.reach import ACTOR_RADIUS   # a body standing there clears the frame
        if ahead < front + ACTOR_RADIUS:
            out.append(f"door {d['id']} (in exterior): its step-out point {[round(v) for v in arr]} stands "
                       f"{front + ACTOR_RADIUS - ahead:.0f} short of clear of its frame (a body's radius out from its "
                       f"front), in the arch whose walking mesh is apart from the street's: set it out on the street in "
                       f"front of the frame (restoredoor keeps the arrival the door had)")
    return out

def norm(bundle_ids: list[str]) -> list[dict]:
    """Every outside load door of the named source bundles (Skyrim's and the source mods' places as authored),
    measured and outlined: the limits above are Skyrim's towns' 90th percentiles of these."""
    from tools.places.draft import io
    rows = []
    for bid in bundle_ids:
        b = io.load(bid)
        if b.exterior is None:
            continue
        refs = b.exterior.refs
        bases = with_catalogue(refs, b.bases)
        try:
            g = b.ground
        except Exception:  # noqa: BLE001 - a bundle with no ground is measured without it
            g = None
        for d in load_doors(refs):
            m = measure(d, refs, bases, g)
            ol = outline(d, refs, bases, g, m["_pose"]["out"]) if m else None
            if m:
                rows.append({"bundle": bid, **{k: v for k, v in m.items() if not k.startswith("_")},
                             "outline": ol, "findings": findings(m, ol)})
    return rows


def cache_verify(bundles: Path | None = None) -> list[str]:
    """The source readings kept across runs (pairs, the door and built indices) read again from the bundles: any one
    that differs is a red of the cache, and its kept results are dropped so the next run reads afresh."""
    import shutil
    from tools.places.draft import arrivals, rowcache
    bad = []
    for name, build, kept in (("doors-makers-arrivals", arrivals.makers_arrivals_build, arrivals.makers_arrivals),
                              ("doors-pairs", _pairs, pairs), ("doors-src-index", _src_index_build, _src_index),
                              ("doors-built-index", _built_index_build, _built_index)):
        arrivals._MAKERS.clear()
        _PAIRS.clear()
        _SRC.clear()
        _SRC_SPACE.clear()
        if build(bundles) != kept(bundles):
            bad.append(f"doors cache: {name} differs from a fresh reading of the bundles: its kept results dropped")
            shutil.rmtree(rowcache.root() / name, ignore_errors=True)
    return bad


def main(argv=None) -> int:
    """python3 -m tools.places.draft.doors [place_id ...] | --norm [bundle_id ...] | --json [place_id ...]"""
    from tools.places.draft import io
    args = list(argv if argv is not None else sys.argv[1:])
    if "--cache-verify" in args:   # the shared test's whole run: the kept source readings against a fresh reading
        bad = cache_verify()
        print("\n".join(bad) or "doors cache: the kept source readings equal a fresh reading")
        return 1 if bad else 0
    if "--norm" in args:
        ids = [a for a in args if a != "--norm"] or sorted(p.name for p in io.BUNDLES.iterdir() if p.name.startswith("src."))
        for r in norm(ids):
            print(json.dumps(r, default=str))
        return 0
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    from tools.places import variant   # the one lister of the game's places
    ids = args or variant.game_places(io.PLACES)
    bad = 0
    for pid in ids:
        pdir = io.PLACES / pid
        found, problems = accepted_split(place_faults(pid), pdir)   # what the draft check reads: accepted rows apart
        from tools.places.draft import arrivals
        fail, held = owed_split(found, pdir, stale=True, also=arrivals.faults(arrivals.rows_of(pdir)))
        fail += problems
        o = owed(pdir)
        for f in fail:
            print(json.dumps({"place": pid, "finding": f, "owed": None}) if as_json else f"{pid} FAIL {f}")
        for f in held:
            row = o[door_of(f)]
            print(json.dumps({"place": pid, "finding": f, "owed": row}) if as_json
                  else f"{pid} owed to {row['fault']} ({row.get('cure')}): {f}")
        bad += len(fail)
        print(f"{pid}: {len(fail)} failing, {len(held)} owed to open fault rows", file=sys.stderr)
    return 1 if bad else 0


# ---------- re-seating the doors of a changed surround ----------

RESEAT_REACH = 400.0   # a door this near a changed built piece (a shell, a frame, a doorway) is re-seated with it


def reseat_ops(place_id: str, changed: set, places: Path | None = None, bundles: Path | None = None
               ) -> tuple[list[dict], list[str], list[str]]:
    """The doors of a surround that changed (rehoused, swapped, added, moved or raised whole) seated again by the code
    `restoredoor` uses: each the leaf of the frame it now stands in, at that frame's maker's pose; a door with no frame
    keeps its own source row's leaf where it stands. (ops, refused, done): ref.move ops for the doors that move, the
    doors no maker's pair decides (to do by hand), and a line for each door seated."""
    from tools.places import layout
    from tools.places.look import verbs
    ops, refused, done = [], [], []
    if not changed:
        return ops, refused, done
    for sp in spaces_of(place_id, places):
        try:
            refs, bases, _ = place_inputs(place_id, places, bundles, space=sp)
        except (FileNotFoundError, OSError):     # a place whose sources are not in this tree (a test's): nothing to seat
            continue
        ids = {r.get("id") for r in refs if r.get("id") in changed or r.get("src") in changed}
        # what the placing tool put in a room (`layout`: a sconce, a shelf, a table) is furnishing, never a surround
        moved = [r for r in refs if r.get("id") in ids and r.get("pos") and r.get("kind") in BUILT
                 and not layout.OURS.search(str(r["id"]).split(".")[-1])]
        for d in doors_of(refs):
            if not d.get("pos"):
                continue
            # a kit's door stands in the kit's own building as its maker set it: only a piece of the kit is its surround
            near = d["id"] in ids or any(
                float(np.linalg.norm(np.subtract(m["pos"], d["pos"]))) <= RESEAT_REACH for m in moved
                if m.get("kit") or not d.get("kit"))
            if not near:
                continue
            fr = frame_of(d, refs, bases)
            leaf = source_leaf(fr) if fr is not None else None
            if leaf is None:
                own = own_leaf(d, bundles) if d.get("src") else None
                if own is None:
                    if d["id"] in changed:     # the hand seated this very door: its seat is the hand's, looked at
                        done.append(f"{d['id']} in {sp}: seated by hand where the session set it (no maker's pair "
                                    f"decides)")
                    elif fr is not None or (d.get("door") or {}).get("to_space"):
                        refused.append(f"{d['id']} in {sp}: no maker's leaf for the frame it stands in; seat it by hand "
                                       f"(look {place_id} restoredoor/fitleaf, then look)")
                    continue
                leaf = dict(own, pos=list(d["pos"]), rot=list(d.get("rot") or [0, 0, 0]))
            dyaw = abs((float(leaf["rot"][2]) - float((d.get("rot") or [0, 0, 0])[2]) + np.pi) % (2 * np.pi) - np.pi)
            if leaf["base"] == d.get("base") and float(np.linalg.norm(np.subtract(leaf["pos"], d["pos"]))) <= 2 \
                    and dyaw <= 0.01 and abs(float(leaf["scale"]) - float(d.get("scale") or 1)) <= 0.005:
                continue
            keys = ("base", "pos", "rot", "scale")
            op = {"op": "ref.move", "space": sp, "id": d["id"], "call": "fault",
                  "before": {k: d.get(k) for k in keys},
                  "after": {"base": leaf["base"], "pos": leaf["pos"], "rot": leaf["rot"], "scale": leaf["scale"]}}
            if verbs.keeps_arrival(d, leaf["pos"]):
                op["keep_arrival"] = True
            ops.append(op)
            done.append(f"{d['id']} in {sp}: seated as {(bases.get(leaf['base']) or {}).get('edid') or leaf['base']} "
                        f"at {leaf['scale']} ({leaf.get('why', 'its own source leaf')})")
    return ops, refused, done


def reseat(place_id: str, changed: set, why: str, places: Path | None = None, bundles: Path | None = None) -> dict:
    """reseat_ops written as one agent save (the path of `look commit`); raises naming the doors to do by hand."""
    ops, refused, done = reseat_ops(place_id, changed, places, bundles)
    got = {"reseated": done}
    if ops:
        from tools.places.look.verbs import write_agent_save
        got["save"] = write_agent_save(place_id, [ops], f"doors re-seated in the surround they stand in: {why}",
                                       places, bundles)
    for line in done:
        print(f"doors: {line}", file=sys.stderr)
    if refused:
        raise ValueError("doors to seat by hand (no maker's pair decides): " + "; ".join(refused))
    return got


WRITTEN_BACK_DEPTH = 60   # main's commits of a space's rows read back for an older door row


def written_back(place_id: str, places: Path | None = None, base: str = "origin/main") -> list[str]:
    """A change never writes back an older door row: a door row this change sets (the working tree against `base`) to
    exactly what an earlier commit of `base` held, after `base` changed it since, is a batch or a rebase that took its
    own stale copy (Helstrom's raise batches put two restored doors back to the leaves they had before)."""
    import os
    import subprocess
    from tools.places.draft import io
    base = os.environ.get("GATE_BASE") or base
    pdir = (places or io.PLACES) / place_id
    out = []
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        rel = str(f.relative_to(pdir))
        try:
            now_txt = subprocess.run(["git", "-C", str(pdir), "show", f"{base}:./{rel}"], capture_output=True,
                                     text=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return out
        if now_txt.returncode:
            continue
        main_rows = {r.get("id"): r for r in (json.loads(x) for x in now_txt.stdout.splitlines() if x.strip())}
        mine = [r for r in io.read_jsonl(f) if r.get("kind") == "door" and r.get("id") in main_rows
                and r != main_rows[r["id"]]]
        if not mine:
            continue
        shas = subprocess.run(["git", "-C", str(pdir), "log", f"-{WRITTEN_BACK_DEPTH}", "--format=%H", base, "--",
                               rel], capture_output=True, text=True, timeout=60).stdout.split()[1:]
        for sha in shas:
            old = subprocess.run(["git", "-C", str(pdir), "show", f"{sha}:./{rel}"], capture_output=True, text=True,
                                 timeout=60)
            if old.returncode:
                continue
            rows = {}
            for x in old.stdout.splitlines():
                if x.strip():
                    r = json.loads(x)
                    rows[r.get("id")] = r
            for r in list(mine):
                if rows.get(r["id"]) == r:
                    out.append(f"door {r['id']} (in {f.parent.name}): this change writes back the row it had at "
                               f"{sha[:9]}, which main has changed since; take main's row and make your change on it")
                    mine.remove(r)
            if not mine:
                break
    return out

if __name__ == "__main__":
    sys.exit(main())
