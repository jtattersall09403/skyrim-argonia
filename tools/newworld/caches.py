"""The caches stage: a hand-made reward on each landmark the relief made (docs/design/landmark-rewards.md).

    python3 -m tools.newworld.caches plan              each row's spot, cover and worth (no write)
    python3 -m tools.newworld.caches run [--out DIR]   the containers and their cover seated on the ground -> DIR/refs/caches/
    python3 -m tools.newworld.caches check [--out DIR] every rule of the design held to what was written
    python3 -m tools.newworld.caches readback [--out DIR] the world file holds every reward as laid

A row of `newworld/sources/caches.jsonl` names its landmark (a form of `newworld/sources/relief/forms.jsonl`), the
container it copies the model of (a King of the Murkmire one), its name, lock, gold and fixed goods. The spot is
found by rule, as Skyrim hides an unmarked reward (measured on Skyrim.esm, the design note): on the landmark's flank
or top on the side away from its nearest place, on dry ground no steeper than MAX_SLOPE, never in a place's built
area, never against a tree or rock of the base; seated on the ground; two of the cell's own boulders beside it and
one of its own shrubs at a corner, each sunk as the base's nearest one of its kind is. The world file's writer makes
each container a record of ours with those goods (NewWorld.cs, Refs, "container" bases) and sets each lock.
Deterministic: the same rows and ground write the same bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROWS = REPO / "newworld/sources/caches.jsonl"
FORMS = REPO / "newworld/sources/relief/forms.jsonl"
SCALE = REPO / "newworld/sources/stock/scale.json"
DB = REPO / "newworld/story/data/db"
OUT = REPO / "out/newworld/plugin"
UPM = 70.0
CELL = 4096.0
MAX_SLOPE = 15.0                    # degrees under the container: seated flat, as Skyrim's are, no corner in the air
HALF = 40.0                         # units: the container's half width on the ground
CLEAR = 70.0                        # units from the container to any base thing's foot
ROCK_GAP = 91.0                     # units, Skyrim's median from a hidden container to its nearest static (1.3 m)
GOLD = "Skyrim.esm:Gold001"
CONTAINERS = {"King of the Murkmire.esp:" + e for e in (
    "TreasAlchemySatchelMurkmire", "TreasMurkmireChest01", "TreasXanmeerChest01", "TreasStrongBoxMurkmire",
    "ccBGS_ARJar01Loot", "BasketEmpty", "MugsumpAmberSatchel")}
NORDIC = ("nord", "draugr", "skyforge", "dwarven", "falmer", "stalhrim", "forsworn")
LOCKS = {"Novice": 1, "Apprentice": 25, "Adept": 50, "Expert": 75, "Master": 100}


def jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []


def fid_of(ident: str, taken: set) -> str:
    """A slot in the caches range by the identity's digest, the next free one on a clash (idspace.py's `caches`)."""
    from tools.newworld import idspace
    lo, hi = idspace.SPAN["caches"]
    n = hi - lo + 1
    i = int(hashlib.sha256(ident.encode()).hexdigest()[:8], 16) % n
    while lo + i in taken:
        i = (i + 1) % n
    taken.add(lo + i)
    return f"{lo + i:06X}"


K = "King of the Murkmire.esp:"
S = "Skyrim.esm:"
# How each find is staged, never one recipe a player knows by the third: pieces in the frame of the spot, forward
# along the bearing away from the landmark's nearest place, side to its left (units), each turned from the spot's
# facing. A piece is a (base, sink units) pair, a cell's own boulder or shrub, or the find itself: CONTAINER (the row's
# container), LOOSE (its loose finds laid round that point), SHRINE (its shrine), PLANT (its plants round that point).
STAGES_ = {
    "cleft": (("CONTAINER", 0, 0, 0.0), ("boulder", 0, ROCK_GAP, 0.0), ("boulder", 0, -ROCK_GAP, 0.0),
              ("understorey", 60, 70, 0.0), ("LOOSE", 40, 0, 0.0)),
    "cairn": (((K + "RockCairn01LS", 10.0), 0, 0, 0.0), ("CONTAINER", 0, 80, -1.2), ("LOOSE", 50, -40, 0.0),
              ("boulder", -80, -90, 0.0)),
    "stump": (((K + "ArgoniaTreeCypressStump02B", 15.0), 0, 0, 0.0), ("CONTAINER", -60, 0, 0.0),
              ("understorey", 40, -80, 0.0), ("LOOSE", 50, 40, 0.0)),
    "skeleton": (((K + "BoneArgSkullFullStatic", 0.0), 0, 0, 0.0), ("LOOSE", 30, 10, 0.0), ("CONTAINER", 40, -80, 0.6),
                 ("boulder", -90, 60, 0.0)),
    "camp": (((K + "ALPAScaleTent01", 5.0), -170, 0, 3.14159), ((S + "Campfire01LandOffRocks01", 0.0), 70, 0, 0.0),
             ((S + "BedrollHay01STATIC", 0.0), -30, 110, 1.5708), ("LOOSE", -30, 170, 0.0), ("CONTAINER", -160, -130, 0.0)),
    "shrine": (("SHRINE", 0, 0, 0.0), ("LOOSE", 70, 0, 0.0), ("CONTAINER", -70, 100, 0.0), ("boulder", -60, -120, 0.0)),
    "altar": (((K + "AYLDAltar01", 0.0), 0, 0, 0.0), ("LOOSE", 80, 0, 0.0), ("boulder", -70, 110, 0.0),
              ("understorey", 30, -110, 0.0)),
    "nest": (((K + "ArgonianEggNest01", 0.0), 0, 0, 0.0), ((K + "BoneArgTailStatic", 0.0), -70, 80, 0.8),
             ("LOOSE", 0, 0, 0.0), ("boulder", 90, -90, 0.0)),
    "bones": (((K + "BoneLeviathanRibs02", 0.0), 0, 0, 0.0), ((K + "BoneLeviathanSkull", 0.0), 220, 0, 0.0),
              ("LOOSE", 0, 0, 0.0), ("CONTAINER", -60, 0, 0.0)),
    "plant": (("PLANT", 0, 0, 0.0), ("understorey", -60, 90, 0.0), ("boulder", -100, -60, 0.0)),
}
# (clear radius round the spot, steepest ground) a staging needs
STAGE_ROOM = {"camp": (320.0, 12.0), "bones": (320.0, 12.0), "shrine": (180.0, 12.0), "altar": (160.0, 12.0),
              "skeleton": (130.0, MAX_SLOPE), "nest": (140.0, MAX_SLOPE), "plant": (200.0, 25.0)}


def piece(r: dict, base: str, x: float, y: float, z: float, rz: float, cls: str, ident: str, taken: set) -> dict:
    return dict(base=base, x=round(x, 1), y=round(y, 1), z=round(z, 1), rx=0.0, ry=0.0, rz=rz, scale=1.0, cls=cls,
                cache=r["id"], cell=[math.floor(x / CELL), math.floor(y / CELL)], fid=fid_of(ident, taken))


def in_world(W, f: dict) -> bool:
    """The landmark and its two radii lie on this world's grid."""
    r, c = W.rc(f["x"], f["y"])
    m = 2 * f["r"] * UPM / 128.0 + 2
    return m <= r < W.H - m and m <= c < W.W - m


