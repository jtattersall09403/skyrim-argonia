"""`python -m tools.places look --world x,y <verb> [args] [--ring <metres>] [--refs <dir>] ...`: the look tool's eyes on
any spot of the new world outside a place: the world file's ground there (heights, paint, its plants, rocks and
buildings) with what the world's own stages lay that the world file does not yet hold drawn over it: the road pieces
and the Imperial road-kit pieces (out/newworld/plugin/refs/<producer>/cy*.jsonl, with each base's alternate textures
as the game draws them), and the ground patches of newworld/sources/ground_patches.jsonl newer than the world file.

The spot is a view-only place of its own (`world.<x>_<y>`, in the source view's folders and daemon, srcview.py);
every view verb of the look tool works on it, the hands do not. `--refs <dir>` reads the producers' rows under
<dir>/refs/ instead of the world's out folder (a lane's laid copy). The ground is read from the world file by the
extractor once per spot (tools/places/extract.py), about 120 m round it."""
from __future__ import annotations

import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

from tools.places.look import srcview
from tools.places.look.scene import ROOT, data_out

UPM = 70.0
PRODUCERS = ("roads", "roadkit", "roadverge")
NO_LAND = False  # --no-land: the world file's ground alone, without the road-kit's patches
NO_ALT = False   # --no-alt: draw every base with its model's own textures (to tell a texture swap's fault apart)
# the kit roads' bed cut (roadkit patches); NW_ROADS_LAYER: a lane's own generated layer, for a look at its change
PATCHES = Path(os.environ.get("NW_ROADS_LAYER") or ROOT / "out" / "newworld" / "roadkit" / "ground_patches.jsonl")


def _layer(path: Path) -> dict:
    d: dict = {}
    for ln in (path.read_text() if path.exists() else "").splitlines():
        if ln.strip():
            r = json.loads(ln)
            for row, col, v in r["verts"]:
                d[(r["cell"][0] * 32 + col, r["cell"][1] * 32 + row)] = v
    return d


