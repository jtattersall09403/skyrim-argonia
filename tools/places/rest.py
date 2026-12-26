"""How a laid thing rests, read from its mesh's triangles (never its bounds): every loose thing we lay on a surface
rests as its shape rests under gravity. A flat thing (a fish, a blade, a tool, a plank: its thinnest extent well under
its middle one) lies with its thinnest axis upright, on its side; any other thing stands on a stable face, its centre
of mass over the polygon of the points it stands on.

    python -m tools.places.rest <place> [--space S]   every laid thing of ours that does not rest so, by room
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import re
import sys

import numpy as np

FLAT = 0.6          # a thing whose thinnest extent is under this share of its middle one is flat: it lies on its side
TILT = 35.0         # degrees: a flat thing's thinnest axis within this of upright lies on its side
CONTACT = 1.5       # units over its lowest point: the points a thing stands on
LIES = ("fish", "salmon", "eel", "meat", "food", "sword", "dagger", "axe", "knife", "blade", "hammer", "tongs", "saw",
        "chisel", "pick", "ladle", "spoon", "fork", "arrow", "bow", "feather", "pelt", "hide", "ingot", "bone")
SET_AS_USED = ("rope", "spear", "stake", "fence", "shelf", "rack", "practicedummy", "sawhorse")   # tied, planted, stood or hung as it is used
# things a household lays on their side; a flat thing of another kind (a woven panel, a grave stake, a book on a
# shelf, a plate in a rack) is set as it is used and judged only by its footing


def lies(edid: str) -> bool:
    """Whether a thing of this name is one of LIES: a cart's wheel is no eel, a pitchfork no fork, a bowl no bow."""
    e = re.sub(r"wheel|pitchfork|bowl", "", edid.lower())
    return any(k in e for k in LIES)


def _axes(P: np.ndarray):
    """The thing's own axes by its points' spread (principal axes), thinnest first, and its extent along each."""
    c = P.mean(0)
    w, v = np.linalg.eigh(np.cov((P - c).T))
    ext = [float(np.ptp((P - c) @ v[:, i])) for i in range(3)]
    order = np.argsort(ext)
    return [v[:, i] for i in order], [ext[i] for i in order]


def _inside(pt, poly: np.ndarray, margin: float = 0.0) -> bool:
    from scipy.spatial import ConvexHull
    if len(poly) < 3:
        return False
    try:
        h = ConvexHull(poly)
    except Exception:          # the points it stands on lie on a line: it stands on an edge
        return False
    return all(float(eq[:2] @ pt + eq[2]) <= -margin for eq in h.equations)


def judge(T: np.ndarray, edid: str = "") -> str | None:
    """None when a thing posed as T (its world triangles) rests as its shape rests; else why not."""
    P = T.reshape(-1, 3)
    if len(P) < 9:
        return None
    axes, ext = _axes(P)
    thin, mid = ext[0], ext[1]
    e = (edid or "").lower()
    if any(k in e for k in SET_AS_USED):
        return None
    if thin < FLAT * mid and abs(float(axes[0][2])) >= math.cos(math.radians(TILT)):
        return None            # a flat thing lying flat (a rug, a plank, a fish on its side)
    if thin < FLAT * mid and lies(e):
        up = abs(float(axes[0][2]))
        tilt = math.degrees(math.acos(min(1.0, up)))
        if tilt > TILT:
            return f"a flat thing ({thin:.0f} thin, {mid:.0f} across) standing on its edge, {tilt:.0f} degrees from lying on its side"
        return None
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    com = (T.mean(1) * a[:, None]).sum(0) / max(float(a.sum()), 1e-9)
    z0 = float(P[:, 2].min())
    feet = P[P[:, 2] <= z0 + CONTACT][:, :2]
    if not _inside(com[:2], feet):
        return "it stands on a point or an edge: its centre is not over what it stands on"
    return None


SMALL = 120.0       # a thing laid by hand: its middle extent under this (a burner or a cupboard is furniture)
UNDER = 4.0         # a laid thing has a surface facing up within this under its lowest points; a hung one has none


SLACK = 0.01      # units: what a cull by bounds leaves on, over the rounding of the test it stands before


def bounds_of(posed: dict) -> dict:
    """{piece: the (lowest, highest) corner of each of its shapes}, read once a space: `laid` asks it for every thing in it."""
    return {k: [(S.min((0, 1)), S.max((0, 1))) for S in shapes] for k, shapes in posed.items()}


