"""The Imperial roads: each built by the Gideon city kit's own roadway recipe (setts, kerbs, walls, Causeway and
Viaduct spans, abutments) on our land, worn by distance from the nearest living Imperial place
(docs/design/roads-by-builder.md; owner, #131, 2026-12-19).

    python -m tools.newworld.roadkit sites --out DIR            # one route folder per Imperial main road
    python -m tools.newworld.roadkit build DIR --kit CLONE --writer NIFWRITE [--only ID ...]

`sites` reads builders.jsonl and the road spines on the patched land (place.World, as road-pieces does) and writes,
per route, plan.json (the kit's new-site plan), ground.npz and wear.json. `build` runs, per route and resumable by a
done marker, the kit's interpreter on tools/newworld/roadkit_kit.py, then the kit's export.py and stage.make, giving a
ProjectDraft that `tools.places.kit_intake statics <draft> --namespace roads` takes in. CLONE is a local copy of the
kit kept for roads alone, never the Gideon lane's working copy and never pushed.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from tools.newworld import codekey
from tools.newworld import roadpieces as rp

REPO = rp.REPO
UPM = rp.UPM
WIDTH = 4.6                       # the kit's Castle Road carriageway, metres (roadway: 3..5.8)
MARGIN = 40.0                     # ground grid around a route, metres
GRID = 2.0                        # ground grid step, metres (our heightmap samples every 128 u = 1.83 m)
SIMPLIFY = 1.0                    # stations within this of the spine, metres
STUB = (-400.0, -400.0)           # the kit's required stub street, far off the route: its refs are dropped
LIVING = ("gideon", "soulrest", "fort-rustmoth", "fort-willowmoth")   # Imperial upkeep in 4E 201 (place records)
WEAR = {"near_m": 600.0, "far_m": 9000.0, "kept": 0.12, "neglected": 0.9}
KIT = Path("/home/ubuntu/codex-city-kit-builder")        # the owner's kit: read only, cloned from
KIT_REV = "94ea50166057a0a8148f826eabbd2dd6a21853e4"
KITPY = KIT / ".venv/bin/python"                         # its interpreter, used as it stands
KITHOME = Path(os.environ.get("ARGONIA_ROADKIT", Path.home() / ".argonia" / "kit-roads"))   # our own copy, never pushed
NIFLY = ("https://github.com/ousnius/nifly.git", "108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515")   # the kit's pin
OUTDIR = REPO / "out/newworld/roadkit"
SHIM = Path(__file__).with_name("roadkit_kit.py")


def shim_reach(plan: dict) -> tuple[str, ...]:
    """The shim's definitions a route's build never runs, read from its plan: the kit calls `settle` only for a
    line without levels (roadway.py 463-468: surveyed stations skip it), and the shim's `spans` hook acts only on
    a crossing (an empty schedule never calls its put)."""
    prm = plan["site"][0]["parameters"]
    leave = []
    if prm["line"] and len(prm["line"][0]) == 3:
        leave.append("settle")
    if prm["line"] and len(prm["line"][0]) == 3 and not prm.get("spans"):
        leave.append("spans")
    return tuple(leave)


def shim_key(d: Path | None = None) -> str:
    """The shim's code that this route's build runs (codekey over the shim's statements, past the definitions
    `shim_reach` leaves): a route's site, export and done markers hold it, so a change to the shim redoes only the
    routes whose build runs the changed code. With no route, the whole shim's text."""
    if d is None or not (d / "plan.json").exists():
        return hashlib.sha256(SHIM.read_bytes()).hexdigest()[:12]
    leave = shim_reach(json.loads((d / "plan.json").read_text()))
    return _shim_key(leave, SHIM.stat().st_mtime_ns)


@functools.lru_cache(maxsize=8)
def _shim_key(leave: tuple, _mtime: int) -> str:
    import ast
    tree = ast.parse(SHIM.read_text(encoding="utf-8"))
    roots = [n for n in tree.body
             if not isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom))
             and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))
             and not (isinstance(n, ast.Assign) and all(isinstance(t, (ast.Name, ast.Tuple)) for t in n.targets))
             and not (isinstance(n, ast.Assign) and any(isinstance(v, ast.Name) and v.id in leave
                                                        for v in [n.value]))]
    repo = REPO if SHIM.resolve().is_relative_to(REPO.resolve()) else SHIM.parent
    return codekey.names_code(SHIM, roots, repo=repo, leave=leave)[:12]


def _fresh(marker: Path) -> bool:
    k = shim_key(marker.parent)
    return marker.exists() and marker.read_text().strip().startswith(k) if marker.suffix == ".ok" \
        else marker.exists() and json.loads(marker.read_text()).get("shim") == k
SKIP_NEAR = ("gideon",)           # the Gideon kit draft lays its own roads inside its site


