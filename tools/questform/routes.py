"""Routes as a traveller takes them: the journey planner and each leg's landmarks in the order they are met
(docs/design/quest-form.md, "Directions"; story/design/owner-bar.md: directions follow the journey as walked).

    python3 -m tools.questform.routes plan FROM TO          the sensible ways, leg by leg, as plain sentences
    python3 -m tools.questform.routes walk FROM TO [--way road|marsh|water|follow]   one leg's landmarks, in order
    python3 -m tools.questform.routes plan FROM TO --json
    python3 -m tools.questform.routes promise PLACE QUEST "<seen from where>"   an undrafted place named as a landmark
    python3 -m tools.questform.routes order          the places the main quest reaches or passes, from MN06, in order

What a walker meets, from the world's own data:
- the road and its forks, with the signposts the signposts stage plants and the places each arm names;
- bridges and fords where a road crosses water (the road's `crosses_water_m`), and every stream, river, lake or
  stretch of sea a way off the road crosses, from the water-body raster, with its kind, its width and the way it runs;
- the travel stops at a leg's ends (a jetty, a rootworm landing) from the travel network;
- places in sight of the way (SIGHT_M) and the side of the way they stand on; a place not drafted yet may be named
  where it will be a good landmark, and its use is then promised to its draft (`promise`, below);
- a climb or a drop of RISE_M or more along the way, from the heightmap;
- where the ground changes from marsh to open water or back.

The planner searches one graph of the census places: a road between two places is walked at its length, an
off-road stretch under OFFROAD_M at a marsh walker's cost, each travel route of the network at its boarding cost and
its hours. It returns the cheapest mix and, beside it, the way with the most walking, so an author can choose. A
minor place (a ruin, a cave, a wreck, a camp of no people) is planned to its nearest major place within
MAJOR_M, and the last stretch from there is returned on its own: that is what the people there tell.
"""
from __future__ import annotations

import argparse
import heapq
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from tools.questform import directions as D

SIGHT_M = 300.0         # a built place this close to the way is in sight of it
STEP_M = 5.0            # the walk is sampled this often
RISE_M = 15.0           # a climb or drop this big along a leg is told
OFFROAD_M = 900.0       # an off-road stretch between two places is at most this long
MAJOR_M = 1500.0        # a minor place is reached by its nearest major place within this
MAJOR_KINDS = ("city", "town", "village", "hamlet", "outpost", "farm", "homestead", "fort")
COST = {"road": 1.0, "marsh": 2.2, "water": 4.0}     # cost a metre walked, swum
BOARD = {"boat": 500.0, "coach": 400.0, "rootworm": 300.0}   # a boarding costs this many metres walked
HOUR = 200.0            # an hour aboard costs this many metres walked
POINTS16 = ["north", "north-north-east", "north-east", "east-north-east", "east", "east-south-east", "south-east",
            "south-south-east", "south", "south-south-west", "south-west", "west-south-west", "west",
            "west-north-west", "north-west", "north-north-west"]


def compass8(deg: float) -> str:
    return ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"][
        round((deg % 360) / 45) % 8]


@lru_cache(None)
def out_dir() -> Path:
    """The world build's outputs: this tree's out/, else the main tree's (a lane's worktree holds no out/)."""
    own = D.REPO / "out/newworld"
    if (own / "water_classified.png").exists():
        return own
    common = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=D.REPO, capture_output=True,
                            text=True).stdout.strip()
    return (Path(common).resolve().parent if common else D.REPO) / "out/newworld"


@lru_cache(None)
def water():
    """(the body index raster, {index: body row}, world->pixel) or None when the raster is not built here."""
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        return None
    o = out_dir()
    if not (o / "water_classified.png").exists():
        return None
    W = np.array(Image.open(o / "water_classified.png"))
    rows = {r["raster_index"]: r for r in json.loads((o / "water_classified.json").read_text())}
    places = list(D.world()[0].values())
    kx = np.polyfit([p["px"] for p in places], [p["world_x"] for p in places], 1)
    ky = np.polyfit([p["py"] for p in places], [p["world_y"] for p in places], 1)
    return W, rows, (kx, ky)


