"""The world's plants as a fixed base with local patches (the skill world-build, section "The fixed base").

The placement the `place` stage made (out/newworld/plugin/placed/flora) is pinned with the ground and never placed
again unless the owner asks. A change of the placement rules reaches the world only through a row of
newworld/sources/flora_patches.jsonl naming the cells it re-places; this stage writes the patched placement
(out/newworld/plugin/patch/flora), which the edits stage reads:

- every file of the base copied byte for byte, except the shard rows that hold a patched cell;
- in a patched cell, the base's road dressing kept and its natural things placed again by today's rules (each
  stratum and thing on a stream of its own, place.stream), seated as the place stage seats them, with the base's
  density factors; a thing the rules put where the base had it keeps its identity and form id, a new one takes the
  first free form id its identity names, outside every id the base or the patch holds.

    python3 -m tools.newworld.place patch plan     # per cell: kept, added, removed; nothing written
    python3 -m tools.newworld.place patch apply    # prints the plan, then writes the patched placement
    python3 -m tools.newworld.place patch check    # unpatched rows byte for byte the base's; ids given once
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.newworld.place import openpad, place as P

PATCHES = P.REPO / "newworld/sources/flora_patches.jsonl"
PATCHED = P.OUT / "plugin/patch/flora"
CELL_CACHE = P.OUT / "cache/flora-patch-cells"  # one file a patched cell, named by the digest of all it reads (cell_key)
FENCE_ALONG_MIN = 0.9   # measured: 94.8% once turned; the rest are run ends whose nearest piece is across the road


def rows(path: Path | None = None) -> list[dict]:
    p = Path(path or PATCHES)
    if not p.exists():
        return []
    out = []
    for n, ln in enumerate(p.read_text().splitlines(), 1):
        if not ln.strip():
            continue
        r = json.loads(ln)
        if r.get("cells") == "relief":     # the relief layer's changed cells while it is on (relief_read.cells)
            from tools.newworld.world import relief_read
            r["cells"] = [list(c) for c in relief_read.cells(P.OUT)]
            if not r["cells"]:
                continue
        if not r.get("cells") or not r.get("why") or not r.get("by"):
            raise SystemExit(f"{p.name} row {n}: a patch names its cells, why and by whom")
        out.append(r)
    return out


def cells(path: Path | None = None) -> set[tuple[int, int]]:
    """The cells whose natural things are placed again (rows without an op)."""
    return {(int(c[0]), int(c[1])) for r in rows(path) if not r.get("op") for c in r["cells"]}


def fence_cells(path: Path | None = None) -> set[tuple[int, int]]:
    """The cells whose road fences are turned to today's rule (rows with op `road-fence-turn`): the base laid each
    piece's +x across the road (rz = pi/2 - yaw); today's rule lays it along (place.fence_rz, rz = -yaw)."""
    return {(int(c[0]), int(c[1])) for r in rows(path) if r.get("op") == "road-fence-turn" for c in r["cells"]}


VERGE_CLS = ("road_shrub", "road_flower")


def verge_cells(path: Path | None = None) -> set[tuple[int, int]]:
    """The cells whose road runs gain the verge's plants (rows with op `road-verge`, place.verge_dressing)."""
    return {(int(c[0]), int(c[1])) for r in rows(path) if r.get("op") == "road-verge" for c in r["cells"]}


def seat_one(r: dict) -> dict | None:
    """Step 7 for one road dressing or verge plant: seated from its own mesh by its base's natural class (an
    understorey shrub by its trunk's foot ring, a boulder by its underside, as the world's own things and the read-back
    judge them), the road's walking width kept clear; None when no pose seats it on this ground. A base without a
    measured mesh is returned as it is."""
    from tools.newworld.place import audit
    if P._PROF is None:
        P._PROF = audit.Profiles()
    rec = P._P.rec.get(r["base"])
    prof = P._PROF(r.get("model") or rec["model"])
    kind = P._P.class_of.get(r["db"])
    if prof is None or kind is None:
        return r

    def clear(z, rot):   # a base outside the palette (the road's own dressing) keeps the spot the road gave it
        return rec is None or P.road_shortfall(P._W, P._P, P._R, {"base": r["base"], "pos": [r["pos"][0], r["pos"][1], z],
                                                                  "rot": rot, "scale": r["scale"]}) <= 0
    got = audit.seat(prof, kind, r["pos"], r["rot"], r["scale"], audit.world_ground(P._W), ok=clear)
    if got is None:
        return None
    r["pos"] = [r["pos"][0], r["pos"][1], round(got[0], 1)]
    r["rot"] = [round(float(a), 5) for a in got[1]]
    if audit.measure_of(kind, prof) == "low":
        r["seated"] = True
    return r


