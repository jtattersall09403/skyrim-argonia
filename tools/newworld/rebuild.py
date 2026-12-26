"""The new world's rebuild: one command for every stage from the scope to the read-back, each stage run only when
what it reads has changed, each check run straight after the stage it judges. The recipe is the skill world-build.

    tools/newworld/rebuild.sh plan                  # the base fixed; the order, and which stages are stale (and why) or current
    tools/newworld/rebuild.sh small                 # the stale stages on the small test world first: minutes (tools/newworld/small)
    tools/newworld/rebuild.sh preflight             # everything checkable before the first long stage
    tooling/job_guard.sh run nw-rebuild -- tools/newworld/rebuild.sh run [--to STAGE] [--force STAGE ...]
    tooling/job_guard.sh wait nw-rebuild

How it decides. STAGES names, for each stage, what it reads and what it writes. The order is derived from that: a
stage follows every stage that writes something it reads. A stage's key is the digest of everything it reads (file
contents, the columns of a database table, the named fields of an upstream manifest) and of its commands and
checks; its build key is the same without what its checks alone read. The key of its last green run is its stamp,
`out/newworld/rebuild/<stage>.json`. A stage is current when its stamp holds today's key and its outputs exist and
name the builds they stand on (`agree`); otherwise it is stale, and so is every stage after it until its own
inputs prove unchanged once the stages before it have run.

The province's ground is a fixed base. The stages marked `base` (scope, regions, terrain, water, land, landcover,
cells, paint) are never stale and never run: the plan shows them as `base`, holding their outputs to the identity in
BASE_PIN (`broken` when one differs, and a run then refuses). Every later change of ground is a local patch: a
place's own by its place build, the world's own by the `ground-patch` stage over the cells a patch reaches. Only the
owner can ask for a new base: `run` with OVERRIDE runs the base stages as stages and pins what they made.

The stamp is the record of one run. `running` (the build key) is written before the stage's commands start, so a
run that was killed, or whose command was red, leaves a stage that is stale whatever its inputs then are; `built`
replaces it when the commands are done, so only the checks are repeated while the build key holds; `key` is
written when the checks are green. A stage the rebuild has no record of is current only on proof its own tool left
beside its output: the key the tool stored there, recomputed by the tool from today's inputs (`proof`). The run
that witnesses the proof runs the stage's checks and marks the stage `proved` on today's key: from then on it
goes stale by everything the stage reads, as a stamped stage does.

A stage tool that skips on a key of its own is told the run's build key (`NW_STAGE_KEY`) and folds it into its
key (tools/newworld/keyed.py, world.sh): it skips only what it built for this very build key, and resumes by row or
by cell when the same run is started again (decision 0037). A stage with no record is run without it, so its tool
decides by its own key alone, as its proof would.

How it runs. Stale stages start as soon as the stages they read from are done, side by side while their measured
peak memory fits the machine (`gb`; two stages that share a `lock` never overlap). A stage's checks run in the same
slot straight after its commands. A red command or check stops the run there: nothing new starts, the stages
already running finish, and the check's own lines are printed. A run decides by content: the digest cache
(`digests.json`, keyed on each file's inode, size and times) serves `plan` and `preflight` alone.

A stage may add to a tracked file it reads (`adds`: the esm stage adds each new record's form id to
`newworld/sources/world_formids.json`, and never changes one). That file is read again after the commands, so the
run that added is current, and the summary names the file: commit it by path.

Out: `out/newworld/rebuild/` (stamps, `logs/<stage>.log`, `summary.json`, `run.pid`, `digests.json`); never git.
"""
from __future__ import annotations

import argparse
import contextlib
import fnmatch
import hashlib
import json
import math
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from tools.places import variant

REPO = Path(__file__).resolve().parents[2]
PLUGIN = "out/newworld/plugin"
GAME = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games/skyrimse")) / "Data"
STACK = Path(os.environ.get("ARGONIA_STACK") or Path.home() / ".argonia/stack")
RESERVE_GB = 2.0      # memory left to the machine beside the stages' measured peaks
DISK_GB = 4.0         # a whole rebuild rewrites about 2.3 GB under out/newworld (measured), old and new side by side
# the prose and people columns of `place`: no ground stage reads them, so an edit to them moves no ground
PLACE_GROUND = ("db:place[-summary,-held_by,-status,-population,-danger_band_id,-importance,-statement_tier_id,"
                "-culture_id,-read_sure,-siting]")
# the columns of `place` the terrain build reads (terrain.py, terrain_shape.py): where a place stands, its symbol, its
# footprint, whether it stands on the water and its kind; nothing of its name, prose or people
PLACE_TERRAIN = "db:place[id,px,py,world_x,world_y,symbol_id,on_water,footprint_radius_m,place_kind_id]"
# the region notes the water kinds read (water_kinds.region_character): the ecology, look and landscape notes alone
REGION_LOOK = "db:region_note{aspect_id=ecology|look|landscape}"
# the columns of `place` the placed and mapped stages read: its position, size, kind, name and rank
PLACE_MAP = ("db:place[-summary,-held_by,-status,-population,-danger_band_id,-statement_tier_id,-culture_id,"
             "-read_sure,-siting]")
# the same without the two columns of names: the plants (place/place.py, farm_places) and the walking mesh
# (navmesh/world.py) read where a place stands and its kind, so a renamed place re-places and re-meshes nothing
PLACE_SPOT = ("db:place[-summary,-held_by,-status,-population,-danger_band_id,-statement_tier_id,-culture_id,"
              "-read_sure,-siting,-name,-map_label]")
# the read-back's groups that judge other machines' work: the LOD's, the deploy's and the built places' recipes run them
DOWNSTREAM_GROUPS = "lod,deploy,places"
# rows of Community Shaders' files alone, which no stage of the world reads: such a row moves nothing here, its line
# in the load order included
SHADER_ROWS = ("cs-skylighting-include",)
# the mod rows left out of what the other stages read of the laid stack: the one the rebuild itself stages
# (height-fog), and the shader rows
OWN_ROWS = ("cs-height-fog", *SHADER_ROWS)


@dataclass(frozen=True)
class Stage:
    """One stage. `reads`: `src:<glob>` (a committed file, by content), `out:<path>[#field,...]` (a build output under
    out/, by content or by the named JSON fields, `#-field` for all but those; a glob or a folder reads every file
    under it; a field of a `src:` file is named the same way, a dotted name reaches into it (`stations.found`, and
    through a list each item's: `cells.x`), and of a .jsonl file the fields are each row's), `db:<table>[cols]` (a table of the world database; `-col` leaves a column out), `ext:<path>` (a file
    outside the repo, by size and time), `laid:<profile>` (the mod stack as laid for that profile: its record but
    for OWN_ROWS, and its load order), `laidmodels:<profile>` (the same stack's plugins and model files alone), `code:<module>` (every file of ours the
    module executes: tools/newworld/codekey.py; a check's own modules are read so without naming them). `check_reads`: the same, for what the checks read and the commands do not.
    `writes`: `out:<path>`, `db:<table>` or `db:*`, `src:<path>` (a tracked file the stage rewrites).
    `after`: stages it waits for without reading them (a long stage waits for the cheap checks).
    `proof`: the tool's own command that exits 0 when the key it stored beside its output is the key it computes
    from today's inputs; it writes nothing. It stands for a stamp only while the stage has none.
    `agree`: pairs (a, b, how) of `out:` specs that must be equal ("eq") or a prefixed by b ("starts"): an output
    names the build it stands on. `gb` and `minutes`: the measured peak memory and wall time on the build VM."""
    name: str
    what: str
    cmds: tuple = ()
    checks: tuple = ()
    reads: tuple = ()
    check_reads: tuple = ()
    writes: tuple = ()
    agree: tuple = ()
    gb: float = 1.0
    minutes: float = 1.0
    after: tuple = ()
    proof: tuple = ()
    lock: str | None = None
    alone: bool = False
    adds: tuple = ()        # those of its reads its own commands may add to: read again after them, so the run that added is current
    base: bool = False      # the province's ground, the world's plants and creatures: a fixed base, pinned by identity (BASE_PIN), never regenerated
    patch: bool = False     # laid over its output as it stands: `run --patch` runs it, its waits and what reads it, alone
    redo: tuple = ()        # a command printing what a run would redo now, one JSON line {"redo", "of", "unit"}
    grain: str = "whole"    # what a run redoes when no counter says: "whole" (the province) or the unit it keys on
    check_code: tuple = ()  # the Python modules its checks run: each read by everything of ours it executes (`code:`)
    owns: bool | tuple = False   # its outputs are its alone (True: all of them; or the named ones): their digests are kept
                            # in its record, and an output another build rewrote (a lane's worktree that shares out/) makes it stale


PY = "{py}"
BUILD = "out:newworld/terrain/build.json#id,sha256"       # the terrain build: its id and its heightmap's digest
LAND = "out:newworld/plugin/land/manifest.json#key"
LANDCOVER = "out:newworld/landcover/key.txt"
# what every reader of heights reads over the new hills (tools/newworld/world/relief_read.py); absent while the relief is off
RELIEF_READ = "out:newworld/relief/read/done.json"
RELIEF_CONTENT = RELIEF_READ + "#content,off"   # what a reader reads of it: the heights' own digest, never the inputs' key
PLACED = "out:newworld/plugin/placed/flora/manifest.json#key,shard_sha256"   # the placement as the rules made it
PATCHED = "out:newworld/plugin/patch/flora/manifest.json#key,shard_sha256"  # the base placement with its local patches
FLORA = "out:newworld/plugin/refs/flora/manifest.json#key,shard_sha256"      # the same with the edits of single things applied
# what the creatures read of the plants (ecology/place.py flora_near, approach.py, harvest.py, census.py): each row's
# place, class, base and record, never its height, turn or scale, so a re-seat leaves the creatures current
FLORA_SPOTS = ("out:newworld/plugin/refs/flora/cy*.jsonl#x,y,cls,base,cell,key", "out:newworld/plugin/refs/flora/bases.json")
EDITS_FILE = "newworld/sources/placed_edits.jsonl"                           # those edits, one row each
GROUND_PATCHES = "newworld/sources/ground_patches.jsonl"   # the world's own local patches of ground, one row each
ROAD_PATCHES = "out/newworld/roadkit/ground_patches.jsonl"  # the kit roads' bed cut, generated from their level lines
PATCH_TEX = "out:newworld/plugin/patch/tex/manifest.json"  # the road paint patch's record: the quadrants repainted, the base's key
PATCH_RELIEF_TEX = "out:newworld/plugin/patch/relief-tex/manifest.json"  # the relief paint patch's record (relief_paint.py)
# what the road paint reads of it: which rows and cells it painted, and their bytes; never its relief key or its run's
# peak memory, which move when the paint does not
RELIEF_TEX_READS = (PATCH_RELIEF_TEX + "#cells,shards", "out:newworld/plugin/patch/relief-tex/cy*.bin")
PATCH_LAND = "out:newworld/plugin/patch/land/manifest.json"  # the patched rows' record: the cells patched, the base's key
# The province's ground is a fixed base (owner, 2026-11-22): the stages marked `base` are never run, and their outputs
# are held to the identity recorded in BASE_PIN. Only the owner can ask for the base to be made again, with the
# override below on `run`; every later change of ground is a local patch (a place's own ground in its place build,
# the world's own in GROUND_PATCHES).
BASE_PIN = "newworld/sources/ground_base.json"
OVERRIDE = "--regenerate-the-provinces-ground-because-the-owner-asked"
BASE_DIRS = ("out:newworld/plugin/land", "out:newworld/plugin/tex", "out:newworld/landcover", "out:newworld/plugin/placed/flora",
             "out:newworld/plugin/placed/ecology")
ECOLOGY_PATCHES = "newworld/sources/ecology_patches.jsonl"   # the world's creatures' local patches
FLORA_PATCHES = "newworld/sources/flora_patches.jsonl"     # the world's plants' local patches: the cells each re-places
CELLS = "out:newworld/plugin/cells.json"
# The compiled tools are read by their sources: the same sources compile to different bytes from one build to the next.
DLL = "out:tools/ArgoniaPlugin/ArgoniaPlugin.dll"
# A compiled tool is known by the digest of the sources it was compiled from, which every build of it writes beside it
# (the csproj's ArgoniaSourcesDigest): a build of the same sources anywhere leaves the stage current, one of other
# sources (a lane's) makes it stale.
TOOL_SOURCES = ("out:tools/ArgoniaPlugin/sources.sha256", "out:tools/ArgoniaNav/sources.sha256")
IDSPACE = "src:tools/newworld/idspace.py"                # every allocator's range of the world file's form ids
WRITER_CS = ("src:tools/ArgoniaPlugin/NewWorld.cs", "src:tools/ArgoniaPlugin/NewWorldAtmosphere.cs",
             "src:tools/ArgoniaPlugin/NewWorldMap.cs", "src:tools/ArgoniaPlugin/NewWorldNavmesh.cs",
             "src:tools/ArgoniaPlugin/WaterBlend.cs", "src:tools/ArgoniaPlugin/ForeignCopy.cs", "src:tools/ArgoniaPlugin/ItemLadder.cs",
             "src:tools/ArgoniaPlugin/FormIds.cs", "src:tools/ArgoniaPlugin/NewWorldTravel.cs",
             "src:newworld/sources/travel/menu.json", "src:tools/ArgoniaPlugin/NewWorldMusic.cs", "src:tools/ArgoniaPlugin/RegionAreas.cs",
             "src:newworld/sources/music/records.json", "src:newworld/sources/music/pieces.json",
             "src:newworld/sources/music/place_cells.json",
             "src:newworld/sources/atmosphere/regions.json", "src:tools/ArgoniaPlugin/NewWorldAlarm.cs", "src:newworld/sources/ground_texture_sets.json",
             "src:tools/ArgoniaPlugin/NewWorldWorldspaces.cs", "src:tools/newworld/worldspaces.py", "src:newworld/sources/worldspaces.json",
             "src:tools/ArgoniaPlugin/GroundTextures.cs", "src:newworld/sources/ground_textures.json",
             "db:place[id,place_kind_id,region_id,world_x,world_y,footprint_radius_m]",
             IDSPACE + "#music,soundscape,worldspaces", "out:newworld/cell_region.json", "out:newworld/terrain/build.json")
# A stage reads of the table only the rows it allocates from (`#row,row`): a row added for another stage moves none.
IDSPACE_PLACE = IDSPACE + "#placed,placed-high,navmesh"
IDSPACE_EDITS = IDSPACE + "#added,placed,placed-high,navmesh"
IDSPACE_ECOLOGY = IDSPACE + "#ecology"
IDSPACE_DRESSING = IDSPACE + "#dressing"
FORMIDS = "src:newworld/sources/world_formids.json"       # the world file's form ids by name: the writer adds, never changes
BUILT_PLACES = ("src:newworld/places/*/land.jsonl", "src:newworld/places/*/spaces/exterior/refs.jsonl#pos",
                "src:newworld/places/*/arrival.json",
                "src:tools/places/variant.py")   # which folders are built places
PLACE_KEEPOUT = "src:newworld/places/*/spaces/exterior/refs.jsonl#pos,seat.foot,kind,scale"   # teleports.refs_by_cell's
DBPY = "src:tools/argonia_world/db.py"
# the world's origin: every position the map's frame gives, and every seed and identity read in the map's frame
ORIGIN = ("src:tools/newworld/frame.py", "src:newworld/sources/world_origin.json")
LAID = "laid:NewWorld"
# what a stage that reads shapes alone reads of the laid stack (the navmesh): models with their collision, plugins and
# archives; never a texture, a sound or a script. The placement reads textures too (texsets.py repairs a base's
# texture paths by what the stack holds), so it reads the whole
LAID_MODELS = "laidmodels:NewWorld"
MODEL_EXT = (".nif", ".hkx", ".tri", ".bsa", ".esp", ".esm", ".esl")
ESM = "out:newworld/plugin/ArgoniaNewWorld.esm"
MAPS = ("src:newworld/sources/maps/PT3-map-Black_Marsh.png", "src:newworld/sources/maps/PT3-map-Black_Marsh_Regions.png")
# What the world reads of a built place's files, by the fields its loaders read, so a place build that changes none
# of them leaves the world current. The database (stockdb._deliveries): who of its people gives which promise
# (people.jsonl id, role, services' seq) and the stations found (place.json stations.found). The terrain
# (terrain_held.rows): the cells its place layer covers (plan.json cells' x and y), held against its row of
# terrain_held.json, which names the terrain build it holds.
PLACE_PEOPLE = "src:newworld/places/*/people.jsonl#id,role,services.seq"
PLACE_STATIONS = "src:newworld/places/*/place.json#stations.found"
PLACE_CELLS = "out:places/shards/*/plan.json#cells.x,cells.y"
PLACE_CLEAR = ("out:places/shards/*/plan.json#land.x,land.y,refs.pos,refs.space,people.actors.pos,people.actors.space,"
               "people.markers.pos,people.markers.space")   # what the ecology keeps wildlife clear of
# what the approach rule reads of each built place (tools/newworld/ecology/approach.py): its arrival, its ways in and
# their routes, its walks, its own ground's lift, and Skyrim's numbers round its villages
PLACE_APPROACH = ("src:newworld/places/*/arrival.json#x,y", "src:newworld/places/*/approaches.json#ways.threshold,ways.route",
                  "src:newworld/places/*/paths.jsonl#points", "src:newworld/places/*/land.jsonl#cell,verts",
                  "src:newworld/places/*/spaces/exterior/refs.jsonl#base,pos",
                  "src:tools/newworld/ecology/approach.py", "src:newworld/sources/ecology/skyrim_villages.json",
                  "src:tools/newworld/ecology/swarm.py")
# What the ecology's readers read of the teleports (ecology/place.py landings and held_cells, the only two that open
# it): the landings and named cells that keep wildlife clear, never the creature spots, which they leave out. A key of
# the form `#fn=<module>:<function>,...` digests what those functions return on the plugin folder.
# what the dressing runs of the seating code: hang_points calls seat.mesh_points alone (`defs:`, codekey.defs_code:
# those definitions and all they reach, across modules), never the trunk and seat rules beside it
DRESS_SEAT = "defs:tools.newworld.place.seat:mesh_points"
TELEPORTS = "out:newworld/plugin/map/teleports.json"
TELEPORTS_CLEAR = TELEPORTS + "#fn=tools.newworld.ecology.place:landings,held_cells"
# A read named more narrowly than a stage's record names it: the record stands while the wider read it holds is
# unchanged (the narrower one is then unchanged too), and is carried to the narrower name (Tree.carry).
NARROWED = {PLACE_PEOPLE: "src:newworld/places/*/people.jsonl", PLACE_STATIONS: "src:newworld/places/*/place.json",
            PLACE_CELLS: "out:places/shards/*/plan.json"}
# reads named more narrowly on 2026-12-18 (ask:narrow-staleness): `rekey` moves a record made under the wider name
WIDER = {"out:newworld/relief/read/done.json#content,off": "out:newworld/relief/read/done.json",
         RELIEF_TEX_READS[0]: PATCH_RELIEF_TEX, RELIEF_TEX_READS[1]: PATCH_RELIEF_TEX,
         "out:newworld/relief/manifest.json#content,enabled": "out:newworld/relief/manifest.json",
         "db:place[id,world_x,world_y,footprint_radius_m,siting,on_water]": "db:place", PLACE_SPOT: PLACE_MAP,
         "src:newworld/places/*/spaces/exterior/refs.jsonl#exists": "src:newworld/places/*/spaces/exterior/refs.jsonl",
         "src:newworld/places/*/spaces/exterior/refs.jsonl#pos": "src:newworld/places/*/spaces/exterior/refs.jsonl",
         "src:newworld/sources/travel/network.json": "src:newworld/sources/travel/**/*",
         TELEPORTS_CLEAR: TELEPORTS,
         DRESS_SEAT: ("src:tools/newworld/place/seat.py", "src:tools/newworld/place/audit.py"),
         FLORA_SPOTS[0]: FLORA, FLORA_SPOTS[1]: FLORA,
         "src:newworld/places/*/spaces/exterior/refs.jsonl#cells:pos": ("src:newworld/places/*/spaces/exterior/refs.jsonl",
                                                                         "src:newworld/places/*/spaces/exterior/refs.jsonl#pos")}


def wider(k: str) -> tuple:
    """The wider names a read of today was recorded under before (WIDER)."""
    w = WIDER.get(k, ())
    return (w,) if isinstance(w, str) else w
DB_SOURCES = (*MAPS, "src:newworld/sources/road_corrections.json", PLACE_PEOPLE,
              PLACE_STATIONS, "src:tools/newworld/regions.py", *ORIGIN,
              "src:tools/newworld/tiles.py", "src:tools/newworld/stylesdb.py", "src:tools/newworld/wfcdb.py", "src:tools/places/stock/*.py",
              "src:tools/newworld/discovery.py", "src:tools/newworld/place_record.py", "src:newworld/sources/styles/*.jsonl",
              "src:newworld/sources/key.json", "src:newworld/sources/research/**/*.json", "src:newworld/sources/danger/**/*",
              "src:newworld/sources/stock/**/*", "src:newworld/sources/people/**/*", "src:newworld/sources/demographics/**/*",
              "src:tools/places/demographics.py", "src:tools/newworld/stylesdb.py", "src:tools/newworld/wfcdb.py", "src:newworld/sources/atmosphere/*.json",
              "src:newworld/sources/flora/**/*", "src:newworld/sources/travel/network.json", "src:newworld/sources/source_match/*.jsonl", "src:newworld/story/data/schema.sql",
              "src:newworld/sources/water_overrides.json", "src:newworld/sources/water_paint.json",
              "out:newworld/symbols.json", "out:newworld/cell_region.json", "out:newworld/margin_cells.json",
              "out:newworld/raster/water.png", "out:newworld/raster/foreign.png", "out:newworld/roads.json",
              "out:newworld/borders.json",
              "src:tools/newworld/build_db.py", "src:tools/newworld/made.py", "src:tools/newworld/build_keep.py", "src:tools/newworld/codekey.py", "src:tools/newworld/water_db.py", "src:tools/newworld/danger.py", "src:tools/newworld/place_danger.py",
              "src:tools/newworld/stockdb.py", "src:tools/newworld/needsdb.py", "src:newworld/sources/needs/**/*", "src:tools/newworld/tiesdb.py", "src:newworld/sources/ties/**/*", "src:tools/newworld/wealth.py", "src:tools/newworld/travel.py", "src:tools/newworld/worldspaces.py", "src:newworld/sources/worldspaces.json",
              "src:tools/newworld/place_law.py", "src:tools/newworld/flora.py", "src:tools/newworld/atmosphere.py",
              "src:tools/newworld/terrain_beyond.py", "src:tools/argonia_world/db.py")