@lru_cache(None)
def heights():
    try:
        import numpy as np
    except ImportError:
        return None
    """The ground the player walks: the terrain plus the relief layer when it is on (relief_read.path), else the
    base; ROUTES_GROUND=base reads the base alone (to compare directions before and after the relief)."""
    import os

    from tools.newworld.world import relief_read
    o = out_dir() / "terrain"
    if not (o / "heightmap.npy").exists():
        return None
    b = json.loads((o / "build.json").read_text())
    hm = o / "heightmap.npy" if os.environ.get("ROUTES_GROUND") == "base" else relief_read.path(out_dir(), "heightmap")
    return np.load(hm, mmap_mode="r"), b


def body_at(x: float, y: float) -> dict | None:
    w = water()
    if not w:
        return None
    W, rows, (kx, ky) = w
    c, r = int((x - kx[1]) / kx[0]), int((y - ky[1]) / ky[0])
    if not (0 <= r < W.shape[0] and 0 <= c < W.shape[1]):
        return None
    v = int(W[r, c])
    return rows.get(v) if v else None


def height_at(x: float, y: float) -> float | None:
    h = heights()
    if not h:
        return None
    H, b = h
    c = int((x - b["origin_world_x"]) / 128.0)
    r = int((b["origin_world_y"] - y) / 128.0)
    if not (0 <= r < H.shape[0] and 0 <= c < H.shape[1]):
        return None
    return float(H[r, c]) / D.UPM


def side(dx: float, dy: float, hx: float, hy: float) -> str:
    """The side of the way a thing stands on, as a compass side of the way ("on the north side")."""
    cross = hx * dy - hy * dx          # >0: left of the heading
    nx, ny = (-hy, hx) if cross > 0 else (hy, -hx)
    return compass8(math.degrees(math.atan2(nx, ny)))


def approaches(pid: str) -> dict:
    f = D.PLACES / pid / "approaches.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def way_toward(pid: str, x: float, y: float, by: str = "foot") -> dict | None:
    """The drafted place's way in or out (approaches.json) nearest a point, with the landmark it faces: a walker's
    way (road, path) on foot, the travel stop's own way by boat or rootworm."""
    ap = approaches(pid)
    walked = ("road", "path", "track", "lane", "gate", "walk")
    ways = [w for w in ap.get("ways") or [] if w.get("threshold")
            and ((w.get("kind") in walked or w.get("kind") not in ("rootworm", "water", "boat", "coach")) if by == "foot"
                 else w.get("kind") == by)]
    if not ways:
        return None
    w = min(ways, key=lambda w: math.hypot(w["threshold"][0] - x, w["threshold"][1] - y))
    lm = next((m["name"] for m in ap.get("landmarks") or [] if m["id"] == w.get("landmark")), None)
    return {"id": w["id"], "name": w["name"], "landmark": lm}


def polyline(a: str, b: str, way: str) -> list[tuple[float, float]]:
    if way == "road" and (r := D.road(a, b)):
        roads, poly = D.world()[6]
        pts: list = []
        for n, rid in zip(r[1], r[2]):
            line = poly[rid] if roads[rid]["from_node_id"] == n else list(reversed(poly[rid]))
            pts += line
        return pts
    return [D.where(a), D.where(b)]


