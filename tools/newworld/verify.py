"""The new world's off-game read-back (nw-02 step 12): every owner requirement checked with a number, on the files the
game consumes, and a PASS/FAIL table.

    python3 -m tools.newworld.verify [--plugin out/newworld/plugin] [--out out/newworld/verify] [--no-dump]
                                     [--only GROUP,...] [--skip GROUP,...]
    tooling/job_guard.sh run nw-verify -- python3 -m tools.newworld.verify      (about 3 min on the full world)

The rows are in groups, each named for what it judges (GROUPS: the group and whose output it reads). `--only` runs
the named groups and writes `report-only-<groups>.md/.json`; `--skip` leaves groups out of the report. A group that
reads no ESM (`relief`) runs before the ESM is written: tools/newworld/worldfile.py runs it straight after the land
shards, the ESM's groups after the world file, and leaves the groups of other machines' work (`lod`, `deploy`,
`places`) to the recipes that do that work.

Read: ArgoniaNewWorld.esm (through `ArgoniaPlugin nwverify dump`: masters, links, cells, LAND, layers, water, regions,
climate, navmesh, every placed object with the LAND's ground under it), the NewWorld profile's laid-file record
(~/.argonia/stack/installed-NewWorld.json) and its mods and archives (models and textures resolve), the LOD listing
fetched from the play machine (out/newworld/lod/files.txt), the .lod settings and the map data. The intent the files
are judged against: the land manifest's grid, cells.json (water kind and region per cell), water_flow_cells.json
(cells where water flows), margin_cells.json, the road and landcover rasters (through the placement checks, run over
the refs read back from the ESM, not over the placer's shards) and the navmesh build's check.json (seams,
connectivity, settlement paths).

Out: <out>/report.md (the table), <out>/report.json, <out>/dump/ (the ESM facts), <out>/refs/check.json. Exit 1 when
any row FAILs. A row that cannot be measured is a FAIL naming what is missing, never a crash.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import traceback
from collections import Counter
from pathlib import Path

from tools.newworld.music import readback as music_readback  # loaded here, so the small world reroots its places table


def behaves_as_authored(b: dict, auth: dict) -> list[str]:
    """How a built creature's behaviour (eco_npcs.tsv row) differs from its author's record (eco_authored.tsv row) with
    its kind's override applied (`override`, JSON of aggression, confidence, ring): [] when it behaves as authored."""
    import json as _j
    want = {k: auth[k] for k in ("aggression", "confidence", "assistance", "aggro_radius", "warn", "warn_or_attack", "attack")}
    ov = _j.loads(auth["override"]) if auth.get("override") else {}
    if ov:
        want.update({k: ov[k] for k in ("aggression", "confidence") if k in ov})
        if "ring" in ov:
            r = ov["ring"]
            want["aggro_radius"] = str(isinstance(r, list))
            if isinstance(r, list):
                want.update(warn=str(r[0]), warn_or_attack=str(r[1]), attack=str(r[2]))
    elif auth.get("ai_template") == "True":
        return []     # the author's AI comes from a template the copy keeps
    if want.get("aggro_radius") != "True":
        for k in ("warn", "warn_or_attack", "attack"):
            want.pop(k, None)
    return [f"{k} {b.get(k)} (authored {want[k]})" for k in want if b.get(k) != want[k]]


REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "out/newworld"
STACK = Path(os.environ.get("ARGONIA_STACK") or Path.home() / ".argonia/stack")
DATA = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games/skyrimse")) / "Data"
BIN = REPO / "out/tools/ArgoniaPlugin-verify"
MASTERS = ["Skyrim.esm", "Update.esm", "Black Marsh.esm"]
# a master the file may have: smithing.py holds off two of its cooking recipes (003543, 003544) by overriding them, and the
# game's own files load before every mod (the machine's load order as read, play-machine-deps.json, lists it fourth)
MASTERS_ALSO = ["HearthFires.esm"]
ESM = "ArgoniaNewWorld.esm"
FLOWER_GRASS_DENSITY = 40   # Flower Fields copies thinned to King of the Murkmire's flower grasses (docs/design/dressing.md); NewWorld.cs FlowerGrassDensity
GRASS_SHARE_MIN = 0.80   # land quadrants (mean height above water) with a grass-bearing texture layer
REFS_CAP = 162           # natural refs in a cell: vanilla's forested max
JACCARD_MAX = 0.60       # two regions' base sets: the most they may share (the place step reports 0.58, two sea regions)
PATHS_MIN = 20           # settlement-pair paths the navmesh check must have found
FLOW = re.compile(r"(River|Creek)WaterFlow", re.I)
BLEND = re.compile(r"^ANW_WaterBlend_(.+)_\d{4,}$")    # a graded seam cell: its own type's editor id, look mixed


def own_type(edid: str) -> str:
    """A cell's water type as its kind and flow: a blend record (ArgoniaPlugin WaterBlend.cs) counts as its own type."""
    m = BLEND.match(edid or "")
    return m.group(1) if m else edid
MIST = re.compile(r"^FXMist", re.I)
# group -> whose output it reads: the terrain build, the written ESM, or work done after it on other machines
GROUPS = {"plugin": "esm", "land": "esm", "textures": "esm", "water": "esm", "refs": "esm", "ecology": "esm", "mist": "esm",
          "atmosphere": "esm", "height fog": "esm", "relief": "terrain", "navmesh": "esm", "lod": "lod", "map": "esm",
          "start": "esm", "deploy": "deploy", "places": "places", "music": "esm", "location": "esm", "worldspaces": "esm"}


LIST_N = 12   # a failing row names this many of its items (with ids and positions), then the count of the rest


def listed(items, n: int = LIST_N) -> str:
    """What a failing row holds, said: its first n items and the count of the rest (the owner, 2026-12-10: "This check
    should be made to record what is there")."""
    items = [str(x) for x in items]
    return ", ".join(items[:n]) + (f" (+{len(items) - n} more)" if len(items) > n else "")


def failing_lines(text: str) -> list[str]:
    """The lines of a sub-check's output that name a fault (FAIL, missing, not ...), for a row's detail."""
    return [ln.strip() for ln in text.splitlines() if ln.strip() and any(w in ln.lower() for w in
            ("fail", "missing", "not ", "no ", "lacks"))]


class Report:
    def __init__(self):
        self.rows: list[dict] = []
        self.by_group: dict[str, list[dict]] = {}   # the rows each group gave

    def row(self, area: str, req: str, value, ok: bool | None, detail: str = ""):
        self.rows.append({"area": area, "requirement": req, "value": value,
                          "result": "PASS" if ok else "FAIL", "detail": detail})

    def fail(self, area: str, req: str, missing: str):
        self.row(area, req, "-", False, missing)

    def md(self) -> str:
        n = Counter(r["result"] for r in self.rows)
        out = [f"# New world read-back ({time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC)", "",
               f"{n['PASS']} PASS, {n['FAIL']} FAIL of {len(self.rows)}.", "",
               "| Area | Requirement | Value | Result | Detail |", "|---|---|---|---|---|"]
        for r in self.rows:
            v = json.dumps(r["value"]) if not isinstance(r["value"], str) else r["value"]
            out.append(f"| {r['area']} | {r['requirement']} | {v} | **{r['result']}** | {r['detail'].replace('|', '/')} |")
        return "\n".join(out) + "\n"


def section(rep: Report, area: str, want=None):
    """Run one group of checks (when `want` selects it); an exception becomes a FAIL row naming it, never a crash."""
    def wrap(fn):
        if want is not None and area not in want:
            return fn
        n0 = len(rep.rows)
        try:
            fn()
        except BaseException as e:  # SystemExit from a reused tool included
            if isinstance(e, KeyboardInterrupt):
                raise
            rep.fail(area, "(group could not run)", f"{type(e).__name__}: {str(e)[:300]}")
            traceback.print_exc()
        rep.by_group[area] = rep.rows[n0:]
        return fn
    return wrap


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


# ---- the ESM facts

def marker_row(H: dict, plan: dict, markers: list[dict], main: str | None) -> tuple:
    """Each worldspace's persistent cell holds the map markers of the places it owns (worldspaces.of_place; a place the
    plan does not know is the mainland's), and the world file holds exactly the markers the map data gives (no count kept
    here: the places give the number)."""
    from tools.newworld import worldspaces as W
    want = Counter(W.of_place(plan, m["place"]) or main for m in markers) if plan else Counter({main: len(markers)})
    got = {x["edid"]: x.get("map_markers", 0) for x in H.get("worlds") or []} or {main: (H.get("world") or {}).get("map_markers", 0)}
    bad = {e: f"{got.get(e, 0)}/{want.get(e, 0)}" for e in set(want) | set(got) if got.get(e, 0) != want.get(e, 0)}
    return (f"map markers in each worldspace's persistent cell, by the places it owns ({len(markers)} in all)",
            "; ".join(f"{e} {got.get(e, 0)}/{want.get(e, 0)}" for e in sorted(set(want) | set(got))),
            not bad and sum(got.values()) == len(markers), f"wrong: {bad}" if bad else "")