def seat_verge(refs: list[dict]) -> list[dict]:
    """The verge's plants seated by step 7 (seat_one); a plant no pose seats is dropped."""
    return [r for r in map(seat_one, refs) if r is not None]


def verge_seat_faults(out: Path, limit: int = 5) -> list[str]:
    """The verge's plants judged as the read-back judges them: each by its base's natural class from its own mesh on
    the lower triangulation (audit.judge); every fault class is a fault here."""
    from tools.newworld.place import audit
    prof = ground = None
    bad = []
    for g in sorted(out.glob("cy*.jsonl")):
        for ln in g.read_text().splitlines():
            if not ln or '"road_shrub"' not in ln and '"road_flower"' not in ln:
                continue
            if prof is None:  # the world is read only where the patch holds verge plants
                P._init()
                prof, ground = audit.Profiles(), audit.world_ground(P._W)
            o = json.loads(ln)
            pr = prof(o["model"]) if o.get("model") else None
            if pr is None:
                continue
            for f in audit.faults(audit.judge(pr, P._P.class_of[o["db"]], o["pos"], o["rot"], o["scale"], ground)):
                bad.append(f"{g.name}: verge plant {o['id']} {f}")
    return bad[:limit] + ([f"... {len(bad)} verge plants unseated in all"] if len(bad) > limit else [])


