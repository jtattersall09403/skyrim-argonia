"""Each outside load door fits the building it opens: `draft check` step 14d, and the look session's `doorfit` op.

    python3 -m tools.places.draft.doorfit [place_id ...]              # each place's door measures and findings
    python3 -m tools.places.draft.doorfit --baseline [place_id ...]   # write today's findings as owed (doorfit_owed.jsonl)
    python3 -m tools.places.draft.doorfit --norm [bundle_id ...]      # measure the source and Skyrim doors (the norm)

Everything is read from the models' triangles in their real pose (shape.model's surface cloud), never a box. In the
door's own frame (u along its width, n out to the street, z up) the check finds the building the door opens (the
solid piece with the most surface beside the door, in its plane), the frame round it (a piece named doorway or frame
within FRAME_NEAR), and reads:

- the WALL face beside the door (the street-most surface at mid height either side of the door) and its thickness;
- the OPENING: the gap in the wall round the door's middle (its width) and its head (the lowest wall underside above
  the sill inside the door's width); none when the wall has no hole there (the door hides a solid wall);
- the EAVE at that spot: the lowest down-facing surface of the building above the door's sill, from the wall to
  EAVE_REACH in front of it, inside the door's width;
- the FLOOR it is entered from: the highest up-facing surface (any piece, or the ground) from 16 to 96 units in front.

A finding, each limit set from how Skyrim's and the source mods' own doors sit on their houses (`--norm`, the
numbers beside the limits below): the door's or its frame's head above the eave by more than HEAD_OVER; the door wider
or taller than its opening by more than OPEN_W_OVER or OPEN_H_OVER; the frame standing proud of the wall by more than PROUD_MAX; the
door's plane off the wall's by more than PLANE_OFF; the sill above the floor by more than SILL_MAX (a step up);
a leaf outside HEIGHT_MIN to HEIGHT_MAX tall or WIDTH_MIN to WIDTH_MAX wide; less than HEADROOM_MIN over the way in
(a person is PERSON_H tall).

A ratchet as edges.py: a place's findings owed when the row came in are listed in doorfit_owed.jsonl; only a new one
fails, and its agent cures an owed one and deletes its row.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

# The limits (units; 70 a metre), from the norm (`--norm`): the 191 house-sized outside load doors (leaf 140 to 260
# tall, a building found) of Skyrim.esm's towns and the source mods' places as authored, 44 of them Skyrim's. Each
# limit is that spread's 90th percentile (5th for headroom) plus the cloud's 8-unit error: a door past it sits worse
# than nine in ten of the sources' own. (90th percentiles: head over eave 85, frame proud 37, door in front of its
# wall 48, sill 2; width and height over a shown opening 29 and 9; leaf height 165 to 223 (5th to max), width 96 to
# 198; headroom 5th percentile 109.)
HEAD_OVER = 93.0      # a door or frame head this far above the eave or lintel at its spot
OPEN_W_OVER = 32.0    # a door this much wider than its building's own opening
OPEN_H_OVER = 24.0    # a door this much taller than its building's own opening
PROUD_MAX = 45.0      # a frame standing this far proud of the wall face
PLANE_OFF = 56.0      # a door's plane this far off the wall face (either way)
SILL_MAX = 10.0       # a sill this high above the floor it is entered from
PERSON_H = 128.0      # the player standing: Skyrim's skeleton at race height 1.0 (a man's 1.83 m at 70 units a metre)
PERSON_W = 48.0       # the player's body across the shoulders
APPROACH = 128.0      # the way to the door: this far out past the wall face
HEIGHT_MIN, HEIGHT_MAX = 160.0, 232.0   # a door's leaf: the norm's 5th percentile to its tallest, less and plus 8
WIDTH_MIN, WIDTH_MAX = 88.0, 208.0
HEADROOM_MIN = 101.0  # the lowest built thing over the way in, above the floor: the norm's 5th percentile (109) less 8

STEP_NEAR = 400.0     # a loose piece this near may be the step a door is entered from
BUILT = {"building", "static"}   # what a door is set in and walked under (never clutter, a tree or furniture)
FRAME_RE = re.compile(r"doorway|doorframe|door_frame|frame", re.I)
FRAME_NEAR = 160.0
NEAR = 1200.0
EAVE_REACH = 96.0      # the eave line: the lowest of the building in front of its wall face, this near it
WALL_SEEK = 192.0     # the wall is sought this far either side of the door's plane
OWED = "doorfit_owed.jsonl"


def _pose_pts(ref: dict, base: dict) -> tuple[np.ndarray, np.ndarray] | None:
    """The ref's surface cloud and normals in the world, or None for a model with no readable mesh."""
    from tools.places import shape, xform
    from tools.places.draft import geom
    if not geom.solid(base):
        return None
    m = shape.model(base.get("model"))
    if not m.mesh:
        return None
    P, N = m.D
    if not len(P):
        return None
    R = np.asarray(xform.rotation(ref.get("rot") or [0, 0, 0]), float)
    s = float(ref.get("scale") or 1.0)
    return np.asarray(P, float) @ R.T * s + np.asarray(ref["pos"], float), np.asarray(N, float) @ R.T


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


