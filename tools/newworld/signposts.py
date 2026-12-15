"""The signposts stage: a post at every road junction where roads to two or more named places part, with one arm a
road, each arm pointing down its road and named, under the crosshair, for the first settlement it leads to
(docs/design/signposts.md; Skyrim's rule: docs/research/skyrim/road-signposts.md).

    python3 -m tools.newworld.signposts plan              the junctions, their arms and the places named (no ground read)
    python3 -m tools.newworld.signposts run [--out DIR]   the posts and arms seated on the ground -> DIR/refs/signs/
    python3 -m tools.newworld.signposts check [--out DIR] every rule of the design held to what was written

The post is Black Marsh & Valenwood's own roadside signpost; an arm is Journey to Baan Malur's plain road-sign board
under a plain wood texture, made by the world file's writer as a named activator ("To Helstrom") from the arm rows of
`refs/signs/bases.json` (NewWorld.cs, Refs). Deterministic: the same road network and ground write the same bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DB = REPO / "newworld/story/data/db"
PATCHES = REPO / "newworld/sources/signpost_patches.jsonl"   # posts the junction rule does not give, one row each
PLACES = REPO / "newworld/places"
OUT = REPO / "out/newworld/plugin"
UPM = 70.0
CELL = 4096.0

# The pieces (docs/design/signposts.md, The pieces)
POST = "23298A:Black Marsh.esm"                      # 01housedressignpost: architecture\phitt\aldredanyia\signpost.nif
POST_FOOT = 202.7                                    # units from the post model's origin down to its foot (the mesh)
POST_POLE_X = -48.3                                  # the pole's axis on the post model's x (the mesh; the crossbar runs +x)
POST_SINK = 12.0                                     # units of the foot set into the ground
ARM_FROM = "15B32D:Journey to Baan Malur.esp"        # SOMRRoadSignBaanMalur, whose board mesh the arm is
ARM_MODEL = "morrowind\\pancake\\signs\\roadsigncity01.nif"
ARM_SHAPE = "RoadSignCity01:0"
# A texture set's paths are under Data\Textures, written without "textures\" as Skyrim.esm's are
# (VaerminaRobes: "Clothes\Monk\VaerminaVariantRobes.dds"); with it the game looks in Textures\textures\, finds
# nothing and draws the board flat purple. The board's own nif names textures\hana\signs\citysign01.dds, which no
# mod we hold carries, so the swap is what the board shows.
ARM_TEXTURE = ("sheogorad\\dagon fel\\woodpost02.dds",          # the post's own wood (BM&V)
               "morrowind\\pancake\\signs\\citysign01_n.dds")    # the board's own normal map
ARM_BOUNDS = [[-85, -3, -11], [-5, 3, 11]]
POST_MODEL = "architecture\\phitt\\aldredanyia\\signpost.nif"
POST_BOUNDS = [[-85, -7, -202], [85, 6, 212]]
NAME_MAX = 36                                        # Skyrim.esm's longest player-facing activator name (36: "Commentaries on the Mysterium Xarxes"; doors 24, containers 28)
ARM_TOP = 175.0                                      # the top arm 2.5 m above the ground: inside activation reach
ARM_LOW = 133.0                                      # the lowest arm no lower than 1.9 m (a walker passes under it)
ARM_STEP = 25.0                                      # between neighbouring arms (Skyrim median 25), closer when many
REACH = 180.0                                        # the engine's activation reach (fActivatePickLength), from the eye
EYE = 120.0                                          # the eye's height above the ground, as the check takes it
STAND_M = 2.0                                        # the check's stand: on the road side, 2 m from the pole
ARM_MAX = 7                                          # arms on one post (Skyrim: 3 to 7 on most, 8 at most)
ARM_LOOK_M = 50.0                                    # an arm points along its road's first 50 m
EDGE_CLEAR_M = 0.8                                   # the post's pole beyond the road's surface edge (Skyrim within 1 m)
OUT_M = 10.0                                         # a patch post stands this far beyond the place's built area
# The settlements an arm names (Skyrim names cities, towns and villages, never a farm, mine, fort or ruin)
NAMED_KINDS = {"city", "town", "village", "hamlet", "outpost", "ferry"}
NAMED_STATUS = {"inhabited", "garrisoned"}


def jsonl(name: str, db: Path = DB) -> list[dict]:
    p = db / f"{name}.jsonl"
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def named(place: dict) -> bool:
    return place.get("place_kind_id") in NAMED_KINDS and place.get("status") in NAMED_STATUS


# ---------------------------------------------------------------- the network: junctions, branches, arms (no ground)

def network(db: Path = DB):
    """nodes {id: row}, adjacency {node: [(road id, other node, length m)]}, each road's polyline from its from-node."""
    nodes = {n["id"]: n for n in jsonl("road_node", db)}
    roads = {r["id"]: r for r in jsonl("road", db)}
    adj: dict[str, list] = defaultdict(list)
    for r in roads.values():
        adj[r["from_node_id"]].append((r["id"], r["to_node_id"], float(r["length_m"])))
        adj[r["to_node_id"]].append((r["id"], r["from_node_id"], float(r["length_m"])))
    line: dict[str, list] = defaultdict(list)
    for v in jsonl("road_vertex", db):
        line[v["road_id"]].append(v)
    poly = {rid: [(v["world_x"], v["world_y"]) for v in sorted(vs, key=lambda v: v["seq"])] for rid, vs in line.items()}
    return nodes, roads, adj, poly