def simplify(p: np.ndarray, tol: float) -> np.ndarray:
    """Douglas-Peucker, iterative."""
    keep = np.zeros(len(p), bool)
    keep[[0, -1]] = True
    stack = [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        d = p[b] - p[a]
        n = np.hypot(*d) or 1.0
        q = p[a + 1:b] - p[a]
        e = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / n
        i = int(np.argmax(e))
        if e[i] > tol:
            keep[a + 1 + i] = True
            stack += [(a, a + 1 + i), (a + 1 + i, b)]
    return p[keep]


def places() -> dict:
    return {r["id"]: r for r in rp.jsonl(rp.DB / "place.jsonl")}


def skip_radius(place: dict) -> float:
    """The kit site's own roads reach past the place's footprint to its outbound ways (half as far again)."""
    return 1.5 * float(place.get("footprint_radius_m") or 300.0) * UPM


def routes(G, builders) -> dict:
    """Imperial main road id -> its spine (world units) outside every site that lays its own roads."""
    sp, _, _ = rp.spines()
    P = places()
    out = {}
    for rid, b in builders.items():
        if b["builder"] != "imperial" or b["class"] != "main" or rid not in sp:
            continue
        s = rp.held_run(G, sp[rid])
        for pid in SKIP_NEAR:
            k = np.hypot(s[:, 0] - P[pid]["world_x"], s[:, 1] - P[pid]["world_y"]) > skip_radius(P[pid])
            s = rp.held_run_mask(s, k)
        s = dry_ends(G, s)
        if len(s) >= 2 * 10:
            out[rid] = s
    return out


LIMIT = 0.125                     # the steepest grade the kit lays (roadway: 0 < limit <= .125); our land is not cut
END_LIFT = 0.15                   # a route's end level over the land, metres (the kit's own lift)
SHIFT = 7.3                       # m a refused try moves the route's frame (the kit's paving chunks are 24 m)
KEEP_ENDS = 4                     # a refused route keeps its ends at the land for this many coarser tries, then frees them
DRY = 1.2                         # the kit keeps its carriageway this far over the water; an end lower is left to it
TRIES = 4                         # passes over the routes the kit refused
APPROACH = 15.0 * UPM              # a crossing's lane runs straight this far onto each bank, so its abutment, wings
                                   # and walls meet the lane in line (a bend at the abutment crosses them)
LANDING = 4.0 * UPM               # the kit's dry landing at each end of a crossing is 3.3 m


def dry_ends(G, s: np.ndarray) -> np.ndarray:
    """The route from its first to its last point with LANDING of dry ground behind it (the kit spans water only
    between two dry landings; a road's end in the water is left to road-pieces' boardwalk)."""
    if len(s) == 0:
        return s
    wet = G.wet(s[:, 0], s[:, 1])
    n = int(LANDING / rp.STEP)
    dry = np.convolve(~wet, np.ones(n), "same") >= n
    k = np.flatnonzero(dry)
    return s[k[0]:k[-1] + 1] if len(k) else s[:0]


RUN_ON = 3.0      # metres: a route's end that meets another road runs on this far into it, so the two overlap
RUN_ON_RISE = 0.15  # metres: the most the land may rise or fall over a run-on
JOIN_R = 6.0      # metres: an end with another road's spine this near meets that road
_OTHERS = {}
KIT_IDS: set = set()   # the routes the kit lays (sites fills it before any run_on)


def run_on(G, rid: str, s: np.ndarray, line: np.ndarray) -> np.ndarray:
    """The kit's line with each end that meets another road carried RUN_ON further along its own heading, so the
    kit's paving runs into the meeting road's pieces and no painted ground shows between them."""
    from scipy.spatial import cKDTree
    if "tree" not in _OTHERS:
        sp, _, _ = rp.spines()
        pts = [(k, p) for k, v in sp.items() for p in v]
        _OTHERS["tree"], _OTHERS["rid"] = cKDTree([p for _, p in pts]), np.array([k for k, _ in pts])
    line = np.array(line, float)
    for end, nxt in ((0, 1), (-1, -2)):
        q = s[0] if end == 0 else s[-1]
        near = _OTHERS["tree"].query_ball_point(q, JOIN_R * UPM)
        # only into a road of the other stages (its pieces lie apart from ours); two kit routes meeting are laid by
        # the kit to one junction already, and a run-on would stand in the other's cut
        if not any(_OTHERS["rid"][i] != rid and _OTHERS["rid"][i] not in KIT_IDS for i in near):
            continue
        d = line[end] - line[nxt]
        step = d / max(np.hypot(*d), 1e-6) * RUN_ON
        # only onto level, dry ground: the meeting road's own land, never up a bank or into a crossing's water
        a, b = q, q + step * UPM
        za, zb = G.z(np.array([a[0], b[0]]), np.array([a[1], b[1]]))
        if G.wet(np.array([a[0], b[0]]), np.array([a[1], b[1]])).any() or abs(zb - za) > RUN_ON_RISE * UPM:
            continue
        line[end] = line[end] + step
    return line


def joined_level(rid: str, q: np.ndarray, levels: Path | None = None) -> float | None:
    """The road top (metres over the water) of the kit route whose way an end at `q` meets between that route's own
    ends, from its committed level line; None where it meets none. A road that joins another on its bank or in its
    cutting ends at that road's level: at the land's, the lower bed cuts the other road's bank away under it."""
    best = None
    for f in sorted(Path(levels or LEVELS).glob("*.json")):
        L = json.loads(f.read_text())
        if f.stem == rid or L.get("settled"):         # a road of held pieces is met by run_on
            continue
        st = np.asarray(L["stations"], float)[:, :2] * UPM + np.asarray(L["origin"], float)
        if (q < st.min(0) - JOIN_R * UPM).any() or (q > st.max(0) + JOIN_R * UPM).any():
            continue
        xy, z, _ = level_spine(L)
        d = np.hypot(*(xy - q).T)
        i = int(d.argmin())
        if d[i] <= JOIN_R * UPM and min(np.hypot(*(xy[e] - q)) for e in (0, -1)) > JOIN_R * UPM and (best is None or d[i] < best[0]):
            best = (float(d[i]), (float(z[i]) - L["water_units"]) / UPM)
    return best[1] if best else None


def site(G, rid: str, s: np.ndarray, living: list, out: Path, dry: bool = False) -> bool:
    """Write the route's kit site (plan, ground, wear, route.json); True when its key moved, so its build is redone.
    `dry`: work the key out and write nothing (the road-kit stage's counter)."""
    # a route the kit refused (a sliver chunk in its export) is drawn again with coarser stations, once per refusal,
    # and its frame moved by SHIFT a try, so the kit's paving chunks cut the road at other places
    # (a try that built stands: its count is kept in route.json while that build is current)
    tries = json.loads((out / "failed.json").read_text()).get("tries", 1) if (out / "failed.json").exists() else \
        json.loads((out / "route.json").read_text()).get("tries", 0) if (out / "done.json").exists() and \
        (out / "route.json").exists() else 0
    shift = np.array([SHIFT * tries, SHIFT * tries * 0.6])
    lk = line_key((s - s[0]) / UPM)                   # the route's own spine: its line stands whatever the tries
    o = s[0] + shift * UPM
    m = (s - o) / UPM
    line = run_on(G, rid, s, simplify(m, SIMPLIFY * (1 + 0.5 * tries)))
    # a crossing is one straight chord between its dry landings (the kit refuses a bend inside one): no station
    # stands on wet ground or within a landing of it, but the route's ends
    wet = G.wet(s[:, 0], s[:, 1])
    # a road lies on the land: never a bank held by walls; the kit's cut and fill are laid into our land (ground
    # patches) and water is crossed by the kit's spans
    walls = False
    if wet.any():
        n = int(APPROACH / rp.STEP)
        near = np.convolve(wet, np.ones(2 * n + 1), "same") > 0
        idx = np.array([int(np.argmin(np.hypot(*(m - q).T))) for q in line])
        keep = ~near[idx]
        keep[[0, -1]] = True
        line = line[keep]
    lo, hi = m.min(0) - MARGIN, m.max(0) + MARGIN
    xs, ys = np.arange(lo[0], hi[0] + GRID, GRID), np.arange(lo[1], hi[1] + GRID, GRID)
    gx, gy = np.meshgrid(xs, ys)
    # the stages' ground (rp.Ground: the base and the relief) never holds the roads' bed, which only the ground files
    # get (ground-patch): the levels are set on the land itself
    h = (G.z(o[0] + gx.ravel() * UPM, o[1] + gy.ravel() * UPM) - G.water) / UPM
    h = h.reshape(gx.shape)
    def at(q):
        return float(h[int(round((q[1] - lo[1]) / GRID)), int(round((q[0] - lo[0]) / GRID))])
    start, end = at(line[0]), at(line[-1])
    lifts = {}
    for name, q in (("start", s[0]), ("end", s[-1])):
        meets = joined_level(rid, q)
        if meets is not None:
            lifts[name] = meets
    gbuf = io.BytesIO()
    np.savez(gbuf, h=h.astype(np.float32), x0=lo[0], y0=lo[1], step=GRID)
    plan = {"name": f"Road{rid}", "datum": round(max(start, 0.5), 2),
            "streets": [{"id": "Stub", "axis": [list(STUB), [STUB[0] + 12, STUB[1]]], "width": WIDTH}],
            "site": [{"id": "Way", "recipe": "roadway", "pose": [0, 0, 0, 0],
                      "parameters": {"line": [[round(a, 2), round(b, 2)] for a, b in line], "width": WIDTH,
                                     "ground": 0, "water": 0, "limit": LIMIT, "walls": walls,
                                     # each end meets the land (and the road it joins) at its own level
                                     **({"start": round(lifts.get("start", start + END_LIFT), 2)} if start >= DRY and tries < KEEP_ENDS else {}),
                                     **({"end": round(lifts.get("end", end + END_LIFT), 2)} if end >= DRY and tries < KEEP_ENDS else {})}}]}
    # a route with a committed level line is laid on it as surveyed stations (the kit's own surveyed mode): its
    # levels are set once, never settled again on ground its own cut has changed
    lev = LEVELS / f"{rid}.json"
    if lev.exists() and json.loads(lev.read_text()).get("line_key") == lk:
        L = json.loads(lev.read_text())
        prm = plan["site"][0]["parameters"]
        prm.pop("start", None), prm.pop("end", None)
        prm.update(line=[[x - shift[0], y - shift[1], z] for x, y, z in L["stations"]], spans=L["spans"])
    seed = int(hashlib.sha256(f"roadkit:{rid}".encode()).hexdigest()[:8], 16)
    body = {"plan.json": json.dumps(plan, indent=1).encode(), "ground.npz": gbuf.getvalue(),
            "wear.json": json.dumps({**WEAR, "seed": seed, "tag": rid, "piece": 1.2 * (1 + tries),
                                     "living": [[(x - o[0]) / UPM, (y - o[1]) / UPM] for x, y in living]}).encode()}
    route = {"road_id": rid, "origin": [float(o[0]), float(o[1])], "water_units": G.water,
             "length_m": float(len(s) * rp.STEP / UPM), "line_key": lk, "shift": shift.tolist(), "tries": tries}
    h = hashlib.sha256()
    for f in ("plan.json", "ground.npz", "wear.json"):
        h.update(body[f])
    h.update(_shim_key(shim_reach(plan), SHIM.stat().st_mtime_ns).encode())
    h.update(json.dumps(route, sort_keys=True).encode())
    route["key"] = h.hexdigest()[:16]
    old = out / "route.json"
    moved = not (old.exists() and (out / "done.json").exists() and json.loads(old.read_text()).get("key") == route["key"])
    if dry:
        return moved
    out.mkdir(parents=True, exist_ok=True)
    for f, b in body.items():
        (out / f).write_bytes(b)
    if old.exists() and json.loads(old.read_text()).get("key") != route["key"]:
        for x in ("site", "ProjectDraft", "project"):
            shutil.rmtree(out / x, ignore_errors=True)
        for x in ("done.json", "site.ok", "export.ok", "site.time", "export.time"):
            (out / x).unlink(missing_ok=True)
    old.write_text(json.dumps(route))
    return moved


ENDFILL = 12.0                                       # roadkit_kit.ENDFILL: a route end's made ground, metres
MADE_HIGH = 2.5 * UPM   # the highest a road over the water at its end is carried on made ground
MADE_DEEP = 1.0 * UPM                                # made ground is raised from shallows no deeper than this
SURF_HALF = 248.0       # units, measured on the Road* bodies' real triangles (rp.surface_world): the surface's half-width
RIM_DROP = 45.0         # units: how far the skirt's rim (rp.rim, 480 u out) lies under the surface
BEND_OFF = 2.0 * UPM    # how far a held straight body stands off its road's spine on a bend, at most
SEAT_HELD = 0.25 * UPM  # the land under a road of held pieces this far below its level (Skyrim's 0.10-0.36 m)
RIM_STEP = 5.0          # units: a road of held pieces asks the land up wherever its pieces' skirt would stand over it
                        # more than this (roadpieces.RIM_GAP's body gap): its skirt goes into the land, never over it
LEVELS = REPO / "newworld/sources/roads/levels"     # each kit route's level line, committed: the settle's result
LAYER = OUTDIR / "ground_patches.jsonl"              # the roads' ground cut, generated from LEVELS (never committed)
LAID = Path(os.environ.get("NW_ROADS_LAID") or LAYER)  # the layer the world file holds (a look before the run: older)


def line_key(line) -> str:
    """A route's spine and the rules its levels were set by: a committed level line stands while this does."""
    return hashlib.sha256(json.dumps([[round(float(a), 2), round(float(b), 2)] for a, b, *_ in line] +
                                     [WIDTH, LIMIT, END_LIFT, DRY]).encode()).hexdigest()[:12]


def levels(routes_dir: Path) -> list:
    """Each built route's level line (the kit's settle, level.json) written to LEVELS where none stands for its
    plan line; a route already laid on its committed line has nothing new to give."""
    wrote = []
    LEVELS.mkdir(parents=True, exist_ok=True)
    for d in sorted(p for p in routes_dir.iterdir() if (p / "route.json").exists() and (p / "level.json").exists()):
        if (d / "failed.json").exists() or not (d / "done.json").exists() or \
                (d / "level.json").stat().st_mtime > (d / "done.json").stat().st_mtime:
            continue                                  # only the level line of a build the kit finished
        r = json.loads((d / "route.json").read_text())
        f = LEVELS / f"{d.name}.json"
        if f.exists() and json.loads(f.read_text()).get("line_key") == r.get("line_key"):
            continue
        L = json.loads((d / "level.json").read_text())
        sx, sy = r.get("shift", (0.0, 0.0))           # a refused try's moved frame, put back to the spine's own
        f.write_text(json.dumps({"road_id": d.name, "line_key": r["line_key"],
                                 "origin": [r["origin"][0] - sx * UPM, r["origin"][1] - sy * UPM],
                                 "water_units": r["water_units"],
                                 "stations": [[x + sx, y + sy, z] for x, y, z in L["stations"]], "spans": L["spans"]},
                                separators=(",", ":")) + "\n")
        wrote.append(d.name)
    return wrote


def stale_lines(G) -> list[str]:
    """The kit routes whose spine moved since their committed level line was set: the bed is cut to the line, the route
    laid on a new one."""
    builders = {r["road_id"]: r for r in rp.jsonl(rp.BUILDERS)}
    return [rid for rid, s in sorted(routes(G, builders).items()) if not (LEVELS / f"{rid}.json").exists()
            or json.loads((LEVELS / f"{rid}.json").read_text()).get("line_key") != line_key((s - s[0]) / UPM)]


def sites(out: Path, only=()) -> dict:
    G = rp.Ground()
    builders = {r["road_id"]: r for r in rp.jsonl(rp.BUILDERS)}
    P = places()
    living = [(P[p]["world_x"], P[p]["world_y"]) for p in LIVING if p in P]
    rs = routes(G, builders)
    KIT_IDS.clear()
    KIT_IDS.update(rs)
    for rid, s in sorted(rs.items()):
        if not only or rid in only:
            site(G, rid, s, living, out / rid)
    for rid in set(map(str, only)) - set(rs):              # a road an edit has taken away, or given to another builder
        if (out / rid / "route.json").exists():
            shutil.rmtree(out / rid)
    return rs


def build_one(d: Path, writer: Path, stage_src: Path) -> dict:
    """One route: the kit's site, its NIFs, the ProjectDraft; each step skipped when its marker stands."""
    done = d / "done.json"
    if _fresh(done):
        return json.loads(done.read_text())
    try:
        return _build_one(d, writer, stage_src)
    except subprocess.CalledProcessError as e:
        f = d / "failed.json"
        tries = json.loads(f.read_text()).get("tries", 0) + 1 if f.exists() else 1
        res = {"road_id": d.name, "failed": " ".join(map(str, e.cmd[-3:]))[-200:], "tries": tries}
        (d / "failed.json").write_text(json.dumps(res))
        return res


def _build_one(d: Path, writer: Path, stage_src: Path) -> dict:
    done = d / "done.json"
    r = json.loads((d / "route.json").read_text())
    site_dir, draft = d / "site", d / "ProjectDraft"
    t0 = time.time()
    env = {**os.environ, "KIT_PROFILE": "game", "NIF_WRITER": str(writer)}
    if not _fresh(d / "site.ok"):
        shutil.rmtree(site_dir, ignore_errors=True)
        subprocess.run(["/usr/bin/time", "-o", str(d / "site.time"), "-f", "%e %M", str(KITPY), "-B", str(SHIM),
                        str(d), str(site_dir)], cwd=stage_src.parent, env=env, check=True)
        (d / "site.ok").write_text(shim_key(d))
    if not (site_dir / "src").exists():
        (site_dir / "src").symlink_to(stage_src)
    ns = f"road{r['road_id']}"
    mesh = f"Data/meshes/Argonia/{ns.capitalize()}"
    if not _fresh(d / "export.ok"):
        shutil.rmtree(site_dir / "Data", ignore_errors=True)
        subprocess.run(["/usr/bin/time", "-o", str(d / "export.time"), "-f", "%e %M", str(KITPY), "-B", "src/export.py",
                        "--namespace", ns], cwd=site_dir, env={**env, "MESH_OUT": mesh, "PYTHONPATH": f"{stage_src}:{REPO}"},
                       check=True)
        (d / "export.ok").write_text(shim_key(d))
    shutil.rmtree(draft, ignore_errors=True)
    proj = d / "project/newworld/story/data/db"
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "place.jsonl").write_text(json.dumps({"id": ns, "world_x": r["origin"][0], "world_y": r["origin"][1]}) + "\n")
    (proj / "terrain_build.jsonl").write_text(json.dumps({"water_level_units": r["water_units"]}) + "\n")
    code = f"import stage;from pathlib import Path;stage.make(Path({str(draft)!r}),{ns!r})"
    subprocess.run([str(KITPY), "-B", "-c", code], cwd=site_dir, check=True,
                   env={**env, "ARGONIA": str(d / "project"), "PYTHONPATH": f"{stage_src}:{REPO}"})
    shutil.copytree(site_dir / "Data/meshes", draft / "Data/meshes", dirs_exist_ok=True)
    tm = {k: (d / f"{k}.time").read_text().split() for k in ("site", "export") if (d / f"{k}.time").exists()}
    (d / "failed.json").unlink(missing_ok=True)
    res = {"road_id": r["road_id"], "length_m": r["length_m"], "secs": round(time.time() - t0, 1),
           "peak_mb": max((int(v[1]) // 1024 for v in tm.values()), default=0),
           "refs": sum(1 for f in (draft / "refs").glob("cy*.jsonl") for _ in f.open()), "shim": shim_key(d)}
    done.write_text(json.dumps(res))
    return res


# where the roads' models are shipped from; a trial's own folder in a trial (tools/newworld/edit.py)
DERIVED = Path(os.environ.get("ARGONIA_ROADS_DERIVED") or Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived")) / "argonia-roads")
WALKED = ("Way/road", "Way/spans")    # their tops are navmesh floor (tools/navmesh/floors.py); walls stay solid
STUB_SECTION = "Street surfaces"      # the kit's required stub street, dropped
BURIED = 0.10 * UPM                   # the land over a road's top by more than this is a buried point
BURIED_SHARE = 0.05                   # a chunk with more buried points than this is a fault
BAND = 1.8 * UPM                      # the carriageway's middle, each side of the spine (the kit's 4.6 m road)
SAMPLE = 1.5 * UPM                    # the seat check's sample step over each piece's plan


def lay(routes_dir: Path, out: Path) -> dict:
    """Every built route's refs and statics into refs/roadkit; its models into our derived folder."""
    from tools.places.kit_intake import painted
    refs, stats = [], {}
    for d in sorted(p for p in routes_dir.iterdir() if (p / "done.json").exists()):
        painted(d / "ProjectDraft" / "Data")
        draft = d / "ProjectDraft"
        rid = json.loads((d / "route.json").read_text())["road_id"]
        bases = json.loads((draft / "bases.json").read_text())
        for f in sorted((draft / "refs").glob("cy*.jsonl")):
            for line in f.read_text().splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                if r.get("section", "").startswith(STUB_SECTION):
                    continue
                kit = r["base"].split(":", 1)[1]
                b = bases[kit]
                edid = f"ArgRoadKit{rid}_{kit.removeprefix('ARGGid')}"
                ref = f"roadkit:{edid}"
                stats[ref] = {"edid": edid, "model": b["model"], "bounds": [b["obnd"][:3], b["obnd"][3:]]}
                src = draft / "Data/meshes" / b["model"].replace("\\", "/")
                dst = DERIVED / "meshes" / b["model"].replace("\\", "/")
                dst.parent.mkdir(parents=True, exist_ok=True)
                if not dst.exists() or dst.stat().st_size != src.stat().st_size:
                    shutil.copyfile(src, dst)
                x, y, z = r["pos"]
                refs.append(rp.ref(ref, b["model"], (x, y, z), tuple(r["rot"]), float(r["scale"]),
                                   r["section"].split("/")[-1], rid, floor=r["section"] in WALKED))
    d = out / "refs/roadkit"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("cy*.jsonl"):
        old.unlink()
    rows: dict = {}
    for r in refs:
        rows.setdefault(r["cell"][1], []).append(json.dumps(r, separators=(",", ":")))
    h = hashlib.sha256()
    for cy in sorted(rows):
        txt = "\n".join(rows[cy]) + "\n"
        h.update(txt.encode())
        (d / f"cy{cy:+04d}.jsonl").write_text(txt, encoding="utf-8")
    (d / "bases.json").write_text(json.dumps({"schema": 1, "bases": [{"ref": k, "static": v} for k, v in sorted(stats.items())]},
                                             indent=1), encoding="utf-8")
    G = rp.Ground()
    count: dict = {}
    for r in refs:
        count[r["cls"]] = count.get(r["cls"], 0) + 1
    per: dict = {}
    for r in sorted(refs, key=lambda r: (r["road"], r["x"], r["y"], r["base"])):
        per.setdefault(r["road"], hashlib.sha256()).update(json.dumps(r, sort_keys=True).encode())
    man = {"build_id": G.build_id, "count": count, "statics": len(stats), "faults": seat_faults(G, refs),
           "hover_m": {"p50": round(float(np.median(HOVERS)) / UPM, 2) if HOVERS else 0,
                       "max": round(max(HOVERS, default=0) / UPM, 2)},
           "shard_sha256": h.hexdigest()[:16],
           "roads": {k: v.hexdigest()[:16] for k, v in sorted(per.items())}}
    # the laid routes' spines, about every metre, for the road paint (roadpatch.Ways: the kit's paint fades at its kerb)
    sp, _, _ = rp.spines()
    pts = [[round(float(x)), round(float(y))] for rid in sorted({r["road"] for r in refs}) if rid in sp
           for x, y in sp[rid][::max(1, int(UPM / rp.STEP))]]
    (d / "paint.json").write_text(json.dumps({"points": pts}), encoding="utf-8")
    man["paint_points"] = len(pts)
    (d / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    return man


_VIS: dict = {}
HOVERS: list = []


def visual(model: str) -> np.ndarray:
    """The model's drawn triangles in its own frame (the kit's road surface has no collision of its own on land)."""
    if model not in _VIS:
        from tools.places.assets.nifglb import dump
        out = []
        for s in dump(rp.resolver().read(model))["shapes"]:
            m = np.asarray(s["m"] if s.get("m") is not None else np.eye(4)[:3], float).reshape(3, 4)   # row-major 3x4
            p = s["P"] @ m[:3, :3].T + m[:3, 3]
            out.append(p[s["I"]])
        _VIS[model] = np.concatenate(out) if out else np.zeros((0, 3, 3))
    return _VIS[model]


def placed_tris(r: dict) -> np.ndarray:
    from tools.navmesh.pose import rotation
    t = visual(r["model"]) * r["scale"]
    R = rotation(r["rx"], r["ry"], r["rz"])
    return (t.reshape(-1, 3) @ R.T).reshape(-1, 3, 3) + np.array([r["x"], r["y"], r["z"]])


SPAN_FOOT = 3     # metres either side of a span or water where the road is its abutment's
JOIN_END = 8      # metres (spine samples a metre apart) at a route's end where it meets another kit route
BANK_STEP = 32.0   # units: a carriageway's top over the higher land beside it (both sides patched) beyond a step
                   # (the walking mesh's climb, tools/navmesh/params.AGENT_CLIMB) is a bank, outside a span or water


def bank_faults(G, refs: list[dict]) -> list[str]:
    """A road lies on the land: every metre of each route's carriageway, outside its spans and water, stands no
    more than BANK_STEP over the higher of the two lands just past its edges (ground patches on); and no wall piece
    stands on dry land, where it would shut the land beside the road off from the road."""
    sp, _, _ = rp.spines()
    by: dict = {}
    for r in refs:
        by.setdefault(r["road"], []).append(r)
    out = []
    for rid, rs in sorted(by.items()):
        road = [placed_tris(r) for r in rs if r["cls"] == "road"]
        spans = [placed_tris(r) for r in rs if r["cls"] in ("spans", "piers")]
        for r in rs:
            if r["cls"] == "walls":
                c = placed_tris(r).reshape(-1, 3)[:, :2].mean(0)
                if not G.wet(c[0], c[1])[0] and float(G.z(c[:1], c[1:])[0]) >= G.water:
                    out.append(f"route {rid}: a wall piece on dry land at ({c[0]:.0f}, {c[1]:.0f})")
        if not road or rid not in sp:
            continue
        T, S = Tops(np.concatenate(road)), (Tops(np.concatenate(spans)) if spans else None)
        s = sp[rid][::2]
        h = np.gradient(s, axis=0)
        n = np.column_stack([-h[:, 1], h[:, 0]]) / np.maximum(np.hypot(h[:, 0], h[:, 1]), 1e-6)[:, None]
        top = T(s)
        a, b = s + n * (BAND + 0.9 * UPM), s - n * (BAND + 0.9 * UPM)
        la = G.z(a[:, 0], a[:, 1]) + patch_dz(a[:, 0], a[:, 1])
        lb = G.z(b[:, 0], b[:, 1]) + patch_dz(b[:, 0], b[:, 1])
        ex = top - np.maximum(la, lb)
        skip = G.wet(s[:, 0], s[:, 1]) | (G.z(s[:, 0], s[:, 1]) < G.water) | np.isnan(top)
        if S is not None:
            skip |= ~np.isnan(S(s))
        skip = np.convolve(skip, np.ones(2 * SPAN_FOOT + 1), "same") > 0   # an abutment's foot meets its span
        # a route's last JOIN_END where another route meets it stands at the level of the road it joins
        ends = np.zeros(len(s), bool)
        for e, sl in ((sp[rid][0], slice(0, JOIN_END)), (sp[rid][-1], slice(len(s) - JOIN_END, len(s)))):
            if any(k != rid and float(np.hypot(*(v[:, :2] - e[:2]).T).min()) < JOIN_END * UPM for k, v in sp.items()
                   if k in by):
                ends[sl] = True
        bad = (ex > BANK_STEP) & ~skip & ~ends
        i = 0
        while i < len(bad):
            if not bad[i]:
                i += 1
                continue
            j = i
            while j < len(bad) and bad[j]:
                j += 1
            out.append(f"route {rid}: {(j - i) * 2 * rp.STEP / UPM:.0f} m from ({s[i][0]:.0f}, {s[i][1]:.0f}) stand up to "
                       f"{float(np.nanmax(ex[i:j])) / UPM:.2f} m over the land beside them")
            i = j
    return out


def seat_faults(G, refs: list[dict]) -> list[str]:
    """A walked piece whose top the land buries at more than BURIED_SHARE of its points on the carriageway (within
    BAND of the road's spine: its verges go into the land as Skyrim's roads' skirts do). The spine is the line the
    road was laid on, its committed level line where one stands (the kit lays on it; the database's spine strays
    from it by metres on a bend), else the database's."""
    from scipy.spatial import cKDTree
    sp, _, _ = rp.spines()
    def line(rid):
        f = LEVELS / f"{rid}.json"
        return level_spine(json.loads(f.read_text()), 1.0)[0] if f.exists() else sp.get(rid)
    trees = {rid: cKDTree(q) for rid, q in ((rid, line(rid)) for rid in {r["road"] for r in refs}) if q is not None}
    out = []
    for r in refs:
        if not r.get("floor"):
            continue
        t = placed_tris(r)
        lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0], SAMPLE), np.arange(lo[1], hi[1], SAMPLE))
        pts = np.column_stack([gx.ravel(), gy.ravel()])
        if r["road"] in trees:
            pts = pts[trees[r["road"]].query(pts)[0] < BAND]
        if not len(pts):
            continue
        top = rp.tops(t, pts)
        k = ~np.isnan(top)
        if not k.any():
            continue
        over = top[k] - G.z(pts[k, 0], pts[k, 1]) - patch_dz(pts[k, 0], pts[k, 1])
        HOVERS.append(float(over.max()))
        buried = -over > BURIED
        if buried.mean() > BURIED_SHARE:
            out.append(f"{r['road']} {r['base']} at {r['x']:.0f},{r['y']:.0f}: {buried.mean():.0%} of its top under the land")
    return out


def prepare(home: Path = KITHOME) -> tuple[Path, Path]:
    """Our copy of the kit at its pinned commit, its source set staged, and the NIF writer built: (src, writer)."""
    clone = home / "clone"
    if not (clone / ".git").exists():
        subprocess.run(["git", "clone", "-q", str(KIT), str(clone)], check=True)
    subprocess.run(["git", "-c", "advice.detachedHead=false", "checkout", "-q", KIT_REV], cwd=clone, check=True)
    src = stage(clone, home / "stage")
    shutil.copyfile(clone / "tools/bc3_audit.py", src / "bc3_audit.py")
    writer = home / "scratch/nifwrite"
    if not writer.exists():
        code = f"import sys;sys.path.insert(0,'tools');import city;city.checkout('nifly',{NIFLY[0]!r},{NIFLY[1]!r})"
        subprocess.run([str(KITPY), "-c", code], cwd=clone, check=True)
        writer.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["bash", str(clone / "targets/skyrim-se/compile.sh")], cwd=home / "stage", check=True,
                       env={**os.environ, "NIFLY": str(clone / "work/scratch/nifly")})
    return src, writer


