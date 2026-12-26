"""Large things that interpenetrate on their real outlines: two boats, a hut in a platform, a ship in a dock.

    python -m tools.places outline-overlap <place_id> [...]     # on the committed files; exit 1 on a finding

The overlap rule's own test (check.overlap_pairs) asks whether one thing's origin stands inside the other's box, which
two hulls side by side with their origins apart pass. This one poses each large thing's plan outline, traced from its
mesh (placemap.footprint, the outline the place map draws: never a box), and measures the area two outlines share
where their heights meet. A pair the source had so (the overlap rule's `_source_had`: one rests on the other, a
copied cluster or interior kept rigid) is not a finding, nor is a board set upright against a room's wall as its
facing, against that wall or a facing beside it on the same plane (tools/places/facing). `check` adds these to its overlap findings."""
from __future__ import annotations

import re
import sys

import numpy as np

KINDS = {"building", "static", "furniture", "activator"}
LARGE = 10 * 4900.0      # units^2: ten square metres of plan outline (1 m = 70 units) or more
SHARED = 1 * 4900.0      # a square metre shared is a finding
GRID = 8.0               # units: the grid the shared area is counted on (the traced outline's own cell)
SQM = 4900.0
CANOPY = ("hist", "tree")


def posed(rows: list[dict], model_of) -> list[dict]:
    from tools.places import placemap
    out = []
    for r in rows:
        if r.get("kind") not in KINDS or not r.get("pos"):
            continue
        m = model_of(r)
        if m and any(w in m.lower() for w in CANOPY):
            continue   # a tree's or Hist's outline is its canopy, over what stands below, not a body beside it
        fp = placemap.footprint(m) if m else None
        if not fp or not fp.get("rings"):
            continue
        sc = float(r.get("scale") or 1)
        if fp["area"] * sc * sc < LARGE:
            continue
        rz = (r.get("rot") or [0, 0, 0])[2]
        g = placemap.Outline([placemap.to_world(ring, r["pos"], rz, sc) for ring in fp["rings"]])
        z = (r["pos"][2] + sc * fp["z"][0], r["pos"][2] + sc * fp["z"][1])
        out.append({"row": r, "outline": g, "z": z})
    return out


def shared_area(a, b) -> float:
    """The plan area (units^2) both outlines hold, counted on an 8-unit grid over their boxes' overlap."""
    x0, y0 = max(a.box[0], b.box[0]), max(a.box[1], b.box[1])
    x1, y1 = min(a.box[2], b.box[2]), min(a.box[3], b.box[3])
    if x0 >= x1 or y0 >= y1:
        return 0.0
    n = 0
    for x in np.arange(x0 + GRID / 2, x1, GRID):
        for y in np.arange(y0 + GRID / 2, y1, GRID):
            if a.holds((x, y)) and b.holds((x, y)):
                n += 1
    return n * GRID * GRID


def pairs(rows: list[dict], model_of, states=None) -> list[tuple[dict, dict, float]]:
    from tools.places.check import _source_had
    from tools.places import facing
    things = posed(rows, model_of)
    rooms: dict = {}   # a room's wall facings and shell (tools/places/facing), read once per room that has a pair

    def faced(space):
        if space not in rooms:
            rows_in = [dict(r, model=model_of(r)) for r in rows if r.get("space", "exterior") == space]
            rooms[space] = facing.room(rows_in)
        return rooms[space]
    out = []
    for i, a in enumerate(things):
        for b in things[i + 1:]:
            ra, rb = a["row"], b["row"]
            if ra.get("space", "exterior") != rb.get("space", "exterior"):
                continue
            if a["z"][1] <= b["z"][0] or b["z"][1] <= a["z"][0]:
                continue   # one passes over the other
            ga, gb = a["outline"], b["outline"]
            if ga.box[2] <= gb.box[0] or gb.box[2] <= ga.box[0] or ga.box[3] <= gb.box[1] or gb.box[3] <= ga.box[1]:
                continue
            sa = {**ra, "space": ra.get("space", "exterior")}
            sb = {**rb, "space": rb.get("space", "exterior")}
            if _source_had(sa, sb, states):
                continue
            if sa["space"] != "exterior" and facing.exempt(ra.get("id"), rb.get("id"), *faced(sa["space"])):
                continue   # a board set against the room's wall is its facing, not an overlap
            s = shared_area(ga, gb)
            if s >= SHARED:
                out.append((ra, rb, s))
    return out