def walk(a: str, b: str, way: str = "marsh") -> dict:
    """One leg's landmarks in the order a walker meets them: [{at_m, kind, id, says, side}], the owed undrafted
    places in sight, and its length and heading."""
    places = D.world()[0]
    pts = polyline(a, b, way)
    seq, owed = [], []
    along, last_body, last_h, low, high = 0.0, None, None, None, None
    samples = []
    seen_bodies: set = set()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0) / D.UPM
        n = max(1, int(L / STEP_M))
        for i in range(n):
            t = i / n
            samples.append((along + t * L, x0 + t * (x1 - x0), y0 + t * (y1 - y0), (x1 - x0, y1 - y0)))
        along += L
    samples.append((along, *pts[-1], samples[-1][3] if samples else (1, 0)))
    total = along
    for m, x, y, (hx, hy) in samples:
        bd = body_at(x, y)
        bid = bd["id"] if bd else None
        if (bid != last_body and bd and 20 < m < total - 20 and bid not in seen_bodies
                and not (seq and seq[-1]["kind"] in ("crossing", "bridge") and m - seq[-1]["at_m"] < 25
                         and seq[-1].get("water_kind") == bd["water_kind_id"])):
            seen_bodies.add(bid)
            runs = f", running {compass8(bd['flow_deg'])}" if bd.get("flows") and bd.get("flow_deg") is not None \
                else ""
            width = round(bd.get("width_m") or 0)
            bridge = way == "road"
            kind = bd["water_kind_id"].replace("-", " ")
            seq.append({"at_m": round(m), "kind": "bridge" if bridge else "crossing", "id": f"water:{bid}",
                        "water_kind": bd["water_kind_id"],
                        "says": f"{'a bridge over' if bridge else 'across'} {'an' if kind[0] in 'aeiou' else 'a'} "
                                f"{kind} about {width} m wide{runs}"})
        last_body = bid
        h = None if bd and bd["water_kind_id"] not in ("stream", "creek") else height_at(x, y)
        if h is not None:
            if last_h is None:
                low = high = last_h = h
            low, high = min(low, h), max(high, h)
            if high - low >= RISE_M and 20 < m < total - 20:
                up = h >= high
                seq.append({"at_m": round(m), "kind": "rise" if up else "drop", "id": f"ground:{round(m)}",
                            "says": f"the ground {'rises' if up else 'falls'} about {round(high - low)} m"})
                low = high = h
    # places in sight, by where the walker comes level with them
    for pid, p in places.items():
        if pid in (a, b):
            continue
        best = None
        for m, x, y, (hx, hy) in samples[::4]:
            d = math.hypot(p["world_x"] - x, p["world_y"] - y) / D.UPM
            if d <= SIGHT_M and (best is None or d < best[1]):
                best = (m, d, p["world_x"] - x, p["world_y"] - y, hx, hy)
        if best:
            built = D.drafted(pid)
            seq.append({"at_m": round(best[0]), "kind": "place", "id": f"place:{pid}", "drafted": built,
                        "says": f"{p['name']} ({p['place_kind_id']}) about {round(best[1])} m off, on the "
                                f"{side(*best[2:])} side of the way" + ("" if built else
                                                                         "; not drafted yet: if named, promise it")})
            if not built:
                owed.append(f"{p['name']} ({pid}), {round(best[1])} m off the way: not drafted yet")
    if way == "road" and (r := D.road(a, b)):
        nodes = D.world()[1]
        posts = {p["node"]: p for p in D.world()[5]}
        acc = 0.0
        roads = D.world()[6][0]
        for n, rid in zip(r[1][1:], r[2]):
            acc += float(roads[rid]["length_m"])
            if n in posts:
                arms = ", ".join(x["name"] for x in posts[n]["arms"])
                seq.append({"at_m": round(acc), "kind": "signpost", "id": f"sign:{n}",
                            "says": f"a fork with a signpost (arms: {arms})"})
            elif nodes[n].get("kind") == "junction":
                seq.append({"at_m": round(acc), "kind": "fork", "id": f"fork:{n}", "says": "a fork in the road"})
        if way == "road":
            for post in D.world()[5]:           # a patch post stands on a road taken, where the road leaves a place
                if post.get("road") in r[2]:
                    d = min(range(len(samples)), key=lambda i: math.hypot(samples[i][1] - post["x"],
                                                                          samples[i][2] - post["y"]))
                    arms = ", ".join(x["name"] for x in post["arms"])
                    seq.append({"at_m": round(samples[d][0]), "kind": "signpost", "id": f"sign:{post['node']}",
                                "says": f"a signpost (arms: {arms})"})
    seq.sort(key=lambda s: s["at_m"])
    near_start = next(((x, y) for m, x, y, _ in samples if m >= 60), pts[-1])
    if out := way_toward(a, *near_start):
        seq.insert(0, {"at_m": 0, "kind": "leave", "id": f"way:{a}:{out['id']}", "says": f"leave by {out['name']}"})
    end = places[b]
    near_end = next(((x, y) for m, x, y, _ in reversed(samples) if total - m >= 60), pts[0])
    came = way_toward(b, *near_end)
    look = f", coming in by {came['name']}" + (f", where {came['landmark']} is the first thing seen"
                                                if came.get("landmark") else "") if came else ""
    seq.append({"at_m": round(total), "kind": "arrive", "id": f"place:{b}",
                "says": f"{end['name']} ({end['place_kind_id']}{', on the water' if end.get('on_water') else ''}{look})"})
    m, brg = D.straight(a, b)
    return {"from": a, "to": b, "way": way, "length_m": round(total), "heading": compass8(brg), "landmarks": seq,
            "owed": owed}


# ------------------------------------------------------------------------------------------------ the planner

