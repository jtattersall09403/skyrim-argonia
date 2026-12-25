"""`edge <structure> [--side n|e|s|w | --from x,y --to x,y] --palette <names> --every <m> [--seed k] --why "<why>"`:
one run of dressing along the stretch of a structure's seam the hand names (skill place-grounds, Bare ground).

The seam is the one the `seams` tool measures: where the structure's mesh meets the land (seams.ground_line), else
its foot rings from its mesh's columns (placemap.footprint) walked by seams.walk, doors and walks left out. A piece goes every `--every` metres, OFFSET out from the foot, its
base drawn from the named palette groups (or form keys) in a seeded shuffled order, turned and sized at random from
the same seed. A point already dressed (a small piece within the seams check's REACH of the seam point) is skipped, two pieces never share a point, and
each piece is laid on the ground and cleared from the meshes' triangles above the land (settle.cut with the ground: a
root in a buried skirt cuts nothing) before it is kept; a piece that
cuts is tried as the next base of the bag, then refused with why. One stretch a call, never a whole place: the hand
then looks at the run from eye height and fixes it piece by piece."""
from __future__ import annotations

import math
import random

from tools.places import seams

OFFSET = 35.0          # half a metre out from the foot
OUTS = (OFFSET, 52.0, 70.0)   # out from the seam a piece is tried at, the last at the seams check's reach
SPACING = 70.0         # no two pieces nearer than a metre; a point with dressing this near is dressed already
MAX_RUN = 140          # pieces one call lays at most: a stretch, never a place
TRIES = 3              # bases tried at a point before it is refused

# the proved seam palette (giovesse-131.md, "Proved seam stretch"): marsh grass, ferns, mossy stones, rubble
PALETTES = {
    "grass": ["King of the Murkmire.esp:0F0ABB", "King of the Murkmire.esp:0F0ABC"],
    "fern": ["King of the Murkmire.esp:768240", "King of the Murkmire.esp:768242", "King of the Murkmire.esp:768244",
             "King of the Murkmire.esp:768246"],
    "stone": ["King of the Murkmire.esp:03A8A9", "King of the Murkmire.esp:03A8AA", "King of the Murkmire.esp:03A8AB",
              "King of the Murkmire.esp:03A8AC", "ArgoniaOwn.esp:00B069", "ArgoniaOwn.esp:00B06D"],
    "rubble": ["King of the Murkmire.esp:089EB0", "King of the Murkmire.esp:089EB1", "King of the Murkmire.esp:089EB2"],
}
SIDES = {"n": (0, 1), "s": (0, -1), "e": (1, 0), "w": (-1, 0)}


def bases_of(names: str) -> list[str]:
    out = []
    for n in str(names or "").split(","):
        n = n.strip()
        if n in PALETTES:
            out += PALETTES[n]
        elif ":" in n:
            out.append(n)
        elif n:
            raise ValueError(f"edge --palette: {n!r} is no group ({', '.join(PALETTES)}) and no form key")
    if not out:
        raise ValueError("edge needs --palette <groups or form keys>")
    return out


class Bag:
    """A seeded shuffled bag: every base once before any again, never the same twice running."""
    def __init__(self, items: list[str], rng: random.Random):
        self.items, self.rng, self.left, self.last = list(items), rng, [], None

    def draw(self) -> str:
        if not self.left:
            self.left = self.items[:]
            self.rng.shuffle(self.left)
            if len(self.left) > 1 and self.left[-1] == self.last:
                self.left[0], self.left[-1] = self.left[-1], self.left[0]
        self.last = self.left.pop()
        return self.last


def stretch(points: list, side: str | None, frm, to) -> list:
    """The points of the stretch named: those facing `side`, or the shorter arc of the ring between the points
    nearest `frm` and `to`."""
    if side:
        v = SIDES[side]
        return [p for p in points if p[2][0] * v[0] + p[2][1] * v[1] > 0.7]
    if frm is None or to is None:
        raise ValueError("edge needs --side n|e|s|w, or --from x,y --to x,y: one stretch a call")
    i = min(range(len(points)), key=lambda k: math.dist(points[k][0], frm))
    j = min(range(len(points)), key=lambda k: math.dist(points[k][0], to))
    a, b = min(i, j), max(i, j)
    inner, outer = points[a:b + 1], points[b:] + points[:a + 1]
    return inner if len(inner) <= len(outer) else outer


def foot_points(sc, rid: str, step: float, walks) -> list:
    from tools.places import placemap
    r = sc.refs.get(rid)
    if r is None:
        raise ValueError(f"edge: no structure {rid} in this scene")
    p = next((q for q in sc.pieces if q["id"] == rid), None)
    fp = placemap.footprint((p or {}).get("model") or "") if p else None
    rings = (fp or {}).get("feet") or (fp or {}).get("rings") or []
    if not rings:
        raise ValueError(f"edge: {rid} has no foot outline read from its mesh")
    doors = [d["pos"][:2] for d in sc.refs.values() if d.get("kind") == "door"]
    if p is not None and p.get("model") and getattr(sc, "ground", None) is not None:   # where its mesh meets the land
        from tools.places.look import rays
        built = [q for q in sc.pieces if q.get("model") and q.get("kind") in ("static", "building") and not small(q)]
        got = seams.clear_of(seams.thin(seams.ground_line(rays.world_tris(p), sc.ground.height, step,
                                                          others=seams.neighbours(p, built), water=getattr(sc.ground, "water", None)), step), doors, walks)
        if got:
            return got
    out = []
    for g in rings:
        W = seams._to_world(g, r["pos"], float((r.get("rot") or [0, 0, 0])[2]), float(r.get("scale") or 1))
        out += list(seams.walk(W, doors, walks, step))
    return out