def verge_rows(base: Path, out: Path, cells: set, taken: set, log=print) -> dict[int, list[str]]:
    """{cy: new shard lines}: the verge's plants of the cells, from the bases the cell's own natural things use, 1 m
    from anything the cell already holds, clear of its fences and the world's signposts."""
    from scipy.spatial import cKDTree
    import numpy as np
    P._init()
    local, have, keep = defaultdict(lambda: defaultdict(set)), defaultdict(list), []
    near = {(c[0] + dx, c[1] + dy): c for c in cells for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    for cy in sorted({c[1] for c in near}):
        for ln in base_rows(out, cy):
            o = json.loads(ln)
            c = tuple(o["cell"])
            if c in cells:
                have[c].append(o["pos"][:2])
            if c in near and "\\trees\\" not in o.get("model", "").lower():
                # the bases the cell and its neighbours grow, never a tree (the verge keeps trees back)
                for k in (c, *[(c[0] + dx, c[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]):
                    if k in cells:
                        local[k][o["cls"]].add(o["db"])
            if o["cls"] == "road_fence":
                keep.append(("road_fence", o["pos"][0], o["pos"][1]))
    for f in (P.OUT / "plugin/refs/signs").glob("cy*.jsonl"):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                keep.append((o["cls"], o["x"], o["y"]))
    refs = seat_verge(P.verge_dressing(P._W, P._P, P._R, cells, local, keep))
    trees = {c: cKDTree(np.array(v)) for c, v in have.items() if v}
    new = defaultdict(list)
    n = 0
    for r in refs:
        c = tuple(r["cell"])
        if c not in cells or (c in trees and trees[c].query(r["pos"][:2])[0] < P.MIN_SPACING_M * P.UPM):
            continue
        r.pop("_r", None)
        r["id"] = P.ident(r["base"], r["pos"][0], r["pos"][1], r["cell"]) + "/verge"
        r["fid"] = f"{free_fid(r['id'], taken):06X}"
        new[c[1]].append(P.shard_line(r, P._P.rec[r["base"]]))
        n += 1
    log(f"flora patch: {n} verge plants along the roads of {len(cells)} cells")
    return new


def ride(ln: str, lift, risen: set) -> str | None:
    """A base road dressing's shard line in a cell the relief raises, carried onto the new ground: lifted by the
    ground's rise at its spot, then seated again from its own mesh on the new slope (seat_one), or None when no pose
    seats it there (a lift alone leaves a boulder's rim hollow on a slope the base ground did not have). The verge's
    plants are laid by this stage on the ground as it is, so they stand as laid."""
    o = json.loads(ln)
    if tuple(o["cell"]) not in risen or not o["cls"].startswith("road_") or o["id"].endswith("/verge"):
        return ln
    o["pos"][2] = round(o["pos"][2] + lift(o["pos"][0], o["pos"][1]), 3)
    if o["cls"] != "road_fence":   # a fence is set along its road, its posts sunk by the road's rule
        P._init()
        if seat_one(o) is None:
            return None
    o["z"], o["rx"], o["ry"], o["rz"] = o["pos"][2], *o["rot"]
    return json.dumps(o, separators=(",", ":"))


def turn_fence(ln: str) -> str:
    """A base road fence's shard line with its z turn moved a quarter turn back: pi/2 - yaw becomes -yaw."""
    o = json.loads(ln)
    rz = round((o["rot"][2] - math.pi / 2) % (2 * math.pi), 5)
    o["rot"] = [o["rot"][0], o["rot"][1], rz]
    o["rz"] = rz
    return json.dumps(o, separators=(",", ":"))


def fence_alignment(out: Path) -> tuple[int, float]:
    """(road fences, share whose +x lies within 25 degrees of the line to its nearest fence): a fence run reads
    as one fence only when its pieces lie end to end."""
    import numpy as np
    from scipy.spatial import cKDTree
    fs = [json.loads(ln) for g in Path(out).glob("cy*.jsonl") for ln in g.read_text().splitlines()
          if ln and '"road_fence"' in ln]
    if len(fs) < 2:
        return len(fs), 1.0
    xy = np.array([o["pos"][:2] for o in fs], float)
    _, j = cKDTree(xy).query(xy, 2)
    v = xy[j[:, 1]] - xy
    v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
    rz = np.array([o["rot"][2] for o in fs], float)
    along = np.abs(v[:, 0] * np.cos(rz) - v[:, 1] * np.sin(rz))   # Skyrim's z turn is clockwise: +x -> (cos, -sin)
    return len(fs), float((along >= math.cos(math.radians(25))).mean())


def shard(cy: int) -> str:
    return f"cy{cy:+04d}.jsonl"


def base_rows(base: Path, cy: int) -> list[str]:
    f = base / shard(cy)
    return [ln for ln in f.read_text().splitlines() if ln] if f.exists() else []


def internal(o: dict) -> dict:
    """A shard row as the placer's own record (the road dressing a cell's natural things are placed after)."""
    return {"base": o["key"], "pos": list(o["pos"]), "rot": list(o["rot"]), "scale": o["scale"], "cls": o["cls"],
            "db": o["db"], "cell": list(o["cell"]), "id": o["id"], "fid": o["fid"],
            "_r": 0.0, **({"seated": True} if o.get("seated") else {})}


def replace(cx: int, cy: int, pre: list[dict], factor: dict) -> list[dict]:
    """The natural things of one cell placed by today's rules and seated (None-free)."""
    P._FACTOR = factor
    P._init()
    refs, _ = P.place_cell(cx, cy, pre)
    for r in refs:
        r["id"] = P.ident(r["base"], r["pos"][0], r["pos"][1], r["cell"])
    _, out, _ = P._seat_row((cy, [(cx, refs)]))
    return [r for r in out[0][1] if r is not None]


def free_fid(ident: str, taken: set[int]) -> int:
    """The first free form id the identity's digest names (place.form_ids' slot), outside the navmesh's hole."""
    n = P.FID_LAST - P.FID_FIRST + 1
    h0, h1 = P.FID_HOLE[0] - P.FID_FIRST, P.FID_HOLE[1] - P.FID_FIRST
    s = int.from_bytes(hashlib.sha256(ident.encode()).digest()[:8], "big") % n
    while P.FID_FIRST + s in taken or h0 <= s <= h1:
        s = (s + 1) % n
    taken.add(P.FID_FIRST + s)
    return P.FID_FIRST + s


CELL_READS_SKIP = ("src:newworld/sources/flora_patches.jsonl",                   # the cell's own rows, below
                   "out:newworld/plugin/land/manifest.json#key", "out:newworld/landcover/key.txt",  # the ground: windowed, below
                   "out:newworld/terrain/build.json#id,sha256",
                   "out:newworld/plugin/placed/flora/manifest.json#key,shard_sha256",  # the base: the cell's own rows, below
                   # the relief read's record: its key moves with every input of the relief (the place table among
                   # them) though the heights may not; the heights and layers it gives are the cell's window, below
                   "out:newworld/relief/read/done.json#content,off")
WINDOW = 2 * P.CELL   # the ground a cell's placing reads past its edge (a thing's seat, its spacing, a stream's bank)
GROUND = ("habitat", "region", "kind", "shore", "run", "road", "roadcls", "canopy", "slope", "flags")
# read of the installed mods and the code that opens them only as what the placing takes of each plant it may lay: its
# record, its model's bytes and its collision (palette_key). A mod that touches no plant of ours, or an edit to the
# navmesh's readers that reads every plant's collision as before, leaves every cell as it is
AS_PALETTE = ("laid:NewWorld", "src:tools/navmesh/esm.py", "src:tools/navmesh/meshes.py", "src:tools/navmesh/bsa.py",
              "src:tools/navmesh/nif.py", "src:tools/navmesh/solid.py", "src:tools/navmesh/pose.py", "src:tools/navmesh/params.py",
              "src:tools/navmesh/inputs.py", "src:tools/newworld/place/patch.py", "src:tools/newworld/place/openpad.py",
              "src:tools/newworld/place/__main__.py")
AS_ROADS = ("db:road", "db:road_vertex", "db:road_node", "db:road_class")   # the roads within reach of the cell: roads_near
_KEYED: dict = {}


def palette_key() -> str:
    """The plants as this machine gives them to the placer, and the code between them and a cell's things: each base's
    record, whether it may be laid, its model's bytes and its collision; the pose code and the numbers it uses; this
    file's own part of a cell's placing."""
    import inspect
    from tools.navmesh import inputs, params
    from tools.newworld import codekey
    if "palette" not in _KEYED or _KEYED["palette"][0] is not P._P:
        h, pal = hashlib.sha256(), P._P
        for k in sorted(pal.rec):
            rec = {n: v for n, v in pal.rec[k].items() if n != "path"}
            h.update(json.dumps([k, rec], sort_keys=True).encode())
            if rec.get("model"):
                h.update(hashlib.sha256(pal.resolver.read(rec["model"]) or b"").digest())
                c = pal.collision(k)
                h.update(b"none" if c is None else np.ascontiguousarray(c).tobytes())
        h.update(json.dumps([sorted(pal.usable), sorted(pal.dress_ok), params.CELL_SIZE, inputs.ROAD_HALF_UNITS]).encode())
        h.update(codekey.defs_code("tools.navmesh.pose", ("rotation", "world_tris", "blocked_columns")).encode())
        h.update("".join(inspect.getsource(f) for f in (replace, internal)).encode())
        _KEYED["palette"] = (pal, h.hexdigest())
    return _KEYED["palette"][1]


def common_key(recorded: dict | None = None) -> str:
    """What every patched cell's placing reads but the ground, the roads and its own rows: each read of the flora-patch
    stage (tools/newworld/rebuild.py) digested as the rebuild digests it, but those CELL_READS_SKIP and AS_ROADS name,
    which cell_key reads per cell, and AS_PALETTE, read as the plants they give (palette_key). With `recorded` (the
    record's inputs of a run made before the plants and roads were read so), the key that run used."""
    from tools.newworld import rebuild
    tree = rebuild.Tree(repo=P.REPO)
    st = tree.by_name["flora-patch"]
    h = hashlib.sha256()
    extra = set(st.check_reads) | {"commands", "checks"}
    specs = [k for k in recorded if k not in extra and not k.startswith("code:")] if recorded is not None else st.reads
    skip = CELL_READS_SKIP if recorded is not None else (*CELL_READS_SKIP, *AS_PALETTE, *AS_ROADS)
    for spec in specs:
        # the place table reaches the placing only through the road dressing (place.dressing: farms), which a patched
        # cell takes from the base (`pre`); a place's ground reaches it through the cell's own ground window
        if spec not in skip and spec not in (rebuild.PLACE_SPOT, rebuild.PLACE_MAP):
            h.update(f"{spec}={recorded[spec] if recorded is not None else tree.digest(spec)}\n".encode())
    W = P._W
    h.update(json.dumps([W.grid, W.build_id, W.ox, W.oy, list(W.h.shape)]).encode())
    if recorded is None:
        h.update(palette_key().encode())
    return h.hexdigest()


def spine(R) -> np.ndarray:
    """The roads' spines as the placer keeps clear of them (x, y, surface edge), in one order whatever the table's."""
    a = np.column_stack([R.pts, R.edge])
    return np.unique(np.round(a, 3), axis=0)


def roads_near(a: np.ndarray, cx: int, cy: int) -> bytes:
    """The road spines within WINDOW of a cell: a road is kept clear of within 60 m of its edge (P.Roads.clear) and a
    thing's own reach (P.road_shortfall), so one farther off reaches nothing the cell holds."""
    i, j = np.searchsorted(a[:, 0], (cx * P.CELL - WINDOW, (cx + 1) * P.CELL + WINDOW))
    b = a[i:j]
    return b[(b[:, 1] >= cy * P.CELL - WINDOW) & (b[:, 1] <= (cy + 1) * P.CELL + WINDOW)].tobytes()


def _roads() -> np.ndarray:
    if "roads" not in _KEYED or _KEYED["roads"][0] is not P._R:
        _KEYED["roads"] = (P._R, spine(P._R))
    return _KEYED["roads"][1]


def cell_key(common: str, cx: int, cy: int, here: list[dict], factor: dict, roads: bool = True) -> str:
    """One patched cell's inputs: the common key, its rows of the base, the habitat factors, the steep-cover row
    that names it, the ground (height and every landcover layer) under it and WINDOW round it, and the roads there
    (`roads` False: the key of a run that read the roads whole, in its common key)."""
    W = P._W
    h = hashlib.sha256(common.encode())
    h.update(json.dumps([cx, cy, sorted(json.dumps(o, sort_keys=True) for o in here), sorted(factor.items()),
                         P.STEEP_COVER[0] if P.STEEP_COVER and (cx, cy) in P.STEEP_COVER[1] else None]).encode())
    x0, y1 = cx * P.CELL - WINDOW, (cy + 1) * P.CELL + WINDOW
    r0, c0 = max(int((W.oy - y1) // P.SAMPLE), 0), max(int((x0 - W.ox) // P.SAMPLE), 0)
    n = int((P.CELL + 2 * WINDOW) // P.SAMPLE) + 2
    for a in (W.h, *(getattr(W, g) for g in GROUND)):
        h.update(np.ascontiguousarray(a[r0:r0 + n, c0:c0 + n]).tobytes())
    if roads:
        h.update(roads_near(_roads(), cx, cy))
    return h.hexdigest()[:32]


def holds(grid: dict, shape: tuple, cx: int, cy: int) -> bool:
    """Whether this world's ground holds the whole of cell (cx, cy): a patch row names the province's cells, and a
    smaller world (the small world's block) places only those it holds."""
    r0, c0 = (grid["cy_top"] - cy) * 32, (cx - grid["cx0"]) * 32
    return 0 <= r0 and r0 + 32 <= shape[0] and 0 <= c0 and c0 + 32 <= shape[1]


def plan(base: Path | None = None, patches: Path | None = None, log=print, cache: Path | None = None) -> dict:
    """Per patched cell, the base's natural things against today's rules: kept (same identity), added, removed."""
    base = Path(base or P.PLACED)
    want = sorted(cells(patches), key=lambda c: (-c[1], c[0]))
    turn = fence_cells(patches)
    if turn:
        log(f"flora patch: road fences turned along their road in {len(turn)} cells")
    if not want:
        if not turn:
            log("flora patch: no patched cells; the patched placement is the base, byte for byte")
        return {"cells": {}, "new": {}}
    man = json.loads((base / "manifest.json").read_text())
    factor = {i: d["factor"] for i, d in enumerate_habitats(man)}
    steep = [(float(r["steep_cover_deg"]), {(int(c[0]), int(c[1])) for c in r["cells"]})
             for r in rows(patches) if r.get("steep_cover_deg") and not r.get("op")]
    P.STEEP_COVER = steep[0] if steep else None
    per, new = {}, {}
    P._FACTOR = factor
    P._init()
    openpad.lift(P._W, P._P, rows(patches))
    held = [c for c in want if holds(P._W.grid, P._W.habitat.shape, *c)]
    if len(held) < len(want):
        log(f"flora patch: {len(want) - len(held)} patched cells lie outside this world's ground, left to the world "
            f"that holds them")
    want = held
    cache = Path(cache or CELL_CACHE)
    cache.mkdir(parents=True, exist_ok=True)
    common, used, hits = common_key(), set(), 0
    rows_of: dict[int, list[dict]] = {}
    for cx, cy in want:
        if cy not in rows_of:
            rows_of = {cy: [json.loads(ln) for ln in base_rows(base, cy)]}
        here = [o for o in rows_of[cy] if tuple(o["cell"]) == (cx, cy)]
        pre = [internal(o) for o in here if o["cls"].startswith("road_")]
        old = {o["id"] for o in here if not o["cls"].startswith("road_")}
        k = cell_key(common, cx, cy, here, factor)
        f = cache / f"{k}.json"
        used.add(f.name)
        cached = f.exists()
        if cached:
            got, hits = json.loads(f.read_text()), hits + 1
        else:
            got = replace(cx, cy, pre, factor)
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(got))
            tmp.replace(f)
        ids = {r["id"] for r in got}
        per[(cx, cy)] = {"base": len(old), "patched": len(got), "kept": len(old & ids), "added": len(ids - old),
                         "removed": len(old - ids)}
        new[(cx, cy)] = (pre, got)
        d = per[(cx, cy)]
        if cached:
            log(f"flora patch: cell {cx},{cy}: from the cache ({d['patched']} things, as placed when its inputs were the same)")
        else:
            log(f"flora patch: cell {cx},{cy}: placed by the rules: {d['base']} things -> {d['patched']}: {d['kept']} kept, "
                f"{d['added']} added, {d['removed']} removed")
    for old_f in cache.glob("*.json"):
        if old_f.name not in used:
            old_f.unlink()      # a cell whose inputs moved on: its old result is never read again
    log(f"flora patch: {len(per)} patched cells: {len(per) - hits} placed by the rules, {hits} taken from the cell cache "
        f"(unchanged in every input); every other cell is the base's")
    return {"cells": per, "new": new}


def count(base: Path | None = None, patches: Path | None = None, cache: Path | None = None) -> dict:
    """What `apply` would place by the rules now: the patched cells whose key has no result in the cell cache."""
    base, cache = Path(base or P.PLACED), Path(cache or CELL_CACHE)
    want = sorted(cells(patches), key=lambda c: (-c[1], c[0]))
    if not want:
        return {"redo": 0, "of": 0, "unit": "patched cells"}
    man = json.loads((base / "manifest.json").read_text())
    factor = {i: d["factor"] for i, d in enumerate_habitats(man)}
    steep = [(float(r["steep_cover_deg"]), {(int(c[0]), int(c[1])) for c in r["cells"]})
             for r in rows(patches) if r.get("steep_cover_deg") and not r.get("op")]
    P.STEEP_COVER = steep[0] if steep else None
    P._FACTOR = factor
    P._init()
    openpad.lift(P._W, P._P, rows(patches))
    common, rows_of, miss = common_key(), {}, 0
    for cx, cy in want:
        if cy not in rows_of:
            rows_of = {cy: [json.loads(ln) for ln in base_rows(base, cy)]}
        here = [o for o in rows_of[cy] if tuple(o["cell"]) == (cx, cy)]
        miss += not (cache / f"{cell_key(common, cx, cy, here, factor)}.json").exists()
    return {"redo": miss, "of": len(want), "unit": "patched cells placed by the rules (the rest from the cell cache)"}


def roads_at(head: str) -> np.ndarray | None:
    """The road spines of the tables as they stood at a commit; None when it is not to be read."""
    import subprocess
    got = {}
    for t in ("road_class", "road", "road_vertex"):
        r = subprocess.run(["git", "show", f"{head}:{(P.DB / f'{t}.jsonl').relative_to(P.REPO)}"], cwd=P.REPO, capture_output=True, text=True)
        if r.returncode:
            return None
        got[t] = [json.loads(ln) for ln in r.stdout.splitlines() if ln]
    was, P.jsonl = P.jsonl, got.__getitem__
    try:
        return spine(P.Roads())
    finally:
        P.jsonl = was


SAMPLE_CELLS = 200    # kept cells a move to new keys lays again by today's rules: one that comes out otherwise moves none


def migrate(recorded: dict, head: str | None = None, base: Path | None = None, patches: Path | None = None,
            cache: Path | None = None) -> dict:
    """The cell cache moved to today's keys from the keys of the stage's last run (`recorded`: its record's inputs,
    `head`: its commit), after the keys themselves were narrowed. A cell moves only when its result under the recorded
    key is kept, so its ground and its rows are that run's, and the roads near it are that commit's; and none moves
    unless SAMPLE_CELLS of them, spread over all, laid again by today's rules come out byte for byte as kept."""
    base, cache = Path(base or P.PLACED), Path(cache or CELL_CACHE)
    want = sorted(cells(patches), key=lambda c: (-c[1], c[0]))
    if not want or not cache.exists():
        return {"moved": 0, "of": len(want), "why": "no patched cells or no cache"}
    man = json.loads((base / "manifest.json").read_text())
    factor = {i: d["factor"] for i, d in enumerate_habitats(man)}
    steep = [(float(r["steep_cover_deg"]), {(int(c[0]), int(c[1])) for c in r["cells"]})
             for r in rows(patches) if r.get("steep_cover_deg") and not r.get("op")]
    P.STEEP_COVER = steep[0] if steep else None
    P._FACTOR = factor
    P._init()
    openpad.lift(P._W, P._P, rows(patches))
    then = roads_at(head) if head else None
    if then is None:
        return {"moved": 0, "of": len(want), "why": f"the last run's commit ({head}) gives no roads to compare"}
    old_c, new_c, rows_of, pairs = common_key(recorded), common_key(), {}, []
    for cx, cy in want:
        if cy not in rows_of:
            rows_of = {cy: [json.loads(ln) for ln in base_rows(base, cy)]}
        here = [o for o in rows_of[cy] if tuple(o["cell"]) == (cx, cy)]
        n = cache / f"{cell_key(new_c, cx, cy, here, factor)}.json"
        if n.exists() or roads_near(then, cx, cy) != roads_near(_roads(), cx, cy):
            continue
        o = cache / f"{cell_key(old_c, cx, cy, here, factor, roads=False)}.json"
        if o.exists():
            pairs.append((o, n, cx, cy, here))
    for o, _, cx, cy, here in pairs[::max(len(pairs) // SAMPLE_CELLS, 1)]:
        got = replace(cx, cy, [internal(x) for x in here if x["cls"].startswith("road_")], factor)
        if json.dumps(got) != o.read_text():
            return {"moved": 0, "of": len(want), "why": f"cell {cx},{cy} comes out otherwise by today's rules"}
    for o, n, *_ in pairs:
        tmp = n.with_suffix(".tmp")
        shutil.copyfile(o, tmp)
        tmp.replace(n)
    return {"moved": len(pairs), "of": len(want), "why": "the rest stand under today's key already, or are laid again: their ground, rows or roads moved"}


def enumerate_habitats(man: dict):
    """(habitat index, its density record) from the base's manifest: the factors the base was placed with."""
    names = json.loads((P.OUT / "landcover/legend.json").read_text())["habitats"]
    for name, d in man.get("density_by_habitat", {}).items():
        if name in names:
            yield names.index(name), d


def apply(base: Path | None = None, out: Path | None = None, patches: Path | None = None, log=print,
          cache: Path | None = None) -> dict:
    base, out = Path(base or P.PLACED), Path(out or PATCHED)
    pl = plan(base, patches, log, cache)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.iterdir():
        if old.is_file():
            old.unlink()
    for f in sorted(base.iterdir()):
        if f.is_file() and not f.name.startswith("."):
            shutil.copyfile(f, out / f.name)
    turn = fence_cells(patches)
    if turn:
        for f in sorted(base.glob("cy*.jsonl")):
            lines = [turn_fence(ln) if '"road_fence"' in ln and tuple(json.loads(ln)["cell"]) in turn else ln
                     for ln in base_rows(base, int(f.stem[2:]))]
            (out / f.name).write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    verge = verge_cells(patches)
    if verge:
        taken = {int(json.loads(ln)["fid"], 16) for f in base.glob("cy*.jsonl") for ln in f.read_text().splitlines() if ln}
        add = verge_rows(base, out, verge, taken, log)
        bases = json.loads((out / "bases.json").read_text())
        have = {b["key"] for b in bases["bases"]}
        db_of = {v: k for k, v in P._P.key_of.items()}
        for cy, lines in add.items():
            f = out / shard(cy)
            old = [ln for ln in f.read_text().splitlines() if ln] if f.exists() else []
            f.write_text("\n".join(old + lines) + "\n", encoding="utf-8")
            for ln in lines:
                k = json.loads(ln)["key"]
                if k not in have:
                    rec = P._P.rec[k]
                    bases["bases"].append(P.base_row(k, rec, P._P.tex_audit(rec["model"]), db_of.get(k), P._P.class_of.get(db_of.get(k))))
                    have.add(k)
        (out / "bases.json").write_text(json.dumps(bases, indent=1))
    if not pl["cells"]:
        if turn or verge:  # the rows changed: the manifest the later stages key on must say so
            seal(base, out, [], patches)
        return {"cells": 0, "fence_cells": len(turn), "verge_cells": len(verge)}
    taken = set()
    for f in (*base.glob("cy*.jsonl"), *out.glob("cy*.jsonl")):     # the base's and the verge's just added
        taken |= {int(json.loads(ln)["fid"], 16) for ln in f.read_text().splitlines() if ln}
    by_row = defaultdict(dict)
    for (cx, cy), v in pl["new"].items():
        by_row[cy][cx] = v
    bases = json.loads((base / "bases.json").read_text())
    have = {b["key"] for b in bases["bases"]}
    old_fid = {}
    for cy in by_row:
        for ln in base_rows(base, cy):
            o = json.loads(ln)
            old_fid[o["id"]] = o["fid"]
    from tools.newworld.world import relief_read
    lift, risen = relief_read.Lift(P.OUT), set(map(tuple, relief_read.cells(P.OUT)))
    for f in sorted(base.glob("cy*.jsonl"), key=lambda p: -int(p.stem[2:])):
        cy = int(f.stem[2:])
        if cy not in by_row:
            continue
        lines = []
        for ln in base_rows(out, cy):
            o = json.loads(ln)
            if o["cell"][0] in by_row[cy] and not o["cls"].startswith("road_"):
                continue    # the patched cell's natural things come from today's rules, below
            if (rd := ride(ln, lift, risen)) is not None:
                lines.append(rd)
        verge_at = defaultdict(list)      # the verge's plants just laid: the natural things placed again keep clear
        for ln in lines:
            o = json.loads(ln)
            if o["id"].endswith("/verge"):
                verge_at[o["cell"][0]].append(o["pos"][:2])
        for cx, (pre, got) in sorted(by_row[cy].items()):
            if verge_at[cx]:
                near = P.MIN_SPACING_M * P.UPM
                got = [r for r in got if all(math.dist(r["pos"][:2], v) >= near for v in verge_at[cx])]
            for r in got:
                r.pop("_r", None); r.pop("_h", None)
                r["fid"] = old_fid.get(r["id"]) or f"{free_fid(r['id'], taken):06X}"
                if r["base"] not in have:
                    rec = P._P.rec[r["base"]]
                    db_of = {v: k for k, v in P._P.key_of.items()}
                    bases["bases"].append(P.base_row(r["base"], rec, P._P.tex_audit(rec["model"]), db_of.get(r["base"]),
                                                     P._P.class_of.get(db_of.get(r["base"]))))
                    have.add(r["base"])
                lines.append(P.shard_line(r, P._P.rec[r["base"]]))
        txt = "\n".join(lines) + ("\n" if lines else "")
        (out / f.name).write_text(txt, encoding="utf-8")
    (out / "bases.json").write_text(json.dumps(bases, indent=1))
    seal(base, out, sorted([list(c) for c in pl["cells"]]), patches)
    return {"cells": len(pl["cells"])}


def seal(base: Path, out: Path, patched: list, patches: Path | None = None) -> None:
    """The patched placement's manifest: the base's, with shard_sha256 the hash of the shards as written (the key the
    edits stage and every later stage read), so any row the patch changed, a verge plant's seat among them, makes them
    stale."""
    h = hashlib.sha256()
    for f in sorted(out.glob("cy*.jsonl"), key=lambda p: -int(p.stem[2:])):
        h.update(f.read_bytes())
    man = json.loads((base / "manifest.json").read_text())
    man.update(shard_sha256=h.hexdigest()[:16], patched_cells=patched,
               patches_sha256=hashlib.sha256(Path(patches or PATCHES).read_bytes()).hexdigest()[:16])
    (out / "manifest.json").write_text(json.dumps(man, indent=1))


def check(base: Path | None = None, out: Path | None = None, patches: Path | None = None, log=print) -> int:
    """Every row outside a patched cell the base's to the byte, every file but the shards and records the base's,
    and every form id given once."""
    base, out = Path(base or P.PLACED), Path(out or PATCHED)
    want = cells(patches)
    turn = fence_cells(patches)
    verge = verge_cells(patches)
    from tools.newworld.world import relief_read
    lift, risen = relief_read.Lift(P.OUT), set(map(tuple, relief_read.cells(P.OUT)))
    faults = []
    for f in sorted(base.iterdir()):
        if not f.is_file() or f.name.startswith("."):
            continue
        g = out / f.name
        if not g.exists():
            faults.append(f"{f.name}: missing from the patched placement")
            continue
        if not f.name.startswith("cy"):
            if f.name not in ("manifest.json", "bases.json") or not (want or verge or turn):
                if f.read_bytes() != g.read_bytes():
                    faults.append(f"{f.name}: not the base's")
            continue
        keep = lambda ln: not (tuple(json.loads(ln)["cell"]) in want and not json.loads(ln)["cls"].startswith("road_"))  # noqa: E731
        a = [rd for ln in f.read_text().splitlines() if ln and keep(ln)
             if (rd := ride(turn_fence(ln) if '"road_fence"' in ln and tuple(json.loads(ln)["cell"]) in turn else ln,
                            lift, risen)) is not None]
        b = []
        for ln in g.read_text().splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            if o["cls"] in VERGE_CLS:
                if tuple(o["cell"]) not in verge:
                    faults.append(f"{g.name}: a verge plant {o['id']} outside the road-verge cells")
                continue
            if keep(ln):
                b.append(ln)
        if a != b:
            faults.append(f"{f.name}: rows outside the patched cells differ from the base's")
    seen = set()
    for g in out.glob("cy*.jsonl"):
        for ln in g.read_text().splitlines():
            if ln:
                fid = json.loads(ln)["fid"]
                if fid in seen:
                    faults.append(f"form id {fid} given twice")
                seen.add(fid)
    for f in verge_seat_faults(out):
        faults.append(f)
    n, share = fence_alignment(out)
    if n and share < FENCE_ALONG_MIN:
        faults.append(f"road fences: {share:.1%} of {n} lie end to end with their neighbour (< {FENCE_ALONG_MIN:.0%})")
    log(f"flora patch: road fences end to end {share:.1%} of {n}")
    for x in faults[:20]:
        log(f"FAIL {x}")
    log(f"flora patch check: {len(want)} patched cells, {len(seen)} things: {'FAIL' if faults else 'PASS'}")
    return 1 if faults else 0


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="tools.newworld.place patch")
    ap.add_argument("step", choices=("plan", "apply", "check", "count", "migrate"))
    ap.add_argument("--recorded", type=Path, help="migrate: the flora-patch stage's record (out/newworld/rebuild/flora-patch.json)")
    a = ap.parse_args(argv)
    if a.step == "migrate":
        rec = json.loads(a.recorded.read_text())
        print(json.dumps(migrate(rec["inputs"], rec.get("head"))))
        return 0
    if a.step == "count":
        print(json.dumps(count()))
        return 0
    if a.step == "plan":
        plan()
        return 0
    if a.step == "apply":
        apply()
        return 0
    return check()
