"""The new world's navmesh (nw-02 step 10): every navmesh cell's NAVM and the NAVI, from the world plugin's own land.

    python -m tools.navmesh build [--cells x0,y0,x1,y1] [--plugin out/newworld/plugin] [--out DIR] [--no-check]
                                  [--refs DIR] [--no-placed]
        inputs.py (the LAND heights the world plugin holds, the one water level, the roads, the margin cells skipped,
        the collision of everything placed: every producer's refs shards under <plugin>/refs, placed.py) -> ArgoniaNav (DotRecast, per cell, 4 threads, cached per
        cell under DIR/cache) -> stitch.py (seams, edge links, NVNM, NAVI; cached per cell under DIR/stitch) ->
        checks.py (L1) and province.py (coverage, seams, components, settlement paths); writes DIR/navm,
        DIR/navi.json, DIR/check.json, DIR/build.json. Exit 1 when a check is red.
    python -m tools.navmesh sample [--plugin DIR] [--refs DIR] [--out DIR] [--only NAME]
        the fast test before a province build (a couple of minutes): each of SAMPLES, a block of 64 cells chosen
        for what goes wrong there, built on the bare ground and again round what is placed, into DIR/<name>-bare
        and DIR/<name> (default DIR: out/newworld/navmesh-samples). A sample is green when its checks are, every
        collidable reference is fed, and the road is on the mesh no less than on the bare ground. Exit 1 on a red one.
        Each sample keeps only its check.json and build.json once judged.
    python -m tools.navmesh check [--out DIR]     the checks again over a built DIR
    python -m tools.navmesh current [--plugin DIR] [--out DIR]
        exit 0 when DIR/build.json's key is the key of today's inputs (build_key): the navmesh need not be rebuilt
    python -m tools.navmesh against [--cells x0,y0,x1,y1]
        the test of a change to code that reads or makes the mesh (nif.py, meshes.py, placed.py, solid.py, stitch.py):
        a block of the world, beside an outpost, made by today's code, each cell three or more in
        from its block's edge set beside the world's own. Every place's mesh is joined to the world's, so a change that
        moves the world's cells stops every place in an update. Exit 1 when one differs. `make land` runs it for such a
        change, on trial or not; about 40 s of processor, through the admission.

Default DIR: out/newworld/plugin/navmesh, which `tools/newworld/world/world.sh` hands to the ESM write
(tools/ArgoniaPlugin NewWorldNavmesh.cs). Interrupt-proof: both per-cell caches are keyed on each cell's own inputs,
so a rerun after a stop redoes only the cells not yet written.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import fcntl
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from tools.navmesh import world

ROOT = Path(__file__).resolve().parents[2]
NAV_PROJ = ROOT / "tools" / "navmesh" / "ArgoniaNav"
NAV_BIN = ROOT / "out" / "tools" / "ArgoniaNav" / "ArgoniaNav"
OUT = world.PLUGIN / "navmesh"
REFS = world.PLUGIN / "refs"
DOTNET_ENV = dict(os.environ, DOTNET_ROOT=str(Path.home() / ".dotnet"), DOTNET_gcServer="0", DOTNET_NOLOGO="1",
                  DOTNET_CLI_TELEMETRY_OPTOUT="1", PATH=f"{Path.home() / '.dotnet'}:{os.environ.get('PATH', '')}")


def records_sha256(out: Path) -> str:
    h = hashlib.sha256()
    for p in sorted((out / "navm").glob("cy*.jsonl.gz")) + [out / "navi.json"]:
        h.update(p.name.encode() + p.read_bytes())
    return h.hexdigest()


KEYED_CODE = ("inputs.py", "placed.py", "solid.py", "meshes.py", "nif.py", "bsa.py", "esm.py", "stitch.py", "nvnm.py", "params.py", "world.py",
              "ArgoniaNav/Program.cs", "ArgoniaNav/ArgoniaNav.csproj")  # what shapes the records; the checks do not


def build_key(plugin: Path, refs: Path | None) -> str:
    """What a whole-province build stands on, as one digest: the land's key and its patches', the cell table, the roads and the places
    it reads, every producer's refs shards and base lists, the mod order the meshes are found by, the Recast
    parameters and the code that shapes the records; with NW_STAGE_KEY set, that too. Stored in build.json by the
    build; `current` computes it again, and a build whose standing output carries today's key does nothing."""
    from tools.navmesh import meshes, params, placed
    h = hashlib.sha256()
    h.update(json.loads((plugin / "land" / "manifest.json").read_text())["key"].encode())
    h.update(json.dumps(params.recast(), sort_keys=True).encode())
    files = [NAV_PROJ.parent / f for f in KEYED_CODE] + [world.CELL_TABLE, world.ROADS, world.PLACES,
                                                             plugin / world.PATCHED / "manifest.json"]
    if refs is not None:
        files += placed.shard_files(refs) + sorted(refs.glob("*/bases.json"))
        files.append(meshes.STACK / "profiles" / "NewWorld" / "modlist.txt")
    for f in files:
        h.update(f.name.encode() + (hashlib.sha256(f.read_bytes()).digest() if f.exists() else b"-"))
    stage = os.environ.get("NW_STAGE_KEY")  # the rebuild's digest of everything the stage reads (tools/newworld/rebuild.py)
    return h.hexdigest()[:16] + (f":{stage}" if stage else "")