def measure(door: dict, refs: list[dict], bases: dict, ground=None) -> dict | None:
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
    if arr and len(arr) >= 2:              # the street is where one steps out of the door
        a = _local(np.asarray([[arr[0], arr[1], arr[2] if len(arr) > 2 else o[2]]], float), o, yaw)[0]
        out_sign = 1.0 if a[1] > nd else -1.0
    elif bld is not None:                  # else the side away from the building's mass
        out_sign = -1.0 if np.median(bld[2][:, 1]) > nd else 1.0
    m = {"door": door["id"], "door_model": dbase.get("edid") or dbase.get("model"), "frame": fname,
         "building": (bld[1].get("edid") or bld[1].get("model")) if bld else None,
         "width": round(W, 1), "height": round(H, 1)}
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
        k = (N[:, 2] > 0.7) & (n > 16) & (n < 96) & (np.abs(L[:, 0] - uc) < W / 2) & (L[:, 2] < 48) & (L[:, 2] > -200)
        if k.any():
            tops.append(float(L[k, 2].max()))
    if ground is not None:
        c, s = np.cos(yaw), np.sin(yaw)
        for t in (32.0, 64.0):
            x = o[0] - s * t * out_sign
            y = o[1] + c * t * out_sign
            h = ground.height(x, y)
            if h is not None and h - o[2] < 48:
                tops.append(float(h - o[2]))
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
    m["_pose"] = {"yaw": yaw, "out": out_sign, "frame": frame_id,
                  "building": bld[0]["id"] if bld is not None else None}
    m["person"] = {"height_x": round(H / PERSON_H, 2), "width_x": round(W / PERSON_W, 2),
                   "headroom_x": round(m["headroom"] / PERSON_H, 2) if "headroom" in m else None}
    return m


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
    return {"head_over": HEAD_OVER, "open_w_over": OPEN_W_OVER, "open_h_over": OPEN_H_OVER, "proud_max": PROUD_MAX, "plane_off": PLANE_OFF,
            "sill_max": SILL_MAX, "person_h": PERSON_H, "person_w": PERSON_W, "height": [HEIGHT_MIN, HEIGHT_MAX],
            "width": [WIDTH_MIN, WIDTH_MAX], "headroom_min": HEADROOM_MIN}


def findings(m: dict) -> list[str]:
    """The measured door's faults against the limits."""
    out = []
    head = max(m["height"], m.get("frame_head") or 0.0)
    if "eave" in m and head - m["eave"] > HEAD_OVER:
        out.append(f"head {head:.0f} above the eave {m['eave']:.0f} by {head - m['eave']:.0f} (limit {HEAD_OVER:.0f})")
    shows = (m.get("plane_off") or 0.0) > 8.0     # a leaf behind or in its wall hides what passes its opening
    if shows and "open_w" in m and m["width"] - m["open_w"] > OPEN_W_OVER:
        out.append(f"width {m['width']:.0f} over the opening {m['open_w']:.0f} by {m['width'] - m['open_w']:.0f} "
                   f"(limit {OPEN_W_OVER:.0f})")
    if shows and "open_h" in m and m["height"] - m["open_h"] > OPEN_H_OVER:
        out.append(f"height {m['height']:.0f} over the opening {m['open_h']:.0f} by {m['height'] - m['open_h']:.0f} "
                   f"(limit {OPEN_H_OVER:.0f})")
    if (m.get("frame_proud") or 0) > PROUD_MAX:
        out.append(f"frame proud of the wall by {m['frame_proud']:.0f} (limit {PROUD_MAX:.0f})")
    if (m.get("plane_off") or 0) > PLANE_OFF:      # standing out in front of its wall (set back in a passage is not)
        out.append(f"door plane {m['plane_off']:+.0f} off the wall face (limit {PLANE_OFF:.0f})")
    if (m.get("sill") or 0) > SILL_MAX:
        out.append(f"sill {m['sill']:.0f} above the floor (limit {SILL_MAX:.0f})")
    if m["height"] < HEIGHT_MIN or m["height"] > HEIGHT_MAX:
        out.append(f"door {m['height']:.0f} tall for a person {PERSON_H:.0f} tall (Skyrim's doors: {HEIGHT_MIN:.0f} to "
                   f"{HEIGHT_MAX:.0f})")
    if m["width"] < WIDTH_MIN or m["width"] > WIDTH_MAX:
        out.append(f"door {m['width']:.0f} wide (Skyrim's doors: {WIDTH_MIN:.0f} to {WIDTH_MAX:.0f})")
    if "headroom" in m and m["headroom"] < HEADROOM_MIN:
        out.append(f"headroom {m['headroom']:.0f} on the way in, under a person's {PERSON_H:.0f} "
                   f"(limit {HEADROOM_MIN:.0f})")
    if m.get("building") is None:
        out.append("no building found beside the door")
    return out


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


