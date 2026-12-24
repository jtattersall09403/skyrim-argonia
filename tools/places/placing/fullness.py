"""How full a furnished room is, floor by floor, read from what stands in it: so that a room whose optional things were
left out one after another is said to be bare, and not passed because nothing in it is wrong."""
from __future__ import annotations

import numpy as np

REACH = 0.45         # a thing is on a wall when a real part of it is within this of the wall's face
CELL = 0.1
GRAIN = 0.02         # m: points nearer than this say the same of how full a room is


def thin(pts: np.ndarray) -> np.ndarray:
    """One point of each grain: a room of seven hundred things is a hundred million points as they are read for the proof."""
    g = np.floor((pts - pts.min(0)) / GRAIN).astype(np.int64) if len(pts) else np.zeros((0, 3), np.int64)
    n = g.max(0) + 1 if len(g) else (1, 1, 1)
    return pts[np.unique(g[:, 0] + n[0] * (g[:, 1] + n[1] * g[:, 2]), return_index=True)[1]]


def read(space, placed: dict, rows: list) -> dict:
    """{floors: [{z, floor, walls, things}], sets: {set: [placed, asked]}}: `floor` the share of the floor a person
    could stand on that things stand on, `walls` the share of the wall's length with a thing on it or before it."""
    solid = [p for p in [*placed.values(), *space.standing.values()] if not p.body.flat]
    floors = []
    for s in space.survey.surfaces:
        if s.kind != "floor" or s.area < 3:
            continue
        here = [thin(p.points()) for p in solid if s.z - 0.2 < p.box()[0][2] < s.z + 2.2]
        pts = np.concatenate(here) if here else np.zeros((0, 3))
        low = pts[pts[:, 2] < s.z + 1.0]
        cells = {tuple(c) for c in np.floor(space.survey.centre(s.ij) / CELL).astype(int)}
        cover = {tuple(c) for c in np.floor(low[:, :2] / CELL).astype(int)} & cells
        run = on = 0.0
        for f in space.survey.faces:
            if abs(f.floor - s.z) > 0.15 or f.low or f.length < 0.4:
                continue
            q = pts[:, :2] - np.asarray(f.a)
            into, u = q @ np.asarray(f.into), q @ np.asarray(f.tan)
            u = u[(into > -0.05) & (into < REACH) & (u > 0) & (u < f.length)]
            run += f.length
            on += len(np.unique(np.floor(u / CELL))) * CELL
        floors.append(dict(z=round(float(s.z), 2), area=round(float(s.area), 1), floor=round(len(cover) / max(1, len(cells)), 3),
                           walls=round(min(1.0, on / run) if run else 0.0, 3), things=len(here)))
    sets: dict = {}
    for r in rows:
        k = r["id"].split(".")[0].split("~")[0]
        got = sets.setdefault(k, [0, 0])
        got[0] += r["result"] == "PLACED"
        got[1] += 1
    return dict(floors=floors, sets=sets)


def said(d: dict) -> str:
    thin = [f"{k} {a} of {n}" for k, (a, n) in d["sets"].items() if a < 0.7 * n]
    return "; ".join(f"floor at {f['z']:.1f} m: {f['floor']:.0%} covered, {f['walls']:.0%} of its walls used" for f in
                     d["floors"]) + (f"; sets that lost much: {', '.join(thin)}" if thin else "")