def current(plugin: Path, out: Path) -> tuple[str | None, str]:
    """(the key the standing navmesh was built under, the key of today's inputs): equal when it need not be rebuilt.
    A build of part of the province (--cells) or of the bare ground (--no-placed) stores no key."""
    try:
        stored = json.loads((out / "build.json").read_text()).get("key")
    except (OSError, ValueError):
        stored = None
    return stored, build_key(plugin, plugin / "refs")


def build_tool() -> None:
    """The walking-mesh tool built once: the plans made side by side (refresh.plan_all) each ask for it, so they wait
    on one lock and a tool newer than its sources is not built again (2026-12-10: two plans' `dotnet build` of it at
    once failed one of them, and the shared test went red with the error hidden); a failure says its error lines."""
    import fcntl
    NAV_BIN.parent.mkdir(parents=True, exist_ok=True)
    with open(NAV_BIN.parent / ".build.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        srcs = [p for p in NAV_PROJ.rglob("*") if p.is_file() and p.suffix in (".cs", ".csproj")
                and "/obj/" not in p.as_posix() and "/bin/" not in p.as_posix()]
        if NAV_BIN.exists() and all(p.stat().st_mtime < NAV_BIN.stat().st_mtime for p in srcs):
            return
        r = subprocess.run(["dotnet", "build", str(NAV_PROJ), "-c", "Release", "-o", str(NAV_BIN.parent), "-nologo",
                            "-v", "q"], env=DOTNET_ENV, capture_output=True, text=True)
        if r.returncode:
            errs = [ln for ln in (r.stdout + r.stderr).splitlines() if "error" in ln.lower()]
            raise SystemExit("navmesh: the walking-mesh tool did not build\n" +
                             "\n".join(errs[-20:] or [(r.stdout + r.stderr)[-2000:]]))


def check(out: Path, cells: set | None = None) -> dict:
    from tools.navmesh import checks, province
    if not (out / "in" / "height.f32").exists():
        return rebuild_for_check(out)
    if cells is None:
        cells = {tuple(c) for c in json.loads((out / "in" / "cells.json").read_text())}
    t0 = time.time()
    res = checks.run(out)
    res["province"] = province.run(out, cells, checks.Rasters(out / "in"))
    p = res["province"]
    check_s = round(time.time() - t0, 1)
    res["green"] = bool(res["green"] and not p["coverage"]["land_cells_without_navm"] and not p["coverage"]["navm_outside_navmesh_cells"]
                        and not p["seams"]["mismatched"] and not p["seams"]["unmatched_segments"])
    (out / "check.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")  # no timing: the same inputs, the same bytes
    return {**res, "check_s": check_s}


