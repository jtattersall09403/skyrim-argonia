"""Measure how Bethesda lays the way into a settlement, from the game's own records and the pieces' real meshes
(docs/research/skyrim/approaches-and-ways-in.md, decision 0034).

For each settlement of SETTLEMENTS: its exterior is read from Skyrim.esm and its DLC masters (no mod) round the
location's cells, and a walled city's own worldspace beside it. Then:

- the threshold: a walled city's gate (the door into its worldspace); a town's, the point on its road where the
  first building stands within FRONT of the road walking in;
- the roads: the road textures of the land (LDirtPath, road and cobble layers), traced from the threshold outward
  along the painted bed to ROUTE_M metres, one route per road leaving;
- per route, at stations 300, 150, 60, 20 and 0 m out: whether the landmark (the settlement's highest structure) is
  in sight at eye height through the real geometry and the canopy (tools/places/sightfield.py), and how far out it
  is first seen; what flanks the route within FLANK of its line, by kind, per band;
- the map marker (fast travel's arrival) and the carriage: distance from the threshold and whether the arrival faces
  it; the guards within 40 m of the threshold; the first signpost walking in;
- inside a walled city: the arrival door's point and facing, the lights within 60 m and their spacing along the way,
  the doors and signs in view within 60 m ahead.

    python -m tools.places approach-study extract [name ...]   read the bundles (Mutagen, about 2 GB, 20-60 s each)
    python -m tools.places approach-study measure [name ...]   write out/places/approach-study/<name>.json and a table
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from tools.places import sightfield as SF
from tools.places.bundle import CELL, Bundle, read_jsonl

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out" / "places" / "approach-study"
VANILLA = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
M = SF.UNITS_PER_M
ROUTE_M = 400
STATIONS_M = (300, 150, 60, 20, 0)
FLANK = 25 * M
FRONT = 25 * M
AREA_R = 26000.0

# name, kind, worldspace, location, city worldspace (walled), landmark hint (a model word for the landmark)
SETTLEMENTS = [
    ("whiterun", "city", "Tamriel", "WhiterunLocation", "WhiterunWorld", "architecture/whiterun"),
    ("riften", "city", "Tamriel", "RiftenLocation", "RiftenWorld", "architecture/riften"),
    ("solitude", "city", "Tamriel", "SolitudeLocation", "SolitudeWorld", "architecture/solitude"),
    ("markarth", "city", "Tamriel", "MarkarthLocation", "MarkarthWorld", "architecture/markarth"),
    ("windhelm", "city", "Tamriel", "WindhelmLocation", "WindhelmWorld", "architecture/windhelm"),
    ("riverwood", "town", "Tamriel", "RiverwoodLocation", "", ""),
    ("falkreath", "town", "Tamriel", "FalkreathLocation", "", ""),
    ("morthal", "town", "Tamriel", "MorthalLocation", "", ""),
    ("dawnstar", "town", "Tamriel", "DawnstarLocation", "", ""),
    ("ivarstead", "village", "Tamriel", "IvarsteadLocation", "", ""),
    ("rorikstead", "village", "Tamriel", "RoriksteadLocation", "", ""),
    ("ravenrock", "town", "DLC2SolstheimWorld", "DLC2RavenRockLocation", "", ""),
    ("skaal", "village", "DLC2SolstheimWorld", "DLC2SkaalVillageLocation", "", ""),
    ("telmithryn", "village", "DLC2SolstheimWorld", "DLC2TelMithrynLocation", "", ""),
]
BY = {s[0]: s for s in SETTLEMENTS}

ROADTEX = re.compile(r"road|dirtpath|cobble|path", re.I)
KINDS = [   # first match wins: (kind, pattern over base edid + model)
    ("banner", re.compile(r"banner|flag|tapestry", re.I)),
    ("signpost", re.compile(r"signpost|roadsign|^sign|directionsign", re.I)),
    ("sign", re.compile(r"sign", re.I)),
    ("brazier", re.compile(r"brazier|firepit|campfire|bonfire", re.I)),
    ("lamp", re.compile(r"lantern|lamp|torch|candle", re.I)),
    ("gate", re.compile(r"gate", re.I)),
    ("wall", re.compile(r"wall|palisade|fence|rail", re.I)),
    ("bridge", re.compile(r"bridge|dock|pier|boardwalk|walkway", re.I)),
    ("farm", re.compile(r"farm|crop|cabbage|wheat|potato|leek|gourd|mill|scarecrow|haybale|hay", re.I)),
    ("stable", re.compile(r"stable|horse|carriage|cart|wagon", re.I)),
    ("standing stone", re.compile(r"standingstone|shrine|statue|totem|stone0", re.I)),
    ("tower", re.compile(r"tower|watchtower", re.I)),
]


def kind_of(base: dict) -> str:
    name = f"{base.get('edid') or ''} {(base.get('model') or '').split('/')[-1]}"
    if base.get("kind") == "light":
        return "lamp"
    for k, rx in KINDS:
        if rx.search(name):
            return k
    return base.get("kind") or "other"


# ---------- extract ----------

def extract(name: str) -> None:
    from tools.places import extract as X
    n, kind, ws, loc, city, _ = BY[name]
    first = {"bundle_id": f"study.{n}.loc", "kind": "source", "title": f"study {n}", "plugins": VANILLA, "worldspace": ws,
             "layer": "place", "location": loc, "follow_doors": False, "terrain": False, "navmesh": False}
    d = X.run(first)
    cells = json.loads((d / "bundle.json").read_text())["cells"]
    cx = (np.mean([c[0] for c in cells]) + 0.5) * CELL
    cy = (np.mean([c[1] for c in cells]) + 0.5) * CELL
    X.run(dict(first, bundle_id=f"study.{n}.ext", location="", areas=[{"x": cx, "y": cy, "r": AREA_R}],
               terrain=True, navmesh=True))
    if city:
        X.run(dict(first, bundle_id=f"study.{n}.city", worldspace=city, location="",
                   areas=[{"x": cx, "y": cy, "r": AREA_R}], terrain=True, navmesh=True), force=True)


# ---------- the road raster ----------

def road_grid(T, box, step: float = 128.0):
    """Road-ness 0..1 of the land on a `step` grid over box: the road textures' share of the blend."""
    x0, y0, x1, y1 = box
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    G = np.zeros((nx, ny), np.float32)
    road = {k for k, v in T.ltex.items() if ROADTEX.search(v.get("edid") or "")}
    quads = {"BottomLeft": (0, 0), "BottomRight": (1, 0), "TopLeft": (0, 1), "TopRight": (1, 1)}
    for (cx, cy), c in T.cells.items():
        per = {}
        for l in c.get("layers") or []:
            per.setdefault(l.get("quad"), []).append(l)
        for q, ls in per.items():
            if q not in quads:
                continue
            qx, qy = quads[q]
            R = np.zeros((17, 17), np.float32)
            for l in sorted(ls, key=lambda l: l.get("layer", -1)):
                if l.get("layer", -1) < 0:
                    R[:] = 1.0 if l.get("tex") in road else 0.0
                    continue
                a = np.frombuffer(base64.b64decode(l["alpha"]), np.uint8)[:289].astype(np.float32).reshape(17, 17) / 255
                R = R * (1 - a) + (a if l.get("tex") in road else 0)
            ox, oy = cx * CELL + qx * CELL / 2, cy * CELL + qy * CELL / 2
            for r in range(17):
                for k in range(17):
                    x, y = ox + k * CELL / 32, oy + r * CELL / 32
                    i, j = int(round((x - x0) / step)), int(round((y - y0) / step))
                    if 0 <= i < nx and 0 <= j < ny:
                        G[i, j] = max(G[i, j], R[r, k])
    return G, (x0, y0, step)