# what the map extraction (the phase before this one) left under out/newworld: read here, built by its own tools
# the stages whose checks are cheap and early: every long stage waits for them
EARLY_CHECKS = ("needs", "water", "relief", "landings", "place", "edits")
EXTERNAL = ("newworld/raster/water.png", "newworld/raster/foreign.png", "newworld/roads.json", "newworld/borders.json",
            "newworld/symbols.json", "newworld/research/flora_catalogue.json", "newworld/terrain_ref/tamriel_h.npy",
            "newworld/terrain_ref/tamriel_w.npy", "newworld/dressing/grass_census.json")

# The navmesh's fast test (tools/navmesh/__main__.py, `sample`: five blocks of 64 cells, bare and round what is
# placed, about two minutes; exit 1 on a red block). The navmesh stage runs it before the province build, and a
# small test world's navmesh step calls the same command with its own --plugin and --out.
NAVMESH_SAMPLE = (PY, "-m", "tools.navmesh", "sample", "--plugin", PLUGIN, "--out", "out/newworld/navmesh-samples")

STAGES: tuple[Stage, ...] = (
    Stage("tools", "the C# tools compile (ArgoniaPlugin, ArgoniaNav)",
          cmds=(("flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c", "Release", "-o", "out/tools/ArgoniaPlugin", "tools/ArgoniaPlugin", "-v", "q", "-nologo"),
                ("dotnet", "build", "-c", "Release", "-o", "out/tools/ArgoniaNav", "tools/navmesh/ArgoniaNav", "-v", "q", "-nologo")),
          reads=("src:tools/ArgoniaPlugin/**/*.cs", "src:tools/ArgoniaPlugin/*.csproj", "src:tools/navmesh/ArgoniaNav/**/*.cs",
                 "src:tools/navmesh/ArgoniaNav/*.csproj"),
          writes=(DLL, "out:tools/ArgoniaNav/ArgoniaNav.dll", *TOOL_SOURCES), gb=1.0, minutes=0.5, lock="dotnet",
          owns=TOOL_SOURCES),
    Stage("scope", "the cells the world covers: the province, its margin and the cells beyond the picture",
          cmds=((PY, "-m", "tools.newworld.tiles", "scope"),),
          reads=(*MAPS, "src:tools/newworld/tiles.py", *ORIGIN),
          writes=("out:newworld/scope_cells.json", "out:newworld/margin_cells.json"), gb=0.5, minutes=0.2, base=True),
    Stage("regions", "each cell's region",
          cmds=((PY, "-m", "tools.newworld.regions"),),
          reads=(*MAPS, "out:newworld/scope_cells.json", "src:tools/newworld/regions.py", "src:tools/newworld/tiles.py",
                 *ORIGIN),
          writes=("out:newworld/cell_region.json",), gb=0.5, minutes=0.3, base=True),
    Stage("db", "the world database from its sources (the tables the ground stages read)",
          cmds=((PY, "-m", "tools.newworld.build_db"),),
          checks=((PY, "-m", "tools.newworld.roadnet", "check"),), check_reads=("src:newworld/sources/roads/ways.jsonl",),
          reads=DB_SOURCES, writes=("db:*",), gb=1.1, minutes=0.5, alone=True),
    Stage("terrain", "the heightmap, and its check: the map held, held ground as built, banks within Skyrim's measure",
          cmds=((PY, "-m", "tools.newworld.terrain", "--no-upload"),),
          checks=((PY, "-m", "tools.newworld.terrain", "check"),),
          reads=("out:newworld/raster/water.png", "out:newworld/raster/foreign.png", "out:newworld/cell_region.json",
                 "out:newworld/scope_cells.json", "out:newworld/roads.json",
                 "out:newworld/terrain_ref/tamriel_h.npy", "out:newworld/terrain_ref/tamriel_w.npy",
                 PLACE_CELLS,
                 PLACE_TERRAIN, "db:place_terrain_need[place_id,terrain_need_id,radius_m]",
                 "db:region[id,name,landform,kind,elevation_floor_m,elevation_summit_m,roughness_m,cliff_share,wetness]",
                 "db:road_class", "db:settlement_tier[id,footprint_radius_m]", "db:symbol[id,settlement_tier_id]",
                 "db:water_kind", "db:terrain_need", DBPY,
                 "src:newworld/sources/region_relief.json", "src:newworld/sources/terrain_held.json",
                 "src:newworld/sources/water_overrides.json", "src:newworld/sources/water_owner_bodies.png",
                 "src:tools/newworld/terrain.py", "src:tools/newworld/terrain_*.py", *ORIGIN,
                 "src:tools/places/variant.py",
                 "src:tools/newworld/tiles.py", "src:tools/newworld/water_held.py"),
          writes=("out:newworld/terrain/build.json", "out:newworld/terrain/inputs.json",
                  "out:newworld/terrain/heightmap.npy", "out:newworld/terrain/check.json",
                  "out:newworld/terrain/places_terrain.json", "out:newworld/terrain/character.json",
                  "out:newworld/terrain/water_bodies.png", "out:newworld/water_bodies.json"),
          proof=(PY, "-m", "tools.newworld.terrain", "inputs"), gb=5.7, minutes=9.0, base=True),
    Stage("needs", "every place's terrain need on the built heightmap, against the accepted failures",
          cmds=((PY, "-m", "tools.newworld.terrain_needs"),),
          reads=(BUILD, "out:newworld/terrain/places_terrain.json", "db:place[id,on_water]",
                 "src:newworld/sources/terrain_needs_accepted.json", "src:tools/newworld/terrain_needs.py",
                 "src:tools/newworld/terrain_shape.py", "src:tools/newworld/terrain_clearance.py",
                 "src:tools/newworld/terrain_relief.py", *ORIGIN, DBPY),
          writes=("out:newworld/terrain/needs.json",),
          agree=(("out:newworld/terrain/needs.json#build", "out:newworld/terrain/build.json#id", "eq"),),
          gb=1.0, minutes=0.4),
    Stage("water", "water kinds and flow, against the accepted classification and the owner's edits",
          cmds=((PY, "-m", "tools.newworld.water_kinds", "--png"),),
          reads=(BUILD, "out:newworld/water_bodies.json", "out:newworld/cell_region.json", "out:newworld/raster/water.png",
                 "src:newworld/sources/water_overrides.json", "src:newworld/sources/water_paint.json",
                 "src:newworld/sources/water_owner_bodies.png", "src:newworld/sources/water_accepted.json",
                 "db:region", REGION_LOOK, "db:water_kind",
                 "src:tools/newworld/water_kinds.py", "src:tools/newworld/water_held.py", "src:tools/newworld/terrain_relief.py",
                 "src:tools/newworld/terrain_water.py", "src:tools/newworld/terrain.py", *ORIGIN, DBPY),
          writes=("out:newworld/water_classified.json", "out:newworld/water_classified.png", "out:newworld/water_flow_cells.json",
                  "out:newworld/water_check.json"),
          agree=(("out:newworld/water_check.json#terrain_build", "out:newworld/terrain/build.json#id", "eq"),),
          gb=1.1, minutes=0.7, base=True),
    Stage("db-water", "the database's record of the terrain build and its water bodies",
          cmds=((PY, "-m", "tools.newworld.water_db"),), after=("db",),
          # it rewrites its two tables alone over the database as the db stage left it (water_db): the terrain's and
          # water's outputs, the schema and the owner's water edits, never stock, people or research
          reads=("src:tools/newworld/water_db.py", "src:tools/newworld/made.py", "src:tools/newworld/frame.py", DBPY,
                 "src:newworld/story/data/schema.sql", "src:newworld/sources/water_overrides.json",
                           "db:water_kind", "out:newworld/terrain/build.json", "out:newworld/water_classified.json",
                           "out:newworld/water_bodies.json"),
          writes=("db:terrain_build", "db:water_body"), gb=1.1, minutes=0.5, alone=True),
    Stage("land", "the LAND shards: heights in the engine's steps, normals, the start marker",
          cmds=((PY, "-m", "tools.newworld.keyed", "land", "--out", PLUGIN),),
          proof=(PY, "-m", "tools.newworld.proofs", "land", "--plugin", PLUGIN),
          reads=(BUILD, "db:place[id,world_x,world_y]", "src:tools/newworld/world/land.py", "src:tools/newworld/world/quantize.py",
                 "src:tools/newworld/world/units.py"),
          writes=("out:newworld/plugin/land/manifest.json", "out:newworld/plugin/land/limited.npy"),
          agree=(("out:newworld/plugin/land/manifest.json#build_id", "out:newworld/terrain/build.json#id", "eq"),
                 ("out:newworld/plugin/land/manifest.json#heightmap_sha256", "out:newworld/terrain/build.json#sha256", "eq")),
          gb=0.6, minutes=0.3, base=True),
    Stage("relief", "read-back, relief rows: regions read apart, the land reaches past the picture, held ground kept",
          checks=((PY, "-m", "tools.newworld.verify", "--only", "relief"),),
          reads=(BUILD, "out:newworld/terrain/character.json", "out:newworld/terrain/check.json", LAND,
                 "src:tools/newworld/verify.py", "src:tools/newworld/terrain_character.py",
                 "src:tools/newworld/terrain_held.py"),
          gb=0.6, minutes=0.2),
    Stage("landcover", "one habitat per sample, with shore, road and water-kind fields",
          cmds=((PY, "-m", "tools.newworld.keyed", "landcover"),), proof=(PY, "-m", "tools.newworld.proofs", "landcover"),
          reads=(BUILD, "out:newworld/terrain/places_terrain.json", "out:newworld/water_classified.json",
                 "out:newworld/water_classified.png", "out:newworld/cell_region.json", "out:newworld/margin_cells.json",
                 "db:habitat", "db:region_habitat", "db:road", "db:road_vertex", "db:region", "db:water_kind",
                 "src:tools/newworld/landcover.py", "src:tools/newworld/terrain.py", *ORIGIN),
          writes=("out:newworld/landcover/key.txt", "out:newworld/landcover/legend.json"),
          agree=(("out:newworld/landcover/legend.json#build_id", "out:newworld/terrain/build.json#id", "eq"),),
          gb=2.6, minutes=0.8, base=True),
    Stage("cells", "each cell's water record and region",
          cmds=((PY, "-m", "tools.newworld.world.cells", "--out", PLUGIN),),
          proof=(PY, "-m", "tools.newworld.world.cells", "--current", "--out", PLUGIN),
          reads=(LAND, LANDCOVER, "out:newworld/water_flow_cells.json", "db:region", REGION_LOOK, "db:water_kind",
                 "src:tools/newworld/world/cells.py", "src:newworld/sources/identity/regions.json", "src:tools/newworld/world/water_types.py",
                 "src:tools/newworld/water_kinds.py", "src:tools/newworld/landcover.py", "src:tools/newworld/terrain.py",
                 *ORIGIN),
          writes=(CELLS,),
          agree=(("out:newworld/plugin/cells.json#build_id", "out:newworld/plugin/land/manifest.json#build_id", "eq"),),
          gb=1.0, minutes=0.3, base=True),
    Stage("landings", "every teleport has its landing: dry land in each place's cell, each walk check's water near it",
          checks=((PY, "-m", "tools.newworld.teleports", "landings", "--plugin", PLUGIN),),
          # of each place's exterior rows the keep-out reads a row's place, footprint, kind and scale (refs_by_cell,
          # footprint); measured 2026-12-20: of the rows that moved since its last run, 223 of Giovesse's, 143 of the
          # ruin's and 69 added at Gideon move those fields, so the stage is truly stale
          reads=(*ORIGIN, LAND, CELLS, PLACE_MAP, BUILT_PLACES[0], PLACE_KEEPOUT, *BUILT_PLACES[2:], "src:tools/newworld/teleports.py",
                 "src:newworld/sources/precision/creature_spots.json", "src:tools/newworld/world/units.py", RELIEF_CONTENT),
          gb=1.0, minutes=0.3),
    Stage("relief-layer", "the relief layer: the hills over the fixed ground as kept (newworld/sources/relief/kept.json), laid "
                          "again only in the reach of an unbuilt place or a road whose hill-shaping fields changed since "
                          "(tools/newworld/world/relief_local.py); its proofs: nothing moved outside that reach nor under a "
                          "built place, the engine's step",
          cmds=((PY, "-m", "tools.newworld.world.relief_layer", "build"),),
          checks=((PY, "-m", "tools.newworld.world.relief_layer", "check"),),
          proof=(PY, "-m", "tools.newworld.world.relief_layer", "current"),
          reads=(LAND, "out:newworld/plugin/land/limited.npy", LANDCOVER, "out:newworld/landcover/legend.json#regions",
                 "src:newworld/sources/relief/landforms.json", "src:newworld/sources/relief/forms.jsonl",
                 "src:newworld/sources/relief/layers.json", "src:newworld/sources/relief/kept.json",
                 "db:place[id,world_x,world_y,footprint_radius_m,siting,on_water]",
                 "db:road[id,road_class_id,from_node_id,to_node_id]", "db:road_vertex[road_id,seq,world_x,world_y]", "db:road_node",
                 "db:road_class", "src:newworld/places/*/land.jsonl#cell", "src:newworld/places/*/spaces/exterior/refs.jsonl#exists",
                 "src:tools/newworld/world/relief_layer.py", "src:tools/newworld/world/relief_forms.py",
                 "src:tools/newworld/world/relief_local.py", "src:tools/newworld/world/relief_check.py"),
          writes=("out:newworld/relief/manifest.json", "out:newworld/relief/delta.npy", "out:newworld/relief/roads.npz"),
          gb=0.7, minutes=2.5),
    Stage("road-levels", "the kit roads' beds: each route's committed level line (newworld/sources/roads/levels) cut "
                         "into the ground as the kit cuts its roadbeds before it lays, a generated layer of patch rows "
                         "the ground-patch stage lays beside the hand patches (tools/newworld/roadkit.py patches)",
          cmds=((PY, "-m", "tools.newworld.roadkit", "patches"),),
          proof=(PY, "-m", "tools.newworld.roadkit", "current"),
          # the land read is the patched land less this layer as last laid (patch_dz): base, relief and hand patches
          reads=(LAND, "out:newworld/relief/manifest.json#content,enabled", f"src:{GROUND_PATCHES}",
                 "src:newworld/sources/roads/levels/*.json", "db:place", "src:newworld/places/*/place.json#fit.anchor,radius_m",
                 "src:newworld/sources/roads/ends.jsonl", "src:newworld/sources/roads/place_ground.jsonl",
                 "src:tools/newworld/world/place_ground.py", "src:tools/newworld/roadkit.py", "src:tools/newworld/roadpieces.py", "src:tools/newworld/codekey.py",
                 "src:tools/newworld/world/relief_derive.py", "src:tools/newworld/landcover.py", LANDCOVER,
                 "src:tools/newworld/place/__init__.py", "src:tools/newworld/place/place.py", "src:tools/newworld/place/texsets.py",
                 "src:tools/places/variant.py", "src:tools/places/assets/nifglb.py",
                 "src:tools/navmesh/pose.py", "src:tools/navmesh/meshes.py"),
          writes=(f"out:{ROAD_PATCHES[4:]}", RELIEF_READ),     # it derives the heights over the hills, the first to read them
          gb=0.8, minutes=0.5),
    Stage("ground-patch", "the local patches of ground laid over the fixed base: only the cells a patch reaches, rewritten "
                          "in rows of their own beside the base's (tools/newworld/world/patches.py)",
          cmds=((PY, "-m", "tools.newworld.world.patches", "apply", "--plugin", PLUGIN, "--patches", GROUND_PATCHES, ROAD_PATCHES),
                # ground moved under a place with no order stops the run here, before anything is seated on it
                (PY, "-m", "tools.newworld.world.place_ground", "compare")),
          checks=((PY, "-m", "tools.newworld.world.patches", "check", "--plugin", PLUGIN, "--patches", GROUND_PATCHES, ROAD_PATCHES),),
          reads=(LAND, f"src:{GROUND_PATCHES}", f"out:{ROAD_PATCHES[4:]}", "out:newworld/relief/manifest.json#content,enabled", "out:newworld/relief/delta.npy",
                 "src:tools/newworld/world/place_ground.py", "src:newworld/sources/ground_ordered.jsonl", "src:tools/places/variant.py",
                 "src:tools/newworld/world/patches.py", "src:tools/newworld/world/land.py",
                 "src:tools/newworld/world/quantize.py", "src:tools/newworld/world/units.py",
                 "src:tools/newworld/world/relief_read.py", "src:tools/newworld/world/relief_derive.py",
                 "src:tools/newworld/landcover.py", LANDCOVER),
          writes=(PATCH_LAND,),
          agree=((PATCH_LAND + "#base_key", "out:newworld/plugin/land/manifest.json#key", "eq"),),
          gb=0.5, minutes=0.1),
    Stage("place", "trees, plants, rocks, cliffs and road dressing placed and seated, and the placement check: the world's plants' fixed base",
          cmds=((PY, "-m", "tools.newworld.keyed", "place", "run"),), proof=(PY, "-m", "tools.newworld.place", "current"),
          checks=((PY, "-m", "tools.newworld.place", "check"),),
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", BUILD, "out:newworld/margin_cells.json",
                 "out:newworld/research/flora_catalogue.json", "out:newworld/research/hollow_extra.json", LAID,
                 "src:tools/navmesh/esm.py", "src:tools/navmesh/meshes.py", "src:tools/navmesh/pose.py",
                 "src:tools/navmesh/bsa.py", "src:tools/navmesh/nif.py", "src:tools/navmesh/solid.py",
                 "src:tools/navmesh/params.py", "src:tools/navmesh/inputs.py",
                 "db:flora_base", "db:flora_class", "db:flora_family", "db:flora_guild", "db:flora_guild_member",
                 "db:region_flora", "db:habitat", "db:road", "db:road_class", "db:road_node", "db:road_vertex", PLACE_SPOT,
                 "db:water_kind", "db:region", "src:tools/newworld/place/__init__.py", "src:tools/newworld/place/__main__.py",
                 "src:tools/newworld/place/place.py", "src:tools/newworld/place/audit.py",
                 "src:tools/newworld/place/texsets.py", IDSPACE_PLACE),
          check_reads=("src:tools/newworld/place/checks.py",),
          writes=("out:newworld/plugin/placed/flora/manifest.json", "out:newworld/plugin/placed/flora/bases.json"),
          agree=(("out:newworld/plugin/placed/flora/manifest.json#build_id", "out:newworld/terrain/build.json#id", "eq"),),
          base=True, gb=3.4, minutes=3.5),
    Stage("flora-patch", "the world's plants' local patches over their fixed base: each row of flora_patches.jsonl "
                         "re-places its cells by today's rules, every other row the base's to the byte (tools/newworld/place/patch.py)",
          cmds=((PY, "-m", "tools.newworld.place", "patch", "apply"),),
          checks=((PY, "-m", "tools.newworld.place", "patch", "check"),),
          redo=(PY, "-m", "tools.newworld.place", "patch", "count"), grain="cells",
          reads=(PLACED, "out:newworld/plugin/placed/flora/bases.json", f"src:{FLORA_PATCHES}", *ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", BUILD, "out:newworld/margin_cells.json",
                 "out:newworld/research/flora_catalogue.json", "out:newworld/research/hollow_extra.json", LAID,
                 "src:tools/navmesh/esm.py", "src:tools/navmesh/meshes.py", "src:tools/navmesh/pose.py",
                 "src:tools/navmesh/bsa.py", "src:tools/navmesh/nif.py", "src:tools/navmesh/solid.py",
                 "src:tools/navmesh/params.py", "src:tools/navmesh/inputs.py",
                 "db:flora_base", "db:flora_class", "db:flora_family", "db:flora_guild", "db:flora_guild_member",
                 "db:region_flora", "db:habitat", "db:road", "db:road_class", "db:road_node", "db:road_vertex", PLACE_SPOT,
                 "db:water_kind", "db:region", "src:tools/newworld/place/__init__.py", "src:tools/newworld/place/__main__.py",
                 "src:tools/newworld/place/place.py", "src:tools/newworld/place/audit.py",
                 "src:tools/newworld/place/patch.py", "src:tools/newworld/place/seat.py",
                 "src:tools/newworld/place/openpad.py",
                 "src:tools/newworld/place/hollow.py",
                 "src:tools/newworld/place/texsets.py", IDSPACE_PLACE),
          writes=("out:newworld/plugin/patch/flora/manifest.json", "out:newworld/plugin/patch/flora/bases.json"),
          patch=True, gb=1.0, minutes=0.2),
    Stage("edits", "the edits of single placed things applied over the placement (nothing is placed again), the edited things judged",
          cmds=((PY, "-m", "tools.newworld.place", "edits", "apply", "--edits", EDITS_FILE, "--placed", "out/newworld/plugin/patch/flora"),),
          redo=(PY, "-m", "tools.newworld.place", "edits", "count", "--edits", EDITS_FILE, "--placed", "out/newworld/plugin/patch/flora"),
          grain="shard rows",
          checks=((PY, "-m", "tools.newworld.place", "edits", "check", "--edits", EDITS_FILE, "--placed", "out/newworld/plugin/patch/flora"),
                  (PY, "-m", "tools.newworld.world.roadclear", "refs", "--plugin", PLUGIN)),
          reads=(*ORIGIN, PATCHED, "out:newworld/plugin/patch/flora/bases.json", f"src:{EDITS_FILE}", LAID, "db:flora_base", "db:flora_family",
                 "out:newworld/plugin/refs/roads/clear.json",
                 "src:newworld/sources/key.json", "src:tools/newworld/place/edits.py", "src:tools/newworld/place/__main__.py",
                 "src:tools/newworld/place/__init__.py", "src:tools/newworld/place/seat.py", "src:tools/newworld/place/surface.py", "src:tools/newworld/place/audit.py", IDSPACE_EDITS),
          check_reads=("src:tools/newworld/world/roadclear.py", "src:tools/newworld/world/roadpatch.py",
                       "src:tools/newworld/world/roadpaint.py", "src:tools/newworld/world/texture.py",
                       "src:tools/newworld/landcover.py", "src:tools/newworld/terrain.py", LAND, LANDCOVER, "out:newworld/landcover/legend.json", BUILD, "db:water_kind", "db:road", "db:road_class",
                       "db:road_vertex", "src:tools/navmesh/pose.py", "src:tools/navmesh/solid.py", "src:tools/navmesh/params.py"),
          writes=("out:newworld/plugin/refs/flora/manifest.json", "out:newworld/plugin/refs/flora/bases.json",
                  "out:newworld/plugin/refs/flora/counts.json", "out:newworld/plugin/refs/flora/edits.json",
                  "out:newworld/plugin/refs/flora/cy*.jsonl"),
          agree=(("out:newworld/plugin/refs/flora/manifest.json#build_id", "out:newworld/terrain/build.json#id", "eq"),),
          gb=0.8, minutes=0.2),
    Stage("signposts", "a signpost at each road junction whose roads lead to two or more settlements, an arm named for each "
                       "(docs/design/signposts.md), and its check: posts, arms' headings, names, nothing on a road, in "
                       "water or in a place",
          cmds=((PY, "-m", "tools.newworld.signposts", "run", "--out", PLUGIN),),
          checks=((PY, "-m", "tools.newworld.signposts", "check", "--out", PLUGIN),),
          check_reads=(LAID,),
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", BUILD, "db:road", "db:road_class",
                 "db:road_node", "db:road_vertex", "db:place[id,name,place_kind_id,status,world_x,world_y,footprint_radius_m]",
                 "src:newworld/places/*/place.json#fit.anchor,radius_m", "src:tools/newworld/signposts.py", "src:tools/newworld/roadnet.py",
                 "src:newworld/sources/signpost_patches.jsonl", "src:tools/places/assets/__init__.py", "src:tools/places/assets/resolve.py",
                 "src:tools/newworld/place/place.py", "src:tools/places/variant.py"),
          writes=("out:newworld/plugin/refs/signs/manifest.json",),
          agree=(("out:newworld/plugin/refs/signs/manifest.json#build_id", "out:newworld/terrain/build.json#id", "eq"),),
          gb=1.0, minutes=0.3),
    Stage("caches", "a hand-made reward on each landmark the relief made, tucked on its far flank with two of the cell's "
                    "own boulders and a shrub (docs/design/landmark-rewards.md), and its check: every row laid, worth "
                    "within its band's tier, nothing Nordic, seated as Skyrim's are",
          cmds=((PY, "-m", "tools.newworld.caches", "run", "--out", PLUGIN),),
          checks=((PY, "-m", "tools.newworld.caches", "check", "--out", PLUGIN),),
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", FLORA, "db:place[id,world_x,world_y,footprint_radius_m]",
                 "src:newworld/places/*/place.json#fit.anchor,radius_m", "src:newworld/sources/caches.jsonl",
                 "src:newworld/sources/relief/forms.jsonl", "src:newworld/sources/stock/scale.json",
                 "src:tools/newworld/caches.py", "src:tools/newworld/signposts.py", "src:tools/newworld/idspace.py",
                 "src:tools/newworld/place/place.py", "src:tools/places/stock/records.py", "src:tools/places/variant.py", "src:tools/argonia_world/esm.py", "src:tools/navmesh/placed.py",
                 "src:tools/navmesh/meshes.py", "src:tools/navmesh/esm.py", "src:tools/navmesh/bsa.py", LAID_MODELS),
          writes=("out:newworld/plugin/refs/caches/manifest.json",),
          patch=True, gb=1.0, minutes=0.5),
    Stage("road-pieces", "every road laid in pieces by its builder and class (docs/design/roads-by-builder.md): Skyrim's road "
                         "meshes in the marsh-mud or ash skin on main roads, boardwalks, docks and plank bridges over water "
                         "and wet ground; and its check: every piece against the land's own triangles, every bridge on dry banks",
          cmds=((PY, "-m", "tools.newworld.roadpieces", "run", "--out", PLUGIN),),
          checks=((PY, "-m", "tools.newworld.roadpieces", "check", "--out", PLUGIN),),
          redo=(PY, "-m", "tools.newworld.roadpieces", "count", "--out", PLUGIN), grain="roads",
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", "db:road", "db:road_vertex", "db:road_node",
                 "src:newworld/places/*/place.json#fit.anchor,radius_m", "src:newworld/sources/roads/builders.jsonl",
                 "src:newworld/sources/roads/pieces.json", "src:tools/newworld/roadpieces.py", "src:newworld/sources/roads/ends.jsonl", "src:tools/newworld/roadkit.py",
                 "src:tools/newworld/codekey.py",
                 "src:tools/newworld/place/__init__.py", "src:tools/newworld/place/place.py", "src:tools/newworld/place/texsets.py",
                 "src:tools/places/variant.py", "src:tools/navmesh/pose.py", "src:tools/navmesh/meshes.py",
                 "src:tools/navmesh/nif.py", "src:tools/navmesh/bsa.py", "src:tools/navmesh/params.py", LAID_MODELS,
                 "out:newworld/plugin/patch/flora/manifest.json"),
          writes=("out:newworld/plugin/refs/roads/manifest.json", "out:newworld/plugin/refs/roads/clear.json"),
          agree=(("out:newworld/plugin/refs/roads/manifest.json#build_id", "out:newworld/terrain/build.json#id", "eq"),),
          patch=True, gb=1.0, minutes=1.0),
    Stage("road-kit", "the Imperial roads built by the Gideon city kit's own roadway (setts, kerbs, walls, Causeway and "
                      "Viaduct spans) on our land, one route at a time and resumable, worn by distance from the nearest "
                      "living Imperial place (tools/newworld/roadkit.py); and its check: every carriageway against the land",
          cmds=((PY, "-m", "tools.newworld.roadkit", "sites", "--out", "out/newworld/roadkit"),
                (PY, "-m", "tools.newworld.roadkit", "build", "out/newworld/roadkit"),
                (PY, "-m", "tools.newworld.roadkit", "lay", "out/newworld/roadkit", "--out", PLUGIN)),
          checks=((PY, "-m", "tools.newworld.roadkit", "check", "out/newworld/roadkit", "--out", PLUGIN),),
          redo=(PY, "-m", "tools.newworld.roadkit", "count", "--out", "out/newworld/roadkit"), grain="routes",
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", "db:road", "db:road_vertex", "db:road_node",
                 "db:place", "src:newworld/places/*/place.json#fit.anchor,radius_m", "src:newworld/sources/roads/builders.jsonl",
                 "src:newworld/sources/roads/levels/*.json",
                 "src:newworld/sources/roads/ends.jsonl", "src:tools/newworld/world/place_ground.py", "src:tools/newworld/roadkit.py", "src:tools/newworld/roadkit_kit.py", "src:tools/newworld/roadpieces.py", "src:tools/newworld/codekey.py",
                 "src:tools/newworld/place/__init__.py", "src:tools/newworld/place/place.py",
                 "src:tools/places/variant.py", "src:tools/places/assets/nifglb.py", "src:tools/newworld/place/texsets.py",
                 "src:tools/navmesh/pose.py", "src:tools/navmesh/meshes.py", "src:tools/navmesh/nif.py",
                 "src:tools/navmesh/bsa.py", "src:tools/navmesh/params.py"),
          writes=("out:newworld/plugin/refs/roadkit/manifest.json",),
          agree=(("out:newworld/plugin/refs/roadkit/manifest.json#build_id", "out:newworld/terrain/build.json#id", "eq"),),
          patch=True, gb=1.0, minutes=13.0),
    Stage("road-verge", "the kit roads' edges dressed along their length with held ground cover of the world's flora "
                        "set, wetter where the land is wet (tools/newworld/roadkit.py verge); and its check: each "
                        "route's edge outside the places bare no more than the seams tool allows",
          cmds=((PY, "-m", "tools.newworld.roadkit", "verge", "--out", PLUGIN),),
          checks=((PY, "-m", "tools.newworld.roadkit", "vcheck", "--out", PLUGIN),),
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", "db:road", "db:road_vertex", "db:road_node",
                 "db:place", "src:newworld/places/*/place.json#fit.anchor,radius_m",
                 "out:newworld/plugin/refs/roadkit/manifest.json", "out:newworld/plugin/refs/flora/bases.json",
                 f"out:{ROAD_PATCHES[4:]}",
                 "src:newworld/sources/roads/ends.jsonl", "src:tools/newworld/world/place_ground.py", "src:tools/newworld/roadkit.py", "src:tools/newworld/roadpieces.py", "src:tools/newworld/codekey.py",
                 "src:tools/newworld/place/__init__.py", "src:tools/newworld/place/place.py", "src:tools/newworld/place/texsets.py",
                 "src:tools/places/variant.py", "src:tools/places/assets/nifglb.py",
                 "src:tools/navmesh/pose.py", "src:tools/navmesh/meshes.py"),
          writes=("out:newworld/plugin/refs/roadverge/manifest.json",),
          agree=(("out:newworld/plugin/refs/roadverge/manifest.json#build_id", "out:newworld/terrain/build.json#id", "eq"),),
          patch=True, gb=1.0, minutes=5.0),
    Stage("paint", "the ground paint, and its check on the engine's view: layers, seams, overbright, edges, roads, swathes, grass height",
          cmds=((PY, "-m", "tools.newworld.keyed", "paint", "--out", PLUGIN),),
          proof=(PY, "-m", "tools.newworld.proofs", "paint", "--plugin", PLUGIN),
          checks=((PY, "-m", "tools.newworld.world.texcheck", "--out", PLUGIN),
                  (PY, "-m", "tools.newworld.world.grasscheck"),
                  (PY, "-m", "tools.newworld.dressing.ground_colour")),
          reads=(LAND, LANDCOVER, "db:habitat", "db:region", "db:road", "src:tools/newworld/world/texture.py",
                 "src:tools/newworld/world/roadpaint.py", "src:tools/newworld/landcover.py", "src:tools/newworld/terrain.py",
                 *ORIGIN),
          check_reads=("src:tools/newworld/world/texcheck.py", "src:tools/newworld/world/grasscheck.py", "src:tools/argonia_world/esm.py",
                       "src:tools/places/assets/resolve.py", LAID,
                       "src:tools/newworld/dressing/ground_colour.py", "src:tools/newworld/dressing/grass_census.py",
                       "out:newworld/dressing/grass_census.json",
                       "src:newworld/sources/identity/adjacency.json", "src:newworld/sources/identity/regions.json"),
          writes=("out:newworld/plugin/tex/manifest.json", "out:newworld/plugin/tex/materials.json"),
          agree=(("out:newworld/plugin/tex/manifest.json#key", "out:newworld/plugin/land/manifest.json#key", "starts"),),
          after=EARLY_CHECKS, gb=5.6, minutes=21.0, base=True),
    Stage("relief-paint", "the ground paint over the new hills: each cell the relief layer changes painted again by the "
                          "base's own painter on the relief's slope and habitat, in rows of their own beside the base's "
                          "(tools/newworld/world/relief_paint.py); empty while the relief is off",
          cmds=((PY, "-m", "tools.newworld.world.relief_paint", "apply", "--plugin", PLUGIN),),
          checks=((PY, "-m", "tools.newworld.world.relief_paint", "check", "--plugin", PLUGIN),),
          reads=(LAND, LANDCOVER, PATCH_LAND, RELIEF_CONTENT, "out:newworld/plugin/tex/manifest.json#key",
                 "out:newworld/plugin/tex/materials.json", "src:tools/newworld/world/relief_paint.py", "src:tools/newworld/codekey.py",
                 "src:tools/newworld/world/relief_read.py", "src:tools/newworld/world/texture.py",
                 "src:tools/newworld/world/roadpaint.py", "src:tools/newworld/landcover.py", "src:tools/newworld/frame.py"),
          writes=(PATCH_RELIEF_TEX, RELIEF_TEX_READS[1]),
          gb=5.6, minutes=17.0),
    Stage("road-paint", "the road paint patch over the fixed base: a road keeps its grassless paint to the water's edge and no grass on the triangles its walked corridor touches, "
                        "only the quadrants it reaches, rewritten in rows of their own beside the base's (tools/newworld/world/roadpatch.py)",
          cmds=((PY, "-m", "tools.newworld.world.roadpatch", "apply", "--plugin", PLUGIN),),
          checks=((PY, "-m", "tools.newworld.world.roadpatch", "check", "--plugin", PLUGIN),),
          redo=(PY, "-m", "tools.newworld.world.roadpatch", "count", "--plugin", PLUGIN), grain="rows of cells",
          reads=(LAND, LANDCOVER, "out:newworld/plugin/tex/manifest.json#key", "out:newworld/plugin/tex/materials.json",
                 "src:tools/newworld/world/roadpatch.py", "src:tools/newworld/world/groundmosaic.py", "src:tools/newworld/world/roadpaint.py", "src:tools/newworld/world/texture.py",
                 "src:tools/newworld/world/texcheck.py", "src:tools/newworld/landcover.py", "src:tools/newworld/terrain.py",
                 "src:tools/newworld/frame.py", "src:tools/newworld/world/relief_paint.py", "src:tools/newworld/codekey.py",
                 "src:tools/newworld/world/groundtex.py", "out:newworld/plugin/refs/roadkit/manifest.json", "out:newworld/plugin/refs/roads/manifest.json", "src:tools/places/assets/resolve.py", *RELIEF_TEX_READS),
          # roadclear is the check's alone (roadpatch.check calls its paint_faults): its refs rule never reaches the paint
          check_reads=("defs:tools.newworld.world.roadclear:paint_faults",),
          writes=(PATCH_TEX,),
          agree=((PATCH_TEX + "#base_key", "out:newworld/plugin/tex/manifest.json#key", "eq"),),
          gb=0.5, minutes=0.2),
    Stage("mist", "the low mist over marsh, swamp and pond, and the sea's wave markers on its waterline",
          cmds=((PY, "-m", "tools.newworld.world.mist", "--out", PLUGIN),
                (PY, "-m", "tools.newworld.world.shore_sound", "--out", PLUGIN)),
          reads=(*ORIGIN, LAND, LANDCOVER, CELLS, "out:newworld/plugin/refs/flora/counts.json", BUILD, "db:region_atmosphere", "db:atmosphere_class",
                 "src:newworld/sources/atmosphere/classes.json", "src:tools/newworld/world/mist.py", "src:tools/newworld/codekey.py",
                 "src:tools/newworld/atmosphere.py", "src:tools/newworld/world/shore_sound.py", DBPY),
          writes=("out:newworld/plugin/refs/mist/manifest.json", "out:newworld/plugin/refs/shore/manifest.json"),
          agree=(("out:newworld/plugin/refs/mist/manifest.json#build_id", "out:newworld/plugin/land/manifest.json#build_id", "eq"),),
          gb=0.3, minutes=0.2),
    Stage("atmosphere", "the weather, image space, lighting and climate records' spec",
          cmds=((PY, "-m", "tools.newworld.atmosphere", "spec", "--plugin", PLUGIN),
                (PY, "-m", "tools.newworld.soundscape", "spec", "--plugin", PLUGIN)),
          after=("tools",),
          reads=(*ORIGIN, "src:newworld/sources/atmosphere/*.json", "src:newworld/sources/identity/*.json", "src:tools/newworld/sound.py",
                 "src:newworld/sources/soundscape/*.json", "src:tools/newworld/soundscape.py", "db:atmosphere_class", "db:region_atmosphere",
                 f"ext:{GAME}/Skyrim.esm", f"ext:{GAME}/Update.esm", f"ext:{GAME}/Tropical Skyrim.esp", "src:tools/newworld/atmosphere.py",
                 "src:tools/newworld/looks.py", DBPY),
          writes=("out:newworld/plugin/atmosphere.json",), gb=0.5, minutes=0.2, lock="dotnet"),
    Stage("height-fog", "Community Shaders' height fog: a settings file per weather in the mod row, staged",
          cmds=((PY, "-m", "tools.newworld.atmosphere_cs", "write", "--plugin", PLUGIN),
                ("python3", "infra/gpu-box/stack.py", "stage")),
          reads=("out:newworld/plugin/atmosphere.json", LAND, LANDCOVER, BUILD, "db:region_atmosphere",
                 "src:tools/newworld/atmosphere_cs.py", "src:tools/newworld/atmosphere.py", "src:tools/newworld/looks.py",
                 "src:tools/newworld/world/mist.py", "src:newworld/places/*/place.json#fit.anchor,radius_m",
                 "src:tools/places/variant.py"),
          writes=("src:mods/dependencies.json",),
          gb=1.5, minutes=1.0, lock="stack"),
    Stage("navmesh", "the navmesh of every land cell round the placed objects, its seams and paths checked",
          cmds=(NAVMESH_SAMPLE, (PY, "-m", "tools.navmesh", "build", "--plugin", PLUGIN, "--out", f"{PLUGIN}/navmesh")),
          checks=((PY, "-m", "tools.newworld.world.navobjects", "--plugin", PLUGIN),),
          proof=(PY, "-m", "tools.navmesh", "current", "--plugin", PLUGIN, "--out", f"{PLUGIN}/navmesh"),
          redo=(PY, "-m", "tools.navmesh", "count", "--plugin", PLUGIN, "--out", f"{PLUGIN}/navmesh"), grain="placed cell rows",
          reads=(LAND, PATCH_LAND, FLORA, "out:newworld/plugin/refs/flora/bases.json", "out:newworld/plugin/refs/mist/manifest.json",
                 "out:newworld/plugin/refs/roads/manifest.json", "out:newworld/plugin/refs/roadkit/manifest.json", "out:newworld/plugin/refs/roadverge/manifest.json", "out:newworld/margin_cells.json", "out:newworld/scope_cells.json", "db:road", "db:road_vertex", LAID_MODELS,
                 PLACE_SPOT, "src:tools/navmesh/ArgoniaNav/**/*.cs", "src:tools/navmesh/*.py",
                 "src:tools/newworld/world/units.py"),
          check_reads=("src:tools/newworld/world/navobjects.py",),
          writes=("out:newworld/plugin/navmesh/build.json", "out:newworld/plugin/navmesh/check.json"),
          agree=(("out:newworld/plugin/navmesh/build.json#build_id", "out:newworld/plugin/land/manifest.json#build_id", "eq"),),
          after=EARLY_CHECKS + ("tools",), gb=0.8, minutes=17.0),  # the fast test 2, the province 15
    Stage("map", "map markers and pan box, the named teleports, the LOD plan, the travel power's pages from the "
          "teleports; then every landing checked and every page's cell held to a teleport",
          cmds=((PY, "-m", "tools.newworld.world.mapdata", "build", "--plugin", PLUGIN),
                (PY, "-m", "tools.newworld.travel_menu", "generate", "--plugin", PLUGIN)),
          checks=((PY, "-m", "tools.newworld.teleports", "check", "--plugin", PLUGIN),
                  (PY, "-m", "tools.newworld.travel_menu", "check", "--plugin", PLUGIN)),
          reads=(*ORIGIN, LAND, CELLS, FLORA, "out:newworld/plugin/refs/flora/bases.json", "out:newworld/plugin/refs/mist/manifest.json",
                 "out:newworld/scope_cells.json", "out:newworld/margin_cells.json", PLACE_MAP, "db:place_kind", "src:newworld/places/*/spaces/exterior/refs.jsonl#cells:pos",
                 BUILT_PLACES[0], *BUILT_PLACES[2:],
                 "src:tools/newworld/world/lod_models.json", LAID,
                 "src:tools/newworld/world/mapdata.py", "src:tools/newworld/teleports.py",
                 "src:newworld/sources/precision/creature_spots.json",
                 "src:tools/newworld/world/lodplan.py", "src:tools/newworld/world/units.py",
                 "src:tools/newworld/travel_menu.py", "src:tools/newworld/worldspaces.py", "src:newworld/sources/worldspaces.json",
                 "src:newworld/sources/music/place_cells.json", "ext:out/places/plugin/ArgoniaNWPlaces.esp"),
          writes=("out:newworld/plugin/map/map.json", "out:newworld/plugin/map/markers.json", "out:newworld/plugin/map/locations.json",
                  "out:newworld/plugin/map/teleports.json", "out:newworld/plugin/map/lodplan.json",
                  "src:newworld/sources/travel/menu.json"),
          agree=(("out:newworld/plugin/map/teleports.json#build_id", "out:newworld/plugin/land/manifest.json#build_id", "eq"),
                 ("out:newworld/plugin/map/lodplan.json#bases_key", "out:newworld/plugin/refs/flora/bases.json#key", "eq")),
          gb=1.5, minutes=1.0),
    Stage("ecology", "the creatures, critters and harvestables between places, by region, band and hyperlocal ground: the world's creatures' fixed base",
          cmds=((PY, "-m", "tools.newworld.ecology.place", "run", "--out", PLUGIN),
                (PY, "-m", "tools.newworld.ecology.harvest", "run", "--out", PLUGIN),
                (PY, "-m", "tools.newworld.ecology.patch", "adopt")),
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", FLORA, "out:newworld/plugin/map/teleports.json",
                 "db:cell", "db:danger_band", "src:newworld/sources/ecology/**/*", "src:newworld/sources/magic/magic.json#hostile_spells", "src:newworld/sources/terrain_held.json",
                 "src:tools/newworld/ecology/place.py", "src:tools/newworld/ecology/thicken.py", "src:tools/newworld/ecology/foes.py", "src:tools/newworld/ecology/looks.py", "src:tools/newworld/ecology/people.py", "src:newworld/sources/ecology/skyrim_roads.json", "src:tools/newworld/ecology/seen.py", "src:tools/newworld/ecology/grass.py", "src:newworld/sources/ecology/grass_heights.json", "src:tools/newworld/ecology/harvest.py", "src:tools/newworld/ecology/toughness.py", "src:tools/newworld/ecology/critter_audit.py", "src:tools/newworld/ecology/country.py", "src:newworld/sources/ecology/skyrim_country.json", "src:newworld/sources/ecology/marsh_critters.json", "src:tools/newworld/ecology/roster_check.py", "src:tools/newworld/ecology/anim_audit.py", "src:tools/newworld/ecology/census.py", "src:tools/argonia_world/esm.py", "src:tools/places/assets/resolve.py",
                 "out:newworld/cell_region.json", "out:newworld/water_classified.json", IDSPACE_ECOLOGY, PLACE_CLEAR, "src:tools/newworld/ecology/patch.py",
                 "src:tools/newworld/ecology/approach.py", "src:tools/newworld/ecology/swarm.py"),
          writes=("out:newworld/plugin/placed/ecology/manifest.json", "out:newworld/plugin/placed/ecology/actors.json",
                  "out:newworld/plugin/placed/ecology/harvest/manifest.json", "out:newworld/plugin/placed/ecology/harvest/records.json"),
          agree=(("out:newworld/plugin/placed/ecology/manifest.json#build_id", "out:newworld/plugin/land/manifest.json#build_id", "eq"),),
          after=("navmesh",), base=True, gb=1.0, minutes=0.5),
    Stage("ecology-patch", "the world's creatures' local patches over their fixed base: each row of ecology_patches.jsonl "
                           "swaps a record, removes one, re-places named cells, sets landing markers or lays the calm "
                           "life round built places' ways in; every other row the base's to the byte "
                           "(tools/newworld/ecology/patch.py); checked",
          cmds=((PY, "-m", "tools.newworld.ecology.patch", "apply"),),
          checks=((PY, "-m", "tools.newworld.ecology.patch", "check"),
                  (PY, "-m", "tools.newworld.ecology.place", "check", "--out", PLUGIN),
                  (PY, "-m", "tools.newworld.ecology.harvest", "check", "--out", PLUGIN),
                  (PY, "-m", "tools.newworld.ecology.roster_check"),
                  (PY, "-m", "tools.newworld.ecology.anim_audit", "--actors", PLUGIN + "/ecology/actors.json", "--esm", "")),
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", *FLORA_SPOTS, TELEPORTS_CLEAR,
                 "db:cell", "db:danger_band", "src:newworld/sources/ecology/**/*", "src:newworld/sources/magic/magic.json#hostile_spells", "src:newworld/sources/terrain_held.json",
                 "src:tools/newworld/ecology/place.py", "src:tools/newworld/ecology/thicken.py", "src:tools/newworld/ecology/foes.py", "src:tools/newworld/ecology/waylay.py", "src:tools/newworld/ecology/spacing.py", "src:newworld/sources/encounter_spacing.json", "src:tools/newworld/ecology/looks.py", "src:tools/newworld/ecology/people.py", "src:newworld/sources/ecology/skyrim_roads.json", "src:tools/newworld/ecology/seen.py", "src:tools/newworld/ecology/grass.py", "src:newworld/sources/ecology/grass_heights.json", "src:tools/newworld/ecology/harvest.py", "src:tools/newworld/ecology/toughness.py", "src:tools/newworld/ecology/critter_audit.py", "src:tools/newworld/ecology/country.py", "src:newworld/sources/ecology/skyrim_country.json", "src:newworld/sources/ecology/marsh_critters.json", "src:tools/newworld/ecology/roster_check.py", "src:tools/newworld/ecology/anim_audit.py", "src:tools/newworld/ecology/census.py", "src:tools/argonia_world/esm.py", "src:tools/places/assets/resolve.py",
                 "out:newworld/cell_region.json", "out:newworld/water_classified.json", IDSPACE_ECOLOGY, PLACE_CLEAR,
                 "out:newworld/plugin/placed/ecology/manifest.json", "out:newworld/plugin/placed/ecology/actors.json",
                 f"src:{ECOLOGY_PATCHES}", "src:tools/newworld/ecology/patch.py", "src:tools/newworld/ecology/window.py", "src:tools/newworld/place/place.py",
                 *PLACE_APPROACH),
          writes=("out:newworld/plugin/ecology/manifest.json", "out:newworld/plugin/ecology/actors.json", "out:newworld/ecology-fids.json",
                  "out:newworld/plugin/ecology/check.json", "out:newworld/plugin/ecology/harvest/manifest.json",
                  "out:newworld/plugin/ecology/harvest/records.json", "out:newworld/plugin/ecology/harvest/check.json"),
          redo=(PY, "-m", "tools.newworld.ecology.patch", "count"), grain="rows",
          patch=True, gb=1.0, minutes=0.5),
    Stage("dressing", "the small signature things of each region (two kinds no neighbour has), by Skyrim's rate per sort; checked",
          cmds=((PY, "-m", "tools.newworld.dressing.place", "run"),),
          checks=((PY, "-m", "tools.newworld.dressing.place", "check"),),
          reads=(*ORIGIN, LAND, LANDCOVER, "out:newworld/landcover/legend.json", FLORA, TELEPORTS_CLEAR,
                 "db:cell", "src:newworld/sources/dressing/**/*", "src:newworld/sources/identity/adjacency.json",
                 "src:newworld/sources/terrain_held.json", "src:tools/newworld/dressing/place.py", "src:tools/newworld/dressing/hang_points.py", DRESS_SEAT, "src:tools/navmesh/pose.py",
                 "src:tools/newworld/ecology/place.py", "src:tools/newworld/world/texture.py", "src:tools/newworld/assets_audit.py",
                 "src:tools/places/assets/resolve.py", "src:tools/argonia_world/esm.py", IDSPACE_DRESSING),
          writes=("out:newworld/plugin/dressing/manifest.json", "out:newworld/plugin/dressing/check.json"),
          agree=(("out:newworld/plugin/dressing/manifest.json#build_id", "out:newworld/plugin/land/manifest.json#build_id", "eq"),),
          after=("navmesh",), gb=1.0, minutes=0.5),
    Stage("smithing", "the items ladder's records for the writer: the ladder items, their stat overrides, the forge and "
                      "tempering recipes and the new ingredient items (docs/design/items.md)",
          cmds=((PY, "-m", "tools.newworld.world.smithing", "run", "--out", PLUGIN),),
          reads=("src:newworld/sources/stock/item_material.json", "src:newworld/sources/stock/recipes.json",
                 "src:newworld/sources/stock/power.json", "src:newworld/sources/stock/recipe_rules.json",
                 "src:newworld/sources/stock/materials.json", "src:newworld/sources/stock/scale.json",
                 "src:tools/newworld/world/smithing.py", "src:tools/newworld/world/reachable.py", "src:tools/places/stock/split.py",
                 "src:mods/dependencies.json", "src:newworld/sources/stock/cooking.json", "src:newworld/story/data/db/stock_container_item.jsonl",
                 "src:newworld/story/data/db/stock_loose.jsonl", "src:newworld/story/data/db/trader_item.jsonl",
                 "src:newworld/story/data/db/person_item.jsonl", "src:tools/places/stock/records.py", "src:tools/argonia_world/esm.py", "src:tools/places/extract.py", "src:tools/places/stock/__init__.py",
                 "src:tools/places/draft/__init__.py", "src:tools/places/draft/rowcache.py"),   # its gear list is a kept row
          writes=("out:newworld/plugin/smithing/records.json",), gb=1.0, minutes=0.5),
    Stage("esm", "ArgoniaNewWorld.esm written, the map data applied, the isles made worldspaces of their own "
                 "(docs/design/worldspaces.md, proved against the file before), and the file's own check",
          cmds=(("tools/newworld/world/world.sh", "write"), ("tools/newworld/world/world.sh", "map"),
                ("tools/newworld/world/world.sh", "isles")),
          checks=(("tools/newworld/world/world.sh", "check"),
                  (PY, "-m", "tools.newworld.ecology.loot_check", "--esm", PLUGIN + "/ArgoniaNewWorld.esm"),
                  (PY, "-m", "tools.newworld.world.smithing", "check", "--out", PLUGIN),
                  (PY, "-m", "tools.newworld.world.groundtex", "--no-places", "--esm", PLUGIN + "/ArgoniaNewWorld.esm"),
                  (PY, "-m", "tools.newworld.caches", "readback", "--out", PLUGIN)),
          reads=(LAND, "out:newworld/plugin/patch/land", PATCH_TEX, "out:newworld/plugin/tex/manifest.json#key", "out:newworld/plugin/tex/materials.json", CELLS,
                 "out:newworld/plugin/atmosphere.json", FLORA, "out:newworld/plugin/refs/flora/bases.json",
                 "out:newworld/plugin/refs/mist", "out:newworld/plugin/refs/shore", "out:newworld/plugin/refs/signs", "out:newworld/plugin/refs/caches", "out:newworld/plugin/refs/roads", "out:newworld/plugin/refs/roadkit", "out:newworld/plugin/refs/roadverge",
                 "out:newworld/plugin/navmesh/build.json#sha256",
                 "out:newworld/plugin/map/map.json", "out:newworld/plugin/map/markers.json",
                 "out:newworld/plugin/map/teleports.json", "out:newworld/plugin/map/lodplan.json",
                 "out:newworld/plugin/map/locations.json", *WRITER_CS,
                 "out:newworld/plugin/ecology/manifest.json", "out:newworld/plugin/ecology/actors.json",
                 "out:newworld/plugin/ecology/harvest/manifest.json", "out:newworld/plugin/ecology/harvest/records.json",
                 "out:newworld/plugin/dressing/manifest.json", "out:newworld/plugin/smithing/records.json",
                 f"ext:{GAME}/Skyrim.esm", f"ext:{GAME}/Update.esm", f"ext:{GAME}/Black Marsh.esm", LAID,
                 "src:tools/newworld/world/world.sh", "src:tools/newworld/ecology/loot_check.py", "src:tools/argonia_world/esm.py", FORMIDS),
          check_reads=("src:tools/newworld/caches.py", "src:tools/newworld/world/smithing.py", "src:tools/newworld/world/reachable.py", "src:tools/newworld/world/groundtex.py", "src:tools/newworld/world/roadpaint.py", "src:tools/places/assets/resolve.py", "src:tools/places/extract.py",
                       "src:tools/places/stock/__init__.py", "src:tools/places/stock/records.py", "src:tools/places/stock/split.py"),
          adds=(FORMIDS,),
          writes=("out:newworld/plugin/ArgoniaNewWorld.esm", "out:newworld/plugin/ArgoniaNewWorld.json",
                  "out:newworld/plugin/check.txt", "out:newworld/plugin/smithing/copies.json",
                  "out:newworld/plugin/worldspaces.json", "out:newworld/plugin/worldspaces-check.txt"),
          agree=(("out:newworld/plugin/ArgoniaNewWorld.json#key", "out:newworld/plugin/land/manifest.json#key", "starts"),),
          after=("tools",), gb=6.0, minutes=3.0, lock="dotnet"),
    Stage("border", "two things: the border in the cells and the map's cloud model. Each worldspace's border region listed "
                    "in the cells that meet its inside, as Bethesda's are, each worldspace given the blank map cloud model and its map pan box: "
                    "a patch over the world file as it stands (docs/design/worldspaces.md, Borders)",
          cmds=((PY, "-m", "tools.newworld.border", "apply", "--plugin", PLUGIN),),
          checks=((PY, "-m", "tools.newworld.border", "check", "--plugin", PLUGIN),),
          reads=(ESM, "out:newworld/plugin/worldspaces.json", LAND, "src:tools/newworld/border.py", "src:tools/ArgoniaPlugin/NewWorldBorders.cs",
                 "src:tools/newworld/worldspaces.py", "src:tools/newworld/world/mapdata.py"),
          check_reads=(f"ext:{GAME}/Skyrim.esm", f"ext:{GAME}/Dragonborn.esm", f"ext:{STACK}/MO2/profiles/NewWorld/modlist.txt"),
          adds=(ESM,), writes=(ESM,), after=("tools",), gb=1.2, minutes=1.0, lock="dotnet", patch=True),   # 1.16 GB, 2.8 s: the overlay read over a file the esm stage gave its borders (2026-12-18)
    Stage("markers", "the marker plugin laid after the world file (ArgoniaMapMarkers.esp, Spriggit YAML in "
                     "plugin/ArgoniaMapMarkers, NewWorldMarkers.cs) written again over the new world file: the markers it "
                     "lacks or holds with another type, keyed on its sha256; after a rebuild that gave the file every "
                     "marker it holds no record; round-tripped and checked with the world file (plugin.sh markers)",
          cmds=(("bash", "tools/ArgoniaPlugin/plugin.sh", "markers"),
                # the settings page's major cities, pointed again at the markers this world file numbered
                (PY, "-m", "tools.newworld.settings_cities", "fix")),
          checks=((PY, "-m", "tools.newworld.settings_cities", "check"),),
          reads=(ESM, "out:newworld/plugin/worldspaces.json",   # the map data it makes fresh itself, as the map check does
                 "src:tools/ArgoniaPlugin/NewWorldMarkers.cs", "src:tools/ArgoniaPlugin/NewWorldMap.cs",
                 "src:tooling/map_owed.py", "src:tools/newworld/settings_cities.py", "src:tools/argonia_world/esm.py",
                 "src:newworld/sources/map/cities_on_map.json"),
          writes=("src:plugin/ArgoniaMapMarkers/RecordData.yaml", "src:plugin/ArgoniaMapMarkers.formids.json",
                  "src:plugin/Argonia/FormLists/ARG_CitiesOnMap - 910001_Argonia.esp.yaml",
                  "src:plugin/Argonia/FormLists/ARG_MapMarkersRetired - 910002_Argonia.esp.yaml"),
          proof=("bash", "tools/ArgoniaPlugin/plugin.sh", "markers", "--check"),
          after=("tools", "border"), gb=1.0, minutes=1.0, lock="dotnet"),
    Stage("readback", "the read-back of the written file: every requirement with a number",
          checks=((PY, "-m", "tools.newworld.verify", "--skip", f"{DOWNSTREAM_GROUPS},relief"),
                  (PY, "-m", "tools.newworld.assets_audit", "--plugin", PLUGIN + "/ArgoniaNewWorld.esm", "--json", "out/newworld/verify/assets.json"),
                  (PY, "-m", "tools.newworld.identity", "check"),
                  (PY, "-m", "tools.newworld.ecology.landing_check", "--places", "")),
          reads=(ESM, "out:newworld/plugin/ArgoniaNewWorld.json#key", "out:newworld/plugin/check.txt",
                 "out:newworld/plugin/navmesh/check.json#-check_s", "out:newworld/water_check.json",
                 "src:mods/dependencies.json", f"ext:{STACK}/installed-NewWorld.json", f"ext:{STACK}/installed.json",
                 f"ext:{STACK}/MO2/profiles/NewWorld/modlist.txt",
                 "src:mods/texture-aliases.json", "src:tools/ArgoniaPlugin/NewWorldVerify.cs", "src:tools/ArgoniaPlugin/WaterStudy.cs"),
          # what one check alone judges by: a change reruns the checks, and verify's groups stand on the same build
          check_reads=("src:newworld/sources/assets_missing_allowed.json", "src:newworld/sources/identity/*.json",
                       "src:tools/newworld/ecology/landing_check.py"),
          gb=2.7, minutes=3.5, lock="dotnet"),
    Stage("upload", "the world file and its records to the bucket",
          cmds=((PY, "-m", "tools.newworld.terrain_upload"), ("tools/newworld/world/world.sh", "upload")),
          reads=(BUILD, ESM, "out:newworld/plugin/ArgoniaNewWorld.json#key", "out:newworld/plugin/check.txt",
                 "src:tools/newworld/terrain_upload.py", *ORIGIN),
          after=("readback",), gb=0.2, minutes=0.5),
)


