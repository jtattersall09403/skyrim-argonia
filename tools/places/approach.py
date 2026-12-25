"""The approach check: is each way into a town designed, and does a walker coming in see what the design promises?
(docs/design/town-approaches.md; the rules' evidence in docs/research/skyrim/approaches-and-ways-in.md.)

A town, city or village of ours declares its ways in in `newworld/places/<place>/approaches.json` (the schema is in
town-approaches.md, "The approaches file"): every world road that reaches it, every landing by water, every travel
stop (rootworm, boat) and the fast-travel arrival (the world's map marker) is a way, each with its route from 300 m
out to its threshold, the streets from the threshold to the heart, its landmark and its facing. The findings:

  A1 designed     the place has the file, and every road's way in, every travel stop and the map marker is a way
  A2 arrival      the place's arrival (arrival.json, where the travel power and the map marker both land), the map
                  marker and every travel stop's arrival stand within ARRIVAL of a way's threshold; an arrival outside
                  its threshold faces it, one at it faces along the way's first street (within FACING degrees);
                  one within HEART_R of the heart faces its landmark
  A3 street       a way's streets run unbroken from its threshold to the heart, at least STREET_W wide for a road's
                  way into a city or town (a raised walk: the deck it runs on, measured from the meshes, as
                  Morthal's boardwalks walk 256 wide), and painted (a `trodden` street paints nothing and grass grows on it,
                  unless the world's road paint already lies under it)
  A4 landmark     the way's landmark is in sight at eye height (SEEN_SHARE of its upper part unoccluded), through
                  the real meshes and the canopy, from at
                  least one of its stations out (default 300, 150, 60 m: the reveal; Skyrim's cities hide theirs
                  again under the walls) and from the first view inside, 15 m along the first street
  A5 lights       no stretch of a way's streets longer than LIGHT_GAP without a light within LIGHT_REACH of its line
  A6 signs        every trader, smith, inn and healer whose door is within SIGN_STREET of a way's street has its
                  sign or banner within SIGN_DOOR of the door
  A7 guards       a road's or a water way's threshold into a city or town has a guard's post or a stop on a guard's
                  patrol within GUARD_R (Skyrim's guards patrol out from inside; Riften alone posts one at its gate)
  A8 music       walking in along each way, the place's own music region (music/place_cells.json) begins within
                  MUSIC_R of the threshold, not out on the road (Skyrim changes a town's music at its gate); a
                  cell holding the place's own building or door plays it wherever it stands
  A9 gates       a gate is a way through a wall: a way called a gate names the natural barrier its wall reaches on
                  each side (`wall`); a way with no wall has no stockade piece within GATE_R of its threshold

Without the file a town still gets the findings that need none: its map marker against its streets (A2) and its
streets' paint (A3), so a place drafted before this check shows its faults at once.

    python -m tools.places approach <place> [--no-sight]
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
M = 70.0
TOWN_KINDS = {"city", "town", "village"}
ROAD_KINDS = {"city", "town"}
ARRIVAL = 170 * M         # Skyrim's cities land fast travel at the stables on the road, 24 to 165 m short of the gate
AT_GATE = 20 * M          # an arrival this near its threshold looks along the first street; further out, at the gate
FACING = 45.0
STREET_W = 256.0
LIGHT_GAP = 30 * M
LIGHT_REACH = 8 * M
SIGN_STREET = 25 * M
SIGN_DOOR = 10 * M
GUARD_R = 20 * M
GATE_R = 20 * M            # a stockade piece this near a way's threshold stands for a wall (A9)
STOCKADE = {"King of the Murkmire.esp:055575", "King of the Murkmire.esp:055576",   # the cypress palisade's
            "King of the Murkmire.esp:055577", "King of the Murkmire.esp:05557F",   # runs, corners and gate
            "King of the Murkmire.esp:05557E", "King of the Murkmire.esp:05555A"}
MUSIC_R = 4096 / M + 1   # one cell, in metres
HEART_R = 30 * M           # within this of the heart a way has reached it (A3), and an arrival there faces the landmark (A2)
JOIN = 6 * M              # two streets of a way meet when their ends are this close
STATIONS = (300, 150, 60)   # the reveal: the landmark seen from at least one of a way's stations out
INSIDE = 15 * M             # the first view inside: this far along the first street from the threshold
SEEN_SHARE = 0.2            # a landmark is in sight when a fifth of its upper part is unoccluded: a glimpse through
                            # a gap in the canopy is not a reveal
ROAD_SHARE_PAINTED = 0.6
SERVICE = re.compile(r"trader|smith|inn|healer|apothecary|merchant", re.I)
LIGHTISH = re.compile(r"lantern|lamp|brazier|torch|candle|fire", re.I)
SIGNISH = re.compile(r"sign|banner", re.I)


def load_file(place: str, places: Path | None = None) -> dict | None:
    f = (places or ROOT / "newworld" / "places") / place.split("@")[0] / "approaches.json"
    return json.loads(f.read_text()) if f.exists() else None


def marker_of(place: str) -> dict | None:
    f = ROOT / "out" / "newworld" / "plugin" / "map" / "markers.json"
    if not f.exists():
        return None
    for m in json.loads(f.read_text()).get("markers", []):
        if m.get("place") == place.split("@")[0]:
            return m
    return None


def arrival_of(place: str, places: Path | None = None) -> dict | None:
    """The place's designed arrival (arrival.json: x, y, face), where the travel power and the map marker land."""
    from tools.newworld import teleports
    return teleports.arrival(places or ROOT / "newworld" / "places", place.split("@")[0])