SEAT = 0.20 * UPM        # the land under a carriageway this far below its top (Skyrim's roads 0.10-0.36 m over the land)
CUT_OVER = 0.10 * UPM    # land over (road top - SEAT) by more than this is cut down to it
EDGE_SEAT = 0.05 * UPM   # the land at and past a carriageway's edge this far below its level
BAND_PATCH = (WIDTH / 2 + 2 * 1.83) * UPM   # the land is brought to the road this far each side of its spine
FEATHER = 3              # vertices (3 x 1.83 m) over which a patch eases back into the land beside it


class Tops:
    """rp.tops over a fixed set of triangles, sorted once into a plan grid so each point tests only those over its
    cell."""

    def __init__(self, tris: np.ndarray, cell: float = 4.0 * UPM):
        self.tris, self.cell, self.buckets = tris, cell, {}
        if not len(tris):
            return
        lo = np.floor(tris[:, :, :2].min(1) / cell).astype(int)
        hi = np.floor(tris[:, :, :2].max(1) / cell).astype(int)
        for i, (a, b) in enumerate(zip(lo, hi)):
            for cx in range(a[0], b[0] + 1):
                for cy in range(a[1], b[1] + 1):
                    self.buckets.setdefault((cx, cy), []).append(i)
        self.buckets = {k: np.array(v) for k, v in self.buckets.items()}

    def __call__(self, pts: np.ndarray) -> np.ndarray:
        out = np.full(len(pts), np.nan)
        if not self.buckets or not len(pts):
            return out
        keys = np.floor(pts / self.cell).astype(int)
        groups: dict = {}
        for n, kk in enumerate(map(tuple, keys)):
            groups.setdefault(kk, []).append(n)
        for kk, idx in groups.items():
            ti = self.buckets.get(kk)
            if ti is not None:
                out[idx] = rp.tops(self.tris[ti], pts[idx])
        return out