def check_modules(argv: tuple) -> list[str]:
    """The Python module a check command runs (`-m <module>`)."""
    return [argv[i + 1] for i, t in enumerate(argv[:-1]) if t == "-m"]


VERIFY = "tools.newworld.verify"


def verify_groups(argv: tuple) -> list[str] | None:
    """The read-back's groups a `verify` check runs (`--only a,b`, or every group but `--skip a,b`), else None."""
    if VERIFY not in check_modules(argv):
        return None
    from tools.newworld import verify
    a = list(argv)
    if "--only" in a:
        return sorted(a[a.index("--only") + 1].split(","))
    skip = set(a[a.index("--skip") + 1].split(",")) if "--skip" in a else set()
    return sorted(g for g in verify.GROUPS if g not in skip)


def check_code_specs(argv: tuple) -> list[str]:
    """What a check's own code is keyed by: each module it runs, whole (`code:`); the read-back by the code of the
    groups it runs alone (`verifygroups:`, verify.group_keys), so an edit to another group leaves it current."""
    g = verify_groups(argv)
    return [f"verifygroups:{','.join(g)}" if m == VERIFY and g is not None else m for m in check_modules(argv)]


def code_spec(m: str) -> str:
    """The read a check_code entry names: a module's whole code (`code:<module>`), or a spec as it stands."""
    return m if ":" in m else f"code:{m}"


