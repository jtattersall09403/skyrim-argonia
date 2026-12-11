"""What rests on a piece moves with it: a carried room's piece we move (a stall drawn off a wall, a table turned)
takes with it every source piece that rested on it, hung from it or stood in it (its wares, its candle, its pot),
read from both meshes' real triangles in the source's own layout, never their bounds.

    python -m tools.places.riders <place> [--carry]   every rider a moved carrier left behind, by room; --carry
                                                      moves each by its carrier's shift in the room's refs.jsonl

A rider is a source piece smaller than its carrier and under SMALL across, whose triangles come within TOUCH of the
carrier's in the source, borne by it (the carrier under its feet, or its top hung on the carrier), and whose lowest
point stands LIFT or more over the carrier's lowest (so the floor a stall stands on, or the cave round it, is never its
rider). It is carried when its own row moves by the carrier's shift (within NEAR), or is taken out, or a hand
re-laid it (a row with its own `why` that moved it elsewhere, and it rests by `rest` and `settle`).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

TOUCH = 10.0    # units: a piece whose triangles come this near the carrier's touches it
LIFT = 12.0     # and whose lowest point stands this far over the carrier's lowest rests on it or hangs from it
SMALL = 150.0   # units: a rider's widest extent is under this and under its carrier's (a wall or a beam never rides)
NEAR = 2.0      # a rider carried by the shift stands within this of its source spot plus the shift
MOVED = 1.0     # a carrier whose row shifts it by more than this has moved
FOOT_XY = 8.0   # a carrier point this near a rider's foot in plan (a mesh cloud's spacing, shape.SPACING)
FOOT_SHARE = 0.5  # under this share of its feet: the carrier bears it


def riders(carrier: dict, others: list[dict], pts) -> list[dict]:
    """The source rows resting on, hung from or standing in `carrier`, by `pts(row)` -> (N, 3) world points or None."""
    from scipy.spatial import cKDTree
    C = pts(carrier)
    if C is None or not len(C):
        return []
    T, T2 = cKDTree(C), cKDTree(C[:, :2])
    lo = float(C[:, 2].min())
    span = float(np.ptp(C, axis=0).max())
    out = []
    for r in others:
        if r["id"] == carrier["id"] or not r.get("pos"):
            continue
        Q = pts(r)
        if Q is None or not len(Q):
            continue
        wide = float(np.ptp(Q, axis=0).max())
        if wide >= min(SMALL, span) or float(Q[:, 2].min()) < lo + LIFT or float(T.query(Q, k=1)[0].min()) > TOUCH:
            continue
        if borne(Q, C, T2):
            out.append(r)
    return out


def borne(Q: np.ndarray, C: np.ndarray, T2) -> bool:
    """Whether the carrier (points C, T2 their plan tree) bears the thing (points Q): under at least FOOT_SHARE of the
    thing's feet a carrier point lies within FOOT_XY in plan and TOUCH below, or the thing's top hangs on the carrier
    from above. A thing that stands on the floor beside the carrier only touches it."""
    z0, z1 = float(Q[:, 2].min()), float(Q[:, 2].max())
    feet = Q[Q[:, 2] <= z0 + 2.0]
    feet = feet[:: max(1, len(feet) // 40)]
    held = 0
    for f in feet:
        near = C[T2.query_ball_point(f[:2], FOOT_XY)]
        if len(near) and ((near[:, 2] <= f[2] + 1.0) & (near[:, 2] >= f[2] - TOUCH)).any():
            held += 1
    if feet.size and held / len(feet) >= FOOT_SHARE:
        return True
    top = Q[Q[:, 2] >= z1 - 2.0]
    top = top[:: max(1, len(top) // 40)]
    hung = 0
    for t in top:
        near = C[T2.query_ball_point(t[:2], FOOT_XY)]
        if len(near) and ((near[:, 2] >= t[2] - 1.0) & (near[:, 2] <= t[2] + TOUCH)).any():
            hung += 1
    return bool(top.size) and hung / len(top) >= FOOT_SHARE


def left_behind(source: list[dict], over: dict[str, dict], pts, carry: list | None = None) -> list[str]:
    """Each rider a moved carrier left behind: `source` the room's source rows as the source lays them, `over` our
    rows by the source id they change (a moved pos, `removed`). `carry`, when given, takes (rider id, its source
    pos shifted, carrier id) for each."""
    bad = []
    by = {r["id"]: r for r in source}
    for sid, row in over.items():
        s = by.get(sid)
        if s is None or row.get("removed") or not row.get("pos") or not s.get("pos"):
            continue
        d = np.subtract(row["pos"], s["pos"])
        if float(np.linalg.norm(d)) <= MOVED:
            continue
        moved = {**s, **{k: v for k, v in row.items() if k in ("pos", "rot", "scale", "base")}}
        for r in riders(s, source, pts):
            o = over.get(r["id"]) or {}
            if o.get("removed"):
                continue
            now = o.get("pos") or r["pos"]
            if math.dist(now, list(np.add(r["pos"], d))) <= NEAR:
                continue
            if o.get("pos") and o.get("why"):
                continue      # re-laid by a hand with its reason: rest and settle judge where it lies
            if riders(moved, [{**r, **{k: v for k, v in o.items() if k in ("pos", "rot", "scale", "base")}}], pts):
                continue      # the moved carrier still bears it where it stands (a cup on a long table shifted)
            if carry is not None:
                carry.append((r["id"], [round(float(v), 3) for v in np.add(r["pos"], d)], sid))
            bad.append(f"{r['id']} ({r.get('base')}) rested on {sid} in the source; {sid} moved by "
                       f"({d[0]:.0f}, {d[1]:.0f}, {d[2]:.0f}) and it was left at ({now[0]:.0f}, {now[1]:.0f}, "
                       f"{now[2]:.0f}): move it with its carrier (look move carries it) or re-lay it by hand")
    return bad


def place_faults(place_id: str, places: Path | None = None, carry: bool = False, bundles: Path | None = None) -> list[str]:
    """The draft check's reading over every carried room of the place; `carry` writes each left rider's row moved
    by its carrier's shift (and reports what it moved)."""
    from tools.places.draft import doors as D
    from tools.places.draft import io
    places, bundles = places or io.PLACES, bundles or io.BUNDLES
    pdir = places / place_id
    place = json.loads((pdir / "place.json").read_text())
    src = io.load(f"src.{place['source_id']}", bundles)
    bad = []
    for sdir in sorted((pdir / "spaces").iterdir()) if (pdir / "spaces").exists() else []:
        sj, rj = sdir / "space.json", sdir / "refs.jsonl"
        if sdir.name == "exterior" or not sj.exists() or not rj.exists():
            continue
        info = json.loads(sj.read_text())
        over = {r["src"]: r for r in io.read_jsonl(rj) if r.get("src")}
        if not any(r.get("pos") for r in over.values()):
            continue
        copied = io.copied_space(info.get("copy_of"), src, bundles)
        if copied is None:
            continue
        source = [r for r in copied.refs if r.get("pos")]
        bases = io.catalogue_bases({r["base"] for r in source if r.get("base")})

        def pts(r, bases=bases):
            got = D._pose_pts(r, bases.get(r.get("base")) or {})
            return got[0] if got is not None else None
        moves: list | None = [] if carry else None
        bad += [f"room {sdir.name}: {b}" for b in left_behind(source, over, pts, moves)]
        if moves:
            rows = io.read_jsonl(rj)
            have = {r.get("src") or r["id"]: r for r in rows}
            for rid, pos, sid in moves:
                why = f"carried with {sid}, which was moved: it rests where it rested on it in the source"
                if rid in have:
                    have[rid].update(pos=pos, why=why)
                else:
                    rows.append({"id": rid, "src": rid, "pos": pos, "why": why})
            rj.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    if carry and bad:
        from tools.places.canonical import canonicalise
        canonicalise(place_id, places)   # the rows written as the studio writes them
    return bad


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.riders")
    ap.add_argument("place")
    ap.add_argument("--carry", action="store_true")
    a = ap.parse_args(argv)
    bad = place_faults(a.place, carry=a.carry)
    for b in bad:
        print(b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