def first_place(start: str, start_m: float, banned: str, nodes, adj, places) -> tuple[str, float] | None:
    """The nearest named settlement by road from `start` (reached at start_m), never passing back through `banned`."""
    best = {start: start_m}
    q = [(start_m, start)]
    while q:
        d, n = heapq.heappop(q)
        if d > best.get(n, 1e18):
            continue
        pid = nodes[n].get("place_id")
        if nodes[n].get("kind") == "place" and pid in places and named(places[pid]):
            return pid, d
        for _, m, L in sorted(adj[n]):
            if m == banned:
                continue
            nd = d + L
            if nd < best.get(m, 1e18):
                best[m] = nd
                heapq.heappush(q, (nd, m))
    return None


def heading(rid: str, at: str, roads, poly, look_m: float = ARM_LOOK_M) -> float:
    """The road's direction leaving node `at` over its first look_m metres (math angle, radians, x east y north)."""
    pts = poly[rid] if roads[rid]["from_node_id"] == at else list(reversed(poly[rid]))
    x0, y0 = pts[0]
    for x, y in pts[1:]:
        if math.hypot(x - x0, y - y0) >= look_m * UPM:
            return math.atan2(y - y0, x - x0)
    x, y = pts[-1]
    return math.atan2(y - y0, x - x0)


def route(at: str, rid: str, to: str, nodes, roads, adj, poly, places) -> list:
    """The polyline from node `at` along road `rid` and on, junction by junction, by the branch that reaches place
    `to` soonest, to `to`: a fork inside `at`'s built area is passed, so the post stands where the way to `to`
    leaves the built area, past the fork."""
    pts, n, r, seen = [], at, rid, {at}
    while True:
        seg = poly[r] if roads[r]["from_node_id"] == n else list(reversed(poly[r]))
        pts += seg if not pts else seg[1:]
        n = roads[r]["to_node_id"] if roads[r]["from_node_id"] == n else roads[r]["from_node_id"]
        if nodes[n].get("place_id") == to or n in seen:
            return pts
        seen.add(n)
        best = None
        for r2, m, L in sorted(adj[n]):
            if r2 == r:
                continue
            got = first_place(m, L, n, nodes, adj, places)
            if got and got[0] == to and (best is None or got[1] < best[0]):
                best = (got[1], r2)
        if best is None:
            return pts
        r = best[1]


