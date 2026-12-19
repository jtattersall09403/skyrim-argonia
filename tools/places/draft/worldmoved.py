"""A place's things that stood on, or hung from, a world thing a world run moved: each follows its world thing where the
world placed the same thing again near by, is set down on the ground where it sat on the thing's top, and is otherwise
named for the place's agent (a rope hung in a tree the world no longer places there has nothing to hang from).

refresh.bring_level runs it after a place's ground bundle is extracted again: `before` is the world's refs of the old
bundle, `after` of the new. Only the place's free rows (seat `free` or `above`: the rows no seat rule moves) are
judged; a row seated by a rule (ground, on a piece of ours, stilts) is seated again by its rule."""
from __future__ import annotations

import math

from tools.places.draft import geom

FOLLOW = 256.0    # units: the world's same thing placed again this near is the thing moved, and what it held follows
TOUCH = 48.0      # units: a row whose foot lies this near a thing's top rests on it
SAME = 1.0        # units: a world ref at the same base and place is the same ref


def _top(r: dict, bases: dict) -> float:
    b = geom.bounds(r, bases)
    return r["pos"][2] + (b[1][2] if b else 0.0)


def held_by(row: dict, w: dict, bases: dict) -> str | None:
    """'on' when the row rests on the world thing's top, 'in' when it hangs in or leans on its body above the ground
    (a rope in a tree's crown), None when the two are apart or the row stands on the ground beside it."""
    if math.dist(row["pos"][:2], w["pos"][:2]) > geom.radius(w, bases):
        return None
    lo, top, wlo = geom.bottom(row, bases), _top(row, bases), geom.bottom(w, bases)
    wtop = _top(w, bases)
    if lo <= wlo + 32.0 or lo > wtop + TOUCH or top < wlo:
        return None                       # at the thing's foot (on the ground beside it), above it, or under it
    return "on" if lo >= wtop - TOUCH else "in"


def gone_from(before: list[dict], after: list[dict]) -> list[dict]:
    """The world refs of `before` the world no longer places as they were."""
    now: dict = {}
    for w in after:
        now.setdefault(w.get("base"), []).append(w["pos"])
    return [w for w in before if not any(math.dist(p[:2], w["pos"][:2]) <= SAME and abs(p[2] - w["pos"][2]) <= SAME
                                         for p in now.get(w.get("base"), ()))]


def follow(rows: list[dict], before: list[dict], after: list[dict], bases: dict, ground) -> list[str]:
    """Move the place's free rows the world's moved things held, in place; one line a row said."""
    gone = gone_from(before, after)
    if not gone:
        return []
    olds = {(w.get("base"), tuple(w["pos"])) for w in before}
    fresh = [w for w in after if (w.get("base"), tuple(w["pos"])) not in olds]
    said = []
    for row in rows:
        if (row.get("seat") or {}).get("mode") not in ("free", "above") or not row.get("pos"):
            continue
        for w in gone:
            how = held_by(row, w, bases)
            if how is None:
                continue
            near = [n for n in fresh if n.get("base") == w.get("base") and math.dist(n["pos"][:2], w["pos"][:2]) <= FOLLOW]
            where = f"world {w.get('base')} at {w['pos'][0]:.0f},{w['pos'][1]:.0f}"
            if near:
                n = min(near, key=lambda n: math.dist(n["pos"], w["pos"]))
                turn = (n.get("rot") or [0, 0, 0])[2] - (w.get("rot") or [0, 0, 0])[2]
                dx, dy = row["pos"][0] - w["pos"][0], row["pos"][1] - w["pos"][1]
                c, s = math.cos(-turn), math.sin(-turn)   # the game's z turn is clockwise seen from above
                row["pos"] = [round(n["pos"][0] + dx * c - dy * s, 2), round(n["pos"][1] + dx * s + dy * c, 2),
                              round(row["pos"][2] + n["pos"][2] - w["pos"][2], 2)]
                rot = list(row.get("rot") or [0, 0, 0])
                row["rot"] = [rot[0], rot[1], round(rot[2] + turn, 5)]
                said.append(f"{row['id']}: followed {where}, placed again at {n['pos'][0]:.0f},{n['pos'][1]:.0f}")
            elif how == "on" and (z := ground(row["pos"][0], row["pos"][1])) is not None:
                drop = row["pos"][2] - z - (row["pos"][2] - geom.bottom(row, bases))
                row["pos"] = [row["pos"][0], row["pos"][1], round(row["pos"][2] - drop, 2)]
                said.append(f"{row['id']}: set down on the ground ({drop:.0f} units): it stood on {where}, which the "
                            "world no longer places")
            else:
                said.append(f"{row['id']}: OWED: it hung from {where}, which the world no longer places: hang it from "
                            "something that stands, or take it out")
            break
    return said
