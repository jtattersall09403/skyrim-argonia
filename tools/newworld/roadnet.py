"""The road network as a graph, and whether every peopled settlement and fort has a way to it.

    python3 -m tools.newworld.roadnet check      exit 1 naming each place, what it lacks and what was found

A place has a way when a road reaches its pin or passes over its ground (its footprint and NEAR_M), when it holds a
travel stop, or when a row of `newworld/sources/roads/ways.jsonl` marks its way with its reason: `boat` (its own
landing), `path` (a trodden way too small for the road map), `roadless` (its record means it to have none). Two
peopled places within PAIR_M of each other are joined by a road no longer than DETOUR times the straight line, or a row
with `places` [a, b] says why not. Every row is read against the network: one whose fault is gone is refused, so the
file holds only what stands today. Reads the committed tables alone, in about a second."""
from __future__ import annotations

import heapq
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DB = REPO / "newworld/story/data/db"
WAYS = REPO / "newworld/sources/roads/ways.jsonl"
UPM = 70.0
NEAR_M = 20.0        # a road this far past a place's footprint still passes its door
PAIR_M = 300.0       # neighbours: a short walk apart
DETOUR = 3.0         # a road over this many times the straight line is no road between two neighbours
JOIN_U = 25.0        # a link's end lies on a vertex of the road it meets, to the rounding of the tables
KINDS = {"city", "town", "village", "hamlet", "outpost", "station", "ferry", "fort", "keep", "homestead", "farm",
         "estate", "logging-camp", "mine", "quarry", "tribal-camp", "lighthouse", "peak", "imperial-ruin"}
PEOPLED = {"inhabited", "garrisoned"}
MARKS = {"boat", "path", "roadless"}


def jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []


def split(nodes: dict, roads: dict, line: dict) -> tuple[dict, dict]:
    """The roads and their vertices with each road cut where a link's end meets it part way (node `on-<road>@<link>`,
    build_db.links): the first half keeps the road's id, the rest is `<road>~<link>`. In memory alone: the tables, the
    roads' levels and their pieces keep the whole road."""
    roads, line = dict(roads), dict(line)
    for nid, n in sorted(nodes.items()):
        if not nid.startswith("on-"):
            continue
        rid, link = nid[3:].split("@")
        off, r, i = min(((math.hypot(v["world_x"] - n["world_x"], v["world_y"] - n["world_y"]), r, i)
                         for r in roads if r.split("~")[0] == rid for i, v in enumerate(line[r])),
                        default=(math.inf, None, 0))
        if off > JOIN_U or i in (0, len(line[r]) - 1):
            raise ValueError(f"link end {nid}: no vertex of road {rid} part way along it there")
        whole, vs = roads[r], line[r]
        one, two = (sum(math.hypot(b["world_x"] - a["world_x"], b["world_y"] - a["world_y"])
                        for a, b in zip(p, p[1:])) / UPM for p in (vs[:i + 1], vs[i:]))
        new = f"{rid}~{link}"
        roads[r] = dict(whole, to_node_id=nid, length_m=round(one, 1))
        roads[new] = dict(whole, id=new, from_node_id=nid, length_m=round(two, 1))
        line[r], line[new] = vs[:i + 1], vs[i:]
    return roads, line


def load(db: Path = DB) -> tuple[dict, dict, dict]:
    """nodes, roads and each road's vertices in order, cut at the links' ends."""
    nodes = {n["id"]: n for n in jsonl(db / "road_node.jsonl")}
    line = defaultdict(list)
    for v in jsonl(db / "road_vertex.jsonl"):
        line[v["road_id"]].append(v)
    for vs in line.values():
        vs.sort(key=lambda v: v["seq"])
    roads, line = split(nodes, {r["id"]: r for r in jsonl(db / "road.jsonl")}, line)
    return nodes, roads, line


def distances(roads: dict, start: str) -> dict[str, float]:
    adj = defaultdict(list)
    for r in roads.values():
        adj[r["from_node_id"]].append((r["to_node_id"], r["length_m"]))
        adj[r["to_node_id"]].append((r["from_node_id"], r["length_m"]))
    d, h = {start: 0.0}, [(0.0, start)]
    while h:
        x, n = heapq.heappop(h)
        if x > d[n]:
            continue
        for m, ln in adj[n]:
            if x + ln < d.get(m, math.inf):
                d[m] = x + ln
                heapq.heappush(h, (x + ln, m))
    return d


def faults(db: Path = DB, ways: Path = WAYS) -> list[str]:
    nodes, roads, line = load(db)
    places = {p["id"]: p for p in jsonl(db / "place.jsonl")}
    live = {k: p for k, p in places.items() if p["place_kind_id"] in KINDS and p["status"] in PEOPLED}
    stops = {s["place_id"] for s in jsonl(db / "travel_stop.jsonl")}
    at = {n["place_id"]: i for i, n in nodes.items() if n.get("place_id")}
    marked, apart, out = {}, {}, []
    for r in jsonl(ways):
        ids = r["places"] if "places" in r else [r["place"]]
        out += [f"ways.jsonl: no place {i}" for i in ids if i not in places]
        if not r.get("why") or ("place" in r and r.get("way") not in MARKS):
            out.append(f"ways.jsonl: {ids}: a row gives its why, and a place's row its way ({', '.join(sorted(MARKS))})")
        if "places" in r:
            apart[frozenset(ids)] = r
        else:
            marked[r["place"]] = r
    for pid, p in sorted(live.items()):
        near, rid = min(((math.hypot(v["world_x"] - p["world_x"], v["world_y"] - p["world_y"]) / UPM, r)
                         for r, vs in line.items() for v in vs), default=(math.inf, None))
        ok = pid in at or pid in stops or near <= float(p.get("footprint_radius_m") or 0) + NEAR_M
        if not ok and pid not in marked:
            out.append(f"{p['name']} ({pid}, {p['place_kind_id']}, {p['population']} people): no road, no stop and no "
                       f"marked way; the nearest road is {rid}, {near:.0f} m off")
        if ok and pid in marked:
            out.append(f"ways.jsonl: {pid} is marked {marked[pid]['way']} but stands on the network: drop the row")
    on, seen = sorted(set(live) & set(at)), set()
    for i, a in enumerate(on):
        d = None
        for b in on[i + 1:]:
            m = math.hypot(live[a]["world_x"] - live[b]["world_x"], live[a]["world_y"] - live[b]["world_y"]) / UPM
            if m > PAIR_M:
                continue
            d = d or distances(roads, at[a])
            by = d.get(at[b], math.inf)
            if by > DETOUR * m:
                seen.add(frozenset((a, b)))
                if frozenset((a, b)) not in apart:
                    out.append(f"{live[a]['name']} ({a}) and {live[b]['name']} ({b}): {m:.0f} m apart and "
                               + ("no road joins them" if math.isinf(by) else f"{by:.0f} m by road"))
    out += [f"ways.jsonl: {sorted(k)}: a road joins them, or they are no neighbours: drop the row"
            for k in apart if k not in seen]
    return out


def main(argv: list[str]) -> int:
    if argv != ["check"]:
        print(__doc__)
        return 2
    bad = faults()
    for f in bad:
        print("  fault:", f)
    print(f"roadnet check: {len(bad)} faults" + ("; a road is a `link` row of newworld/sources/road_corrections.json, a "
          "way that is no road a row of newworld/sources/roads/ways.jsonl (world-build, changes.md, Roads)" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