def patched(row: dict, nodes, roads, adj, poly, places, fp) -> dict:
    """A patch row's post: where the road from place `at` to place `to` leaves `at`'s built area (OUT_M beyond the
    widest footprint round its node), one arm down the road to `to` and one back to `at`, as a walker leaving the
    place reads it and one arriving does."""
    at = next(k for k, n in nodes.items() if n.get("kind") == "place" and n.get("place_id") == row["at"])
    rid, other, length = next((r, m, L) for r, m, L in sorted(adj[at])
                              if (first_place(m, L, at, nodes, adj, places) or ("",))[0] == row["to"])
    pts = route(at, rid, row["to"], nodes, roads, adj, poly, places)
    x0, y0 = nodes[at]["world_x"], nodes[at]["world_y"]
    r = max([rr for a, b, rr in fp if math.hypot(a - x0, b - y0) < rr] + [0.0]) + OUT_M * UPM
    walked, (px, py) = 0.0, pts[0]
    for x, y in pts[1:]:
        seg = math.hypot(x - px, y - py)
        if math.hypot(x - x0, y - y0) >= r:
            # the point of this segment at distance r from the node (bisection; the segment crosses the circle)
            lo, hi = 0.0, 1.0
            for _ in range(40):
                mid = (lo + hi) / 2
                if math.hypot(px + (x - px) * mid - x0, py + (y - py) * mid - y0) < r:
                    lo = mid
                else:
                    hi = mid
            fx, fy = px + (x - px) * hi, py + (y - py) * hi
            walked += seg * hi
            ahead = math.atan2(y - py, x - px)
            on = [(fx, fy)] + [q for q in pts[pts.index((x, y)):]]
            break
        walked, px, py = walked + seg, x, y
    else:
        raise ValueError(f"signpost patch {row['id']}: the road never leaves {row['at']}'s built area")
    to_m = round(first_place(other, length, at, nodes, adj, places)[1] - walked / UPM, 1)
    arms = [{"place": row["to"], "name": places[row["to"]]["name"], "road": rid, "road_m": to_m, "heading": round(ahead, 5),
             "lead": True},
            {"place": row["at"], "name": places[row["at"]]["name"], "road": rid, "road_m": round(walked / UPM, 1),
             "heading": round((ahead + math.pi) % (2 * math.pi), 5)}]
    arms.sort(key=lambda a: (-a["road_m"], a["place"]))
    return {"node": row["id"].replace(".", "").replace("-", ""), "x": fx, "y": fy, "px": None, "py": None,
            "arms": arms, "all_headings": [a["heading"] for a in arms], "patch": row["id"], "road": rid, "on": on}


def slide(p: dict, within, step_m: float = 5.0, max_m: float | None = None) -> dict | None:
    """A patch post moved on down its way (`on`) in step_m steps until `within` no longer refuses its spot (a
    place's pad reaching past its footprint), its arms' distances kept true; None past max_m."""
    line, moved = p["on"], 0.0
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        L = math.hypot(bx - ax, by - ay)
        t = 0.0
        while t < L:
            t = min(t + step_m * UPM, L)
            moved += min(step_m * UPM, L)
            x, y = ax + (bx - ax) * t / L, ay + (by - ay) * t / L
            if moved > (max_m or SLIDE_MAX_M) * UPM:
                return None
            if not within(x, y):
                d = moved / UPM
                arms = [dict(a, road_m=round(a["road_m"] + (-d if a.get("lead") else d), 1)) for a in p["arms"]]
                return dict(p, x=x, y=y, arms=arms)
    return None


def patch_rows(path: Path = PATCHES) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()] if path.exists() else []


def plan(db: Path = DB, patches: Path | None = None) -> list[dict]:
    """Every post the network asks for: [{node, x, y, arms: [{place, name, road, road_m, heading}]}], in node order.
    A junction gets a post when its branches lead to two or more different named settlements; one arm a settlement,
    by the branch that reaches it soonest; the nearest settlements first when a post would carry more than ARM_MAX.
    Then each row of the patches file (the game's own db only, unless `patches` names one): a post where a road
    leaves a place, for a way the junction rule leaves unsigned (`patched`)."""
    nodes, roads, adj, poly = network(db)
    places = {p["id"]: p for p in jsonl("place", db)}
    rows = patch_rows(patches if patches is not None else (PATCHES if db == DB else Path("/nonexistent")))
    out = []
    for nid in sorted(nodes, key=lambda s: (len(s), s)):
        n = nodes[nid]
        if n.get("kind") != "junction" or len(adj[nid]) < 3:
            continue
        by_place: dict[str, dict] = {}
        for rid, m, L in sorted(adj[nid]):
            got = first_place(m, L, nid, nodes, adj, places)
            if not got:
                continue
            pid, d = got
            if pid not in by_place or d < by_place[pid]["road_m"]:
                by_place[pid] = {"place": pid, "name": places[pid]["name"], "road": rid, "road_m": round(d, 1),
                                 "heading": round(heading(rid, nid, roads, poly), 5)}
        if len(by_place) < 2:
            continue
        arms = sorted(by_place.values(), key=lambda a: (a["road_m"], a["place"]))[:ARM_MAX]
        arms.sort(key=lambda a: (-a["road_m"], a["place"]))   # the farther place higher (Skyrim leans that way)
        out.append({"node": nid, "x": n["world_x"], "y": n["world_y"], "px": n["px"], "py": n["py"], "arms": arms})
    if rows:
        fp = footprints(db)
        out += [patched(r, nodes, roads, adj, poly, places, fp) for r in rows]
    return out


