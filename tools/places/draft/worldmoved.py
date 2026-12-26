"""A place's things that may have stood on, or hung from, a world thing a world run placed elsewhere: named for the place's
agent, never moved (what has been built stays built; a change is an edit by a hand).

refresh.bring_level runs it after a place's ground bundle is extracted again: `before` is the world's refs of the old
bundle, `after` of the new. Only the place's free rows (seat `free` or `above`: the rows no seat rule moves) are judged."""
from __future__ import annotations

import math

from tools.places.draft import geom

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


def named(rows: list[dict], before: list[dict], after: list[dict], bases: dict, ground) -> list[str]:
    """One line for each of the place's own free rows, up off the ground, that a world thing no longer standing held. No row is
    moved: a thing's bounds take in whatever stands within a great tree's crown, and a run that moved every row inside them
    carried yards and buildings off their ground. A row placed by a kit or a layout stands on our own pieces."""
    gone = gone_from(before, after)
    said = []
    for row in rows if gone else ():
        if (row.get("seat") or {}).get("mode") not in ("free", "above") or not row.get("pos") or row.get("kit") or row.get("layout"):
            continue
        z = ground(row["pos"][0], row["pos"][1])
        if z is not None and geom.bottom(row, bases) <= z + TOUCH:
            continue
        for w in gone:
            if held_by(row, w, bases):
                said.append(f"{row['id']}: OWED: look at it: it may have stood on or hung from world {w.get('base')} at "
                            f"{w['pos'][0]:.0f},{w['pos'][1]:.0f}, which the world no longer places there")
                break
    return said