def routes_out(G, frame, start, length_u: float, field=None, min_sep_deg: float = 50.0) -> list[list[list[float]]]:
    """Each road leaving start, as a polyline from start outward: the cheapest walk over the land from the threshold,
    where painted road is cheap, unpainted ground dear, a solid thing at body height or a bank over 45 degrees shut,
    to each road square about length_u out in a distinct direction. Bethesda's last stretch to a gate is often a
    bridge or stone mesh rather than paint, so the walk is not held to the paint."""
    import heapq
    x0, y0, step = frame
    nx, ny = G.shape
    shut = np.zeros((nx, ny), bool)
    land = np.zeros((nx, ny), np.float32)
    if field is not None:
        for i in range(nx):
            for j in range(ny):
                x, y = x0 + i * step, y0 + j * step
                g = field.ground(x, y)
                land[i, j] = g
                fi, fj = int((x - field.x0) // SF.CELL), int((y - field.y0) // SF.CELL)
                if 0 <= fi < field.nx and 0 <= fj < field.ny:
                    u, t = field.under[fi, fj], field.top[fi, fj]
                    shut[i, j] = bool(np.isfinite(t) and t - g > 60 and u - g < 150)
    si, sj = int(round((start[0] - x0) / step)), int(round((start[1] - y0) / step))
    if not (0 <= si < nx and 0 <= sj < ny):
        return []
    s0 = (si, sj)
    dist = {s0: 0.0}
    walked = {s0: 0.0}
    prev = {}
    h = [(0.0, s0)]
    while h:
        d, (i, j) = heapq.heappop(h)
        if d > dist.get((i, j), 1e18) or walked[(i, j)] > length_u * 1.6:
            continue
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                a, b = i + di, j + dj
                if not ((di or dj) and 0 <= a < nx and 0 <= b < ny) or (shut[a, b] and math.dist((a, b), s0) > 3):
                    continue
                run = step * math.hypot(di, dj)
                if field is not None and abs(float(land[a, b] - land[i, j])) > run:
                    continue
                nd = d + run * (1 + 5 * (1 - min(1.0, float(G[a, b]) * 2)))
                if nd < dist.get((a, b), 1e18):
                    dist[(a, b)] = nd
                    walked[(a, b)] = walked[(i, j)] + run
                    prev[(a, b)] = (i, j)
                    heapq.heappush(h, (nd, (a, b)))
    far = sorted(((dist[k], k) for k, w in walked.items() if abs(w - length_u) < 3 * step and G[k] >= 0.3))
    picked, out = [], []
    sx, sy = x0 + si * step, y0 + sj * step
    for v, k in far:
        ang = math.degrees(math.atan2(y0 + k[1] * step - sy, x0 + k[0] * step - sx))
        if any(abs((ang - a + 180) % 360 - 180) < min_sep_deg for a in picked):
            continue
        picked.append(ang)
        pts, c = [], k
        while c in prev:
            pts.append([x0 + c[0] * step, y0 + c[1] * step])
            c = prev[c]
        pts.append([sx, sy])
        pts.reverse()
        out.append(pts[::3] + [pts[-1]])
    return out


# ---------- the walk on the navmesh ----------

RAISED = 64.0   # a navmesh triangle this far over the land is a made way: a bridge, a boardwalk, an arch, a stair


def nav_graph(bundle: str, space: str, land) -> dict:
    """The space's navmesh as one graph of triangles: each triangle's middle (x, y, z), whether it stands over the land
    (a bridge or a deck), and its neighbours, within its mesh and across meshes by the mesh's edge links (a triangle's
    flag bits 1, 2, 4 mark its edges 0-1, 1-2, 2-0 as links to another mesh)."""
    f = Path(Bundle(bundle).dir) / "spaces" / space / "navmesh.jsonl"
    mids, raised, nbr, index = [], [], [], {}
    meshes = [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
    for m in meshes:
        V = np.asarray(m["verts"], float)
        for t, tri in enumerate(m["tris"]):
            index[(m["id"], t)] = len(mids)
            c = V[list(tri[:3])].mean(0)
            mids.append(c)
            g = land(c[0], c[1])
            raised.append(bool(g is not None and c[2] - g > RAISED))
            nbr.append([])
    for m in meshes:
        for t, (tri, ed) in enumerate(zip(m["tris"], m["tri_edges"])):
            a = index[(m["id"], t)]
            for k in range(3):
                e = ed[k]
                if e is None or e < 0 or e == 0xFFFF:
                    continue
                if tri[3] & (1 << k):
                    if e < len(m["edge_links"]):
                        lk = m["edge_links"][e]
                        b = index.get((lk["mesh"], lk["tri"]))
                        if b is not None:
                            nbr[a].append(b)
                            nbr[b].append(a)
                elif e < len(m["tris"]):
                    nbr[a].append(index[(m["id"], e)])
    return {"mid": np.asarray(mids, float).reshape(-1, 3), "raised": np.asarray(raised, bool), "nbr": nbr}


def nav_routes(N: dict, G, frame, start, length_u: float, min_sep_deg: float = 50.0) -> list[list[list[float]]]:
    """Each way leaving start walked on the navmesh, as a polyline of (x, y, z) from start outward: the cheapest walk
    where painted road and raised walkways (bridges, boardwalks, the arch) are cheap and other ground dear, to each
    road or walkway triangle about length_u out in a distinct direction."""
    import heapq
    mid, raised, nbr = N["mid"], N["raised"], N["nbr"]
    if not len(mid):
        return []
    x0, y0, step = frame

    def roadness(i):
        if raised[i]:
            return 1.0
        a, b = int(round((mid[i][0] - x0) / step)), int(round((mid[i][1] - y0) / step))
        return float(G[a, b]) if 0 <= a < G.shape[0] and 0 <= b < G.shape[1] else 0.0
    d2 = np.hypot(mid[:, 0] - start[0], mid[:, 1] - start[1]) + np.abs(mid[:, 2] - (start[2] if len(start) > 2 else mid[:, 2])) * 0.5
    s0 = int(np.argmin(d2))
    dist, walked, prev = {s0: 0.0}, {s0: 0.0}, {}
    h = [(0.0, s0)]
    while h:
        d, i = heapq.heappop(h)
        if d > dist.get(i, 1e18) or walked[i] > length_u * 1.6:
            continue
        for j in nbr[i]:
            run = float(np.linalg.norm(mid[j] - mid[i]))
            nd = d + run * (1 + 5 * (1 - min(1.0, roadness(j) * 2)))
            if nd < dist.get(j, 1e18):
                dist[j], walked[j], prev[j] = nd, walked[i] + run, i
                heapq.heappush(h, (nd, j))
    far = sorted((dist[k], k) for k, w in walked.items() if abs(w - length_u) < 400 and roadness(k) >= 0.3)
    picked, out = [], []
    sx, sy = mid[s0][0], mid[s0][1]
    for _, k in far:
        ang = math.degrees(math.atan2(mid[k][1] - sy, mid[k][0] - sx))
        if any(abs((ang - a + 180) % 360 - 180) < min_sep_deg for a in picked):
            continue
        picked.append(ang)
        pts, c = [], k
        while c in prev:
            pts.append([round(float(v)) for v in mid[c]])
            c = prev[c]
        pts.append([round(float(v)) for v in mid[s0]])
        pts.reverse()
        thin = [pts[0]]
        for q in pts[1:]:   # one point every few metres, so the line keeps its bends without every triangle
            if math.dist(q[:2], thin[-1][:2]) >= 3 * M:
                thin.append(q)
        out.append(thin if thin[-1] == pts[-1] else thin + [pts[-1]])
    return out


# ---------- sound: the music a region, a location or a city's world plays, read from Skyrim.esm's bytes ----------

def esm_sound(path: Path | None = None) -> dict:
    """{"regions": {key: {edid, music, sounds: [descriptor keys]}}, "music": {key: edid}, "worlds": {edid: music edid},
    "locations": {edid: music edid}, "edid": {key: edid}} read straight from Skyrim.esm's records (REGN's RDAT 7 with
    RDMO and RDSA, MUSC, WRLD's ZNAM, LCTN's NAM1)."""
    import struct
    import zlib
    if path is None:
        path = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games/skyrimse")) / "Data" / "Skyrim.esm"
    data = path.read_bytes()

    def subs(body):
        out, i, big = [], 0, None
        while i + 6 <= len(body):
            sg, n = body[i:i + 4].decode("ascii", "replace"), struct.unpack_from("<H", body, i + 4)[0]
            if sg == "XXXX":
                big = struct.unpack_from("<I", body, i + 6)[0]
                i += 6 + n
                continue
            if big is not None:
                n, big = big, None
            out.append((sg, body[i + 6:i + 6 + n]))
            i += 6 + n
        return out
    key = lambda v: f"Skyrim.esm:{v & 0xFFFFFF:06X}"
    want = {b"REGN", b"MUSC", b"WRLD", b"LCTN", b"SOUN", b"SNDR"}
    hs = struct.unpack_from("<I", data, 4)[0]
    off, raw = 24 + hs, {}
    while off < len(data):
        sig, size = data[off:off + 4], struct.unpack_from("<I", data, off + 4)[0]
        if sig == b"GRUP":
            gt = struct.unpack_from("<i", data, off + 12)[0]
            if gt == 0 and data[off + 8:off + 12] not in want:
                off += size
                continue
            if gt != 0:   # a world's cells and its children: not read
                off += size
                continue
            off += 24
            continue
        if sig in want:
            flags, fid = struct.unpack_from("<II", data, off + 8)
            body = data[off + 24:off + 24 + size]
            if flags & 0x40000:
                body = zlib.decompress(body[4:])
            raw[fid] = (sig.decode(), subs(body))
        off += 24 + size
    out = {"regions": {}, "music": {}, "worlds": {}, "locations": {}, "edid": {}}
    for fid, (sig, ss) in raw.items():
        d = dict(ss)
        e = d.get("EDID", b"").split(b"\0")[0].decode("latin-1")
        out["edid"][key(fid)] = e
        if sig == "MUSC":
            out["music"][key(fid)] = e
    for fid, (sig, ss) in raw.items():
        d = dict(ss)
        e = out["edid"][key(fid)]
        if sig == "REGN":
            mus, snd, cur = None, [], None
            for a, b in ss:
                if a == "RDAT":
                    cur = struct.unpack_from("<I", b)[0]
                elif a == "RDMO" and cur == 7:
                    mus = out["edid"].get(key(struct.unpack_from("<I", b)[0]))
                elif a == "RDSA" and cur == 7:
                    snd += [out["edid"].get(key(struct.unpack_from("<I", b, i)[0])) for i in range(0, len(b), 12)]
            out["regions"][key(fid)] = {"edid": e, "music": mus, "sounds": [x for x in snd if x]}
        elif sig == "WRLD" and "ZNAM" in d:
            out["worlds"][e] = out["edid"].get(key(struct.unpack_from("<I", d["ZNAM"])[0]))
        elif sig == "LCTN" and "NAM1" in d:
            out["locations"][e] = out["edid"].get(key(struct.unpack_from("<I", d["NAM1"])[0]))
    return out


def sound_at(name: str, res: dict, snd: dict) -> dict:
    """What the walker hears on the way in: each station's regions with music or sound (the cell's own regions), where
    the place's own music region begins, the location's and the city world's music, and the sound markers within 60 m
    of the threshold."""
    n, kind, ws, loc, city, _ = BY[name]
    b = Bundle(f"study.{n}.ext")
    T = b.space("exterior").terrain
    regs = {k: c.get("regions") or [] for k, c in T.cells.items()}

    def heard(x, y):
        rs = [snd["regions"].get(k) or {} for k in regs.get((int(x // CELL), int(y // CELL)), [])]
        return sorted({r["edid"] for r in rs if r.get("music") or r.get("sounds")})
    thr = res["threshold"]
    out = {"location_music": snd["locations"].get(loc), "city_world_music": snd["worlds"].get(city) if city else None,
           "threshold_regions": heard(*thr[:2]), "ways": []}
    for R in res["routes"]:
        route = R["route"][::-1]   # threshold first
        st = {}
        for m in (400, 300, 150, 60, 20, 0):
            if m * M <= SF.length(route) + 1:
                st[m] = heard(*SF.along(route, m * M))
        own = set(out["threshold_regions"]) - set(st.get(max(st), []))
        begins = None
        if own:
            s = 0.0
            while s <= SF.length(route):
                if own & set(heard(*SF.along(route, s))):
                    begins = round(s / M)
                s += 10 * M
        out["ways"].append({"regions_by_station": st, "own_regions": sorted(own), "own_heard_from_m": begins})
    pieces, _ = rows(b, "exterior")
    bases = b.bases
    out["sound_markers_60m"] = sorted(
        (round(math.dist(p["pos"][:2], thr[:2]) / M), (bases.get(p["base"]) or {}).get("edid"))
        for p in pieces if live(p) and (bases.get(p["base"]) or {}).get("type") == "SoundMarker" and math.dist(p["pos"][:2], thr[:2]) < 60 * M)
    return out


# ---------- what a town gives the walker: chosen as a designer would, per town, then measured ----------

SMOKE = ("chimney smoke", r"^FXSmokeChimney")
TOWN_GIVEN = {   # (what the walker is given, its base edids): the town's own marks, not only its tallest roof
    "riverwood": [("the mill and its wheel", r"^FarmLumbermill01"), ("the Sleeping Giant inn", r"^FarmInn01$"),
                  ("the bridge over the White River", r"^Bridge01$"), SMOKE],
    "falkreath": [("the graveyard", r"^RTGravestone"), ("the lumber mill", r"^FarmLumbermill01"),
                  ("Dead Man's Drink inn", r"^FarmInn01$"), ("the Jarl's longhouse", r"^FarmLonghouse01$"), SMOKE],
    "morthal": [("the burned house", r"Destroyed"), ("the mill", r"^FarmLumbermill01"), ("the bridge", r"^Bridge01$"), SMOKE],
    "ivarstead": [("the lumber mill's wheel", r"^FarmLumbermill01"), ("the Vilemyr Inn", r"^FarmInn01$"),
                  ("the bridge", r"^Bridge01"), ("the ruined house", r"Destroyed"), SMOKE],
    "dawnstar": [("the mine", r"MineEntrance"), ("the ships and the wreck at the shore", r"^Ship(wreck|RowBoat|Wood)"),
                 ("the Windpeak Inn", r"^FarmInn01"), SMOKE],
    "rorikstead": [("the Frostfruit Inn", r"^FarmInn01$"), ("its sign", r"^SignFrostfruitInn"),
                   ("the fields", r"^TreeFlora(Cabbage|Potato|Wheat)"), SMOKE],
}


def given_points(pieces, pat: str, centre, r: float) -> list:
    """Points to sight on the things a town gives (their upper part from the real mesh, else a spot over their foot)."""
    from tools.places import shape
    pts = []
    for p in pieces:
        if not re.search(pat, p.get("bedid") or "") or math.dist(p["pos"][:2], centre[:2]) > r:
            continue
        S = shape.posed(p) if p.get("model") else None
        if S is not None and S.occ.any():
            ii, jj = np.nonzero(S.top >= S.lo[2] + 0.5 * (S.hi[2] - S.lo[2]))
            wx, wy = S.cell_xy(ii, jj)
            q = [[float(x), float(y), float(S.top[i, j]) - 8] for x, y, i, j in zip(wx, wy, ii, jj)]
            pts += q[:: max(1, len(q) // 6)]
        else:
            pts.append([p["pos"][0], p["pos"][1], p["pos"][2] + (300 if "smoke" in pat.lower() else 60)])
    return pts


ROLES = [("guard", r"guard|soldier|imperial|stormcloak"), ("carriage driver", r"carriage|driver"),
         ("stable hand", r"stable|horse"), ("farmer", r"farm|field|worker|miller|lumber"), ("child", r"child|kid")]


def role_of(edid: str) -> str:
    return next((r for r, pat in ROLES if re.search(pat, edid, re.I)), "person")


def life_on(route, actors, ename) -> list:
    """The approach's own life: each person placed within 25 m of the way, 0 to 400 m out: (metres out, role, who)."""
    out = []
    for p in actors:
        d, s_ = dist_to_route(p["pos"], route[::-1])   # measured from the threshold out
        if d < FLANK and s_ < ROUTE_M * M:
            e = ename(p)
            out.append((round(s_ / M), role_of(e), e))
    return sorted(out)


# ---------- measuring ----------

def rows(b: Bundle, space: str) -> tuple[list[dict], dict]:
    from tools.places import xform
    S = b.space(space)
    out = []
    for r in S.refs:
        base = b.bases.get(r["base"]) or {}
        out.append(dict(r, model=base.get("model"), bedid=base.get("edid"), k=kind_of(base) if r.get("kind") != "actor" else "actor",
                        m=xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1))))
    return out, b.npcs


def dist_to_route(p, route) -> tuple[float, float]:
    """(distance off the line, distance along it from its start) of a point."""
    best, along_s, acc = 1e18, 0.0, 0.0
    for a, c in zip(route, route[1:]):
        ax, ay, bx, by = a[0], a[1], c[0], c[1]
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        t = 0 if not L2 else max(0, min(1, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2))
        d = math.hypot(p[0] - (ax + t * (bx - ax)), p[1] - (ay + t * (by - ay)))
        if d < best:
            best, along_s = d, acc + t * math.sqrt(L2)
        acc += math.sqrt(L2)
    return best, along_s


def landmark(pieces, centre, hint: str, r: float):
    from tools.places import shape
    cand = [p for p in pieces if p.get("model") and not re.search(r"^sky/|glow|window|fx|effects/", p["model"]) and (p["k"] in ("building", "tower") or p.get("kind") == "building")
            and not re.search(r"snow|rubble|rock|cliff|shack|fence|wall|farm|mill|lod|marker|^furniture/|^clutter/", p["model"], re.I)
            and math.dist(p["pos"][:2], centre[:2]) < r]
    if hint:   # a city's own kit: its keep, palace or towers, never a ruin or a rock outside its walls
        h = [p for p in cand if hint in (p.get("model") or "").lower()]
        cand = h or cand
    cand = [p for p in cand if not (p.get("model") or "").lower().startswith("dungeons/")]
    best, bz = None, -1e18
    for p in cand:
        S = shape.posed(p)
        if S.occ.any() and S.hi[2] - S.lo[2] > 600 and S.hi[2] > bz:   # the highest roof of a real building
            best, bz = p, float(S.hi[2])
    if best is None:
        return None, []
    S = shape.posed(best)
    ii, jj = np.nonzero(S.top >= S.lo[2] + 0.4 * (bz - S.lo[2]))   # its upper part, not only its very top
    wx, wy = S.cell_xy(ii, jj)
    pts = [[float(x), float(y), float(S.top[i, j]) - 8] for x, y, i, j in zip(wx, wy, ii, jj)]
    pts = pts[:: max(1, len(pts) // 24)]
    return best, pts


def live(p) -> bool:
    """A reference there in an ordinary game: not initially disabled, not waiting on an enable parent (the civil war's
    sieges, quests' later stages)."""
    return "initially_disabled" not in (p.get("flags") or []) and not p.get("enable_parent")


def measure(name: str) -> dict:
    n, kind, ws, loc, city, hint = BY[name]
    b = Bundle(f"study.{n}.ext")
    pieces, npcs = rows(b, "exterior")
    T = b.space("exterior").terrain
    anchor = b.meta.get("anchor") or [0, 0, 0]
    box = (anchor[0] - AREA_R, anchor[1] - AREA_R, anchor[0] + AREA_R, anchor[1] + AREA_R)
    # threshold
    gate = None
    if city:
        gates = [p for p in pieces if p.get("kind") == "door" and re.search(r"gate", f"{p.get('edid')} {p.get('bedid')} {p.get('model')}", re.I)]
        into = {r["id"] for r in read_jsonl(Path(Bundle(f"study.{n}.city").dir) / "spaces" / "exterior" / "refs.jsonl")
                if r.get("kind") == "door"}
        gates = [p for p in pieces if p.get("kind") == "door" and (p.get("door") or {}).get("to_ref") in into] or gates
        gates.sort(key=lambda p: (not re.search(r"gate", f"{p.get('edid')} {p.get('bedid')}", re.I),
                                  math.dist(p["pos"][:2], anchor[:2])))
        gate = gates[0] if gates else None
    markers = [p for p in pieces if p.get("map_marker")]
    markers.sort(key=lambda p: math.dist(p["pos"][:2], anchor[:2]))
    marker = markers[0] if markers else None
    start = gate["pos"] if gate else (marker["pos"] if marker else anchor)
    G, frame = road_grid(T, box)
    blds = [p for p in pieces if p["k"] == "building"]
    lm, lpts = landmark(pieces, start, hint, (300 if city else 150) * M)
    field = SF.Field.build([p for p in pieces if p["k"] not in ("actor", "marker", "door") and p.get("kind") not in ("plant", "marker", "actor")],
                           T, box, skip=lambda p: lm is not None and p["id"] == lm["id"])
    N = nav_graph(f"study.{n}.ext", "exterior", lambda x, y: field.ground(x, y))
    routes = nav_routes(N, G, frame, start, ROUTE_M * M) if len(N["mid"]) else routes_out(G, frame, start, ROUTE_M * M, field)
    out = {"name": n, "kind": kind, "walled": bool(city), "threshold": [round(v) for v in start[:3]], "routes": [], "landmark": lm and {"id": lm["id"], "model": lm["model"]}}
    if marker:
        rz = marker["rot"][2] if marker.get("rot") else 0
        to = math.atan2(start[1] - marker["pos"][1], start[0] - marker["pos"][0])
        face = (math.pi / 2 - rz)   # the game's heading is clockwise from north
        out["marker"] = {"edid": marker.get("edid"), "from_threshold_m": round(math.dist(marker["pos"][:2], start[:2]) / M, 1),
                         "faces_threshold_deg": round(abs((math.degrees(face - to) + 180) % 360 - 180))}
    actors = [p for p in pieces if p.get("kind") == "actor" and live(p)]
    def ename(p):
        return (npcs.get(p["base"]) or {}).get("edid") or ""
    out["guards_within_40m"] = sum(1 for p in actors if "guard" in ename(p).lower() and math.dist(p["pos"][:2], start[:2]) < 40 * M)
    car = [p for p in actors if "carriage" in ename(p).lower()]
    if car:
        out["carriage_m"] = round(min(math.dist(p["pos"][:2], start[:2]) for p in car) / M, 1)
    for route in routes:
        if not city:   # a town's threshold on this road: where its first building fronts the road, walking in
            edge = 0.0
            for p in blds:
                d, s_ = dist_to_route(p["pos"], route)
                if d < FRONT and s_ > edge and s_ < SF.length(route) - 100 * M:
                    edge = s_
            route = cut_from(route, edge)
        Lr = SF.length(route)
        R = {"route": [[round(v) for v in q[:3]] for q in route], "walked_on": "navmesh" if len(N["mid"]) else "land",
             "raised_m": round(sum(math.dist(a[:2], b[:2]) for a, b in zip(route, route[1:])
                                   if len(a) > 2 and a[2] - field.ground(a[0], a[1]) > RAISED) / M), "length_m": round(Lr / M), "stations": {}, "flank": {}, "first_building_m": None, "first_signpost_m": None}
        bands = [(0, 20), (20, 60), (60, 150), (150, 300), (300, 400)]
        for p in pieces:
            if p["k"] in ("marker", "plant", "tree", "rock", "clutter", "other") and p["k"] != "actor":
                continue
            d, s = dist_to_route(p["pos"], route)
            if d > FLANK:
                continue
            sm = s / M
            for lo, hi in bands:
                if lo <= sm < hi:
                    k = p["k"] if p["k"] != "actor" else ("guard" if "guard" in ename(p).lower() else "person")
                    R["flank"].setdefault(f"{lo}-{hi}", Counter())[k] += 1
            if p["k"] == "building" and d < FRONT and (R["first_building_m"] is None or sm > R["first_building_m"]):
                R["first_building_m"] = round(sm)
            if p["k"] == "signpost" and (R["first_signpost_m"] is None or sm > R["first_signpost_m"]):
                R["first_signpost_m"] = round(sm)
        for st in STATIONS_M:
            if st * M > Lr:
                continue
            x, y = SF.along(route, st * M)
            near = min(route, key=lambda q: math.dist(q[:2], (x, y)))   # the walked surface (a bridge's deck) or the land
            eye = (x, y, max(field.ground(x, y), near[2] if len(near) > 2 else -1e9) + SF.EYE)
            R["stations"][st] = {"landmark_seen": bool(lpts) and field.seen_any(eye, lpts),
                                 "rise_m": round((field.ground(x, y) - field.ground(start[0], start[1])) / M, 1)}
        R["landmark_first_seen_m"] = round(SF.first_seen(field, route, lpts) / M) if lpts else None
        R["given_first_seen_m"] = {}
        for label, pat in TOWN_GIVEN.get(n, []):
            gp = given_points(pieces, pat, start, 250 * M)
            R["given_first_seen_m"][label] = round(SF.first_seen(field, route, gp) / M) if gp else "absent"
        R["life"] = life_on(route, actors, ename)
        # the last straight before the threshold: how far in from the threshold the route keeps within 15 degrees
        R["last_straight_m"] = round(last_straight(route) / M)
        R["flank"] = {k: dict(v) for k, v in R["flank"].items()}
        out["routes"].append(R)
    if city:
        out["inside"] = inside(name, gate)
    try:
        out["sound"] = sound_at(name, out, esm_sound())
    except OSError as e:   # no game data on this machine: the rest stands
        out["sound"] = {"error": str(e)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{n}.json").write_text(json.dumps(out, indent=1, default=str))
    return out


def cut_from(route, s: float) -> list:
    """The polyline from s units along it to its end."""
    if s <= 0:
        return route
    x, y = SF.along(route, s)
    near = min(route, key=lambda q: math.dist(q[:2], (x, y)))
    acc, out = 0.0, [[x, y] + list(near[2:3])]
    for a, b in zip(route, route[1:]):
        acc += math.dist(a[:2], b[:2])
        if acc > s:
            out.append(list(b))
    return out


def last_straight(route) -> float:
    """How far out from the threshold the road runs straight: the chord from the threshold keeps within 15 degrees
    of its bearing at 20 m (read every 5 m, so the trace's grid steps do not count as bends)."""
    L = SF.length(route)
    if L < 25 * M:
        return L
    ox, oy = route[0][0], route[0][1]
    x, y = SF.along(route, 20 * M)
    a0 = math.atan2(y - oy, x - ox)
    s = 20 * M
    while s < L:
        x, y = SF.along(route, s)
        if abs((math.degrees(math.atan2(y - oy, x - ox) - a0) + 180) % 360 - 180) > 15:
            return s
        s += 5 * M
    return L


def inside(name: str, gate) -> dict:
    """The walled city's first view: the arrival behind the gate, what is ahead within 60 m."""
    b = Bundle(f"study.{name}.city")
    pieces, npcs = rows(b, "exterior")
    doors = [p for p in pieces if p.get("kind") == "door"]
    arr = None
    if gate and gate.get("door"):
        tgt = gate["door"].get("to_ref")
        arr = next((p for p in doors if p["id"] == tgt), None)
    if arr is None:
        return {"found": False}
    # facing on arrival: the arrival door's own teleport target faces away from the gate into the city
    head = (arr.get("door") or {}).get("to_rot", [0, 0, 0])[2]
    gate_in = gate["door"]["to_pos"]
    face = gate["door"]["to_rot"][2]
    fx, fy = math.sin(face), math.cos(face)
    ahead = []
    for p in pieces:
        dx, dy = p["pos"][0] - gate_in[0], p["pos"][1] - gate_in[1]
        d = math.hypot(dx, dy)
        if d < 1 or d > 60 * M:
            continue
        cos = (dx * fx + dy * fy) / d
        if cos > math.cos(math.radians(40)):
            ahead.append((round(d / M), p["k"] if p.get("kind") != "door" else "door"))
    lamps = [p for p in pieces if p["k"] in ("lamp", "brazier") and math.dist(p["pos"][:2], gate_in[:2]) < 60 * M]
    sp = []
    for p in lamps:
        o = [math.dist(p["pos"][:2], q["pos"][:2]) for q in lamps if q is not p]
        if o:
            sp.append(min(o) / M)
    first = {}
    for d, k in sorted(ahead):
        if k in ("door", "sign", "banner", "lamp", "brazier") and k not in first:
            first[k] = d
    return {"found": True, "arrival_facing_into_city": True, "ahead_kinds_60m": dict(Counter(k for _, k in ahead)),
            "first_ahead_m": first, "lamps_60m": len(lamps),
            "lamp_spacing_m_median": round(float(np.median(sp)), 1) if sp else None, "unused_head": head}


def table(results: list[dict]) -> str:
    lines = ["| Settlement | Walled | Roads traced | Last straight (m) | Landmark first seen (m) | First building on road (m) "
             "| Map marker to threshold (m) | Guards at threshold | Carriage (m) |", "|" + "---|" * 9]
    for r in results:
        R = r["routes"]
        lines.append(f"| {r['name']} | {'yes' if r['walled'] else 'no'} | {len(R)} | "
                     f"{', '.join(str(x['last_straight_m']) for x in R) or '-'} | "
                     f"{', '.join(str(x['landmark_first_seen_m']) for x in R) or '-'} | "
                     f"{', '.join(str(x['first_building_m']) for x in R) or '-'} | "
                     f"{(r.get('marker') or {}).get('from_threshold_m', '-')} | {r['guards_within_40m']} | {r.get('carriage_m', '-')} |")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places approach-study")
    ap.add_argument("verb", choices=("extract", "measure"))
    ap.add_argument("names", nargs="*")
    a = ap.parse_args(argv)
    names = a.names or [s[0] for s in SETTLEMENTS]
    res = []
    for n in names:
        try:
            if a.verb == "extract":
                extract(n)
            else:
                res.append(measure(n))
                print(f"{n}: measured", file=sys.stderr)
        except Exception as e:  # noqa: BLE001 - one settlement's failure is reported, the rest go on
            print(f"{n}: {type(e).__name__}: {e}", file=sys.stderr)
    if res:
        print(table(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
