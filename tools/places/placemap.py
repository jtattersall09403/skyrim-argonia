"""A place's map, `out/places/maps/<place_id>.json`: what the studio's Map, its minimap, the Services tab and the
Ways in list draw (docs/design/place-studio.md, Place maps). Built from the place's draft bundle (its committed files
resolved) and the new world's database, keyed so it is rebuilt only when something it shows changes ("the key", below).

What it holds, every position in game units:

- `models`: each structure model's plan FOOTPRINT in its own frame, traced from its real triangles (tools/places/shape:
  the model-frame columns of its mesh, 8 units square), as outline rings. The page turns, scales and moves each to the
  pose its ref has in the session, so a moved or added house is drawn where it now stands at once.
- `structures`: per structure ref, what it is: its rooms (each with the doors to walk through from outside), who
  lives and works there, the services in it.
- `doors`, `notable` (the Hist, sap pools, crafting stations, map markers, shrines), `quests` (each quest spot).
- `people`: each person's name, role, home, bed and work spot.
- `services`: traders, inn rooms, trainers, boats, rootworms and coaches (with their routes, fares and hours), the
  crafting stations and the place's law.
- `roads`: the world's roads near the place; `ways_in`: where each road and water route comes into the place, with
  the place's own street it meets (or plainly none).

  python -m tools.places placemap <place_id>... [--all] [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import threading
import time
from pathlib import Path

try:
    import numpy as np
except ImportError:   # the Atlas's check reads only the keys (tools/newworld/atlas_state.py, system python)
    np = None

ROOT = Path(__file__).resolve().parents[2]
VERSION = "placemap v1"
FP_VERSION = 2                 # the footprint tracing: a change rebuilds every model's outline
FOOT_CLEAR = 200.0             # a model's column beginning this far above its base is overhead (a walker passes under)
NEAR_ROAD = 6000.0             # world roads drawn this far beyond the place's built extent
REACH = 900.0                  # a road this near a structure has come into the place
WAY_GAP = 1600.0               # two ways in nearer than this are one
STREET_MEET = 700.0            # a street end this near a way in is the street it leads into
STRUCT_KINDS = {"building", "static", "furniture", "activator", "container", "door", "rock"}
MIN_AREA = {"building": 0.0, "static": 4000.0, "furniture": 9000.0, "activator": 9000.0, "container": 1e12,
            "door": 1e12, "rock": 40000.0}
SERVICE_WORD = {"trader-general": "General goods", "trader-apothecary": "Apothecary", "trader-blacksmith": "Smith",
                "trader-innkeeper": "Food and drink", "trader-spells": "Spells", "trader-fletcher": "Fletcher",
                "trader-tailor": "Clothier", "trader-jeweller": "Jeweller", "trader-fence": "Fence",
                "inn-room": "Room for the night", "trainer": "Trainer", "boat-stop": "Boat",
                "coach-stop": "Coach", "rootworm-stop": "Rootworm", "healer": "Healer", "shrine": "Shrine"}
STATION_WORD = {"alchemy-lab": "Alchemy lab", "anvil": "Anvil", "arcane-enchanter": "Enchanter",
                "armour-workbench": "Workbench", "cooking-pot": "Cooking pot", "forge": "Forge",
                "grindstone": "Grindstone", "shrine": "Shrine", "smelter": "Smelter", "tanning-rack": "Tanning rack"}


def tree_root(sub: str) -> Path:
    """This tree's out/places/<sub>, else the nearest enclosing tree's (a lane's worktree has no bundles)."""
    for r in (ROOT, *ROOT.parents):
        if (r / "out" / "places" / "bundles").is_dir():
            return r / "out" / "places" / sub
    return ROOT / "out" / "places" / sub


BUNDLES = Path(os.environ["PLACES_BUNDLES"]) if os.environ.get("PLACES_BUNDLES") else tree_root("bundles")
MAPS = Path(os.environ["PLACES_MAPS"]) if os.environ.get("PLACES_MAPS") else tree_root("maps")
DB = Path(os.environ.get("NEWWORLD_DB") or ROOT / "newworld" / "story" / "data" / "db")
PLACES = Path(os.environ.get("PLACES_DIR") or ROOT / "newworld" / "places")
# the code that draws a map, as this process loaded it: a studio left running draws by the code it began with, and its
# maps must not pass for the edited code's
_CODE = {f: (ROOT / f).read_bytes() for f in ("tools/places/placemap.py", "tools/places/bundle.py")}


def jsonl(p: Path) -> list[dict]:
    if not p.is_file():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def r1(v: float) -> float:
    return round(float(v), 1)


# ---------- footprints ----------------------------------------------------------------------------------------------

def trace(occ: np.ndarray, x0: float, y0: float, cell: float, tol: float) -> list[list[list[float]]]:
    """The outline rings of a boolean grid (occ[i, j] is the cell at x0 + i * cell, y0 + j * cell), each ring's
    corners on the cells' edges, simplified to `tol`: outer rings anticlockwise, holes clockwise."""
    ni, nj = occ.shape
    pad = np.zeros((ni + 2, nj + 2), bool)
    pad[1:-1, 1:-1] = occ
    nxt: dict[tuple[int, int], list[tuple[int, int]]] = {}

    def edge(a, b):
        nxt.setdefault(a, []).append(b)
    ii, jj = np.nonzero(occ)
    for i, j in zip(ii.tolist(), jj.tolist()):
        p, q = i + 1, j + 1
        if not pad[p, q - 1]:
            edge((i, j), (i + 1, j))          # south edge, eastward
        if not pad[p + 1, q]:
            edge((i + 1, j), (i + 1, j + 1))  # east edge, northward
        if not pad[p, q + 1]:
            edge((i + 1, j + 1), (i, j + 1))  # north edge, westward
        if not pad[p - 1, q]:
            edge((i, j + 1), (i, j))          # west edge, southward
    rings = []
    while nxt:
        start = next(iter(nxt))
        ring, cur, prev = [start], start, None
        while True:
            outs = nxt.get(cur)
            if not outs:
                break
            if len(outs) > 1 and prev is not None:   # a pinch: keep turning left
                dx, dy = cur[0] - prev[0], cur[1] - prev[1]
                outs.sort(key=lambda o: -((dx * (o[1] - cur[1]) - dy * (o[0] - cur[0]))))
            nx = outs.pop(0)
            if not outs:
                del nxt[cur]
            prev, cur = cur, nx
            if cur == start:
                break
            ring.append(cur)
        if len(ring) >= 4:
            pts = np.array(ring, float)
            rings.append(simplify([[x0 + a * cell, y0 + b * cell] for a, b in pts], tol))
    return [r for r in rings if len(r) >= 3]


def simplify(pts: list[list[float]], tol: float) -> list[list[float]]:
    """A closed ring by Douglas-Peucker, split at its two farthest-apart corners."""
    if len(pts) < 5:
        return pts
    P = np.asarray(pts, float)
    a = 0
    b = int(np.argmax(((P - P[0]) ** 2).sum(1)))

    def dp(Q):
        if len(Q) < 3:
            return list(range(len(Q)))
        s, e = Q[0], Q[-1]
        d = e - s
        n = math.hypot(*d) or 1.0
        dist = np.abs(d[0] * (Q[:, 1] - s[1]) - d[1] * (Q[:, 0] - s[0])) / n
        k = int(np.argmax(dist))
        if dist[k] <= tol:
            return [0, len(Q) - 1]
        left, right = dp(Q[:k + 1]), dp(Q[k:])
        return left[:-1] + [i + k for i in right]
    first = [a + i for i in dp(P[a:b + 1])]
    second = [b + i for i in dp(np.vstack([P[b:], P[:1]]))]
    keep = first[:-1] + [i % len(P) for i in second[:-1]]
    return [[r1(P[i][0]), r1(P[i][1])] for i in keep]


def footprint(model: str) -> dict | None:
    """The model's plan footprint in its own frame from its mesh's columns: {rings, area, z: [low, high], mesh},
    cached on disk by the model's shape key. A model with no readable mesh has none (never its box)."""
    from tools.places import shape
    name = str(model or "").lower()
    if not name:
        return None
    key = shape._index_key(name)
    cache = MAPS / "footprints" / f"v{FP_VERSION}"
    if key:
        f = cache / f"{key}.json"
        try:
            return json.loads(f.read_text())
        except (OSError, ValueError):
            pass
    else:   # its file changed since this process read it, or it was never read: the shape held in memory may be the old one
        shape._MODEL.pop(name, None)
    m = shape.model(name)
    if not m.mesh or not len(m.cols):
        return None
    key = shape._index_key(name) or hashlib.sha256(name.encode()).hexdigest()
    C = np.asarray(m.cols, float)
    cell = shape.COL
    I = np.floor(C[:, 0] / cell).astype(int)
    J = np.floor(C[:, 1] / cell).astype(int)
    i0, j0 = int(I.min()), int(J.min())
    occ = np.zeros((int(I.max()) - i0 + 1, int(J.max()) - j0 + 1), bool)
    occ[I - i0, J - j0] = True
    occ = close(occ)
    tol = max(4.0, min(24.0, math.sqrt(occ.sum()) * cell / 60))
    rings = trace(occ, i0 * cell, j0 * cell, cell, tol)
    out = {"rings": rings, "area": r1(occ.sum() * cell * cell),
           "z": [r1(np.nanmin(C[:, 2])), r1(np.nanmax(C[:, 3]))]}
    low = foot_columns(C)
    if not low.all():    # an arch, a bridge, an awning: the plan of what stands on the ground is its feet alone
        fo = np.zeros_like(occ)
        fo[I[low] - i0, J[low] - j0] = True
        out["feet"] = trace(close(fo), i0 * cell, j0 * cell, cell, tol)
    try:
        cache.mkdir(parents=True, exist_ok=True)
        tmp = cache / f".{key}.{os.getpid()}.tmp"
        tmp.write_text(json.dumps(out))
        os.replace(tmp, cache / f"{key}.json")
    except OSError:
        pass
    return out


def foot_columns(C: np.ndarray, clear: float = FOOT_CLEAR) -> np.ndarray:
    """Which of a model's columns [x, y, low, high] stand on the ground: those whose lowest triangle is within `clear`
    of the model's base. A column whose mesh begins higher (an arch's span, a bridge's deck over water, an awning) is
    overhead, and what lies under it (a road through a gate) is clear of it."""
    return C[:, 2] <= float(np.nanmin(C[:, 2])) + clear


def close(occ: np.ndarray) -> np.ndarray:
    """Fill one-cell gaps between a model's columns (a plank floor's seams, a lattice wall) so its outline is one
    shape: a dilation then an erosion by one cell."""
    def grow(a):
        p = np.pad(a, 1)
        return p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]

    def shrink(a):
        p = np.pad(a, 1, constant_values=True)
        return p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    g = grow(np.pad(occ, 1))
    return shrink(g)[1:-1, 1:-1] | occ