# each stage's checks are read by their own code: the modules they run, with all they import
STAGES = tuple(s if s.check_code else
               __import__("dataclasses").replace(s, check_code=tuple(dict.fromkeys(m for c in s.checks for m in check_code_specs(c))))
               for s in STAGES)

# a read-back check keyed by its groups' code was keyed by verify's whole code before (rekey moves its record)
WIDER.update({m: "code:" + VERIFY for s in STAGES for m in s.check_code if m.startswith("verifygroups:")})

# every stage that reads the ground or the landcover after ground-patch reads the relief's heights too (relief_read.py),
# so switching the relief makes it stale; the fixed base's stages never read it (their plants and creatures move only
# through their patch stages' rows)
_after_gp = [s.name for s in STAGES][[s.name for s in STAGES].index("ground-patch") + 1:]
STAGES = tuple(__import__("dataclasses").replace(s, reads=(*s.reads, RELIEF_CONTENT))
               if (s.name in _after_gp and not s.base or s.name == "edits") and RELIEF_CONTENT not in s.reads
               and any(r in (LAND, LANDCOVER) or r.startswith("out:newworld/plugin/land/") for r in s.reads) else s
               for s in STAGES)
# and the code that chooses the file they open
STAGES = tuple(__import__("dataclasses").replace(s, reads=(*s.reads, "src:tools/newworld/world/relief_read.py"))
               if s.name in ("place", "paint", "road-paint", "mist", "height-fog", "map", "ecology", "dressing",
                             "flora-patch", "edits", "signposts", "navmesh", "ecology-patch", "atmosphere",
                             "road-levels", "road-pieces", "road-kit", "road-verge")
               and "src:tools/newworld/world/relief_read.py" not in s.reads else s for s in STAGES)

# What a world rebuild leaves stale beyond this machine's out/newworld: (what, the stages that feed it, where its recipe is)
DOWNSTREAM = (
    ("the LOD on the play machine (terrain, trees, objects, the map)", ("land", "paint", "ground-patch", "place", "edits", "map", "esm"),
     "the skill world-lod"),
    ("the play machine's deploy of ArgoniaNewWorld.esm", ("esm", "border"), "the skill world-build, section Deploy"),
    ("each built place's ground bundle, stages and build ({places})", ("terrain", "land", "paint", "ground-patch", "place", "edits", "navmesh", "esm", "border"),
     "the skill place-change"),
)


def owned_specs(s: Stage) -> tuple:
    """The outputs whose digests a stage's record keeps."""
    return s.writes if s.owns is True else tuple(s.owns or ())


def table_of(rest: str) -> str:
    """The table a `db:` read names: `place[id,px]` and `region_note{aspect_id=look}` read `place` and `region_note`."""
    return re.split(r"[\[{]", rest)[0]


def _picked(doc, name: str):
    """The value at a dotted name; through a list, the value of each of its items."""
    head, _, rest = name.partition(".")
    if isinstance(doc, list):
        return [_picked(x, name) for x in doc]
    v = doc.get(head) if isinstance(doc, dict) else None
    return _picked(v, rest) if rest else v


def _fields_of(text: str, rows: bool, names: list[str]) -> str:
    """The named fields of a JSON text, of each of its rows when it is a .jsonl's, as one canonical text."""
    docs = [json.loads(ln) for ln in text.splitlines() if ln.strip()] if rows else json.loads(text)
    if rows and len(names) == 1 and names[0].startswith("cells:"):   # the set of game cells a position field falls in
        f = names[0][6:]
        cells = {(math.floor(p[0] / 4096), math.floor(p[1] / 4096)) for p in (_picked(r, f) for r in docs)
                 if isinstance(p, list) and len(p) >= 2 and None not in p[:2]}
        return json.dumps(sorted(cells))
    got = [{n: _picked(r, n) for n in names} for r in docs] if rows else {n: _picked(docs, n) for n in names}
    return json.dumps(got, sort_keys=True)


def edit_notes(rows: list[dict], plugin: Path, edits: Path, places: Path, file=None) -> None:
    """With the edits stage to run: the edits of single placed things waiting in the source file, and what each
    stage and each machine redoes for them (tools/newworld/place/edits.py)."""
    state = {r["stage"]: r["state"] for r in rows}
    if state.get("edits", "current") == "current":
        return
    if state.get("place") not in ("current", "proved"):
        print("edits of placed things: the placement itself is made again first; every edit is then applied over the new one "
              "(kept where its thing still stands, re-anchored where the same thing stands within a metre, reported otherwise)", file=file)
        return
    try:
        from tools.newworld.place import edits as E
        E.print_pending(E.pending(edits, plugin / "placed/flora", plugin / "refs/flora", places), file)
    except (ImportError, OSError, ValueError, KeyError) as e:
        print(f"edits of placed things: not read ({type(e).__name__}: {e})", file=file)


# ---- the tree a rebuild works in --------------------------------------------------------------------------------