def cover_rows(H: dict, cells: dict) -> list[tuple]:
    """Every cell row reads cells.tsv, which holds each worldspace's own (played) cells and no scenery copy: this proves
    it holds all of them, per worldspace; and that each worldspace's scenery copies are looked at, never played."""
    worlds = H.get("worlds") or []
    if len(worlds) < 2:
        return []
    got = Counter(c.get("worldspace") for c in cells.values())
    bad = {w["edid"]: f"{got.get(w['edid'], 0)}/{w.get('own_cells', 0)}" for w in worlds
           if got.get(w["edid"], 0) != w.get("own_cells", 0)}
    rows = [("the cell rows judge every worldspace's own cells, no scenery copy among them",
             "; ".join(f"{w['edid']} {got.get(w['edid'], 0)}/{w.get('own_cells', 0)}" for w in worlds),
             not bad and sum(got.values()) == len(cells), f"wrong: {bad}" if bad else "")]
    dirty = {w["edid"]: {k: v for k, v in (w.get("scenery_dirty") or {}).items() if v} for w in worlds}
    dirty = {e: d for e, d in dirty.items() if d}
    known = all("scenery_dirty" in w for w in worlds)
    rows.append(("nothing playable beyond a border: no scenery copy holds a walking mesh, an actor, a door, a map marker or a persistent ref",
                 "; ".join(f"{w['edid']} {w.get('scenery_cells', 0)} scenery" for w in worlds), known and not dirty,
                 f"dirty: {dirty}" if dirty else "" if known else "the dump predates scenery_dirty"))
    return rows


def region_rows(H: dict, intent: dict | None, plan: dict, main: str | None) -> list[tuple]:
    """The world's REGNs judged by what each worldspace is by design: the mainland holds one REGN per research region
    (ANW_Region_<id>); an isle holds a copy (ANW_Region_<id>_<isle>, its worldspace) of each research region the cells
    of its scenery box use (its own and the mainland's it shows as scenery), carrying the original's weathers, music, map name and sounds; a city's or town's music region carries sound
    data alone; and each worldspace has exactly one border region, flagged as a border, with no weathers."""
    out = []
    regions = H.get("regions") or []
    by = {r["edid"]: r for r in regions}
    rid = lambda k: "ANW_Region_" + k.replace("-", "_")
    want = {rid(k) for k in (intent or {}).get("regions", {})}
    isles = plan.get("isles", []) if plan.get("split", True) else []
    copies = {}   # copy edid -> (original edid, isle edid)
    for s in isles:   # its own cells and the scenery copies of the mainland's cells around it (NewWorldWorldspaces.cs IsleRegions)
        x0, y0, x1, y1 = s.get("scenery_box") or s["box"]
        used = {c["region"] for k, c in (intent or {}).get("cells", {}).items() if c.get("region")
                and x0 <= int(k.split(",")[0]) <= x1 and y0 <= int(k.split(",")[1]) <= y1}
        for u in used:
            copies[rid(u) + "_" + s["id"]] = (rid(u), s["edid"])
    regs = [r for r in regions if r["edid"].startswith("ANW_Region_")]
    have = {r["edid"] for r in regs}
    miss, extra = sorted((want | set(copies)) - have), sorted(have - want - set(copies))
    dup = sorted(e for e, n in Counter(r["edid"] for r in regs).items() if n > 1)
    out.append(("REGN per research region: the mainland's one each, an isle's copy of each its scenery box uses",
                f"{len(have & want)}/{len(want)} research, {len(have & set(copies))}/{len(copies)} isle copies",
                bool(want) and not miss and not extra and not dup,
                f"missing {miss[:3]}, unplanned {extra[:3]}, twice {dup[:3]}" if miss or extra or dup else
                "" if want else "no REGN in the ESM yet (world/cells.py regions not written)"))
    noweather = [r["edid"] for r in regs if not r["weathers"]]
    out.append(("every research region's REGN has a weather list", len(noweather), bool(regs) and not noweather, f"e.g. {noweather[:3]}"))
    keys = ("weathers", "music", "map_name", "sound_priority", "sounds")
    differ = [c for c, (o, ws) in copies.items() if c in by and o in by and
              ([by[c].get(k) for k in keys] != [by[o].get(k) for k in keys] or by[c].get("worldspace") != ws)]
    out.append(("each isle's copy of a region carries its original's weathers, music, map name and sounds, in the isle's worldspace",
                f"{len(copies) - len(differ)}/{len(copies)}", not differ, f"differ: {differ[:3]}" if differ else ""))
    mus = [r for r in regions if r["edid"].startswith("ANW_RegionMus_")]
    withw = [r["edid"] for r in mus if r["weathers"]]
    borders = [r for r in regions if r.get("border") or r["edid"].endswith("BorderRegion")]
    other = [r["edid"] for r in regions if r not in regs and r not in mus and r not in borders]
    out.append(("every city's or town's music region has no weather list (the research region's weather holds), and no REGN is of another kind",
                f"{len(mus)} music, {len(withw)} with weathers, {len(other)} other", not withw and not other,
                f"e.g. {(withw + other)[:3]}" if withw or other else ""))
    worlds = [main] + [s["edid"] for s in isles]
    per = Counter(r.get("worldspace") for r in borders)
    badb = [r["edid"] for r in borders if not r.get("border") or r.get("weathers") or r.get("worldspace") not in worlds]
    out.append(("each worldspace has exactly one border region, flagged as a border, with no weathers",
                f"{len(borders)} for {len(worlds)} worldspaces", not badb and all(per[e] == 1 for e in worlds) and len(borders) == len(worlds),
                f"wrong {badb[:3]}; per worldspace {dict(per)}" if badb or any(per[e] != 1 for e in worlds) else ""))
    return out


def dump(plugin: Path, out: Path) -> None:
    env = dict(os.environ, DOTNET_ROOT=str(Path.home() / ".dotnet"), DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")
    env["PATH"] = f"{Path.home() / '.dotnet'}:{env['PATH']}"
    # every dotnet build of tools/ArgoniaPlugin shares its obj/ folder: builds that overlap (a lane's, the tools stage, a
    # second read-back) corrupt each other's, so this one takes the file lock the others take, and its output is kept
    import fcntl
    lock = Path.home() / ".argonia/dotnet-build.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    with open(lock, "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        for attempt in (1, 2):
            b = subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(BIN), str(REPO / "tools/ArgoniaPlugin"), "-v", "q", "-nologo"],
                               env=env, capture_output=True, text=True)
            if b.returncode == 0:
                break
        else:
            print((b.stdout + b.stderr)[-2000:], file=sys.stderr)
            raise subprocess.CalledProcessError(b.returncode, b.args)
    subprocess.run(["dotnet", str(BIN / "ArgoniaPlugin.dll"), "nwverify", "dump", str(plugin / ESM), str(DATA), str(out / "dump")],
                   check=True, env=env)


def read_cells(d: Path) -> dict:
    with open(d / "cells.tsv", newline="") as f:
        return {(int(r["x"]), int(r["y"])): r for r in csv.DictReader(f, delimiter="\t")}