SLIDE_MAX_M = 100.0   # a patch post walks at most this far on to leave a place's pad


def arm_edid(place_id: str) -> str:
    return "ArgRoadSign" + "".join(w[:1].upper() + w[1:] for w in place_id.replace("@", "-").split("-") if w)


def arm_rz(heading_rad: float) -> float:
    """The clockwise yaw that turns the board's tip (its model's -x) to point along `heading_rad` (math angle)."""
    return (math.pi - heading_rad) % (2 * math.pi)


# ---------------------------------------------------------------- the ground: where each post stands

def footprints(db: Path = DB) -> list[tuple[float, float, float]]:
    """(x, y, radius units) of every place's built area: its record's footprint, and a drafted place's fitted ground."""
    out = [(p["world_x"], p["world_y"], float(p.get("footprint_radius_m") or 0) * UPM) for p in jsonl("place", db)]
    from tools.places import variant
    for pid in variant.game_places(PLACES):   # the game's places, never a studio variant
        pj = PLACES / pid / "place.json"
        try:
            fit = json.loads(pj.read_text(encoding="utf-8")).get("fit") or {}
        except (OSError, ValueError):
            continue
        if fit.get("anchor") and fit.get("radius_m"):
            out.append((float(fit["anchor"][0]), float(fit["anchor"][1]), float(fit["radius_m"]) * UPM))
    return out


def inside(fp, x: float, y: float) -> bool:
    return any(math.hypot(x - a, y - b) < r for a, b, r in fp)


def stand(post: dict, clear, ok) -> tuple[float, float, float] | None:
    """Where the pole stands and the post's yaw: in the widest gap between the junction's roads, on the gap's middle
    line, at the first spot EDGE_CLEAR_M or more beyond every road's surface edge that `ok` accepts (dry, not steep,
    off any place's pad and built area). `clear(x, y)` -> metres from the nearest road surface edge. Returns (pole x,
    pole y, post rz) with the crossbar turned away from the junction, or None when no spot within 25 m serves."""
    hs = sorted(a["heading"] for a in post["arms"])
    allh = sorted(set(hs + [h for h in post.get("all_headings", [])]))
    gaps = [((allh[(i + 1) % len(allh)] - h) % (2 * math.pi) or 2 * math.pi, h) for i, h in enumerate(allh)]
    gaps.sort(key=lambda g: (-round(g[0], 6), g[1]))
    for width, h in gaps[:2]:
        b = h + width / 2
        for k in range(0, 250):
            d = (1.0 + 0.1 * k) * UPM
            x, y = post["x"] + math.cos(b) * d, post["y"] + math.sin(b) * d
            if clear(x, y) >= EDGE_CLEAR_M and ok(x, y):
                return x, y, (-b) % (2 * math.pi)   # the model's +x (the crossbar) along b, away from the roads
    return None