METRIC = {"eave": lambda m: max(m["height"], m.get("frame_head") or 0.0) - m["eave"] if "eave" in m else None,
          "opening-width": lambda m: m["width"] - m["open_w"] if "open_w" in m else None,
          "opening-height": lambda m: m["height"] - m["open_h"] if "open_h" in m else None,
          "frame": lambda m: m.get("frame_proud"), "plane": lambda m: m.get("plane_off"),
          "sill": lambda m: m.get("sill"), "tall": lambda m: m["height"], "wide": lambda m: m["width"],
          "headroom": lambda m: -m["headroom"] if "headroom" in m else None,
          "building": lambda m: 0.0 if m.get("building") is None else None}
AS_SOURCE = 16.0      # a reading within this of the source's own for the same door is the source's arrangement


def kind_of(finding: str) -> str:
    return next((k for k, pat in KINDS if re.search(pat, finding)), finding.split()[0])


def _src_index(bundles: Path | None = None) -> dict:
    """Every source bundle's exterior door refs by id, with what measuring one in its own place needs."""
    from tools.places.draft import io
    if "ix" not in _SRC:
        ix = {}
        root = bundles or io.BUNDLES
        for bdir in sorted(root.iterdir()) if root.exists() else []:
            f = bdir / "spaces" / "exterior" / "refs.jsonl"
            if bdir.name.startswith("src.") and f.exists():
                for r in io.read_jsonl(f):
                    if r.get("door") and r.get("id"):
                        ix.setdefault(r["id"], bdir.name)
        _SRC["ix"] = ix
    return _SRC["ix"]


_SRC: dict = {}


def source_measure(door: dict, bundles: Path | None = None) -> dict | None:
    """The same door measured where its source place stands it, among the source's own pieces (None when the door
    was not carried from a source place)."""
    from tools.places.draft import io
    bid = _src_index(bundles).get(door.get("src") or "")
    if not bid:
        return None
    if bid not in _SRC:
        b = io.load(bid, bundles or io.BUNDLES)
        try:
            g = b.ground
        except Exception:  # noqa: BLE001 - a bundle with no ground is measured on its pieces alone
            g = None
        _SRC[bid] = (b.exterior.refs, b.bases, g)
    refs, bases, g = _SRC[bid]
    sd = next((r for r in refs if r.get("id") == door["src"]), None)
    return measure(sd, refs, with_catalogue(refs, bases), g) if sd else None


def as_source(finding: str, m: dict, sm: dict | None) -> bool:
    """A finding the source's own door shows the same (its reading within AS_SOURCE of ours): the source's
    arrangement, carried as it stands, never ours to cure."""
    if sm is None:
        return False
    k = kind_of(finding)
    f = METRIC.get(k)
    if f is None:
        return False
    a, b = f(m), f(sm)
    if a is not None and b is not None:
        return a - b <= AS_SOURCE
    # the source's leaf, no bigger than the source has it, where the source's own reading cannot be taken
    same_leaf = m["height"] - sm["height"] <= 8 and m["width"] - sm["width"] <= 8
    return same_leaf and k in ("eave", "tall", "wide")


def faults(refs: list[dict], bases: dict, ground=None, bundles: Path | None = None) -> list[str]:
    bases = with_catalogue(refs, bases)
    out = []
    for d in load_doors(refs):
        m = measure(d, refs, bases, ground)
        if m is None:
            continue
        sm = source_measure(d, bundles) if d.get("src") else None
        for f in findings(m):
            if as_source(f, m, sm):
                continue
            out.append(f"door {d['id']} ({m['door_model']} to {d['door']['to_space']}, frame {m['frame']}, "
                       f"building {m['building']}): {f}")
    return out