def to_world(ring, pos, rz, scale):
    """Model-frame plan points to the world by Skyrim's yaw (clockwise seen from above), as web/js/bundle.js."""
    c, s = math.cos(rz), math.sin(rz)
    return [(pos[0] + scale * (u * c + v * s), pos[1] + scale * (-u * s + v * c)) for u, v in ring]


class Outline:
    """A posed structure's outline rings in the world, with its box and segments for fast nearness tests."""
    def __init__(self, rings):
        self.rings = rings
        P = np.array([p for g in rings for p in g], float)
        self.box = (P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max())
        A = np.vstack([np.roll(np.asarray(g, float), 1, axis=0) for g in rings])
        B = np.vstack([np.asarray(g, float) for g in rings])
        self.A, self.D = A, B - A
        self.L = np.maximum((self.D ** 2).sum(1), 1e-9)

    def far(self, pt, limit) -> bool:
        x0, y0, x1, y1 = self.box
        return pt[0] < x0 - limit or pt[0] > x1 + limit or pt[1] < y0 - limit or pt[1] > y1 + limit

    def holds(self, pt) -> bool:
        x, y = pt
        A, D = self.A, self.D
        y1, y2 = A[:, 1], A[:, 1] + D[:, 1]
        c = (y1 > y) != (y2 > y)
        xs = A[c, 0] + D[c, 0] * (y - y1[c]) / np.where(D[c, 1] == 0, 1e-9, D[c, 1])
        return int((x < xs).sum()) % 2 == 1

    def dist(self, pt, limit=math.inf) -> float:
        """Distance from a point to the outline (0 inside); `limit` or more when the box is already farther."""
        if self.far(pt, limit):
            return limit
        if self.holds(pt):
            return 0.0
        q = np.asarray(pt[:2], float) - self.A
        t = np.clip((q * self.D).sum(1) / self.L, 0, 1)
        return float(np.sqrt(((q - t[:, None] * self.D) ** 2).sum(1)).min())


def ring_dist(pt, outline, limit=math.inf) -> float:
    return outline.dist(pt, limit)