def lay(posts: list[dict], ground, clear, ok, within=lambda x, y: None) -> tuple[list[dict], list[dict]]:
    """The references: a post and its arms each, as shard rows (base, x, y, z, rx, ry, rz, scale, cls, node, place).
    A junction `within(x, y)` names (inside a place's pad or built area, or on water) gets no post: a place's own
    streets carry its signs. A junction with no spot that serves is refused as a fault."""
    refs, refused = [], []
    for p in posts:
        w = within(p["x"], p["y"])
        if w and p.get("on"):
            q = slide(p, within)
            p, w = (q, None) if q else (p, w)
        if w:
            refused.append({"node": p["node"], "why": w, "fault": False})
            continue
        s = stand(p, clear, ok)
        if s is None:
            refused.append({"node": p["node"], "why": "no dry spot clear of the roads within 25 m", "fault": True})
            continue
        px, py, rz = s
        g = float(ground(px, py))
        foot = g - POST_SINK
        # the model's origin sits POST_POLE_X along the crossbar from the pole: origin = pole - R(rz) (POST_POLE_X, 0)
        ox, oy = px - POST_POLE_X * math.cos(-rz), py - POST_POLE_X * math.sin(-rz)
        refs.append({"base": f"sign:{post_edid(p['node'])}", "x": round(ox, 1), "y": round(oy, 1), "z": round(foot + POST_FOOT, 1),
                     "rx": 0.0, "ry": 0.0, "rz": round(rz, 5), "scale": 1.0, "cls": "road_signpost", "node": p["node"],
                     "pole": [round(px, 1), round(py, 1)], "ground": round(g, 1)})
        step = min(ARM_STEP, (ARM_TOP - ARM_LOW) / max(len(p["arms"]) - 1, 1))
        for i, a in enumerate(p["arms"]):
            refs.append({"base": f"sign:{arm_edid(a['place'])}", "x": round(px, 1), "y": round(py, 1),
                         "z": round(g + ARM_TOP - step * i, 1), "rx": 0.0, "ry": 0.0,
                         "rz": round(arm_rz(a["heading"]), 5), "scale": 1.0, "cls": "road_signarm",
                         "node": p["node"], "place": a["place"], "road": a["road"]})
    return refs, refused


COMPASS = ("east", "north-east", "north", "north-west", "west", "south-west", "south", "south-east")


def compass(heading_rad: float) -> str:
    return COMPASS[round(heading_rad / (math.pi / 4)) % 8]


def post_edid(node: str) -> str:
    return f"ArgSignpost{node}"


def post_name(arms: list[dict]) -> str:
    """What the crosshair shows on the post: each way in the arms' order with its compass direction, as many as fit
    NAME_MAX, the nearest kept when they do not all fit (a patch post's way on, its `lead` arm, before all)."""
    keep = sorted(arms, key=lambda a: (not a.get("lead"), a["road_m"], a["place"]))
    while keep:
        text = ", ".join(f"{a['name']} {compass(a['heading'])}" for a in arms if a in keep)
        if len(text) <= NAME_MAX:
            return text
        keep = keep[:-1]
    return "Signpost"


def bases(posts: list[dict]) -> list[dict]:
    """The records the writer makes: each post a named activator listing its ways; one named activator a settlement
    for the arms, the board under the plain wood."""
    seen = {}
    for p in posts:
        for a in p["arms"]:
            seen[a["place"]] = a["name"]
    return [{"ref": f"sign:{post_edid(p['node'])}", "named": {"edid": post_edid(p["node"]), "name": post_name(p["arms"]),
             "model": POST_MODEL, "bounds": POST_BOUNDS}} for p in posts] + [{"ref": f"sign:{arm_edid(pid)}", "named": {"edid": arm_edid(pid), "name": f"To {name}", "model": ARM_MODEL,
             "bounds": ARM_BOUNDS, "shape": ARM_SHAPE, "diffuse": ARM_TEXTURE[0], "normal": ARM_TEXTURE[1]}}
            for pid, name in sorted(seen.items())]


def with_all_headings(posts: list[dict], db: Path = DB) -> list[dict]:
    """Each post given the headings of every road at its junction (an arm-less road still bounds the post's gap)."""
    nodes, roads, adj, poly = network(db)
    for p in posts:
        if "patch" in p:
            continue
        p["all_headings"] = [round(heading(rid, p["node"], roads, poly), 5) for rid, _, _ in sorted(adj[p["node"]])]
    return posts


# ---------------------------------------------------------------- run and check