KINDS = (("eave", r"^head .* above the eave"), ("opening-width", r"^width .* over the opening"),
         ("opening-height", r"^height .* over the opening"), ("frame", r"^frame proud"), ("plane", r"^door plane"),
         ("sill", r"^sill "), ("tall", r"^door .* tall"), ("wide", r"^door .* wide"), ("headroom", r"^headroom"),
         ("building", r"^no building"))


def key_of(fault: str) -> str:
    """A finding's stable key: the door and the kind of misfit (its numbers move as the place changes)."""
    w = fault.split()
    f = fault.split("): ", 1)[1] if "): " in fault else fault
    kind = kind_of(f)
    return f"doorfit {w[1]} {kind}"


THROUGH = {"eave"}   # a leaf or frame passing up through what surrounds it: never owed on the baseline alone


def owed(pdir: Path) -> set[str]:
    """The owed keys. A finding of a door passing through its surround (THROUGH) is owed only with the `why` of
    someone who looked at it (a ship's hatch on its deck, read as an eave): a baseline never hides one."""
    f = pdir / OWED
    rows = [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()] if f.exists() else []
    return {r["key"] for r in rows if r["key"].split()[-1] not in THROUGH or str(r.get("why") or "").strip()}


def ratchet(found: list[str], pdir: Path) -> list[str]:
    o = owed(pdir)
    if o:
        print(f"  doorfit (14d): {sum(key_of(f) in o for f in found)} owed finding(s) left in {OWED}")
    return [f for f in found if key_of(f) not in o]


def place_inputs(place_id: str, places: Path | None = None, bundles: Path | None = None):
    from tools.places.draft import io
    places, bundles = places or io.PLACES, bundles or io.BUNDLES
    pdir = places / place_id
    place = json.loads((pdir / "place.json").read_text())
    src = io.load(f"src.{place['source_id']}", bundles)
    grd = io.load(f"ground.{place_id}", bundles)
    refs = io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl")
    from tools.places.seat import Ground
    return refs, with_catalogue(refs, io.place_bases(src, grd, place)), with_land(Ground.load(grd.path), pdir)


def with_land(ground, pdir: Path):
    """The ground as the build lays it: the place's land brush (land.jsonl) applied over its ground bundle, so a door
    set on a mound the brush raised is read on that mound."""
    from tools.places.draft import io
    ground.apply_patches(io.read_jsonl(pdir / "land.jsonl") if (pdir / "land.jsonl").exists() else [])
    return ground


def place_faults(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    refs, bases, ground = place_inputs(place_id, places, bundles)
    return faults(refs, bases, ground)


def baseline(place_id: str, places: Path | None = None) -> int:
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place_id
    keys = sorted({key_of(f) for f in place_faults(place_id, places)})
    (pdir / OWED).write_text("".join(json.dumps({"key": k}) + "\n" for k in keys))
    return len(keys)


def norm(bundle_ids: list[str]) -> list[dict]:
    """Every outside load door of the named source bundles (Skyrim's and the source mods' places as authored)."""
    from tools.places.draft import io
    rows = []
    for bid in bundle_ids:
        b = io.load(bid)
        if b.exterior is None:
            continue
        refs = b.exterior.refs
        g = None
        try:
            g = b.ground
        except Exception:  # noqa: BLE001 - a bundle with no ground is measured without it
            g = None
        for d in load_doors(refs):
            m = measure(d, refs, b.bases, g)
            if m:
                rows.append({"bundle": bid, **m})
    return rows


def main(argv=None) -> int:
    from tools.places.draft import io
    args = list(argv if argv is not None else sys.argv[1:])
    if "--norm" in args:
        ids = [a for a in args if a != "--norm"] or sorted(p.name for p in io.BUNDLES.iterdir() if p.name.startswith("src."))
        for r in norm(ids):
            print(json.dumps(r))
        return 0
    base = "--baseline" in args
    args = [a for a in args if a != "--baseline"]
    ids = args or sorted(p.name for p in io.PLACES.iterdir() if (p / "place.json").exists() and "@" not in p.name)
    for pid in ids:
        if base:
            print(json.dumps({"place": pid, "owed": baseline(pid)}))
            continue
        refs, bases, ground = place_inputs(pid)
        for d in load_doors(refs):
            m = measure(d, refs, bases, ground)
            sm = source_measure(d) if m and d.get("src") else None
            got = findings(m) if m else []
            print(json.dumps({"place": pid, **(m or {"door": d["id"], "unread": True}), "src": d.get("src"),
                              "source": {k: v for k, v in (sm or {}).items() if not k.startswith("_")} or None,
                              "findings": [f for f in got if not as_source(f, m, sm)],
                              "as_source": [f for f in got if as_source(f, m, sm)]}, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
