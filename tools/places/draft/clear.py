"""Vegetation clearance: measured on the source, applied to our world's plants.

The source's clearance is how close its own plants come to what it built: for trees and for low plants
separately, the CLEAR_PCT percentile of each plant's distance to the nearest building footprint, street and
doorway, over the plants within the town's reach. Our world's plants (ground bundle refs of layer `world`) closer
than that to what we placed are switched off in clear.jsonl; anything standing inside a footprint, on a street or
in a doorway is always cleared. A plant is measured from its root; a thing of the world whose body at walking height
lies across a street's walking width or a door front goes too, wherever it is rooted (`across`): a great root, a
rock piece many metres wide.
"""
from __future__ import annotations

import math

from tools.places.draft import geom
from tools.places.draft.cluster import rect_dist
from tools.places.draft.paths import PathIndex, dist_to_paths

CLEAR_PCT = 0.1
REACH = 1536.0          # plants this close to a building count towards the measure
DOORWAY = 192.0         # nothing grows closer than this to a door front
CAP = 768.0
STREET_HALF = 128.0
BODY_CLEAR = 48.0       # a street's walking width beyond its surface, and a door front: an actor's radius and a voxel
BODY_STEP = 16.0        # a street is sampled this often against a body's columns (the navmesh's voxel)
TALL = {"tree"}
LOW = {"plant", "groundcover", "rock"}
CLEARED_KINDS = TALL | LOW


def _cls(kind: str) -> str:
    return "tree" if kind in TALL else "low"


def _pct(vals: list[float], q: float) -> float:
    if not vals:
        return 0.0
    v = sorted(vals)
    return v[min(len(v) - 1, int(q * len(v)))]


def distances(p, buildings: list[dict], bases: dict, paths: list[dict], doors: list) -> dict[str, float]:
    return {"building": min((rect_dist(b, bases, *p) for b in buildings), default=1e9),
            "street": dist_to_paths(p, paths) if paths else 1e9,
            "door": min((geom.dist(p, d) for d in doors), default=1e9)}