def fast_tops(tris: np.ndarray, pts: np.ndarray, cell: float = 4.0 * UPM) -> np.ndarray:
    """rp.tops, the triangles first sorted into a plan grid so each point tests only those over its cell."""
    return Tops(tris, cell)(pts)


def level_spine(L: dict, step: float = 1.0) -> tuple:
    """A committed level line in the world: points every `step` metres along it, their road top (units) and
    whether each lies on a span (crossed by the kit's bridge, never banked or cut)."""
    st = np.asarray(L["stations"], float)
    seg = np.hypot(*np.diff(st[:, :2], axis=0).T)
    c = np.r_[0, np.cumsum(seg)]
    t = np.arange(0, c[-1] + 1e-9, step)
    xy = np.column_stack([np.interp(t, c, st[:, 0]), np.interp(t, c, st[:, 1])])
    z = np.interp(t, c, st[:, 2])
    span = np.zeros(len(t), bool)
    for k in L["spans"]:
        span |= (t >= k["from"]) & (t <= k["to"])
    o = np.asarray(L["origin"], float)
    return o + xy * UPM, L["water_units"] + z * UPM, span


def route_asks(G, L: dict) -> dict:
    """One route's asks of the land from its level line (the kit's order: the levels first, the bed cut to them,
    the pieces laid on the finished ground): each vertex it would cut or bank, and how far a vertex it covers may
    rise. The stages' ground never holds the bed (only the ground files do), so a second round asks the same."""
    from scipy.spatial import cKDTree
    step = 128.0
    out: dict = {"asks": [], "caps": []}
    s, prof, span = level_spine(L)
    if not len(s):
        return out
    width = float(L.get("width", WIDTH))
    band = (width / 2 + 2 * 1.83) * UPM               # the land brought to the road this far each side of its spine
    if L.get("skirt"):                                 # a road of held pieces: out past its pieces' skirts by a vertex
        band = max(band, (L["skirt"] / 2 + 1.83) * UPM)
    lo, hi = s.min(0) - band, s.max(0) + band
    gx, gy = np.meshgrid(np.arange(math.floor(lo[0] / step), math.ceil(hi[0] / step) + 1),
                         np.arange(math.floor(lo[1] / step), math.ceil(hi[1] / step) + 1))
    pts = np.column_stack([gx.ravel() * step, gy.ravel() * step])
    dist, j = cKDTree(s).query(pts)
    k = dist <= band
    land = G.z(pts[k, 0], pts[k, 1])
    # a span is never banked under, but the bank its end bay runs into is cut to it like any carriageway
    under = ~span[j[k]] | (land > prof[j[k]] - SEAT)
    k[np.flatnonzero(k)[~under]] = False
    land = land[under]
    # land under the water is crossed by the kit's spans, never banked; but the last ENDFILL metres of a route are
    # the kit's made ground (roadkit_kit's `fill`), raised to the road like any bank
    t = np.arange(len(s), dtype=float)                 # level_spine samples every metre
    end = (t[j[k]] <= ENDFILL) | (t[j[k]] >= t[-1] - ENDFILL)
    # made ground at a route's end is the kit's low fill over a shallow reach: never a column raised out of the water
    # beside a road standing high on its bank
    made = end & (land >= G.water - MADE_DEEP) & (prof[j[k]] - G.water <= MADE_HIGH)
    wetv = (land < G.water) & ~made
    # under the carriageway the land stands SEAT below the road; from its edge out it comes up to EDGE_SEAT below,
    # so the road's edge meets the land with no flank showing (Skyrim's road skirts go into the land)
    # beside a road of held pieces the land comes up past its pieces' skirt (EDGE_SEAT above the level), so between
    # two ground vertices no rim stands over the land
    if L.get("settled"):    # the body's surface keeps its seat a vertex past its edge; the skirt beyond goes in
        # the land is a 128-unit grid: every vertex of a triangle that reaches the body's surface (its half-width
        # SURF_HALF and a cell's diagonal) is cut to the level less the bed; past them the land comes up to the
        # skirt's rim (RIM_DROP under the surface) and EDGE_SEAT over it, so the rim goes into the land
        # a straight body on a bend stands up to BEND_OFF off the spine, and on a slope its surface up to SEAT_HELD
        # under the spine's level there (measured, route 78: 1.8 m off, 0.2 m under)
        seat = np.where(dist[k] <= SURF_HALF + 128.0 * math.sqrt(2.0) + BEND_OFF, SEAT_HELD, RIM_DROP - EDGE_SEAT)
    else:
        seat = np.where(dist[k] <= width / 2 * UPM, SEAT, EDGE_SEAT)
    top = prof[j[k]]
    if L.get("settled"):
        # a vertex beside a road of held pieces is cut to the highest level within a vertex of its nearest station,
        # never to a lower one beyond (a deck's level beside a rising approach): a piece's skirt there would hang
        dn, jn = cKDTree(s).query(pts[k], k=24)            # level_spine samples a metre apart: 24 reach past a vertex
        jn = np.minimum(jn, len(prof) - 1)
        pn = np.where(dn <= dist[k][:, None] + 1.83 * UPM, prof[jn], -np.inf)
        # beside a crossing's end, and only past the body's surface (where the land meets the skirt's rim)
        outer = dist[k] > SURF_HALF + 128.0 * math.sqrt(2.0) + BEND_OFF
        top = np.where(span[jn].any(1) & outer, pn.max(1), top)
    dz = (top - seat) - land
    ij = np.column_stack([gx.ravel()[k], gy.ravel()[k]])
    for (a_, b_), c_ in zip(ij, dz + CUT_OVER):     # every vertex a road reaches is held under that road's level
        out["caps"].append([int(a_), int(b_), float(c_)])
    if L.get("settled"):
        # a road of held pieces the kit settled never raises land out of its water (no bank eased into a crossing):
        # every vertex under the water within its reach may rise by nothing
        allp = np.column_stack([gx.ravel(), gy.ravel()])[dist <= band]
        wl = G.z(allp[:, 0] * step, allp[:, 1] * step) < G.water
        out["caps"] += [[int(a_), int(b_), 0.0] for a_, b_ in allp[wl]]
    # the road follows the land (roadkit_kit settle); the land is raised only where a stretch cannot come down to
    # within a step of it, never over water
    for (a_, b_), d, w_, se in zip(ij, dz, wetv, seat):
        if d < -CUT_OVER or (d > (RIM_STEP if L.get("settled") else BANK_STEP / 2) - se and not w_):
            out["asks"].append([int(a_), int(b_), float(d)])
    return out