def run(sc, pos, o, sess, place_one, clear) -> list[dict]:
    """The run's ops. `place_one(base, x, y, rot, scale)` gives one piece's ops laid on the ground; `clear(op)` its
    cut ('' when clear, else why). The run's account rides on the first op as `_edge`."""
    if not pos or not str(o.get("why") or "").strip():
        raise ValueError('edge <structure> --side n|e|s|w | --from x,y --to x,y --palette <names> --every <m> --why "<why>"')
    rid = sc.resolve(pos[0])["pieces"][0]["id"] if hasattr(sc, "resolve") and pos[0] not in sc.refs else pos[0]
    every = float(o.get("every") or 1.0) * 70.0
    if every < SPACING:
        raise ValueError(f"edge --every {o.get('every')}: never under {SPACING / 70:g} m, two pieces at one point")
    xy = lambda v: tuple(float(t) for t in str(v).split(",")[:2]) if v else None   # noqa: E731
    walks = list(getattr(sc, "walks", None) or [])
    pts = stretch(foot_points(sc, rid, every, walks), o.get("side"), xy(o.get("from")), xy(o.get("to")))
    if len(pts) > MAX_RUN:
        raise ValueError(f"edge: the stretch holds {len(pts)} points; name a shorter one (at most {MAX_RUN})")
    rng = random.Random(f"{rid}|{o.get('side')}|{o.get('from')}|{o.get('to')}|{o.get('seed') or 0}")
    bag = Bag(bases_of(o.get("palette")), rng)
    big = {rid}
    near = [tuple(q["m"][i][3] for i in (0, 1)) for q in sc.pieces
            if q["id"] not in big and q.get("kind") not in ("door", "marker", "light") and small(q)]
    width = {pt: half(q) for q in sc.pieces if q["id"] not in big and q.get("kind") not in ("door", "marker", "light")
             and small(q) for pt in [tuple(q["m"][i][3] for i in (0, 1))]}
    stones = seams.strewn([q for q in sc.pieces if q["id"] != rid])
    laid, refused, skipped, ops = [], [], 0, []
    for p, _seg, n in pts:
        x, y = p[0] + n[0] * OFFSET, p[1] + n[1] * OFFSET
        if any(math.dist(p, q) <= seams.REACH + width.get(q, 0.0) or math.dist((x, y), q) < SPACING / 2 for q in near) or \
                (len(stones) and float(((stones - p[:2]) ** 2).sum(1).min()) <= seams.REACH ** 2):
            skipped += 1   # dressed as the seams check counts it (a piece within its reach of the seam), or taken
            continue
        why, done = "", False
        for _ in range(TRIES):
            base = bag.draw()
            rot, scale = rng.uniform(0, 360), round(rng.uniform(0.8, 1.2), 2)
            for out in OUTS:   # a wide plant stepped out from the seam until clear, never past the seam's reach
                x, y = p[0] + n[0] * out, p[1] + n[1] * out
                got = place_one(base, x, y, rot, scale)
                why = clear(got)
                if not why:
                    ops += got
                    near.append((x, y))
                    laid.append(f"{got[0]['ref']['id']} {base} at {x:.0f},{y:.0f}")
                    done = True
                    break
            if done:
                break
        if not done:
            refused.append(f"{x:.0f},{y:.0f}: {why}")
    if ops:
        ops[0]["_edge"] = {"structure": rid, "points": len(pts), "laid": laid, "already_dressed": skipped,
                           "refused": refused}
        return ops
    raise ValueError(f"edge: nothing laid on {rid} ({len(pts)} points, {skipped} already dressed); refused: "
                     + "; ".join(refused[:10]))


def half(q) -> float:
    """A dressing piece's half-width in plan exactly as the seams check reads it (seams.half_width): its mesh
    footprint's area (placemap.footprint), never its box, at its scale."""
    from tools.places import placemap
    m = q.get("m") or [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
    scale = math.hypot(m[0][0], m[1][0], m[2][0]) or 1.0
    return seams.half_width(placemap.footprint(q.get("model") or ""), {"scale": scale})


def small(q) -> bool:
    """Dressing: a rock pile, boulder or plant at any size (as the seams check counts it), else a piece under 4 m2."""
    from tools.places import shape
    name = str(q.get("model") or "").replace("\\", "/").lower()
    if seams.natural(name):
        return True
    S = shape.posed(q)
    return float((S.hi[0] - S.lo[0]) * (S.hi[1] - S.lo[1])) < seams.STRUCT_AREA