def measure(veg: list[dict], buildings: list[dict], bases: dict, paths: list[dict], doors: list) -> dict:
    """{tree|low: {building, street, door}}: how close the source's plants come to what it built. For each
    building, door and street point, the distance to its nearest plant of the class; the clearance is the median
    over them (a feature with no plant within REACH does not count)."""
    out: dict[str, dict] = {}
    street_pts = []
    for pa in paths:
        pts = pa["points"]
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(geom.dist(a, b) // 256))
            street_pts.extend((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n))
    for cls in ("tree", "low"):
        pts = [(r["pos"][0], r["pos"][1]) for r in veg if _cls(r.get("kind", "")) == cls]
        res: dict[str, float] = {}

        def nearest(d_of):
            ds = [d for d in (min((d_of(p) for p in pts), default=1e9),) if d < REACH]
            return ds[0] if ds else None
        for name, items, d_of in (
                ("building", buildings, lambda b: (lambda p: rect_dist(b, bases, *p))),
                ("door", doors, lambda d: (lambda p: geom.dist(p, d))),
                ("street", street_pts, lambda q: (lambda p: max(0.0, geom.dist(p, q) - STREET_HALF)))):
            vals = sorted(v for v in (nearest(d_of(it)) for it in items) if v is not None)
            res[name] = round(min(CAP, vals[len(vals) // 2]), 1) if vals else 0.0
        res["samples"] = len(pts)
        out[cls] = res
    return out


def inside_placed(plant: dict, placed: list[dict], bases: dict) -> bool:
    """A plant whose root is inside a placed thing's whole box (true mesh extent or record bounds, as the build
    checks) below its top. A tree of the country's own mix on ground the place moved is no such thing: its box is its
    boughs', and the marsh's plants grow under them as they do under every tree of the world's."""
    from tools.newworld.place.openpad import BANKS
    return any(geom.stands_in(b, bases, plant["pos"], 1.0) for b in placed if b.get("layout") != BANKS)


def stray(world: list[dict], cleared: set, placed: list[dict], bases: dict, paths: list[dict]) -> list[str]:
    """What the build's read-back would find: a plant left standing inside a placed thing or on a street."""
    bad = []
    grid: dict[tuple[int, int], list] = {}
    for b in placed:
        rad = geom.radius(b, bases)
        for gx in range(int((b["pos"][0] - rad) // 1024), int((b["pos"][0] + rad) // 1024) + 1):
            for gy in range(int((b["pos"][1] - rad) // 1024), int((b["pos"][1] + rad) // 1024) + 1):
                grid.setdefault((gx, gy), []).append(b)
    near_paths = paths
    on_street = PathIndex(paths) if paths else None
    for r in world:
        if r.get("kind") not in CLEARED_KINDS or r.get("id") in cleared:
            continue
        near = grid.get((int(r["pos"][0] // 1024), int(r["pos"][1] // 1024)), [])
        if not near and not near_paths:
            continue
        if inside_placed(r, near, bases):
            bad.append(f"world plant {r.get('id')} ({r['base']}) stands in {next(b['id'] for b in near if inside_placed(r, [b], bases))}")
        elif paths and on_street.within(r["pos"][:2], 0.0):
            bad.append(f"world plant {r.get('id')} ({r['base']}) stands on a street")
    return bad


UNFOUNDED = CAP + DOORWAY   # units: past this from every placed thing and street, no rule of the stage clears a plant


def unfounded(rows: list[dict], placed: list[dict], bases: dict, paths: list[dict]) -> list[str]:
    """A clear row that says its plant stands inside a placed footprint while the plant is farther than UNFOUNDED from
    every placed thing's box and every street point: no rule of the clearance stage makes such a row from these place
    files (a row taken from another run's output). The cure is the stage itself: `python -m tools.places draft
    clearance <place> --whole`, its rows committed as it writes them."""
    things = [b for b in placed if "pos" in b]
    pts = [q for p in paths for q in p.get("points") or []]
    bad = []
    for r in rows:
        if r.get("by") != "draft" or r.get("why") != "inside a placed footprint" or "pos" not in r:
            continue
        x, y = r["pos"][0], r["pos"][1]
        near = min([rect_dist(b, bases, x, y) for b in things] + [math.hypot(q[0] - x, q[1] - y) for q in pts],
                   default=1e9)
        if near > UNFOUNDED:
            bad.append(f"clear row {r.get('ref')} ({r['base']}) says inside a placed footprint but stands {near:.0f} "
                       "units from every placed thing and street: not the clearance stage's row "
                       "(python -m tools.places draft clearance <place> --whole)")
    return bad


# the reasons `apply`, `along` and `across` give: the clearance stage's own rows. A draft row with any other reason (a
# plant cleared off the world's road by the ways check) is another step's and the stage keeps it
STAGE_WHYS = ("inside a placed footprint", "doorway", "street", "square", "building", "its body lies across a street",
              "its body stands in a doorway", "its leaves hang in a doorway", "the place lowered the ground from under it")


def apply(world: list[dict], clearance: dict, buildings: list[dict], bases: dict, paths: list[dict],
          doors: list, footprints: list[dict]) -> list[dict]:
    reach = max(max(c[k] for k in ("building", "street", "door")) for c in clearance.values()) + 2048.0
    grid: dict[tuple[int, int], list] = {}

    def cells_round(x, y, r):
        for gx in range(int((x - r) // 2048), int((x + r) // 2048) + 1):
            for gy in range(int((y - r) // 2048), int((y + r) // 2048) + 1):
                yield gx, gy
    for kind, items in (("b", buildings), ("f", footprints)):
        for it in items:
            for k in cells_round(it["pos"][0], it["pos"][1], geom.radius(it, bases)):
                grid.setdefault(k, []).append((kind, it))
    for p in paths:
        for q in p["points"]:
            grid.setdefault((int(q[0] // 2048), int(q[1] // 2048)), []).append(("p", p))
    for d in doors:
        grid.setdefault((int(d[0] // 2048), int(d[1] // 2048)), []).append(("d", d))
    rows = []
    for r in world:
        if r.get("kind") not in CLEARED_KINDS:
            continue
        p = (r["pos"][0], r["pos"][1])
        near_b, near_f, near_p, near_d = [], [], [], []
        seen = set()
        for k in cells_round(p[0], p[1], reach):
            for kind, it in grid.get(k, ()):
                if id(it) in seen:
                    continue
                seen.add(id(it))
                {"b": near_b, "f": near_f, "p": near_p, "d": near_d}[kind].append(it)
        if not seen:
            continue
        c = clearance[_cls(r["kind"])]
        d = distances(p, near_b, bases, near_p, near_d)
        why = None
        if any(rect_dist(f, bases, *p) == 0 for f in near_f) or inside_placed(r, near_b + near_f, bases):
            why = "inside a placed footprint"
        elif d["door"] < max(c["door"], DOORWAY):
            why = "doorway"
        elif d["street"] <= max(c["street"], 0.0):
            why = "street"
        elif d["building"] < c["building"]:
            why = "building"
        if why:
            rows.append({"base": r["base"], "pos": [round(v, 1) for v in r["pos"]], "by": "draft", "why": why,
                         "ref": r.get("id")})
    return sorted(rows, key=lambda x: (x["pos"][0], x["pos"][1], x["base"]))


MOVED = 15.0     # units: the ground is the world's own where the place moves it less (ecology.place.ground_moved)
HANGS = 8.0      # units of air under a world thing's lowest point before it reads as hanging


def lowered(path, pdir):
    """(before, after) of `hung`: the world's ground as its bundle holds it, and that ground with this place's own
    land.jsonl alone (a neighbour clears what its own land leaves in the air)."""
    from tools.places.draft import io
    from tools.places.seat import Ground
    own = Ground.load(path)
    own.apply_patches(io.read_jsonl(pdir / "land.jsonl") if (pdir / "land.jsonl").exists() else [])
    return Ground.load(path).height, own.height


def hung(world: list[dict], cleared: set, bases: dict, before, after) -> list[dict]:
    """The rows for the world's plants and rocks the place's ground leaves in the air: the land under the root goes
    down by MOVED or more (`before`, `after`: height at x, y) and the lowest point of its model stands over HANGS clear of
    it. The world keeps each of its things at the height it was laid at, whatever a place does to the land below."""
    rows = []
    for r in world:
        if r.get("kind") not in CLEARED_KINDS or r.get("id") in cleared or "pos" not in r:
            continue
        x, y, z = r["pos"]
        a, b = before(x, y), after(x, y)
        if a is None or b is None or a - b < MOVED:
            continue
        box = (bases.get(r["base"]) or {}).get("bounds")
        low = z + (min(box[0][2], 0.0) if box else 0.0) * float(r.get("scale") or 1.0)
        if low - b > HANGS:
            rows.append({"base": r["base"], "pos": [round(v, 1) for v in r["pos"]], "by": "draft",
                         "why": "the place lowered the ground from under it", "ref": r.get("id")})
    return rows


def along(world: list[dict], clearance: dict, paths: list[dict], cleared: set) -> list[dict]:
    """The rows `apply` adds for streets alone, for world plants not yet cleared: what a street laid after the draft
    (re-laid on the built network) clears by the same measure."""
    rows = []
    idx = PathIndex(paths, max([max(c["street"], 0.0) for c in clearance.values()] + [0.0]))
    for r in world:
        if r.get("kind") not in CLEARED_KINDS or r.get("id") in cleared:
            continue
        p = (r["pos"][0], r["pos"][1])
        if idx.within(p, max(clearance[_cls(r["kind"])]["street"], 0.0)):
            rows.append({"base": r["base"], "pos": [round(v, 1) for v in r["pos"]], "by": "draft", "why": "street",
                         "ref": r.get("id")})
    return rows


def squares(world: list[dict], open_spaces: list[dict], cleared: set) -> list[dict]:
    """The rows for world plants rooted inside an open space of the place (`draft.squares`: a square, a market, a
    landing a crowd stands on, each {at, r}): the space is kept open like a street."""
    rows = []
    for r in world:
        if r.get("kind") not in CLEARED_KINDS or r.get("id") in cleared:
            continue
        if any(math.dist(r["pos"][:2], q["at"][:2]) <= float(q.get("r") or 0) for q in open_spaces if q.get("at")):
            rows.append({"base": r["base"], "pos": [round(v, 1) for v in r["pos"]], "by": "draft", "why": "square",
                         "ref": r.get("id")})
    return rows


def across(world: list[dict], cleared: set, paths: list[dict], doors: list, bodies) -> list[dict]:
    """The rows for world things not yet cleared whose body stands in the way: its solid collision at walking height
    (`bodies.columns`: the columns the navmesh is cut round it by) comes within BODY_CLEAR of a street's surface or
    of a door front, wherever its root is. The built navmesh would have a hole there, and the street no way through."""
    import numpy as np
    from scipy.spatial import cKDTree
    pts, rad, door = [], [], []
    for pa in paths:
        for a, b in zip(pa["points"], pa["points"][1:]):
            n = max(1, int(geom.dist(a, b) // BODY_STEP))
            pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
        rad += [pa.get("width", 2 * STREET_HALF) / 2 + BODY_CLEAR] * (len(pts) - len(rad))
    door = [False] * len(pts) + [True] * len(doors)
    pts += [(d[0], d[1]) for d in doors]
    rad += [BODY_CLEAR] * len(doors)
    if not pts:
        return []
    P, R, D = np.array(pts, float), np.array(rad, float), np.array(door, bool)
    tree = cKDTree(P)
    rows = []
    for r in world:
        if r.get("kind") not in CLEARED_KINDS or r.get("id") in cleared:
            continue
        reach = bodies.reach(r)
        near = tree.query_ball_point(r["pos"][:2], reach + R.max() + BODY_STEP) if reach else []
        if not near:
            continue
        cols = bodies.columns(r)
        if not len(cols):
            continue
        d, _ = cKDTree(cols).query(P[near])
        hit = d <= R[near]
        if hit.any():
            why = "its body lies across a street" if (hit & ~D[near]).any() else "its body stands in a doorway"
            rows.append({"base": r["base"], "pos": [round(v, 1) for v in r["pos"]], "by": "draft", "why": why,
                         "ref": r.get("id")})
    return rows