def major(pid: str) -> bool:
    p = D.world()[0][pid]
    return bool(p.get("population")) and any(p.get("place_kind_id", "").startswith(k) for k in MAJOR_KINDS) \
        or p.get("place_kind_id") in ("city", "town")


@lru_cache(None)
def graph():
    places, _, _, _, routes, _, _ = D.world()
    G: dict[str, list] = {}
    hubs = [p for p in places if major(p)]
    for (f, t, mode), r in routes.items():
        G.setdefault(f, []).append((t, BOARD.get(mode, 250) + HOUR * r["hours"], mode))
    for i, a in enumerate(hubs):
        for b in hubs[i + 1:]:
            m, _ = D.straight(a, b)
            if m > OFFROAD_M * 2.5:
                continue
            r = D.road(a, b)
            if r and r[0] <= m * 1.6:
                G.setdefault(a, []).append((b, r[0] * COST["road"], "road"))
                G.setdefault(b, []).append((a, r[0] * COST["road"], "road"))
            elif m <= OFFROAD_M:
                G.setdefault(a, []).append((b, m * COST["marsh"], "marsh"))
                G.setdefault(b, []).append((a, m * COST["marsh"], "marsh"))
    return G


def search(a: str, b: str, walk_weight: float = 1.0) -> list[tuple[str, str]] | None:
    """The cheapest chain from a to b: [(how, place)], walking costs scaled by walk_weight."""
    G = {k: list(v) for k, v in graph().items()}
    for end in (a, b):            # a place of people that is not a hub is joined across country to its near hubs
        if end not in G or not any(end == m for v in G.values() for m, _, _ in v):
            for h in [p for p in D.world()[0] if major(p) and p != end]:
                m, _ = D.straight(end, h)
                if m <= OFFROAD_M:
                    r = D.road(end, h)
                    how, c = ("road", r[0]) if r and r[0] <= m * 1.6 else ("marsh", m * COST["marsh"])
                    G.setdefault(end, []).append((h, c, how))
                    G.setdefault(h, []).append((end, c, how))
    best, q = {a: 0.0}, [(0.0, a, ())]
    while q:
        d, n, path = heapq.heappop(q)
        if n == b:
            return list(path)
        if d > best.get(n, 1e18):
            continue
        for m, c, how in G.get(n, []):
            c = c * walk_weight if how in COST else c
            if d + c < best.get(m, 1e18):
                best[m] = d + c
                heapq.heappush(q, (d + c, m, path + ((how, m),)))
    return None


def nearest_major(pid: str) -> str | None:
    """A place of people is its own hub; a minor place is reached by the major place within MAJOR_M that a teller
    would send a traveller to: near, and the bigger the likelier (distance over the fourth root of its people)."""
    places = D.world()[0]
    if major(pid) or places[pid].get("population"):
        return pid
    near = [(D.straight(p, pid)[0], p) for p in places if major(p) and p != pid]
    near = [(m / max(1, places[p].get("population") or 1) ** 0.25, p) for m, p in near if m <= MAJOR_M]
    return min(near)[1] if near else None


def legs_of(a: str, chain: list) -> list[dict]:
    """A chain as legs: runs of the same way merged; each walked leg with its landmarks."""
    out, cur = [], a
    for how, nxt in chain:
        if how in COST:
            w = walk(cur, nxt, how)
            out.append({"by": "foot", "way": how, "from": cur, "to": nxt, "walk": w})
        else:
            out.append({"by": how, "from": cur, "to": nxt})
        cur = nxt
    return out


def plan(a: str, b: str) -> dict:
    """{ways: [{name, legs}], last: the last stretch from the major place, or None}."""
    hub = nearest_major(b) or b
    ways = []
    for name, weight in (("the usual way", 1.0), ("the way with most walking", 0.25)):
        chain = search(a, hub, weight)
        if chain is None:
            continue
        legs = legs_of(a, chain)
        if all(json.dumps(x["to"]) != "" for x in legs) and legs not in [w["legs"] for w in ways]:
            ways.append({"name": name, "legs": legs})
    last = None
    if hub != b:
        way = "road" if (r := D.road(hub, b)) and r[0] <= D.straight(hub, b)[0] * 1.6 else "marsh"
        if D.world()[0][b].get("on_water"):
            way = "water"
        last = {"by": "foot", "way": way, "from": hub, "to": b, "walk": walk(hub, b, way)}
    return {"from": a, "to": b, "hub": hub, "ways": ways, "last": last}