@dataclass
class Tree:
    repo: Path = REPO
    stages: tuple = STAGES
    out: Path = field(default=None)
    db: Path = field(default=None)
    state: Path = field(default=None)
    py: str = field(default=None)
    stack: Path = field(default=None)
    fresh: bool = False       # digest by content, whatever the cache holds: a run and a tool's proof decide so
    count: bool = False       # run the stale stages' counters (`Stage.redo`): the command line's plan and run do

    def redo_of(self, s) -> str:
        """What a run of a stale stage would redo: its counter's answer, else its grain."""
        if not (self.count and s.redo):
            return "the whole province" if s.grain == "whole" else f"only the {s.grain} whose inputs moved"
        env = dict(os.environ, PYTHONPATH=str(self.repo))
        try:
            got = subprocess.run([self.py if c == PY else c for c in s.redo], cwd=self.repo, env=env, capture_output=True,
                                 text=True, timeout=900)
            d = json.loads(got.stdout.strip().splitlines()[-1])
            return f"{d['redo']} of {d['of']} {d['unit']}" + (f" ({d['why']})" if d.get("why") else "")
        except Exception as e:      # a counter that cannot answer says so; the run still goes by the stage's key
            return f"not counted ({type(e).__name__}); grain: {s.grain}"
    pin_path: Path = field(default=None)
    regenerate_base: bool = False   # the owner asked for the province's ground to be made again (OVERRIDE): base stages run

    def __post_init__(self):
        self.repo = Path(self.repo)
        self.out = Path(self.out or self.repo / "out")
        self.db = Path(self.db or self.repo / "newworld/story/data/db")
        self.state = Path(self.state or self.out / "newworld/rebuild")
        self.stack = Path(self.stack or STACK)
        venv = Path.home() / ".argonia/venv/bin/python"
        self.py = self.py or (str(venv) if venv.exists() else sys.executable)
        self._cache: dict | None = None
        self._laid: dict[str, str] = {}
        self.by_name = {s.name: s for s in self.stages}
        self.pin_path = Path(self.pin_path or self.repo / BASE_PIN)
        self._pin: dict | None = None

    # -- the fixed base

    def base_specs(self, s: Stage) -> list[str]:
        """What of a base stage's outputs its identity covers: each `out:` file it writes, and the whole folder of
        shards beside a manifest it writes (BASE_DIRS)."""
        outs = [w for w in s.writes if w.startswith("out:")]
        return outs + [d for d in BASE_DIRS if any(w.startswith(d + "/") for w in outs)]

    def base_identity(self) -> dict:
        """{spec: digest} of every base stage's outputs as they stand on disk."""
        return {spec: self.digest(spec) for st in self.stages if st.base for spec in self.base_specs(st)}

    def pin(self) -> dict:
        if self._pin is None:
            try:
                self._pin = json.loads(self.pin_path.read_text())
            except (OSError, ValueError):
                self._pin = {}
        return self._pin

    def base_fault(self, s: Stage) -> str | None:
        """Why a base stage's outputs are not the pinned base, or None."""
        held = self.pin().get("outputs") or {}
        if not held:
            return f"the base has no pin ({BASE_PIN} missing)"
        bad = [spec for spec in self.base_specs(s) if held.get(spec) != self.digest(spec)]
        if not bad:
            return None
        return "its outputs are not the pinned base: " + ", ".join(b.split(":", 1)[1] for b in bad[:3]) + (
            f" and {len(bad) - 3} more" if len(bad) > 3 else "")

    # -- digests

    def _file_sha(self, p: Path) -> str:
        """A file's sha256. A plan remembers it by the file's inode, size, and times of change (the inode's own
        included: no edit keeps it), so it never reads a large output twice; `fresh` reads the file whatever is
        remembered."""
        from tools.newworld import codekey

        def whole() -> str:
            if p.suffix == ".py":          # a source's digest leaves out what it says (codekey.code_digest)
                return codekey.code_digest(p.read_bytes(), p.name).hex()[:20]
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for blk in iter(lambda: f.read(1 << 20), b""):
                    h.update(blk)
            return h.hexdigest()[:20]
        return self._remembered(p, str(p) + ("#ast1" if not codekey.LEGACY and p.suffix == ".py" else ""), whole)

    def _remembered(self, p: Path, slot: str, read) -> str:
        if self._cache is None:
            try:
                self._cache = json.loads((self.state / "digests.json").read_text())
            except (OSError, ValueError):
                self._cache = {}
        st = p.stat()
        sig = [st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns]
        hit = self._cache.get(slot)
        if not self.fresh and isinstance(hit, list) and hit[:4] == sig and len(hit) == 5:
            return hit[4]
        self._cache[slot] = [*sig, read()]
        return self._cache[slot][4]

    def _fields_sha(self, p: Path, names: list[str]) -> str:
        """The digest of the named fields of one JSON file (of each row of a .jsonl file), remembered as a file's is."""
        def fields() -> str:
            try:
                text = _fields_of(p.read_text(encoding="utf-8"), p.suffix == ".jsonl", names)
                if p.suffix != ".jsonl" and all(v is None for v in json.loads(text).values()):
                    return "none"    # a file that holds none of the fields: its readers pass it by as if it were absent
                return hashlib.sha256(text.encode()).hexdigest()[:20]
            except ValueError:
                return "unreadable"
        return self._remembered(p, f"{p}#{','.join(names)}", fields)

    def _fn_digest(self, p: Path, spec: str) -> str:
        """`<module>:<f>,<g>`: the digest of what each function returns, called with the folder that holds the
        stage's plugin (the file's parent's parent: map/teleports.json -> plugin), read afresh each time. The
        reader's own code and the other files the functions open are reads of the stage beside it."""
        import importlib
        if not p.exists():
            return "absent"
        mod, _, names = spec.partition(":")
        m = importlib.import_module(mod)

        def norm(v):
            if isinstance(v, (set, frozenset)):
                return sorted(norm(x) for x in v)
            if isinstance(v, dict):
                return {str(k): norm(x) for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [norm(x) for x in v]
            return v

        got = {n: norm(getattr(m, n)(p.parent.parent)) for n in names.split(",")}
        return hashlib.sha256(json.dumps(got, sort_keys=True).encode()).hexdigest()[:20]

    def _idspace_rows(self, p: Path, names: list[str]) -> str:
        """The digest of the named rows (allocators) of the form id table, each row's range and nothing else."""
        if not p.exists():
            return "absent"
        def rows() -> str:
            ns: dict = {"__file__": str(p), "__name__": "_idspace_key"}
            try:
                exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)     # the source itself, never a cached bytecode
                got = {r[0]: [r[1], r[2]] for r in ns["RANGES"] if r[0] in names}
            except Exception:
                return "unreadable"
            return hashlib.sha256(json.dumps(got, sort_keys=True).encode()).hexdigest()[:20]
        return self._remembered(p, f"{p}#{','.join(names)}", rows)

    def _laid_digest(self, profile: str, models: bool = False) -> str:
        """The stack as laid for a profile: its record's rows, plugins and files but for OWN_ROWS, and its load order.
        `models`: its plugins and the files a stage that reads shapes can read (MODEL_EXT) alone, so a texture, a
        sound or a script a row gains leaves the navmesh current."""
        rec, ml = self.stack / f"installed-{profile}.json", self.stack / "MO2/profiles" / profile / "modlist.txt"
        if not rec.exists():
            return "absent"
        sha = self._file_sha(rec) + (":models" if models else "")
        if sha not in self._laid:
            try:
                doc = json.loads(rec.read_text())
            except ValueError:
                return "unreadable"
            doc["rows"] = {k: v for k, v in (doc.get("rows") or {}).items() if k not in OWN_ROWS}
            doc["files"] = {k: v for k, v in (doc.get("files") or {}).items() if v[0] not in OWN_ROWS}
            if models:
                doc = {"plugins": doc.get("plugins"),
                       "files": {k: v[1] for k, v in doc["files"].items() if k.lower().endswith(MODEL_EXT)}}
            self._laid[sha] = hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()[:20]
        if not ml.exists():
            return f"{self._laid[sha]}:absent"
        text = ml.read_bytes()
        order = re.sub(rb"(?m)^\+(?:%s)\r?\n" % "|".join(SHADER_ROWS).encode(), b"", text)
        return f"{self._laid[sha]}:{self._file_sha(ml) if order == text else hashlib.sha256(order).hexdigest()[:20]}"

    def save_cache(self) -> None:
        if self._cache is not None and self.state.exists() and not_the_writer(self) is None:
            tmp = self.state / "digests.json.tmp"
            tmp.write_text(json.dumps(self._cache))
            os.replace(tmp, self.state / "digests.json")

    def _files(self, root: Path, pattern: str) -> list[Path]:
        p = root / pattern
        if any(c in pattern for c in "*?["):
            hits = sorted(q for q in root.glob(pattern) if q.is_file() and not {"__pycache__", "obj", "bin"} & set(q.parts))
        elif p.is_dir():
            hits = sorted(q for q in p.rglob("*") if q.is_file())
        else:
            hits = [p] if p.is_file() else []
        return hits

    def digest(self, spec: str) -> str:
        """The digest of one thing a stage reads; "absent" when it is not there."""
        kind, _, rest = spec.partition(":")
        if kind == "code":
            from tools.newworld import codekey
            files = codekey.closure(rest, self.repo)
            return codekey.files_digest(files, self.repo) if files else "absent"
        if kind == "ext":
            p = Path(rest).expanduser()
            return f"{p.stat().st_size}:{p.stat().st_mtime_ns}" if p.exists() else "absent"
        if kind in ("laid", "laidmodels"):
            return self._laid_digest(rest, kind == "laidmodels")
        if kind == "defs":               # named definitions of a module and all they reach (codekey.defs_code)
            from tools.newworld import codekey
            mod, _, names = rest.partition(":")
            return codekey.defs_code(mod, tuple(names.split(",")), self.repo) if codekey.module_file(mod, self.repo) else "absent"
        if kind == "verifygroups":       # the read-back's named groups by their own code (verify.group_keys)
            from tools.newworld import verify
            me = self.repo / "tools/newworld/verify.py"
            if not me.exists():
                return "absent"
            try:
                return self.key_of(verify.group_keys(rest.split(","), "", "", repo=self.repo, me=me))
            except (StopIteration, SyntaxError, KeyError, ValueError):    # not the read-back as written: the whole file
                return "file:" + self._file_sha(me)
        if kind == "db":
            m = re.fullmatch(r"([a-z_]+)(?:\{([a-z_]+)=([^}]*)\})?(?:\[(.*)\])?", rest)
            p = self.db / f"{m.group(1)}.jsonl"
            if not p.exists():
                return "absent"
            if not m.group(2) and not m.group(4):
                return self._file_sha(p)
            cols = [c.strip() for c in (m.group(4) or "").split(",") if c.strip()]
            drop, keep = {c[1:] for c in cols if c.startswith("-")}, [c for c in cols if not c.startswith("-")]
            only = (m.group(2), set(m.group(3).split("|"))) if m.group(2) else None
            h = hashlib.sha256()
            for ln in p.read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    r = json.loads(ln)
                    if only and str(r.get(only[0])) not in only[1]:
                        continue
                    r = {k: r.get(k) for k in keep} if keep else {k: v for k, v in r.items() if k not in drop}
                    h.update(json.dumps(r, sort_keys=True).encode() + b"\n")
            return h.hexdigest()[:20]
        root = self.repo if kind == "src" else self.out
        path, _, fields = rest.partition("#")
        if fields.startswith("fn="):     # what the named functions of a reader return on the file's folder
            return self._fn_digest(root / path, fields[3:])
        if fields and path.endswith("idspace.py"):
            return self._idspace_rows(root / path, fields.split(","))
        if fields == "exists":           # which files there are, never what is in them
            hits = self._files(root, path)
            return hashlib.sha256("\n".join(str(q.relative_to(root)) for q in hits).encode()).hexdigest()[:20] if hits else "absent"
        if fields and (any(c in path for c in "*?[") or path.endswith(".jsonl") or "." in fields):
            hits, names = self._files(root, path), fields.split(",")
            if not hits:
                return "absent"
            h, seen = hashlib.sha256(), False
            for q in hits:
                d = self._fields_sha(q, names)
                if d != "none":      # a place.json with no fit yet reads as no place to the stages that read fits
                    h.update(f"{q.relative_to(root)}:{d}\n".encode())
                    seen = True
            return h.hexdigest()[:20] if seen else "absent"
        if fields:
            p = root / path
            if not p.exists():
                return "absent"
            try:
                doc = json.loads(p.read_text())
            except ValueError:
                return "unreadable"
            names = fields.split(",")
            if all(n.startswith("-") for n in names):
                return hashlib.sha256(json.dumps({k: v for k, v in doc.items() if f"-{k}" not in names},
                                                 sort_keys=True).encode()).hexdigest()[:20]
            return json.dumps({k: doc.get(k) for k in names}, sort_keys=True)
        hits = self._files(root, path)
        if not hits:
            return "absent"
        if len(hits) == 1 and hits[0] == root / path:
            return self._file_sha(hits[0])
        h = hashlib.sha256()
        for q in hits:
            h.update(f"{q.relative_to(root)}:{self._file_sha(q)}\n".encode())
        return h.hexdigest()[:20]

    def inputs(self, s: Stage) -> dict:
        d = {spec: self.digest(spec) for spec in s.reads + s.check_reads + tuple(code_spec(m) for m in s.check_code)}
        d["commands"] = hashlib.sha256(json.dumps(s.cmds).encode()).hexdigest()[:20]
        d["checks"] = hashlib.sha256(json.dumps(s.checks).encode()).hexdigest()[:20]
        return d

    def build_key(self, s: Stage, inputs: dict) -> str:
        """The key of what the stage's commands read: the stage's key without its checks and what they alone read."""
        return self.key_of({k: inputs[k] for k in (*s.reads, "commands")})

    def check_key(self, s: Stage, argv: tuple, inputs: dict, bkey: str) -> str:
        """One check's key: the build it judges, what the stage's checks alone read, and its own code."""
        return self.key_of({"argv": list(argv), "built": bkey, **{k: inputs[k] for k in s.check_reads},
                            **{code_spec(m): inputs.get(code_spec(m)) or self.digest(code_spec(m)) for m in check_code_specs(argv)}})

    @staticmethod
    def key_of(inputs: dict) -> str:
        return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()[:20]

    # -- stamps

    def stamp(self, s: Stage) -> dict:
        p = self.state / f"{s.name}.json"
        try:
            return json.loads(p.read_text()) if p.exists() else {}
        except ValueError:
            return {}

    def write_stamp(self, s: Stage, doc: dict) -> None:
        # the commit the run was made from: a lane behind a world run is told to rebase on it (places refresh, world_behind)
        if "head" not in doc and "running" not in doc:
            try:
                doc = {**doc, "head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, capture_output=True,
                                                     text=True, timeout=30).stdout.strip() or None}
            except (OSError, subprocess.SubprocessError):
                pass
        self.state.mkdir(parents=True, exist_ok=True)
        tmp = self.state / f"{s.name}.json.tmp"
        tmp.write_text(json.dumps(doc, indent=1))
        os.replace(tmp, self.state / f"{s.name}.json")

    def carried(self, s: Stage, st: dict, inputs: dict) -> bool:
        """Whether the stage's record, made when it named some reads more widely (NARROWED) or named a file that is
        no stage's code (codekey.NOT_CODE), still proves its output: it is whole (its key is its inputs'), every other
        read is as recorded, and each wider read it holds is unchanged today, so the narrower one named now is
        unchanged too."""
        was, held = st.get("inputs") or {}, st.get("key") or st.get("proved")
        if not held or held != self.key_of(was):
            return False
        new = [k for k in inputs if k not in was]
        gone = [k for k in was if k not in inputs]
        if any(was[k] != inputs[k] for k in inputs if k in was):
            return False
        if not new:           # reads dropped as no code of any stage's (codekey.NOT_CODE): the rest as recorded
            from tools.newworld import codekey
            return bool(gone) and all(k in {"src:" + f for f in codekey.NOT_CODE} for k in gone)
        return (all(NARROWED.get(k) in gone for k in new) and sorted(gone) == sorted(NARROWED[k] for k in new)
                and all(self.digest(k) == was[k] for k in gone))

    def carry(self, s: Stage) -> bool:
        """Write the stage's record under the narrower reads when `carried` proves it; True when it did."""
        inputs, st = self.inputs(s), self.stamp(s)
        if st.get("running") or not self.carried(s, st, inputs):
            return False
        word = "key" if st.get("key") else "proved"
        self.write_stamp(s, {**st, word: self.key_of(inputs), "built": self.build_key(s, inputs), "inputs": inputs,
                             "carried_from": st[word]})
        return True

    def path_of(self, spec: str) -> Path | None:
        kind, _, rest = spec.partition(":")
        if kind == "db":
            return None if rest == "*" else self.db / f"{table_of(rest)}.jsonl"
        if kind in ("ext", "laid", "laidmodels"):
            return None
        return (self.repo if kind == "src" else self.out) / rest.split("#")[0]

    def owned(self, s: Stage) -> dict:
        """The record's digests of the outputs a stage owns ({"outputs": ...}), or {}."""
        return {"outputs": {w: self.digest(w) for w in owned_specs(s)}} if s.owns else {}

    def disagreement(self, s: Stage) -> str | None:
        """Why the stage's outputs are not of the builds they stand on, or None."""
        for w in s.writes:
            p = self.path_of(w)
            if p is not None and any(c in p.name for c in "*?["):    # a set of files: none of them there is no fault
                continue                                                  # (the relief off paints no row)
            if p is not None and not p.exists():
                if p.name.startswith("check") and s.checks and blackout_on():
                    continue  # its check's own report: the blackout skipped the check that writes it
                return f"its output {w.split(':', 1)[1]} is missing"
        if s.owns:
            held = self.stamp(s).get("outputs") or {}
            for w in owned_specs(s):
                if held.get(w) != self.digest(w):
                    return (f"its output {w.split(':', 1)[1]} is not the one it built" if w in held else
                            f"its record holds no digest of {w.split(':', 1)[1]}")
        for a, b, how in s.agree:
            va, vb = self.digest(a), self.digest(b)
            if "absent" in (va, vb):
                return f"{(a if va == 'absent' else b).split(':', 1)[1]} is missing"
            if "unreadable" in (va, vb):
                return f"{(a if va == 'unreadable' else b).split(':', 1)[1]} cannot be read"
            xa, xb = (next(iter(json.loads(v).values())) for v in (va, vb))
            if (how == "eq" and xa != xb) or (how == "starts" and not str(xa).startswith(str(xb))):
                return f"{a.split(':', 1)[1]} is {xa}, {b.split(':', 1)[1]} is {xb}"
        return None

    def unproven(self, s: Stage) -> str | None:
        """Why the stage's own record does not prove its output was made from today's inputs, or None."""
        p = subprocess.run([self.py if a == PY else a for a in s.proof], cwd=self.repo, env=_env(), capture_output=True, text=True)
        return None if p.returncode == 0 else (p.stdout.strip().splitlines() or p.stderr.strip().splitlines() or ["its proof is red"])[-1][:160]

    def own_state(self, s: Stage, inputs: dict | None = None) -> tuple[str, str]:
        """(state, why) from the stage's own record, inputs and outputs, whatever the stages before it are:
        `current`; `stale` (it runs); `proved` (no record, and its tool's own record proves its output: its checks
        alone run, and it is marked)."""
        inputs = inputs or self.inputs(s)
        st = self.stamp(s)
        if st.get("running"):
            return "stale", "its last run stopped part-way through its commands"
        held = st.get("key") or st.get("proved")
        if held:
            if held != self.key_of(inputs) and self.carried(s, st, inputs) and not self.disagreement(s):
                return "current", st.get("at", "") + " (its record stands: the reads named more narrowly now are unchanged)"
            if held != self.key_of(inputs):
                was = st.get("inputs") or {}
                ch = [k for k in inputs if was.get(k) != inputs[k]]
                why = "changed: " + ", ".join(k.split(":", 1)[-1] for k in ch[:4]) + (f" and {len(ch) - 4} more" if len(ch) > 4 else "")
                if s.checks and st.get("built") == self.build_key(s, inputs) and not self.disagreement(s):
                    why += " (its checks alone read it: they alone run)"
                return "stale", why
            bad = self.disagreement(s)
            if bad:
                return "stale", bad
            return "current", st.get("at", "") + ("" if st.get("key") else " (proved by its own record)")
        if st.get("built"):
            return "stale", "its check was red or never finished at the last run"
        if not s.proof:
            return "stale", "never run by the rebuild, and its output carries no proof of its inputs"
        bad = self.disagreement(s) or self.unproven(s)
        if bad:
            return "stale", f"never run by the rebuild; {bad}"
        return "proved", "by its own record" + ("; its checks alone run" if s.checks else "")


# ---- the order ----------------------------------------------------------------------------------------------------

def _feeds(write: str, read: str) -> bool:
    wk, _, wp = write.partition(":")
    rk, _, rp = read.partition(":")
    if wk != rk or wk == "ext":
        return False
    if wk == "db":
        return wp == "*" or wp == table_of(rp)
    rp = rp.split("#")[0]
    return rp == wp or rp.startswith(wp + "/") or wp.startswith(rp + "/") or fnmatch.fnmatch(wp, rp)


def deps(stages: tuple, waits: bool = True) -> dict[str, list[str]]:
    """For each stage, the stages that write something it reads and, with `waits`, the stages it waits for without
    reading them. A table named by a narrower writer (`db:x`) is that writer's; `db:*` writes every other table."""
    narrow = {w for s in stages for w in s.writes if w.startswith("db:") and w != "db:*"}
    out: dict[str, list[str]] = {}
    names = {s.name for s in stages}
    for s in stages:
        if set(s.after) - names:
            raise ValueError(f"{s.name} waits for {sorted(set(s.after) - names)}: no such stage")
        need = list(s.after) if waits else []
        for o in stages:
            if o.name == s.name:
                continue
            for w in o.writes:
                for r in s.reads:
                    if w == "db:*" and f"db:{table_of(r.partition(':')[2])}" in narrow:
                        continue
                    if _feeds(w, r) and o.name not in need:
                        need.append(o.name)
        out[s.name] = need
    return out


def order(stages: tuple) -> list[str]:
    """The stages in dependency order, ties in the order STAGES lists them; a cycle is an error."""
    d = deps(stages)
    done: list[str] = []
    left = [s.name for s in stages]
    while left:
        ready = [n for n in left if all(x in done for x in d[n])]
        if not ready:
            raise ValueError(f"the stages' reads and writes make a cycle among: {', '.join(left)}")
        done.append(ready[0])
        left.remove(ready[0])
    return done


def plan(tree: Tree, force: tuple = ()) -> list[dict]:
    """Every stage in order with its state: `current`; `stale` with its own reason (it runs); `proved` by its own
    tool's record (its checks alone run, and the run marks it); or `follows` a stale stage it reads from (it runs
    only if that stage changes what it reads)."""
    d, reads = deps(tree.stages), deps(tree.stages, waits=False)
    rows, moved = [], set()
    writer = tree.state.exists() and not_the_writer(tree) is None
    for name in order(tree.stages):
        s = tree.by_name[name]
        if writer and any(r in NARROWED for r in s.reads + s.check_reads):
            tree.carry(s)       # the one writer keeps its records under the reads' names of today
        if s.base and not tree.regenerate_base:
            bad = tree.base_fault(s)
            rows.append({"stage": name, "what": s.what, "after": d[name], "state": "broken" if bad else "base",
                         "why": bad or "the province's ground: fixed base, never regenerated", "minutes": s.minutes, "gb": s.gb})
            continue
        state, why = tree.own_state(s)
        if name in force:
            state, why = "stale", "forced"
        up = [x for x in reads[name] if x in moved]
        if state != "stale" and up:
            state, why = "follows", f"{', '.join(up)}: runs only if what it reads changes"
        if state in ("stale", "follows"):
            moved.add(name)
        row = {"stage": name, "what": s.what, "after": d[name], "state": state, "why": why, "minutes": s.minutes, "gb": s.gb}
        if state == "stale":
            row["redo"] = tree.redo_of(s)
        rows.append(row)
    tree.save_cache()
    return rows


def owed_patches(tree: Tree) -> list[str]:
    """The ground the database names that the fixed base does not hold, each owed as a local patch: a road the base's
    landcover and paint were made without."""
    held = set((tree.pin().get("roads") or {}).get("ids") or [])
    p = tree.db / "road.jsonl"
    if not held or not p.exists():
        return []
    new = [json.loads(ln)["id"] for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return [f"road {r}: in the database, not in the base's paint or bed; its ground is a local patch "
            f"(a place's paths in its place build, else a row of {GROUND_PATCHES})" for r in new if r not in held]


def base_line(tree: Tree, rows: list[dict]) -> str | None:
    base = [r["stage"] for r in rows if r["state"] in ("base", "broken")]
    if not base:
        return None
    pin = tree.pin()
    return (f"the province's ground: fixed base, never regenerated ({', '.join(base)}; pinned {pin.get('pinned_at', '?')}, "
            f"terrain build {pin.get('terrain_build', '?')}). Every change of ground is a local patch; only the owner can "
            f"ask for the base to be made again ({OVERRIDE}).")


def print_plan(rows: list[dict], file=None, tree: Tree | None = None) -> None:
    file = file or sys.stdout
    line = base_line(tree, rows) if tree is not None else None
    if line:
        print(line, file=file)
    print("order (derived from what each stage reads and writes):", file=file)
    for i, r in enumerate(rows, 1):
        print(f"  {i:2d}. {r['stage']:<11} after {', '.join(r['after']) or '-'}", file=file)
    st = [r for r in rows if r["state"] == "stale"]
    fo = [r for r in rows if r["state"] == "follows"]
    if st:
        print(f"stale: {len(st)} of {len(rows)} (about {sum(r['minutes'] for r in st):.0f} min of stage time, largest peak "
              f"{max(r['gb'] for r in st)} GB); {len(fo)} follow (up to {sum(r['minutes'] for r in fo):.0f} min more)", file=file)
    else:
        print(f"stale: 0 of {len(rows)}: every stage is current" + (" or proved" if any(r["state"] == "proved" for r in rows) else ""), file=file)
    for r in rows:
        print(f"  {r['state']:<7} {r['stage']:<11} {r['why']}", file=file)
        if r.get("redo"):
            print(f"          {'':<11} redoes: {r['redo']}", file=file)
    broken = [r["stage"] for r in rows if r["state"] == "broken"]
    if broken:
        print(f"BASE BROKEN: {', '.join(broken)}: the outputs on disk are not the pinned base. They are never rebuilt: "
              f"restore them (from the bucket or a copy). A run refuses until they match.", file=file)
    for o in (owed_patches(tree) if tree is not None else []):
        print(f"  owed patch: {o}", file=file)


# what the form id check reads, and the stage that writes it: a stale stage's output is not judged, it is made again
ID_PARTS = {"grid": "land", "refs/flora": "edits", "refs/mist": "mist", "refs/shore": "mist", "navmesh": "navmesh", "map": "map", "atmosphere": "atmosphere"}

# ---- preflight ----------------------------------------------------------------------------------------------------

BUSY = re.compile(r"python\S*\s+(-\S+\s+)*-m\s+tools\.(newworld\.(?!rebuild\s+(plan|preflight)|verify|map_page)|navmesh\s+build|places\s+(build|finalise|draft|seat|extract))"
                  r"|tools[./]places[./]finalise|(^|[\s/])(world|rebuild)\.sh(\s|$)")


def _git(repo: Path, *a: str, timeout: int = 40) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, timeout=timeout)