def _layer_rule() -> str:
    """The cut's rule: its constants and the code that turns a level line into asks of the land."""
    return hashlib.sha256((json.dumps([SEAT, EDGE_SEAT, CUT_OVER, BANK_STEP, BAND_PATCH, WIDTH, ENDFILL, MADE_DEEP, MADE_HIGH, RIM_STEP, SURF_HALF, RIM_DROP, BEND_OFF, SEAT_HELD]) +
                           codekey.defs_code("tools.newworld.roadkit", ("route_asks", "level_spine"))).encode()).hexdigest()[:12]


def ground_id() -> str:
    """The ground a route's asks are worked on: the base's key and the hills' own digest."""
    from tools.newworld.world import relief_read as RR
    m = RR.manifest(rp.NW)
    return json.loads((rp.NW / "plugin/land/manifest.json").read_text())["key"] + ":" + str((m.get("content") or m["key"]) if m else "off")


LAYER_KEY = LAYER.with_suffix(".key.json")            # the layer's proof: what it was made from, and its bytes


def layer_key() -> str:
    """What the layer is made from by the tool's own account: the rule, and each route's committed level line by
    content, and the ground they are worked on (ground_id)."""
    h = hashlib.sha256((_layer_rule() + ground_id()).encode())
    for f in sorted(LEVELS.glob("*.json")):
        h.update(f.stem.encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    from tools.newworld.world import place_ground
    h.update(place_ground.HELD.read_bytes() if place_ground.HELD.exists() else b"")
    return h.hexdigest()[:20]


def layer_current() -> str | None:
    """None when the generated layer was made by today's rule from today's level lines and is unchanged since; else why
    not (the road-levels step's proof, worldfile.py)."""
    if not LAYER.exists() or not LAYER_KEY.exists():
        return "the layer was written with no key beside it"
    k = json.loads(LAYER_KEY.read_text())
    if k.get("body") != hashlib.sha256(LAYER.read_bytes()).hexdigest():
        return "the layer changed since its key was written"
    return None if k.get("key") == layer_key() else "a level line or the cut's rule changed since the layer was made"


def ground_patches(redo=()) -> dict:
    """The roads' ground cut, generated from the committed level lines into LAYER (out/, never committed), which the
    ground-patch stage lays beside the hand patches: under each carriageway the land is brought to its level less
    SEAT where it stands over it (a cutting) or well under it off a span (a bank), eased into the land beside over
    FEATHER vertices; one row a cell, `roadkit.<cell>`. A route's asks are kept by the key of its level line,
    the rule and the ground, so a route is worked out again when its line or the land under it moved. The heights over
    the hills are derived first: this stage is the first to read them."""
    from tools.newworld import edited
    from tools.newworld.world import place_ground, relief_derive
    relief_derive.derive(rp.NW)
    G = rp.Ground()
    tgt: dict = {}                                   # (vx, vy) global vertex -> (dz, route)
    caps: dict = {}                                  # a vertex a road covers: the most it may rise
    worked: list = []
    rule = _layer_rule() + hashlib.sha256(ground_id().encode()).hexdigest()[:12]
    cache_dir = OUTDIR / "asks"
    cache_dir.mkdir(parents=True, exist_ok=True)
    for f in sorted(LEVELS.glob("*.json")):
        rid, L = f.stem, json.loads(f.read_text())
        key = rule + hashlib.sha256(f.read_bytes()).hexdigest()[:12]
        cache = cache_dir / f"{rid}.json"
        got = json.loads(cache.read_text()) if cache.exists() else {}
        if rid in redo or not got or (edited.roads() is None and got.get("key") != key):   # an edit works out its own roads
            got = {"key": key, **route_asks(G, L)}
            cache.write_text(json.dumps(got))
            worked.append(rid)
        for a_, b_, c_ in got["caps"]:
            caps[(a_, b_)] = min(caps.get((a_, b_), np.inf), c_)
        for a_, b_, d in got["asks"]:
            if (a_, b_) not in tgt or d < tgt[(a_, b_)][0]:      # where two roads ask, the lower land: no road is buried
                tgt[(a_, b_)] = (d, rid)
    tgt = {key: (min(d, caps.get(key, np.inf)), rid) for key, (d, rid) in tgt.items()}
    # feather: each vertex near a patched one takes the nearest patched change, eased by distance
    full: dict = {}
    for (a, b), (d, _) in tgt.items():
        for i in range(-FEATHER, FEATHER + 1):
            for j in range(-FEATHER, FEATHER + 1):
                w = max(0.0, 1 - math.hypot(i, j) / (FEATHER + 1))
                k2 = (a + i, b + j)
                if (i or j) and k2 in tgt:
                    continue
                v = min(d * w, caps.get(k2, np.inf))       # an eased bank never rises over a road it reaches
                old = full.get(k2, 0.0)
                if (min(v, old) < 0 and v < old) or (min(v, old) >= 0 and v > old):   # a cut beats a bank
                    full[k2] = v
    # under a built place the ground its things stand on is kept, and the bed eases out of it (place_ground.hold)
    for k2, (d, w) in place_ground.held().items():
        full[k2] = full.get(k2, 0.0) * (1 - w) + d * w
    cells: dict = {}
    V = 33
    for (a, b), d in full.items():
        if abs(d) < 3.0:                     # under 4 cm: no change a player sees
            continue
        for cx in {a // 32, (a - 1) // 32}:
            for cy in {b // 32, (b - 1) // 32}:
                col, row = a - cx * 32, b - cy * 32
                if 0 <= col < V and 0 <= row < V:
                    cells.setdefault((cx, cy), []).append([row, col, round(d)])
    new = [{"id": f"roadkit.{cx}.{cy}", "by": "agent", "cell": [cx, cy], "verts": sorted(v),
            "why": "the Imperial road's bed cut to its level line as the Gideon kit's roadway cuts it (tools/newworld/roadkit.py)"}
           for (cx, cy), v in sorted(cells.items())]
    body = "".join(json.dumps(x, separators=(",", ":")) + "\n" for x in new)
    if not LAYER.exists() or LAYER.read_text() != body:
        LAYER.parent.mkdir(parents=True, exist_ok=True)
        tmp = LAYER.with_suffix(".tmp")
        tmp.write_text(body)
        os.replace(tmp, LAYER)
    LAYER_KEY.write_text(json.dumps({"key": layer_key(), "body": hashlib.sha256(body.encode()).hexdigest()}))
    ds = [d for d, _ in tgt.values()]
    return {"worked": worked, "routes": sorted({rt for _, rt in tgt.values()}), "cells": len(new),
            "cut_m": round(-min(ds, default=0) / UPM, 2), "fill_m": round(max(ds, default=0) / UPM, 2)}


def patch_dz(x, y, path: Path | None = None) -> np.ndarray:
    """A roadkit layer's change of the ground at (x, y), bilinear between vertices (default: the generated layer)."""
    path = Path(path or LAYER)
    key = ("dz", str(path))
    if key not in _VIS:
        d = {}
        if path.exists():
            for ln in path.read_text().splitlines():
                if ln.strip() and ln.startswith('{"id":"roadkit.'):
                    r = json.loads(ln)
                    for row, col, v in r["verts"]:
                        d[(r["cell"][0] * 32 + col, r["cell"][1] * 32 + row)] = v
        _VIS[key] = d
    d = _VIS[key]
    if not d:
        return np.zeros(np.shape(x))
    fx, fy = np.asarray(x, float) / 128.0, np.asarray(y, float) / 128.0
    a, b = np.floor(fx).astype(int), np.floor(fy).astype(int)
    u, v = fx - a, fy - b
    g = np.vectorize(lambda i, j: d.get((int(i), int(j)), 0.0), otypes=[float])
    return g(a, b) * (1 - u) * (1 - v) + g(a + 1, b) * u * (1 - v) + g(a, b + 1) * (1 - u) * v + g(a + 1, b + 1) * u * v


def stage(kit: Path, at: Path) -> Path:
    """The kit's portable source set staged once, as its new-site does (tools/city.py site_sources)."""
    src = at / "src"
    if not (src / "settlement.py").exists():
        (at / "materials").mkdir(parents=True, exist_ok=True)
        src.mkdir(parents=True, exist_ok=True)
        code = ("import sys,shutil;sys.path.insert(0,'tools');import city;from pathlib import Path\n"
                f"[shutil.copyfile(s,Path({str(src)!r})/s.name) for s in city.site_sources()]\n"
                f"shutil.copyfile(city.ROOT/'kits/materials/scales.json',{str(at / 'materials/index.json')!r})")
        subprocess.run([str(KITPY), "-c", code], cwd=kit, check=True)
    return src



# ---------- the verge: the seam where a kit road's edge meets the land, dressed along its length ----------
# The palette: held ground cover of the world's own flora set (out/newworld/plugin/refs/flora), weighted; the wet
# palette where the land by the edge is wet or barely over the water. A road's edge is found from its own triangles
# (walked out from the spine until the road ends), and each piece stands just past it on the land as patched.
VERGE_DRY = (("Black Marsh.esm:01braken", 3), ("Black Marsh.esm:01largefern", 2), ("Black Marsh.esm:01chickweed", 3),
             ("King of the Murkmire.esp:ArgoniaFernCluster02A", 2), ("King of the Murkmire.esp:ArgoniaFernCluster02C", 2),
             ("King of the Murkmire.esp:ArgoniaFern02", 2))
# no rock pile: a verge stands where the road's paint may reach, and a collidable piece there cuts the walked road
VERGE_WET = (("Black Marsh.esm:001reed", 5), ("Black Marsh.esm:01braken", 2),
             ("King of the Murkmire.esp:ArgoniaBogBeacon01", 1))
VERGE_STEP = 1.1 * UPM        # a verge piece about every metre along each edge, its spacing varied
VERGE_OUT = (0.1 * UPM, 0.8 * UPM)   # how far past the road's edge it stands
VERGE_WET_OVER = 0.6 * UPM    # land this little over the water takes the wet palette
EDGE_MAX = 6.0 * UPM          # past this from the spine no edge is looked for (a bridge, a wall, a span)
SEAM_REACH = 2.0 * UPM        # a seam point is dressed when a verge piece stands this near (tools/places/seams.py)
SEAM_MAX_BARE = 0.25          # a route's seam left bare past this share fails (tools/places/seams.py MAX_BARE)


def edges(G, t: "Tops", s: np.ndarray, step: float) -> list[tuple[np.ndarray, np.ndarray]]:
    """Points of a road's two edges every `step` along its spine, each with its outward normal; none where the
    road holds no edge on the land (over water, on a span, past EDGE_MAX)."""
    sc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s, axis=0).T))])
    ts = np.arange(0.0, sc[-1], step)
    p = np.column_stack([np.interp(ts, sc, s[:, 0]), np.interp(ts, sc, s[:, 1])])
    h = np.gradient(p, axis=0)
    n = np.column_stack([-h[:, 1], h[:, 0]]) / np.maximum(np.hypot(h[:, 0], h[:, 1]), 1e-6)[:, None]
    on = ~np.isnan(t(p))
    out = []
    for side in (1.0, -1.0):
        e = np.full(len(p), np.nan)
        for d in np.arange(1.0 * UPM, EDGE_MAX, 0.25 * UPM):
            q = p + side * n * d
            gone = np.isnan(t(q)) & np.isnan(e) & on
            e[gone] = d
        ok = ~np.isnan(e)
        q = p + side * n * np.nan_to_num(e)[:, None]
        ok &= G.z(q[:, 0], q[:, 1]) >= G.water
        out.append((q[ok], side * n[ok]))
    return out


