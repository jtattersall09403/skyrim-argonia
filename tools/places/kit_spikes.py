"""No land stands in spikes at the foot of a kit wall: the check, and the cure in the place's own land patch.

    python -m tools.places.kit_spikes gideon,giovesse [--write]

The land's vertices are 128 units apart. Where ground behind a wall stands higher than the ground before it, the land climbs
from the one vertex to the other through the wall, and the part of the climb on the near side is a row of brown teeth
against the stone. Every step between two neighbouring vertices that a kit model stops is measured: how high the land
has climbed where it meets the model. Over LIMIT it is a spike. --write lowers the vertex behind the wall, by the least
that brings the climb under LIMIT, where the ground round it is all covered by the kit (a road's bed, a floor) and nobody
can see it go, and nothing of ours is seated beside it; where it is open ground it is left and listed, for the wall's own ground to be drawn right. No step is made
steeper than the game's land record holds, 1,016 units between two vertices, and one that is steeper is graded. No dry
ground goes under the water, where a climb does not show, and no water is raised dry. Exit 1 while a spike is left."""
from __future__ import annotations

import argparse

import numpy as np

from tools.kits.economy import blocks as K
from tools.places import kit_land as L
from tools.places.kit_intake import UNITS, load

STEP, LIMIT, ABOVE, OVER = L.STEP, 24., 20., 240.
WHY = "the ground under the kit lowered so that it stands in no spikes before the wall (python -m tools.places.kit_spikes)"
SIDES = [(1, 0), (0, 1), (1, -1), (-1, 0), (0, -1), (-1, 1)]       # the edges of the land's triangles: a square is split south-east to north-west
FAN = [*SIDES, (1, 1), (-1, -1)]


class Solid:
    """Every kit piece as it stands, for rays."""

    def __init__(self, places: list[str]):
        table, geo, T = load(), {}, []
        for r in (r for p in places for r in K.rows_of(p)):
            f = K.model_file(r, table)
            if f not in geo:
                t, leaf = K.faces(K.once(f)[1])
                geo[f] = t[~leaf]
            T.append(geo[f] @ (K.turn(*r["rot"]) * r["scale"]).T * UNITS + r["pos"])
        self.set(np.concatenate(T))

    def set(self, T: np.ndarray):
        from embreex.mesh_construction import TriangleMesh
        from embreex.rtcore_scene import EmbreeScene
        self.mid, self.scene, self.box = T.reshape(-1, 3).mean(0), EmbreeScene(), (T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0))
        TriangleMesh(self.scene, np.ascontiguousarray(T - self.mid, "f4"))
        self.up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] > 0
        return self

    def within(self, o: np.ndarray) -> np.ndarray:
        """Whether each point is inside a piece, however tall: the first face over it shows it its back."""
        hit = self.scene.run(np.ascontiguousarray(o - self.mid, "f4"), np.tile(np.array([0, 0, 1], "f4"), (len(o), 1)))
        return (hit >= 0) & self.up[np.maximum(hit, 0)]

    def far(self, o: np.ndarray, d: np.ndarray) -> np.ndarray:
        """How far along each ray the first piece stands; infinite where none does."""
        t = self.scene.run(np.ascontiguousarray(o - self.mid, "f4"), np.ascontiguousarray(d, "f4"), query="DISTANCE")
        return np.where(t > 1e30, np.inf, t)


def spikes(Z: np.ndarray, x0: int, y0: int, solid, water: float = -1e9) -> list[tuple]:
    """[(climb in units, near vertex, far vertex, share of the way to the model)] over a grid of heights Z[y, x],
    whose top shows over the water."""
    out = []
    for dx, dy in SIDES:
        y, x = np.mgrid[max(0, -dy):Z.shape[0] - max(0, dy), max(0, -dx):Z.shape[1] - max(0, dx)]
        rise = Z[y + dy, x + dx] - Z[y, x]
        k = rise > LIMIT + ABOVE
        y, x, rise = y[k], x[k], rise[k]
        if not len(y):
            continue
        n = STEP * float(np.hypot(dx, dy))
        o = np.column_stack([(x + x0) * STEP, (y + y0) * STEP, Z[y, x] + ABOVE]).astype(float)
        t = solid.far(o, np.tile([dx * STEP / n, dy * STEP / n, 0.], (len(o), 1))) / n
        # the near vertex is open ground: nothing of the kit stands close over it
        free = solid.far(o, np.tile([0., 0., 1.], (len(o), 1))) > OVER
        for i in np.flatnonzero((t < 1) & free & (np.where(t < 1, t, 0) * rise > LIMIT)
                                & (Z[y, x] + np.where(t < 1, t, 0) * rise > water)):
            out.append((float(t[i] * rise[i]), (int(x[i] + x0), int(y[i] + y0)), (int(x[i] + x0 + dx), int(y[i] + y0 + dy)), float(t[i])))
    return sorted(out, reverse=True)