def ground_tools():
    """The ground, the road clearance and the stand test from the placement's own readers (place.py)."""
    import numpy as np
    from tools.newworld.place.place import World, Roads
    W, R = World(), Roads()
    fp = footprints()

    def clear(x, y):
        return float(R.clear(np.array([x]), np.array([y]))[0])

    def ok(x, y):
        g = float(W.ground(x, y))
        return g > 0.05 * UPM and not int(W.at("flags", x, y)) & 2 and float(W.at("slope", x, y)) <= 35 \
            and not inside(fp, x, y)

    def within(x, y):
        if float(W.ground(x, y)) <= 0.05 * UPM:
            return "on water"
        if int(W.at("flags", x, y)) & 2 or inside(fp, x, y):
            return "inside a place's pad or built area"
        return None
    return W, R, clear, ok, within


def run(out: Path = OUT) -> dict:
    posts = with_all_headings(plan())
    W, R, clear, ok, within = ground_tools()
    refs, refused = lay(posts, W.ground, clear, ok, within)
    d = out / "refs/signs"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("cy*.jsonl"):
        old.unlink()
    rows: dict[int, list[str]] = defaultdict(list)
    for r in refs:
        cx, cy = math.floor(r["x"] / CELL), math.floor(r["y"] / CELL)
        rows[cy].append(json.dumps(dict(r, cell=[cx, cy]), separators=(",", ":")))
    h = hashlib.sha256()
    for cy in sorted(rows):
        txt = "\n".join(rows[cy]) + "\n"
        h.update(txt.encode())
        (d / f"cy{cy:+04d}.jsonl").write_text(txt, encoding="utf-8")
    (d / "bases.json").write_text(json.dumps({"schema": 1, "bases": bases(posts)}, indent=1), encoding="utf-8")
    man = {"build_id": W.build_id, "posts": sum(r["cls"] == "road_signpost" for r in refs),
           "arms": sum(r["cls"] == "road_signarm" for r in refs), "refused": refused, "shard_sha256": h.hexdigest()[:16]}
    (d / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(f"signposts: {man['posts']} posts, {man['arms']} arms, {len(refused)} junctions refused")
    return man


def faults(posts: list[dict], refs: list[dict], names: dict, clear, ok, built: dict, excused=frozenset()) -> list[str]:
    """Every rule of the design against what was written: a post at every junction the plan asks for, every arm
    within 20 degrees of its road's first 50 m, no post on a road, in water, on a place's pad or inside a place's built
    area, every arm's name its place's, every arm record named."""
    out = []
    by_node = defaultdict(list)
    for r in refs:
        by_node[r["node"]].append(r)
    for p in posts:
        if p["node"] in excused:
            continue
        got = by_node.get(p["node"], [])
        post = [r for r in got if r["cls"] == "road_signpost"]
        if len(post) != 1:
            out.append(f"junction {p['node']}: {len(post)} posts (want 1)")
            continue
        q = post[0]
        if clear(*q["pole"]) < EDGE_CLEAR_M - 0.05:
            out.append(f"junction {p['node']}: the post stands {clear(*q['pole']):.2f} m from the road's edge (want {EDGE_CLEAR_M})")
        if not ok(*q["pole"]):
            out.append(f"junction {p['node']}: the post stands in water, on a steep bank, on a place's pad or in its built area")
        if built.get(q["base"]) != post_name(p["arms"]):
            out.append(f"junction {p['node']}: the post reads {built.get(q['base'])!r}, want {post_name(p['arms'])!r}")
        arms = {r["place"]: r for r in got if r["cls"] == "road_signarm"}
        far = reach_short(q, list(arms.values()), clear)
        if far:
            out.append(f"junction {p['node']}: from the road side {STAND_M} m off, an arm lies {far:.0f} units from the eye "
                       f"(reach {REACH:.0f})")
        for a in p["arms"]:
            r = arms.get(a["place"])
            if not r:
                out.append(f"junction {p['node']}: no arm to {a['place']}")
                continue
            tip = (math.pi - r["rz"]) % (2 * math.pi)
            off = abs((tip - a["heading"] + math.pi) % (2 * math.pi) - math.pi)
            if math.degrees(off) > 20:
                out.append(f"junction {p['node']}: the arm to {a['place']} points {math.degrees(off):.0f} degrees off its road")
            want = f"To {names.get(a['place'])}"
            if built.get(r["base"]) != want:
                out.append(f"junction {p['node']}: the arm to {a['place']} reads {built.get(r['base'])!r}, its place is {want!r}")
    if any(p["node"] not in excused for p in posts) and not refs:
        out.append("no signposts written")
    return out


def reach_short(post: dict, arms: list[dict], clear) -> float:
    """From the stand (of the points STAND_M from the pole, the one nearest a road's edge) at eye height EYE, the
    farthest distance to the nearest point of any arm's board (the crosshair may rest on any part of it); 0 when every
    arm is within REACH."""
    px, py = post["pole"]
    best = None
    for k in range(72):
        a = k * math.pi / 36
        x, y = px + math.cos(a) * STAND_M * UPM, py + math.sin(a) * STAND_M * UPM
        c = abs(clear(x, y))
        if best is None or c < best[0]:
            best = (c, x, y)
    _, sx, sy = best
    eye = post["ground"] + EYE
    worst = 0.0
    for r in arms:
        tip = (math.pi - r["rz"]) % (2 * math.pi)
        d = min(math.dist((sx, sy, eye), (r["x"] + math.cos(tip) * t, r["y"] + math.sin(tip) * t, r["z"]))
                for t in range(5, 86, 5))
        worst = max(worst, d)
    return worst if worst > REACH else 0.0


def texture_faults(bases_rows: list[dict], where) -> list[str]:
    """Every texture an arm's texture set names, as the game reads it (Data\\Textures\\<path>), found in the load
    order by `where(path)` (the stack's resolver); a path written with its own "textures\\" is a fault."""
    out = []
    for b in bases_rows:
        n = b["named"]
        for slot in ("diffuse", "normal"):
            p = n.get(slot)
            if not p:
                continue
            if p.lower().replace("/", "\\").startswith("textures\\"):
                out.append(f"{n['edid']}: its {slot} {p!r} starts with textures\\ (the game would look in Textures\\textures\\)")
            elif not where("textures\\" + p.lower().replace("/", "\\")):
                out.append(f"{n['edid']}: its {slot} textures\\{p} is in no loose file or archive of the load order")
    return out


def check(out: Path = OUT) -> int:
    d = out / "refs/signs"
    refs = [json.loads(ln) for f in sorted(d.glob("cy*.jsonl")) for ln in f.read_text().splitlines() if ln.strip()]
    built = {b["ref"]: b["named"]["name"] for b in json.loads((d / "bases.json").read_text())["bases"]}
    posts = with_all_headings(plan())
    names = {p["id"]: p["name"] for p in jsonl("place")}
    _, _, clear, ok, within = ground_tools()
    excused = {p["node"]: w for p in posts if (w := within(p["x"], p["y"]))}
    f = faults(posts, refs, names, clear, ok, built, frozenset(excused))
    from tools.places.assets import resolve
    f += texture_faults(json.loads((d / "bases.json").read_text())["bases"], resolve.default().where)
    print(f"signposts check: {len(posts)} junctions, {sum(len(p['arms']) for p in posts)} arms, {len(excused)} inside a "
          f"place or on water (no post), {len(f)} faults")
    for x in f[:40]:
        print("  " + x)
    return 1 if f else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("verb", choices=("plan", "run", "check"))
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    if a.verb == "plan":
        posts = plan()
        dist = sorted(x["road_m"] for p in posts for x in p["arms"])
        print(json.dumps({"posts": len(posts), "arms": len(dist),
                          "arms_per_post": dict(sorted(__import__("collections").Counter(len(p["arms"]) for p in posts).items())),
                          "places_named": len({x["place"] for p in posts for x in p["arms"]}),
                          "road_km_p50": round(dist[len(dist) // 2] / 1000, 2) if dist else None,
                          "road_km_max": round(dist[-1] / 1000, 2) if dist else None}, indent=1))
        return 0
    if a.verb == "run":
        run(a.out)
        return 0
    return check(a.out)


if __name__ == "__main__":
    sys.exit(main())