def road_bed_rows() -> list:
    """The kit roads' bed the world file does not hold yet: the generated layer less the one the world file was
    written with (NW_ROADS_LAID, a copy kept when a look comes before the world run; unset, the world file holds the
    layer and nothing is added), as patch rows."""
    import os
    laid = os.environ.get("NW_ROADS_LAID")
    if not laid:
        return []
    new, old = _layer(PATCHES), _layer(Path(laid))
    cells: dict = {}
    for k in set(new) | set(old):
        d = new.get(k, 0) - old.get(k, 0)
        if not d:
            continue
        for cx in {k[0] // 32, (k[0] - 1) // 32}:
            for cy in {k[1] // 32, (k[1] - 1) // 32}:
                col, row = k[0] - cx * 32, k[1] - cy * 32
                if 0 <= col <= 32 and 0 <= row <= 32:
                    cells.setdefault((cx, cy), []).append([row, col, d])
    return [{"id": f"roadkit.{cx}.{cy}", "by": "agent", "why": "road bed", "cell": [cx, cy], "verts": sorted(v)}
            for (cx, cy), v in sorted(cells.items())]


def spot_id(x: float, y: float) -> str:
    return f"world.{int(round(x / 100.0)) * 100}_{int(round(y / 100.0)) * 100}".replace("-", "m")


def ground(pid: str, x: float, y: float, radius_m: float, shared: Path) -> Path:
    """ground.<pid>: the world file's ground round the spot, read by the extractor (kept while the world file stands)."""
    from tools.places import extract
    job = extract.ground_job({"id": pid, "world_x": x, "world_y": y, "name": pid}, radius_m)
    job["navmesh"] = False
    final = shared / "bundles" / job["bundle_id"]
    meta = final / "bundle.json"
    key = hashlib.sha256(json.dumps([extract.WORLD_ESM.stat().st_mtime_ns, job,
                                     Path(extract.__file__).read_bytes().hex()], sort_keys=True).encode()).hexdigest()[:16]
    if meta.exists() and json.loads(meta.read_text()).get("ground_key") == key:
        return final
    cmd = [sys.executable, "-c", "import json,sys; from tools.places import extract; extract.run(json.loads(sys.argv[1]), force=True)",
           json.dumps(job)]
    if subprocess.run(cmd, cwd=ROOT).returncode or not meta.exists():
        raise SystemExit(f"the extractor could not read the world's ground at {x:.0f},{y:.0f}")
    m = json.loads(meta.read_text())
    m["ground_key"] = key   # the world file, the job and the extractor: a ground read by older code is read again
    meta.write_text(json.dumps(m, indent=1))
    return final


def own_rows(refs_dirs: list[Path], x: float, y: float, r_units: float) -> tuple[list[dict], list[dict]]:
    """The producers' rows within r of the spot as view rows, and their bases (model, alternate textures)."""
    rows, bases, taken = [], {}, set()
    for d in reversed(refs_dirs):                     # a later --refs copy of a producer stands for the world's
        for prod in PRODUCERS:
            pd = d / prod
            if prod in taken or not pd.is_dir():
                continue
            taken.add(prod)
            bj = json.loads((pd / "bases.json").read_text()) if (pd / "bases.json").exists() else {"bases": []}
            alts = {b["ref"]: b["alt_textures"] for b in bj["bases"] if b.get("alt_textures")}
            stat = {b["ref"]: b for b in bj["bases"] if b.get("model")}
            for f in sorted(glob.glob(str(pd / "cy*.jsonl"))):
                for n, ln in enumerate(open(f, encoding="utf-8")):
                    r = json.loads(ln)
                    if math.hypot(r["x"] - x, r["y"] - y) > r_units:
                        continue
                    key = r["base"]
                    if key not in bases:
                        b = {"key": key, "edid": key.split(":")[-1], "type": "Static", "kind": "static", "name": None,
                             "model": r["model"].replace("\\", "/"), "plugin": key.split(":")[0], "nordic": False}
                        if key in stat and stat[key].get("bounds"):
                            b["bounds"] = stat[key]["bounds"]
                        if key in alts and not NO_ALT:
                            b["alt_tex"] = [{"shape": a["shape"].split(":")[0], "index": a["index"],
                                             "textures": {"diffuse": a["slots"][0], "normal": a["slots"][1] or None}}
                                            for a in alts[key]]
                        bases[key] = b
                    rows.append({"id": f"{prod}.{Path(f).stem}.{n}", "base": key, "kind": "static",
                                 "pos": [r["x"], r["y"], r["z"]],
                                 "rot": [r["rx"], r["ry"], r["rz"]],    # radians, as the game and every place row
                                 "scale": r.get("scale", 1.0), "layer": "place", "flags": [], "src": prod,
                                 "seat": {"mode": "free", "dz": 0.0}, "cluster": r.get("cls") or prod})
    return rows, list(bases.values())


def prepare(x: float, y: float, radius_m: float, refs_dirs: list[Path], base: Path = srcview.BASE) -> str:
    from tools.places.look.daemon import own_out
    shared = data_out()
    pid = spot_id(x, y)
    gsrc = ground(pid, x, y, radius_m, shared)
    data = own_out(shared, base / "data")
    # the spot's source: an empty bundle on the same ground, holding the bases of the rows we draw
    sdir = data / "bundles" / f"src.{pid}"
    if sdir.is_symlink() or sdir.is_file():
        sdir.unlink()
    elif sdir.exists():
        shutil.rmtree(sdir)
    (sdir / "spaces" / "exterior").mkdir(parents=True)
    for f in ("terrain.f32", "terrain.json", "space.json"):
        if (gsrc / "spaces" / "exterior" / f).exists():
            shutil.copyfile(gsrc / "spaces" / "exterior" / f, sdir / "spaces" / "exterior" / f)
    rows, bases = own_rows(refs_dirs, x, y, radius_m * UPM)
    (sdir / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (sdir / "bases.jsonl").write_text("".join(json.dumps(b) + "\n" for b in bases))
    (sdir / "npcs.jsonl").write_text("")
    meta = json.loads((gsrc / "bundle.json").read_text())
    (sdir / "bundle.json").write_text(json.dumps(dict(meta, bundle_id=f"src.{pid}", kind="source", spaces=["exterior"],
                                                      anchor=[x, y, 0.0]), indent=1))
    pdir = base / "places" / pid
    ring = {"centre": [x, y], "radius_m": radius_m}
    place = {"place_id": pid, "source_id": pid, "similar": [], "view_only": True, "look_ring": ring,
             "radius_m": radius_m, "title": f"the world at {x:.0f}, {y:.0f}"}
    srcview._write_if_changed(pdir / "place.json", json.dumps(place, indent=1) + "\n")
    srcview._write_if_changed(pdir / "spaces" / "exterior" / "refs.jsonl",
                              "".join(json.dumps(r) + "\n" for r in rows))
    # the road-kit's ground patches, which the world file does not hold until the next world run
    cells = {tuple(c["cell"]) for c in json.loads((gsrc / "spaces" / "exterior" / "terrain.json").read_text())["cells"]}
    land = [] if NO_LAND else [r for r in road_bed_rows() if tuple(r["cell"]) in cells]
    srcview._write_if_changed(pdir / "land.jsonl", "".join(json.dumps(r) + "\n" for r in land))
    # the world file's ground round the spot, less its own road pieces: the world file holds the road stages' rows as
    # they were at the last world run, and the rows drawn here (the stages' newer output) take their place
    gown = data / "bundles" / gsrc.name
    if gown.is_symlink() or gown.is_file():
        gown.unlink()
    elif gown.exists():
        shutil.rmtree(gown)
    shutil.copytree(gsrc, gown, symlinks=True)
    stale = stale_roads(gsrc, rows, bases)
    f = gown / "spaces" / "exterior" / "refs.jsonl"
    f.write_text("".join(ln + "\n" for ln in f.read_text().splitlines() if ln.strip() and json.loads(ln)["id"] not in stale))
    return pid


def stale_roads(gsrc: Path, rows: list[dict], bases: list[dict]) -> set:
    """The ids of the world file's own road pieces in the ground bundle (Skyrim's road meshes and the models the road
    stages lay). The verge's plants are left alone: the world's own plants share their models."""
    laid = {r["base"] for r in rows if r.get("src") in ("roads", "roadkit")}
    ours = {str(b.get("model", "")).lower().replace("\\", "/") for b in bases if b["key"] in laid}
    model = {}
    for ln in (gsrc / "bases.jsonl").read_text().splitlines():
        if ln.strip():
            b = json.loads(ln)
            model[b["key"]] = str(b.get("model") or "").lower().replace("\\", "/")
    out = set()
    for ln in (gsrc / "spaces" / "exterior" / "refs.jsonl").read_text().splitlines():
        if not ln.strip():
            continue
        r = json.loads(ln)
        m = model.get(r["base"], "")
        if m and (m.startswith("landscape/roads/") or m in ours):
            out.add(r["id"])
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    x, y = (float(v) for v in argv[0].split(","))
    rest = argv[1:]
    radius, refs = 120.0, [ROOT / "out" / "newworld" / "plugin" / "refs"]
    if "--radius" in rest:
        i = rest.index("--radius")
        radius = float(rest[i + 1])
        del rest[i:i + 2]
    global NO_ALT, NO_LAND
    if "--no-land" in rest:
        rest.remove("--no-land")
        NO_LAND = True
    if "--no-alt" in rest:
        rest.remove("--no-alt")
        NO_ALT = True
    while "--refs" in rest:
        i = rest.index("--refs")
        refs.append(Path(rest[i + 1]) / "refs")
        del rest[i:i + 2]
    if rest[0] in srcview.HANDS:
        raise SystemExit(f"look --world is read-only: {rest[0]!r} is a hand")
    pid = prepare(x, y, radius, refs)
    return subprocess.run([sys.executable, "-m", "tools.places", "look", pid, *rest], env=srcview.env(),
                          cwd=ROOT).returncode