def rebuild_for_check(out: Path) -> dict:
    """The input rasters of an ended build are deleted by the tidy (nothing reads them but this check): a check
    that finds them gone builds the box again from what build.json recorded, which writes them and checks it.
    A place's navmesh (built with the place's own objects and heights) is rebuilt by the place build instead."""
    try:
        made = json.loads((out / "build.json").read_text())
    except (OSError, ValueError):
        raise SystemExit(f"navmesh check: {out} has no input rasters and no build.json; build it first")
    if not made.get("plugin"):
        raise SystemExit(f"navmesh check: {out}'s input rasters are gone and it was built with a place's own inputs: "
                         "rebuild the place (python -m tools.places build <place>), which writes them again")
    print(f"navmesh check: {out}'s input rasters are gone (deleted after its build ended); rebuilding them", flush=True)
    res = build(out, made["box"], Path(made["plugin"]), run_check=True)
    return {**res["check"], "check_s": res["times"].get("check_s", 0)}


@contextlib.contextmanager
def out_lock(out: Path):
    """One build at a time writes an output folder: its raw rasters are deleted when a build ends, so a second build of
    the same folder (a place's check and a quest check run in one tree together) read cells that went missing under it
    and stopped with a KeyError in the stitch. The later build waits, then reuses what the first one cached."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out.parent / f".{out.name}.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        yield


def drop_inputs(out: Path) -> None:
    """Delete the input rasters of a build whose cells and check are made: 340 MB a build whatever its box, since they
    hold the whole province, written whole by the next build (22 left standing held 7.5 GB, 2026-12-24)."""
    with out_lock(out):
        for f in (out / "in").glob("*"):
            if f.suffix in (".f32", ".u8"):
                f.unlink(missing_ok=True)


def build(out: Path, *a, **kw) -> dict:
    with out_lock(out):
        return _build(out, *a, **kw)


def _build(out: Path, box=None, plugin: Path = world.PLUGIN, run_check: bool = True, objects=None, cells=None,
          land=None, heights=None, polylines=None, after_inputs=None, refs: Path | None = None, resolver=None,
          cleared=None) -> dict:
    from tools.navmesh import inputs, stitch
    from_plugin = all(x is None for x in (objects, heights, polylines, cells, refs, resolver, cleared, after_inputs))
    land = land or world.Land.load(plugin)
    box = tuple(box) if box else (land.box[0] + 1, land.box[1] + 1, land.box[2] - 1, land.box[3] - 1)
    cells = world.navmesh_cells(land) if cells is None else cells
    cells = {c for c in cells if box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]}
    t = {}
    t0 = time.time()
    build_tool()
    if refs is not None:   # the decks the shards mark `floor` are walked on, not cut round (floors.py)
        import numpy as np
        from tools.navmesh.floors import floors
        deck = floors(refs, game_data(), box, resolver)
        if len(deck):
            objects = deck if objects is None or not len(objects) else np.concatenate([np.asarray(objects).reshape(-1, 3, 3), deck])
    from tools.navmesh import checks
    rk = checks.rekey(out)   # before the inputs change: parts kept under the older whole-province key, rekeyed per cell
    if rk:
        print(f"check memo: {rk} cells kept under the older key, rekeyed", flush=True)
    grid = inputs.write(out / "in", land, box, cells, objects=objects, polylines=polylines, heights=heights, refs=refs,
                        data=game_data(), resolver=resolver, cleared=cleared)
    if "placed" in grid:
        print(json.dumps({"placed": grid["placed"]}), flush=True)
    (out / "in" / "cells.json").write_text(json.dumps(sorted(cells)))
    if after_inputs:  # a test's hook: edit the rasters before the cells are read
        after_inputs(out / "in")
    from tools.navmesh import meshes
    meshes.let_go()     # what was placed is written: ArgoniaNav needs the room its collision took
    t["inputs_s"] = round(time.time() - t0, 1)
    t0 = time.time()
    env = dict(DOTNET_ENV, DOTNET_GCHeapHardLimit="0xC0000000")
    r = subprocess.run([str(NAV_BIN), "cells", "--in", str(out / "in"), "--out", str(out)], env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"navmesh: ArgoniaNav failed\n{(r.stdout + r.stderr)[-3000:]}")
    t["recast_s"] = round(time.time() - t0, 1)
    t["recast_log"] = r.stdout.strip().splitlines()[-2:]
    t0 = time.time()
    g = land.grid
    totals = stitch.run(out, box, stitch.Grid(g.cx0, g.cy_bottom, g.cells_x), world.WORLD_LOCAL)
    t["stitch_s"] = round(time.time() - t0, 1)
    shutil.rmtree(out / "raw")
    print(f"cells: {totals['reused']} reused, {totals['built']} built", flush=True)
    navi = json.loads((out / "navi.json").read_text())
    navi["build_id"] = land.build_id  # NewWorldNavmesh.cs attaches the records only to the ESM of this land build
    (out / "navi.json").write_text(json.dumps(navi, sort_keys=True) + "\n")
    sha = records_sha256(out)
    res = {"box": list(box), "build_id": land.build_id, "times": t, "totals": totals, "sha256": sha}
    if from_plugin:
        res["plugin"] = str(plugin)   # built from the plugin alone: a check can build it again (rebuild_for_check)
    if "placed" in grid:  # objects: the placed references whose collision was fed to the voxeliser
        res["placed"] = {**grid["placed"], "objects": grid["placed"]["fed"]}
    if run_check:
        res["check"] = check(out, cells)
        t["check_s"] = res["check"].pop("check_s")
    (out / "build.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    return res


# The fast test's blocks, (x0, y0, x1, y1) in cells of today's province (box -107,-91 to 104,86), each chosen from
# the placed rows and the road table for what it holds; a block that builds no cell or feeds no placed thing is red
SAMPLES = {
    "jungle-road": (19, 33, 26, 40),  # Arnesian jungle on a road (162 road vertices): canopy trees, understorey, boulders
    "upland": (41, 23, 48, 30),  # Chixathe mesa: boulders and trees along a road (215 road vertices)
    "marsh": (-59, -7, -52, 0),  # Kotherra mangroves: trees standing in water, a road on the dry ground
    "town-approach": (-46, 8, -39, 15),  # the roads into Gul-Tej (cell -42,12) through reeds and logs
    "coast-ridges": (27, -52, 34, -45),  # the shore east of Lilmoth (cell 25,-58): shore pieces, a road behind them
}


def sample(plugin: Path, refs: Path, out: Path, only: str | None = None) -> bool:
    from tools.navmesh import meshes
    meshes.PROFILE = "NewWorld"
    ok = True
    for name, box in SAMPLES.items():
        if only and name != only:
            continue
        bare = build(out / f"{name}-bare", box, plugin)["check"]
        res = build(out / name, box, plugin, refs=refs)
        ck, pl, comp = res["check"], res["check"]["placed"], res["check"]["province"]["components"]
        posts = signposts(refs, box)   # a junction's signpost stands on the road by design: one road sample each at most
        green = bool(ck["green"] and pl["fed"] == pl["collidable"]
                     and ck["road"]["on_navmesh"] >= bare["road"]["on_navmesh"] - posts
                     and res["totals"]["cells"] > 0 and pl["fed"] > 0)  # a block off the land or bare of things tests nothing
        ok &= green
        print(json.dumps({"sample": name, "green": green, "road": [ck["road"]["on_navmesh"], ck["road"]["samples"]], "signposts": posts,
                          "road_bare": bare["road"]["on_navmesh"], "heights_over": ck["heights"]["over"],
                          "fed": pl["fed"], "collidable": pl["collidable"], "cut_round_tall": pl["stands_tall"]["share"],
                          "band_triangles": pl["band_triangles"], "triangles": pl["triangles"],
                          "main_m2": comp["main_m2"], "main_m2_bare": bare["province"]["components"]["main_m2"],
                          "cut_off": [comp["cut_off_on_a_main_landmass"], comp["cut_off_m2"]],
                          "cut_off_bare": [bare["province"]["components"]["cut_off_on_a_main_landmass"], bare["province"]["components"]["cut_off_m2"]],
                          "largest_cut_off": comp["largest_cut_off"][:2], "cut_off_share": comp["cut_off_share"],
                          "shut_in": [ck["province"]["reach"]["places_in_a_cut_off_piece"], ck["province"]["reach"]["road_vertices_in_a_cut_off_piece"]],
                          "seams_mismatched": ck["province"]["seams"]["mismatched"],
                          "sha256": res["sha256"], "seconds": res["times"]}), flush=True)
        for d in (out / f"{name}-bare", out / name):
            keep_verdicts(d)
    return ok


def signposts(refs: Path, box) -> int:
    """The junction signposts (refs/signs rows of class road_signpost) standing in the cells of `box`."""
    n = 0
    for f in sorted((refs / "signs").glob("cy*.jsonl")):
        for line in f.read_text().splitlines():
            d = json.loads(line)
            c = d.get("cell") or [int(d["pos"][0] // world.CELL_UNITS), int(d["pos"][1] // world.CELL_UNITS)]
            n += d.get("cls") == "road_signpost" and box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]
    return n


def keep_verdicts(d: Path) -> None:
    """A sample's folder once judged: its check.json and build.json stay, its working files (input rasters, the
    per-cell caches, the meshes; 300 MB or more a sample) go. A rerun builds a sample whole in two minutes."""
    for e in d.iterdir() if d.is_dir() else ():
        if e.name in ("check.json", "build.json"):
            continue
        if e.is_dir() and not e.is_symlink():
            shutil.rmtree(e, ignore_errors=True)
        else:
            e.unlink(missing_ok=True)


def count(plugin: Path, out: Path) -> dict:
    """What a whole build would make again, by the per-row cache's keys (placed.write_rows, dry): the cell rows of
    placed collision whose references, their collision, the ground round them or the code moved. The recast, the
    stitch and the check then take every cell whose own inputs stand from their per-cell caches; a row made again
    that gives a cell the same bytes leaves it cached. One JSON line {"redo", "of", "unit"} (rebuild.py `redo`)."""
    from tools.navmesh import meshes, placed
    stored, now = current(plugin, out)
    if stored == now:
        return {"redo": 0, "of": 0, "unit": "placed cell rows (its key is today's)"}
    meshes.PROFILE = "NewWorld"
    land = world.Land.load(plugin)
    box = (land.box[0] + 1, land.box[1] + 1, land.box[2] - 1, land.box[3] - 1)
    g = land.grid
    got = placed.write_rows(plugin / "refs", game_data(), out / "in" / "objects", box,
                            np.asarray(land.finished(), np.float32),
                            (float(g.origin_x), float(g.origin_y), float(world.VERTEX_SPACING_UNITS)),
                            cache=out / "rows", dry=True)
    return {"redo": len(got["stale_rows"]), "of": got["rows"], "unit": "placed cell rows (each row's cells then "
            "recast, stitched and checked only where their own inputs moved)", "rows": got["stale_rows"]}


# the world beside outpost-m13-m65 (wood, marsh, a road): its four middle cells, three from the cut, all came out unlike the
# world's under the reader of 2026-12-24 (a block beside Helstrom showed none, so it is not made)
AGAINST = (-44, 28, -37, 35)


def against(box) -> dict:
    """Today's code against the world's standing mesh over `box`: the cells three or more in from its edge that differ (nearer, the
    cut itself shows)."""
    import gzip
    import tempfile
    from tools.navmesh import meshes, stitch
    was = stitch.STACKED, meshes.PROFILE
    stitch.STACKED, meshes.PROFILE = True, "NewWorld"

    def rows(d: Path) -> dict:
        got = {}
        for p in sorted((d / "navm").glob("cy*.jsonl.gz")):
            if box[1] <= int(p.name[2:6]) <= box[3]:
                with gzip.open(p, "rt") as f:
                    got.update({(e["x"], e["y"]): e["navm"] for e in map(json.loads, f)})
        return got
    try:
        with tempfile.TemporaryDirectory(prefix="nav-against-", dir=world.PLUGIN.parent) as t:
            land = world.Land.load(world.PLUGIN)
            build(Path(t), box, world.PLUGIN, run_check=False, objects=[], polylines=world.road_polylines(),
                  land=land, heights=land.standing(), refs=REFS)
            now = rows(Path(t))
    finally:
        stitch.STACKED, meshes.PROFILE = was
    then = rows(OUT)
    inner = [(x, y) for x in range(box[0] + 3, box[2] - 2) for y in range(box[1] + 3, box[3] - 2)]
    own = {form(now[c]) for c in inner if c in now}
    return {"cells": len(inner), "differ": [c for c in inner if (c in now) != (c in then)
                                            or c in now and now[c] != then[c] and plain(now[c], own) != plain(then[c], own)]}


def form(navm: str) -> int:
    return struct.unpack_from("<I", base64.b64decode(navm), 12)[0]


def plain(navm: str, own: set[int]) -> bytes:
    """A cell's record with the triangle numbers of its links to cells outside `own` blank: those stand beside the cut, which
    numbers their triangles its own way ((-33, 18) differed from the world's by one such number, 2026-12-25)."""
    from tools.navmesh import nvnm, stitch
    rec = base64.b64decode(navm)
    n = nvnm.decode(dict(stitch.subrecords(rec[24:]))[b"NVNM"])
    n.links["tri"][[int(m) not in own for m in n.links["navm"]]] = -1
    return nvnm.encode(n)


def game_data() -> Path:
    root = os.environ.get("ARGONIA_GAME_ROOT")
    return Path(root) / "Data" if root else Path.home() / "games" / "skyrimse" / "Data"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.navmesh")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--cells")
    b.add_argument("--plugin", default=str(world.PLUGIN))
    b.add_argument("--out", default=str(OUT))
    b.add_argument("--no-check", action="store_true")
    b.add_argument("--refs", help="the placed references' shards, <producer>/cy*.jsonl (default: <plugin>/refs)")
    b.add_argument("--no-placed", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("--out", default=str(OUT))
    sm = sub.add_parser("sample", help="the fast test: five blocks of 64 cells, bare and round what is placed")
    sm.add_argument("--plugin", default=str(world.PLUGIN))
    sm.add_argument("--refs")
    sm.add_argument("--out", default=str(world.PLUGIN.parent / "navmesh-samples"))
    sm.add_argument("--only", choices=sorted(SAMPLES))
    n = sub.add_parser("count", help="the rebuild's counter: the placed rows a build would make again; writes nothing")
    n.add_argument("--plugin", default=str(world.PLUGIN))
    n.add_argument("--out")
    k = sub.add_parser("current", help="exit 0 when the standing navmesh was built from today's inputs; writes nothing")
    k.add_argument("--plugin", default=str(world.PLUGIN))
    k.add_argument("--out")
    ag = sub.add_parser("against", help="today's code against the world's own cells, over one block")
    ag.add_argument("--cells", help="one block of your own, x0,y0,x1,y1 (default: AGAINST)")
    a = ap.parse_args(argv)
    if a.cmd == "against":
        bad = 0
        for box in [tuple(int(v) for v in a.cells.split(",")) if a.cells else AGAINST]:
            got = against(box)
            bad += len(got["differ"])
            print(f"navmesh: block {box}: {len(got['differ'])} of {got['cells']} cells unlike the world's: {got['differ'][:12]}", flush=True)
        return int(bool(bad))
    if a.cmd == "current":
        try:
            stored, now = current(Path(a.plugin), Path(a.out or Path(a.plugin) / "navmesh"))
        except (OSError, ValueError, KeyError) as e:
            print(f"navmesh: no record to prove it ({type(e).__name__}: {e})")
            return 1
        print("navmesh: its key is today's" if stored == now else f"navmesh: its key {stored} is not today's {now}")
        return 0 if stored == now else 1
    if a.cmd == "count":
        print(json.dumps(count(Path(a.plugin), Path(a.out or Path(a.plugin) / "navmesh"))))
        return 0
    out = Path(a.out)
    if a.cmd == "sample":
        return 0 if sample(Path(a.plugin), Path(a.refs or Path(a.plugin) / "refs"), out, a.only) else 1
    if a.cmd == "build" and not a.refs:
        a.refs = str(Path(a.plugin) / "refs")
    if a.cmd == "check":
        res = check(out)
        res.pop("check_s")
        print(json.dumps(res, sort_keys=True))
        return 0 if res["green"] else 1
    t0 = time.time()
    refs = None
    if not a.no_placed:
        from tools.navmesh import meshes, placed
        if not placed.shard_files(Path(a.refs)):
            raise SystemExit(f"navmesh: no placed-reference shards under {a.refs} (<producer>/cy*.jsonl): build the placement first, "
                             "or say --no-placed for a navmesh of the bare ground")
        meshes.PROFILE = "NewWorld"  # the new world's card: the BM&V stack plus the world-asset mods
        refs = Path(a.refs)
    box = tuple(int(v) for v in a.cells.split(",")) if a.cells else None
    whole = box is None and refs is not None and refs == Path(a.plugin) / "refs"
    key = build_key(Path(a.plugin), refs) if whole else None  # taken before the work: an input changed meanwhile shows
    if key and (out / "check.json").exists() and current(Path(a.plugin), out)[0] == key:
        print(f"navmesh: current (key {key}): nothing to build")
        return 0 if json.loads((out / "check.json").read_text())["green"] else 1
    res = build(out, box, Path(a.plugin), run_check=not a.no_check, refs=refs)
    if key:
        res["key"] = key
    res["times"]["wall_s"] = round(time.time() - t0, 1)
    (out / "build.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: res[k] for k in ("box", "build_id", "times", "totals", "sha256")}, sort_keys=True))
    if "check" in res:
        ck = res["check"]
        print(json.dumps({k: ck[k] for k in ("green", "heights", "degenerate", "links", "islands", "navi", "road", "placed", "province")}, sort_keys=True))
        shut = ck["province"]["reach"]
        bad = cut_off_faults(shut)
        if shut["places_in_a_cut_off_piece"] or shut["road_vertices_in_a_cut_off_piece"]:
            print(f"navmesh: {shut['places_in_a_cut_off_piece']} places and {shut['road_vertices_in_a_cut_off_piece']} road vertices lie in a cut-off piece, "
                  f"{len(bad)} not in the accepted list ({ACCEPTED.name}): {bad[:10]}")
        return 0 if ck["green"] and not bad else 1
    return 0


ACCEPTED = Path(__file__).with_name("cutoff_accepted.json")


def cut_off_faults(shut: dict, accepted: Path = ACCEPTED) -> list:
    """Each place or road vertex in a cut-off piece that the accepted list (with its reason) does not hold: a road
    or a place a walker cannot reach is red, found by the build, never by a walk."""
    acc = json.loads(accepted.read_text()) if accepted.exists() else {"places": {}, "road": {}}
    out = [p["id"] for p in shut.get("places", []) if p["id"] not in acc["places"]]
    for v in shut.get("road", []):
        if f"{round(v[0])},{round(v[1])}" not in acc["road"]:
            out.append([round(v[0]), round(v[1])])
    return out


if __name__ == "__main__":
    sys.exit(main())