def seg_dist(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if not L else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


# ---------- the key ---------------------------------------------------------------------------------------------------

#
# A map is drawn again only when something it shows has changed. The key is over what the drawing reads, by content:
#
# - the drawing code (`_CODE`), and the version of the footprints (FP_VERSION);
# - the draft bundle's and the ground bundle's files that `build` opens, the place's own place.json, quests.jsonl and
#   designed thresholds as they stand (the draft bundle holds the committed ones, `build` reads these beside it);
# - of the world's tables, the rows it shows and no other: the place's own name and kind, its stops' routes and the
#   places they reach, the words of the gives its people serve, the words of its quest things;
# - what depends on where the place's structures stand, so is known once it is drawn: the roads within reach with the
#   first place along each way, and each structure's mesh. Where to look for these (the centre, the extent, the models)
#   is written beside the map (`seen/<place>.json`), and the key reads them there again.

def code_hash() -> str:
    from tools.newworld import codekey
    return hashlib.sha256(b"".join(codekey.code_digest(b, f) for f, b in _CODE.items())).hexdigest()[:16]


def _stat(p: Path) -> tuple:
    try:
        st = p.stat()
        return str(p), st.st_size, st.st_mtime_ns
    except OSError:
        return str(p), None, None


_ONCE: dict = {}


def once(name: str, sig, make):
    """`make()`, made once for each state (`sig`) of the files it reads; the last state of each name stays in memory."""
    got = _ONCE.get(name)
    if got is None or got[0] != sig:
        got = _ONCE[name] = (sig, make())
    return got[1]


def table(name: str) -> list[dict]:
    """A world table's rows, read once for each state of its file; read them, never write them."""
    p = DB / f"{name}.jsonl"
    return once(name, _stat(p), lambda: jsonl(p))


def place_rows() -> dict[str, dict]:
    return once("place by id", _stat(DB / "place.jsonl"), lambda: {r["id"]: r for r in table("place")})


def stop_of(rid: str, mode: str, named: list[str]) -> tuple[str | None, list[dict]]:
    """A travel stop's operator and its destinations: the place's routes of that mode, then the places the service names."""
    rows = place_rows()
    stop = next((r for r in reversed(table("travel_stop")) if (r["place_id"], r["travel_mode_id"]) == (rid, mode)), {})
    dests = []
    for rt in table("travel_route"):
        if rt["travel_mode_id"] != mode or rid not in (rt["from_place_id"], rt["to_place_id"]):
            continue
        other = rt["to_place_id"] if rt["from_place_id"] == rid else rt["from_place_id"]
        if any(x["to"] == other for x in dests):
            continue
        o = rows.get(other, {})
        dests.append({"to": other, "name": o.get("name") or other, "fare": rt.get("fare"),
                      "hours": rt.get("hours"), "km": round((rt.get("distance_m") or 0) / 1000, 1),
                      "at": [r1(o["world_x"]), r1(o["world_y"])] if "world_x" in o else None})
    for name in named:
        if not any(x["to"] == name for x in dests):
            o = rows.get(name, {})
            dests.append({"to": name, "name": o.get("name") or name, "fare": None, "hours": None, "km": None,
                          "at": [r1(o["world_x"]), r1(o["world_y"])] if "world_x" in o else None})
    return stop.get("travel_operator_id"), dests


def service_words(pid: str, people: list[dict]) -> dict:
    """{seq: the give's words} for the services of the place's people (a service refers to its give by seq)."""
    seqs = {s.get("seq") for p in people for s in p.get("services") or []}
    if not seqs:
        return {}
    from tools.places.draft.people import give_words
    gives = ROOT / "newworld" / "story" / "data" / "db"   # the tables give_words reads
    words = once(f"gives {pid}", (_stat(gives / "place_give.jsonl"), _stat(gives / "place.jsonl")), lambda: give_words(pid))
    return {q: words.get(q) for q in seqs}


def quest_words(pid: str) -> dict[str, dict]:
    """{spot id: {name, about, hostile}} of the place's quest spots, in plain words from the quest records
    (quest_spots.plain, about); {} where they cannot be read: a map is still drawn without the words."""
    f = PLACES / pid / "quests.jsonl"
    spots = {q["id"]: q for q in jsonl(f) if q.get("pos")}
    if not spots:
        return {}
    from tools.places import quest_spots

    def read():
        try:
            told = {i["id"]: i for i in quest_spots.payload(pid, PLACES, url="")["items"]}
        except Exception:  # noqa: BLE001
            told = {}
        return {i: {"name": it.get("name") or quest_spots._words(q.get("ref") or ""), "about": it.get("about"), "hostile": bool(it.get("hostile"))}
                for i, q in spots.items() for it in [told.get(i, {})]}
    return once(f"quests {pid}", (_stat(f), *map(_stat, sorted(quest_spots.QUESTS.glob("*/*.yaml")))), read)


def thresholds(pid: str) -> list:
    """The thresholds of the place's designed ways in (approaches.json)."""
    from tools.places import approach
    return [w["threshold"] for w in (approach.load_file(pid) or {}).get("ways") or [] if w.get("threshold")]


def road_lines(rid: str, centre, R: float) -> dict:
    """All that a place's map takes of the world's roads: each road with a point within R of its centre, with the name
    of the first place along the road graph beyond each end, and the place's own road node with the roads that meet there."""
    nodes = {n["id"]: n for n in table("road_node")}
    roads_db = {r["id"]: r for r in table("road")}
    rows = place_rows()
    adj: dict[str, list] = {}
    for r in roads_db.values():
        adj.setdefault(r["from_node_id"], []).append(r["to_node_id"])
        adj.setdefault(r["to_node_id"], []).append(r["from_node_id"])

    def named_from(node_id, seen):
        """The name of the first place node along the road graph from node_id, away from the place (breadth first)."""
        q, seen = [node_id], set(seen)
        while q:
            n = q.pop(0)
            if n in seen:
                continue
            seen.add(n)
            nd = nodes.get(n, {})
            if nd.get("kind") == "place" and nd.get("place_id") != rid:
                frm = nd.get("place_id")
                return (rows.get(frm, {}).get("name") or frm) if frm else None
            q += adj.get(n, [])
        return None
    verts: dict[str, list] = {}
    for v in table("road_vertex"):
        verts.setdefault(v["road_id"], []).append(v)
    roads = []
    for road_id, V in verts.items():
        P = [(v["world_x"], v["world_y"]) for v in sorted(V, key=lambda v: v["seq"])]
        keep = [i for i, p in enumerate(P) if math.hypot(p[0] - centre[0], p[1] - centre[1]) < R]
        if not keep:
            continue
        P = P[max(0, keep[0] - 4):keep[-1] + 5]   # a way in looks back three points along its road; beyond, nothing is read
        rd = roads_db.get(road_id, {})
        a, b = rd.get("from_node_id"), rd.get("to_node_id")
        roads.append({"id": road_id, "class": rd.get("road_class_id"), "pts": P,
                      "beyond": [named_from(a, {b}), named_from(b, {a})]})
    here = next((n for n in nodes.values() if n.get("kind") == "place" and n.get("place_id") == rid), None)
    hub = None
    if here is not None:
        ends = [r for r in roads_db.values() if here["id"] in (r["from_node_id"], r["to_node_id"])]
        hub = {"id": here["id"], "at": (here["world_x"], here["world_y"]),
               "roads": [{"id": r["id"], "class": r.get("road_class_id"), "beyond": named_from(
                   r["to_node_id"] if r["from_node_id"] == here["id"] else r["from_node_id"], {here["id"]})} for r in ends]}
    return {"roads": roads, "hub": hub}


def shown_lines(lines: dict, ends) -> dict:
    """The part of `road_lines` a map shows: the name beyond a road's end only where a way in was made from that end
    (`ends`: [road id, 0 or 1], or the hub's id and None), so another town's new name draws no map that lacks it."""
    ends = {tuple(e) for e in ends}
    hub = lines["hub"]
    return {"roads": [{**r, "beyond": [n if (r["id"], i) in ends else None for i, n in enumerate(r["beyond"])]} for r in lines["roads"]],
            "hub": hub and {**hub, "roads": hub["roads"] if (hub["id"], None) in ends else bool(hub["roads"])}}


FAILED = re.compile(r"^\w*(Error|Exception|Expired|Timeout)\w*: ")   # how shape says that reading a mesh raised


def mesh_failed(model: str) -> bool:
    """Whether reading the model's mesh raised in this process, against a model that has none: it may read the next time."""
    from tools.places import shape
    return bool(FAILED.match(shape.unread().get(model) or ""))


def mesh_id(model: str):
    """What a structure's outline is traced from: its converted shape's key, or, for a model with no shape yet, the
    file it would be read from."""
    from tools.places import shape
    return shape._index_key(model) or shape._made_from(model)


def _sha(x) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()


def _inputs(pid: str, bundles: Path | None = None) -> str | None:
    """The digest of everything the map reads that is known before it is drawn. None with no draft bundle."""
    root = bundles or BUNDLES
    rid = pid.split("@")[0]
    bdir, gdir = root / f"draft.{pid}", root / f"ground.{rid}"
    try:
        anchor = json.loads((bdir / "bundle.json").read_text(encoding="utf-8")).get("anchor")
        spaces = sorted(d.name for d in (bdir / "spaces").iterdir())
    except (OSError, ValueError, AttributeError):
        return None
    h = hashlib.sha256(f"{VERSION}|{FP_VERSION}|{code_hash()}|{pid}".encode())
    files = [bdir / f for f in ("bases.jsonl", "people.jsonl", "paths.jsonl")]
    files += [bdir / "spaces" / s / f for s in spaces for f in ("space.json", "refs.jsonl")]
    files += [gdir / "bases.jsonl", *(gdir / "spaces" / "exterior" / f for f in ("terrain.json", "terrain.f32"))]
    files += [PLACES / pid / f for f in ("place.json", "quests.jsonl")]
    for f in files:
        h.update(f"|{f.parent.name}/{f.name}:".encode() + (hashlib.sha256(f.read_bytes()).digest() if f.is_file() else b"-"))
    people = jsonl(bdir / "people.jsonl")
    own = place_rows().get(rid, {})
    h.update(_sha([anchor, ground_terrain(gdir) is not None, [own.get(c) for c in ("name", "place_kind_id", "world_x", "world_y")],
                   [stop_of(rid, s["kind"][:-5], s.get("destinations") or []) for p in people for s in p.get("services") or []
                    if (s.get("kind") or "").endswith("-stop")],
                   sorted(service_words(pid, people).items(), key=str), quest_words(pid), thresholds(pid)]).encode())
    return h.hexdigest()


def _key(inputs: str, meshes: dict, lines: dict | None) -> str:
    return hashlib.sha256(f"{inputs}|{_sha([meshes, lines])}".encode()).hexdigest()[:24]


def seen_of(pid: str, maps: Path | None = None) -> Path:
    return (maps or MAPS) / "seen" / f"{pid}.json"


def key(pid: str, bundles: Path | None = None, maps: Path | None = None) -> str | None:
    """The key a map drawn now would have, given that nothing it was drawn from moved its structures. None when the
    place has no draft bundle; one that no map holds when none was drawn yet."""
    inputs = _inputs(pid, bundles)
    if inputs is None:
        return None
    try:
        seen = json.loads(seen_of(pid, maps).read_text())
        lines = road_lines(pid.split("@")[0], seen["centre"], seen["extent"] + NEAR_ROAD)
        return _key(inputs, {m: mesh_id(m) for m in seen["models"]}, shown_lines(lines, seen["ends"]))
    except (OSError, ValueError, KeyError, TypeError):
        return _key(inputs, {}, None)


def path_of(pid: str, maps: Path | None = None) -> Path:
    return (maps or MAPS) / f"{pid}.json"


def current_key(pid: str, maps: Path | None = None) -> str | None:
    try:
        with open(path_of(pid, maps), encoding="utf-8") as f:
            head = f.read(200)
        m = re.search(r'"key":\s*"([0-9a-f]+)"', head)
        return m.group(1) if m else None
    except OSError:
        return None


def ensure(pid: str, bundles: Path | None = None, maps: Path | None = None, force: bool = False) -> dict:
    """Build the map when its key moved; {path, key, rebuilt, seconds}."""
    t0 = time.time()
    p = path_of(pid, maps)
    if not force and p.exists():
        k = key(pid, bundles, maps)
        if k is not None and current_key(pid, maps) == k:
            return {"path": str(p), "key": k, "rebuilt": False, "seconds": 0.0}
    inputs = _inputs(pid, bundles)   # before the drawing: a file saved while it runs leaves a map whose key does not stand
    if inputs is None:
        return {"path": None, "key": None, "rebuilt": False, "why": "no draft bundle"}
    seen: dict = {}
    data = build(pid, "", bundles, seen)
    k = data["key"] = _key(inputs, seen["meshes"], shown_lines(seen["lines"], seen["ends"]))
    if any(mesh_failed(m) for m in seen["meshes"]):   # drawn without a structure that may read the next time: drawn again
        seen_of(pid, maps).unlink(missing_ok=True)
    else:
        _write(seen_of(pid, maps), {"centre": seen["centre"], "extent": seen["extent"], "models": sorted(seen["meshes"]),
                                    "ends": seen["ends"]})
    _write(p, data)
    return {"path": str(p), "key": k, "rebuilt": True, "seconds": round(time.time() - t0, 2)}


def _write(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, p)


# ---------- the map -------------------------------------------------------------------------------------------------

def jail_space(crime: dict) -> str | None:
    """The room a crime faction's row jails in (draft jail writes `jail` {space, bed, marker, ...}), or None."""
    return (crime.get("jail") or {}).get("space")


def build(pid: str, k: str, bundles: Path | None = None, seen: dict | None = None) -> dict:
    """The map. `seen`, when given, is filled with what the key reads and only the drawing knows: the centre and the
    extent of what is built, each structure's mesh, the roads in reach and the ends a way in was made from."""
    seen = {} if seen is None else seen
    meshes = seen["meshes"] = {}
    bdir = (bundles or BUNDLES) / f"draft.{pid}"
    meta = json.loads((bdir / "bundle.json").read_text(encoding="utf-8"))
    bases = {b["key"]: b for b in jsonl(bdir / "bases.jsonl")}
    gdir = (bundles or BUNDLES) / f"ground.{pid.split('@')[0]}"
    if (gdir / "bases.jsonl").exists():
        for b in jsonl(gdir / "bases.jsonl"):
            bases.setdefault(b["key"], b)
    spaces = {}
    for sd in sorted((bdir / "spaces").iterdir()):
        info = json.loads((sd / "space.json").read_text(encoding="utf-8")) if (sd / "space.json").exists() else {}
        spaces[sd.name] = {"info": info, "refs": jsonl(sd / "refs.jsonl")}
    ext = spaces.get("exterior", {"refs": []})["refs"]
    byid = {r["id"]: (sid, r) for sid, s in spaces.items() for r in s["refs"]}
    rid = pid.split("@")[0]
    rec = place_rows().get(rid, {})
    people = jsonl(bdir / "people.jsonl")
    pj = PLACES / pid / "place.json"
    place = json.loads(pj.read_text(encoding="utf-8")) if pj.exists() else {}

    # structures and their footprints
    models, posed = {}, []
    for r in ext:
        b = bases.get(r.get("base")) or {}
        kind = r.get("kind")
        if kind not in STRUCT_KINDS or not b.get("model") or MIN_AREA.get(kind, 1e12) >= 1e12:   # a door, a container: no outline
            continue
        fp = footprint(b["model"])
        if b["model"].lower() not in meshes:
            meshes[b["model"].lower()] = mesh_id(b["model"].lower())
        if not fp or not fp["rings"]:
            continue
        sc = float(r.get("scale") or 1)
        if fp["area"] * sc * sc < MIN_AREA.get(kind, 1e12):
            continue
        mk = b["model"].lower()
        models[mk] = {"rings": fp["rings"], "area": fp["area"], "z": fp["z"],
                      **({"feet": fp["feet"]} if fp.get("feet") else {})}
        rings = [to_world(g, r["pos"], (r.get("rot") or [0, 0, 0])[2], sc) for g in fp["rings"]]
        posed.append((r, Outline(rings), fp["area"] * sc * sc))
    buildings = [(r, g, a) for r, g, a in posed if r["kind"] == "building"]
    if not buildings:   # a camp of platforms and huts carried as statics: its bigger statics are its buildings
        buildings = [(r, g, a) for r, g, a in posed if r["kind"] == "static" and a >= 20000]

    def home_of(pt, space=None):
        """The structure a point stands in: a building whose outline holds it, else the nearest within 250."""
        best, bd = None, 250.0
        for r, g, a in buildings:
            d = ring_dist(pt, g, bd + 1)
            if d < bd or (d == 0 and best is not None and a < best[2]):
                best, bd = (r, g, a), d
        return best[0]["id"] if best else None

    # doors: each exterior door's structure (the one it is seated on, else the one it stands at) and its rooms
    doors, door_of_space = [], {}
    for r in ext:
        d = r.get("door")
        if not d or not d.get("to_space") or d["to_space"] == "exterior":
            continue
        on = (r.get("seat") or {}).get("on")
        s = on if on and any(on == x[0]["id"] for x in buildings) else home_of(r["pos"][:2])
        doors.append({"id": r["id"], "pos": [r1(v) for v in r["pos"]], "to": d["to_space"], "structure": s,
                      "arrival": [r1(v) for v in (d.get("arrival") or r["pos"])]})
        door_of_space.setdefault(d["to_space"], r["id"])
    # every room with the chain of doors to walk through from outside
    chain = {sid: [did] for sid, did in door_of_space.items()}
    frontier = list(chain)
    while frontier:
        sid = frontier.pop(0)
        for r in spaces.get(sid, {}).get("refs", []):
            to = (r.get("door") or {}).get("to_space")
            if to and to != "exterior" and to not in chain and to in spaces:
                chain[to] = chain[sid] + [r["id"]]
                frontier.append(to)
    room_names = {sid: (s["info"].get("name") or sid) for sid, s in spaces.items() if sid != "exterior"}

    def outside_door(sid):
        c = chain.get(sid)
        return c[0] if c else None

    def ref_pos(spot):
        """An exterior point for a spot {space, pos|ref}: a room's spot stands at the door outside."""
        if not spot:
            return None, None
        sp = spot.get("space") or "exterior"
        if sp == "exterior":
            if spot.get("ref") and spot["ref"] in byid:
                return [r1(v) for v in byid[spot["ref"]][1]["pos"]], "exterior"
            if spot.get("pos"):
                return [r1(v) for v in spot["pos"]], "exterior"
            return None, "exterior"
        did = outside_door(sp)
        if did and did in byid:
            return [r1(v) for v in byid[did][1]["pos"]], sp
        return None, sp

    struct_of_space = {}
    for d in doors:
        struct_of_space.setdefault(d["to"], d["structure"])
    for sid in chain:
        if sid not in struct_of_space:
            struct_of_space[sid] = struct_of_space.get(spaces.get(sid, {}).get("info", {}).get("parent"))
        if not struct_of_space.get(sid):
            first = next((d for d in doors if d["id"] == chain[sid][0]), None)
            struct_of_space[sid] = first["structure"] if first else None

    def struct_at(spot):
        pos, sp = ref_pos(spot)
        if sp and sp != "exterior":
            return struct_of_space.get(sp)
        return home_of(pos[:2]) if pos else None

    # people
    pout = []
    for p in people:
        bed_pos, bed_sp = ref_pos(p.get("bed"))
        work_pos, work_sp = ref_pos(p.get("work"))
        hours = [(e["start"], e["hours"]) for e in p.get("routine") or [] if e.get("kind") == "work"]
        pout.append({"id": p["id"], "name": p.get("name"), "role": p.get("role"),
                     "home": p.get("home"), "home_name": room_names.get(p.get("home")) if p.get("home") != "exterior" else None,
                     "home_structure": struct_at({"space": p.get("home")}) if p.get("home") and p.get("home") != "exterior" else struct_at(p.get("bed")),
                     "bed": bed_pos, "bed_space": bed_sp, "work": work_pos, "work_space": work_sp,
                     "work_structure": struct_at(p.get("work")), "hours": hours,
                     "services": [s.get("kind") for s in p.get("services") or []]})

    # services
    services = []
    words = service_words(pid, people)
    for p, po in zip(people, pout):
        for s in p.get("services") or []:
            kind = s.get("kind") or ""
            row = {"kind": kind, "word": SERVICE_WORD.get(kind, kind.replace("-", " ").capitalize()),
                   "detail": words.get(s.get("seq")), "who": p.get("name"), "person": p["id"], "role": p.get("role"),
                   "pos": po["work"], "space": po["work_space"], "structure": po["work_structure"],
                   "door": outside_door(po["work_space"]) if po["work_space"] not in (None, "exterior") else None,
                   "hours": po["hours"]}
            if kind.endswith("-stop"):
                row["operator"], row["destinations"] = stop_of(rid, kind[:-5], s.get("destinations") or [])
            services.append(row)
    for kind, ids in ((place.get("stations") or {}).get("found") or {}).items():
        for i in ids:
            sid, r = byid.get(i, (None, None))
            if not r:
                continue
            pos = r["pos"] if sid == "exterior" else ref_pos({"space": sid})[0]
            services.append({"kind": "station", "station": kind, "word": STATION_WORD.get(kind, kind.replace("-", " ").capitalize()),
                             "ref": i, "space": sid, "pos": [r1(v) for v in pos] if pos else None,
                             "structure": home_of(r["pos"][:2]) if sid == "exterior" else struct_of_space.get(sid),
                             "door": outside_door(sid) if sid != "exterior" else None})
    law = []
    for f in place.get("factions") or []:
        if f.get("kind") != "crime":
            continue
        ow = f.get("owing") or {}
        jail = jail_space(f)
        row = {"kind": "law", "word": "Law", "law": f.get("law") or ("jail" if jail else "native"),
               "detail": f.get("law_why") or (f"a jail at {room_names.get(jail, jail)}" if jail else "the native Owing: work owed, not a cell"),
               "work_at": ow.get("work_at"), "spots": {}}
        for part in ("work", "return", "bed", "stolen"):
            sid, r = byid.get(ow.get(part), (None, None))
            if r:
                pos = r["pos"] if sid == "exterior" else ref_pos({"space": sid})[0]
                row["spots"][part] = {"ref": r["id"], "space": sid, "pos": [r1(v) for v in pos] if pos else None,
                                      "door": outside_door(sid) if sid != "exterior" else None}
        if jail:
            row["jail"] = {"space": jail, "name": room_names.get(jail, jail), "door": outside_door(jail)}
        law.append(row)
        first = next(iter(row["spots"].values()), None)
        row["pos"], row["space"], row["door"] = (first or {}).get("pos"), (first or {}).get("space"), (first or {}).get("door")
        services.append(row)

    # notable things
    notable = []
    sap = {x["id"] for x in (place.get("sap") or {}).get("added") or []}
    for sid, s in spaces.items():
        for r in s["refs"]:
            b = bases.get(r.get("base")) or {}
            words = f"{b.get('edid') or ''} {b.get('model') or ''}"
            what = None
            if re.search(r"histtree|hist trees/histtree", words, re.I) and r["kind"] in ("static", "tree"):
                what = "hist-dead" if re.search(r"dead", b.get("edid") or "", re.I) else "hist"
            elif r["id"] in sap or re.search(r"HistSapPool", b.get("edid") or ""):
                what = "sap-pool"
            elif re.search(r"^MapMarker$", b.get("edid") or ""):
                what = "map-marker"
            elif re.search(r"shrine|altar", words, re.I) and r["kind"] in ("activator", "static", "furniture"):
                what = "shrine"
            if what:
                notable.append({"what": what, "ref": r["id"], "space": sid, "name": b.get("name") or b.get("edid"),
                                "pos": [r1(v) for v in r["pos"]], "door": outside_door(sid) if sid != "exterior" else None})

    # quest spots
    quests = []
    told = quest_words(pid)
    for q in jsonl(PLACES / pid / "quests.jsonl"):
        if not q.get("pos"):
            continue
        sp = q.get("space") or "exterior"
        it = told.get(q["id"], {})
        quests.append({"id": q["id"], "quest": q.get("quest"), "thing": q.get("ref"), "space": sp,
                       "name": it.get("name"),
                       "about": it.get("about"), "hostile": bool(it.get("hostile")),
                       "pos": [r1(v) for v in q["pos"]], "why": q.get("why"),
                       "door": outside_door(sp) if sp != "exterior" else None,
                       "outside": ref_pos({"space": sp})[0] if sp != "exterior" else None})

    # structures: what each is
    st = {}
    for r, g, a in posed:
        b = bases.get(r["base"]) or {}
        st[r["id"]] = {"kind": r["kind"], "area": r1(a), "rooms": [], "people": [], "workers": [], "services": [],
                       "name": b.get("name")}
    for d in doors:
        if d["structure"] in st:
            for sid, c in chain.items():
                if c[0] == d["id"]:
                    st[d["structure"]]["rooms"].append({"space": sid, "name": room_names.get(sid, sid), "doors": c})
    for po in pout:
        if po["home_structure"] in st:
            st[po["home_structure"]]["people"].append(po["id"])
        if po["work_structure"] in st and po["work_structure"] != po["home_structure"] and po["services"]:
            st[po["work_structure"]]["workers"].append(po["id"])
    for i, s in enumerate(services):
        if s.get("structure") in st:
            st[s["structure"]]["services"].append(i)
    for sid, s in st.items():
        s["rooms"].sort(key=lambda x: len(x["doors"]))
        s["label"] = label_of(s, {p["id"]: p for p in pout}, services)

    # roads and the ways in
    pts = [r["pos"][:2] for r, _, _ in posed if r["kind"] == "building"] or [r["pos"][:2] for r in ext if r.get("kind") in STRUCT_KINDS]
    centre = [float(np.mean([p[0] for p in pts])), float(np.mean([p[1] for p in pts]))] if pts else [rec.get("world_x", 0), rec.get("world_y", 0)]
    corners = [(x, y) for _, g, _ in posed for x in (g.box[0], g.box[2]) for y in (g.box[1], g.box[3])] or pts
    extent = max(1000.0, max((math.hypot(p[0] - centre[0], p[1] - centre[1]) for p in corners), default=2000.0))
    lines = road_lines(rid, centre, extent + NEAR_ROAD)
    ends = []
    seen.update(centre=centre, extent=extent, lines=lines, ends=ends)
    roads, ways = roads_near(centre, extent, posed, lines, ends)
    at_thresholds(ways, roads, thresholds(pid))
    streets = jsonl(bdir / "paths.jsonl")
    for w in ways:
        meet = None
        for s in streets:
            P = s.get("points") or []
            for end in (P[:1] + P[-1:]):
                d = math.hypot(end[0] - w["at"][0], end[1] - w["at"][1])
                if d < STREET_MEET and (meet is None or d < meet[1]):
                    meet = (s, d)
            for q in range(1, len(P)):
                d = seg_dist(w["at"], P[q - 1], P[q])
                if d < STREET_MEET / 2 and (meet is None or d < meet[1]):
                    meet = (s, d)
        w["street"] = meet[0]["id"] if meet else None
        w["street_name"] = (meet[0].get("name") or meet[0].get("why") or "") if meet else None
        w["designed"] = bool(meet)
    for s in services:
        if s["kind"] in ("boat-stop", "rootworm-stop") and s.get("pos"):
            look = [centre[0] - s["pos"][0], centre[1] - s["pos"][1]]
            ways.append({"id": f"{s['kind']}:{s['person']}", "kind": "water" if s["kind"] == "boat-stop" else "rootworm",
                         "at": s["pos"][:2], "look": unit(look), "from": [x["name"] for x in s.get("destinations") or []],
                         "label": ("By boat" if s["kind"] == "boat-stop" else "By rootworm") + " at " + (s.get("detail") or "the landing"),
                         "designed": True, "street": None, "space": s.get("space"), "door": s.get("door")})

    xs = [v for r, g, a in posed for v in (g.box[0], g.box[2])] or [centre[0]]
    # what a reader with no studio needs (the Atlas): the structures' poses, the streets and the ground under them
    keep = {n["ref"] for n in notable}
    refs = [{"id": r["id"], "kind": r["kind"], "base": r["base"], "pos": [r1(r["pos"][0]), r1(r["pos"][1])],
             "rot": [0, 0, round(float((r.get("rot") or [0, 0, 0])[2]), 4)], "scale": r.get("scale") or 1} for r, _, _ in posed]
    have = {x["id"] for x in refs}
    refs += [{"id": r["id"], "kind": r["kind"], "base": r.get("base"), "pos": [r1(r["pos"][0]), r1(r["pos"][1])], "rot": [0, 0, 0],
              "scale": r.get("scale") or 1} for r in ext if r["id"] not in have and (r.get("kind") in ("door", "tree") or r["id"] in keep)]
    model_of = {r["base"]: (bases.get(r["base"]) or {}).get("model", "").lower() for r, _, _ in posed}
    paths = [{"id": q["id"], "kind": q.get("kind"), "width": q.get("width") or 160, "name": q.get("name"),
              "style": q.get("style"), "points": [[r1(v[0]), r1(v[1])] for v in q.get("points") or []]} for q in streets]
    ys = [v for r, g, a in posed for v in (g.box[1], g.box[3])] or [centre[1]]
    return {"key": k, "version": VERSION, "place_id": pid, "title": rec.get("name") or pid,
            "kind": rec.get("place_kind_id"), "centre": [r1(centre[0]), r1(centre[1])], "extent": r1(extent),
            "bounds": [r1(min(xs)), r1(min(ys)), r1(max(xs)), r1(max(ys))],
            "anchor": meta.get("anchor"), "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "models": models, "structures": st, "doors": doors, "rooms": {s: {"name": room_names[s], "doors": c} for s, c in chain.items()},
            "people": pout, "services": services, "notable": notable, "quests": quests,
            "roads": roads, "ways_in": ways, "refs": refs, "base_models": model_of, "paths": paths,
            "porches": porches(posed, doors, model_of),
            "squares": [{"name": q.get("name"), "at": q.get("at"), "r": q.get("r"), "why": q.get("why")}
                        for q in ((place.get("draft") or {}).get("squares") or [])],
            "ground": ground_grid(gdir, centre, extent)}


PORCH_SPREAD = 30.0   # degrees: a model's doored copies (two at least) must agree this well on which side their doors open


def porches(posed, doors: list[dict], model_of: dict) -> list[dict]:
    """Every house's way in, doored or not: a building model whose doored copies (two or more buildings, each counted
    once) agree on the side their
    door's arrival lies (in the model's own frame) has that side as its front, and every copy of it, a door on it or
    not, has a porch there: {ref, model, at (the front's point where the arrival lies), dir (outward), door (the door's
    id, or None for a porch the source left with no door)}. A doorless porch is what a player still reads as a way in."""
    by = {r["id"]: r for r, _, _ in posed}

    def local(r, x, y):
        rz = float((r.get("rot") or [0, 0, 0])[2])
        c, s, sc = math.cos(rz), math.sin(rz), float(r.get("scale") or 1)
        dx, dy = x - r["pos"][0], y - r["pos"][1]
        return (dx * c - dy * s) / sc, (dx * s + dy * c) / sc
    seen: dict[str, list] = {}
    door_of: dict[str, str] = {}
    for d in doors:
        r = by.get(d.get("structure") or "")
        if r is None or not d.get("arrival") or r["id"] in door_of:
            continue   # one front a building: two doors on one copy (a maker's door and a kit door beside it) are one
        door_of[r["id"]] = d["id"]
        seen.setdefault(model_of.get(r["base"]) or "", []).append(local(r, d["arrival"][0], d["arrival"][1]))
    fronts = {}
    for m, uv in seen.items():
        angs = [math.atan2(v, u) for u, v in uv]
        mid = math.atan2(sum(math.sin(a) for a in angs), sum(math.cos(a) for a in angs))
        if m and len(uv) >= 2 and all(abs(math.degrees((a - mid + math.pi) % (2 * math.pi) - math.pi)) <= PORCH_SPREAD for a in angs):
            dist = sorted(math.hypot(u, v) for u, v in uv)[len(uv) // 2]
            fronts[m] = (math.cos(mid) * dist, math.sin(mid) * dist)
    arrival = {d["structure"]: d["arrival"] for d in doors if d.get("arrival") and d.get("structure")}
    out = []
    for r, _, _ in posed:
        f = fronts.get(model_of.get(r["base"]) or "")
        if r["kind"] != "building" or (f is None and r["id"] not in arrival):
            continue
        at = arrival[r["id"]][:2] if r["id"] in arrival else \
            to_world([f], r["pos"], float((r.get("rot") or [0, 0, 0])[2]), float(r.get("scale") or 1))[0]
        out.append({"ref": r["id"], "model": model_of.get(r["base"]), "at": [r1(at[0]), r1(at[1])],
                    "dir": unit([at[0] - r["pos"][0], at[1] - r["pos"][1]]), "door": door_of.get(r["id"])})
    return out


def ground_terrain(gdir: Path):
    """The ground bundle's terrain, or None where it cannot be read: the reader draws plain land."""
    try:
        from tools.places.bundle import Bundle
        return Bundle(gdir).space("exterior").terrain
    except Exception:  # noqa: BLE001
        return None


def ground_grid(gdir: Path, centre, extent, n: int = 128) -> dict | None:
    """The ground round the place as a small grid for a reader with no terrain of its own (the Atlas): heights and
    water levels in game units, int16 little-endian, base64, rows from the south. The place's own land patches are
    not in it."""
    import base64
    t = ground_terrain(gdir)
    if t is None:
        return None
    half = 2 * extent + 4000.0
    x0, y0, step = centre[0] - half, centre[1] - half, 2 * half / n
    H = np.zeros((n, n), np.int16)
    W = np.full((n, n), -32768, np.int16)
    for j in range(n):
        for i in range(n):
            x, y = x0 + (i + 0.5) * step, y0 + (j + 0.5) * step
            h = t.height_at(x, y)
            H[j, i] = int(max(-32000, min(32000, h))) if h is not None else -32000
            w = t.water_at(x, y)
            if w and w.get("height") is not None and abs(w["height"]) < 3e7:
                W[j, i] = int(max(-32000, min(32000, w["height"])))

    def enc(a):
        return base64.b64encode(a.astype("<i2").tobytes()).decode()
    return {"x0": r1(x0), "y0": r1(y0), "step": r1(step), "n": n, "h": enc(H), "w": enc(W)}


def unit(v):
    n = math.hypot(*v) or 1.0
    return [round(v[0] / n, 4), round(v[1] / n, 4)]


def label_of(s, people, services) -> dict:
    """A structure's label: its first room's name (a house named for its head), else its people, else nothing."""
    title = s["rooms"][0]["name"] if s["rooms"] else None
    if not title and s["people"]:
        names = [people[p]["name"] for p in s["people"][:2]]
        title = " and ".join(names) + ("'s" if len(s["people"]) == 1 else "") + (" home" if len(s["people"]) == 1 else "")
    icons = sorted({services[i]["kind"] if services[i]["kind"] != "station" else "station" for i in s["services"]})
    return {"title": title, "icons": icons}


def at_thresholds(ways: list[dict], roads: list[dict], thresholds: list) -> None:
    """A place with designed ways in (approaches.json) is entered at their thresholds: a road's way in moves to the
    designed threshold that stands on that road (within REACH of its line), the nearest one to where the road first
    passes a structure, so the approach's own dressing outside the gate (an outskirts camp, a ruin by the road) is
    never read as the town's edge. A road with no threshold of its own that ends at a junction with one that has
    (a side road joining the gate road outside the town) is entered by that road's threshold."""
    pts = {r["id"]: r["pts"] for r in roads if len(r.get("pts") or []) >= 2}

    def on_road(P):
        return [t for t in thresholds if min(seg_dist(t, P[q - 1], P[q]) for q in range(1, len(P))) < REACH]

    def joined(P):
        ends = (P[0], P[-1])
        return [Q for Q in pts.values() if Q is not P
                and any(math.hypot(e[0] - f[0], e[1] - f[1]) < 64.0 for e in ends for f in (Q[0], Q[-1]))]
    for w in ways:
        P = pts.get(w.get("road")) or []
        if w.get("kind") != "road" or len(P) < 2:
            continue
        on = on_road(P) or [t for Q in joined(P) for t in on_road(Q)]
        if on:
            t = min(on, key=lambda t: math.hypot(t[0] - w["at"][0], t[1] - w["at"][1]))
            w["at"] = [r1(t[0]), r1(t[1])]


def roads_near(centre, extent, posed, lines: dict, ends: list):
    """The world's roads within NEAR_ROAD of the built extent (`road_lines`), and the points where each comes into the
    place: walking a road from its far end inward, the first point within REACH of a structure, looking along the road
    inward; named for the first place along the road outward. Each end a way is made from is added to `ends`."""
    R = extent + NEAR_ROAD
    struct_pts = [(r, g) for r, g, a in posed if r["kind"] in ("building", "static")]
    out, ways = [], []

    def near_struct(p):
        if math.hypot(p[0] - centre[0], p[1] - centre[1]) > extent + REACH:
            return False
        return any(ring_dist(p, g, REACH) < REACH for _, g in struct_pts)
    for rd in lines["roads"]:
        P = rd["pts"]
        keep = [i for i, p in enumerate(P) if math.hypot(p[0] - centre[0], p[1] - centre[1]) < R]
        a, b = max(0, keep[0] - 1), min(len(P), keep[-1] + 2)
        out.append({"id": rd["id"], "class": rd["class"], "pts": [[r1(x), r1(y)] for x, y in P[a:b]]})
        for end, seq in enumerate((P, P[::-1])):
            frm = rd["beyond"][end]
            if near_struct(seq[0]):
                continue
            for k in range(1, len(seq)):
                if near_struct(seq[k]):
                    at = seq[k]
                    back = seq[max(0, k - 3)]
                    look = unit([at[0] - back[0], at[1] - back[1]])
                    ends.append([rd["id"], end])
                    ways.append({"id": f"road:{rd['id']}:{len(ways)}", "kind": "road", "class": rd["class"],
                                 "at": [r1(at[0]), r1(at[1])], "look": look, "road": rd["id"],
                                 "from": [frm] if frm else [],
                                 "label": f"The {rd['class'] or 'world'} road" + (f" from {frm}" if frm else "")})
                    break
    # the place's own road node (where the world's roads say they reach it), when no structure stands near it: the
    # roads ending there come into the place at the node, one way in for all of them, looking toward the place
    if lines["hub"] is not None:
        hp, hub = lines["hub"]["at"], lines["hub"]["roads"]
        if hub and not near_struct(hp) and math.hypot(hp[0] - centre[0], hp[1] - centre[1]) < R:
            ends.append([lines["hub"]["id"], None])
            names = list(dict.fromkeys(r["beyond"] for r in hub if r["beyond"]))
            ways.append({"id": f"road-hub:{lines['hub']['id']}", "kind": "road", "class": hub[0]["class"],
                         "at": [r1(hp[0]), r1(hp[1])], "look": unit([centre[0] - hp[0], centre[1] - hp[1]]),
                         "road": ",".join(sorted(r["id"] for r in hub)), "from": names,
                         "label": "The road hub where the roads" + (" from " + ", ".join(names) if names else "")
                                  + " meet"})
    merged = []
    for w in ways:
        if any(math.hypot(w["at"][0] - m["at"][0], w["at"][1] - m["at"][1]) < WAY_GAP for m in merged):
            continue
        merged.append(w)
    return out, merged


def drafted(places: Path = PLACES, bundles: Path | None = None) -> list[str]:
    return sorted(p.name for p in places.iterdir() if (p / "place.json").exists() and ((bundles or BUNDLES) / f"draft.{p.name}" / "bundle.json").exists())


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places placemap", description=__doc__.split("\n\n")[0])
    ap.add_argument("place", nargs="*")
    ap.add_argument("--all", action="store_true", help="every place with a draft bundle")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    ids = drafted() if a.all else a.place
    if not ids:
        ap.error("name a place or --all")
    rc = 0
    for pid in ids:
        from tools.places import draft_bundle
        try:
            if BUNDLES.is_relative_to(ROOT):   # this tree's bundles: bring the draft bundle level first
                draft_bundle.build(pid, PLACES, BUNDLES)
        except Exception as e:  # noqa: BLE001 - the last good draft bundle still maps
            print(f"{pid}: draft bundle not rebuilt ({e})", file=sys.stderr)
        got = ensure(pid, force=a.force)
        if not got.get("path"):
            print(f"{pid}: no map ({got.get('why')})")
            rc = 1
            continue
        d = json.loads(Path(got["path"]).read_text())
        print(f"{pid}: {'built' if got['rebuilt'] else 'current'} in {got.get('seconds', 0)} s: {len(d['structures'])} structures, "
              f"{len(d['services'])} services, {len(d['ways_in'])} ways in ({sum(1 for w in d['ways_in'] if w['designed'])} meet a street), "
              f"{len(d['roads'])} roads, {len(d['quests'])} quest spots")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