def read_refs(d: Path) -> list[dict]:
    with gzip.open(d / "refs.tsv.gz", "rt", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


# ---- resolution in the NewWorld profile

class Assets:
    """Every file the NewWorld profile lays (installed-NewWorld.json) plus every archive it loads, lower-case keys."""

    def __init__(self):
        from tools.navmesh import bsa
        rec = STACK / "installed-NewWorld.json"
        self.record = jload(rec) if rec.exists() else None
        self.loose = set(self.record["files"]) if self.record else set()
        self.archived: set[str] = set()
        mods = STACK / "MO2/mods"
        ml = STACK / "MO2/profiles/NewWorld/modlist.txt"
        order = [ln[1:].strip() for ln in ml.read_text(errors="replace").splitlines() if ln.startswith("+")] if ml.exists() else []
        paths = [p for m in order for p in sorted((mods / m).glob("*.bsa"))] + sorted(DATA.glob("*.bsa"))
        for p in paths:
            try:
                self.archived |= set(bsa.Archive(bsa.local(p)).files)
            except (ValueError, OSError):
                continue
        for m in order:  # loose files of mods not in the record (hand-laid asset folders)
            root = mods / m
            if root.is_dir() and not self.record:
                self.loose |= {str(f.relative_to(root)).lower().replace("/", "\\") for f in root.rglob("*") if f.is_file()}

    def has(self, path: str) -> bool:
        k = path.replace("/", "\\").lower().lstrip("\\")
        return k in self.loose or k.replace("\\", "/") in self.archived


MESHES = re.compile(r"^[\\/]?meshes[\\/]", re.I)


def nif_textures(raw: bytes) -> set[str]:
    return {m.decode("latin-1").lower().replace("/", "\\") for m in re.findall(rb"[\x21-\x7e][\x20-\x7e]{2,}\.dds", raw, re.I)}


# ---- the checks

# ---- keyed groups: a group whose code and build are unchanged since it was green is not run again
#
# Told the build it judges (NW_CHECK_KEY, by tools/newworld/worldfile.py: the read-back stage's build key), each group is
# keyed by that build, the dump, and its own code (the group's rows in run(), run()'s shared lines, and every
# definition and module of ours they use: tools/newworld/codekey.py). A green group's key and rows are kept in
# <out>/groups.json; a group whose key stands gives its kept rows without running. The dump is kept beside its key
# (the world file's digest, the dumper's sources and the game's masters) and made again only when that key moves.

def _sha(*parts) -> str:
    h = hashlib.sha256()
    for x in parts:
        h.update(str(x).encode() + b"\0")
    return h.hexdigest()[:20]


def group_keys(groups, check_key: str, dump_key: str, me: Path = Path(__file__), repo: Path = REPO) -> dict[str, str]:
    import ast
    from tools.newworld import codekey
    tree = ast.parse(me.read_text(encoding="utf-8"))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run")

    def group_of(node) -> str | None:
        for d in getattr(node, "decorator_list", []):
            if isinstance(d, ast.Call) and getattr(d.func, "id", "") == "section" and len(d.args) > 1 \
                    and isinstance(d.args[1], ast.Constant):
                return d.args[1].value
        return None
    shared = [n for n in fn.body if group_of(n) is None]
    out = {}
    for g in groups:
        own = [n for n in fn.body if group_of(n) == g]
        out[g] = _sha(check_key, dump_key if GROUPS[g] == "esm" else "", codekey.names_code(me, own + shared, repo, leave=("run",)))
    return out


def dump_key(plugin: Path) -> str:
    """The dump's key: the world file's digest, the dumper's sources and the game's masters as they stand."""
    esm = plugin / ESM
    if not esm.exists():
        return "absent"
    h = hashlib.sha256()
    with open(esm, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    src = sorted((REPO / "tools/ArgoniaPlugin").glob("*.cs")) + sorted((REPO / "tools/ArgoniaPlugin").glob("*.csproj"))
    masters = [f"{m.name}:{m.stat().st_size}:{m.stat().st_mtime_ns}" for m in sorted(DATA.glob("*.esm"))] if DATA.exists() else []
    return _sha(h.hexdigest(), *(hashlib.sha256(f.read_bytes()).hexdigest() for f in src), *masters)


def run(plugin: Path, out: Path, do_dump: bool = True, only: set | None = None, skip: set | None = None) -> int:
    t0 = time.time()
    out.mkdir(parents=True, exist_ok=True)
    rep = Report()
    d = out / "dump"
    want = (set(only) if only else set(GROUPS)) - set(skip or ())
    name = "report-only-" + "-".join(sorted(want)).replace(" ", "_") if only else "report"
    check_key = os.environ.get("NW_CHECK_KEY", "")
    kept_file = out / "groups.json"
    kept = jload(kept_file) if check_key and kept_file.exists() else {}
    dkey = dump_key(plugin) if do_dump else ""
    keys = group_keys(sorted(want), check_key, dkey) if check_key else {}
    stand = sorted(g for g in want if keys and (kept.get(g) or {}).get("key") == keys[g])
    for g in stand:
        rep.rows += kept[g]["rows"]
    if stand:
        print(f"verify: {len(stand)} groups stand (their code and the build unchanged since green): {', '.join(stand)}")
    want -= set(stand)
    if not want:
        return finish(rep, out, t0, name)
    man = jload(plugin / "land/manifest.json")
    g = man["grid"]
    if all(GROUPS[a] == "terrain" for a in want):   # no row reads the ESM: the land's cells stand for its cells
        H, refs = {}, []
        cells = {(x, y): {"h_max": ""} for y in range(g["cy_bottom"], g["cy_top"] + 1) for x in range(g["cx0"], g["cx1"] + 1)}
    else:
        if not (plugin / ESM).exists():
            rep.fail("plugin", "ArgoniaNewWorld.esm built", f"{plugin / ESM} missing: tools/newworld/edit.sh write")
            return finish(rep, out, t0, name)
        if do_dump and (d / "key.txt").exists() and (d / "key.txt").read_text().strip() == dkey and (d / "refs.tsv.gz").exists():
            print(f"verify: the dump stands (the world file and the dumper unchanged): {d}")
        elif do_dump:
            try:
                (d / "key.txt").unlink(missing_ok=True)
                dump(plugin, out)
                (d / "key.txt").write_text(dkey + "\n")
            except subprocess.CalledProcessError as e:
                rep.fail("plugin", "ESM loads in Mutagen", f"nwverify dump failed (exit {e.returncode}); see the log")
                return finish(rep, out, t0, name)
        H = jload(d / "header.json")
        cells = read_cells(d)
        refs = read_refs(d)
    water_h = g.get("water", 0)
    intent = jload(plugin / "cells.json") if (plugin / "cells.json").exists() else None
    land = {k for k, c in cells.items() if c["h_max"] and float(c["h_max"]) > water_h}
    placed = [r for r in refs if r["edid"] not in ("MapMarker", "COCMarkerHeading")]   # markers: the map and teleports rows
    mist = [r for r in placed if MIST.match(r["edid"] or "")]
    natural = [r for r in placed if not MIST.match(r["edid"] or "")]

    @section(rep, "ecology", want)
    def _ecology():
        ecology_rows(rep, plugin, d)

    @section(rep, "plugin", want)
    def _plugin():
        rep.row("plugin", "ESM loads in Mutagen with 0 errors", len(H["errors"]), not H["errors"], "; ".join(H["errors"][:3]))
        rep.row("plugin", "ESM flag set", H["esm_flag"], H["esm_flag"])
        m = H["masters"]
        extra, miss = [x for x in m if x not in (*MASTERS, *MASTERS_ALSO)], [x for x in MASTERS if x not in m]
        rep.row("plugin", "masters are Skyrim.esm, Update.esm, Black Marsh.esm, and HearthFires.esm for the recipes held off, only", m, not extra and not miss,
                (f"extra {extra} " if extra else "") + (f"missing {miss}" if miss else ""))
        rep.row("plugin", "no link into KotM/TS/Depths or any non-master", H["foreign_links"], H["foreign_links"] == 0,
                "; ".join(H["foreign_examples"][:3]))
        rep.row("plugin", "every link resolves in the masters or ours", H["unresolved_links"], H["unresolved_links"] == 0,
                "; ".join(H["unresolved_examples"][:3]))

    @section(rep, "land", want)
    def _land():
        exp = {(x, y) for y in range(g["cy_bottom"], g["cy_top"] + 1) for x in range(g["cx0"], g["cx1"] + 1)}
        have = {k for k, c in cells.items() if c["land"] == "1"}
        miss = sorted(exp - have)
        rep.row("land", "every cell of the grid has LAND", f"{len(have & exp)}/{len(exp)}", not miss,
                f"missing e.g. {miss[:5]}" if miss else "")

    @section(rep, "textures", want)
    def _tex():
        lt = H["ltex"]
        rep.row("textures", "ground textures (LTEX) in the ESM", len(lt), len(lt) > 1,
                "" if len(lt) > 1 else "no LTEX of ours: the ground paint (world/texture.py) is not written into the ESM yet")
        if lt:
            A = assets()
            def tex_path(d):  # the dump gives the data-relative path ("Textures/..."), the TXST field omits it
                d = d.replace("/", "\\")
                return d if d.lower().startswith("textures\\") else "textures\\" + d
            bad = [t["edid"] for t in lt if not t["diffuse"] or not A.has(tex_path(t["diffuse"]))]
            rep.row("textures", "every LTEX diffuse resolves in the NewWorld profile", len(bad), not bad, f"e.g. {bad[:5]}")
        lq = sum(int(c["land_quads"] or 0) for c in cells.values())
        gq = sum(int(c["grass_quads"] or 0) for c in cells.values())
        share = round(gq / lq, 3) if lq else 0.0
        rep.row("textures", f"GRAS coverage: land quadrants with a grass-bearing layer >= {GRASS_SHARE_MIN}", share,
                share >= GRASS_SHARE_MIN, f"{gq}/{lq} quadrants; {sum(1 for t in lt if t['grasses'])} LTEX carry GRAS")
        gd = H.get("grass_density", {})
        thick = flower_grass_thick(gd)
        rep.row("textures", f"Flower Fields grass copies at density <= {FLOWER_GRASS_DENSITY} (no carpets)", len(thick), not thick,
                f"e.g. {thick[:4]}" if thick else f"{len(gd)} GRAS in the file")
        from tools.newworld.world import texcheck
        if not (plugin / "tex/manifest.json").exists():
            rep.fail("textures", "texture edge and swathe metrics", "out/newworld/plugin/tex/manifest.json missing: run world/texture.py")
            return
        tc = texcheck.check(plugin)
        (out / "texcheck.json").write_text(json.dumps(tc, indent=1, default=str))
        edge = {k: v for k, v in tc.items() if "step" in k or "edge" in k}
        rep.row("textures", "edge metric (blend step p99 <= 0.41, max <= 0.75, seam <= 3/255)", edge,
                bool(tc.get("pass")), "texcheck.check over the painted shards the ESM was written from")
        fails = tc.get("fails") or []
        rep.row("textures", "no quadrant over six textures (the shader's six slots; a seventh layer is not drawn)",
                tc.get("quadrants_over_cap"), tc.get("quadrants_over_cap") == 0, f"layers per quadrant {tc.get('layers_hist')}")
        rep.row("textures", "roads: ramp, joins between road materials, the spine whole and free of grass (limits from Skyrim's roads)",
                {k: v for k, v in tc.items() if k.startswith("road_") and not k.endswith("_at")},
                not [f for f in fails if f.startswith("road_")], "; ".join(f for f in fails if f.startswith("road_")))
        rep.row("textures", "swathes: how far one ground and one grass list run, worst region (Skyrim's holds: 2.6 to 10.7 m at p90)",
                {k: v for k, v in tc.items() if k.startswith("run_")},
                not [f for f in fails if f.startswith("run_")], "; ".join(f for f in fails if f.startswith("run_")))
        rep.row("textures", "swathe metric (one material's share of any 1 km of land <= 0.40)", tc.get("swathe_max_1km_land"),
                tc.get("swathe_max_1km_land") is not None and tc["swathe_max_1km_land"] <= 0.40,
                f"{tc.get('swathe_material')} at {tc.get('swathe_at_cell')}")

    @section(rep, "water", want)
    def _water():
        if intent is None:
            rep.fail("water", "every water cell's WATR matches its kind", "cells.json missing: run world/cells.py")
            return
        watr = intent["watr"]
        want_ed = {k: (v.get("edid") or v.get("link", "").split(":", 1)[-1]) for k, v in watr.items()}
        world_w = H.get("world", {}).get("water")
        bad, n, ex = 0, 0, []
        for key, c in intent["cells"].items():
            w = c.get("water")
            if not w:
                continue
            x, y = map(int, key.split(","))
            got = own_type((cells.get((x, y)) or {}).get("water") or f"(world) {world_w}")
            n += 1
            if got != want_ed[w]:
                bad += 1
                if len(ex) < 3:
                    ex.append(f"{key} {w}: {got}")
        rep.row("water", "every water cell's WATR matches its kind", f"{n - bad}/{n}", n > 0 and bad == 0,
                ("; ".join(ex) + (" (no XCWT written: cells fall back to the world's water)" if bad == n else "")) if bad else "")
        flow_cells = {tuple(c["cell"]) for c in jload(OUT / "water_flow_cells.json")}
        wrong = [k for k, c in cells.items() if FLOW.search(c["water"] or "") and k not in flow_cells]
        nflow = sum(1 for c in cells.values() if FLOW.search(c["water"] or ""))
        rep.row("water", "flowing water types only in cells where water flows", f"{len(wrong)} of {nflow} flowing cells",
                nflow > 0 and not wrong, f"e.g. {wrong[:4]}" if wrong else ("no flowing WATR in the ESM" if not nflow else ""))
        hw = [k for k, c in cells.items() if c["water_h"] not in ("", str(water_h), f"{water_h}", "0")]
        rep.row("water", f"one water level ({water_h}) everywhere", len(hw), not hw, f"e.g. {hw[:4]}")
        from tools.newworld import water_held  # the classification against the accepted one; the owner's edits
        water_held.rows(rep, OUT / "water_check.json")
        from tools.newworld.world import water_check  # kinds as seen, flow, seams, land against the plane
        water_check.rows(rep, water_check.esm_check(BIN / "ArgoniaPlugin.dll", plugin, DATA, OUT / "water_flow_cells.json", out))

    @section(rep, "refs", want)
    def _refs():
        if not natural:
            rep.fail("refs", "placed trees, plants, rocks, cliffs, road dressing",
                     f"0 placed objects in the ESM ({len(refs)} map markers or markers only): the step 8 refs are not written yet")
            return
        rep.row("refs", "placed objects in the ESM", len(natural), True, ", ".join(f"{k} {v}" for k, v in Counter(r["sig"] for r in natural).most_common(5)))
        unk = [r for r in natural if not r["sig"]]
        rep.row("refs", "every ref's base record resolves", len(unk), not unk, f"e.g. {unk[0]['base']}" if unk else "")
        A = assets()
        from tools.navmesh import meshes
        meshes.PROFILE = "NewWorld"
        rv = meshes.Resolver(DATA, STACK / "MO2")
        models = sorted({MESHES.sub("", r["model"]) for r in placed if r["model"]})  # the dump keeps the data-relative Meshes/
        nomodel = [m for m in models if rv.where(m) is None]
        rep.row("refs", "every ref's base model resolves in the NewWorld profile", f"{len(models) - len(nomodel)}/{len(models)}",
                not nomodel, f"missing e.g. {nomodel[:4]}")
        # only a missing diffuse shows purple: it fails unless the placer's alternate-texture repair covers the shape
        # (bases.json alt_textures, written onto our copy as MODS + TXST); other missing slots are a warning count
        from tools.newworld.place import place as P, texsets
        from tools.newworld import texkey
        texkey.use()   # a folder ending in "textures" (gv_textures) is not the textures folder
        src = plugin / "refs/flora/bases.json"   # the world being read (the small world's own), as place_rows
        src = src if src.exists() else P.REFS / "bases.json"
        fixed = {(MESHES.sub("", b["model"]).lower().replace("/", "\\"), a["shape"]) for b in (jload(src)["bases"] if src.exists() else [])
                 for a in b.get("alt_textures", []) if a["slots"][0]}
        # a sign's own record gives its board's shape (`name:index`, as the audit names it) a diffuse of its own
        fixed |= {(n["model"].lower(), n["shape"]) for n in sign_bases(plugin).values() if n.get("shape") and n.get("diffuse")}
        audit = texsets.Audit(A, P.mod_textures)
        notex, other = Counter(), 0
        for m in models:
            raw = rv.read(m) if m not in nomodel else None
            a = audit.model(raw or b"", P.model_mod(rv, m))
            other += len(a["missing_other"])
            for d in a["missing_diffuse"]:
                if (m.lower().replace("/", "\\"), d["shape"]) not in fixed:
                    notex[d["path"]] += 1
            for r in a["repairs"]:
                if r["slots"][0] and (m.lower().replace("/", "\\"), r["shape"]) not in fixed:
                    notex[r["from"][0]] += 1
        rep.row("refs", "every model's diffuse textures resolve in the NewWorld profile (alt textures applied)", len(notex), not notex,
                f"missing e.g. {list(notex)[:4]}; " * bool(notex) + f"warning: {other} non-diffuse slots missing")
        waves, rest = shore_split(natural)
        shore_row(rep, waves, plugin)
        place_rows(rep, rest, out, plugin)

    @section(rep, "mist", want)
    def _mist():
        if not mist:
            rep.fail("mist", "mist refs over marsh and inland water", "0 FXMist refs in the ESM: the mist refs (refs/mist) are not written yet")
            return
        kinds = {k: c.get("water") for k, c in intent["cells"].items()} if intent else {}
        at_sea = [r for r in mist if kinds.get(f"{r['cx']},{r['cy']}") == "sea" and float(r["ground"]) < water_h]
        rep.row("mist", "mist refs in marsh and inland water", len(mist), len(mist) > 0)
        rep.row("mist", "no mist over the sea", len(at_sea), not at_sea, f"e.g. cell {at_sea[0]['cx']},{at_sea[0]['cy']}" if at_sea else "")
        from tools.newworld.world import mist as mist_rows  # density by water kind and class, strength, height, budget
        for req, v, ok, det in mist_rows.rows(mist, natural, intent["cells"] if intent else {}):
            rep.row("mist", req, v, ok, det)

    @section(rep, "atmosphere", want)
    def _atmo():
        w = H.get("world") or {}
        cw = w.get("climate_weathers") or []
        rep.row("atmosphere", "the world's climate has weathers", f"{w.get('climate')}: {len(cw)}", bool(cw))
        # a research region is ANW_Region_*; a city's or town's music region (ANW_RegionMus_*) carries sound data
        # alone, as Skyrim.esm's town audio regions do (AudioExtTundraCity ...: docs/design/atmosphere.md)
        plan = jload(plugin / "worldspaces.json") if (plugin / "worldspaces.json").exists() else {}
        for req, v, ok, det in region_rows(H, intent, plan, w.get("edid")):
            rep.row("atmosphere", req, v, ok, det)
        nreg = [k for k, c in cells.items() if not c["region"]]
        rep.row("atmosphere", "every cell links a region", f"{len(cells) - len(nreg)}/{len(cells)}", not nreg,
                f"cells with no region: {listed(f'{k[0]},{k[1]}' if isinstance(k, tuple) else k for k in sorted(nreg))}" if nreg else "")
        from tools.newworld import atmosphere  # our weathers read back: fields, region lists, climate, distinct, warm
        for req, v, ok, det in atmosphere.rows(plugin):
            rep.row("atmosphere", req, v, ok, det)

    @section(rep, "music", want)
    def _music():
        readback = music_readback  # what plays where, and combat in the world (walk 2 L9, L14)
        for req, v, ok, det in readback.music_rows(H, cells, assets().has):
            rep.row("music", req, v, ok, det)
        for req, v, ok, det in readback.place_rows(H, cells, assets().has, readback.expected_places()):
            rep.row("music", req, v, ok, det)
        for req, v, ok, det in readback.alarm_rows(H):
            rep.row("music", req, v, ok, det)

    @section(rep, "location", want)
    def _location():
        readback = music_readback  # the region's name where the player is told it (walk 2 L29)
        lp = plugin / "map/locations.json"
        places = json.loads(lp.read_text())["locations"] if lp.exists() else None
        for req, v, ok, det in readback.location_rows(H, cells, places):
            rep.row("location", req, v, ok, det)

    @section(rep, "worldspaces", want)
    def _worldspaces():
        from tools.newworld import worldspaces as W
        for req, v, ok, det in W.readback_rows(plugin, H):
            rep.row("worldspaces", req, v, ok, det)
        for req, v, ok, det in cover_rows(H, cells):
            rep.row("worldspaces", req, v, ok, det)

    @section(rep, "height fog", want)
    def _cs_fog():
        from tools.newworld import atmosphere_cs  # Community Shaders' per-weather height fog, NewWorld profile only
        for req, v, ok, det in atmosphere_cs.rows(plugin, STACK):
            rep.row("height fog", req, v, ok, det)

    @section(rep, "relief", want)
    def _relief():
        from tools.newworld import terrain_character
        terrain_character.verify_rows(rep, set(cells))

    @section(rep, "navmesh", want)
    def _nav():
        # margin_cells.json and scope_cells.json are in map cells (8192 units, two Skyrim cells a side)
        margin = {tuple(c) for c in jload(OUT / "margin_cells.json")}
        scope = {tuple(c) for c in jload(OUT / "scope_cells.json")}
        need = sorted(k for k in land if (k[0] // 2, k[1] // 2) in scope and (k[0] // 2, k[1] // 2) not in margin)
        miss = [k for k in need if int(cells[k]["navm"] or 0) == 0]
        rep.row("navmesh", "NAVM on every non-margin land cell", f"{len(need) - len(miss)}/{len(need)}", not miss,
                f"missing e.g. {miss[:4]}" if miss else "")
        rep.row("navmesh", "NAVI entries", H["navi"], H["navi"] > 0)
        cj = plugin / "navmesh/check.json"
        if not cj.exists():
            rep.fail("navmesh", "0 seam faults; connectivity; settlement paths", f"{cj.relative_to(REPO)} missing: the full navmesh run is owed")
            return
        c = jload(cj)
        p = c.get("province", {})
        s = p.get("seams", {})
        bad_seams = [f"mismatched at {round(a[0])},{round(a[1])} side {a[2]}" for a in s.get("first_mismatched") or []] + \
                    [f"unmatched at {round(a[0])},{round(a[1])} side {a[2]}" for a in s.get("first_unmatched") or []]
        rep.row("navmesh", "0 seam faults", s.get("mismatched", 0) + s.get("unmatched_segments", 0),
                s.get("mismatched", 0) + s.get("unmatched_segments", 0) == 0,
                (listed(bad_seams) + (f" (of {s.get('mismatched', 0) + s.get('unmatched_segments', 0)})" if bad_seams else ""))
                if s.get("mismatched", 0) + s.get("unmatched_segments", 0) else "")
        # the collision of everything placed reached the voxeliser, and the mesh is cut where the tall things stand
        pl = c.get("placed") or {}
        rep.row("navmesh", "placed objects fed to the navmesh = the shards' collidable refs, above zero",
                f"{pl.get('fed')}/{pl.get('collidable')}", bool(pl.get("fed")) and pl.get("fed") == pl.get("collidable") and not pl.get("unresolved"),
                f"{pl.get('unresolved')} with a mesh not found or not read" if pl.get("unresolved") else
                ("" if pl else "check.json has no 'placed': the navmesh was built without the placed refs"))
        st = pl.get("stands_tall") or {}
        rep.row("navmesh", f"a hole in the navmesh where a placed thing taller than an actor stands (share >= {pl.get('hole_min')})",
                st.get("share"), (st.get("share") or 0) >= (pl.get("hole_min") or 1), f"{st.get('in_a_hole')} of {st.get('probed')} probed")
        comp = p.get("components", {})
        # islands across water cannot join the main component; the share is of the main landmass's walkable area
        main_m2, cut_m2 = comp.get("main_m2") or 0, comp.get("cut_off_m2") or 0
        share = round(main_m2 / (main_m2 + cut_m2), 4) if main_m2 else None
        rep.row("navmesh", "connectivity: main landmass share >= 0.99", share, (share or 0) >= 0.99,
                f"{comp.get('islands')} islands ({comp.get('islands_m2')} m2) apart; {comp.get('cut_off_on_a_main_landmass')} pieces cut off")
        pa = p.get("paths", {})
        no_way = [f"{r.get('from')} to {r.get('to')} ({r.get('straight_m')} m)" for r in pa.get("list") or [] if not r.get("ok")]
        rep.row("navmesh", f"settlement-pair paths ({PATHS_MIN})", f"{pa.get('ok')}/{pa.get('pairs')}",
                (pa.get("pairs") or 0) >= PATHS_MIN and pa.get("ok") == pa.get("pairs"),
                f"no path: {listed(no_way)}" if no_way else "")

    @section(rep, "lod", want)
    def _lod():
        ls = plugin / "map/LODSettings/ArgoniaBlackMarsh.lod"
        rep.row("lod", ".lod settings file (16 bytes)", ls.stat().st_size if ls.exists() else "missing",
                ls.exists() and ls.stat().st_size == 16)
        listing = OUT / "lod/files.txt"
        if not listing.exists():
            rep.fail("lod", "terrain LOD files expected/found per level", "out/newworld/lod/files.txt missing: the LOD run (lod.sh stage) is owed")
            return
        p = subprocess.run([sys.executable, "-m", "tools.newworld.world.mapdata", "check", str(listing), "--plugin", str(plugin)],
                           cwd=REPO, capture_output=True, text=True)
        rep.row("lod", "terrain LOD files expected/found per level", p.stdout.strip().replace("\n", "; "), p.returncode == 0,
                listed(failing_lines(p.stdout + p.stderr)) if p.returncode else "")
        # walk 5 (trees and rocks popping in from nothing): every large base planned for LOD has it in DynDOLOD's output
        logs = OUT / "lod/logs"
        if not (logs / "LODGen_SSE_Export_ArgoniaBlackMarsh.txt").exists() or not (plugin / "map/lodplan.json").exists():
            rep.fail("lod", "every large placed base planned for LOD has it", "DynDOLOD's lists or lodplan.json missing: lod.sh stage owed")
        else:
            p = subprocess.run([sys.executable, "-m", "tools.newworld.world.lodplan", "coverage", str(logs), "--plugin", str(plugin)],
                               cwd=REPO, capture_output=True, text=True)
            rep.row("lod", "every large placed base planned for LOD has it", p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr[-200:],
                    p.returncode == 0, listed(failing_lines(p.stdout + p.stderr)) if p.returncode else "")

    @section(rep, "map", want)
    def _map():
        w = H.get("world") or {}
        nw, se = w.get("map_nw") or [0, 0], w.get("map_se") or [0, 0]
        ok = se[0] > nw[0] and nw[1] > se[1]  # usable size stays 0,0 as on Tamriel; the NW/SE pan box carries the map
        rep.row("map", "world map pan box (WRLD MNAM NW/SE cells)", f"NW{nw} SE{se}", ok,
                "" if ok else "MNAM empty: world.sh's map stage (nwmap apply) has not run on this ESM")
        plan = jload(plugin / "worldspaces.json") if (plugin / "worldspaces.json").exists() else {}
        mks = jload(plugin / "map/markers.json")["markers"] if (plugin / "map/markers.json").exists() else []
        rep.row("map", *marker_row(H, plan, mks, w.get("edid")))
        # walk 5: the map truncated (the box a quarter in), and teleports that landed in the sea
        for mod, args, req in (("tools.newworld.world.mapdata", ["checkmap"], "pan box covers the whole province"),
                               ("tools.newworld.teleports", ["check"], "every teleport lands on land above water in its own cell")):
            p = subprocess.run([sys.executable, "-m", mod, *args, "--plugin", str(plugin)], cwd=REPO, capture_output=True, text=True)
            lines = p.stdout.strip().splitlines() or [p.stderr[-200:]]
            rep.row("map", req, lines[0], p.returncode == 0, "; ".join(x.strip() for x in lines[1:6]))   # each fault, told

    @section(rep, "start", want)
    def _start():
        m = H.get("marker")
        holds = [f"{w.get('edid')} ({(w.get('named') or []).count('ArgoniaNWStart')})" for w in H.get("worlds") or []
                 if "ArgoniaNWStart" in (w.get("named") or [])]
        rep.row("start", "`coc ArgoniaNWStart` names one cell", H.get("start_cells"), H.get("start_cells") == 1,
                "" if H.get("start_cells") == 1 else f"worldspaces naming it: {listed(holds) or 'none'}")
        from tools.newworld import power_slot  # every power of ours in the voice slot (walk fault jal-veesa F060)
        for req, v, ok, det in power_slot.rows(H.get("powers") or []):
            rep.row("start", req, v, ok, det)
        if not m:
            rep.fail("start", "start marker on dry ground", "ArgoniaNWStartMarker not in the ESM")
            return
        ok = m["ground"] > m["water"] and m["ground"] <= m["pos"][2] <= m["ground"] + 64
        rep.row("start", "start marker on dry ground, within 64 units above it", f"z {m['pos'][2]:.0f}, ground {m['ground']:.0f}", ok,
                f"cell {m['cell']}" + ("" if ok else f", at {', '.join(str(round(float(x))) for x in m['pos'])}"))
        # a temporary marker is not loaded at a new game: MQ101's GetFormFromFile finds nothing and the player goes to
        # the main card's start in the barge hold
        rep.row("start", "start marker persistent in the world's persistent cell (a new game's MoveTo reaches it)",
                m.get("persistent"), m.get("persistent") is True,
                "" if m.get("persistent") is True else f"the marker in cell {m.get('cell')} at "
                f"{', '.join(str(round(float(x))) for x in m.get('pos') or [])}")

    @section(rep, "deploy", want)
    def _deploy():
        # Our plugins are laid from C:\argonia\ours (stack.ps1's $OursPlugins), not staged as a mod row, so the deploy is
        # proved by stack.ps1 laying the ESM in the NewWorld profile and by the machine's copy (lod.sh send reads its
        # hash back into verify/play-esm.sha256) being this build.
        ps1 = (Path(__file__).resolve().parents[2] / "infra/gpu-box/stack.ps1").read_text(encoding="utf-8", errors="replace")
        lays = "ours\\newworld\\ArgoniaNewWorld.esm" in ps1 and "$World -eq 'NewWorld'" in ps1
        rep.row("deploy", "stack.ps1 lays ArgoniaNewWorld.esm in the NewWorld profile only", lays, lays,
                "" if lays else "stack.ps1 has no NewWorld-only ours\\newworld\\ArgoniaNewWorld.esm entry")
        shaf = OUT / "verify/play-esm.sha256"
        sha = hashlib.sha256((plugin / ESM).read_bytes()).hexdigest()
        have = shaf.read_text().strip() if shaf.exists() else ""
        rep.row("deploy", "the play machine's ESM is this build", have[:12] or "-", have == sha,
                f"built {sha[:12]}" if have else "no record: run `infra/gpu-box/lod.sh send`")
        pv = OUT / "verify/play-verify.txt"
        rep.row("deploy", "play machine's `stack.py verify --profile NewWorld` record", "found" if pv.exists() else "missing",
                pv.exists() and "FAIL" not in pv.read_text(errors="replace"),
                "" if pv.exists() else f"{pv.relative_to(REPO)}: save the play machine's verify output there after the push")

    @section(rep, "places", want)
    def _places():
        # the place layer (tools/places build/check, docs/design/place-studio.md): rows only once a layer is built
        pl = REPO / "out/places/plugin"
        if not (pl / "build.json").exists():
            return
        b = json.loads((pl / "build.json").read_text())
        from tools.places import worldparts
        from tools.places.plugin_places import all_places
        for pid in all_places(b):
            # current while the world records the place stands on are the file's still, whatever else was rewritten
            why = worldparts.stale(pid, plugin / ESM)
            rep.row("places", f"{pid}: the world records its ground bundle and its build stand on are unchanged",
                    "unchanged" if not why else f"{len(why)} stale", not why, "; ".join(why))
            c = REPO / "out/places/shards" / pid / "check.json"
            if not c.exists():
                rep.fail("places", f"{pid}: every place check green", f"never checked: run `python -m tools.places check {pid}`")
                continue
            r = json.loads(c.read_text())
            if r.get("esp_sha256") != b.get("esp_sha256"):
                rep.row("places", f"{pid}: every place check green", "stale", False,
                        f"the check read another build of the plugin: rerun `python -m tools.places check {pid}`")
                continue
            red = [f"{k} {v['n']}" for k, v in sorted(r["results"].items()) if not v["ok"]]
            rep.row("places", f"{pid}: every place check green", f"{len(r['results']) - len(red)}/{len(r['results'])}", not red,
                    ", ".join(red))

    if check_key:
        for g in want:
            rows = rep.by_group.get(g) or []
            if rows and all(r["result"] == "PASS" for r in rows):
                kept[g] = {"key": keys[g], "rows": rows}
            else:
                kept.pop(g, None)
        kept_file.write_text(json.dumps(kept, indent=1, default=str))
    return finish(rep, out, t0, name)


_ASSETS: list = []


def assets() -> Assets:
    if not _ASSETS:
        _ASSETS.append(Assets())
    return _ASSETS[0]


SHORE_WAVES = {"AMBWaterCoastWavesLP", "AMBWaterCoastWavesDistantLP"}   # world/shore_sound.py MARKERS' editor ids


def shore_split(natural: list[dict]) -> tuple[list[dict], list[dict]]:
    """The shore's wave markers (sound markers on a meshless SOUN base, not a catalogued thing), and the rest."""
    waves = [r for r in natural if r["edid"] in SHORE_WAVES and r["sig"] == "SoundMarker"]
    return waves, [r for r in natural if not (r["edid"] in SHORE_WAVES and r["sig"] == "SoundMarker")]


def shore_row(rep: Report, waves: list[dict], plugin: Path) -> None:
    """The shore's wave markers read back: as many as the shore stage placed (refs/shore/manifest.json)."""
    man = plugin / "refs/shore/manifest.json"
    want = jload(man)["refs"] if man.exists() else 0
    rep.row("refs", "the shore's wave markers: as many as the shore stage placed", f"{len(waves)}/{want}", len(waves) == want,
            "" if man.exists() else "no refs/shore/manifest.json")


def place_rows(rep: Report, natural: list[dict], out: Path, plugin: Path) -> None:
    """The placement checks (tools/newworld/place/checks.py) run over the refs read back from the ESM: the place's refs,
    against the catalogue of the world being read (the small world's own); the dressing range's things (critter
    spawners, signature things, plants) are the dressing stage's and are checked by its own check."""
    from tools.newworld.place import checks
    from tools.newworld.place import place as P
    from tools.newworld import idspace
    dlo, dhi = next((a, b) for n, a, b, *_ in idspace.RANGES if n == "dressing")
    plo, phi = idspace.SPAN["lod-probe"]  # the small world's LOD probe: the LOD stage's, checked by its coverage
    natural = [r for r in natural if not (r.get("fid") and (dlo <= int(r["fid"], 16) <= dhi or plo <= int(r["fid"], 16) <= phi))]
    src = plugin / "refs/flora/bases.json"
    if not src.exists():
        src = P.REFS / "bases.json"
    bases = jload(src)["bases"]
    by_key = {b["key"].lower(): b for b in bases}
    def em(edid, model):  # two sources may share an editor id (BM&V North and Valenwood): the model tells them apart
        return (edid or "").lower(), MESHES.sub("", (model or "").replace("/", "\\")).lower()
    by_edid = {em(b["edid"], b["model"]): b for b in bases}
    Pa = P.Palette(P.World())
    rows, unmapped, unmapped_at = [], 0, []
    # the things the placement seated by their own mesh (step 7: every verge plant, road dressing carried onto the
    # relief): the seating audit judges them, as the place check does, never the catalogued sink window
    mesh_seated = {int(json.loads(ln)["fid"], 16) & 0xFFFFFF for g in (plugin / "refs/flora").glob("cy*.jsonl")
                   for ln in g.read_text().splitlines() if '"seated":true' in ln}
    signs = {k.lower() for k in sign_bases(plugin)}    # the signposts' own records: their stage's check judges them
    for r in natural:
        e = (r["edid"] or "").lower()
        if e in signs:
            continue
        b = by_key.get(r["base"].lower()) or by_edid.get(em(re.sub(r"^anw_[a-z0-9]+_", "", e), r["model"]))  # ForeignCopy: ANW_<initials>_<edid>
        if b is None:
            unmapped += 1
            unmapped_at.append(f"{r.get('edid') or r['base']} in cell {r.get('cx')},{r.get('cy')} at "
                               f"{round(float(r['x']))},{round(float(r['y']))},{round(float(r['z']))}")
            continue
        db = b["db_id"]
        cls = Pa.class_of.get(db, "road_dressing")
        pos = [float(r["x"]), float(r["y"]), float(r["z"])]
        rows.append({"base": b["ref"], "key": b["key"], "db": db, "cls": cls, "cell": [int(r["cx"]), int(r["cy"])],
                     "pos": pos, "rot": [float(r["rx"]), float(r["ry"]), float(r["rz"])], "scale": float(r["scale"]), "model": b["model"],
                     **({"seated": True} if r.get("fid") and int(r["fid"], 16) & 0xFFFFFF in mesh_seated else {})})
    rep.row("refs", "every placed ref maps to a catalogued base", unmapped, unmapped == 0,
            f"not catalogued: {listed(unmapped_at)}" if unmapped_at else "")
    rows = edit_rows(rep, natural, rows, jload(plugin / "land/manifest.json")["grid"])
    # a base the edits seat by its own mesh (placed_edits.jsonl seat rows) sits by that rule, not by its catalogued
    # sink window: the edits check judges it, so the seating row here leaves it out
    from tools.newworld.place import edits as E
    seated = {s.lower() for s in E.seat_rows()}
    # the water plants the edits posed by the surface, as the stage recorded them: never judged by a sink into the bed
    ed = plugin / "refs/flora/edits.json"
    water = jload(ed).get("water", {}) if ed.exists() else {}
    for r in rows:
        b = by_key.get(r["key"].lower()) or {}
        if f"{b.get('plugin', '')}:{b.get('edid', '')}".lower() in seated:
            r["seated"] = True
        if r["db"] in water:
            r["seated"], r["afloat"] = True, water[r["db"]] == "on"
    work = out / "refs"
    work.mkdir(exist_ok=True)
    shutil.copy(src, work / "bases.json")
    checks.run(work, rows)
    c = jload(work / "check.json")
    sw = c["trees_in_standing_water"]
    op = c["open_sides_facing_uphill"]
    pc = c["refs_per_cell"]
    v = c["variety"]
    for req, val, ok in [
        ("no refs on roads", c["refs_on_road_surface"], c["refs_on_road_surface"] == 0),
        ("no trees in flowing water", c["trees_in_flowing_water"], c["trees_in_flowing_water"] == 0),
        ("trees in standing water only per habitat rule", f"{c['trees_in_standing_water_against_rule']} against, {sw['count']} in",
         c["trees_in_standing_water_against_rule"] == 0),
        ("seating error <= 0.45 m (LAND step + quad twist)", c["seating_error_max_m"], "seating_error_max_m" not in c["fails"]),
        ("rocks: no open underside above ground", c["rocks_with_open_underside_above_ground"], c["rocks_with_open_underside_above_ground"] == 0),
        ("cliffs: open sides within 45 deg of uphill >= 95%", f"{op['within_45deg']}/{op['of']}", "open_sides_uphill_share_ok" not in c["fails"]),
        ("cliffs no taller than their hill", c["cliffs_taller_than_their_hill"], c["cliffs_taller_than_their_hill"] == 0),
        ("no two refs closer than 1 m", c["pairs_closer_than_1m"], c["pairs_closer_than_1m"] == 0),
        (f"refs per cell <= {REFS_CAP}", f"p50 {pc['p50']}, p99 {pc['p99']}, max {pc['max']}", pc["max"] <= REFS_CAP),
        (f"regional variety: Jaccard max <= {JACCARD_MAX}", f"max {v['jaccard_max']}, mean {v['jaccard_mean']}", v["jaccard_max"] <= JACCARD_MAX),
        ("regional variety: distinct bases in every region >= 10", min(v["distinct_bases_per_region"].values()),
         min(v["distinct_bases_per_region"].values()) >= 10),
    ]:
        rep.row("refs", req, val, ok, "" if ok else refs_detail(c, req, v))


REFS_AT = {"no refs on roads": "refs_on_road_surface", "no trees in flowing water": "trees_in_flowing_water",
           "trees in standing water only per habitat rule": "trees_in_standing_water_against_rule",
           "rocks: no open underside above ground": "rocks_with_open_underside_above_ground",
           "cliffs no taller than their hill": "cliffs_taller_than_their_hill",
           "no two refs closer than 1 m": "pairs_closer_than_1m"}


def refs_detail(c: dict, req: str, v: dict) -> str:
    """What a failing refs row holds: the refs the placement check names, the worst seat, the cells over the cap or
    the regions short of variety."""
    if req in REFS_AT:
        return listed(c.get(f"{REFS_AT[req]}_at") or []) + (f" (of {c.get(REFS_AT[req])})" if c.get(f"{REFS_AT[req]}_at") else "")
    if req.startswith("seating error"):
        return f"worst: {c.get('seating_worst')}"
    if req.startswith("regional variety: Jaccard"):
        return f"the closest pair of regions: {v.get('jaccard_max_pair')}"
    if req.startswith("regional variety: distinct"):
        return "regions under 10: " + listed(f"{k} {n}" for k, n in sorted(v["distinct_bases_per_region"].items()) if n < 10)
    if req.startswith("refs per cell"):
        return "cells over the cap: " + listed(c.get("refs_per_cell_over") or [])
    return ""


def sign_bases(plugin: Path) -> dict[str, dict]:
    """The signposts' own bases (refs/signs/bases.json): editor id -> its named record (model, shape, diffuse)."""
    f = plugin / "refs/signs/bases.json"
    return {b["named"]["edid"]: b["named"] for b in jload(f)["bases"] if b.get("named")} if f.exists() else {}


def read_tsv(p: Path) -> list[dict]:
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def landing_rows(rep: Report, eco: Path, rows_all: dict) -> None:
    """The critter landing markers (ecology/landing/cy*.jsonl, the ecology patch's `landing` rows) read back: each
    stands under its own form id within 1 unit of its place."""
    n = bad = 0
    ex: list[str] = []
    for f in sorted((eco / "landing").glob("cy*.jsonl")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            n += 1
            r = rows_all.get(o["fid"].upper())
            if r is None or max(abs(float(r["x"]) - o["x"]), abs(float(r["y"]) - o["y"]), abs(float(r["z"]) - o["z"])) > 1.0:
                bad += 1
                ex.append(f"{o['fid']} {'absent' if r is None else 'moved'}")
    if n:
        rep.row("ecology", "every landing marker stands under its own form id, within 1 unit of its place", f"{n - bad}/{n}",
                not bad, "; ".join(ex[:4]))


def ecology_rows(rep: Report, plugin: Path, d: Path) -> None:
    """The placed actors (tools/newworld/ecology/place.py's shards) read back from the ESM: each stands as an ACHR under
    its own form id, in its cell, where the shard put it, on a base NPC_ of a fixed level (the shard's, no player-level
    multiplier, no stats template), one such base per actor of actors.json, every id inside the ecology's range."""
    eco = plugin / "ecology"
    if not (eco / "actors.json").exists():
        rep.row("ecology", "ecology actors", "no ecology", True, "no ecology/actors.json: nothing to read back")
        return
    if not (d / "ecology.tsv").exists():
        rep.fail("ecology", "ecology actors read back", "the dump carries no ecology.tsv: run the dump again")
        return
    actors = jload(eco / "actors.json")["actors"]
    level = {a["name"]: int(a["level"]) for a in actors}
    rows_all = {r["fid"].upper(): r for r in read_tsv(d / "ecology.tsv")}
    harvest_rows(rep, eco, rows_all)
    landing_rows(rep, eco, rows_all)
    marks = {json.loads(ln)["fid"].upper() for f in sorted((eco / "landing").glob("cy*.jsonl"))
             for ln in f.read_text(encoding="utf-8").splitlines() if ln}
    got = {k: r for k, r in rows_all.items() if r["sig"] != "Activator" and k not in marks}
    crit = {k: r for k, r in rows_all.items() if r["sig"] == "Activator"}
    npcs = {r["edid"]: r for r in read_tsv(d / "eco_npcs.tsv")}
    base_level = {r["key"]: r for r in npcs.values()}
    n = miss = moved = wrong = bad_lvl = 0
    ex: list[str] = []
    seen = set()
    for f in sorted(eco.glob("cy*.jsonl")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            n += 1
            fid = o["fid"].upper()
            seen.add(fid)
            r = got.get(fid)
            if r is None:
                miss += 1
                ex.append(f"{fid} absent")
                continue
            if max(abs(float(r["x"]) - o["x"]), abs(float(r["y"]) - o["y"]), abs(float(r["z"]) - o["z"])) > 1.0:
                moved += 1
                ex.append(f"{fid} moved")
            if (int(r["cx"]), int(r["cy"])) != (math.floor(o["x"] / 4096), math.floor(o["y"] / 4096)):
                wrong += 1
                ex.append(f"{fid} in cell {r['cx']},{r['cy']}")
            b = base_level.get(r["base"])
            if b is None or b["level_kind"] != "fixed" or b["stats_template"] == "True" or int(float(b["level"])) != level.get(o["actor"], -1):
                bad_lvl += 1
                ex.append(f"{fid} base {r['base_edid']}")
    rep.row("ecology", "every shard actor stands as an ACHR under its own form id, within 1 unit of its place",
            f"{n - miss - moved}/{n}", n > 0 and not miss and not moved, "; ".join(ex[:4]) if miss or moved else "")
    rep.row("ecology", "every shard actor stands in the cell holding its x,y", f"{n - wrong}/{n}", not wrong,
            "; ".join(e for e in ex if " in cell " in e)[:600])
    rep.row("ecology", "every actor's base NPC_ has the fixed level of actors.json (no player-level multiplier, no stats template)",
            f"{n - bad_lvl}/{n}", not bad_lvl, "; ".join(ex[:4]) if bad_lvl else "")
    eco_npcs = [r for r in npcs.values() if r["level_kind"] != "fixed" or r["stats_template"] == "True"]
    rep.row("ecology", "no NPC_ of our file has a player-level multiplier or a stats template (band copies of mod actors included)",
            len(eco_npcs), not eco_npcs, ", ".join(r["edid"] for r in eco_npcs[:3]))
    # every creature behaves as its author made it, changed only by its kind's override row (behaves_as_authored)
    auth_f = eco / "eco_authored.tsv"
    auth = {r["edid"]: r for r in csv.DictReader(auth_f.open(encoding="utf-8"), delimiter="\t")} if auth_f.exists() else {}
    off = sorted(f"{r['edid']}: {'; '.join(d)}" for r in npcs.values() if r["edid"] in auth
                 for d in [behaves_as_authored(r, auth[r["edid"]])] if d)
    rep.row("ecology", "every creature behaves as its author made it, changed only by its kind's override row "
            "(bindings.json behaviour.override)", len(off), auth_f.exists() and not off, ", ".join(off[:4]) or
            ("" if auth_f.exists() else "no eco_authored.tsv beside the actors"))
    band = [r for r in npcs.values() if r["edid"].startswith("ANW_Eco_")]
    rep.row("ecology", "ANW_Eco_ NPC_ records = actors of actors.json", len(band), len(band) == len(actors), f"{len(actors)} actors")
    out = [fid for fid in got if not 0xF00000 <= int(fid, 16) <= 0xFDFFFF]
    rep.row("ecology", "no ecology ACHR outside 0xF00000..0xFDFFFF", len(out), not out, ", ".join(out[:4]))
    extra = set(got) - seen
    rep.row("ecology", "no ACHR in the ESM that no shard names", len(extra), not extra, ", ".join(sorted(extra)[:4]))
    critter_rows(rep, eco, crit)
    dressing_rows(rep, plugin)


def flower_grass_thick(density: dict) -> list:
    """The Flower Fields grass copies (by the grass census; our copies are named ANW_FF_<edid>) in a world file's {edid: density} that are over the limit."""
    census = jload(REPO / "newworld/sources/dressing/grass_census.json")["grasses"]
    ff = {r["edid"] for r in census if r["winner"] == "FlowerFields.esp"}
    return sorted(k for k, v in density.items() if k.removeprefix("ANW_FF_") in ff and v > FLOWER_GRASS_DENSITY)


def dressing_rows(rep: Report, plugin: Path) -> None:
    """The small signature things (dressing/place.py): the stage placed some, and its own check found no fault."""
    dr = plugin / "dressing"
    if not (dr / "manifest.json").exists():
        rep.row("ecology", "dressing placed", "no dressing", True, "no dressing/manifest.json: nothing to read back")
        return
    man, chk = jload(dr / "manifest.json"), jload(dr / "check.json") if (dr / "check.json").exists() else {}
    rep.row("ecology", "dressing references placed (the stage's manifest)", man["refs"], man["refs"] > 0)
    rep.row("ecology", "dressing check: no fault", chk.get("fault_count", "no check.json"), chk.get("fault_count") == 0,
            "; ".join(chk.get("faults", [])[:3]))


def harvest_rows(rep: Report, eco: Path, rows_all: dict) -> None:
    """The harvestables (ecology/harvest/cy*.jsonl) read back: each stands as a REFR of the record its shard names (or one
    of our own new FLOR/TREE records), under its own id, in its cell, where the shard put it. Takes them out of `rows_all`
    so the actor and critter rows judge only theirs."""
    hdir = eco / "harvest"
    if not hdir.is_dir():
        return
    n = miss = moved = wrong = base = 0
    ex: list[str] = []
    seen = set()
    for f in sorted(hdir.glob("cy*.jsonl")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            n += 1
            fid = o["fid"].upper()
            seen.add(fid)
            r = rows_all.pop(fid, None)
            if r is None:
                miss += 1
                ex.append(f"{fid} absent")
                continue
            if max(abs(float(r["x"]) - o["x"]), abs(float(r["y"]) - o["y"]), abs(float(r["z"]) - o["z"])) > 1.0:
                moved += 1
                ex.append(f"{fid} moved")
            if (int(r["cx"]), int(r["cy"])) != (math.floor(o["x"] / 4096), math.floor(o["y"] / 4096)):
                wrong += 1
                ex.append(f"{fid} in cell {r['cx']},{r['cy']}")
            want = o["base"].split(":", 1)[1]
            if not r["base_edid"].endswith(want):       # a copied base is `ANW_<plugin initials>_<edid>`
                base += 1
                ex.append(f"{fid} base {r['base_edid']} not {want}")
    rep.row("ecology", "every harvestable shard ref stands as a REFR under its own form id, within 1 unit of its place, on the base its shard names",
            f"{n - miss - moved - base}/{n}", not miss and not moved and not base, "; ".join(ex[:4]))
    rep.row("ecology", "every harvestable stands in the cell holding its x,y", f"{n - wrong}/{n}", not wrong,
            "; ".join(e for e in ex if " in cell " in e)[:600])


def critter_rows(rep: Report, eco: Path, crit: dict) -> None:
    """The placed critters (ecology/critters/cy*.jsonl) read back: each stands as a REFR of the ACTI its shard names, under
    its own id, in its cell, where the shard put it; every id inside the ecology's range; none the shards do not name."""
    n = miss = moved = wrong = base = 0
    ex: list[str] = []
    seen = set()
    for f in sorted((eco / "critters").glob("cy*.jsonl")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            n += 1
            fid = o["fid"].upper()
            seen.add(fid)
            r = crit.get(fid)
            if r is None:
                miss += 1
                ex.append(f"{fid} absent")
                continue
            if max(abs(float(r["x"]) - o["x"]), abs(float(r["y"]) - o["y"]), abs(float(r["z"]) - o["z"])) > 1.0:
                moved += 1
                ex.append(f"{fid} moved")
            if (int(r["cx"]), int(r["cy"])) != (math.floor(o["x"] / 4096), math.floor(o["y"] / 4096)):
                wrong += 1
            # a critter no Skyrim spawner starts stands through a spawner of its own (NewWorld.cs SpawnerOf)
            # and every spawner of a master stands as the world's copy that spawns in rain too (NewWorld.cs RainSpawner)
            if r["base_edid"] not in (o["base"].split(":", 1)[1], "ANW_CritterSpawn_" + o["base"].split(":", 1)[1],
                                      "ANW_CritterRain_" + o["base"].split(":", 1)[1]):
                base += 1
                ex.append(f"{fid} base {r['base_edid']}")
    rep.row("ecology", "every critter shard ref stands as a REFR under its own form id, within 1 unit of its place",
            f"{n - miss - moved}/{n}", not miss and not moved, "; ".join(ex[:4]) if miss or moved else "")
    rep.row("ecology", "every critter stands in the cell holding its x,y and on the base ACTI its shard names, or that base's own spawner",
            f"{n - wrong - base}/{n}", not wrong and not base, "; ".join(ex[:4]) if base else "")
    out = [k for k in crit if not 0xF00000 <= int(k, 16) <= 0xFDFFFF]
    rep.row("ecology", "no ecology critter REFR outside 0xF00000..0xFDFFFF or that no shard names", len(out) + len(set(crit) - seen),
            not out and not set(crit) - seen, ", ".join(sorted(set(crit) - seen)[:4]))
    # every script property binds in the game: the newer layout, its form in the plugin or a master, of the right type
    from tools.newworld.world import vmad
    if not (eco.parent / ESM).exists():
        return
    n_sp, wet = vmad.rain_faults(eco.parent / ESM)
    rep.row("ecology", "every critter spawner of the world file spawns in rain too (bSpawnInPrecipitation; NewWorld.cs RainSpawner)",
            f"{n_sp - len(wet)}/{n_sp}", not wet and n_sp > 0, "; ".join(wet[:3]))
    n_props, bad = vmad.faults(eco.parent / ESM)
    rep.row("ecology", "every script property of the world file binds: the newer layout, its form held, of the type it takes "
            "(tools/newworld/world/vmad.py)", f"{n_props - len(bad)}/{n_props}", not bad, "; ".join(bad[:3]))


def edit_rows(rep: Report, natural: list[dict], rows: list[dict], grid: dict | None = None) -> list[dict]:
    """The edits of single placed things (tools/newworld/place/edits.py) read back from the ESM: every reference of
    the shards stands in the file under its own form id, a removed thing is gone, an edited thing stands where its
    edit put it. Returns `rows` without the things an owner's edit made what they are: the placement's rules are
    the rules of what the rules placed, and a rule the owner's edit breaks is the owner's choice. A thing whose cell
    lies off the file's grid (`grid`, the land manifest's: on the small world's block, a verge plant over the block's
    edge) has no cell to stand in and is counted apart, never judged absent."""
    from tools.newworld.place import place as P
    by_fid = {r["fid"]: r for r in natural if r.get("fid")}
    if not by_fid:
        rep.row("refs", "every placed thing stands under its own form id", "the dump carries no form ids", False)
        return rows
    n = miss = moved = off = 0
    for f in sorted(P.REFS.glob("cy*.jsonl")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            cx, cy = o["cell"]
            if grid and not (grid["cx0"] <= cx <= grid["cx1"] and grid["cy_bottom"] <= cy <= grid["cy_top"]):
                off += 1
                continue
            n += 1
            r = by_fid.get(o["fid"])
            miss += r is None
            moved += r is not None and (abs(float(r["x"]) - o["x"]) > 0.11 or abs(float(r["y"]) - o["y"]) > 0.11)
    rep.row("refs", "every placed thing of the shards stands in the ESM under its own form id, where the shards put it",
            f"{n - miss - moved}/{n}", n > 0 and not miss and not moved, (f"{miss} absent, {moved} elsewhere" if miss or moved else "") + (f"; {off} off the file's grid, not judged" if off else ""))
    ed = P.REFS / "edits.json"
    things = jload(ed)["things"] if ed.exists() else []
    gone = [t for t in things if t["now"] is None]
    still = [t["fid"] for t in gone if t["fid"] in by_fid]
    put = [t for t in things if t["now"] is not None]
    off = [t["fid"] for t in put if t["fid"] not in by_fid or abs(float(by_fid[t["fid"]]["x"]) - t["now"]["pos"][0]) > 0.11
           or abs(float(by_fid[t["fid"]]["y"]) - t["now"]["pos"][1]) > 0.11 or abs(float(by_fid[t["fid"]]["z"]) - t["now"]["pos"][2]) > 0.11]
    rep.row("refs", "every edit of a placed thing is in the ESM (removed things gone; moved, swapped and added things where the edit put them)",
            f"{len(gone) - len(still)}/{len(gone)} removed, {len(put) - len(off)}/{len(put)} placed", not still and not off,
            f"e.g. {(still + off)[:4]}" if still or off else "")
    owner = {(round(t["now"]["pos"][0], 1), round(t["now"]["pos"][1], 1)) for t in put if t["owner"]}
    return [r for r in rows if (round(r["pos"][0], 1), round(r["pos"][1], 1)) not in owner]


def finish(rep: Report, out: Path, t0: float, name: str = "report") -> int:
    (out / f"{name}.md").write_text(rep.md())
    (out / f"{name}.json").write_text(json.dumps({"rows": rep.rows, "seconds": round(time.time() - t0, 1)}, indent=1, default=str))
    n = Counter(r["result"] for r in rep.rows)
    for r in rep.rows:
        print(f"{r['result']}  {r['area']}: {r['requirement']} = {r['value']}" + (f"  ({r['detail']})" if r["detail"] and r["result"] == "FAIL" else ""))
    print(f"verify: {n['PASS']} PASS, {n['FAIL']} FAIL in {time.time() - t0:.0f} s -> {out / (name + '.md')}")
    return 1 if n["FAIL"] else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plugin", type=Path, default=OUT / "plugin")
    ap.add_argument("--out", type=Path, default=OUT / "verify")
    ap.add_argument("--no-dump", action="store_true", help="judge the last dump again")
    ap.add_argument("--only", help="these groups alone, comma-separated: " + ", ".join(GROUPS))
    ap.add_argument("--skip", help="every group but these")
    a = ap.parse_args(argv)
    only, skip = ({x.strip() for x in v.split(",")} if v else None for v in (a.only, a.skip))
    bad = ((only or set()) | (skip or set())) - set(GROUPS)
    if bad:
        ap.error(f"no group {sorted(bad)}; groups: {', '.join(GROUPS)}")
    return run(a.plugin, a.out, not a.no_dump, only, skip)


if __name__ == "__main__":
    sys.exit(main())