# a body with walls or cloth, by its model's own name (never a platform, dock or the folder it lies in)
WALLED = re.compile(r"(?:^|[\\/])[^\\/]*(?:tent|hut|house|shack|hall|cabin|longhouse)[a-z]?\d*\.nif$", re.I)
BRANCH_IN = 12          # a tree's mesh vertices inside a building's outline, between its floor and roof: a branch through it
BRANCH_SKIN = 30.0      # units kept off the building's floor and top (a root at its foot, a bough over its roof)


def branches(rows: list[dict], model_of, states=None) -> list[tuple[dict, dict, int]]:
    """Each tree or plant whose real mesh passes into a building's body: its vertices inside the building's traced
    outline, between the building's floor and top (BRANCH_SKIN off each), at least BRANCH_IN of them; the overlap
    rule's own test reads a tree by its trunk's collision, so a bough through a tent's cloth or a hut's wall passes it."""
    from tools.places.check import _source_had
    from tools.places import xform
    from tools.places.look.outline import model_tris
    blds = [b for b in posed([dict(r, kind="building") if WALLED.search(model_of(r) or "") else r for r in rows], model_of)
            if WALLED.search(model_of(b["row"]) or "")]   # a tent of the clutter kind is a walled body too
    out = []
    for t in rows:
        if t.get("kind") not in ("tree", "plant") or not t.get("pos") or t.get("removed"):
            continue
        if t.get("space", "exterior") != "exterior":
            continue   # a bundle of herbs hung in a room is inside its shell, as it should be
        m = model_of(t)
        if t.get("layout") and str(t["id"]).startswith("LAY") and not str(t.get("why")).startswith("a tree "):
            continue   # the placer proved it free of every wall by its triangles (herbs under an eave, a pot in an arcade); a tree's boughs are read here again
        if not m or "hist" in m.lower():
            continue   # a Hist's boughs over a place are its canopy, as the place was built round it
        near = [b for b in blds if b["row"].get("space", "exterior") == t.get("space", "exterior")
                and b["outline"].box[0] - 600 <= t["pos"][0] <= b["outline"].box[2] + 600
                and b["outline"].box[1] - 600 <= t["pos"][1] <= b["outline"].box[3] + 600]
        if not near:
            continue
        T = model_tris(m)
        if T is None:
            continue
        M = np.asarray(xform.matrix(t["pos"], t.get("rot") or [0, 0, 0], float(t.get("scale") or 1.0)), float)
        V = T.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        for b in near:
            if b["row"].get("id") == t.get("id"):
                continue
            g, (z0, z1) = b["outline"], b["z"]
            box = (V[:, 0] >= g.box[0]) & (V[:, 0] <= g.box[2]) & (V[:, 1] >= g.box[1]) & (V[:, 1] <= g.box[3]) \
                & (V[:, 2] > z0 + BRANCH_SKIN) & (V[:, 2] < z1 - BRANCH_SKIN)
            n = sum(1 for x, y in V[box][:, :2] if g.holds((x, y)))
            if n >= BRANCH_IN and not _source_had({**t, "space": t.get("space", "exterior")},
                                                  {**b["row"], "space": b["row"].get("space", "exterior")}, states):
                out.append((t, b["row"], n))
    return out


def branch_lines(found) -> list[str]:
    return [f"{t['id']}'s branches pass into {b['id']} ({n} of its mesh's points inside the building's body)"
            for t, b, n in found]


def lines(found) -> list[str]:
    return [f"{a['id']} and {b['id']} share {s / SQM:.1f} square metres of their outlines" for a, b, s in found]


def committed(pid: str) -> tuple[list[dict], dict]:
    from tools.places import placemap
    root = placemap.PLACES / pid
    rows = placemap.jsonl(root / "spaces" / "exterior" / "refs.jsonl")
    bases = {}
    for b in (placemap.BUNDLES / f"draft.{pid}", placemap.BUNDLES / f"ground.{pid.split('@')[0]}"):
        for x in placemap.jsonl(b / "bases.jsonl"):
            bases.setdefault(x["key"], x)
    return rows, bases


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.strip().splitlines()[2].strip())
        return 2
    bad = 0
    for pid in argv:
        rows, bases = committed(pid)
        from tools.places import placemap, states as ST
        found = pairs(rows, lambda r: (bases.get(r.get("base")) or {}).get("model"), ST.load(placemap.PLACES / pid))
        print(f"{pid}: {len(found)} pair{'s' if len(found) != 1 else ''} interpenetrate on their outlines")
        for s in lines(found):
            print("  " + s)
        bad += bool(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