def mem_available_gb() -> float:
    for ln in Path("/proc/meminfo").read_text().splitlines():
        if ln.startswith("MemAvailable:"):
            return int(ln.split()[1]) / 1e6
    return 0.0


WORLD_HELD = [False]     # this run is admitted with the world alone (admitted)


def in_main_tree(proc: Path) -> bool:
    """Whether a process works in this main tree: a lane's tool in its own worktree writes that tree's out/, never the
    main tree's (a database build in a lane is no writer of the world)."""
    try:
        cwd = Path(os.readlink(proc / "cwd")).resolve()
    except OSError:
        return True
    return cwd == REPO.resolve() or REPO.resolve() in cwd.parents


def ancestors(pid: int | None = None) -> set[int]:
    """This process and every process above it: the shell that called it (`rebuild.sh preflight | tail`, whose
    command line names rebuild.sh) is never another rebuild, whatever group it runs in."""
    out, p = set(), pid or os.getpid()
    while p > 1 and p not in out:
        out.add(p)
        try:
            p = int((Path("/proc") / str(p) / "stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return out


def others_running() -> list[str]:
    """Other writers of out/: a place build, a studio finalise, a stage tool or another rebuild, outside this
    process's own group. While this run holds the world lock alone there are none to wait for: every heavy job (a
    place build, check or finalise, the database's build) reads the world under that lock (tools/places/heavy_lock.py)
    and another rebuild writes it under it, so one still running is waiting on the lock, and waiting for it would wait
    for ever."""
    if WORLD_HELD[0]:
        return []
    mine, hits, mine_up = os.getpgid(0), [], ancestors()
    # a place build, check or finalise reads the world only under the world lock (tools/places/heavy_lock.py): the run
    # waits for it there, never by process, so a stream of place checks never keeps it from its turn
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            cmd = (d / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
            if cmd and BUSY.search(cmd) and os.getpgid(int(d.name)) != mine and int(d.name) not in mine_up \
                    and "job_guard.sh" not in cmd \
                    and not re.search(r"tools[./]places", cmd) and in_main_tree(d):
                hits.append(f"pid {d.name}: {cmd[:110]}")
        except (OSError, ValueError):
            continue
    return hits


def not_the_writer(tree: Tree) -> str | None:
    """Why this tree may not write out/, or None. The main tree is the one writer: a worktree's out/ is hard links
    to the main tree's files, and a stage that writes there writes the main tree's build."""
    gd, cd = (_git(tree.repo, "rev-parse", "--path-format=absolute", a).stdout.strip() for a in ("--git-dir", "--git-common-dir"))
    if gd == cd:
        return None
    if trial(tree):
        return None         # a worktree whose out/newworld is a copy of its own: a trial writes only there
    return f"a worktree of {Path(cd).parent}"


def trial(tree: Tree) -> bool:
    """A trial run: a worktree whose out/newworld is its own copy, asked for by ARGONIA_OUT_COPY."""
    return bool(os.environ.get("ARGONIA_OUT_COPY")) and not_main(tree) and own_copy(tree.out / "newworld")


def not_main(tree: Tree) -> bool:
    gd, cd = (_git(tree.repo, "rev-parse", "--path-format=absolute", a).stdout.strip() for a in ("--git-dir", "--git-common-dir"))
    return gd != cd


def own_copy(d: Path) -> bool:
    """out/newworld is a folder of this worktree's own: no link out of it and no file shared with another tree."""
    if d.is_symlink() or not d.is_dir():
        return False
    for f in d.rglob("*"):
        if f.is_symlink() and not f.resolve().is_relative_to(d.resolve()):
            return False
        if f.is_file() and not f.is_symlink() and f.stat().st_nlink > 1:
            return False
    return True


def missing_outputs(tree: Tree, rows: list[dict]) -> list[str]:
    """The build outputs a stage that runs (or its checks) reads that are not there and that no stage of this run
    makes: found in seconds, before any stage runs, and never as a red check at the end."""
    runs = {r["stage"] for r in rows if r["state"] not in ("current", "base", "broken")}
    made = {w.split("#")[0] for n in runs for w in tree.by_name[n].writes if w.startswith("out:")}
    out = []
    for n in sorted(runs):
        for r in tree.by_name[n].reads + tree.by_name[n].check_reads:
            spec = r.split("#")[0]
            if not spec.startswith("out:") or any(c in spec for c in "*?["):
                continue
            if any(_feeds(w, spec) for w in made):
                continue
            if tree.digest(spec) == "absent":
                writer = next((o.name for o in tree.stages if any(_feeds(w, spec) for w in o.writes)), None)
                if writer is None and spec.startswith("out:newworld-small/"):
                    continue    # the small world's cut holds no stage that makes it: its stages read it as absent
                out.append(f"{spec[4:]} (read by {n}; " + (f"written by {writer}, which does not run" if writer else "no stage writes it") + ")")
    return out


def preflight(tree: Tree, rows: list[dict]) -> list[tuple[str, bool, str]]:
    """Everything checkable before the first long stage: (what, ok, detail) rows."""
    out: list[tuple[str, bool, str]] = []
    stale = [tree.by_name[r["stage"]] for r in rows if r["state"] not in ("current", "base")]
    broken = [r["stage"] for r in rows if r["state"] == "broken"]
    out.append(("the province's ground is the pinned base (" + BASE_PIN + ")", not broken,
                "not the pin: " + ", ".join(broken) if broken else ""))
    # the tree: the one writer is the main tree, level with origin/main
    why = not_the_writer(tree)
    out.append(("this is the main tree, the one writer of out/ (a worktree only plans)", why is None, why or ""))
    f = _git(tree.repo, "fetch", "--quiet", "origin", "main")
    if f.returncode:
        out.append(("the tree is level with origin/main", False, "git fetch origin main failed: " + f.stderr.strip()[:120]))
    else:
        stale_reads = [] if trial(tree) else differ(tree, [s.name for s in stale])
        out.append(("every file the run reads is origin/main's", not stale_reads,
                    "" if not stale_reads else f"{len(stale_reads)} differ: {', '.join(stale_reads[:3])} (tooling/level_main.sh)"))
    busy = others_running()
    out.append(("no other rebuild, place build, studio finalise or stage tool is running", not busy, "; ".join(busy[:3])))
    # inputs
    miss = [p for p in EXTERNAL if not (tree.out / p).exists()]
    out.append(("the map extraction's outputs are present", not miss, "missing out/" + ", out/".join(miss) if miss else ""))
    miss = sorted({r.split(":", 1)[1] for s in stale for r in s.reads + s.check_reads if r.startswith(("src:", "ext:", "laid:", "laidmodels:"))
                   and not any(c in r for c in "*?[") and tree.digest(r) == "absent"
                   and r not in {w for o in tree.stages for w in o.writes}})
    out.append(("every source, tool and game file a stale stage reads is present", not miss, "missing " + ", ".join(miss[:6]) if miss else ""))
    miss = missing_outputs(tree, rows)
    out.append(("every build output a stale stage or its checks read is present, or made by a stage of this run", not miss,
                "missing " + "; ".join(miss[:6]) if miss else ""))
    # the records a build is judged against, and held ground for every built place
    acc = ["newworld/sources/water_accepted.json", "newworld/sources/terrain_needs_accepted.json",
           "newworld/sources/terrain_held.json", "newworld/sources/water_owner_bodies.png"]
    miss = [a for a in acc if not (tree.repo / a).exists()]
    out.append(("the accepted records are present (water kinds, terrain needs, held ground, the owner's water)", not miss, ", ".join(miss)))
    held = tree.repo / "newworld/sources/terrain_held.json"
    built = variant.game_places(tree.repo / "newworld/places")
    rows_held = set(json.loads(held.read_text()).get("places", {})) if held.exists() else set()
    out.append(("every built place has its held-ground row", set(built) <= rows_held, "no row for " + ", ".join(sorted(set(built) - rows_held)) if set(built) - rows_held else ", ".join(built)))
    # the small world first: a stale stage's code is the code its last green run on the block proved
    if tree.stages is STAGES:
        from tools.newworld import small
        owed = small.unproven(tree, stale)
        out.append(("every stale stage's code is the code of its last green run on the small world", not owed,
                    "; ".join(owed) + ": run tools/newworld/rebuild.sh small, mend what it finds, then this" if owed else ""))
    # form ids: none used twice, none in another allocator's range, on every output whose stage is current
    if "edits" in tree.by_name:
        from tools.newworld import idspace
        plugin = tree.path_of(tree.by_name["edits"].writes[0]).parents[2]
        state = {r["stage"]: r["state"] for r in rows}
        skip = frozenset(part for part, stage in ID_PARTS.items() if state.get(stage, "current") != "current")
        bad, n = idspace.faults(plugin, skip=skip, registry=tree.repo / "newworld/sources/world_formids.json")
        out.append(("form ids: none used twice, none outside its allocator's range (tools/newworld/idspace.py)", not bad,
                    "; ".join(bad[:3]) if bad else f"{n['ids']} ids read" + (f"; not read, their stage runs first: {', '.join(sorted(skip))}" if skip else "")))
    # the machine
    free = shutil.disk_usage(tree.out if tree.out.exists() else tree.repo).free / 1e9
    out.append((f"disk: {DISK_GB:.0f} GB free under out/", free >= DISK_GB, f"{free:.1f} GB free"))
    need = max((s.gb for s in stale), default=0.0) + RESERVE_GB
    have = mem_available_gb()
    # memory is never a refusal: the run waits on the machine's heavy lock until its largest stale stage's peak fits
    out.append((f"memory: the run is admitted by the heavy lock for {need - RESERVE_GB:.1f} GB (its largest stale stage's "
                f"peak) and waits for room", True, f"{have:.1f} GB available now"))
    # every stale stage's tool starts: an import error is found now, not at its turn
    mods = sorted({m for s in stale for c in s.cmds + s.checks for m in tool_modules(c)})
    if mods:
        p = subprocess.run([tree.py, "-c", "import importlib,sys\nfor m in sys.argv[1:]:\n    importlib.import_module(m)", *mods],
                           cwd=tree.repo, capture_output=True, text=True)
        out.append(("every stale stage's tool imports", p.returncode == 0, (p.stderr.strip().splitlines() or [""])[-1][:160]))
    if any(c[0] == "dotnet" or "world.sh" in c[0] for s in stale for c in s.cmds + s.checks):
        ok = shutil.which("dotnet") is not None or (Path.home() / ".dotnet/dotnet").exists()
        out.append(("dotnet is installed", ok, ""))
    return out


def _src_re(pat: str) -> re.Pattern:
    """A `src:` pattern as a regular expression over repo paths: `**/` any folders, `*` and `?` within one name;
    a pattern with no wildcard names a file, or a folder and everything under it."""
    rx = "".join("(?:.*/)?" if t == "**/" else "[^/]*" if t == "*" else "[^/]" if t == "?" else re.escape(t)
                 for t in re.split(r"(\*\*/|\*|\?)", pat) if t)
    return re.compile(rx + ("" if any(c in pat for c in "*?") else "(?:/.*)?") + r"\Z")


def world_sources(stages: tuple = STAGES) -> list[re.Pattern]:
    """Every tracked file the world file is built from: the `src:` reads of each stage but the upload."""
    pats = sorted({r[4:].split("#")[0] for s in stages if s.name != "upload" for r in s.reads + s.check_reads
                   if r.startswith("src:")})
    return [_src_re(p) for p in pats]


def field_sources(stages: tuple = STAGES) -> tuple[list, list]:
    """Of the tracked files the world file is built from: (pattern, names) of each read by its fields, and the
    patterns of those read whole."""
    specs = sorted({r[4:] for s in stages if s.name != "upload" for r in s.reads + s.check_reads if r.startswith("src:")})
    return ([(_src_re(r.split("#")[0]), r.split("#")[1].split(",")) for r in specs if "#" in r],
            [_src_re(r) for r in specs if "#" not in r])


def same_fields(wt: Path, base: str, f: str, fields: tuple[list, list]) -> bool:
    """Whether a file a lane changed is read by the world by its fields alone and holds the same in them as at
    `base`: such a change (a place build's own stamp in a place file) moves nothing of the world."""
    by_field, whole = fields
    names = [n for p, ns in by_field if p.match(f) for n in ns]
    if not names or any(n.startswith("-") for n in names) or any(p.match(f) for p in whole):
        return False
    old = _git(wt, "show", f"{base}:{f}")
    try:
        return (not old.returncode and (wt / f).is_file()
                and _fields_of(old.stdout, f.endswith(".jsonl"), names) == _fields_of((wt / f).read_text(encoding="utf-8"), f.endswith(".jsonl"), names))
    except ValueError:
        return False


def lanes_changing(repo: Path, sources: list[re.Pattern], fields: tuple[list, list] = ([], [])) -> list[str]:
    """Each lane worktree whose own changes since it left origin/main (committed or not) touch a source of the
    world file: `<lane>: <file> (and n more)`."""
    out, wt = [], None
    for ln in _git(repo, "worktree", "list", "--porcelain").stdout.split("\n"):
        if ln.startswith("worktree "):
            wt = Path(ln[9:])
        if not ln.startswith("worktree ") or wt == repo or not wt.is_dir() or wt.parent.name.startswith("lane_"):
            continue
        base = _git(wt, "merge-base", "HEAD", "origin/main").stdout.strip()
        if not base:
            continue
        changed = [f for f in _git(wt, "diff", "--name-only", base).stdout.split("\n") if f and any(p.match(f) for p in sources)
                   and not same_fields(wt, base, f, fields)]
        if changed:
            out.append(f"{wt.name}: {changed[0]}" + (f" (and {len(changed) - 1} more)" if len(changed) > 1 else ""))
    return out


def unsettled(tree: Tree) -> list[str]:
    """Why the world file may still change under a long job that reads it on another machine (the LOD, a place
    build): one line a reason, none when it is settled. Settled: this is the main tree, level with origin/main; no
    rebuild runs; every stage but the upload is current; no lane's worktree holds a change to a source of the
    world file."""
    out = []
    why = not_the_writer(tree)
    if why:
        return [f"this is {why}: the world file is the main tree's"]
    if _git(tree.repo, "fetch", "--quiet", "origin", "main").returncode:
        out.append("origin/main could not be fetched: the tree cannot be shown level with it")
    else:
        behind = _git(tree.repo, "rev-list", "--count", "HEAD..origin/main").stdout.strip()
        if behind != "0":
            out.append(f"the main tree is {behind} commits behind origin/main: bring it level, then tools/newworld/rebuild.sh plan")
    pidf = tree.state / "run.pid"
    try:
        os.kill(int(pidf.read_text()), 0)
        out.append("a rebuild is running: wait for it (tooling/job_guard.sh wait nw-rebuild)")
    except (OSError, ValueError):
        pass
    stale = [r["stage"] for r in plan(tree) if r["state"] not in ("current", "base") and r["stage"] != "upload"]
    if stale:
        out.append(f"the rebuild is owed for {', '.join(stale)}: tools/newworld/rebuild.sh plan, then run")
    out += [f"lane {ln} changes what the world file is built from: land it and rebuild, or wait for it"
            for ln in lanes_changing(tree.repo, world_sources(tree.stages), field_sources(tree.stages))]
    return out


def settled_split(why: list[str]) -> tuple[list[str], list[str]]:
    """The reasons that hold a long job (the main tree behind, a rebuild running or owed), and the open lanes, which
    are named but hold nothing: a job reads main as it stands, and a lane's later change is weighed when it lands."""
    lanes = [w for w in why if w.startswith("lane ")]
    return [w for w in why if not w.startswith("lane ")], lanes


def tool_modules(argv: tuple) -> list[str]:
    """The Python modules a command runs: the `-m` module, and the tool a keyed command wraps."""
    from tools.newworld import keyed
    out = []
    for i, t in enumerate(argv[:-1]):
        if t == "-m":
            out.append(argv[i + 1])
            if argv[i + 1] == keyed.__name__ and len(argv) > i + 2:
                out += keyed.TOOLS[argv[i + 2]][::2]
    return out


def print_preflight(rows: list[tuple[str, bool, str]]) -> bool:
    for what, ok, detail in rows:
        print(f"  {'ok  ' if ok else 'FAIL'} {what}" + (f": {detail}" if detail else ""))
    return all(ok for _, ok, _ in rows)


# ---- the run ------------------------------------------------------------------------------------------------------

def _env() -> dict:
    dn = str(Path.home() / ".dotnet")
    return dict(os.environ, DOTNET_ROOT=dn, PATH=f"{dn}:{os.environ.get('PATH', '')}", DOTNET_CLI_TELEMETRY_OPTOUT="1",
                DOTNET_NOLOGO="1", PYTHONUNBUFFERED="1")


class Run:
    def __init__(self, tree: Tree, todo: list[str], budget_gb: float, echo=print, past_checks: bool = False):
        """`past_checks`: a red check marks its stage red and the run goes on (the small world: every fault in one
        pass); a red command stops the run either way."""
        self.tree, self.todo, self.budget, self.echo, self.past_checks = tree, list(todo), budget_gb, echo, past_checks
        self.deps = deps(tree.stages)
        self.done: dict[str, dict] = {}          # stage -> result
        self.running: dict[str, Stage] = {}
        self.q: queue.Queue = queue.Queue()
        self.red: str | None = None
        self.lock = threading.Lock()
        self.peaks: dict[str, float] = {}   # each stage's largest command's peak resident set, GB

    def _say(self, name: str, line: str) -> None:
        with self.lock:
            self.echo(f"[{name}] {line}")

    def _one(self, s: Stage, argv: tuple, log, stage_key: str | None = None, check_key: str | None = None,
             changed: list | None = None) -> tuple[int, list[str]]:
        argv = [self.tree.py if a == PY else a for a in argv]
        self._say(s.name, "$ " + " ".join(argv))
        env = _env()
        env.pop("NW_STAGE_KEY", None)
        env.pop("NW_CHECK_KEY", None)
        env.pop("NW_STAGE_CHANGED", None)
        if changed is not None:     # the reads that moved since the stage's last green run: a tool may redo only their part
            env["NW_STAGE_CHANGED"] = json.dumps(changed)
        if stage_key:
            env["NW_STAGE_KEY"] = stage_key
        if check_key:       # a check that keys its own parts (verify's groups) is told the build it judges
            env["NW_CHECK_KEY"] = check_key
        p = subprocess.Popen(argv, cwd=self.tree.repo, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             errors="replace")
        tail: list[str] = []
        for ln in p.stdout:
            ln = ln.rstrip("\n")
            log.write(ln + "\n")
            log.flush()
            if ln.strip():
                tail.append(ln)
                del tail[:-400]
            self._say(s.name, ln)
        # the command's own peak: wait4 gives this child's largest resident set (its waited descendants' among it),
        # apart from the stages running beside it in other threads
        _, status, ru = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(status)
        self.peaks[s.name] = max(self.peaks.get(s.name, 0.0), round(ru.ru_maxrss / 1024 / 1024, 2))
        return p.returncode, tail

    def _stage(self, s: Stage) -> None:
        t0 = time.time()
        tree = self.tree
        res = {"stage": s.name, "result": "green", "line": ""}
        try:
            inputs = tree.inputs(s)
            key, bkey = tree.key_of(inputs), tree.build_key(s, inputs)
            st = tree.stamp(s)
            forced = s.name in self.forced
            state, _ = ("stale", "") if forced else tree.own_state(s, inputs)
            if state == "current":
                res.update(result="skipped", line="its inputs are unchanged")
                return
            at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            # the commands stand when the record says they finished on this build key: the checks alone run
            built = state == "proved" or (not forced and not st.get("running") and st.get("built") == bkey
                                          and tree.disagreement(s) is None)
            # a stage tool that keeps a key of its own is told this build key, so it skips only what it built for
            # it; a stage with no record is left to its tool's own key, and a stopped run is resumed as it began
            if forced:
                stage_key = f"{bkey}-forced-{at}"
            elif not st:
                stage_key = None
            else:
                stage_key = st.get("stage_key") if st.get("running") == bkey else bkey
            (tree.state / "logs").mkdir(parents=True, exist_ok=True)
            # each check's key of its last green run on this build: a check whose key stands is not run again
            passed = dict(st.get("checks") or {}) if built and st.get("built") == bkey else {}
            with open(tree.state / "logs" / f"{s.name}.log", "w") as log:
                if not built:
                    was = st.get("inputs") if st.get("key") and not forced else None
                    changed = sorted(k for k in inputs if was.get(k) != inputs[k]) if was else None
                    if s.cmds:
                        tree.write_stamp(s, {"running": bkey, "stage_key": stage_key, "at": at})
                    for argv in s.cmds:
                        rc, tail = self._one(s, argv, log, stage_key, changed=changed)
                        if rc:
                            hit = [ln for ln in tail if re.search(r"\bFAIL\b|Error|error:|Traceback", ln)][-8:] or tail[-5:]
                            res.update(result="red", failed="stage", line="\n".join(hit), rc=rc)
                            return
                    if s.cmds and s.adds:        # what the commands added to is read as they left it
                        record_adds(tree, s, self._say)
                        inputs.update({spec: tree.digest(spec) for spec in s.adds})
                        key, bkey = tree.key_of(inputs), tree.build_key(s, inputs)
                    if state != "proved":      # the commands stand: a check is repeated alone
                        tree.write_stamp(s, {"built": bkey, "at": at, **tree.owned(s)})
                # every check runs, red or not, so one pass names every failing row
                reds = []
                for argv in s.checks if not blackout_on() else ():
                    ck = tree.check_key(s, argv, inputs, bkey)
                    name = json.dumps(list(argv))
                    if passed.get(name) == ck:
                        self._say(s.name, "check stands (its code and the build it judges are unchanged): " + " ".join(argv[2:5]))
                        continue
                    passed.pop(name, None)
                    rc, tail = self._one(s, argv, log, check_key=bkey)
                    if rc:
                        reds.append([ln for ln in tail if re.search(r"\bFAIL\b|Error|error:|Traceback", ln)] or tail[-5:])
                    else:
                        passed[name] = ck
                    if state != "proved":
                        tree.write_stamp(s, {"built": bkey, "at": at, **tree.owned(s), "checks": passed})
                if blackout_on() and s.checks:
                    for argv in s.checks:
                        blackout_log(f"check of stage {s.name}", list(argv), s.name)
                    self._say(s.name, f"BLACKOUT: skipped {len(s.checks)} checks, kept: assets guard, build")
                if reds:
                    res.update(result="red", failed="check", line="\n".join(ln for r in reds for ln in r), rc=1)
                    return
            # the stage's own tracked or database outputs may be among another stage's reads, never its own
            bad = tree.disagreement(s)
            if bad:
                res.update(result="red", failed="stage", line=f"after a green run {bad}")
                return
            if state == "proved":
                tree.write_stamp(s, {"proved": key, "built": bkey, "inputs": inputs, "at": at, "checks": passed})
                res.update(result="proved", line="its own record proves it" + ("; its checks are green" if s.checks else ""))
                return
            tree.write_stamp(s, {"key": key, "built": bkey, "inputs": inputs, "seconds": round(time.time() - t0, 1), "at": at,
                                 "peak_gb": self.peaks.get(s.name), **tree.owned(s), "checks": passed})
        except Exception as e:  # a stage that cannot start is a red stage, never a hung run
            res.update(result="red", failed="stage", line=f"{type(e).__name__}: {e}")
        finally:
            res["seconds"] = round(time.time() - t0, 1)
            res["peak_gb"] = self.peaks.get(s.name)
            self.q.put(res)

    def _stops(self, res: dict) -> bool:
        return res.get("result") == "red" and not (self.past_checks and res.get("failed") == "check")

    def go(self, forced: tuple = ()) -> dict[str, dict]:
        self.forced = set(forced)
        left = [n for n in order(self.tree.stages) if n in self.todo]
        while left or self.running:
            if not self.red:
                for name in list(left):
                    s = self.tree.by_name[name]
                    if any(d in left or d in self.running for d in self.deps[name]):
                        continue
                    if any(self._stops(self.done.get(d, {})) for d in self.deps[name]):
                        continue
                    if self.running and (s.alone or any(r.alone for r in self.running.values())):
                        continue
                    if s.lock and any(r.lock == s.lock for r in self.running.values()):
                        continue
                    if self.running and sum(r.gb for r in self.running.values()) + s.gb > self.budget:
                        continue
                    left.remove(name)
                    self.running[name] = s
                    self._say(name, f"start: {s.what}" + (f" (beside {', '.join(n for n in self.running if n != name)})" if len(self.running) > 1 else ""))
                    threading.Thread(target=self._stage, args=(s,), daemon=True).start()
            if not self.running:
                break
            res = self.q.get()
            name = res["stage"]
            del self.running[name]
            self.done[name] = res
            self._say(name, f"{res['result']} in {res['seconds']:.0f} s" + (f": {res['line']}" if res["result"] in ("skipped", "proved") else ""))
            if res["result"] == "red" and not self._stops(res):
                self._say(name, "RED at its check; the run goes on")
                for ln in res["line"].splitlines():
                    self._say(name, "  " + ln)
            elif res["result"] == "red" and not self.red:
                self.red = name
                self._say(name, f"RED at its {res['failed']}; nothing new starts" + (f"; waiting for {', '.join(self.running)}" if self.running else ""))
                for ln in res["line"].splitlines():
                    self._say(name, "  " + ln)
        for name in left:
            self.done[name] = {"stage": name, "result": "not run", "line": f"stopped at {self.red}", "seconds": 0}
        return self.done


def downstream(tree: Tree, ran: list[str]) -> list[str]:
    places = variant.game_places(tree.repo / "newworld/places")
    out = []
    for what, feeders, where in DOWNSTREAM:
        hit = [f for f in feeders if f in ran]
        # a built place is stale only when the world records it stands on moved (tools/places/worldparts.py)
        moved = [p for p in places if place_stale(tree, p)] if hit and "{places}" in what else []
        if hit and ("{places}" not in what or moved):
            out.append(f"{what.format(places=', '.join(moved))}: stale after {', '.join(hit)} ({where})")
    return out


def place_stale(tree: Tree, place_id: str) -> list[str]:
    """Why a built place is not current against this tree's world file (the world records under its ground bundle
    and its build, read from the file by record); nothing when it is. A place that cannot be read counts as stale."""
    try:
        from tools.places import worldparts
        return worldparts.stale(place_id, tree.out / "newworld/plugin/ArgoniaNewWorld.esm", tree.out / "places/bundles",
                                tree.out / "places/shards")
    except (ImportError, OSError, ValueError, KeyError) as e:
        return [f"not read ({type(e).__name__}: {e})"]


def summary(tree: Tree, rows: list[dict], done: dict[str, dict]) -> dict:
    ran = [n for n, r in done.items() if r["result"] == "green"]
    red = [n for n, r in done.items() if r["result"] == "red"]
    skipped = [r["stage"] for r in rows if r["state"] in ("current", "base")] + [n for n, r in done.items() if r["result"] == "skipped"]
    proved = [n for n, r in done.items() if r["result"] == "proved"]
    checks_ok = sum(len(tree.by_name[n].checks) for n in ran + proved)
    tracked = _git(tree.repo, "status", "--short", "--", *tracked_writes(tree.stages)).stdout.splitlines()
    doc = {"ran": ran, "skipped": skipped, "proved": proved, "red": red,
           "not_run": [n for n, r in done.items() if r["result"] == "not run"],
           "checks_passed": checks_ok, "checks_failed": [f"{n}: {done[n]['failed']}" for n in red],
           "downstream": downstream(tree, ran), "tracked_changes": [t.strip() for t in tracked],
           "seconds": {n: r["seconds"] for n, r in done.items() if r["seconds"]},
           "peak_gb": {n: r["peak_gb"] for n, r in done.items() if r.get("peak_gb")}}
    tree.state.mkdir(parents=True, exist_ok=True)
    (tree.state / "summary.json").write_text(json.dumps(doc, indent=1))
    return doc


def print_summary(doc: dict) -> None:
    print("summary")
    print(f"  stages run: {len(doc['ran'])}" + (f" ({', '.join(doc['ran'])})" if doc["ran"] else ""))
    print(f"  stages skipped as current: {len(doc['skipped'])}" + (f" ({', '.join(doc['skipped'])})" if doc["skipped"] else ""))
    if doc.get("proved"):
        print(f"  stages proved by their own record, their checks run: {len(doc['proved'])} ({', '.join(doc['proved'])})")
    print(f"  checks passed: {doc['checks_passed']} commands; failed: {', '.join(doc['checks_failed']) or 'none'}")
    if doc["not_run"]:
        print(f"  not run: {', '.join(doc['not_run'])}")
    for d in doc["downstream"]:
        print(f"  now stale beyond this build: {d}")
    if not doc["downstream"]:
        print("  nothing beyond this build went stale")
    if doc["tracked_changes"]:
        print("  tracked files the run rewrote, to commit by path: " + ", ".join(doc["tracked_changes"]))


def take_lock(pidf: Path) -> str | None:
    """Take the one-writer lock, or say who holds it. The file appears whole or not at all (a hard link to a file
    that already holds this pid), so two rebuilds started together cannot both take it; a lock is removed only when
    the process it names is dead."""
    pidf.parent.mkdir(parents=True, exist_ok=True)
    mine = pidf.with_name(f"{pidf.name}.{os.getpid()}")
    mine.write_text(str(os.getpid()))
    try:
        for _ in range(2):
            try:
                os.link(mine, pidf)
                return None
            except FileExistsError:
                try:
                    pid = int(pidf.read_text())
                    os.kill(pid, 0)
                except (ValueError, ProcessLookupError, FileNotFoundError):
                    pidf.unlink(missing_ok=True)        # the rebuild it names is dead
                    continue
                except PermissionError:
                    pass
                return f"another rebuild (pid {pidf.read_text().strip()}) is running"
        return "another rebuild took the lock"
    finally:
        mine.unlink(missing_ok=True)


# stages whose output the play machine's update makes again from the places as they stand (lod.sh map-only: the map
# markers and teleports) and checks the world file against: the file must hold their current output, so a patch run
# that writes the file runs them when stale; every other stale feeder is left as it is, as for any patch run
REMADE_ELSEWHERE = ("map",)


def patch_todo(tree: Tree, todo: list[str], patch: str) -> list[str]:
    """A patch stage's run: the patch, the stages it waits for (the tools) and the stages that read what it writes,
    those of them not current; never a stage it reads from, so what is stale before it stays as it is. A stale stage
    of REMADE_ELSEWHERE that feeds a stage the run makes again (the map feeding the world file) runs too: else the file
    would hold output the update makes afresh and checks it against (2026-12-10: a patch run
    wrote map markers made before a landing rule changed, and the update's own map check failed on them)."""
    reads = deps(tree.stages, waits=False)
    up = {patch}
    for n in reversed(order(tree.stages)):
        if n in up:
            up |= set(reads[n])
    down = {patch}
    for n in order(tree.stages):
        if any(d in down for d in reads[n]):
            down.add(n)
    # a stage the update makes again runs when stale and read by the run, even as the patch's own input (the
    # ecology patch reads the map too): the file must hold what the update will check it against
    feeds = {d for n in down for d in reads[n]}
    feeds = {f for f in feeds if f in todo and f in REMADE_ELSEWHERE}
    return [n for n in todo if n in down or n in feeds or n in tree.by_name[patch].after]


def blackout_on() -> bool:
    """The blackout trial (tooling/blackout.py) is on: preflight beyond disk, memory and the one-run lock, the
    small-world requirement and each stage's checks are skipped and logged; the world file is copied before a run."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tooling"))
    try:
        import blackout
    except ImportError:
        return False
    return blackout.active()


def blackout_log(step: str, cmd, stage: str = "") -> None:
    import blackout
    blackout.log("rebuild", step, cmd, ref=stage)


BLACKOUT_KEEP = ("disk:", "memory:", "no other rebuild")


def blackout_preflight(rows: list[tuple[str, bool, str]]) -> list[tuple[str, bool, str]]:
    if not blackout_on():
        return rows
    kept = [r for r in rows if r[0].startswith(BLACKOUT_KEEP)]
    skipped = [r for r in rows if not r[0].startswith(BLACKOUT_KEEP)]
    for what, _, _ in skipped:
        blackout_log(f"preflight: {what}", ["tools/newworld/rebuild.sh", "preflight"])
    print(f"BLACKOUT: skipped {len(skipped)} checks, kept: assets guard, build (preflight: disk, memory, one run)")
    return kept


def copy_dir() -> Path:
    return Path(os.environ.get("ARGONIA_WORLD_COPY", Path.home() / ".argonia/backup/blackout-world"))


def main_world(tree: Tree) -> bool:
    sys.path.insert(0, str(REPO / "tooling"))
    import whose_tree
    return whose_tree.is_main_tree(tree.repo) and not trial(tree)


def copy_world(tree: Tree) -> str | None:
    """One copy of the world's plugin folder and the stages' stamps, the previous copy replaced; None when made, and
    nothing done for any tree but the main tree's (whose_tree: a test's or a lane's tree never replaces the copy)."""
    if not main_world(tree):
        return None
    plugin, stamps = tree.out / "newworld/plugin", tree.state
    need = sum(f.stat().st_size for d in (plugin, stamps) if d.exists() for f in d.rglob("*") if f.is_file())
    dst = copy_dir()
    dst.parent.mkdir(parents=True, exist_ok=True)
    old = sum(f.stat().st_size for f in dst.rglob("*") if f.is_file()) if dst.exists() else 0
    free = shutil.disk_usage(dst.parent).free + old
    if free < need * 1.1:
        return f"{need / 1e9:.1f} GB needed, {free / 1e9:.1f} GB free at {dst.parent}"
    part = dst.with_name(dst.name + ".part")
    shutil.rmtree(part, ignore_errors=True)
    try:
        if plugin.exists():
            shutil.copytree(plugin, part / "plugin", symlinks=True)
        if stamps.exists():
            shutil.copytree(stamps, part / "rebuild", symlinks=True)
        (part / "copy.json").write_text(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                                    "plugin": str(plugin), "stamps": str(stamps)}))
    except OSError as e:
        shutil.rmtree(part, ignore_errors=True)
        return str(e)
    shutil.rmtree(dst, ignore_errors=True)
    part.rename(dst)
    print(f"blackout: the world file and its stamps copied to {dst} ({need / 1e9:.1f} GB)")
    return None


def restore_copy(tree: Tree) -> int:
    """Put the copy taken before the last blackout run back over the world's plugin folder and the stamps."""
    src = copy_dir()
    if not main_world(tree):
        print(f"refused: {tree.repo} is not the main tree; the copy is the main tree's world", file=sys.stderr)
        return 1
    if not (src / "copy.json").exists():
        print(f"no copy at {src}", file=sys.stderr)
        return 1
    meta = json.loads((src / "copy.json").read_text())
    for sub, to in (("plugin", Path(meta["plugin"])), ("rebuild", Path(meta["stamps"]))):
        if (src / sub).exists():
            shutil.rmtree(to, ignore_errors=True)
            shutil.copytree(src / sub, to, symlinks=True)
    print(f"restored the world file and its stamps from {src} (copied {meta['at']})")
    return 0


def run(tree: Tree, to: str | None = None, force: tuple = (), budget_gb: float | None = None, check_first: bool = True,
        patch: str | None = None) -> int:
    for n in (*force, *([to] if to else []), *([patch] if patch else [])):
        if n not in tree.by_name:
            print(f"no stage {n!r}; stages: {', '.join(order(tree.stages))}", file=sys.stderr)
            return 2
    tree.fresh = True        # a run decides by content, never by the digest cache
    base = [n for n in force if tree.by_name[n].base]
    if base and not tree.regenerate_base:
        print(refusal(f"--force {', '.join(base)} would regenerate the province's ground"), file=sys.stderr)
        return 2
    rows = plan(tree, force)
    print_plan(rows, tree=tree)
    broken = [r["stage"] for r in rows if r["state"] == "broken"]
    if broken:
        print(refusal(f"the outputs of {', '.join(broken)} on disk are not the pinned base; restore them, never rebuild them"),
              file=sys.stderr)
        return 2
    edit_notes(rows, tree.out / "newworld/plugin", tree.repo / EDITS_FILE, tree.repo / "newworld/places")
    names = order(tree.stages)
    todo = [r["stage"] for r in rows if r["state"] not in ("current", "base")]
    if to:
        d = deps(tree.stages)
        keep, stack = set(), [to]
        while stack:
            n = stack.pop()
            if n not in keep:
                keep.add(n)
                stack += d[n]
        todo = [n for n in todo if n in keep]
    if patch:
        if not tree.by_name[patch].patch:
            print(f"refused: {patch} is not a patch stage; run it with --to", file=sys.stderr)
            return 2
        todo = patch_todo(tree, todo, patch)
    if not todo:
        print_summary(summary(tree, rows, {}))
        return 0
    if not_the_writer(tree):
        print(f"refused: this is {not_the_writer(tree)}; the main tree is the one writer of out/", file=sys.stderr)
        return 2
    pidf = tree.state / "run.pid"
    held = take_lock(pidf)
    if held:
        print(held, file=sys.stderr)
        return 2
    need = max((tree.by_name[n].gb for n in todo), default=0.0)
    pre_rows = [r for r in rows if not patch or r["stage"] in todo or r["state"] in ("base", "broken")]
    done = None
    try:
        for _ in range(TURN_TRIES):
            # every wait comes first, holding nothing: the turn (stage tools in the main tree, the files the run reads
            # at origin's), the preflight, then the one admission. Nothing waits while the world is held.
            if check_first:
                if tree.stages is STAGES:
                    wait_turn(tree, todo=todo)
                print("preflight")
                pre = blackout_preflight(preflight(tree, pre_rows))
                if not print_preflight(pre):
                    # a job that began between the turn and the preflight, or a landing that moved main: wait again
                    if tree.stages is not STAGES or any(not ok and what not in TURN_ROWS for what, ok, _ in pre):
                        print("preflight red: nothing was run")
                        return 2
                    continue
            # one admission (tools/places/heavy_lock.py) grants the run its memory and the world alone together, in
            # turn by age with every reader; it holds nothing while it waits. Held, a file of its own that moved meanwhile
            # gives both back for another turn.
            writes, reads = split_world(todo)
            with admitted(tree, need, "write" if writes else "read"):
                if check_first and tree.stages is STAGES and not trial(tree) and differ(tree, todo):
                    print("turn: main moved under the run's files as it was admitted: given back, its turn again")
                    continue
                if writes and blackout_on():
                    why = copy_world(tree)
                    if why:
                        print(f"refused: blackout: the copy of the world file before the run could not be made: {why}",
                              file=sys.stderr)
                        return 2
                budget = budget_gb if budget_gb is not None else max(mem_available_gb() - RESERVE_GB, need, 1.0)
                print(f"run: {len(todo)} stages ({', '.join(n for n in names if n in todo)}); side by side within {budget:.1f} GB")
                done = Run(tree, writes or reads, budget).go(force)
            if writes and reads:
                # the world written: the read-back and the upload hold it as readers, the run's own lock (run.pid) keeping
                # every other writer out until they end
                if any(r["result"] in ("red", "not run") for r in done.values()):
                    done.update({n: {"stage": n, "result": "not run", "line": "a stage before it was red", "seconds": 0}
                                 for n in reads})
                else:
                    rneed = max((tree.by_name[n].gb for n in reads), default=0.0)
                    with admitted(tree, rneed, "read"):
                        print(f"run: {len(reads)} stages ({', '.join(reads)}) read the world file as written, beside its readers")
                        done.update(Run(tree, reads, budget).go(force))
            break
        else:
            print("preflight red: nothing was run (no turn came)")
            return 2
    finally:
        pidf.unlink(missing_ok=True)
        tree.save_cache()
    doc = summary(tree, rows, done)
    print_summary(doc)
    unlevelled = world_moved(tree, doc)
    if tree.regenerate_base and not doc["red"] and not doc["not_run"]:
        print(f"the owner asked for the province's ground to be made again: the new base is pinned ({pin_base(tree)})")
    return 1 if doc["red"] or unlevelled else 0


def record_adds(tree: Tree, s, say=print) -> None:
    """The tracked files a stage's commands add to (the world file's form ids) are committed in the main tree the moment
    the commands end: the world file already holds the ids, and an id left uncommitted is set back by the main tree's
    levelling (tooling/level_main.py: form ids a failed check gave) and given anew to another name by the next run,
    which breaks saves. A trial's copy or a test tree commits nothing."""
    tool = tree.repo / "tooling/lane_commit.sh"
    if not tool.exists() or trial(tree) or not_main(tree):
        return
    paths = [a.split(":", 1)[1] for a in s.adds if a.startswith("src:")]
    moved = [p for p in paths if _git(tree.repo, "status", "--porcelain", "--", p).stdout.strip()]
    if moved:
        r = subprocess.run(["bash", str(tool), "-m", f"World form ids the {s.name} stage gave (recorded as it gave them)",
                            "--", *moved], cwd=tree.repo, capture_output=True, text=True)
        say(s.name, f"recorded {', '.join(moved)}: " + ("committed" if r.returncode == 0 else
                                                       f"NOT COMMITTED, commit it now: {(r.stdout + r.stderr).strip()[-300:]}"))


def tracked_writes(stages=None) -> list[str]:
    """Every tracked path a run may rewrite: each stage's `src:` writes, the form ids the esm stage adds to and the
    database's tables. A commit of any of them in the main tree starts the shared test (`lane_commit.sh`)."""
    paths = {w.split(":", 1)[1] for s in (stages or STAGES) for w in s.writes if w.startswith("src:")}
    return sorted(paths | {"mods/dependencies.json", "newworld/story/data/db", FORMIDS.split(":", 1)[1]})


LEVEL_SCRIPT = ("import sys; from tools.places import refresh as R; rc, done = R.bring_level(sys.argv[1:]); "
                "print('LEVELLED:', ' '.join(done), flush=True); sys.exit(rc)")


def levelled(stdout: str) -> list[str]:
    """The places LEVEL_SCRIPT brought level: its own tagged line, never another line of the refresh's output."""
    got = [ln for ln in stdout.splitlines() if ln.startswith("LEVELLED:")]
    return got[-1].split()[1:] if got else []


def level_places(tree: Tree, skip=()) -> tuple[int, list[str]]:
    """Whoever moves the world cures what it moves: each drafted place whose ground the run changed (refresh.ground_behind:
    the world refs in its footprint, its cleared list and what is seated on a world thing, by their own stamps) is
    brought level (its ground bundle extracted again, its clearance stage), and the place files that changed are
    committed with the run, so no place lane meets the world run's faults at its lane check. Nothing else is remade."""
    from tools.places import variant
    places = [p for p in variant.game_places(tree.repo / "newworld/places") if p not in skip]   # never a variant
    print(f"world run: bringing level the places its ground moved, of {len(places)}", flush=True)
    heavy = Path.home() / ".argonia/bin/heavy"     # through the admission: it reads each place's ground bundle
    pre = [str(heavy)] if heavy.exists() else []
    r = subprocess.run([*pre, sys.executable, "-c", LEVEL_SCRIPT, *places], cwd=tree.repo, capture_output=True, text=True)
    done = levelled(r.stdout)
    print(f"world run: places brought level: {', '.join(done) or 'none'}" + ("" if r.returncode == 0 else
          f" (NOT ALL: {(r.stderr or r.stdout).strip()[-300:]}; run python -m tools.places refresh <place>)"), flush=True)
    changed = subprocess.run(["git", "-C", str(tree.repo), "status", "--porcelain", "--", *(f"newworld/places/{d}" for d in done)],
                             capture_output=True, text=True).stdout.split("\n") if done else []
    paths = [ln[3:] for ln in changed if ln.strip()]
    if paths:
        c = subprocess.run(["bash", str(tree.repo / "tooling/lane_commit.sh"), "-m",
                            f"world run: places brought level with it ({', '.join(done)})\n\nCards: none - the world "
                            "run's own follow-on", "--", *paths], cwd=tree.repo, capture_output=True, text=True)
        print("world run: their changed files committed" if c.returncode == 0 else
              f"world run: NOT COMMITTED, commit them now: {(c.stdout + c.stderr).strip()[-300:]}", flush=True)
        if c.returncode:
            return 1, done
    return r.returncode, done


def commit_part(tree: Tree, doc: dict) -> int:
    """A run that ended before the world file (`--to`, or a red stage) commits the tracked files its green stages wrote:
    the next run waits until every file it reads is origin/main's (wait_turn), and would wait on this one's own output
    for ever. A red stage's own files stay for whoever cures it."""
    red = {w[4:].partition("#")[0] for n in doc["red"] for w in tree.by_name[n].writes if w.startswith("src:")}
    paths = [q for q in (c.split(None, 1)[-1] for c in doc.get("tracked_changes") or []) if q not in red]
    tool = tree.repo / "tooling/lane_commit.sh"
    if not paths or not tool.exists() or trial(tree) or not_main(tree):
        return 0
    r = subprocess.run(["bash", str(tool), "-m", f"world run, a part of it: the tracked files its stages rewrote ({', '.join(doc['ran'][-6:])})"
                        "\n\nCards: none - the world run's own output", "--", *paths], cwd=tree.repo, capture_output=True, text=True)
    print(f"this part's tracked files committed ({', '.join(paths)})" if r.returncode == 0 else
          f"NOT COMMITTED, commit them before the next run: {(r.stdout + r.stderr).strip()[-300:]}", flush=True)
    return 0 if r.returncode == 0 else 1


def ground_moved(tree: Tree) -> int:
    """The run's last step: every place's ground against the world file before, by tools/newworld/world/place_ground.py;
    1 where one moved with no order for it. The heights that passed become the ones before."""
    return subprocess.run([sys.executable, "-m", "tools.newworld.world.place_ground", "compare", "--keep"], cwd=tree.repo).returncode


def world_moved(tree: Tree, doc: dict) -> int:
    """A run that wrote the world file starts the shared test at once: main's ready mark is of the checked game files,
    which hold the world file they read, so the pass sees it rewritten and checks main again, and the play machine's
    update never first learns it at the copy (2026-12-10: a patch run rewrote it while main read ready, and the update
    sent it, then refused the places)."""
    wrote = [n for n in (*doc["ran"], *doc["red"]) if ESM in tree.by_name[n].writes]
    if tree.stages is not STAGES:
        return 0
    if not wrote:
        return commit_part(tree, doc)
    if not trial(tree) and ground_moved(tree):
        return 1            # nothing is committed or levelled onto ground nobody ordered moved
    if doc.get("tracked_changes"):
        # the game files hold tracked outputs not yet on main (the marker plugin over the new world file): a pass now
        # judges main's old copies against the new file and goes red (2026-12-12, ready-build-1459466bb); their
        # commit by tooling/lane_commit.sh starts the shared test instead. In the main tree a green run commits them
        # itself: left to an agent, they waited six hours (2026-12-15, red-586eac) while every other landing's pass
        # judged the new world file against main's old marker plugin
        tool = tree.repo / "tooling/lane_commit.sh"
        paths = [t.split(None, 1)[-1] for t in doc["tracked_changes"]]
        if tool.exists() and not doc["red"] and not trial(tree) and not not_main(tree):
            r = subprocess.run(["bash", str(tool), "-m", f"world run: the tracked files it rewrote ({', '.join(wrote)})",
                                "--", *paths], cwd=tree.repo, capture_output=True, text=True)
            if r.returncode == 0:
                print(f"the world file was written ({', '.join(wrote)}): its tracked files committed "
                      f"({', '.join(paths)}); that commit starts the shared test")
                return level_places(tree)[0]   # a place left unlevelled fails the run
            print(f"NOT COMMITTED: {(r.stdout + r.stderr).strip()[-300:]}")
        print(f"the world file was written ({', '.join(wrote)}): commit the tracked files it rewrote "
              f"({', '.join(doc['tracked_changes'])}) with tooling/lane_commit.sh, which starts the shared test")
        return 0
    print(f"the world file was written ({', '.join(wrote)}): the shared test checks main against it (tooling/ready_build.sh --start)")
    subprocess.Popen(["bash", str(tree.repo / "tooling/ready_build.sh"), "--start"], cwd=tree.repo,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return 0


TURN_POLL_S = 10.0
TURN_TRIES = 500          # turns a run takes before it gives up: each ended by a job that began in the gap
TURN_ROWS = ("every file the run reads is origin/main's", "no other rebuild, place build, studio finalise or stage tool is running")


def differ(tree: Tree, todo: list | None = None) -> list[str]:
    """The files the run's stale stages read (their `src:` reads, code among them) that are not origin/main's in the
    main tree: committed there and not pulled, or changed and not committed. The run builds what origin/main holds;
    the rest of the tree (a ledger line, another lane's work) is no concern of it."""
    names = todo if todo is not None else [s.name for s in tree.stages]
    globs = sorted({r[4:].partition("#")[0] for n in names if n in tree.by_name
                    for r in (*tree.by_name[n].reads, *tree.by_name[n].check_reads) if r.startswith("src:")})
    if not globs:
        return []
    got = _git(tree.repo, "diff", "--name-only", "origin/main", "--", *[f":(glob){g}" for g in globs])
    return [ln for ln in got.stdout.splitlines() if ln.strip()]


def wait_turn(tree: Tree, poll: float = TURN_POLL_S, level=None, todo: list | None = None) -> None:
    """Before the preflight, never holding the world: wait while a place build, finalise, check or stage tool runs
    (others_running), and while a file the run reads is not origin/main's (differ), the main tree being brought level by
    its own tool (tooling/level_main.sh) between those jobs. What it waits for is printed when it changes."""
    assert not WORLD_HELD[0], "a world rebuild never waits while it holds the world"
    if trial(tree):
        return              # a trial on a worktree's own copy builds this tree's code into that copy alone
    import time
    level = level or (lambda: subprocess.run([str(tree.repo / "tooling/level_main.sh")], cwd=tree.repo, capture_output=True))
    said = None
    while True:
        busy = others_running()
        stale = []
        if not busy and _git(tree.repo, "fetch", "--quiet", "origin", "main").returncode == 0:
            stale = differ(tree, todo)
            if stale:
                level()
                stale = differ(tree, todo)
        if not busy and not stale:
            return
        why = ("waiting for: " + "; ".join(b.split(":", 1)[0] + ":" + b.split(":", 1)[1][:90] for b in busy[:3])) if busy \
            else f"waiting for the files the run reads to be origin/main's ({len(stale)}: {', '.join(stale[:3])})"
        if why != said:
            print(f"turn: {why}", flush=True)
            said = why
        time.sleep(poll)


# the stages that read the finished world file and write nothing a place build or check reads (the read-back's reports,
# the bucket's copy): run after the stages that write it, under a reader's grant, so the place builds and the walk's
# steps run beside them (2026-12-10: a read-back held the world as a writer for 19 minutes while the walk waited)
READS_WORLD_ONLY = ("readback", "upload")


def split_world(todo: list[str]) -> tuple[list[str], list[str]]:
    """The run's stages that write the world (under the writer's grant) and the trailing ones that only read it."""
    tail = []
    for n in reversed(todo):
        if n not in READS_WORLD_ONLY:
            break
        tail.insert(0, n)
    return todo[:len(todo) - len(tail)], tail


@contextlib.contextmanager
def admitted(tree: Tree, need_gb: float, world: str = "write"):
    """The run on the main tree's out/ admitted once (tools/places/heavy_lock.py): its largest stale stage's measured
    peak and the world alone, granted together, in turn by age with the place builds and checks that read the world,
    held to the end; the jobs it starts are the run and never queue behind it. The small world and tests run
    unadmitted."""
    if tree.stages is not STAGES or os.environ.get("ARGONIA_REBUILD_NO_LOCK") == "1":
        yield
        return
    from tools.places.heavy_lock import heavy_lock
    os.environ.setdefault("ARGONIA_HEAVY_PRIORITY", "1")   # what the play machine's update waits on: the queue's front
    with heavy_lock("world rebuild" if world == "write" else "world read-back", world=world, fixed_gb=need_gb):
        old = os.environ.get("ARGONIA_HEAVY_HELD")
        os.environ["ARGONIA_HEAVY_HELD"] = "1"
        WORLD_HELD[0] = True
        try:
            yield
        finally:
            WORLD_HELD[0] = False
            if old is None:
                os.environ.pop("ARGONIA_HEAVY_HELD", None)
            else:
                os.environ["ARGONIA_HEAVY_HELD"] = old


def refusal(what: str) -> str:
    return (f"refused: {what}. The province's ground is a fixed base (owner ruling 2026-11-22): it is never regenerated, "
            f"and every change of ground is a local patch (a place's own ground by its place build, the world's own in "
            f"{GROUND_PATCHES}). Only the owner can ask for the base to be made again; then, and only then, "
            f"run with {OVERRIDE}.")


def pin_base(tree: Tree, note: str = "", roads: Path | None = None) -> str:
    """Record the identity of the base's outputs as they stand on disk (BASE_PIN), with the roads its landcover and
    paint hold. Reads out/ alone, every file by its content; writes only the tracked pin."""
    tree.fresh = True
    build = json.loads((tree.out / "newworld/terrain/build.json").read_text())
    road = Path(roads or tree.db / "road.jsonl")     # the road table the base's landcover and paint were made from
    doc = {"about": "The province's ground as a fixed base (owner, 2026-11-22): the identity of every base stage's "
                    "outputs (tools/newworld/rebuild.py, stages marked base), as they stood on disk when pinned. "
                    "The rebuild never runs those stages and refuses when an output differs. Written only by "
                    "`rebuild.py pin-base` (first pin) or a run the owner asked for with " + OVERRIDE + ".",
           "pinned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "terrain_build": build.get("id"), "heightmap_sha256": build.get("sha256"),
           "note": note or (tree.pin().get("note") or ""),
           "roads": (not roads and tree.pin().get("roads")) or {"from": str(road.name), "ids": sorted(json.loads(ln)["id"] for ln in road.read_text().splitlines() if ln.strip())},
           "outputs": dict(sorted(tree.base_identity().items()))}
    tree.pin_path.parent.mkdir(parents=True, exist_ok=True)
    tree.pin_path.write_text(json.dumps(doc, indent=1) + "\n")
    tree._pin = doc
    return str(tree.pin_path)


def pin_moved(tree: Tree, dx: int, dy: int) -> str:
    """Pin the base again after the world's origin was moved by (dx, dy) cells (`python -m tools.newworld.origin
    apply`): only when the base as it stands, moved back by (-dx, -dy) in a scratch copy, is the pinned base to the
    byte, and the origin file says the pin's shift plus (dx, dy). The pin keeps every earlier pin's outputs with the
    move that left it, so the ground is the one the owner approved, under new numbers."""
    import tempfile
    from tools.newworld import origin
    old = tree.pin()
    if not old.get("outputs"):
        raise SystemExit(refusal(f"the base has no pin ({BASE_PIN}) to move"))
    was = old.get("shift_cells", [0, 0])
    want = [was[0] + dx, was[1] + dy]
    now = json.loads((tree.repo / "newworld/sources/world_origin.json").read_text())["shift_cells"]
    if list(now) != want:
        raise SystemExit(refusal(f"the origin file says {now}; the pin's {was} moved by ({dx}, {dy}) is {want}"))
    specs = [spec for st in tree.stages if st.base for spec in tree.base_specs(st)]
    with tempfile.TemporaryDirectory(dir=tree.out) as tmp:
        back = Path(tmp) / "out"
        for spec in specs:
            rel = spec.split(":", 1)[1]
            src = tree.out / rel
            for p in ([src] if src.is_file() else sorted(q for q in src.rglob("*") if q.is_file())):
                q = back / p.relative_to(tree.out)
                q.parent.mkdir(parents=True, exist_ok=True)
                if not q.exists():          # a folder's spec and its files' specs name one file twice
                    shutil.copy2(p, q)      # a copy, never a link, of what the move back writes
        origin.apply({"out": back / "newworld", "repo": Path(tmp) / "repo", "autosave": None}, origin.Shift(-dx, -dy))
        t = Tree(repo=tree.repo, out=back, state=Path(tmp) / "state", pin_path=Path(tmp) / "pin.json")
        t.fresh = True
        got = t.base_identity()
    differ = sorted(k for k in old["outputs"] if old["outputs"][k] != got.get(k))
    if differ:
        raise SystemExit(refusal("the base moved back is not the pinned base: " + ", ".join(differ[:5])))
    tree.fresh = True
    doc = dict(old, shift_cells=want, outputs=dict(sorted(tree.base_identity().items())),
               moves=[*old.get("moves", []), {"by": [dx, dy], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                              "from_shift": was, "outputs_before": old["outputs"]}])
    tree.pin_path.write_text(json.dumps(doc, indent=1) + "\n")
    tree._pin = doc
    return str(tree.pin_path)


def restamp_moved(tree: Tree, dx: int, dy: int, before: dict, proven: set, names: tuple) -> list[str]:
    """The record of each named stage after the world's origin was moved (`python -m tools.newworld.origin move`),
    written only when, in the same run, the move has proven this stage's outputs are its old outputs moved by
    exactly the offset. `before`: each stage's record and inputs as they stood before the move, when it was current;
    `proven`: every file the move rewrote and proved (tools/newworld/origin.py verify_move), and the folders that
    hold them. Refused, naming the first, when the stage was not current before the move, when an output of the
    stage is not one the move proved and is not byte for byte as it was, or when an input changed that is neither a
    moved store, the database (relabelled the same way) nor the origin itself. The record says it was moved, by
    what, and from which key. Returns the stages re-recorded."""
    def no(why: str):
        raise SystemExit(f"refused (the origin's move): {why}; no stage is re-recorded")
    proven = {str(Path(q).resolve()) for q in proven}

    def moved(p: Path | None) -> bool:
        """A path, a folder or a glob of the moved stores."""
        import fnmatch
        if p is None:
            return False
        p = str(p.parent.resolve() / p.name)
        flat = p.replace("/**/", "/")          # `needs/**/*` reads the files straight under the folder too
        return p in proven or any(q.startswith(p + "/") or fnmatch.fnmatch(q, p) or fnmatch.fnmatch(q, flat) for q in proven)
    docs = []
    for name in names:
        s = tree.by_name[name]
        was = before.get(name)
        if not was or was.get("state") != "current":
            no(f"{name} was not current before the move ({(was or {}).get('state')})")
        now = tree.inputs(s)
        for k in now:
            if was["inputs"].get(k) == now[k] or k.split(":", 1)[0] == "db" or k in ORIGIN:
                continue
            if not moved(tree.path_of(k)):
                no(f"{name}: its input {k.split(':', 1)[1]} changed and is not a moved store")
        for w in s.writes:
            p = tree.path_of(w)
            if p is None or moved(p):
                continue
            if was.get("outputs", {}).get(w) != tree.digest(w):
                no(f"{name}: its output {w.split(':', 1)[1]} is neither proven moved nor as it was")
            # an output the move left as it was holds no world position (it would now be a wrong one)
            from tools.newworld.origin import _inband, band_refusal
            if band_refusal():
                no(band_refusal())
            for f in ([p] if p.is_file() else sorted(q for q in p.rglob("*.json*") if q.is_file()) if p.is_dir() else []):
                if f.suffix in (".json", ".jsonl") and _inband(f.read_text(encoding="utf-8", errors="replace")):
                    no(f"{name}: its output {f} holds world positions the move did not relabel")
        st = was["stamp"]
        docs.append((s, {"key": tree.key_of(now), "built": tree.build_key(s, now), "inputs": now,
                         "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                         "moved": {"by": [dx, dy], "from_key": st.get("key") or st.get("proved"),
                                   "proof": "its outputs are its old outputs moved by the offset (tools/newworld/origin.py)"}}))
    done = []
    for s, doc in docs:
        tree.write_stamp(s, doc)
        done.append(s.name)
    return done


SAME_OUTPUT = "newworld/sources/rebuild_same_output.jsonl"


def same_output(repo: Path) -> dict:
    """stage -> {read: the digest its record holds} for code changes proved to leave the stage's output byte for byte
    as it was (SAME_OUTPUT, one row each with its proof): rekey takes such a record as current under today's code."""
    f = Path(repo) / SAME_OUTPUT
    got: dict = {}
    for ln in (f.read_text().splitlines() if f.exists() else []):
        if ln.strip():
            r = json.loads(ln)
            got.setdefault(r["stage"], {})[r["read"]] = r["was"]
    return got


def adopt(tree: Tree, current: set) -> None:
    """The stores a stage's narrow run reads, filled from its standing output when the stage is current: the relief
    paint's rows under their digests, the ecology patch's record of each place."""
    plugin = tree.out / "newworld/plugin"
    if "relief-paint" in current and (plugin / "patch/relief-tex").exists():
        from tools.newworld.world import relief_paint
        print(f"relief paint rows: {relief_paint.adopt(plugin)}")
    if "ecology-patch" in current and (plugin / "ecology/manifest.json").exists():
        from tools.newworld.ecology import patch as eco
        rec = tree.out / "newworld" / "ecology-places.json"
        rec.write_text(json.dumps(eco.place_digests()))
        print(f"ecology places: {len(json.loads(rec.read_text()))} recorded")


def rekey(tree: Tree) -> list[str]:
    """Each stage whose record is current under the reads it was made with (every recorded input digests as recorded,
    and each read of today is one of those or a narrower name of one, WIDER) is recorded again under today's reads,
    with nothing run. The relief layer's records first take today's key and their heights' digest, as its build now
    writes them. A stage not current stays as it is and runs."""
    ok = {}
    for s in tree.stages:
        st = tree.stamp(s)
        was = st.get("inputs") or {}
        word = "key" if st.get("key") else "proved" if st.get("proved") else None
        if not word or st.get("running") or st[word] != tree.key_of(was):
            continue
        now = set(s.reads + s.check_reads + tuple(code_spec(m) for m in s.check_code)) | {"commands", "checks"}
        added = {k for k, v in same_output(tree.repo).get(s.name, {}).items() if v == "absent"}   # a read added, proved
        if any(k not in was and k not in added and not any(w in was for w in wider(k)) for k in now):
            continue
        cur = tree.inputs(s)
        same = same_output(tree.repo).get(s.name, {})
        if all((cur.get(k) if k in now else tree.digest(k)) == v or same.get(k) == v
               for k, v in was.items() if k in now or any(k in wider(n) for n in now)):
            ok[s.name] = (s, st, word)
            continue
        from tools.newworld import codekey     # a record keyed by its sources' bytes (before codekey.code_digest)
        codekey.set_legacy(True)
        try:
            old = Tree(repo=tree.repo)
            old.out, old.state = tree.out, tree.state
            cur = old.inputs(s)
            if old.key_of(was) == st[word] and all((cur.get(k) if k in now else old.digest(k)) == v or same.get(k) == v
                                                   for k, v in was.items() if k in now or any(k in wider(n) for n in now)):
                ok[s.name] = (s, st, word)
        finally:
            codekey.set_legacy(False)
    fp = tree.state / "flora-patch.json"
    if "flora-patch" in tree.by_name and (tree.stamp(tree.by_name["flora-patch"]).get("inputs")):
        r = subprocess.run([tree.py, "-m", "tools.newworld.place", "patch", "migrate", "--recorded", str(fp)], cwd=tree.repo,
                           capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(tree.repo)}, timeout=1800)
        print(f"flora cell cache: {(r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[-1]}")
    adopt(tree, set(ok))
    from tools.newworld.world import relief_layer
    if (tree.out / "newworld/relief/delta.npy").exists():
        relief_layer.rekey(tree.out / "newworld", current_key="relief-layer" in ok)
    for s, st, word in ok.values():
        inputs = tree.inputs(s)
        tree.write_stamp(s, {**st, word: tree.key_of(inputs), "built": tree.build_key(s, inputs), "inputs": inputs,
                             "rekeyed_from": st[word]})
    tree.save_cache()
    return sorted(ok)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan", help="the order and each stage's state; writes nothing but the digest cache, which no run reads")
    sub.add_parser("rekey", help="record again, under today's narrower reads, every stage current under the reads it was made with")
    sub.add_parser("preflight", help="everything checkable before the first long stage")
    sub.add_parser("restore-copy", help="put back the world file and stamps copied before the last blackout run")
    sub.add_parser("settled", help="exit 0 when the world file cannot change under a long job that reads it; else why")
    r = sub.add_parser("run", help="run the stale stages")
    r.add_argument("--to", help="only the stale stages this stage needs, and itself")
    r.add_argument("--force", action="append", default=[], help="treat this stage as stale (repeatable)")
    r.add_argument("--patch", help="a patch stage over its output as it stands: it, its waits and what reads it; "
                                   "the stale stages before it are left stale")
    r.add_argument("--budget-gb", type=float, help="memory the stages may use side by side (default: available less 2)")
    r.add_argument(OVERRIDE, dest="regenerate", action="store_true",
                   help="ONLY WHEN THE OWNER HAS ASKED: run the province's ground (the base stages) again and pin the result")
    pb = sub.add_parser("pin-base", help="record the identity of the base's outputs as they stand (the first pin only)")
    pb.add_argument(OVERRIDE, dest="regenerate", action="store_true", help="ONLY WHEN THE OWNER HAS ASKED: pin again")
    pb.add_argument("--note", default="", help="what the pin assumes")
    pb.add_argument("--roads", type=Path, help="the road table the base was made from (default: the database's)")
    pb.add_argument("--moved-by", help="DX,DY: the world's origin was moved by these cells (tools/newworld/origin.py); "
                                       "pin the moved base once it is proven to be the pinned one moved")
    a = ap.parse_args(argv)
    tree = Tree(regenerate_base=bool(getattr(a, "regenerate", False)))
    tree.count = a.cmd in ("plan", "run")     # a stale stage's counter says what it will redo before it starts
    if a.cmd == "pin-base" and a.moved_by:
        dx, dy = (int(v) for v in a.moved_by.split(","))
        print(f"pinned the moved base: {pin_moved(tree, dx, dy)}")
        return 0
    if a.cmd == "pin-base":
        if tree.pin() and not a.regenerate:
            print(refusal(f"the base is pinned already ({BASE_PIN}, {tree.pin().get('pinned_at')}); pinning again would "
                          f"accept a different ground"), file=sys.stderr)
            return 2
        print(f"pinned: {pin_base(tree, a.note, a.roads)}")
        return 0
    if a.cmd == "plan":
        rows = plan(tree)
        print_plan(rows, tree=tree)
        edit_notes(rows, tree.out / "newworld/plugin", tree.repo / EDITS_FILE, tree.repo / "newworld/places")
        return 0
    if a.cmd == "restore-copy":
        return restore_copy(tree)
    if a.cmd == "rekey":
        why = None if trial(tree) else not_the_writer(tree)     # a trial rekeys its own copy
        if why:
            print(f"refused: this is {why}")
            return 1
        print("rekeyed: " + (", ".join(rekey(tree)) or "none"))
        return 0
    if a.cmd == "preflight":
        return 0 if print_preflight(preflight(tree, plan(tree))) else 1
    if a.cmd == "settled":
        why, lanes = settled_split(unsettled(tree))
        for w in lanes:                                   # on stderr: a reader of the reasons (lod.sh) holds on none
            print(f"warning: {w}", file=sys.stderr)
        print("\n".join(why) if why else "settled: the world file is what origin/main builds")
        return 1 if why else 0
    return run(tree, a.to, tuple(a.force), a.budget_gb, patch=a.patch)


if __name__ == "__main__":
    sys.exit(main())
