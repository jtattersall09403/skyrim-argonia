"""No plant in a doorway or its approach: `draft check` step 14f, and what the clearance stage clears by.

    python3 -m tools.places.draft.doorplants <place_id> [...]   # each plant whose leaves, fronds or stems hang in a door
    python3 -m tools.places.draft.doorplants --baseline <place_id>   # today's findings owed (doorplants_owed.jsonl)

A plant is judged by its whole drawn mesh in its pose (shape.model's surface cloud), never by its root or its
collision: a palm rooted three metres off whose frond hangs across a door, a fern leaning over a threshold, bulrushes
against the leaf. Each outside load door's DOORWAY is a box in the door's own frame (u along its width, n out to its
arrival, z up from its sill): the door's width and SIDE either side, from BEHIND behind its plane to APPROACH out, from
LOW above the sill to the door's head and HEAD over it. A plant with POINTS or more surface points in it is a fault.
Plants are the place's own (kinds in KINDS) and the world's (layer `world`) not switched off in clear.jsonl. The
clearance stage switches off a world plant found so (`clear_rows`); a place's own plant is pruned or moved by hand.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

KINDS = {"tree", "plant", "groundcover"}
SIDE = 32.0        # beyond the leaf's edge either side: a shoulder brushing past
BEHIND = 16.0      # behind the door's plane (a frond reaching into the frame)
APPROACH = 192.0   # out from the door's plane: the step out and the first stride (clear.DOORWAY)
LOW = 12.0         # above the sill: a flat ground leaf lying on the threshold is no block
HEAD = 24.0        # above the door's head
POINTS = 6         # surface points (8 units apart) in the box: a leaf, not a stray vertex
REACH = 2048.0     # a plant rooted this near the door is measured


def _frame(door: dict, bases: dict):
    """(origin at the sill's middle, yaw of the width axis, out sign, width, height) from the door's own mesh, or None."""
    from tools.places.draft import doors as doors_mod
    b = bases.get(door.get("base")) or {}
    got = doors_mod._pose_pts(door, b)
    if got is None:
        return None
    dP = got[0]
    o, yaw, _ = doors_mod._frame_of(door, b, dP)
    D = doors_mod._local(dP, o, yaw)
    u0, u1 = np.percentile(D[:, 0], [1, 99])
    H = float(np.percentile(D[:, 2], 99))
    nd = float(np.median(D[:, 1]))
    arr = (door.get("door") or {}).get("arrival")
    if arr and len(arr) >= 2:
        a = doors_mod._local(np.asarray([[arr[0], arr[1], o[2]]], float), o, yaw)[0]
        out = 1.0 if a[1] > nd else -1.0
    else:
        out = 1.0
    return o, yaw, out, float(u0), float(u1), nd, H


def cloud(r: dict, bases: dict) -> np.ndarray | None:
    """The plant's drawn surface in the world (n, 3), or None when its model holds no readable mesh."""
    from tools.places import shape, xform
    model = (bases.get(r.get("base")) or {}).get("model")
    if not model:
        return None
    m = shape.model(model)
    if not m.mesh:
        return None
    P = m.D[0]
    if not len(P):
        return None
    R = np.asarray(xform.rotation(r.get("rot") or [0, 0, 0]), float)
    return np.asarray(P, float) @ R.T * float(r.get("scale") or 1.0) + np.asarray(r["pos"], float)


def in_doorway(P: np.ndarray, fr) -> int:
    from tools.places.draft import doors as doors_mod
    o, yaw, out, u0, u1, nd, H = fr
    L = doors_mod._local(P, o, yaw)
    n = (L[:, 1] - nd) * out
    k = ((L[:, 0] > u0 - SIDE) & (L[:, 0] < u1 + SIDE) & (n > -BEHIND) & (n < APPROACH)
         & (L[:, 2] > LOW) & (L[:, 2] < H + HEAD))
    return int(k.sum())


def found(refs: list[dict], world: list[dict], cleared: set, bases: dict) -> list[dict]:
    """Each plant in a doorway: {door, room, plant, base, layer, points, pos}."""
    from tools.places.draft import doors as doors_mod
    plants = [(r, "place") for r in refs if r.get("kind") in KINDS and r.get("pos")]
    plants += [(r, "world") for r in world if r.get("kind") in KINDS and r.get("id") not in cleared and r.get("pos")]
    if not plants:
        return []
    from scipy.spatial import cKDTree
    tree = cKDTree(np.array([p[0]["pos"][:2] for p in plants], float))
    out, clouds = [], {}
    for d in doors_mod.load_doors(refs):
        fr = _frame(d, bases)
        if fr is None:
            continue
        for i in tree.query_ball_point(fr[0][:2], REACH):
            r, layer = plants[i]
            key = (layer, r.get("id"))
            if key not in clouds:
                clouds[key] = cloud(r, bases)
            P = clouds[key]
            if P is None:
                continue
            k = in_doorway(P, fr)
            if k >= POINTS:
                out.append({"door": d["id"], "room": d["door"].get("to_space"), "plant": r.get("id"),
                            "base": r.get("base"), "layer": layer, "points": k,
                            "pos": [round(v, 1) for v in r["pos"]]})
    return out


WHY = "its leaves hang in a doorway"
OWED = "doorplants_owed.jsonl"


def clear_rows(refs: list[dict], world: list[dict], cleared: set, bases: dict) -> list[dict]:
    """The clearance stage's rows: each world plant whose leaves hang in a door of the place, switched off."""
    seen, rows = set(), []
    for f in found(refs, world, cleared, bases):
        if f["layer"] == "world" and f["plant"] not in seen:
            seen.add(f["plant"])
            rows.append({"base": f["base"], "pos": f["pos"], "by": "draft", "why": WHY, "ref": f["plant"]})
    return rows


def faults(rows: list[dict]) -> list[str]:
    return [f"doorplant {r['door']} {r['plant']}: the {r['layer']} plant {r['base']} hangs in the doorway (to "
            f"{r['room']}), {r['points']} points of its leaves in the way in" for r in rows]


def key_of(fault: str) -> str:
    """A finding's stable key: the door and the plant ("doorplant <door> <plant>")."""
    return fault.split(":", 1)[0]


def owed(pdir: Path) -> set[str]:
    f = pdir / OWED
    return {json.loads(ln)["key"] for ln in f.read_text().splitlines() if ln.strip()} if f.exists() else set()


def ratchet(found_: list[str], pdir: Path) -> list[str]:
    """A place's findings owed when this check came in are listed in doorplants_owed.jsonl (its agent prunes the plant
    and deletes the row); only a new one fails."""
    o = owed(pdir)
    from tools.places import owedlist   # a row no finding names fails: its cure deletes it
    return [f for f in found_ if key_of(f) not in o] + owedlist.stale(pdir.name, OWED, sorted(o - {key_of(f) for f in found_}))


def place_rows(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[dict]:
    from tools.places.draft import doors as doors_mod, io
    places, bundles = places or io.PLACES, bundles or io.BUNDLES
    pdir = places / place_id
    refs, bases, _ = doors_mod.place_inputs(place_id, places, bundles)
    grd = io.load(f"ground.{place_id}", bundles)
    world = [r for r in (grd.exterior.refs if grd.exterior else []) if r.get("layer", "world") == "world"]
    bases = {**io.catalogue_bases({r.get("base") for r in world} - set(bases)), **bases}
    cleared = {c.get("ref") for c in io.read_jsonl(pdir / "clear.jsonl")}
    return found(refs, world, cleared, bases)


def baseline(place_id: str) -> int:
    from tools.places.draft import io
    rows = faults(place_rows(place_id))
    f = io.PLACES / place_id / OWED
    f.write_text("".join(json.dumps({"key": key_of(r), "finding": r}) + "\n" for r in rows))
    return len(rows)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--baseline"]:
        for pid in argv[1:]:
            print(f"{pid}: {baseline(pid)} owed")
        return 0
    bad = 0
    for pid in argv:
        rows = place_rows(pid)
        for r in rows:
            print(json.dumps(r))
        bad += len(rows)
        print(f"{pid}: {len(rows)} plant(s) in doorways", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