def laid(T: np.ndarray, own: str, posed: dict, bounds: dict | None = None) -> bool:
    """Whether a thing lies on a surface (a table, a shelf, a floor): small, with an upward face of another piece
    straight under its lowest points within UNDER. A thing hung on a wall, a rack or a hook has none and is not judged."""
    P = T.reshape(-1, 3)
    lo, hi = P.min(0), P.max(0)
    if sorted(hi - lo)[1] > SMALL:
        return False
    z0 = float(lo[2])
    feet = P[P[:, 2] <= z0 + CONTACT]
    d = np.array([0.0, 0.0, -1.0])
    bounds = bounds_of(posed) if bounds is None else bounds
    for oid, shapes in posed.items():
        if oid == own:
            continue
        for S, (a, b) in zip(shapes, bounds[oid]):
            if b[0] < lo[0] or a[0] > hi[0] or b[1] < lo[1] or a[1] > hi[1] or a[2] > z0 + 1 or b[2] < z0 - UNDER - 1:
                continue
            # the faces over or under the thing alone: a straight ray down from it meets no other
            S = S[((S[:, :, :2].min(1) <= hi[:2] + SLACK) & (S[:, :, :2].max(1) >= lo[:2] - SLACK)).all(1)]
            if not len(S):
                continue
            e1, e2 = S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]
            up = np.cross(e1, e2)[:, 2] > 0
            for o in feet[:: max(1, len(feet) // 8)]:
                o = o + np.array([0.0, 0.0, 1.0])
                p_ = np.cross(d, e2)
                det = (e1 * p_).sum(1)
                ok = up & (np.abs(det) > 1e-9)
                inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
                s_ = o - S[:, 0]
                u = (s_ * p_).sum(1) * inv
                q = np.cross(s_, e1)
                v = (q * d).sum(1) * inv
                t = (e2 * q).sum(1) * inv
                if (ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t <= UNDER + 1)).any():
                    return True
    return False


def rest_pose(T: np.ndarray, pos: list[float], rot: list[float], edid: str = "") -> tuple[list[float], list[float]]:
    """The pose in which a thing posed as T rests as its shape rests, turned as little as it can be from where it is:
    a flat thing of LIES turned so its thinnest axis is upright, any other onto the stable face of its hull nearest
    its present underside; then seated so its lowest point is where its lowest point was. -> (pos, rot)."""
    from scipy.spatial import ConvexHull
    from tools.places import xform
    P = T.reshape(-1, 3)
    axes, ext = _axes(P)
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    com = (T.mean(1) * a[:, None]).sum(0) / max(float(a.sum()), 1e-9)
    down = np.array([0.0, 0.0, -1.0])
    if ext[0] < FLAT * ext[1] and lies(edid or ""):
        n = axes[0] if axes[0][2] < 0 else -axes[0]           # the face it will lie on looks down
    else:
        h = ConvexHull(P)
        best = None
        for eq, simplex in zip(h.equations, h.simplices):
            nrm, off = eq[:3], eq[3]
            face = P[h.simplices[np.all(np.isclose(h.equations, eq, atol=1e-6), axis=1)].reshape(-1)]
            # the face is stable when the centre's foot on its plane lies inside it
            foot = com - (nrm @ com + off) * nrm
            u = np.cross(nrm, [1.0, 0, 0] if abs(nrm[0]) < 0.9 else [0, 1.0, 0])
            u /= np.linalg.norm(u)
            v = np.cross(nrm, u)
            poly = np.c_[face @ u, face @ v]
            if not _inside(np.array([foot @ u, foot @ v]), poly, 0.5):
                continue
            turn = math.acos(max(-1.0, min(1.0, float(nrm @ down))))
            if best is None or turn < best[0]:
                best = (turn, nrm)
        n = best[1] if best else down
    # the turn that brings n to point straight down, about the thing's centre
    axis = np.cross(n, down)
    s_ = np.linalg.norm(axis)
    c = float(n @ down)
    if s_ < 1e-9:
        Q = np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        k = axis / s_
        K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        Q = np.eye(3) + s_ * K + (1 - c) * K @ K
    R = np.array(xform.rotation(rot)) @ np.eye(3)
    R2 = Q @ R
    p = np.array(pos, float)
    p2 = com + Q @ (p - com)
    P2 = (P - com) @ Q.T + com
    p2[2] += float(P[:, 2].min()) - float(P2[:, 2].min())
    return [round(float(v), 2) for v in p2], [round(float(v), 5) for v in xform._angles(R2.tolist())]


PROP = 5.0          # units: a wall, a post or a rail this near a thing's upper half bears it


def propped(T: np.ndarray, own: str, posed: dict, bounds: dict) -> bool:
    """Whether a tall thing leans on what is beside it (a shovel on a wall, a wheel off its cart): another piece within PROP of its upper half, level with it."""
    from tools.places.signhang import _ray_mesh
    P = np.unique(T.reshape(-1, 3), axis=0)
    lo, hi = P.min(0), P.max(0)
    if hi[2] - lo[2] < 0.7 * float((hi - lo).max()):
        return False
    top = P[P[:, 2] > (lo[2] + hi[2]) / 2]
    top = top[:: max(1, len(top) // 40)]
    for oid, shapes in posed.items():
        for S, (a, b) in zip(shapes, bounds[oid]) if oid != own else ():
            if (a > hi + PROP).any() or (b < lo - PROP).any() or b[2] < (lo[2] + hi[2]) / 2:
                continue
            S = S[((S.min(1) <= hi + PROP) & (S.max(1) >= lo - PROP)).all(1)]
            for t in np.arange(8) * math.pi / 4 if len(S) else ():
                d = np.array([math.cos(t), math.sin(t), 0.0])
                if any((h := _ray_mesh(o - d, d, S)) is not None and h <= PROP + 1 for o in top):
                    return True
    return False


STEEP = 25.0         # degrees: the most a tool is tipped further to meet its wall


def lean_to(T: np.ndarray, pos: list, rot: list, shapes: list) -> tuple[list, list] | None:
    """The pose in which a tall tool that leans on nothing (its foot kept off by a plinth, its top short of the wall) meets what it leans toward:
    tipped further about its foot until its upper half touches, by the real triangles `shapes`. None where nothing is there to meet."""
    from tools.places import xform
    from tools.places.signhang import _ray_mesh
    P = T.reshape(-1, 3)
    low, high = float(P[:, 2].min()), float(P[:, 2].max())
    foot = P[P[:, 2] <= low + CONTACT].mean(0)
    way = P[P[:, 2] > (low + high) / 2].mean(0) - foot
    way[2] = 0
    if np.linalg.norm(way) < 1e-6 or not shapes:
        return None
    way /= np.linalg.norm(way)
    S = np.concatenate(shapes)
    top = np.unique(P[P[:, 2] > (low + high) / 2], axis=0)
    turns = []
    for o in top[:: max(1, len(top) // 80)]:
        if (h := _ray_mesh(o - way, way, S)) is not None:
            a, up = float((o - foot) @ way), float(o[2] - foot[2])
            turns.append(math.atan2(a + h - 1, up) - math.atan2(a, up))
    if not turns or not 0 < min(turns) <= math.radians(STEEP):
        return None
    t, k = min(turns), np.cross([0.0, 0.0, 1.0], way)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    Q = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
    p2 = foot + Q @ (np.array(pos, float) - foot)
    p2[2] += low - float(((P - foot) @ Q.T + foot)[:, 2].min())
    return [round(float(v), 2) for v in p2], [round(float(v), 5) for v in xform._angles((Q @ np.array(xform.rotation(rot))).tolist())]


def leaned(place: str) -> tuple[int, list[str]]:
    """Every tool of the place's streets that leans on nothing tipped to its wall, and every thing that lies on an edge put on its
    face; what leans and has no wall to meet is taken up. (how many were set right, the ids taken up)"""
    from tools.places import surfaces
    from tools.places.draft import io
    from tools.places.hands import write_rows
    from tools.places.look.scene import Scene
    short = {x.split()[1] for x in faults(place, "exterior") if "a point or an edge" in x}
    if not short:
        return 0, []
    f = io.PLACES / place / "spaces/exterior/refs.jsonl"
    rows, sc = list(io.read_jsonl(f)), Scene(place, None)
    by, new = {p["id"]: p for p in sc.pieces}, {}
    for i in short:
        T = np.concatenate([t for _, t in surfaces._shapes(by[i], sc.bases)])
        lo, hi = T.min((0, 1)), T.max((0, 1))
        if hi[2] - lo[2] < 0.7 * float((hi - lo).max()):
            r = next(r for r in rows if r["id"] == i)           # it lies: put on the face it rests on
            got = rest_pose(T, r["pos"], r["rot"], by[i].get("edid") or "")
            new[i] = {**r, "pos": got[0], "rot": got[1]}
            continue
        near = []
        for q in sc.pieces:
            if q["id"] != i and q.get("model") and q.get("m") and q.get("kind") not in ("light", "actor", "plant", "tree"):
                near += [S for _, t in surfaces._shapes(q, sc.bases) if len(S := t[((t.min(1) <= hi + 60) & (t.max(1) >= lo - 60)).all(1)])]
        r = next(r for r in rows if r["id"] == i)
        got = lean_to(T, r["pos"], r["rot"], near)
        new[i] = got and {**r, "pos": got[0], "rot": got[1]}
    write_rows(f, [new.get(r["id"], r) for r in rows if new.get(r["id"], r)])
    return sum(map(bool, new.values())), sorted(i for i, r in new.items() if not r)


def _of_space(sp: str, pieces: list[dict], mine: set, bases: dict) -> list[str]:
    """What `faults` says of one space, from its pieces and their bases alone: all it reads is handed to it, so its answer is
    kept by them."""
    from tools.places import surfaces
    posed = {p["id"]: [t for _, t in surfaces._shapes(p, bases)] for p in pieces}
    bounds, out = bounds_of(posed), []
    for p in pieces:
        if p["id"] not in mine or not posed.get(p["id"]):
            continue
        T = np.concatenate(posed[p["id"]])
        if not laid(T, p["id"], posed, bounds):
            continue
        why = judge(T, p.get("edid") or "")
        if why and not (not lies(p.get("edid") or "") and propped(T, p["id"], posed, bounds)):
            out.append(f"laid {p['id']} {p.get('edid')} (in {sp}): {why}")
    return out


def faults(place: str, space: str | None = None) -> list[str]:
    """Every loose thing of ours (a row with no source, laid as clutter) in the place's rooms and grounds that does
    not rest as its shape rests."""
    from tools.places.draft import io
    from tools.places.look import piecekeep
    from tools.places.look.scene import Scene
    from tools.places.placing.hung import hanging
    pdir, hung = io.PLACES / place, hanging()
    out = []
    spaces = [space] if space else sorted(p.name for p in (pdir / "spaces").iterdir() if p.is_dir())
    for sp in spaces:
        rows = {r["id"]: r for r in io.read_jsonl(pdir / "spaces" / sp / "refs.jsonl")
                if not r.get("src") and r.get("kind") == "clutter" and not r.get("removed")} \
            if (pdir / "spaces" / sp / "refs.jsonl").exists() else {}
        if not rows:
            continue
        sc = Scene(place, None) if sp == "exterior" else Scene(place, None, space=sp)
        pieces = [{k: p.get(k) for k in ("id", "base", "edid", "model", "m")} for p in sc.pieces
                  if p.get("model") and p.get("m") and p.get("kind") not in ("light", "actor")]
        known = {b: {k: (sc.bases.get(b) or {}).get(k) for k in ("key", "bounds")} for b in sorted({p["base"] for p in pieces if p.get("base")})}
        mine = {i for i, r in rows.items() if r["base"] not in hung}     # `placing hangs` judges what hangs
        out += piecekeep.answer(f"draft-rest/{place}.{sp}", functools.partial(_of_space, sp, pieces, mine, known), pieces, known, sorted(mine),
                                models=[p["model"] for p in pieces])
    return out


OWED = "rest_owed.jsonl"


def place_faults(place: str, places=None) -> list[str]:
    """The draft check's reading: each space's findings, kept by its pieces and their meshes for every checkout alike, less
    those the place's rest_owed.jsonl holds (one row a laid thing, each to be turned and its row deleted); a row no finding
    names is stale."""
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place
    got = [f for sdir in (sorted(p for p in (pdir / "spaces").iterdir() if p.is_dir()) if (pdir / "spaces").exists() else []) for f in faults(place, sdir.name)]
    owed = {json.loads(x)["id"] for x in (pdir / OWED).read_text().splitlines() if x.strip()} \
        if (pdir / OWED).exists() else set()
    named = {g.split()[1] for g in got}
    return [f"rest: {g}: turn it onto a face it rests on (place-interiors, Furnishing a room; python -m "
            f"tools.places.rest {place})" for g in got if g.split()[1] not in owed] + \
        [f"rest: {OWED} row {i} names no laid thing that misrests now: delete it" for i in sorted(owed - named)]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="rest")
    ap.add_argument("place")
    ap.add_argument("--space")
    ap.add_argument("--set", action="store_true", help="outdoors: tip each tool that leans on nothing to its wall, lay what stands on an edge on its face")
    a = ap.parse_args(argv)
    if a.set:
        n, gone = leaned(a.place)
        print(f"{a.place}: {n} set as they rest, {len(gone)} taken up (nothing to lean on): {' '.join(gone)}")
    got = faults(a.place, a.space)
    for g in got:
        print(g)
    print(json.dumps({"place": a.place, "not resting": len(got)}))
    return 1 if got else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