def hidden(v: tuple[int, int], new: float, height, solid) -> bool:
    """Whether nobody sees the vertex go down to `new`: along each way out of it, wherever the ground goes down by more
    than LIMIT, it lies under a piece, or is the climb before a wall that this is to bring down."""
    z = height(*v)
    a = np.array([v[0] * STEP, v[1] * STEP, z + 1.])
    for d in FAN:
        n, whole = STEP * float(np.hypot(*d)), 1. if d in SIDES else .5      # the other diagonal meets the triangles' edge halfway
        h = height(v[0] + d[0], v[1] + d[1])
        q = np.array([x for x in np.linspace(0, .95, 12) * whole if (1 - x / whole) * (z - new) > LIMIT])
        if not len(q):
            continue
        P = a + np.outer(q, [d[0] * STEP, d[1] * STEP, h - z])
        open_ = (solid.far(P, np.tile([0., 0., 1.], (len(P), 1))) > OVER) & ~solid.within(P)
        if not open_.any():
            continue
        if h > new:                                                         # no climb to bring down: this ground would sink in view
            return False
        # the first open spot must lie beyond a wall
        x = float(q[np.argmax(open_)])
        e = np.array([d[0] * STEP / n, d[1] * STEP / n, 0.])
        if not solid.far((a + [0, 0, 19.])[None], e[None])[0] < x * n and not solid.far(np.array([[*(a[:2] + e[:2] * x * n), P[np.argmax(open_)][2] + 4]]), -e[None])[0] < x * n:
            return False
    return True


def beside(Z: np.ndarray) -> np.ndarray:
    """Each vertex's highest neighbour along the grid."""
    P = np.pad(Z, 1, mode="edge")
    return np.max([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]], 0)


def graded(Z: np.ndarray, water: float = -1e9) -> np.ndarray:
    """The land with every vertex raised that stands lower under a neighbour than the land record holds (kit_land.MOST).
    A vertex under the water stays there: what is too high beside it comes down instead."""
    top = np.where(Z < water, water - 8, np.inf)              # the highest each may stand, a step of MOST more for each one away
    while ((near := -beside(-top) + L.MOST) < top).any():
        top = np.minimum(top, near)
    Z = np.minimum(Z, top)
    while (low := np.ceil((beside(Z) - L.MOST) / 8) * 8 > Z).any():
        Z = np.where(low, np.ceil((beside(Z) - L.MOST) / 8) * 8, Z)
    return Z


def lowered(Z: np.ndarray, x0: int, y0: int, solid, water: float = -1e9) -> tuple[dict, list, int]:
    """({vertex: units down, in the land's 8-unit steps}, the spikes that stay, how many there were)"""
    was, memo, first = Z, {}, 0
    Z = graded(Z.copy(), water)
    for turn in range(12):
        got = spikes(Z, x0, y0, solid, water)
        first = first or len(got)
        done = False
        for _, u, v, t in got:
            zu, zv = Z[u[1] - y0, u[0] - x0], Z[v[1] - y0, v[0] - x0]
            if t * (zv - zu) <= LIMIT:
                continue
            y, x = v[1] - y0, v[0] - x0
            most = beside(Z[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2])[min(y, 1), min(x, 1)] - L.MOST       # no lower than the land record holds
            new = float(max(np.floor((zu + LIMIT * .6 / t) / 8), np.ceil(most / 8)) * 8)
            if zv >= water:
                new = max(new, water)                          # from under the water a climb to its height never shows
            if new >= zv:
                continue
            if (v, new) not in memo:
                memo[v, new] = hidden(v, new, lambda x, y: float(Z[min(max(y - y0, 0), len(Z) - 1), min(max(x - x0, 0), len(Z[0]) - 1)]), solid)
            if memo[v, new]:
                Z[v[1] - y0, v[0] - x0] = new
                done = True
        if not done:
            break
    d = Z - was
    return {(int(x + x0), int(y + y0)): float(d[y, x]) for y, x in zip(*np.nonzero(d))}, got, first


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("kit_spikes")
def dressed(places: list[str], change: dict) -> list[tuple[int, int]]:
    """The vertices to lower that a plant or stone of ours is seated beside: open ground dressed by hand, whose things would
    be left in the air. They stay as they are, listed."""
    from tools.places.draft import io
    at = np.array([r["pos"][:2] for p in places for r in io.read_jsonl(io.PLACES / p / "spaces" / "exterior" / "refs.jsonl")
                   if r.get("pos") and not r.get("removed") and (r.get("seat") or {}).get("mode") == "above"] or [[np.inf, np.inf]], float)
    return [v for v, d in change.items() if d < 0 and (np.abs(at - np.array(v[:2]) * STEP).max(1) < STEP).any()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.kit_spikes", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    places = a.places.split(",")
    total, held = L.patched(places)
    at, solid = L.ground(total), Solid(places)
    (x0, y0), (x1, y1) = ((np.floor(b[:2] / STEP).astype(int) + d).tolist() for b, d in zip(solid.box, (-1, 2)))
    Z = np.array([[at(x, y) for x in range(x0, x1 + 1)] for y in range(y0, y1 + 1)])
    change, left, n = lowered(Z, x0, y0, solid, L.water())
    for v in dressed(places, change):
        print(f"  {change.pop(v):.0f} units at {v[0] * STEP}, {v[1] * STEP}: left, things of ours are seated beside it")
    up = [d for d in change.values() if d > 0]
    print(f"{n} steps of land stand in spikes before a wall; {len(change) - len(up)} vertices under the kit to lower, by up to "
          f"{-min([*change.values(), 0]):.0f} units; {len(up)} to raise, by up to {max([*up, 0]):.0f}, where the step down was "
          f"steeper than the land record holds; {len(left)} left")
    for h, u, v, _ in left:
        print(f"  {h:.0f} units at {u[0] * STEP}, {u[1] * STEP}, from {v[0] * STEP}, {v[1] * STEP}")
    if a.write and change:
        L.record(places, change, total, held, WHY)
        n = len(left)
    return bool(n)


if __name__ == "__main__":
    raise SystemExit(main())
