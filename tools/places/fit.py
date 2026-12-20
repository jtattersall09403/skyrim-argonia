"""The nearest good spots in its room for a piece a person uses (a bed, a bedroll, a chair, a bench): the `fit` verb.

It proposes, never places: the hand reads the spots, looks at each (`at`, `in <room> at`), and places the one it
chooses with `move` / `turn`. A spot is good when, turned and moved there and seated by settle (no push sideways),
the piece passes every test of use_space (its sleeping room clear, a way in, floor under its whole footprint).

The search walks outward from where the piece stands, in rings STEP apart (the cell the shapes are read on,
shape.CELL), each spot in each of the four quarter turns, inside the room's own plan (interiors.shell_plan), to the
room's far wall. It returns every good spot of the nearest ring that holds one: those are the nearest, and how many
there are is the room's answer, not a chosen count.
"""
from __future__ import annotations

import math

import numpy as np


def _moved(p: dict, turn_deg: float, dx: float, dy: float) -> dict:
    M = np.asarray(p["m"], float).copy()
    a = math.radians(turn_deg)
    Rz = np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])
    M[:3, :3] = Rz @ M[:3, :3]
    M[0, 3] += dx
    M[1, 3] += dy
    return {**p, "m": M.tolist()}


def spots(pieces: list[dict], pid: str) -> dict:
    """{"id", "now": the piece's faults where it stands, "ring": the distance of the spots, "spots": [{turn, dx, dy, dz,
    distance}], "tried": how many spots were judged}."""
    from tools.places import interiors, settle, shape, use_space
    by = {p["id"]: p for p in pieces}
    p = by[pid]
    others = [q for q in pieces if q["id"] != pid]
    hard = [q for q in others if q.get("model") and q.get("kind") in ("building", "static", "door", "rock", *interiors.HARD_KINDS)
            and not interiors.soft(q)]
    now = use_space.faults(p, pieces)
    plan = interiors.shell_plan(pieces)
    step = shape.CELL
    if plan is not None:
        far = float(np.max(np.linalg.norm(plan.points - np.asarray(p["m"], float)[:2, 3], axis=1)))
    else:
        far = 20 * step
    tried = 0
    for k in range(int(far // step) + 1):
        ring = []
        r = k * step
        for i in range(-k, k + 1):
            for j in range(-k, k + 1):
                if max(abs(i), abs(j)) != k:
                    continue
                for turn in (0, 90, 180, 270):
                    if k == 0 and turn == 0 and now == []:
                        continue
                    q = _moved(p, turn, i * step, j * step)
                    if not settle._inside_room(q, plan):
                        continue
                    tried += 1
                    room = others + [q]
                    # cheapest first: floor under it, then a wall or neighbour cut into it (settle would push it
                    # sideways: not this spot), then its use, then the seat settle gives it
                    if use_space.held(q, room) < use_space.HELD:
                        continue
                    if settle.cut(q, hard)[0] > settle.CLEAR + settle.RISE:
                        continue
                    if use_space.faults(q, room):
                        continue
                    got = settle.settle(room, [pid])[0]
                    if got.get("left") or abs(got.get("dx", 0)) > 0.5 or abs(got.get("dy", 0)) > 0.5:
                        continue
                    seated = _moved(q, 0, 0, 0)
                    seated["m"][2][3] += got.get("dz", 0.0)
                    if use_space.faults(seated, others + [seated]):
                        continue
                    ring.append({"turn": turn, "dx": i * step, "dy": j * step, "dz": round(got.get("dz", 0.0), 2),
                                 "distance": round(math.hypot(i * step, j * step), 1)})
        if ring:
            return {"id": pid, "now": now, "ring": r, "spots": sorted(ring, key=lambda s: (s["distance"], s["turn"])),
                    "tried": tried}
    return {"id": pid, "now": now, "ring": None, "spots": [], "tried": tried}
