"""Wall facings: a board set upright against a room's wall is a facing of that wall, not an overlap.

The outline overlap rule (outline_overlap) measures large things on their plan outlines. A facing (a plank wall set
against a mud hut's wall) is a thin panel whose plan outline, traced in its own frame, says nothing of how it stands;
it is no overlap with the wall it faces, nor with a facing beside it on the same wall. A piece is a FACING when, from
its real triangles in its pose (tools/places/shape), all hold:

- it is a thin panel: its smallest extent under THIN (or THIN_SHARE of its face) against at least BROAD on the
  other two;
- its large face lies within NEAR of the room's shell wall surface, parallel within PARALLEL degrees, over at least
  COVER of the face's area (the shell's own surface points, never its outline or box);
- it crosses no doorway: no door's mesh lies within DOOR of the panel's plane inside the panel's face.

Two facings on one wall plane (parallel, their planes within NEAR) are no overlap of each other either. A facing that
fails any test stays a finding."""
from __future__ import annotations

import math

import numpy as np

THIN = 12.0       # units: a panel's smallest extent, or THIN_SHARE of its narrower broad side when that is more (a
THIN_SHARE = 0.08  # plank wall's battens: 20 units deep on a face 300 wide, scaled 1.2)
BROAD = 90.0      # units: a panel's other two extents, at least
NEAR = 8.0        # units: its face this near the wall surface
PARALLEL = 10.0   # degrees
COVER = 0.8       # share of the face over the wall
DOOR = 24.0       # units: a door's mesh this near the panel's plane, inside its face, is a doorway it crosses
CELL = 16.0       # units: the face's cells, counted for COVER; a wall point counts for its cell and the cells
                  # beside it (the shell's surface cloud is thinned to about two cells apart)


def piece(r: dict) -> dict | None:
    """A row (a place row or the build's read-back) as a posed piece: {id, kind, model, m, lo, hi}."""
    from tools.places import xform
    if not r.get("model") or not r.get("pos"):
        return None
    bb = r.get("bounds") or [-32, -32, -32, 32, 32, 32]
    return {"id": r.get("id"), "kind": r.get("kind"), "model": r.get("model"), "edid": r.get("edid"),
            "m": xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], float(r.get("scale") or 1.0)),
            "lo": list(bb[:3]), "hi": list(bb[3:]), "shut": shut(r)}


def shut(r: dict) -> bool:
    """A leaf that leads nowhere and never opens: no pair, its lock one only a key opens (Skyrim's door on a wall).
    It is no doorway: a facing laid over the wall round it crosses nothing."""
    return r.get("kind") == "door" and not r.get("door") and (r.get("lock") or {}).get("level") == "RequiresKey"


def panel(p: dict) -> dict | None:
    """The thin panel p is in its pose: {c, n, u, v, half_u, half_v, thin, P}, or None when it is no thin panel."""
    from tools.places import shape
    S = shape.posed(p)
    P = S.P
    if len(P) < 8:
        return None
    c = P.mean(0)
    _w, V = np.linalg.eigh(np.cov((P - c).T))
    ext = [float(np.ptp((P - c) @ V[:, k])) for k in range(3)]
    if ext[0] >= max(THIN, THIN_SHARE * ext[1]) or ext[1] < BROAD or ext[2] < BROAD:
        return None
    n, u, v = V[:, 0], V[:, 2], V[:, 1]
    pu, pv = (P - c) @ u, (P - c) @ v
    return {"c": c, "n": n, "u": u, "v": v, "lo": (float(pu.min()), float(pv.min())),
            "hi": (float(pu.max()), float(pv.max())), "thin": ext[0], "P": P}


def _face_cells(f: dict) -> set:
    pu, pv = (f["P"] - f["c"]) @ f["u"], (f["P"] - f["c"]) @ f["v"]
    return set(zip(np.floor(pu / CELL).astype(int).tolist(), np.floor(pv / CELL).astype(int).tolist()))


def covered(f: dict, walls: list[dict]) -> float:
    """The share of the panel's face cells that a wall surface faces, parallel and within NEAR of its plane."""
    from tools.places import shape
    cells = _face_cells(f)
    if not cells:
        return 0.0
    hit: set = set()
    cos = math.cos(math.radians(PARALLEL))
    for w in walls:
        S = shape.posed(w)
        if not len(S.P):
            continue
        d = S.P - f["c"]
        off = np.abs(d @ f["n"])
        par = np.abs(S.N @ f["n"]) >= cos
        m = par & (off <= NEAR + f["thin"] / 2 + 2.0)
        if not m.any():
            continue
        pu, pv = d[m] @ f["u"], d[m] @ f["v"]
        got = set(zip(np.floor(pu / CELL).astype(int).tolist(), np.floor(pv / CELL).astype(int).tolist()))
        hit |= {(i + di, j + dj) for i, j in got for di in (-1, 0, 1) for dj in (-1, 0, 1)} & cells
    return len(hit) / len(cells)


def crosses_door(f: dict, doors: list[dict]) -> bool:
    from tools.places import shape
    for d in doors:
        S = shape.posed(d)
        if not len(S.P):
            continue
        q = S.P - f["c"]
        pu, pv = q @ f["u"], q @ f["v"]
        inside = (pu > f["lo"][0]) & (pu < f["hi"][0]) & (pv > f["lo"][1]) & (pv < f["hi"][1])
        if (inside & (np.abs(q @ f["n"]) <= DOOR)).any():
            return True
    return False


def facings(rows: list[dict]) -> dict[str, dict]:
    """{id: panel} of the rows of one room that are facings of its walls."""
    from tools.places.look import capture
    ps = [p for p in (piece(r) for r in rows) if p]
    panels = {p["id"]: f for p in ps if p.get("kind") in ("static", "building", "furniture", "activator")
              for f in [panel(p)] if f is not None}
    walls = [p for p in ps if p["id"] not in panels and p.get("kind") in ("building", "static") and capture.shell(p)]
    doors = [p for p in ps if p.get("kind") == "door" and not p.get("shut")]
    return {i: f for i, f in panels.items() if not crosses_door(f, doors) and covered(f, walls) >= COVER}


def one_plane(a: dict, b: dict) -> bool:
    """Two facings on one wall plane: parallel within PARALLEL, each one's middle within NEAR of the other's plane."""
    if abs(float(a["n"] @ b["n"])) < math.cos(math.radians(PARALLEL)):
        return False
    return abs(float((b["c"] - a["c"]) @ a["n"])) <= NEAR and abs(float((a["c"] - b["c"]) @ b["n"])) <= NEAR


def room(rows: list[dict]) -> tuple[dict[str, dict], set]:
    """(facings, the shell's ids) of one room's rows."""
    from tools.places.look import capture
    faced = facings(rows)
    shells = {p["id"] for p in (piece(r) for r in rows) if p and p["id"] not in faced
              and p.get("kind") in ("building", "static") and capture.shell(p)}
    return faced, shells


def exempt(a_id, b_id, faced: dict[str, dict], shells: set) -> bool:
    """A pair the outline rule does not count: a facing and the room's shell it faces, or two facings on one plane."""
    fa, fb = faced.get(a_id), faced.get(b_id)
    if fa is not None and fb is not None:
        return one_plane(fa, fb)
    return (fa is not None and b_id in shells) or (fb is not None and a_id in shells)