def leg_sentence(leg: dict) -> str:
    if leg["by"] != "foot":
        return f"take the {leg['by']} from {D.name(leg['from'])} to {D.name(leg['to'])}"
    w = leg["walk"]
    way = {"road": "follow the road", "marsh": "go across country", "water": "go out over the water"}[leg["way"]]
    marks = [x["says"] for x in w["landmarks"][:-1]]
    s = f"{way} {w['heading']} from {D.name(leg['from'])}"
    if marks:
        s += ": " + "; then ".join(marks)
    return s + f", to {w['landmarks'][-1]['says']} ({w['length_m']} m)"


def sentences(p: dict) -> list[str]:
    out = []
    for w in p["ways"]:
        out.append(f"{w['name'].capitalize()}: " + "; then ".join(leg_sentence(x) for x in w["legs"]) + ".")
    if p["last"]:
        out.append(f"From {D.name(p['hub'])}, what its people tell: " + leg_sentence(p["last"]) + ".")
    return out


def order(first: int = 6, last: int = 17, start: str = "helstrom") -> list[tuple[str, str]]:
    """The places a player reaches or passes, in order, following the main quest's places from MN<first> by the
    usual way of each leg: travel stops, places reached on foot, places in sight of the way, the quest's places."""
    import yaml
    places, seen = D.world()[0], {}

    def add(p, why):
        if p in places and p not in seen:
            seen[p] = why
    prev = start
    for n in range(first, last + 1):
        f = D.VIEWS / "main" / f"mn{n:02}.yaml"
        if not f.exists():
            continue
        for s in yaml.safe_load(f.read_text(encoding="utf-8"))["stages"]:
            p = s.get("place")
            if not p or p == prev or p not in places:
                continue
            got, a = plan(prev, p), prev
            for leg in (got["ways"][0]["legs"] if got["ways"] else []):
                if leg["by"] == "foot":
                    for m in leg["walk"]["landmarks"]:
                        if m["id"].startswith("place:"):
                            add(m["id"][6:], f"MN{n:02}: passed on the way from {D.name(a)}")
                    for o in leg["walk"]["owed"]:
                        add(o.split("(")[1].split(")")[0], f"MN{n:02}: passed on the way from {D.name(a)}")
                add(leg["to"], f"MN{n:02}: {'a travel stop' if leg['by'] != 'foot' else 'reached on foot'}")
                a = leg["to"]
            for o in (got["last"] or {}).get("walk", {}).get("owed", []):
                add(o.split("(")[1].split(")")[0], f"MN{n:02}: passed near the end")
            add(p, f"MN{n:02} stage {s['id']}: the quest's place")
            prev = p
    return list(seen.items())


PROMISES = D.REPO / "story/data/landmark_promises"


def promise(place: str, quest: str, seen_from: str) -> Path:
    """A place not drafted yet, named as a landmark by a quest: one row in its file, which place-plan's promise list
    reads when the place is drafted."""
    PROMISES.mkdir(parents=True, exist_ok=True)
    f = PROMISES / f"{place}.jsonl"
    row = {"place": place, "promise": f"promised as a landmark by {quest}, seen from {seen_from}", "quest": quest,
           "seen_from": seen_from}
    have = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
    if json.dumps(row) not in have:
        f.write_text("\n".join(have + [json.dumps(row)]) + "\n", encoding="utf-8")
    return f


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("frm")
    p.add_argument("to")
    p.add_argument("--json", action="store_true")
    w = sub.add_parser("walk")
    w.add_argument("frm")
    w.add_argument("to")
    w.add_argument("--way", default="marsh")
    sub.add_parser("order")
    pr = sub.add_parser("promise")
    pr.add_argument("place")
    pr.add_argument("quest")
    pr.add_argument("seen_from")
    a = ap.parse_args(argv)
    if a.cmd == "promise":
        print(promise(a.place, a.quest, a.seen_from))
        return 0
    if a.cmd == "order":
        for i, (p, why) in enumerate(order(), 1):
            print(f"{i}. {D.name(p)} ({p}), {'drafted' if D.drafted(p) else 'not drafted'}: {why}")
        return 0
    if a.cmd == "walk":
        print(json.dumps(walk(a.frm, a.to, a.way), indent=1))
        return 0
    got = plan(a.frm, a.to)
    if a.json:
        print(json.dumps(got, indent=1))
    else:
        print("\n".join(sentences(got)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