def seg_dist(p, a, b) -> float:
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    t = 0 if not L2 else max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2))
    return math.hypot(p[0] - (ax + t * (bx - ax)), p[1] - (ay + t * (by - ay)))


def line_dist(p, pts) -> float:
    if len(pts) == 1:
        return math.dist(p[:2], pts[0][:2])
    return min(seg_dist(p, a, b) for a, b in zip(pts, pts[1:]))


def bearing(a, b) -> float:
    """Compass bearing from a to b: 0 north, 90 east."""
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360


def ang_diff(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def stops(P: dict) -> list[dict]:
    """The place's travel stops' arrivals: its added rows that are a map marker or name a stop."""
    out = []
    for r in ((P.get("draft") or {}).get("add") or []):
        if r.get("map_marker") or r.get("stop"):
            out.append({"name": r.get("map_marker") or r.get("stop"), "at": r["pos"][:2], "stop": r.get("stop"),
                        "marker": bool(r.get("map_marker"))})
    return [s for s in out if s["marker"]]


def street_runs(way: dict, paths: dict) -> list[list]:
    return [paths[i]["points"] for i in way.get("streets") or [] if i in paths]


def walk_floor(pts: list, at) -> float | None:
    """The floor a walk's line stands on at a point (its nearest point's own height, where the line carries one): a raised
    walk's deck, so the eye of its first view inside stands on the deck, not on the ground under it."""
    q = min(pts, key=lambda p: math.dist(p[:2], at[:2])) if pts else None
    return float(q[2]) if q is not None and len(q) > 2 else None


def street_from(pts: list, at) -> list:
    """A street's points running away from `at` (its nearer end first)."""
    return pts if math.dist(pts[0][:2], at[:2]) <= math.dist(pts[-1][:2], at[:2]) else pts[::-1]


DECK_AT = (5 * M, 10 * M, 15 * M)   # where a raised walk's deck is measured: along its first 15 m from the threshold
DECK_STEP = 16.0


def deck_width(pts: list, refs: list[dict]) -> float | None:
    """The width of the deck a raised walk runs on, from the walked surface of the pieces' real meshes under it: at
    each of DECK_AT along the line, the unbroken walked run across it at the deck's height; the narrowest of them.
    Morthal's boardwalks (WalkwayFull02 and 03, measured 2026-12-03) walk 256 units wide: a raised walk that wide
    meets a main street's width though the walk line drawn on it is narrower. None where no deck lies under the line."""
    from tools.places import shape, xform
    from tools.places import sightfield as SF
    if len(pts) < 2:
        return None
    posed = {}
    widths = []
    for s in DECK_AT:
        if s > SF.length(pts):
            break
        x, y = SF.along(pts, s)
        a, b = SF.along(pts, max(0.0, s - 64)), SF.along(pts, s + 64)
        L = math.dist(a, b) or 1.0
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        near = [r for r in refs if r.get("pos") and r.get("model") and math.dist(r["pos"][:2], (x, y)) < 1200]

        def walked(px, py):
            zs = []
            for r in near:
                if r["id"] not in posed:
                    try:
                        posed[r["id"]] = shape.posed({"model": r["model"], "m": xform.matrix(
                            r["pos"], r.get("rot") or [0, 0, 0], float(r.get("scale") or 1.0))})
                    except Exception:   # a model the shapes cannot read stands for no deck
                        posed[r["id"]] = None
                P = posed[r["id"]]
                z = P.at(px, py, "walk") if P is not None else None
                if z is not None:
                    zs.append(z)
            return zs
        mid = walked(x, y)
        if not mid:
            continue
        z0 = max(mid)
        run = 0
        for sgn in (1, -1):
            k = 1
            while k * DECK_STEP <= 600 and any(abs(z - z0) <= 24 for z in walked(x + sgn * nx * k * DECK_STEP,
                                                                                  y + sgn * ny * k * DECK_STEP)):
                k += 1
            run += k - 1
        widths.append((run + 1) * DECK_STEP)
    return min(widths) if widths else None


def gaps_without(points_line: list, lights: list, gap: float, reach: float) -> list[tuple[float, float]]:
    """Stretches (start, length) of a line longer than gap with no light within reach."""
    near = [q for q in lights if line_dist(q, points_line) <= reach]
    out, s, last = [], 0.0, 0.0
    step = 2 * M
    for a, b in zip(points_line, points_line[1:]):
        L = math.dist(a[:2], b[:2])
        t = 0.0
        while t <= L:
            x, y = a[0] + (b[0] - a[0]) * (t / L if L else 0), a[1] + (b[1] - a[1]) * (t / L if L else 0)
            if any(math.dist((x, y), q[:2]) <= reach for q in near):
                if s - last > gap:
                    out.append((last, s - last))
                last = s
            t += step
            s += step
    if s - last > gap:
        out.append((last, s - last))
    return out


def patrol_stops(guards: list[dict], refs: list[dict]) -> list:
    """Every outdoor stop on a guard's patrol (a routine `patrol` at a point or at a placed ref): Skyrim's guards walk
    out from inside past their gates (Riften alone posts one there), so a threshold on a patrol is a guarded one."""
    where = {r.get("id"): r.get("pos") for r in refs if r.get("pos")}
    out = []
    for g in guards:
        out += (g.get("patrol") or {}).get("points") or []
        for s in g.get("routine") or []:
            at = s.get("at") or {}
            if s.get("kind") != "patrol" or at.get("space") not in (None, "exterior"):
                continue
            p = at.get("pos") or where.get(at.get("ref"))
            if p:
                out.append(p)
    return out


def at_start(pid: str, refs: list[dict]) -> list[dict]:
    """The place's refs a new game starts with: a ref a quest state switches off at the start (a dead Hist waiting on
    its ending) stands in no line of sight (states.jsonl, the default state)."""
    from tools.places import placemap, states as ST
    sts = ST.load(placemap.PLACES / pid)
    st, named = ST.default(sts), ST.named_parents(sts)
    return [r for r in refs if ST.enabled(r, st, named)]


def landmark_own(A: dict, refs: list[dict]) -> set:
    """A landmark's own refs and every ref standing where one of them stands (the same Hist sick, healed or dead in
    its quest states): a landmark never hides itself, in whichever state it is shown."""
    own = {rid for l in A.get("landmarks") or [] for rid in l.get("refs") or []}
    at = [r["pos"] for r in refs if r["id"] in own and r.get("pos")]
    return own | {r["id"] for r in refs if r.get("pos") and any(math.dist(r["pos"], p) < 1.0 for p in at)}


def landmark_at(A: dict, ctx: dict, lid: str | None):
    """Where a landmark stands in plan: the mean of its refs' positions, or None."""
    lm = next((x for x in A.get("landmarks") or [] if x.get("id") == lid), None)
    byid = {r["id"]: r for r in ctx.get("refs") or [] if r.get("pos")}
    got = [byid[i]["pos"] for i in (lm or {}).get("refs") or [] if i in byid]
    return (sum(p[0] for p in got) / len(got), sum(p[1] for p in got) / len(got)) if got else None


def faults(place: str, ctx: dict | None = None, sight: bool = True, blockers: dict | None = None) -> list[str]:
    """The findings. ctx (a test's) may give: kind, file, marker, paths, services, refs (x, y, model/edid/kind),
    people, ways_in, place (place.json), road_share (fn of points -> share), field (a sightfield.Field), pieces.
    `blockers`: filled, for each A4 finding, with {what stands in its lines: the way's id} (sight_blockers)."""
    ctx = ctx if ctx is not None else context(place, sight)
    kind = ctx.get("kind")
    if kind not in TOWN_KINDS:
        return []
    A = ctx.get("file")
    paths = {p["id"]: p for p in ctx.get("paths") or []}
    kit_built = (ctx.get("place") or {}).get("kind") == "kit"
    streets = [p for p in paths.values() if p.get("kind") == "street"]
    out: list[str] = []
    mk = ctx.get("marker")
    share = ctx.get("road_share") or (lambda pts: 0.0)
    # A3 without the file: every street of the place painted
    def paint_faults(ps):
        for p in ps:
            if p.get("style") == "trodden" and share(p["points"]) < ROAD_SHARE_PAINTED:
                out.append(f"A3 street: {p.get('name') or p['id']} is `trodden`: nothing is painted under it and the "
                           f"world's road paint covers {share(p['points']):.0%} of it, so grass grows over the way; paint "
                           "it as a street")
    if A is None:
        out.append(f"A1 designed: {place} is a {kind} with no approaches.json: none of its ways in is designed (route, "
                   "threshold, streets to the heart, landmark, facing); design each by docs/design/town-approaches.md")
        if not ctx.get("arrival"):
            out.append("A2 arrival: no arrival.json: the travel power lands at the record's middle point and the map "
                       "marker stands there too; set the arrival at the threshold of the main way in, facing along it")
        if mk:
            d = min((line_dist((mk["x"], mk["y"]), p["points"]) for p in streets), default=math.inf)
            if d > ARRIVAL:
                out.append(f"A2 arrival: the map marker (fast travel's arrival) at {round(mk['x'])},{round(mk['y'])} is "
                           f"{d / M:.0f} m from any street of the place: a traveller arrives at a blank edge, not at a way in")
        paint_faults(streets)
        return out
    ways = A.get("ways") or []
    heart = A.get("heart")
    marks = {l["id"]: l for l in A.get("landmarks") or []}
    # A1
    for w in ctx.get("ways_in") or []:
        if w.get("kind") != "road":
            continue
        if not any(math.dist(w["at"][:2], x["threshold"][:2]) <= ARRIVAL * 2 or str(x.get("road")) == str(w.get("road"))
                   for x in ways if x.get("threshold")):
            out.append(f"A1 designed: the world road {w.get('road')} reaches the place at {[round(v) for v in w['at'][:2]]} "
                       f"({w.get('label')}) and no way in of approaches.json takes it")
    for s in stops(ctx.get("place") or {}):
        if not any(x.get("threshold") and math.dist(s["at"], x["threshold"][:2]) <= ARRIVAL for x in ways):
            out.append(f"A1 designed: the travel stop {s['name']} arrives at {[round(v) for v in s['at']]}, at no way in's "
                       "threshold: design its arrival as a way in (route, threshold, first view)")
    # A2
    arv = ctx.get("arrival")
    arrivals = [("the map marker", (mk["x"], mk["y"]))] if mk else []
    if not arv:
        out.append("A2 arrival: no arrival.json: the travel power lands at the record's middle point, not at a way in")
    else:
        arrivals.append(("the travel power's arrival", (arv["x"], arv["y"])))
        w = min((x for x in ways if x.get("threshold")), key=lambda x: math.dist((arv["x"], arv["y"]), x["threshold"][:2]),
                default=None)
        run = street_runs(w, paths) if w else []
        if not arv.get("face"):
            out.append("A2 arrival: arrival.json gives no `face`: the arrival must look along its way in")
        elif w and math.dist((arv["x"], arv["y"]), w["threshold"][:2]) > AT_GATE:
            want, got = bearing((arv["x"], arv["y"]), w["threshold"]), bearing((arv["x"], arv["y"]), arv["face"])
            if ang_diff(want, got) > FACING:
                out.append(f"A2 arrival: the arrival stands outside {w.get('name', w['id'])} facing {got:.0f} degrees, "
                           f"but the threshold lies at {want:.0f}: an arrival outside a gate faces the gate")
        elif run and len(run[0]) > 1:
            p0 = min(run[0], key=lambda q: math.dist(q[:2], (arv["x"], arv["y"])))
            far = max((run[0][0], run[0][-1]), key=lambda q: math.dist(q[:2], p0[:2]))
            want, got = bearing((arv["x"], arv["y"]), far), bearing((arv["x"], arv["y"]), arv["face"])
            if ang_diff(want, got) > FACING:
                out.append(f"A2 arrival: the arrival faces {got:.0f} degrees but its way's first street runs {want:.0f}: "
                           "an arrival looks along the way in, toward the heart")
    arrivals += [(f"the stop {s['name']}", tuple(s["at"])) for s in stops(ctx.get("place") or {})]
    for name, at in arrivals:
        near = [x for x in ways if x.get("threshold") and math.dist(at, x["threshold"][:2]) <= ARRIVAL]
        if not near:
            out.append(f"A2 arrival: {name} at {round(at[0])},{round(at[1])} is not within {ARRIVAL / M:.0f} m of any way's "
                       "threshold: a traveller arrives at a blank edge")
            continue
    for w in ways:
        if w.get("kind") in ("travel-power", "rootworm", "boat-travel") and w.get("facing_deg") is None:
            out.append(f"A2 arrival: way {w['id']} is an arrival with no facing_deg")
        if w.get("facing_deg") is not None:
            run = street_runs(w, paths)
            if run and len(run[0]) > 1:
                p0 = min(run[0], key=lambda q: math.dist(q[:2], w["threshold"][:2]))
                ahead = run[0][-1] if math.dist(run[0][0][:2], p0[:2]) < math.dist(run[0][-1][:2], p0[:2]) else run[0][0]
                want = bearing(w["threshold"], ahead)
                lm = landmark_at(A, ctx, w.get("landmark"))
                if heart and lm and math.dist(w["threshold"][:2], heart[:2]) <= HEART_R:
                    want = bearing(w["threshold"], lm)   # an arrival at the heart itself looks at its landmark
                if ang_diff(want, w["facing_deg"]) > FACING:
                    out.append(f"A2 arrival: way {w['id']} faces {w['facing_deg']:.0f} degrees but its first street runs "
                               f"{want:.0f}: an arrival looks along the way in, toward the heart")
    # A3
    for w in ways:
        run = street_runs(w, paths)
        missing = [i for i in w.get("streets") or [] if i not in paths]
        if missing:
            out.append(f"A3 street: way {w['id']} names streets that are not in paths.jsonl: {missing}")
        if not run and kit_built and not paths:
            continue       # its streets are the kit's own paving: `places reach` proves each way over the walking mesh
        if not run:
            out.append(f"A3 street: way {w['id']} has no street from its threshold to the heart")
            continue
        if w.get("threshold") and line_dist(w["threshold"], run[0]) > JOIN:
            out.append(f"A3 street: way {w['id']}'s first street starts {line_dist(w['threshold'], run[0]) / M:.0f} m from "
                       "its threshold: the street must begin at the threshold")
        for a, b in zip(run, run[1:]):
            d = min(math.dist(p[:2], q[:2]) for p in (a[0], a[-1]) for q in b) if b else math.inf
            d = min(d, min(line_dist(q, a) for q in (b[0], b[-1])))
            if d > JOIN:
                out.append(f"A3 street: way {w['id']}'s streets break: {d / M:.0f} m between one and the next")
        if heart and min(line_dist(heart, r) for r in run) > HEART_R:
            out.append(f"A3 street: way {w['id']}'s streets end {min(line_dist(heart, r) for r in run) / M:.0f} m short of "
                       "the heart")
        if kind in ROAD_KINDS and w.get("kind") in ("road", "travel-power"):
            first = paths.get((w.get("streets") or [None])[0])
            deck = (ctx.get("deck_w") or {}).get(first["id"]) if first and first.get("kind") == "walkway" else None
            if first and float(first.get("width") or 0) < STREET_W and not (deck and deck >= STREET_W):
                out.append(f"A3 street: way {w['id']}'s first street {first.get('name') or first['id']} is "
                           f"{first.get('width')} wide" + (f" on a deck {deck:.0f} wide" if deck else "") +
                           f": a main street, or the deck a raised walk runs on, is at least {STREET_W:.0f}")
        paint_faults([paths[i] for i in w.get("streets") or [] if i in paths])
    # A4
    F = ctx.get("field")
    if sight and F is not None:
        from tools.places import sightfield as SF
        for w in ways:
            lm = marks.get(w.get("landmark") or "")
            pts = (ctx.get("landmark_points") or {}).get(w.get("landmark") or "")
            if not lm or not pts:
                out.append(f"A4 landmark: way {w['id']} names no landmark of approaches.json with pieces in the place")
                continue
            route = list(reversed(w.get("route") or []))   # threshold first
            if len(route) < 2:
                if w.get("kind") in ("road", "water"):
                    out.append(f"A4 landmark: way {w['id']} has no route from 300 m out to its threshold")
                    continue
                route = [w["threshold"], w["threshold"]]   # an arrival by travel: judged from where it lands
            stations = w.get("seen_from") if w.get("seen_from") is not None else STATIONS if len(set(map(tuple, route))) > 1 else (0,)
            name = lm.get("name", lm["id"])

            stood: dict = {}    # what stands in the lines looked along, for `blockers` when the look is a finding

            def look(x, y, floor=None):
                eye = (x, y, max(F.ground(x, y), floor if floor is not None else -math.inf) + SF.EYE)
                share = F.seen_share(eye, pts)
                if share >= SEEN_SHARE:
                    return None
                said = f"; {share:.0%} of it is in sight (a reveal needs {SEEN_SHARE:.0%})"
                stops = stood.setdefault((x, y), {})
                for q in pts:   # what stands in the blocked lines, most lines first: what to clear to open it
                    blk = F.first_block(eye, q)
                    if blk:
                        who = F.at(int((blk[0] - F.x0) // SF.CELL), int((blk[1] - F.y0) // SF.CELL), blk[2])
                        for w in who or ["the land"]:
                            stops[str(w)] = stops.get(str(w), 0) + 1
                if not stops:
                    return said
                top = sorted(stops.items(), key=lambda kv: -kv[1])[:4]
                return said + "; its lines are stopped by " + ", ".join(f"{w} ({n})" for w, n in top)
            far = [(st, SF.along(route, st * M)) for st in stations if st * M <= SF.length(route) + 1]
            if stations and not far:
                out.append(f"A4 landmark: way {w['id']}'s route is shorter than its stations {list(stations)}")
            misses = [(st, xy, look(*xy)) for st, xy in far]
            if far and all(m[2] is not None for m in misses):   # the reveal: seen from at least one station out
                st, (x, y), why = misses[0]
                if blockers is not None:
                    blockers.update({k: w["id"] for xy in [m[1] for m in misses] for k in stood.get(tuple(xy), {})})
                out.append(f"A4 landmark: {name} is not in sight at eye height from any station of way {w['id']} "
                           f"({', '.join(f'{m[0]} m' for m in misses)} out); from {st} m ({round(x)},{round(y)}){why}: open "
                           "one sightline (clear or move what stands in it) or name the station it is seen from")
            run = street_runs(w, paths)
            inside = SF.along(street_from(run[0], w["threshold"]), INSIDE) if run else tuple(w["threshold"][:2])
            why = look(*inside, floor=walk_floor(run[0], inside) if run else None)
            if why is not None and blockers is not None:
                blockers.update({k: w["id"] for k in stood.get(tuple(inside), {})})
            if why is not None:
                out.append(f"A4 landmark: from the first view inside way {w['id']} ({round(inside[0])},{round(inside[1])}) "
                           f"{name} is hidden at eye height{why}: the walker must see where the street leads")
    # A5
    lights = [r["pos"] for r in ctx.get("refs") or [] if r.get("kind") == "light"
              or LIGHTISH.search(f"{r.get('model') or ''} {r.get('edid') or ''}")]
    for w in ways:
        for p in [paths[i] for i in w.get("streets") or [] if i in paths]:
            for s0, L in gaps_without(p["points"], lights, LIGHT_GAP, LIGHT_REACH):
                out.append(f"A5 lights: {p.get('name') or p['id']} on way {w['id']} runs {L / M:.0f} m (from {s0 / M:.0f} m) "
                           f"with no light within {LIGHT_REACH / M:.0f} m: a lamp post or a brazier every {LIGHT_GAP / M:.0f} m at most")
    # A6 (a kit-built place's signs are the owner's own, kept as placed and never added to: place-signs)
    signs = [r["pos"] for r in ctx.get("refs") or [] if "SIGN" in str(r.get("id")) or SIGNISH.search(f"{r.get('model') or ''} {r.get('edid') or ''}")]
    way_streets = [paths[i]["points"] for w in ways for i in w.get("streets") or [] if i in paths]
    seen = set()
    for s in [] if kit_built else ctx.get("services") or []:
        if not SERVICE.search(f"{s.get('kind')} {s.get('role')}") or s.get("space") not in (None, "exterior") and not s.get("door_at"):
            continue
        door = s.get("door_at") or s.get("pos")
        if not door or not way_streets or s.get("who") in seen:
            continue
        seen.add(s.get("who"))
        if min(line_dist(door, r) for r in way_streets) > SIGN_STREET:
            continue
        if not any(math.dist(door[:2], q[:2]) <= SIGN_DOOR for q in signs):
            out.append(f"A6 signs: {s.get('detail') or s.get('kind')} ({s.get('who')}) by a way's street has no sign or "
                       f"banner within {SIGN_DOOR / M:.0f} m of its door at {[round(v) for v in door[:2]]}")
    # A7
    if kind in ROAD_KINDS:
        guards = [p for p in ctx.get("people") or [] if p.get("role") == "guard"]
        posts = [g["work"]["pos"] for g in guards if (g.get("work") or {}).get("pos")]
        posts += patrol_stops(guards, ctx.get("refs") or [])
        posts += [(s.get("at") or {})["pos"] for g in guards for s in g.get("routine") or []   # a post kept part of the day
                  if s.get("kind") == "work" and (s.get("at") or {}).get("pos")]
        for w in ways:
            if w.get("kind") in ("road", "water") and w.get("threshold"):
                if not any(math.dist(w["threshold"][:2], q[:2]) <= GUARD_R for q in posts):
                    out.append(f"A7 guards: way {w['id']}'s threshold has no guard's post or patrol stop within {GUARD_R / M:.0f} m")
    # A8
    cells = ctx.get("music_cells")
    if kind in ROAD_KINDS and cells:
        from tools.places import music_cells as MC
        # a cell the outline leaves out but the place's own building or door holds is the place itself: music
        # there is right wherever it stands, so the start is judged on the outline's cells
        own = set(MC.from_buildings(ctx.get("refs") or [])) - set(MC.from_thresholds(ctx.get("file") or {}))
        drawn = [c for c in cells if tuple(c) not in own]
        for w in ways:
            if w.get("threshold") and len(w.get("route") or []) >= 2:
                at = MC.starts_m(drawn, w["route"], w["threshold"])
                if at is None:
                    out.append(f"A8 music: walking in by way {w['id']}, the place's music never starts")
                elif at > MUSIC_R:
                    out.append(f"A8 music: walking in by way {w['id']}, the place's music starts {at:.0f} m before its "
                               f"threshold (at most {MUSIC_R:.0f} m): draw its music cells to the thresholds "
                               "(python -m tools.places music-cells)")
    out += gate_faults(ways, ctx.get("refs") or [])
    return out


def gate_faults(ways: list[dict], refs: list[dict]) -> list[str]:
    """A9: a gate is a way through a wall. A way named a gate names the natural barrier its wall reaches on each side
    (`wall`: {"left": ..., "right": ...}); a way with no wall has no stockade piece standing by its threshold for one."""
    out = []
    for w in ways:
        wall = w.get("wall") or {}
        if re.search(r"\bgate\b", str(w.get("name") or ""), re.I) and not (wall.get("left") and wall.get("right")):
            out.append(f"A9 gates: way {w['id']} is called a gate but names no wall reaching a natural barrier on both "
                       "sides (its `wall`): build the wall from barrier to barrier, or call it a way and mark it with "
                       "an arch or posts")
        if wall or not w.get("threshold"):
            continue
        for r in refs:
            if r.get("removed") or r.get("base") not in STOCKADE or not r.get("pos"):
                continue
            if math.dist(r["pos"][:2], w["threshold"][:2]) <= GATE_R:
                out.append(f"A9 gates: {r['id']} is a stretch of stockade by way {w['id']}'s threshold, which has no "
                           "wall: remove it, or build the wall from barrier to barrier and name it")
    return out


def level_bundle(place: str) -> None:
    """Bring the place's draft bundle level with its committed files first, as `placemap` does: the check reads the
    bundle and the map built from it, so a stale bundle reported lamps and moves already committed as missing."""
    from tools.places import draft_bundle, placemap
    try:
        if placemap.BUNDLES.is_relative_to(ROOT):
            draft_bundle.build(place, placemap.PLACES, placemap.BUNDLES)
    except Exception as e:  # noqa: BLE001 - the last good draft bundle still checks
        print(f"{place}: draft bundle not rebuilt ({e})", file=sys.stderr)


def sight_blockers(place: str) -> dict[str, str]:
    """{a world thing's id: the way whose landmark it hides}: what stands in the lines of each A4 finding (the reveal
    from the stations out, the first view inside), for the clearance after a world run (refresh.reopen_sightlines)."""
    got: dict = {}
    faults(place, blockers=got)
    return {k: v for k, v in got.items() if k != "the land"}


def context(place: str, sight: bool = True) -> dict:
    """Everything the check reads of a place as its files stand (the place map, the draft bundle, the ground)."""
    from tools.places import placemap
    pid = place.split("@")[0]
    level_bundle(place)
    placemap.ensure(place)
    Mp = json.loads((placemap.MAPS / f"{place}.json").read_text())
    P = json.loads((placemap.PLACES / pid / "place.json").read_text())
    people = [json.loads(l) for l in (placemap.PLACES / pid / "people.jsonl").read_text().splitlines() if l.strip()] \
        if (placemap.PLACES / pid / "people.jsonl").exists() else []
    from tools.places import ways
    rp = ways.road_paint(pid)

    def share(pts):
        import numpy as np
        P_ = []
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a[:2], b[:2]) / 64))
            P_ += [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n] for k in range(n)]
        if not P_:
            return 0.0
        return float((rp.many(np.asarray(P_, float)) >= ways.ROAD_SHARE).mean())
    services = []
    doors = {d.get("id"): d for d in Mp.get("doors") or []}
    for s in Mp.get("services") or []:
        d = doors.get(s.get("door")) or {}
        services.append(dict(s, door_at=d.get("at") or d.get("pos")))
    ctx = {"kind": Mp.get("kind"), "file": load_file(place), "marker": marker_of(place), "arrival": arrival_of(place), "paths": Mp.get("paths") or [],
           "services": services, "people": people, "ways_in": Mp.get("ways_in") or [], "place": P, "road_share": share}
    from tools.places.bundle import Bundle
    db = Bundle(f"draft.{place}")
    bases = db.bases
    refs = []
    for r in db.space("exterior").refs:
        b = bases.get(r["base"]) or {}
        refs.append(dict(r, model=b.get("model"), edid=b.get("edid"), kind=r.get("kind") or b.get("kind")))
    ctx["refs"] = refs
    firsts = {(w.get("streets") or [None])[0]: w for w in (ctx["file"] or {}).get("ways") or []}
    ctx["deck_w"] = {p["id"]: deck_width(street_from(p["points"], firsts[p["id"]]["threshold"]), refs)
                     for p in ctx["paths"] if p["id"] in firsts and p.get("kind") == "walkway" and firsts[p["id"]].get("threshold")}
    from tools.places import music_cells as MC
    ctx["music_cells"] = (json.loads(MC.OUT.read_text())["places"].get(pid) or {}).get("cells") if MC.OUT.exists() else None
    A = ctx["file"]
    if sight and A:
        from tools.places import sightfield as SF, xform
        from tools.places import shape
        import numpy as np
        g = Bundle(f"ground.{pid}")
        T = g.space("exterior").terrain
        from tools.places.look.scene import cleared_ids
        wrefs = g.space("exterior").refs
        clears = [json.loads(l) for l in (placemap.PLACES / pid / "clear.jsonl").read_text().splitlines() if l.strip()] \
            if (placemap.PLACES / pid / "clear.jsonl").exists() else []
        gone = cleared_ids(wrefs, clears)   # the world's plants and rocks the place clears, as the scene draws it
        world = [dict(r, model=(g.bases.get(r["base"]) or {}).get("model")) for r in wrefs
                 if r.get("kind") in ("tree", "rock", "building", "static") and r["id"] not in gone]
        pieces = [r for r in at_start(pid, refs) if r.get("kind") not in ("marker", "actor", "light", "plant")] + world
        for p in pieces:
            p["m"] = xform.matrix(p["pos"], p.get("rot") or [0, 0, 0], p.get("scale", 1))
        pts = [q for w in A.get("ways") or [] for q in (w.get("route") or [])] + [A.get("heart") or Mp["centre"]]
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        box = (min(xs) - 3000, min(ys) - 3000, max(xs) + 3000, max(ys) + 3000)
        near = [p for p in pieces if box[0] <= p["pos"][0] <= box[2] and box[1] <= p["pos"][1] <= box[3]]
        own = landmark_own(A, refs)
        ctx["field"] = SF.Field.build(near, T, box, skip=lambda p: p["id"] in own)   # a landmark never hides itself
        lp = {}
        byid = {r["id"]: r for r in refs}
        for l in A.get("landmarks") or []:
            got = []
            for rid in l.get("refs") or []:
                r = byid.get(rid)
                if not r:
                    continue
                S = shape.posed(dict(r, m=xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1))))
                if S.occ.any():
                    top, low = float(np.nanmax(S.top)), float(S.lo[2])
                    ii, jj = np.nonzero(S.top >= low + 0.4 * (top - low))   # its upper part, trunk to crown: what a walker knows it by
                    wx, wy = S.cell_xy(ii, jj)
                    got += [[float(x), float(y), float(S.top[i, j]) - 8] for x, y, i, j in zip(wx, wy, ii, jj)]
            lp[l["id"]] = got[:: max(1, len(got) // 24)]
        ctx["landmark_points"] = lp
    return ctx


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.split("\n\n")[0])
        return 2
    got = faults(argv[0], sight="--no-sight" not in argv)
    print("\n".join(got) if got else f"{argv[0]}: every way in is designed and holds")
    return 1 if got else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