def flora_near(out: Path, cys: set) -> list[dict]:
    rows = []
    for cy in sorted(cys):
        p = out / "refs/flora" / f"cy{cy:+04d}.jsonl"
        if p.exists():
            rows += [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return rows


def plan(out: Path = OUT) -> tuple[list[dict], list[str]]:
    """(refs, refused): each row's container and cover, seated."""
    import numpy as np
    from tools.newworld.place.place import World
    from tools.newworld.signposts import footprints, inside
    W = World()
    fp = footprints()
    forms = {f["id"]: f for f in jsonl(FORMS)}
    places = {p["id"]: p for p in jsonl(DB / "place.jsonl")}
    rows = jsonl(ROWS)
    cys = {math.floor(forms[r["landmark"]]["y"] / CELL) + d for r in rows for d in (-1, 0, 1)}
    flora = flora_near(out, cys)
    fxy = np.array([[f["x"], f["y"]] for f in flora]) if flora else np.zeros((0, 2))
    taken: set = set()
    refs, refused = [], []

    def g(x, y):
        return float(W.ground(x, y))

    def slope(x, y):
        dz = max(abs(g(x + HALF, y) - g(x - HALF, y)), abs(g(x, y + HALF) - g(x, y - HALF)))
        return math.degrees(math.atan2(dz, 2 * HALF))

    def free(x, y, r):
        return not len(fxy) or float(np.min(np.hypot(fxy[:, 0] - x, fxy[:, 1] - y))) > r

    def nearest(x, y, cls):
        best = None
        for f in flora:
            if f.get("cls") == cls:
                d = math.hypot(f["x"] - x, f["y"] - y)
                if best is None or d < best[0]:
                    best = (d, f)
        return best[1] if best else None

    for r in rows:
        f = forms[r["landmark"]]
        if not in_world(W, f):
            continue                      # the small test world holds one block of the province
        p = places[r["near"]]
        away = math.atan2(f["y"] - p["world_y"], f["x"] - p["world_x"])
        R = f["r"] * UPM
        need, flat = STAGE_ROOM.get(r["stage"], (CLEAR, MAX_SLOPE))
        fracs = (0.05, 0.15, 0.25, 0.35) if r.get("at") == "top" else (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8)
        spot = None
        for frac in fracs:
            for da in (0, 20, -20, 40, -40, 60, -60, 80, -80, 100, -100, 140, -140, 180):
                a = away + math.radians(da)
                x, y = f["x"] + frac * R * math.cos(a), f["y"] + frac * R * math.sin(a)
                if g(x, y) <= 0.05 * UPM or int(W.at("flags", x, y)) & 2 or inside(fp, x, y):
                    continue
                if slope(x, y) > flat or not free(x, y, need):
                    continue
                spot = (x, y, a)
                break
            if spot:
                break
        if not spot:
            refused.append(f"{r['id']}: no dry, gentle, free spot on {r['landmark']}")
            continue
        x, y, a = spot
        fwd, side = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        face = (math.pi / 2 - a) % (2 * math.pi)      # Skyrim's turn that sets a piece's front (+y) to bearing a
        loose = [k for k, n in r.get("loose", []) for _ in range(int(n))]
        li = 0
        for k, (what, df, ds, turn) in enumerate(STAGES_[r["stage"]]):
            px, py = x + df * fwd[0] + ds * side[0], y + df * fwd[1] + ds * side[1]
            rz = round((face + turn) % (2 * math.pi), 5)
            if what == "CONTAINER":
                if not r.get("container"):
                    continue
                z = min(g(px + dx, py + dy) for dx in (-HALF, HALF) for dy in (-HALF, HALF))   # every corner on the ground
                refs.append(dict(base="cache:" + r["id"], x=round(px, 1), y=round(py, 1), z=round(z, 1), rx=0.0, ry=0.0,
                                 rz=rz, scale=1.0, cls="cache", cache=r["id"], cell=[math.floor(px / CELL), math.floor(py / CELL)],
                                 ground=round(g(px, py), 1), fid=fid_of(r["id"], taken),
                                 **({"lock": LOCKS[r["lock"]]} if r.get("lock") else {})))
            elif what == "SHRINE":
                if r.get("shrine"):
                    refs.append(piece(r, r["shrine"], px, py, g(px, py), rz, "cache_shrine", f"{r['id']}/shrine", taken))
            elif what == "LOOSE":
                while li < len(loose):       # every loose find round this point, a hand apart
                    t = li * 2.39996
                    lx, ly = px + (25 + 18 * li) * math.cos(t), py + (25 + 18 * li) * math.sin(t)
                    refs.append(piece(r, loose[li], lx, ly, g(lx, ly) + 3.0, round((rz + t) % (2 * math.pi), 5),
                                      "cache_find", f"{r['id']}/find{li}", taken))
                    li += 1
            elif what == "PLANT":
                pl = r.get("plant") or {}
                for n in range(int(pl.get("n", 0))):
                    t = n * 2.39996
                    lx, ly = px + (60 + 40 * n) * math.cos(t), py + (60 + 40 * n) * math.sin(t)
                    if g(lx, ly) <= 0.05 * UPM:
                        continue
                    refs.append(piece(r, pl["base"], lx, ly, g(lx, ly), round(t % (2 * math.pi), 5), "cache_plant",
                                      f"{r['id']}/plant{n}", taken))
            elif what in ("boulder", "understorey"):
                src = nearest(x, y, what)
                if src is None:
                    refused.append(f"{r['id']}: no {what} of the base near {r['landmark']}")
                    continue
                ext = max(abs(v) for v in (src.get("obnd") or [0] * 6)) * float(src.get("scale", 1.0))
                if what == "boulder":                 # its own reach clear of the find
                    d = math.hypot(df, ds) or 1.0
                    px, py = px + ext * 0.6 * (px - x) / d, py + ext * 0.6 * (py - y) / d
                sink = g(src["x"], src["y"]) - src["z"]      # as deep as the base's own one of its kind
                refs.append(dict(piece(r, src["base"], px, py, g(px, py) - sink, round((src.get("rz", 0.0) + k * 1.9) % (2 * math.pi), 5),
                                       "cache_cover", f"{r['id']}/cover{k}", taken), scale=src.get("scale", 1.0)))
            else:
                base, sink = what
                refs.append(piece(r, base, px, py, g(px, py) - sink, rz, "cache_stage", f"{r['id']}/stage{k}", taken))
    for r in rows:
        if r.get("dress") and in_world(W, forms[r["landmark"]]):
            refs += dress(r, forms[r["landmark"]], flora, g, slope, free, W, taken)
    return refs, refused


DRESS_CLASSES = ("canopy_tree", "understorey", "fern", "herb")


def dress(r: dict, f: dict, flora: list[dict], g, slope, free, W, taken: set) -> list[dict]:
    """A landmark's bare top covered as its neighbours are (a row's `dress`): the plants of the ring from one to two
    radii out, counted by class, laid on the top at the ring's own density, each a base the ring grows, seated as the
    ring's own one of that base is; never on water, a place's pad, a slope over 30 degrees or within CLEAR of a thing."""
    R = f["r"] * UPM
    ring = [t for t in flora if t.get("cls") in DRESS_CLASSES and R <= math.hypot(t["x"] - f["x"], t["y"] - f["y"]) <= 2 * R]
    top = [t for t in flora if t.get("cls") in DRESS_CLASSES and math.hypot(t["x"] - f["x"], t["y"] - f["y"]) < R]
    want = int(round(len(ring) / 3.0)) - len(top)       # the ring's area is three times the top's
    out = []
    if want <= 0 or not ring:
        return out
    h = hashlib.sha256(r["id"].encode()).digest()
    placed: list[tuple[float, float]] = []
    k = 0
    for i in range(want * 12):
        if len(out) >= want:
            break
        u = int.from_bytes(hashlib.sha256(h + i.to_bytes(4, "little")).digest()[:8], "little")
        a, rad = (u & 0xFFFF) / 65536 * 2 * math.pi, math.sqrt(((u >> 16) & 0xFFFF) / 65536) * R * 0.9
        x, y = f["x"] + rad * math.cos(a), f["y"] + rad * math.sin(a)
        if g(x, y) <= 0.05 * UPM or int(W.at("flags", x, y)) & 2 or slope(x, y) > 30 or not free(x, y, CLEAR):
            continue
        if any(math.hypot(x - px, y - py) < 2 * CLEAR for px, py in placed):
            continue
        src = ring[(u >> 32) % len(ring)]
        sink = g(src["x"], src["y"]) - src["z"]
        out.append(dict(base=src["base"], x=round(x, 1), y=round(y, 1), z=round(g(x, y) - sink, 1), rx=0.0, ry=0.0,
                        rz=round(((u >> 40) & 0xFFFF) / 65536 * 2 * math.pi, 5), scale=src.get("scale", 1.0),
                        cls="cache_dress", cache=r["id"], cell=[math.floor(x / CELL), math.floor(y / CELL)],
                        fid=fid_of(f"{r['id']}/dress{k}", taken)))
        placed.append((x, y))
        k += 1
    return out


def bases(rows: list[dict]) -> list[dict]:
    """The writer's records: each unique find (a named copy of an item, a note with its text), each container of ours."""
    out = []
    for r in rows:
        for u in r.get("uniques", []):
            it = {"from": u["frm"], "edid": "ANW_Find_" + "".join(w.capitalize() for w in u["id"].split("-")),
                  "name": u["name"], "value": int(u["value"])}
            if u.get("text"):
                it["text"] = u["text"]
            out.append({"ref": "uniq:" + u["id"], "item": it})
    for r in rows:
        if not r.get("container"):
            continue
        items = [list(i) for i in r["items"]] + ([[GOLD, r["gold"]]] if r.get("gold") else [])
        edid = "ANW_Cache_" + "".join(w.capitalize() for w in r["landmark"].replace(".", "-").split("-"))
        out.append({"ref": "cache:" + r["id"], "container": {"from": r["container"], "edid": edid, "name": r["name"],
                                                             "items": items}})
    return out


def give_models(refs: list[dict], rows: list[dict]) -> list[str]:
    """Each reference's mesh as the navmesh reads it (tools/navmesh/placed.read_shard): a loose find moves and cuts no
    navmesh, as Skyrim's items do not (placed.SOLID leaves items out), so it is meshless to it; a container of ours has
    its source container's mesh; every other piece its record's. Returns the bases no plugin gives a mesh."""
    import os
    from tools.navmesh import meshes, placed as PL

    def game_data() -> Path:       # where the game's own plugins and archives are (tools/navmesh/__main__.game_data)
        root = os.environ.get("ARGONIA_GAME_ROOT")
        return Path(root) / "Data" if root else Path.home() / "games" / "skyrimse" / "Data"
    meshes.PROFILE = "NewWorld"      # the new world's card: its mods' meshes, as the navmesh and the game read them
    src = {"cache:" + r["id"]: r["container"] for r in rows if r.get("container")}
    names = {src.get(x["base"], x["base"]) for x in refs if x["cls"] != "cache_find"}
    got = PL.models_by_edid(game_data(), names)
    res = meshes.shared(game_data())
    readable = {m: res.read(m) is not None for m in set(got.values())}
    missing = set()
    for x in refs:
        m = got.get(src.get(x["base"], x["base"]))
        if x["cls"] == "cache_find":
            x["model"] = PL.NO_MESH
        elif m and readable.get(m):
            x["model"] = m
        else:
            missing.add(x["base"])      # no mesh the game can draw: never laid as it would stand
    refs[:] = [x for x in refs if x["base"] not in missing]
    return sorted(missing)


def run(out: Path = OUT) -> dict:
    refs, refused = plan(out)
    refused += [f"{b}: no plugin gives it a mesh (the navmesh could not read it)" for b in give_models(refs, jsonl(ROWS))]
    d = out / "refs/caches"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("cy*.jsonl"):
        old.unlink()
    by: dict[int, list[str]] = defaultdict(list)
    for r in refs:
        by[math.floor(r["y"] / CELL)].append(json.dumps(r, separators=(",", ":")))
    h = hashlib.sha256()
    for cy in sorted(by):
        txt = "\n".join(by[cy]) + "\n"
        h.update(txt.encode())
        (d / f"cy{cy:+04d}.jsonl").write_text(txt, encoding="utf-8")
    (d / "bases.json").write_text(json.dumps({"schema": 1, "bases": bases(jsonl(ROWS))}, indent=1), encoding="utf-8")
    man = {"caches": sum(r["cls"] == "cache" for r in refs), "cover": sum(r["cls"] == "cache_cover" for r in refs),
           "dress": sum(r["cls"] == "cache_dress" for r in refs),
           "refused": refused, "shard_sha256": h.hexdigest()[:16]}
    (d / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    print(f"caches: {man['caches']} rewards, {man['cover']} cover pieces, {len(refused)} refused")
    for x in refused:
        print("  refused:", x)
    return man


KINDS = {"container", "body", "camp", "shrine", "nest", "plant"}


def row_faults(rows: list[dict], values: dict) -> list[str]:
    """The rows against the design: a known landmark once, a kind and a staging of the design, a marsh container
    where there is one, goods that exist, are not Nordic and fit the band's tier (value, a unique at its own value,
    and gold), a lock no harder than the tier's, a line a player can tell, no more than half the finds plain
    containers and no staging used for more than a quarter of them."""
    from collections import Counter
    sc = json.loads(SCALE.read_text())
    tiers = {t["id"]: t for t in sc["tiers"]}
    forms = {f["id"] for f in jsonl(FORMS)}
    out, seen = [], set()
    for r in rows:
        t = tiers[sc["danger_tier"][r["band"]]]
        if r["landmark"] not in forms or r["landmark"] in seen:
            out.append(f"{r['id']}: landmark {r['landmark']} unknown or given twice")
        seen.add(r["landmark"])
        if r.get("kind") not in KINDS or r.get("stage") not in STAGES_:
            out.append(f"{r['id']}: kind {r.get('kind')} or staging {r.get('stage')} is not one of the design's")
        if r.get("container") and r["container"] not in CONTAINERS:
            out.append(f"{r['id']}: container {r['container']} is not one of the marsh's")
        if not (r.get("tell") or "").strip():
            out.append(f"{r['id']}: no line a player could tell a friend")
        uv = {"uniq:" + u["id"]: int(u["value"]) for u in r.get("uniques", [])}
        for u in r.get("uniques", []):
            if u["frm"] not in values:
                out.append(f"{r['id']}: unique {u['id']} copies {u['frm']}, in no plugin read")
        v = 0
        for k, n in list(r.get("items", [])) + list(r.get("loose", [])):
            if k in uv:
                v += uv[k] * n
                continue
            if k not in values:
                out.append(f"{r['id']}: {k} is in no plugin read")
                continue
            if any(w in k.lower() for w in NORDIC):
                out.append(f"{r['id']}: {k} is Nordic")
            v += values[k] * n
        if v > t["value_max"]:
            out.append(f"{r['id']}: goods worth {v}, over {t['id']}'s {t['value_max']} for band {r['band']}")
        if r.get("gold") and not t["gold"][0] <= r["gold"] <= t["gold"][1]:
            out.append(f"{r['id']}: {r.get('gold')} gold, outside {t['id']}'s {t['gold']}")
        if r.get("lock") and LOCKS[r["lock"]] > sc["lock_level"][t["lock"]]:
            out.append(f"{r['id']}: lock {r['lock']} past {t['id']}'s {t['lock']}")
    kinds, stages = Counter(r.get("kind") for r in rows), Counter(r.get("stage") for r in rows)
    if len(rows) >= 8 and kinds["container"] > len(rows) / 2:
        out.append(f"{kinds['container']} of {len(rows)} finds are plain containers")
    for st, n in stages.items():
        if len(rows) >= 8 and n > len(rows) / 4:
            out.append(f"staging {st} used for {n} of {len(rows)} finds")
    return out


def item_values(rows: list[dict]) -> dict:
    from tools.places.stock.records import Records
    keys = [k for r in rows for k, _ in list(r.get("items", [])) + list(r.get("loose", [])) if not k.startswith("uniq:")]
    keys += [u["frm"] for r in rows for u in r.get("uniques", [])]
    plugins = sorted({k.split(":", 1)[0] for k in keys},
                     key=lambda p: (not p.endswith(".esm"), p != "Skyrim.esm", p))
    rec = Records.load(["Skyrim.esm", "Update.esm", *[p for p in plugins if p not in ("Skyrim.esm", "Update.esm")]])
    by_edid = {f"{k.split(':', 1)[0]}:{r.edid}": k for k, r in rec.raw.items() if r.edid}
    out = {}
    for k in keys:
        it = rec.item(by_edid[k]) if k in by_edid else None
        if it:
            out[k] = int(it.get("value") or 0)
    return out


def check(out: Path = OUT) -> int:
    rows = jsonl(ROWS)
    faults = row_faults(rows, item_values(rows))
    d = out / "refs/caches"
    refs = [json.loads(ln) for p in sorted(d.glob("cy*.jsonl")) for ln in p.read_text().splitlines() if ln.strip()]
    man = json.loads((d / "manifest.json").read_text())
    got = {r["cache"] for r in refs}
    from tools.newworld.place.place import World
    W = World()
    forms = {f["id"]: f for f in jsonl(FORMS)}
    for r in rows:
        if r["id"] not in got and in_world(W, forms[r["landmark"]]):
            faults.append(f"{r['id']}: not laid ({'; '.join(x for x in man['refused'] if x.startswith(r['id'])) or 'no line'})")
    for r in refs:
        if r["cls"] == "cache" and not -25.0 <= r["z"] - float(W.ground(r["x"], r["y"])) <= 10.0:
            faults.append(f"{r['cache']}: seated {r['z'] - float(W.ground(r['x'], r['y'])):.0f} units from the ground (Skyrim's -21 cm to +6 cm)")
    for r in refs:
        if not r.get("model"):
            faults.append(f"{r['cache']}: {r['base']} has no mesh the navmesh and the game can read")
    if len({r["fid"] for r in refs}) != len(refs):
        faults.append("two references share a form id")
    for x in faults:
        print("FAIL", x)
    print(f"caches check: {len(rows)} rows, {len(got)} laid, {len(faults)} faults")
    return 1 if faults else 0


def readback(out: Path = OUT) -> int:
    """The world file holds every reward as laid: each container a record of ours with the row's goods (and gold),
    each placed where its shard line says, with its lock; every cover and dress piece at its form id."""
    import struct
    from tools.argonia_world import esm
    rows = {r["id"]: r for r in jsonl(ROWS)}
    d = out / "refs/caches"
    refs = {int(r["fid"], 16): r for p in sorted(d.glob("cy*.jsonl")) for ln in p.read_text().splitlines() if ln.strip()
            for r in [json.loads(ln)]}
    edid_of = {b["ref"]: b["container"]["edid"] for b in json.loads((d / "bases.json").read_text())["bases"]}
    pl = esm.Plugin.stream(out / "ArgoniaNewWorld.esm", {"CONT", "WRLD", "WEAP", "ARMO", "BOOK", "MISC"})
    conts, seen, faults = {}, {}, []
    finds = {b["item"]["edid"]: b["item"] for b in json.loads((d / "bases.json").read_text())["bases"] if "item" in b}
    found = {}
    for rec in pl.records():
        if rec.sig in ("WEAP", "ARMO", "BOOK", "MISC") and rec.edid in finds:
            found[rec.edid] = (rec.zstr("FULL"), rec.sub("EITM") is not None)
            continue
        if rec.sig == "CONT" and (rec.edid or "").startswith("ANW_Cache_"):
            conts[rec.formid & 0xFFFFFF] = (rec.edid, len(rec.all("CNTO")))
        elif rec.sig == "REFR" and (rec.formid & 0xFFFFFF) in refs:
            x, y, z = struct.unpack_from("<3f", rec.sub("DATA"))
            name = struct.unpack_from("<I", rec.sub("NAME"))[0]
            xloc = rec.sub("XLOC")
            seen[rec.formid & 0xFFFFFF] = (x, y, z, name & 0xFFFFFF, xloc[0] if xloc else None)
    by_edid = {e: (fid, n) for fid, (e, n) in conts.items()}
    for fid, r in refs.items():
        got = seen.get(fid)
        if not got:
            faults.append(f"{r['cache']}: {r['cls']} {fid:06X} not in the world file")
            continue
        if max(abs(got[0] - r["x"]), abs(got[1] - r["y"]), abs(got[2] - r["z"])) > 1.0:
            faults.append(f"{r['cache']}: {r['cls']} {fid:06X} at {got[:3]}, laid at {(r['x'], r['y'], r['z'])}")
        if r["cls"] == "cache":
            row = rows[r["cache"]]
            e = edid_of[r["base"]]
            want = len(row["items"]) + (1 if row.get("gold") else 0)
            if e not in by_edid or by_edid[e][1] != want or got[3] != by_edid[e][0]:
                faults.append(f"{r['cache']}: its container {e} missing, holding {by_edid.get(e, (0, 0))[1]} of {want} goods, or not its base")
            if (r.get("lock") or None) != got[4]:
                faults.append(f"{r['cache']}: lock {got[4]}, want {r.get('lock')}")
    for e, it in finds.items():
        got = found.get(e)
        if not got or got[0] != it["name"]:
            faults.append(f"named find {e}: {'missing' if not got else 'named ' + repr(got[0])}, want {it['name']!r}")
    print(f"named finds: {len(found)} of {len(finds)} in the world file, {sum(1 for v in found.values() if v[1])} enchanted")
    for x in faults:
        print("FAIL", x)
    print(f"caches readback: {sum(r['cls'] == 'cache' for r in refs.values())} rewards, {len(seen)} of {len(refs)} "
          f"references and {len(conts)} containers in the world file, {len(faults)} faults")
    return 1 if faults else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("plan", "run", "check", "readback"))
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        refs, refused = plan(a.out)
        for r in refs:
            if r["cls"] == "cache":
                print(r["cache"], r["x"], r["y"], r["z"], r.get("lock", ""))
        for x in refused:
            print("refused:", x)
        return 0
    if a.cmd == "run":
        run(a.out)
        return 0
    return readback(a.out) if a.cmd == "readback" else check(a.out)


if __name__ == "__main__":
    sys.exit(main())