def verge(out: Path) -> dict:
    """refs/roadverge: the kit roads' edges dressed with held ground cover; the seam measured as the place seams
    tool measures a structure's (a share of each edge with nothing within SEAM_REACH)."""
    import glob
    from scipy.spatial import cKDTree
    G = rp.Ground()
    fl = json.loads((rp.OUT / "refs/flora/bases.json").read_text())["bases"]
    model = {b["ref"]: b["model"] for b in fl}
    rows = [json.loads(ln) for f in glob.glob(str(out / "refs/roadkit/cy*.jsonl")) for ln in open(f)]
    from tools.newworld import edited
    if (mine := edited.roads()) is not None:
        rows = [r for r in rows if r["road"] in mine]
    sp, _, _ = rp.spines()
    by: dict = {}
    for r in rows:
        by.setdefault(r["road"], []).append(placed_tris(r))
    refs, seam = [], {}
    stood = out / "refs/roadverge/manifest.json"
    if mine is not None and stood.exists():        # an edit dresses the roads it names; the rest stay as built (built.keep_outside)
        seam = {k: v for k, v in json.loads(stood.read_text())["seam"].items() if k not in mine}
    for rid, ts in sorted(by.items()):
        if rid not in sp or mine is not None and rid not in mine:
            continue
        t = Tops(np.concatenate(ts))
        R = rp.rng(rid, "verge")
        pts = []
        for q, n in edges(G, t, sp[rid], VERGE_STEP):
            for k, (e, nn) in enumerate(zip(q, n)):
                # the palette's weights drift along the run (a slow field), so the verge changes in stretches
                drift = 0.5 + 0.5 * math.sin(k * VERGE_STEP / (40 * UPM) + R.uniform(0, 0.3))
                c = e + nn * R.uniform(*VERGE_OUT) + R.normal(0, 0.15 * UPM, 2)
                gz = float(G.z(c[:1], c[1:])[0])
                if gz < G.water or G.built(c[0], c[1])[0] or not np.isnan(t(c[None])[0]):
                    continue
                wet = G.wet(c[0], c[1])[0] or gz < G.water + VERGE_WET_OVER
                pal = VERGE_WET if wet else VERGE_DRY
                w = np.array([wt * (1 + (drift if i % 2 else 1 - drift)) for i, (_, wt) in enumerate(pal)], float)
                base = pal[int(R.choice(len(pal), p=w / w.sum()))][0]
                if base not in model:
                    continue
                z = gz + float(patch_dz(c[:1], c[1:])[0])
                refs.append(rp.ref(base, model[base], (c[0], c[1], z), (0.0, 0.0, float(R.uniform(0, 2 * math.pi))),
                                   float(R.uniform(0.8, 1.2)), "road_verge", rid))
                pts.append(c)
        # the seam: each edge point every metre outside the places, dressed when a verge piece stands within
        # SEAM_REACH
        ep = np.concatenate([q for q, _ in edges(G, t, sp[rid], UPM)] or [np.zeros((0, 2))])
        ep = ep[~G.built(ep[:, 0], ep[:, 1])] if len(ep) else ep   # a place's own ground is dressed by its agent
        if len(ep):
            d = cKDTree(np.array(pts)).query(ep)[0] if pts else np.full(len(ep), np.inf)
            seam[rid] = {"seam_m": int(len(ep)), "bare_share": round(float((d > SEAM_REACH).mean()), 3)}
    d = out / "refs/roadverge"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("cy*.jsonl"):
        old.unlink()
    per: dict = {}
    for r in refs:
        per.setdefault(r["cell"][1], []).append(json.dumps(r, separators=(",", ":")))
    h = hashlib.sha256()
    for cy in sorted(per):
        txt = "\n".join(per[cy]) + "\n"
        h.update(txt.encode())
        (d / f"cy{cy:+04d}.jsonl").write_text(txt, encoding="utf-8")
    (d / "bases.json").write_text(json.dumps({"schema": 1, "bases": []}), encoding="utf-8")
    bad = sorted(k for k, v in seam.items() if v["bare_share"] > SEAM_MAX_BARE)
    man = {"build_id": G.build_id, "count": {"road_verge": len(refs)}, "seam": seam,
           "faults": [f"{k}: {seam[k]['bare_share']:.0%} of its edge bare" for k in bad], "shard_sha256": h.hexdigest()[:16]}
    (d / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    return {"refs": len(refs), "routes": len(seam), "bare_share_max": max((v["bare_share"] for v in seam.values()), default=0),
            "faults": man["faults"]}

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("sites")
    a.add_argument("--out", type=Path, required=True)
    a.add_argument("--only", nargs="*", default=())
    b = sub.add_parser("build")
    b.add_argument("dir", type=Path)
    b.add_argument("--only", nargs="*", default=())
    c = sub.add_parser("lay")
    c.add_argument("dir", type=Path)
    c.add_argument("--out", type=Path, default=rp.OUT)
    g = sub.add_parser("patches")
    g.add_argument("--routes", nargs="*", default=(), help="work these routes out again even if their key stands")
    sub.add_parser("current", help="exit 0 when the generated layer stands on today's level lines and rule")
    lv = sub.add_parser("levels")
    lv.add_argument("dir", type=Path)
    v = sub.add_parser("verge")
    v.add_argument("--out", type=Path, default=rp.OUT)
    vc = sub.add_parser("vcheck")
    vc.add_argument("--out", type=Path, default=rp.OUT)
    k = sub.add_parser("check")
    k.add_argument("dir", type=Path)
    k.add_argument("--out", type=Path, default=rp.OUT)
    x = ap.parse_args(argv)
    from tools.newworld import edited
    if (mine := edited.roads()) is not None:        # an edit builds the roads it names and no other
        if x.cmd in ("sites", "build"):
            x.only = sorted(mine) or ["none"]
        elif x.cmd == "patches":
            x.routes = sorted(mine)
    if x.cmd == "vcheck":
        man = json.loads((x.out / "refs/roadverge/manifest.json").read_text())
        print(f"roadkit vcheck: {man['count']['road_verge']} verge pieces, {len(man['faults'])} routes too bare")
        for f in man["faults"]:
            print("  fault:", f)
        return 1 if man["faults"] else 0
    if x.cmd == "verge":
        print("roadkit verge:", json.dumps(verge(x.out)))
        return 0
    if x.cmd == "patches":
        print("roadkit patches:", json.dumps(ground_patches(set(x.routes))))
        return 0
    if x.cmd == "current":
        why = layer_current()
        print("roadkit current:", why or "the layer stands")
        return 1 if why else 0
    if x.cmd == "levels":
        print("roadkit levels:", json.dumps(levels(x.dir)))
        return 0
    if x.cmd == "check":
        man = json.loads((x.out / "refs/roadkit/manifest.json").read_text())
        failed = sorted(p.parent.name for p in x.dir.glob("*/failed.json"))
        print(f"roadkit check: {sum(man['count'].values())} refs, {len(man['faults'])} seat faults, "
              f"{len(failed)} routes the kit refused {failed}")
        rows = [json.loads(ln) for f in sorted((x.out / "refs/roadkit").glob("cy*.jsonl")) for ln in open(f)]
        G = rp.Ground()
        banks = bank_faults(G, rows)
        off = stale_lines(G)
        for f in man["faults"][:20] + banks[:40] + [f"route {r}: its committed level line is another spine's: its bed is cut to the "
                                                    "old line (build it, `roadkit levels`, commit)" for r in off]:
            print("  fault:", f)
        print(f"roadkit check: {len(banks)} stretches standing over the land beside them or walled")
        return 1 if man["faults"] or failed or banks or off else 0
    if x.cmd == "lay":
        man = lay(x.dir, x.out)
        print(f"roadkit: {sum(man['count'].values())} refs, {man['statics']} statics, {len(man['faults'])} faults")
        for f in man["faults"][:20]:
            print("  fault:", f)
        return 0
    if x.cmd == "sites":
        rs = sites(x.out, x.only)
        print(f"roadkit: {len(rs)} routes, {sum(len(s) for s in rs.values()) * rp.STEP / UPM / 1000:.1f} km")
        return 0
    src, writer = prepare()
    only = set(x.only)
    for attempt in range(TRIES):     # a refused route is drawn again with coarser stations and built again
        failed = []
        for d in sorted(p for p in x.dir.resolve().iterdir() if (p / "route.json").exists()):
            if only and d.name not in only:
                continue
            res = build_one(d, writer, src)
            print(json.dumps(res), flush=True)
            if "failed" in res:
                failed.append(d.name)
        if not failed or attempt == TRIES - 1:
            break
        sites(x.dir, failed)
        only = set(failed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
