"""Build the place layer: place files -> out/places/plugin/ArgoniaNWPlaces.esp (docs/design/place-studio.md, Build).

    python -m tools.places build [place_id ...] [--places DIR] [--out DIR] [--no-navmesh] [--force]

No place id: every place directory that has a place.json. Each place is planned into one shard,
`<out>/shards/<place_id>/plan.json`, keyed on its place files, the world ESM's sha256 and this code; a shard whose
key holds is not planned again. Then every shard on disk is assembled into the one plugin by
tools/ArgoniaPlaces/Build (`write`), mastered on ArgoniaNewWorld.esm, which is read and never written.

The plan is the place made explicit, with every decision taken here and nothing left to the writer:
  refs        every placed ref of the place as a new ref of ours (exterior: in the world's own cell, or in the
              world's persistent cell when persistent; interior: in our copy of the source cell)
  interiors   our copies of source cells (header from the source; refs from the source plus our changes)
  doors       each load door paired both ways; the arrival marker of a copied door moved with its exterior door
  land        LAND overrides (VHGT and VNML) for the cells a land patch changes, and path texture layers
  clear       the world's refs matched from clear.jsonl, switched off (Initially Disabled)
  people      actor bases, placed actors, packages, factions, services (people.py's plan, below)
  stock       what each container, person, trader and loose ref holds, from the place's stock rows (stock/plan.py)
  navmesh     the touched exterior cells and their ring regenerated with tools.navmesh over the patched land and the
              place's collision; interiors' navmesh copied (trimmed to the kept room); door triangles both sides
Form ids are stable for life: newworld/places/<place_id>/formids.json (committed beside the place files) maps each of
our keys to its id; newworld/places/formid_blocks.json gives each place its own block, and a further one (`<place>+1`) when that is full.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import functools
import gzip
import hashlib
import itertools
import json
import math
import os
import pickle
import re
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

from tools.places import lanes
from tools.places.draft_bundle import rain_copy
from tools.places.heavy_lock import heavy_lock

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
OUT = ROOT / "out" / "places"
def _world_dir(root: Path = ROOT) -> Path:
    """The world's plugin folder, read and never written: this tree's, else the nearest enclosing tree's (a lane's
    worktree builds nothing of the world)."""
    for r in (root, *root.parents):
        if (r / "out" / "newworld" / "plugin" / "ArgoniaNewWorld.esm").exists():
            return r / "out" / "newworld" / "plugin"
    return root / "out" / "newworld" / "plugin"


WORLD_DIR = _world_dir()
WORLD_ESM = WORLD_DIR / "ArgoniaNewWorld.esm"
WORLD_NAV = WORLD_DIR / "navmesh"
TOOL_PROJ = ROOT / "tools" / "ArgoniaPlaces" / "Build"
# Each checkout (the main tree, a lane's worktree) builds its own copy of the tool: `out/tools` is shared across
# worktrees (tools/places/outlink.py), and a tool built from another tree's sources reads and writes another tree's shapes.
TREE = "main" if (ROOT / ".git").is_dir() else hashlib.sha1(str(ROOT).encode()).hexdigest()[:8]
TOOL_DIR = ROOT / "out" / "tools" / TREE / "ArgoniaPlacesBuild"
TOOL = TOOL_DIR / "ArgoniaPlacesBuild.dll"
DB = ROOT / "newworld" / "story" / "data" / "db"

PLUGIN = "ArgoniaNWPlaces.esp"
WORLD = "ArgoniaNewWorld.esm"
# The masters our navmesh bytes are written against (index = position; our own records one past them); the
# world's stitched NAVMs use Skyrim.esm = 0 and the world = 1 already, so their bytes carry over unchanged.
NAV_MASTERS = ["Skyrim.esm", WORLD]
NAV_SELF = len(NAV_MASTERS)
NAVI_FID = 0x012FB4  # Skyrim.esm's NAVI: every plugin registers its navmeshes by overriding it with its own NVMI
BLOCK_FIRST, BLOCK_SIZE = 0x10000, 0x8000  # place n's ids: BLOCK_FIRST + n * BLOCK_SIZE onward
CELL, VERTS, QUAD = 4096, 33, 128
CLEAR_TOL = 64.0  # units in plan: a clear row matches the world's ref of its base nearest it, within this
DOOR_MARKER_UNITS = 128.0  # a new door's arrival marker: this far in front of it (Skyrim's door markers sit 64-160 out)
SOLID_KINDS = {"building", "static", "furniture", "door", "container", "rock", "tree", "activator", "clutter"}
COLLISION_BASES = {"Skyrim.esm:000021"}  # CollisionMarker: its primitive is an invisible wall or floor, solid to people
PERSISTENT_KINDS = {"door"}
# a style of one land texture (texture.py ids); every other style (road, street, path, dirt, track, boardwalk) is painted
# with the road set of the ground province it crosses (tools/newworld/world/roadpaint.py)
PATH_STYLE_LTEX = {"skirt": "verge", "mud": "swamp_mud", "sand": "sand", "stone": "rock"}
WORLD_LTEX_PREFIX = "ANW_Ground_"
PATH_WALK_REACH = 96.0  # units beyond a path's half width that count as the path itself (the cells its navmesh changes)
PATH_SEAM_FADE = 4.0  # vertices over which a texture a repainted quadrant cannot keep fades out toward it
PLACE_MASTERS = {"Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", "Black Marsh.esm"}  # Write.cs Masters
NAV_RING = 3  # the navmesh window: the touched cells plus this many rings (ring 1 overridden, ring 2 must match)
# the C# steps' heap held close to what is live (heavy_lock.DOTNET_GC: a ground extract 2.1 GB to 1.5 GB, same output)
DOTNET_ENV = dict(os.environ, DOTNET_ROOT=str(Path.home() / ".dotnet"), DOTNET_NOLOGO="1", DOTNET_CLI_TELEMETRY_OPTOUT="1",
                  **__import__("tools.places.heavy_lock", fromlist=["DOTNET_GC"]).DOTNET_GC,
                  PATH=f"{Path.home() / '.dotnet'}:{os.environ.get('PATH', '')}")


PROBLEMS: list[str] = []  # every fault planning finds; --plan lists them all, a build stops on any


def problem(msg: str) -> None:
    PROBLEMS.append(msg)


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---- small helpers ------------------------------------------------------------------------------------------------

def jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def atomic_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=None, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def key_of(plugin: str, local: int) -> str:
    return f"{plugin}:{local:06X}"


def split_key(k: str) -> tuple[str, int]:
    f, i = k.rsplit(":", 1)
    return f, int(i, 16)


def cell_of(x: float, y: float) -> tuple[int, int]:
    return int(math.floor(x / CELL)), int(math.floor(y / CELL))


def rotation(rx: float, ry: float, rz: float) -> np.ndarray:
    from tools.navmesh.placed import rotation as r  # the one rotation the navmesh collision also uses
    return r(rx, ry, rz)


def angles(m: np.ndarray) -> list[float]:
    """The inverse of rotation(): rotation() = Rx(-x) Ry(-y) Rz(-z), so with A, B, C = -x, -y, -z:
    m[0,2] = sin B, m[1,2] = -sin A cos B, m[2,2] = cos A cos B, m[0,1] = -cos B sin C, m[0,0] = cos B cos C."""
    B = math.asin(float(np.clip(m[0, 2], -1.0, 1.0)))
    if abs(math.cos(B)) > 1e-6:
        A = math.atan2(-m[1, 2], m[2, 2])
        C = math.atan2(-m[0, 1], m[0, 0])
    else:
        A, C = 0.0, math.atan2(m[1, 0], m[1, 1])
    return [-A, -B, -C]


def transform(pos, rot, at) -> np.ndarray:
    return np.asarray(pos, float) + rotation(*rot) @ np.asarray(at, float)


def relative_move(src_pos, src_rot, our_pos, our_rot, p, r) -> tuple[list[float], list[float]]:
    """Point p with angles r, rigidly attached to the source ref, carried to our ref's frame."""
    R0, R1 = rotation(*src_rot), rotation(*our_rot)
    local = R0.T @ (np.asarray(p, float) - np.asarray(src_pos, float))
    q = R1 @ local + np.asarray(our_pos, float)
    m = R1 @ R0.T @ rotation(*r)
    return [float(v) for v in q], angles(m)


# ---- the tool -----------------------------------------------------------------------------------------------------

def build_tool() -> None:
    """Build the C# tool once; concurrent runs (a draft check's --plan beside a build) wait on one lock, so none
    reads a half-written tool or sees the other's `dotnet build` fail."""
    import fcntl
    TOOL_DIR.mkdir(parents=True, exist_ok=True)
    with open(TOOL_DIR / ".build.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        _build_tool()


def _build_tool() -> None:
    # its own sources and the shared ones its project links (ForeignCopy.cs, ItemLadder.cs ...)
    linked = [(TOOL_PROJ / m).resolve() for f in TOOL_PROJ.glob("*.csproj")
              for m in re.findall(r'Compile Include="([^"]+)"', f.read_text())]
    if TOOL.exists() and all(p.stat().st_mtime < TOOL.stat().st_mtime for p in [*TOOL_PROJ.glob("*.cs*"), *linked] if p.exists()):
        return  # up to date: `dotnet build` alone takes seconds
    r = subprocess.run(["dotnet", "build", str(TOOL_PROJ), "-c", "Release", "-o", str(TOOL_DIR), "-nologo", "-v", "q"],
                       env=DOTNET_ENV, capture_output=True, text=True)
    if r.returncode:
        errs = [ln for ln in (r.stdout + r.stderr).splitlines() if "error" in ln.lower()]
        raise SystemExit("build: the C# tool did not build\n" + "\n".join(errs[-40:] or [(r.stdout + r.stderr)[-3000:]]))


def tool_kind(args: tuple) -> str:
    """The admission kind of one run of the C# tool: its verb and the places its arguments name, so each place's step
    is charged its own measured peak (a plan of Helstrom is not a plan of a camp)."""
    places = {p.name for p in PLACES.glob("*") if p.is_dir()} if PLACES.is_dir() else set()
    named = [] if args and args[0] == "write" else \
        sorted({part for a in args for part in Path(str(a)).parts if part in places})   # a write is of the whole plugin
    return " ".join(["place build", str(args[0]) if args else "", *named[:2]]).strip()


def tool(*args: str) -> None:
    if not TOOL.exists():   # a fresh worktree has not built it yet
        build_tool()
    with heavy_lock(tool_kind(args)):   # admitted when the memory free covers this step's measured peak
        t0 = time.time()
        r = subprocess.run(["dotnet", str(TOOL), *args], env=DOTNET_ENV, capture_output=True, text=True)
        from tools.places import timelog
        timelog.count("dotnet_s", int(time.time() - t0))
    if r.returncode:
        raise SystemExit(f"ArgoniaPlacesBuild {args[0]} failed\n{(r.stdout + r.stderr)[-4000:]}{crash_line(r.stderr)}")
    if r.stdout.strip():
        log(r.stdout.strip())


COPY_IDS = "copyids.json"   # beside the places: the id for life of every record the plugin holds that is no place's own


def write_key(esp: Path, shards: list[str], world_sha: str, copy_ids: Path | None = None) -> str:
    """The key of one `write`, by what the writer reads: every shard's plan by content but its `stats` (plan_content), the
    items, the hall and tavern pieces, the ids of the copied records, the world file, the writer's output version and the plugin's path (the shards
    are named by path, so a moved out dir writes again)."""
    from tools import output_versions
    h = hashlib.sha256(f"{esp}|{world_sha}|{output_versions.version('places-write')}".encode())
    items = (esp.parent / "items.json").read_bytes()
    # the recipes held off are read from this very plugin as last written (reachable.py), so a first write moves its own
    # key; the quest check, which judges no recipe, leaves them out and never writes twice for them
    if os.environ.get("ARGONIA_PLACES_HELD_OFF_STANDS") == "1":
        items = json.dumps({k: v for k, v in json.loads(items).items() if k != "held_off"}, sort_keys=True).encode() + b"\0"
    h.update(items)
    music = esp.parent / "music.json"
    h.update(music.read_bytes() if music.exists() else b"")
    for s in shards:
        h.update(s.encode() + plan_content(Path(s)).encode())
    h.update(copy_ids.read_bytes() if copy_ids and copy_ids.exists() else b"")
    return h.hexdigest()


def plan_content(p: Path) -> str:
    """A plan's content as the writer and the cuts of it read it: all of it but `stats`, the planning's own count of
    itself (its mesh's tallies, and its seconds in plans of before 2026-12-26), which no C# source of the writer names. A
    plan made again to the same records so writes nothing again (two pairs of 2026-12-25 differed in the seconds alone,
    17 to 155 s a write)."""
    plan = json.loads(p.read_bytes())
    plan.pop("stats", None)
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


# the build's code enters a plan's key only as its declared output version (tools/output_versions.json, places-plan),
# bumped with its reason when a change of this tool changes what a plan holds; never a hash of the source, so an edit
# of the tool alone never remakes or rechecks a place (owner, chat, 2026-12-14: a change to this file remade all seven
# places, 53 min: "this should never have happened, or anything that shape")
def code_key() -> str:
    """The build code's part of a plan's key: its declared output version."""
    from tools import output_versions
    return output_versions.version("places-plan")


# the build code's source hashes of the plans standing when versions began (2026-12-14): a plan keyed by one of them
# stands by its files (a shard's keyparts.json may name another code than its key was made with, when its plan was
# taken from another tree's out)
LEGACY_CODE_KEYS = ("a2b27b09833bb551", "2d63a383301b844c", "7ce774130d3df670")


def versioned(code: str | None) -> bool:
    """A code part of the version scheme; any other is a source hash of plans made before it (they stand by their
    files, world, stock and travel: key_stands)."""
    return bool(code) and code.startswith("places-plan-v")


# ---- form ids -------------------------------------------------------------------------------------------------------

def block_holds_edge_navm(n: int) -> bool:
    """Whether a place's id block would hold the ids kept for the walking mesh of cells past the province's edge
    (own_edge_cells: the world's number for the cell's navmesh, as ours)."""
    from tools.navmesh.stitch import NAVM_FIRST
    first = BLOCK_FIRST + n * BLOCK_SIZE
    return first < NAVM_FIRST + 0x10000 and first + BLOCK_SIZE > NAVM_FIRST


class Ids:
    """Our keys -> form ids, stable for life: newworld/places/<place>/formids.json, the place's block from
    <places>/formid_blocks.json. A key never seen gets the next id of the block; nothing is ever renumbered."""

    def __init__(self, places: Path, place_id: str):
        self.blocks_path = places / "formid_blocks.json"
        self.place = place_id
        self.first = self._block(place_id)
        self.path = places / place_id / "formids.json"
        from tools.places import formids
        self.ids: dict[str, int] = formids.read(places / place_id)
        self.used: set[str] = set()

    def __call__(self, key: str) -> str:
        self.used.add(key)
        if key not in self.ids:
            n = max(self.ids.values(), default=self.first - 1) + 1   # aliases share an id: never count them
            if n > self.first and (n - BLOCK_FIRST) % BLOCK_SIZE == 0:      # its block is full (Thorn, 32,768 ids, 2026-12-26): a further one of its own
                n = self._block(next(f"{self.place}+{k}" for k in itertools.count(1) if self._block(f"{self.place}+{k}") >= n))
            self.ids[key] = n
        return key_of(PLUGIN, self.ids[key])

    def _block(self, name: str) -> int:
        """The first id of a place's block (`<place>`), or of a further one of its own (`<place>+1`), given out at its first use."""
        blocks = json.loads(self.blocks_path.read_text()) if self.blocks_path.exists() else {}
        if name not in blocks:
            blocks[name] = next(n for n in itertools.count(max(blocks.values(), default=-1) + 1) if not block_holds_edge_navm(n))
            atomic_json(self.blocks_path, blocks)
        first = BLOCK_FIRST + blocks[name] * BLOCK_SIZE
        if first + BLOCK_SIZE > 0xFFFFFF:
            raise SystemExit("form id blocks exhausted")
        return first

    def alias(self, key: str, fk: str) -> None:
        """A second name for a form already made (`door:<room>` for the ref that leads into a room), so a tool outside
        the place (a quest form) finds it by a name that says what it is; it takes no id of its own."""
        self.used.add(key)
        self.ids[key] = int(fk.rsplit(":", 1)[1], 16)

    def local(self, key: str) -> int:
        self(key)
        return self.ids[key]

    def save(self) -> None:
        from tools.places import formids   # in parts past formids.PART_BYTES: formids.json, formids.1.json, ...
        formids.write(self.path.parent, self.ids)


# ---- inputs ---------------------------------------------------------------------------------------------------------

def read_place(pdir: Path) -> dict:
    spaces = {}
    sp = pdir / "spaces"
    for d in sorted(sp.iterdir()) if sp.is_dir() else []:
        if d.is_dir():
            spaces[d.name] = {"space": json.loads((d / "space.json").read_text()) if (d / "space.json").exists() else {},
                              "refs": jsonl(d / "refs.jsonl")}
    return {"place": json.loads((pdir / "place.json").read_text()), "spaces": spaces,
            "people": jsonl(pdir / "people.jsonl"), "clear": jsonl(pdir / "clear.jsonl"),
            "foes": jsonl(pdir / "foes.jsonl"), "land": jsonl(pdir / "land.jsonl"), "paths": jsonl(pdir / "paths.jsonl"), "walk": jsonl(pdir / "walk.jsonl"),
            "paint": jsonl(pdir / "paint.jsonl")}


def place_key(pdir: Path, world_key: str, legacy: bool = False, code: str | None = None,
              once: dict | None = None, parts: dict | None = None, ground: str | None = None) -> str:
    """The key of one place's plan: its files, the code, its stock and travel, and the key of the world records it
    stands on (`world_stamp`), never the world file's own hash. `parts`: the stock, people and travel parts as a plan of
    the key scheme before took them (keycarry.py). `legacy`: the key as plans made before the checks'
    own files (`*_owed.json[l]`) left the build's files were keyed, so such a plan of the same files still stands.
    `ground`: the neighbours' ground as a plan made before 2026-12-25 took it (neighbour_land.ground_key_whole)."""
    from tools.places.stock import plan as stockplan
    parts = parts or {"stock": stockplan.key(pdir.name), "travel": travel_part(pdir.name), "people": people_part(pdir)}
    h = hashlib.sha256((world_key + (code or code_key()) + parts["stock"]).encode())
    h.update(parts["travel"].encode())  # the network's part in the place
    h.update(parts["people"].encode())  # who each person is and the names the game shows
    if once is not None:   # the files the build no longer reads, as the plan read them (its files.json)
        files = dict(sorted({**built_files(pdir), **once}.items()))
    else:
        files = built_files(pdir, legacy)
    for rel, sha in files.items():
        h.update(f"{rel}:{sha}".encode())
    near = neighbour_land_key(pdir)
    if near:   # the other places' land rows its LAND overrides carry (plan_land): only those near its own rows
        h.update(near.encode())
    ground = neighbour_ground_key(pdir) if ground is None else ground
    if ground:   # the paths and paint of the places whose ground meets its own, laid with its own (plan_paths)
        h.update(ground.encode())
    from tools.places.draft import walkclear
    paved = walkclear.paving(pdir)
    if paved:   # the ground a kit city's paving lies over, kept bare of grass: a re-cut tile moves it
        h.update(json.dumps(paved).encode())
    kit = kit_part(pdir)
    if kit:   # the kit pieces its refs stand on: a piece given another model or another edge plans this place again
        h.update(kit.encode())
    for v in kind_versions(pdir):   # the build code that shapes only places of this one's kind
        h.update(v.encode())
    return h.hexdigest()


def people_part(pdir: Path) -> str:
    """The people source's part in a place's plan (identities.build_part) by its hash; empty without one."""
    from tools.places import identities
    if not identities.source(pdir.name, pdir.parent).exists():
        return ""
    return hashlib.sha256(identities.build_part(pdir.name, pdir.parent).encode()).hexdigest()


def kit_part(pdir: Path) -> str:
    """The rows of the kit table (kit_statics) the place's own refs stand on, by their hash; empty with none of them."""
    from tools.places import kit_table
    rows = kit_table.used(pdir)
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest() if rows else ""


KIND_PART = "code for places of its kind"   # of key_parts; a plan made before it was kept says nothing of it


def rooms_of_nobody(pdir: Path) -> bool:
    """A place with rooms where nobody lives (a wreck, a ruin): its rooms' stands are their doors alone (room_stands)."""
    spaces = [d.name for d in (pdir / "spaces").glob("*") if d.is_dir()]
    return any(s != "exterior" for s in spaces) and not jsonl(pdir / "people.jsonl")


def own_room_water(pdir: Path) -> bool:
    """A place with a room whose water is a type of ours, which its plan swaps to the place's copy (own_bases.plan_own)."""
    from tools.places import own_bases
    return any(own_bases.is_own((json.loads(f.read_text()).get("water") or {}).get("type") or "") for f in (pdir / "spaces").glob("*/space.json"))


def kind_versions(pdir: Path) -> list[str]:
    """The declared versions (tools/output_versions.json) of the build code that reaches only one kind of place, for the
    kinds this place is: such a change bumps its own row and stales those places alone, never every place's plan
    (places-plan). A new kind is a row there and its test here."""
    from tools import output_versions
    from tools.places import navgroup
    kinds = {"places-kit-mesh": navgroup.is_kit,          # how a kit place's streets and rooms are meshed
             # how every outside mesh is made: past its first version, under which the standing plans were made
             MESH_STEP: lambda _p: output_versions.version(MESH_STEP) != f"{MESH_STEP}-v1",
             "places-empty-rooms": rooms_of_nobody,       # which walking mesh a room nobody lives in keeps
             "places-own-water": own_room_water}          # a room's water of ours, as the place's copy
    return [output_versions.version(step) for step, holds in kinds.items() if holds(pdir)]


def code_files() -> dict[str, str]:
    """{file: sha256} of the build code (places-plan's `code`), kept beside a plan (code.json) for the one word `build`
    says when it leaves a plan standing under other code (code_moved); never part of a key."""
    from tools import output_versions
    return {str(p.relative_to(ROOT)): sha256(p) for g in output_versions.table()["places-plan"]["code"]
            for p in sorted(ROOT.glob(g)) if p.is_file()}


def code_moved(shard: Path) -> str:
    """What `build` says beside "unchanged" when the build code was edited since the plan was made with no version
    bumped; empty when it was not, or the plan keeps no list."""
    was = _read_json(shard / "code.json")
    if not was:
        return ""
    now = code_files()
    moved = sorted(f for f in was.keys() | now.keys() if was.get(f) != now.get(f))
    return "" if not moved else (
        f"; made before the last edit of {', '.join(moved[:4])}{' ...' if len(moved) > 4 else ''}: where that edit changes "
        "a plan, bump its row in tools/output_versions.json (places-plan: every place; a kind's own row: "
        "build.kind_versions), else the plan stands")


def neighbour_ground_key(pdir: Path) -> str:
    """The key of the paths, paint and walks of the places whose ground meets this one's, near its own; empty when none
    does."""
    from tools.places import neighbour_land
    return neighbour_land.ground_key(pdir.name, pdir.parent)


WHOLE_GROUND = "whole ground"        # of keyparts.json: every row of the ground group a plan was laid with, no part of its key
GROUND_AGAIN: set[str] = set()       # the places the write found laid on far rows that moved: planned again in this run


def ground_moved(shard: Path, pdir: Path) -> bool:
    """Whether a plan was made on other neighbours' ground than lies near its own now."""
    from tools.places import neighbour_land
    held = (_read_json(shard / "keyparts.json") or {}).get("ground beside it")
    return held != neighbour_ground_key(pdir) and held != neighbour_land.ground_key_whole(pdir.name, pdir.parent)


def ground_again(bad: list[str], out: Path, root: Path) -> set[str]:
    """The places of torn cells (torn_ground's lines) whose plans were laid when some row of their ground group, however
    far, was another: a change that travelled past GROUND_REACH. Empty once they are planned on the rows as they are."""
    from tools.places import neighbour_land
    pids = {p for t in bad if (m := re.search(r": (\S+) and (\S+) write different ground", t)) for p in m.groups()}
    return {p for p in pids if (_read_json(out / "shards" / p / "keyparts.json") or {}).get(WHOLE_GROUND)
            != neighbour_land.ground_key_whole(p, root)}


def land_reach(cells) -> set:
    """The cells a place's LAND overrides can be written for: its land rows' cells and the ring round them that the
    normals reach (plan_land); rows_for then takes every other place's row on them or beside them."""
    return {(int(c[0]) + i, int(c[1]) + j) for c in cells for i in (-1, 0, 1) for j in (-1, 0, 1)}


def neighbour_land_key(pdir: Path) -> str:
    """The key of the other places' land rows beside this place's own (plan_land writes them into its cells); empty
    when there are none, so a place with no neighbour on its land keeps the key it had."""
    from tools.places import neighbour_land
    from tools.places import paint as pt
    own = {tuple(r["cell"]) for r in jsonl(pdir / "land.jsonl")}
    own |= {cell_of(p[0], p[1]) for r in jsonl(pdir / "paths.jsonl") for p in r.get("points") or []}
    try:
        own |= set(pt.cells_of(jsonl(pdir / "paint.jsonl")))
    except Exception:   # a bad paint row is the build's to refuse; the key still stands on the rest
        pass
    cells = land_reach(own)
    rows = neighbour_land.rows_for(pdir.name, cells, pdir.parent) if cells else []
    return neighbour_land.key(rows) if rows else ""


def key_parts(pdir: Path, world_key: str) -> dict:
    """The parts of a plan's key, each by its own hash, so a stale plan says which moved (plan_why)."""
    from tools.places.stock import plan as stockplan
    travel = travel_part(pdir.name)
    return {"world": world_key, "code": code_key(), "stock": stockplan.key(pdir.name), "people": people_part(pdir),
            "travel": hashlib.sha256(travel.encode()).hexdigest()[:16], "ground beside it": neighbour_ground_key(pdir),
            **({"kit pieces": kit} if (kit := kit_part(pdir)) else {}), KIND_PART: kind_versions(pdir)}


def plan_why(pdir: Path, shard: Path, world_key: str) -> list[str]:
    """Why a plan no longer stands: the place files the build reads that changed (plan_stale), then each part of its
    key that moved (the world records, the build code, the stock tables and sources, the travel network)."""
    why = plan_stale(pdir, shard)
    try:
        was = json.loads((shard / "keyparts.json").read_text())
    except (OSError, ValueError):
        return why + ["the plan keeps no record of its key's parts (planned before keyparts.json): one of the world "
                      "records, the build code, the stock or the travel moved"]
    now = key_parts(pdir, world_key)
    from tools.places import keycarry
    if keycarry.before(was):   # of the key scheme before: its stock and people are judged as its commit had them
        same = {"stock", "people"} if keycarry.old_parts(pdir, was["stock"]) else set()
        same |= {"travel"} if was.get("travel") == hashlib.sha256(keycarry.travel(pdir.name).encode()).hexdigest()[:16] else set()
        now = {k: v for k, v in now.items() if k not in same}
    return why + [f"its {k} moved" for k in now
                  if was.get(k) != now[k] and (k in was or k != KIND_PART)]


# set by a fast update (tooling/fast_places.sh): a place it does not name takes a plan of its files, world, stock and
# travel whatever build code made it, so a change of this file never makes the unnamed places wait on a new plan
ANY_CODE_ENV = "ARGONIA_PLACES_ANY_CODE"


def any_code() -> bool:
    return os.environ.get(ANY_CODE_ENV) == "1"


def held_code(shard: Path | None) -> str | None:
    """The build code key a plan was made under (its keyparts.json), or None."""
    try:
        return json.loads(((shard or Path("/nonexistent")) / "keyparts.json").read_text()).get("code")
    except (OSError, ValueError, AttributeError):
        return None


def key_suffix(pid: str, root: Path, no_navmesh: bool) -> str:
    """What a plan's key ends with: made without a navmesh, or without a neighbour of its walking mesh or its ground that
    was set aside, so such a plan never stands for a whole one, nor a whole one for it."""
    from tools.places import navgroup, neighbour_land, variant
    end = ":nonav" if no_navmesh else ""
    aside = variant.set_aside() - {pid}
    if not aside:
        return end
    held = os.environ.pop(variant.SET_ASIDE_ENV)
    try:
        gone = aside & {*navgroup.group(pid, root, NAV_RING), *neighbour_land.ground_group(pid, root)}
    finally:
        os.environ[variant.SET_ASIDE_ENV] = held
    return end + (f":without.{'+'.join(sorted(gone))}" if gone else "")


def membership_moved(pid: str, root: Path, shard: Path) -> bool:
    """Whether a plan was made with other neighbours set aside than are now (key_suffix)."""
    try:
        held = (shard / "key.txt").read_text()
    except OSError:
        return False
    return (held.partition(":without.")[2] or "") != key_suffix(pid, root, False).partition(":without.")[2]


class NeighbourFailed(RuntimeError):
    """The build of a place this run did not name failed: which place, and its own error in one line."""

    def __init__(self, pid: str, why: str):
        super().__init__(f"{pid}: {why}")
        self.pid, self.why = pid, why


PLAN_FAILED = "PLAN FAILED "     # `PLAN FAILED <place>: <its error>`: the line a failed plan ends with (set_aside reads it)
NEIGHBOUR_RC = 3                 # the build's exit when the place that failed is one it did not name


def crash_line(said: str) -> str:
    """The line a dotnet crash is said in, put last: its long stack pushed it out of every tail (2026-12-25)."""
    got = [x.strip() for x in said.splitlines() if "xception: " in x or x.startswith("Unhandled exception")]
    return "".join(f"\n{x[:600]}" for x in dict.fromkeys(got[:3]))


def error_line(e: BaseException) -> str:
    return " ".join(f"{type(e).__name__}: {e}".split())


def key_stands(held: str | None, pdir: Path, world_key: str, suffix: str = "", shard: Path | None = None,
               code_free: bool = False) -> str | None:
    """The plan's key now when the held key is it, or the key the same files had before the checks' own files left
    the build's (the plan stands; nothing is rebuilt for the change of key alone); None when the plan is stale."""
    if not held:
        return None
    key = place_key(pdir, world_key) + suffix
    if held == key:
        return key
    fj = (shard or OUT / "shards" / pdir.name) / "files.json"
    try:
        once = {r: x for r, x in json.loads(fj.read_text()).items() if not built_name(r)}   # keyed then, read no more
    except (OSError, ValueError):
        once = None
    made = held_code(shard)
    # a plan made under a source hash (before versions) stands by its files; under a version, only under this one
    # (code_free, the fast update: any)
    made = made if made and (code_free or not versioned(made)) else None
    for code in dict.fromkeys((None, *LEGACY_CODE_KEYS, *([made] if made else []))):
        for legacy in (False, True):
            for o in ((None, once) if once and not legacy else (None,)):
                if (code or legacy or o) and held == place_key(pdir, world_key, legacy, code, o) + suffix:
                    return key
    from tools.places import neighbour_land
    whole = neighbour_land.ground_key_whole(pdir.name, pdir.parent)
    if whole and held == place_key(pdir, world_key, ground=whole) + suffix:   # of before the ground's key was cut to what is near
        return key
    from tools.places import keycarry
    was = _read_json((shard or OUT / "shards" / pdir.name) / "keyparts.json") or {}
    if keycarry.before(was) and (parts := keycarry.old_parts(pdir, was["stock"])):
        for code in dict.fromkeys((None, *([made] if made else []))):
            if held == place_key(pdir, world_key, False, code, once or None, parts) + suffix:
                return key
    return None


# the place's files no build step reads: the time log, the promise list (the checks read it: checked_files), the
# owner's saves and notes (edits/), prose; and its form ids, which the build writes. The quest states are read: an
# enable parent no state names is dropped (plan_spaces)
NOT_BUILT = {"timelog.jsonl", "promises.jsonl", "formids.json", "rulings.jsonl", "walk-faults.jsonl", "quests.jsonl",
             "posts.json", "runner.json", "talk-seen.jsonl", "localmap.json", "outdoors.json"}   # rulings.jsonl: read by the checks, never built; walk-faults.jsonl: the in-game walk's fault rows (tools/ingame/faults.py)


# folders of a place no build step reads: the owner's and the agents' saves, kept beside the rows they made, and the
# outdoor spaces' descriptions the placing works from (its rows are in spaces/)
NOT_BUILT_DIRS = {"edits", "agent-edits", "outdoors"}


def formids_part(name: str) -> bool:
    from tools.places import formids
    return formids.is_part(name)
CHECKED_TOO = ("promises.jsonl", "quests.jsonl", "footing_owed.jsonl", "owners_owed.jsonl", "takeable_owed.jsonl",
               "kitsigns_owed.jsonl", "stock_owed.jsonl", "kit_services.json")
# files the build once read into its key and reads no more: a plan keyed with them still stands (key_stands);
# quests.jsonl is the quest spots (the quest plugin places them; the checks read them), posts.json the proving
# ground's station posts (tools/questform/provingground/stations.py reads them)
ONCE_BUILT = ("quests.jsonl", "posts.json")
# files of a place folder only the checks read, each with the checks that read it: a change to one reruns those checks
# on the built plugin (check.recheck), never a build; a list of owed findings (`*_owed.json[l]`) is never built: a
# draft-check row's is read by the draft check alone, a built check's (check.OWED_LISTS) reruns that check
CHECK_READS = {"promises.jsonl": ("promises",), "quests.jsonl": ("promises",), "footing_owed.jsonl": ("footing",),
               "owners_owed.jsonl": ("owners",), "takeable_owed.jsonl": ("takeable",), "talk": ("services",),
               "kitsigns_owed.jsonl": ("kitsigns",), "stock_owed.jsonl": ("stock",), "kit_services.json": ("kitsigns",),
               # the sources the plan reads only in part (its key holds that part): the checks that open them whole, as
               # their recorded reads name them (check_reads; measured 2026-12-24 on every built check of the machine)
               "@people-source": ("faces", "promises", "stock", "streets"), "@stock-source": ("stock", "streets")}
CHECK_ONLY_SUFFIX = ("_owed.json", "_owed.jsonl")


def built_name(rel: str) -> bool:
    """Whether the build reads this file of a place folder (its path inside the folder)."""
    parts = Path(rel).parts
    name = parts[-1]
    return not (name in NOT_BUILT or name.startswith("timelog") or formids_part(name) or NOT_BUILT_DIRS & set(parts[:-1])
                or name.endswith((".md", ".sh")) or name.endswith(CHECK_ONLY_SUFFIX))


def built_files(pdir: Path, legacy: bool = False) -> dict[str, str]:
    """{path in the place folder: sha256} of every place file the build reads, by content (never by time); `legacy`:
    with the checks' own files too, as plans were keyed before (key_stands)."""
    out = {}
    for p in sorted(pdir.rglob("*")):
        rel = str(p.relative_to(pdir))
        if p.is_file() and (built_name(rel) or (legacy and (p.name.endswith(CHECK_ONLY_SUFFIX) or rel in ONCE_BUILT))):
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    # the stock a hearing changes, read from the place's scenes (tools/places/stock/hearing_stock.py): only where there is any
    from tools.places.stock import hearing_stock
    if pdir.parent.name == "places" and (h := hearing_stock.digest(pdir.name, pdir.parents[2])):
        out[hearing_stock.BUILT_NAME] = h
    return out


def plan_stale(pdir: Path, shard: Path) -> list[str]:
    """Why a built plan no longer stands for the place files, by content: each file the build reads that was added,
    has gone or changed since the plan (its files.json); nothing when current. File times never count."""
    fj = shard / "files.json"
    if not (shard / "plan.json").exists():
        return ["no plan of the build"]
    if not fj.exists():
        return ["the plan carries no list of the files it read (planned before lists): build once"]
    was, now = {f: h for f, h in json.loads(fj.read_text()).items() if built_name(f)}, built_files(pdir)
    return [f"{f}: {'added' if f not in was else 'gone' if f not in now else 'changed'}"
            for f in sorted(set(was) | set(now)) if was.get(f) != now.get(f)]


def checked_files(pdir: Path) -> dict[str, str]:
    """built_files and the files only the checks read: what a built check stands on, by content."""
    out = built_files(pdir)
    for n in CHECKED_TOO:
        if (pdir / n).is_file():
            out[n] = hashlib.sha256((pdir / n).read_bytes()).hexdigest()
    # the place's talk files: the services check reads each trader's own hours line (said_hours_problems)
    talk = pdir.parent.parent / "story" / "talk" / pdir.name
    if talk.is_dir():
        h = hashlib.sha256()
        for f in sorted(talk.glob("*.tsv")):
            h.update(f.name.encode() + b"\0" + f.read_bytes())
        out["talk"] = h.hexdigest()
    if pdir.parent.name == "places":
        out.update(source_rows(pdir))
    return out


def source_rows(pdir: Path) -> dict[str, str]:
    """The place's people and stock sources as its checks read them, whole: its people source; its stock source with the
    scale it is judged on and its own unique things. A row for each source it has (CHECK_READS)."""
    nw, pid = pdir.parent.parent, pdir.name.split("@")[0]
    out = {}
    people, stock = nw / "sources/people" / f"{pid}.json", nw / "sources/stock/places" / f"{pid}.json"
    if people.is_file():
        out["@people-source"] = sha256(people)
    if stock.is_file():
        h = hashlib.sha256(stock.read_bytes())
        scale = nw / "sources/stock/scale.json"
        h.update(scale.read_bytes() if scale.exists() else b"")
        uniq = nw / "story/data/db/unique_item.jsonl"
        own = [r for r in (jsonl(uniq) if uniq.exists() else []) if r.get("place_id") == pid]
        h.update(json.dumps(own, sort_keys=True).encode())
        out["@stock-source"] = h.hexdigest()
    return out


def sources() -> dict:
    """Every declared source, mined ones included (sources.jsonl's hand-written rows win on a shared id)."""
    from tools.places.extract import load_sources
    return load_sources()


def resolve_copy(copy_of: str) -> tuple[str, str]:
    """`<source_id>/<cell edid>` -> (plugin file, cell edid). A source id names its plugins in sources.jsonl; a prefix
    that is itself a plugin file name is taken as that plugin (fixtures)."""
    src, cell = copy_of.split("/", 1)
    if src.lower().endswith((".esm", ".esp", ".esl")):
        return src, cell
    row = sources().get(src)
    if not row:
        raise SystemExit(f"copy_of {copy_of}: source {src} is not in newworld/places/sources.jsonl or sources_mined.jsonl")
    bdir = OUT / "bundles" / f"src.{src}"
    sj = bdir / "spaces" / cell / "space.json"
    own = row["plugins"] + row.get("extra_refs_plugins", [])
    if sj.exists():  # the extractor's own record of where the cell is (its key, in whichever plugin of the source)
        b = json.loads(sj.read_text())
        bj = bdir / "bundle.json"
        order = (json.loads(bj.read_text()).get("plugins") if bj.exists() else None) or own
        return "|".join(cell_holders(list(dict.fromkeys(order + [b["plugin"]] + own)), b["key"])), b["key"]
    return "|".join(own), cell


def cell_holders(order: list[str], key: str) -> list[str]:
    """The plugins of a source's load order (the extractor's: masters first) that can hold the record `key`: the plugin
    it originates in and every plugin mastering that one, in load order, so the last that holds it wins (a cell BM&V
    overrides from Dawnguard.esm is Dawnguard's refs with BM&V's changes over them, never BM&V's alone)."""
    origin = key.split(":", 1)[0].lower()
    out = []
    for p in order:
        try:
            masters = {m.lower() for m in source_names(p)[:-1]}
        except SystemExit:
            continue  # a plugin not on this machine holds nothing we can read
        if p.lower() == origin or origin in masters:
            out.append(p)
    return out


# ---- world facts ----------------------------------------------------------------------------------------------------

_SHA: dict = {}


def file_sha(p: Path) -> str:
    """sha256 of a file, kept for the run by its path, size and time."""
    st = p.stat()
    k = (str(p), st.st_size, st.st_mtime_ns)
    if k not in _SHA:
        _SHA[k] = sha256(p)
    return _SHA[k]


def tool_cache(kind: str, key_parts: list) -> Path:
    """Where a dotnet tool's answer is kept: out/places/cache/<kind>/<key>.json, the key over what the answer is a
    function of (the asked, the files read by their sha256, the tool's own bytes)."""
    h = hashlib.sha256(json.dumps(key_parts, sort_keys=True).encode())
    if not TOOL.exists():   # a fresh worktree has not built it yet: the key is over its bytes, so build it first
        build_tool()
    h.update(file_sha(TOOL).encode())
    return Path(os.environ.get("ARGONIA_PLACES_CACHE") or OUT / "cache") / kind / f"{h.hexdigest()[:32]}.json"


TOOL_CACHE_KEEP = 32   # answers kept per kind: the newest; older ones go as a new one is kept


def kept_answer(src: Path, kept: Path, keep: int | None = None) -> None:
    """Move a tool's answer into its place in the cache, and let the oldest of its kind go."""
    kept.parent.mkdir(parents=True, exist_ok=True)
    os.replace(src, kept)
    aged = []
    for f in kept.parent.glob("*.json"):
        with contextlib.suppress(FileNotFoundError):   # another build or the tidying let it go since the listing
            aged.append((f.stat().st_mtime, f))
    for _, f in sorted(aged)[:-(keep or TOOL_CACHE_KEEP)]:
        f.unlink(missing_ok=True)


def world_facts(cells: set, tmp: Path) -> dict:
    """The world's records for these cells (`tool world`): kept by the cells, the world file's sha256 and the tool."""
    asked = sorted([list(c) for c in cells])
    kept = tool_cache("world_facts", [asked, file_sha(WORLD_ESM)])
    if kept.exists():
        w = json.loads(kept.read_text())
    else:
        req = tmp / "world_req.json"
        out = tmp / "world.json"
        atomic_json(req, {"cells": asked})
        tool("world", str(WORLD_ESM), str(req), str(out))
        w = json.loads(out.read_text())
        req.unlink()
        kept_answer(out, kept)
    w["by_cell"] = {(c["x"], c["y"]): c for c in w["cells"]}
    return w


def cell_steps(c: dict) -> np.ndarray:
    from tools.newworld.world import quantize
    d = np.frombuffer(base64.b64decode(c["deltas"]), np.int8).reshape(VERTS, VERTS)
    return quantize.decode(float(c["offset"]), d)  # [y from south, x]


# ---- land -----------------------------------------------------------------------------------------------------------

def summed_land(rows: list[dict]) -> dict[tuple[int, int], dict[tuple[int, int], float]]:
    """{cell: {(row, col): dz}} with the rows' changes to one vertex of one cell added (the carried ground and the sap
    hollow dug on it), as seat.Ground.apply_patches applies them: the build and its land check both read this."""
    out: dict = {}
    for r in rows:
        c = out.setdefault((int(r["cell"][0]), int(r["cell"][1])), {})
        for row, col, dz in r["verts"]:
            c[(int(row), int(col))] = c.get((int(row), int(col)), 0.0) + float(dz)
    return out


def plan_land(rows: list[dict], facts: dict, others: list[dict] | None = None,
              also=()) -> tuple[list[dict], dict, set]:
    """Land patches -> LAND overrides: heights (VHGT) and normals (VNML) of every cell whose heights or normals the
    patches change. Returns (overrides, patched global vertex steps {(gx, gy): steps}, changed cells).

    `others`: the other places' land rows near these (neighbour_land.rows_for). A LAND override is a whole cell, and
    the plugin holds one per cell, the last place written winning; so every place that writes a cell writes the
    heights of every place's rows in it, and the cells agree whichever is written last. A vertex both patch keeps
    this place's height. `also`: cells this place overrides for another reason (its paths repaint them): each comes
    back with the heights every place's rows give it where those differ from the world's."""
    from tools.newworld.world import land as nwland, quantize
    also = {(int(c[0]), int(c[1])) for c in also}
    if not rows and not (also and others):
        return [], {}, set()
    target: dict[tuple[int, int], int] = {}
    for (cx, cy), d in summed_land(rows).items():
        base = cell_steps(facts["by_cell"][(cx, cy)])
        for (row, col), dz in d.items():
            gx, gy = cx * 32 + col, cy * 32 + row  # global vertex index: x east, y north
            v = int(round(base[row, col] + dz / 8.0))
            if target.get((gx, gy), v) != v:
                problem(f"land.jsonl: vertex {gx},{gy} patched to two heights")
                continue
            target[(gx, gy)] = v
    xs = [k[0] for k in target] + [c[0] * 32 + e for c in also for e in (0, 32)]
    ys = [k[1] for k in target] + [c[1] * 32 + e for c in also for e in (0, 32)]
    # window: the cells the patched vertices touch, plus a ring for the normals
    c0x, c1x = (min(xs) - 1) // 32 - 1, max(xs) // 32 + 1
    c0y, c1y = (min(ys) - 1) // 32 - 1, max(ys) // 32 + 1
    nx, ny = (c1x - c0x + 1) * 32 + 1, (c1y - c0y + 1) * 32 + 1
    win = np.full((ny, nx), np.nan)  # [y from south, x]
    for cx in range(c0x, c1x + 1):
        for cy in range(c0y, c1y + 1):
            c = facts["by_cell"].get((cx, cy))
            if c is None or c.get("deltas") is None:
                continue
            ox, oy = (cx - c0x) * 32, (cy - c0y) * 32
            win[oy:oy + VERTS, ox:ox + VERTS] = cell_steps(c)
    world = np.nan_to_num(win, nan=0.0)
    before = world.copy()
    for (cx, cy), d in summed_land(others or []).items():
        c = facts["by_cell"].get((cx, cy))
        if c is None or c.get("deltas") is None:
            continue
        base = cell_steps(c)
        for (row, col), dz in d.items():
            gx, gy = cx * 32 + col, cy * 32 + row
            wy, wx = gy - c0y * 32, gx - c0x * 32
            if (gx, gy) not in target and 0 <= wy < ny and 0 <= wx < nx:
                before[wy, wx] = int(round(base[row, col] + dz / 8.0))
    after = before.copy()
    for (gx, gy), v in target.items():
        after[gy - c0y * 32, gx - c0x * 32] = v
    # normals as the world computes them (land.normals: row 0 north)
    nw = nwland.normals(world[::-1].astype(np.int64))[::-1]
    nb = nwland.normals(before[::-1].astype(np.int64))[::-1]
    na = nwland.normals(after[::-1].astype(np.int64))[::-1]
    out, changed = [], set()
    for cx in range(c0x + 1, c1x):
        for cy in range(c0y + 1, c1y):
            ox, oy = (cx - c0x) * 32, (cy - c0y) * 32
            sl = (slice(oy, oy + VERTS), slice(ox, ox + VERTS))
            ours = not (np.array_equal(before[sl], after[sl]) and np.array_equal(nb[sl], na[sl]))
            theirs = (cx, cy) in also and not (np.array_equal(world[sl], after[sl]) and np.array_equal(nw[sl], na[sl]))
            if not ours and not theirs:
                continue
            c = facts["by_cell"].get((cx, cy))
            if c is None or c.get("land") is None:
                if ours:
                    problem(f"land patch reaches cell {cx},{cy}, which has no LAND in the world")
                continue
            offset, d = quantize.encode(after[sl].astype(np.int64))
            out.append({"x": cx, "y": cy, "land": c["land"], "heights": {
                "offset": offset, "deltas": base64.b64encode(d.tobytes()).decode(),
                "normals": base64.b64encode(np.ascontiguousarray(na[sl]).astype(np.int8).tobytes()).decode()}})
            if ours:
                changed.add((cx, cy))
    return out, target, changed


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / L, 0, 1) if L else 0.0
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _world_quadrant(layers: list[dict], q: int) -> dict[str, np.ndarray]:
    """One quadrant of a world LAND (facts layers) -> its composite weight per land texture key at the 289 vertices,
    stacked as the engine stacks them (base 1, each alpha layer replaces (1 - o) of what is under it)."""
    mine = [x for x in layers if x["quadrant"] == q]
    base = [x for x in mine if x.get("alpha") is None]
    alphas = sorted((x for x in mine if x.get("alpha") is not None), key=lambda x: x["layer"])
    w: dict[str, np.ndarray] = {}
    if base:
        w[base[0]["texture"]] = np.ones(289)
    for a in alphas:
        o = np.zeros(289)
        for pos, op in a["alpha"]:
            if pos < 289:
                o[int(pos)] = op
        for k in w:
            w[k] = w[k] * (1 - o)
        w[a["texture"]] = w.get(a["texture"], np.zeros(289)) + o
    return w


_LC = None


def _landcover():
    """The world's landcover legend and region raster (where a place path finds its ground province)."""
    global _LC
    if _LC is None:
        from tools.newworld.world import texture as tx
        legend = json.loads((tx.LC / "legend.json").read_text())
        _LC = (legend, np.load(tx.LC / "region.npy", mmap_mode="r"))
    return _LC


def path_road_set(x: float, y: float) -> tuple[str, str, str]:
    """The road set (two track materials and the verge, texture.py ids) of the ground province at a world point."""
    from tools.newworld.world import roadpaint as rp, texture as tx
    legend, region = _landcover()
    ox, oy = legend["origin_world"]
    r = int(np.clip(round((oy - y) / legend["sample_units"]), 0, region.shape[0] - 1))
    c = int(np.clip(round((x - ox) / legend["sample_units"]), 0, region.shape[1] - 1))
    prov = int(tx.province_of(legend["regions"])[int(region[r, c])])
    return rp.ROAD_SETS[tx.PROVINCES[tx.PROV[prov - 1]]["road"] if prov else tx.DEFAULT_ROAD]


def path_textures(p: dict) -> tuple[str, ...]:
    """The land textures a path's row lays: the key it names, else the world's texture ids of its style (track, track,
    verge) with the road set of the ground at its middle; none for a trodden line."""
    style = str(p.get("style") or p.get("kind") or "path")
    if style == "trodden":
        return ()
    if ":" in style:
        return (style,) * 3
    if style in PATH_STYLE_LTEX:
        return (PATH_STYLE_LTEX[style],) * 3
    mid = p["points"][len(p["points"]) // 2]
    return path_road_set(float(mid[0]), float(mid[1]))


def plan_paths(paths: list[dict], facts: dict, walked: set | None = None,
               paint_rows: list[dict] | None = None,
               zero: set | None = None, others: list[dict] | None = None, pid: str = "",
               also=()) -> dict[tuple[int, int], list[dict]]:
    """Paths -> the land textures of every quadrant they reach, painted by the world's road rule
    (tools/newworld/world/roadpaint.py, which the studio's path_paint.js follows): from the path's edge (its half width)
    its straight ramp (full on the path, 0 by 8.55 m out for a road or a street, 6.8 m for a path, a dirt track or a
    boardwalk ashore), the path holding the whole of every vertex of its walked corridor (its half width plus a grass
    blade's reach, roadpatch.GRASS_REACH_M), so no grass grows close enough to stand over it; the track core (the two track materials of the ground province's road set, varying along it as
    the world's roads do) falls away over 6.5 m and the verge holds the rest. A style naming one land texture (`mud`, `sand`, `stone`,
    `skirt`) or a land texture key the owner picked paints that texture alone, on the same ramp; `trodden` paints
    nothing (a walk over ground that already reads as walked: the world's own ground is not repainted to tidy it). Each reached quadrant
    is repainted whole: the world's composite there, the path blended over it, at most six textures kept (the path's
    first, then the heaviest), as a base and alpha layers that replace the world's in that quadrant. A texture a
    quadrant cannot keep fades to nothing over PATH_SEAM_FADE vertices toward it, in it and in its neighbours (which
    are then repainted too, with what the world paints there), so every vertex two quadrants share reads the same
    from both, repainted or not. -> {cell: [{quadrant, base, layers: [{texture, alpha}], paths, dropped}]}.
    `walked`, when given, is filled with the cells the paths themselves cross (a vertex within PATH_WALK_REACH of a
    path's edge): the cells whose navmesh a path changes. Paint reaches further and changes no navmesh.
    `paint_rows` (the place's paint.jsonl, tools/places/paint.py) are laid over the world and the paths in the cells they
    reach: each texture's painted weight added, everything under it times (1 - the paint's total); the painted textures
    are kept like a path's, and a painted texture a quadrant still cannot keep is a problem.
    `zero` (walkclear.zero_vertices: every land vertex of a triangle a walk's corridor or a trodden area touches, as
    global vertex indices) carries no grass-bearing texture at all: the engine grows a grassy texture's grass at full
    density at any opacity above 0. Every quadrant holding one is repainted; there each grassy texture's weight goes
    to its grassless twin (the world's ANW_Ground_<id>~nograss, the same look with no grass), and what a quadrant
    cannot keep of a twin to the grassless textures it keeps; such a quadrant's base is grassless.

    `others` (neighbour_land.ground_rows: [{place, paths, paint, zero}]): the places whose ground meets this one's.
    The plugin holds one LAND a cell, the last place written winning, so every one of them lays all their paths and
    paint, in one order (by place name: each place's strokes and erasers among themselves, its result over the
    places' before it), and a cell reads the same whichever is written last. What comes back is then the cells this
    place (`pid`) writes: those its own paths, paint or zero set reach and the ring round them, and `also` (the cells
    whose heights it overrides)."""
    from tools.newworld.world import roadpaint as rp, texture as tx
    from tools.newworld.world import groundtex as gtx
    from tools.newworld.world.roadpatch import GRASS_REACH_M
    ltex = {t["edid"]: t["fk"] for t in facts["ltex"]}
    edid_of = {t["fk"]: t["edid"] for t in facts["ltex"] if t.get("edid")}
    world_keys = set(ltex.values())
    from tools.newworld.world.roadpatch import TWIN
    twin_of = {fk: ltex[e.split("~")[0] + TWIN] for fk, e in edid_of.items() if e.split("~")[0] + TWIN in ltex}
    zero = zero or set()
    own_zero = zero
    members = sorted([{"place": pid, "paths": paths, "paint": paint_rows or []}, *(others or [])], key=lambda m: m["place"])
    for m in others or []:
        zero = zero | m["zero"]
    if all("grass" in t for t in facts["ltex"]):
        grassy = {t["edid"] for t in facts["ltex"] if t["grass"]}
        road_edids = {e for e in ltex if e and e.startswith(gtx.PREFIX) and e[len(gtx.PREFIX):].split("~")[0] in set(rp.ROAD_MATERIALS)}
    else:   # world facts read before they carried each texture's grass: the world's palette says it
        grassy, road_edids = gtx.material_roles()

    def mat(mid: str) -> str | None:
        # the world names a ground material's land texture ANW_Ground_<id> (NewWorld.cs): the whole id, so `verge` is
        # never `clay_verge`
        return next((fk for e, fk in ltex.items() if e and e.lower() == (WORLD_LTEX_PREFIX + mid).lower()), None)

    specs = []
    for p, own in [(p, m["place"] == pid) for m in members for p in m["paths"]]:
        style = str(p.get("style") or p.get("kind") or "path")
        if style == "trodden":   # a walked line over ground that already reads as walked: routed, never painted
            if walked is not None and own:
                r = float(p.get("width", 256)) / 2 + PATH_WALK_REACH
                for q in p["points"]:
                    for dx in (-r, 0.0, r):
                        for dy in (-r, 0.0, r):
                            walked.add(cell_of(q[0] + dx, q[1] + dy))
            continue
        if ":" in style:
            # a land texture named by its key (the ground the owner picked in the studio): the world's own, or one of
            # a plugin the place layer masters (the source place's road texture)
            if style not in world_keys and split_key(style)[0] not in PLACE_MASTERS:
                problem(f"path {p['id']}: land texture {style} is in no plugin the place layer loads")
                continue
            keys = path_textures(p)
        else:
            want = path_textures(p)
            keys = tuple(mat(w) for w in want)
            if None in keys:
                problem(f"path {p['id']}: no world land texture for style {style!r} ({', '.join(want)})")
                continue
        specs.append((p, style, keys, lanes.scale_of(style), own))
    from tools.places import paint as pt
    painted = pt.over([m["paint"] for m in members])
    mine_cells = {tuple(c) for c in also} | set(pt.plan(paint_rows or []) if others else ())
    paint_keys = {k for _, W in painted.values() for k in W}
    for k in sorted(paint_keys):
        if k not in world_keys and split_key(k)[0] not in PLACE_MASTERS:
            problem(f"paint: land texture {k} is in no plugin the place layer loads")
    if not specs and not painted and not zero:
        return {}
    # per cell vertex: the path with the strongest pull there, and its materials' weights
    best: dict[tuple[int, int], dict] = {}
    for p, style, keys, scale, own in specs:
        pts = np.asarray([q[:2] for q in p["points"]], float)
        half = float(p.get("width", 256)) / 2
        reach = half + rp.reach_m(scale) / rp.M_PER_UNIT
        lo, hi = pts.min(axis=0) - reach, pts.max(axis=0) + reach
        for cx in range(cell_of(*lo)[0], cell_of(*hi)[0] + 1):
            for cy in range(cell_of(*lo)[1], cell_of(*hi)[1] + 1):
                gx = cx * CELL + np.arange(VERTS) * QUAD
                gy = cy * CELL + np.arange(VERTS) * QUAD
                X, Y = np.meshgrid(gx, gy)  # [y from the south, x]
                d = np.full(X.shape, np.inf)
                for a, b in zip(pts[:-1], pts[1:]):
                    d = np.minimum(d, seg_dist(X, Y, a[0], a[1], b[0], b[1]))
                e = (d - half) * rp.M_PER_UNIT
                mix = tx.road_mix(np.floor(-Y / QUAD + 0.5).astype(np.int64), np.floor(X / QUAD + 0.5).astype(np.int64))
                pull, wa, wb, wv = rp.road_weights(e, scale, mix)
                # the walked corridor (the half width plus a grass blade's reach) is the path's whole: the ground under
                # it grows no grass to stand over the path (the studio's path_paint.js does the same)
                whole = (e <= GRASS_REACH_M) & (pull > 1e-3)
                if whole.any():   # the rest of the vertex to the path's verge
                    wv = np.where(whole, wv + (1.0 - pull), wv)
                    pull = np.where(whole, 1.0, pull)
                on = d - half < PATH_WALK_REACH
                if style == "boardwalk":
                    # a boardwalk's line is walked on its decks: only where it comes ashore is it a path on the ground
                    c = facts.get("by_cell", {}).get((cx, cy)) or {}
                    w = c.get("water")
                    if c.get("deltas") and w is not None and abs(w) < 1e8:
                        from tools.newworld.world.units import VHGT_STEP_UNITS
                        wet = cell_steps(c) * VHGT_STEP_UNITS < w - 8
                        pull, wa, wb, wv = (np.where(wet, 0.0, v) for v in (pull, wa, wb, wv))
                        on = on & ~wet
                if walked is not None and own and on.any():
                    walked.add((cx, cy))
                if not (pull > 1e-3).any():
                    continue
                if own:
                    mine_cells.add((cx, cy))
                cur = best.setdefault((cx, cy), {"pull": np.zeros((VERTS, VERTS)), "w": {}, "paths": set()})
                cur["corr"] = cur.get("corr", np.zeros((VERTS, VERTS), bool)) | whole
                take = pull > cur["pull"]
                if not take.any():
                    continue
                cur["paths"].add(p["id"])
                cur["pull"] = np.where(take, pull, cur["pull"])
                for k in list(cur["w"]):
                    cur["w"][k] = np.where(take, 0.0, cur["w"][k])
                for k, v in zip(keys, (wa, wb, wv)):
                    cur["w"][k] = cur["w"].get(k, np.zeros((VERTS, VERTS))) + np.where(take, v, 0.0)
    # the paint over the paths: everything under it times (1 - its total), its textures' weights added
    for c, (Pp, Wp) in painted.items():
        cur = best.setdefault(c, {"pull": np.zeros((VERTS, VERTS)), "w": {}, "paths": set()})
        cur["paths"].add("paint")
        for k in list(cur["w"]):
            cur["w"][k] = cur["w"][k] * (1 - Pp)
        for k, v in Wp.items():
            cur["w"][k] = cur["w"].get(k, np.zeros((VERTS, VERTS))) + v
        cur["pull"] = cur["pull"] * (1 - Pp) + Pp
    spec_keys = {k for _, _, keys, _, _ in specs for k in keys}
    # which textures rank as a path's: the one thing of a far row that reaches every quadrant of the group, so the key
    # of a place's ground holds them (neighbour_land.ground_textures)
    path_keys = spec_keys | paint_keys
    by_cell = facts.get("by_cell", {})

    def world_quadrant(gq):
        """A quadrant by its place on the world's quadrant lattice (2 cx + qx, 2 cy + qy) -> (cell, quadrant number,
        its world composite or None when the world has no land texture layers there)."""
        c, q = (gq[0] // 2, gq[1] // 2), (gq[1] % 2) * 2 + gq[0] % 2
        layers = (by_cell.get(c) or {}).get("layers")
        return c, q, (_world_quadrant(layers, q) if layers else None)

    def zmask(gq) -> np.ndarray:
        """[289] the quadrant's vertices in the zero set."""
        m = np.zeros((17, 17), bool)
        for y in range(17):
            for x in range(17):
                m[y, x] = (gq[0] * 16 + x, gq[1] * 16 + y) in zero
        return m.ravel()

    def to_twins(w: dict, gq) -> dict:
        """The quadrant's weights with each grassy texture's weight on the zero set moved to its grassless twin."""
        z = zmask(gq)
        if not z.any():
            return w
        w = dict(w)
        for k in list(w):
            if edid_of.get(k, k) in grassy and k in twin_of and (w[k][z] > 0).any():
                t = twin_of[k]
                w[t] = w.get(t, np.zeros(289)) + np.where(z, w[k], 0.0)
                w[k] = np.where(z, 0.0, w[k])
        return w

    # every quadrant a path reaches: the world's composite with the path over it, and the six textures it keeps (the
    # path's first, then what was brushed there, then the heaviest)
    quads: dict[tuple[int, int], dict] = {}
    for c, cur in best.items():
        for q, (y0, x0) in enumerate(((0, 0), (0, 16), (16, 0), (16, 16))):  # BL, BR, TL, TR
            pull = cur["pull"][y0:y0 + 17, x0:x0 + 17].ravel()
            if not (pull > 1e-3).any():
                continue
            gq = (2 * c[0] + x0 // 16, 2 * c[1] + y0 // 16)
            world = world_quadrant(gq)[2]
            if world is None:
                problem(f"path reaches cell {c} quadrant {q}, which has no world land texture layers")
                continue
            w = {k: v * (1 - pull) for k, v in world.items()}
            for k, v in cur["w"].items():
                w[k] = w.get(k, np.zeros(289)) + v[y0:y0 + 17, x0:x0 + 17].ravel()
            w = to_twins(w, gq)
            tot = {k: float(v.sum()) for k, v in w.items() if v.max() > 1e-4}
            # kept first: the heaviest texture at each corner (every quadrant round a corner reads the same weights
            # there, so they always keep one texture in common), then the path's, then the heaviest
            names = sorted(tot)
            corners = [max(names, key=lambda k: round(float(w[k][i]), 4)) for i in (0, 16, 272, 288)]
            brushed = (painted.get(c) or (None, {}))[1]
            # a path's textures and what was brushed in this quadrant, by weight: a painted texture ranks so only where
            # it was brushed here, never because it was brushed somewhere else in the place (a grassless twin painted
            # under one deck would otherwise outrank every world texture of that name in every quadrant)
            here = {k for k in brushed if float(brushed[k][y0:y0 + 17, x0:x0 + 17].max()) > 0.25}
            mine = sorted((k for k in tot if (k in spec_keys or k in here) and tot[k] > 0.5), key=lambda k: -tot[k])
            rest = sorted(tot, key=lambda k: -tot[k])
            # then what was brushed here (the owner's and the agents' paint) before the world's own ground
            mine_paint = sorted((k for k in tot if k in brushed and float(brushed[k][y0:y0 + 17, x0:x0 + 17].max()) > 0.25),
                                key=lambda k: -tot[k])
            # then the grassless twins the zero set took (the grass's look kept beside the walk), by weight
            twins_here = sorted((k for k in tot if k in twin_of.values()), key=lambda k: -tot[k])
            keep = list(dict.fromkeys(corners + mine + mine_paint + twins_here + rest))[:tx.MAXL]
            gone = [k for k in tot if k not in keep]
            # lost: a texture brushed in this quadrant and dropped here (the world's own texture under the paint,
            # though brushed in another cell, is the world's to drop like any path's)
            lost = [k for k in gone if k in brushed
                    and float(brushed[k][y0:y0 + 17, x0:x0 + 17].max()) > 0.25]
            if lost:
                held = ", ".join(f"{k} {tot[k] / 289:.2f}" for k in keep)
                problem(f"paint: cell {c} quadrant {q} cannot keep painted {', '.join(lost)} (six land textures a "
                        f"quadrant; it keeps {held}, by mean weight): paint fewer textures there")
            quads[gq] = {"cell": c, "quadrant": q, "w": w, "keep": keep, "gone": set(gone), "paths": sorted(cur["paths"]),
                         "dropped": float(np.max(sum(w[k] for k in gone))) if gone else 0.0}
    # a quadrant that could not keep a texture: its neighbours are repainted too (with what the world paints there),
    # so the texture can fade out toward it from both sides and every shared vertex still reads the same
    ring = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))
    for gq, Q in list(quads.items()):
        if not Q["dropped"]:
            continue
        for dx, dy in ring:
            n = (gq[0] + dx, gq[1] + dy)
            if n in quads:
                continue
            c, q, world = world_quadrant(n)
            if world is None:
                continue
            world = to_twins(world, n)
            keep = sorted((k for k in world if world[k].max() > 1e-4), key=lambda k: -float(world[k].sum()))[:tx.MAXL]
            quads[n] = {"cell": c, "quadrant": q, "w": world, "keep": keep, "gone": set(), "paths": [], "dropped": 0.0}
    # every quadrant holding a vertex of the zero set is repainted, with what the world paints there
    for gq in sorted({(x // 16 - ox, y // 16 - oy) for x, y in zero
                      for ox in ((0, 1) if x % 16 == 0 else (0,)) for oy in ((0, 1) if y % 16 == 0 else (0,))}):
        if gq in quads:
            continue
        c, q, world = world_quadrant(gq)
        if world is None:
            continue
        w = to_twins(world, gq)
        keep = sorted((k for k in w if w[k].max() > 1e-4), key=lambda k: -float(w[k].sum()))[:tx.MAXL]
        quads[gq] = {"cell": c, "quadrant": q, "w": w, "keep": keep, "gone": set(), "paths": [], "dropped": 0.0}
    # every lattice corner keeps one texture all its quadrants keep: each quadrant reads the world through its own
    # layers, so their corner picks can differ; where they share none, the heaviest there over them all is kept by each
    forced: dict[tuple[int, int], set] = {}
    for gq in sorted(quads):
        for cx_, cy_ in ((0, 0), (1, 0), (0, 1), (1, 1)):
            v = (gq[0] + cx_, gq[1] + cy_)
            touch = [(n, quads[n]) for n in ((v[0] - 1, v[1] - 1), (v[0], v[1] - 1), (v[0] - 1, v[1]), v) if n in quads]
            if set.intersection(*(set(Q["keep"]) for _, Q in touch)):
                continue
            idx = {n: (v[0] - n[0]) * 16 + (v[1] - n[1]) * 272 for n, _ in touch}
            score: dict = {}
            for n, Q in touch:
                for k, a in Q["w"].items():
                    score[k] = score.get(k, 0.0) + float(a[idx[n]])
            pick = max(sorted(score), key=lambda k: score[k])
            for n, Q in touch:
                if pick in Q["keep"]:
                    continue
                fixed = forced.setdefault(n, set())
                if len(Q["keep"]) >= tx.MAXL:
                    out_k = next(k for k in reversed(Q["keep"]) if k not in fixed)
                    Q["keep"].remove(out_k)
                    Q["gone"].add(out_k)
                Q["keep"].append(pick)
                Q["gone"].discard(pick)
                fixed.add(pick)
    # a quadrant of the zero set keeping no grassless texture: its lightest grass-bearing texture is its grassless twin
    # outright, over the whole quadrant (the look unchanged, only the grass gone), so the zero set has a taker
    for gq, Q in quads.items():
        if not zmask(gq).any() or any(edid_of.get(k, k) not in grassy for k in Q["keep"]):
            continue
        swap = sorted((k for k in Q["keep"] if k in twin_of and twin_of[k] not in Q["keep"]),
                      key=lambda k: float(Q["w"][k].sum()))
        if not swap:
            continue
        k, t = swap[0], twin_of[swap[0]]
        Q["w"] = dict(Q["w"])
        Q["w"][t] = Q["w"].get(t, np.zeros(289)) + Q["w"].pop(k)
        Q["keep"] = [t if x == k else x for x in Q["keep"]]
    # a zero-set vertex two or four quadrants share takes only what they all keep: they all keep one grassless texture
    for x, y in sorted(zero):
        touch = [n for n in {(x // 16 - ox, y // 16 - oy) for ox in ((0, 1) if x % 16 == 0 else (0,))
                             for oy in ((0, 1) if y % 16 == 0 else (0,))} if n in quads]
        if len(touch) < 2:
            continue
        common = set.intersection(*(set(quads[n]["keep"]) for n in touch))
        if any(edid_of.get(k, k) not in grassy for k in common):
            continue
        score: dict = {}
        for n in touch:
            i = (x - n[0] * 16) + (y - n[1] * 16) * 17
            for k in quads[n]["keep"]:
                if edid_of.get(k, k) not in grassy:
                    score[k] = score.get(k, 0.0) + float(quads[n]["w"].get(k, np.zeros(289))[i]) + 1e-6
        if not score:
            continue
        pick = max(sorted(score), key=lambda k: score[k])
        for n in touch:
            Q = quads[n]
            if pick in Q["keep"]:
                continue
            if len(Q["keep"]) >= tx.MAXL:
                gl = [k for k in Q["keep"] if edid_of.get(k, k) not in grassy]
                out_k = min((k for k in Q["keep"] if not (len(gl) == 1 and k == gl[0])),
                            key=lambda k: float(Q["w"].get(k, np.zeros(289)).sum()))
                Q["keep"].remove(out_k)
                Q["gone"].add(out_k)
            Q["keep"].append(pick)
            Q["gone"].discard(pick)
    if not quads:
        return {}
    # the repainted quadrants' vertices as one lattice, so every shared vertex is painted once and read by each quadrant
    from scipy import ndimage as ndi
    gx0, gy0 = min(g[0] for g in quads), min(g[1] for g in quads)
    nx, ny = max(g[0] for g in quads) - gx0 + 1, max(g[1] for g in quads) - gy0 + 1
    keys = sorted({k for Q in quads.values() for k in Q["keep"]})
    ki = {k: i for i, k in enumerate(keys)}
    Wt = np.zeros((ny * 16 + 1, nx * 16 + 1, len(keys)))          # weights, [y from the south, x, texture]
    lack = np.zeros((ny * 16 + 1, nx * 16 + 1, len(keys)), bool)   # a quadrant there does not keep it (closed squares)
    cut = np.zeros((ny * 16 + 1, nx * 16 + 1, len(keys)), bool)    # a quadrant there could not keep it though it had it
    inside = np.zeros((ny * 16 + 1, nx * 16 + 1), bool)
    road = np.zeros((ny * 16 + 1, nx * 16 + 1))                    # the paths' share of each vertex, kept or not
    for gq, Q in quads.items():
        r, c = (gq[1] - gy0) * 16, (gq[0] - gx0) * 16
        sl = (slice(r, r + 17), slice(c, c + 17))
        inside[sl] = True
        road[sl] = sum((v for k, v in Q["w"].items() if k in path_keys), np.zeros(289)).reshape(17, 17)
        for k in keys:
            if k in Q["keep"]:
                Wt[sl + (ki[k],)] = Q["w"].get(k, np.zeros(289)).reshape(17, 17)          # kept for a corner it shares, it may have none here
            else:
                lack[sl + (ki[k],)] = True
                cut[sl + (ki[k],)] |= k in Q["gone"]
    allow = np.ones_like(Wt)
    for i in range(len(keys)):
        if cut[..., i].any():   # it fades out toward the quadrants that could not keep it
            allow[..., i] = np.clip(ndi.distance_transform_edt(~cut[..., i]) / PATH_SEAM_FADE, 0, 1)
    allow[lack] = 0
    F = Wt * allow
    # what the cut and the fade took is given back from what is kept nearby (a blur over 3 vertices), else from
    # whatever is kept there: a path's loss to the path's textures and the ground's to the ground (a cut never thins
    # a path), then whatever is still owed to anything kept
    near = ndi.gaussian_filter(F, (3, 3, 0), mode="constant") * allow
    is_path = np.array([k in path_keys for k in keys])
    for grp, share in ((is_path, road), (~is_path, 1 - road), (np.ones(len(keys), bool), None)):
        if not grp.any():
            continue
        need = np.clip((1.0 if share is None else share) - F[..., grp].sum(-1), 0, 1)[..., None]
        ns, as_ = near[..., grp].sum(-1, keepdims=True), allow[..., grp].sum(-1, keepdims=True)
        F[..., grp] += need * np.where(ns > 1e-6, near[..., grp] / np.maximum(ns, 1e-9),
                                       np.where(as_ > 1e-6, allow[..., grp] / np.maximum(as_, 1e-9), 0))
    # the zero set grows no grass, whatever was kept or brushed there: what grassy weight is still there (a twin the
    # quadrant could not keep, the gap-fill's share, a grassy texture a path or the paint chose) goes to the paths'
    # grassless textures kept there (else any grassless texture kept there)
    corr = np.zeros(inside.shape, bool)
    for x, y in zero:
        r, c = y - gy0 * 16, x - gx0 * 16
        if 0 <= r < corr.shape[0] and 0 <= c < corr.shape[1]:
            corr[r, c] = True
    corr &= inside
    is_grassy = np.array([edid_of.get(k, k) in grassy for k in keys])
    if corr.any() and is_grassy.any():
        moved = F[..., is_grassy].sum(-1) * corr
        F[..., is_grassy] *= ~corr[..., None]
        for grp in (is_path & ~is_grassy, ~is_grassy):
            if not grp.any():
                continue
            have = np.where(allow[..., grp] > 0, np.maximum(F[..., grp], 1e-6), 0)
            hs = have.sum(-1, keepdims=True)
            F[..., grp] += moved[..., None] * np.where(hs > 0, have / np.maximum(hs, 1e-9), 0)
            moved = moved * (hs[..., 0] <= 0)
        if (moved > 1e-3).any():
            problem(f"path painting: {int((moved > 1e-3).sum())} vertices of a walked corridor keep no grassless texture")
    bare = inside & (F.sum(-1) < 1e-6)
    if bare.any():
        problem(f"path painting: {int(bare.sum())} land vertices are left with no texture their quadrants all keep")
    out: dict[tuple[int, int], list[dict]] = {}
    for gq, Q in sorted(quads.items()):
        r, c = (gq[1] - gy0) * 16, (gq[0] - gx0) * 16
        keep = Q["keep"]
        flat = F[r:r + 17, c:c + 17][..., [ki[k] for k in keep]].reshape(289, len(keep))
        flat = flat / np.maximum(flat.sum(1, keepdims=True), 1e-9)
        order = sorted(range(len(keep)), key=lambda i: -float(flat[:, i].sum()))
        # a quadrant a road or a path reaches never stands on a grassy base (the engine grows the base's grass all
        # over the quadrant): groundtex.choose_base, the world file's own rule
        # (a lane's weight is shared by its two tracks and its verge, so the road's whole weight is what reaches)
        names = [edid_of.get(k, k) for k in keep]
        roadish = set(road_edids) | {edid_of.get(k, k) for k in path_keys}
        cols = [i for i, n in enumerate(names) if n in roadish]
        reach = flat.copy()
        if cols:
            reach[:, cols] = flat[:, cols].sum(1, keepdims=True)
        order = gtx.choose_base(order, names, reach, grassy, road_edids,
                                extra_road=[edid_of.get(k, k) for k in path_keys])
        if names[order[0]] in grassy and zmask(gq).any():   # the zero set's quadrant stands on a grassless base
            free = [i for i in order if names[i] not in grassy]
            if free:
                order = [free[0]] + [i for i in order if i != free[0]]
        ops = tx.quad_opacities(flat, order)
        alpha = [{"texture": keep[order[k + 1]], "alpha": [[int(i), round(float(ops[k, i]), 4)] for i in np.flatnonzero(ops[k] > 1 / 512)]}
                 for k in range(len(order) - 1)]
        out.setdefault(Q["cell"], []).append({"quadrant": Q["quadrant"], "base": keep[order[0]], "layers": [a for a in alpha if a["alpha"]],
                                              "paths": Q["paths"], "dropped": round(Q["dropped"], 4)})
    if others:
        ring1 = {(c[0] + i, c[1] + j) for c in mine_cells | {((x - i) // 32, (y - j) // 32) for x, y in own_zero for i in (0, 1) for j in (0, 1)}
                 for i in (-1, 0, 1) for j in (-1, 0, 1)}
        out = {c: v for c, v in out.items() if c in ring1}
    return out


# ---- clearance ------------------------------------------------------------------------------------------------------

def plan_clear(rows: list[dict], facts: dict) -> list[dict]:
    out, taken = [], {}
    for r in rows:
        x, y = r["pos"][0], r["pos"][1]
        cx, cy = cell_of(x, y)
        best, bd, twice = None, CLEAR_TOL, None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for ref in (facts["by_cell"].get((cx + dx, cy + dy)) or {}).get("refs", []):
                    if ref.get("base") != r["base"] or "pos" not in ref:
                        continue
                    d = math.hypot(ref["pos"][0] - x, ref["pos"][1] - y)
                    if ref["fk"] in taken:
                        if d <= CLEAR_TOL:
                            twice = twice or taken[ref["fk"]]
                        continue
                    if d <= bd:
                        best, bd = ref, d
        if best is None and twice is not None:
            problem(f"clear.jsonl: two rows clear one world ref of {r['base']} at {x:.0f},{y:.0f} "
                    f"({twice.get('ref') or twice.get('id')} and {r.get('ref') or r.get('id')}, by {twice.get('by')} and {r.get('by')}): "
                    f"one of them goes")
            continue
        if best is None:     # the world no longer lays it: the clearing is satisfied, and the row stays as its record
            log(f"note clear.jsonl: {r.get('id') or r.get('by')}: no world ref of {r['base']} within {CLEAR_TOL:.0f} "
                f"units of {x:.0f},{y:.0f}: nothing to clear there now")
            continue
        taken[best["fk"]] = r
        out.append({"fk": best["fk"], "base": best["base"], "pos": best["pos"], "cell": list(cell_of(*best["pos"][:2])),
                    **({"actor": True} if best.get("actor") else {})})   # a world creature: no mesh, nothing to walk round
    return out


# ---- refs, interiors, doors -----------------------------------------------------------------------------------------


def in_cut(cut: dict | None, pos) -> bool:
    """Whether a source position lies inside a copy's cut ({"box": [x1, y1, x2, y2]} in the source cell's units; no
    cut: everywhere; {"empty": true}: nowhere; "less": [[x1, y1, x2, y2], ...] boxes left out of the box, for a wing
    that stands in its corner): a room copied as only one part of its source cell, or a room made new
    (the source cell's header, its lighting, sound and flags, and none of its refs)."""
    if not cut:
        return True
    if cut.get("empty"):
        return False
    def inside(b) -> bool:
        return min(b[0], b[2]) <= pos[0] <= max(b[0], b[2]) and min(b[1], b[3]) <= pos[1] <= max(b[1], b[3])
    return inside(cut["box"]) and not any(inside(b) for b in cut.get("less") or [])


def is_disabled(r: dict) -> bool:
    """A place row is built Initially Disabled when its flags say so (the ref shape's `initially_disabled`)."""
    fl = r.get("flags")
    return bool(r.get("disabled")) or (isinstance(fl, list) and "initially_disabled" in fl)


def collision_box(r: dict) -> list[float] | None:
    """A collision marker's solid box: its primitive's half extents round its origin in its own frame (XPRM; a plane
    is a box of its own thinness, a sphere or an ellipsoid the box round it), else None."""
    p = r.get("primitive")
    if r.get("base") not in COLLISION_BASES or not isinstance(p, dict) or not p.get("bounds"):
        return None
    return [max(abs(float(v)), 0.5) for v in p["bounds"]]


def dont_havok_settle(r: dict, flags) -> bool:
    """The source ref's Don't Havok Settle, carried while the row keeps the source's base (a swapped-in piece is placed
    as its own kind is): a flag list of the extractor's, or a copied cell's raw record flags."""
    if isinstance(flags, int) or (isinstance(flags, str) and flags.isdigit()):
        return bool(int(flags) & 0x20000000)
    return "dont_havok_settle" in (flags or []) and not r.get("swapped_from")


def norm_ref(r: dict) -> dict:
    r = dict(r)
    r.setdefault("rot", [0.0, 0.0, 0.0])
    r.setdefault("scale", 1.0)
    return r


def source_cell(plugin: str, cell: str, tmp: Path) -> dict | None:
    """A source plugin's interior cell as the C# reader gives it (None: not in that plugin), cached under
    out/places/srccells by the plugin file's size and time and the reader's code (reading a large plugin takes seconds)."""
    try:
        st = _plugin_path(plugin).stat()
    except SystemExit:
        return None
    code = sha256(TOOL_PROJ / "Read.cs") + sha256(TOOL_PROJ / "Common.cs")  # the reader and the ref shape it writes
    h = hashlib.sha256(f"{plugin}|{cell}|{st.st_size}|{st.st_mtime_ns}|{code}".encode()).hexdigest()[:20]
    cache = OUT / "srccells" / f"{plugin}__{cell.replace(':', '_')}.{h}.json"
    if cache.exists():
        got = json.loads(cache.read_text())
        return got or None
    try:
        tool("source", plugin, cell, str(tmp))
        got = json.loads(tmp.read_text())
        tmp.unlink()
    except SystemExit as e:
        if "no interior cell" not in str(e):
            raise  # the reader failed (killed, out of memory, a lock): never kept as "the plugin holds no such cell"
        got = {}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.with_suffix(".tmp").write_text(json.dumps(got))
    cache.with_suffix(".tmp").replace(cache)
    return got or None


def source_light_fields(source_id: str | None) -> dict[str, dict]:
    """The source bundle's exterior refs' own light fields (a light's `light_data`, a window's `emittance`) and Don't
    Havok Settle, by source ref key with its base: an exterior row whose base is still the source's carries them into the build as a copied
    interior ref does (the writer reads a row's own fields)."""
    if not source_id:
        return {}
    d = OUT / "bundles" / f"src.{source_id}" / "spaces" / "exterior"
    rows = jsonl(d / "refs.jsonl") if (d / "refs.jsonl").exists() else []
    if not rows and (d / "refs.jsonl.gz").exists():
        import gzip
        rows = [json.loads(ln) for ln in gzip.open(d / "refs.jsonl.gz", "rt") if ln.strip()]
    return {r["id"]: {"base": r.get("base"), **{k: r[k] for k in ("light_data", "emittance") if r.get(k) is not None},
                      **({"dont_havok_settle": True} if "dont_havok_settle" in (r.get("flags") or []) else {})}
            for r in rows if r.get("light_data") is not None or r.get("emittance") is not None
            or "dont_havok_settle" in (r.get("flags") or [])}


# Skyrim.esm's flying-insect spawners (torchbugs, moths, bees) by local id, and its critter landing marker. The
# insects go to a reference of Skyrim's moth plant list (AAAMothPlantTypes: its flowers and shrubs and this marker)
# within 1000 units of the spawner and delete themselves when none is near (FireFly.psc, critterMoth.psc); our
# plants are not on the list, so each spawner a place holds gets LANDING_PER markers round it, as Skyrim places its
# own beside its spawners (tools/newworld/ecology/landing_check.py reads the written files).
INSECT_SPAWNERS = frozenset({0x0D96C3, 0x0D96C2, 0x0C5209, 0x0C5208, 0x0C51FF, 0x0DDF4C, 0x0C9AF7, 0x0A914E})
LANDING_MARKER = "Skyrim.esm:022201"     # CritterLandingMarker_Small
LANDING_PER, LANDING_RING, LANDING_LIFT = 4, (150.0, 600.0), 40.0


def landing_markers(row: dict, ids) -> list[dict]:
    """The landing markers round one exterior row when it is an insect spawner of Skyrim's, else none."""
    base = str(row.get("base") or "")
    if not base.startswith("Skyrim.esm:") or not row.get("pos"):
        return []
    try:
        local = int(base.split(":", 1)[1], 16)
    except ValueError:
        return []
    if local not in INSECT_SPAWNERS:
        return []
    out = []
    for k in range(LANDING_PER):
        mid = f"{row['id']}/landing/{k}"
        d = hashlib.sha256(mid.encode()).digest()
        ang = (k + d[0] / 256.0) * 2 * math.pi / LANDING_PER
        rad = LANDING_RING[0] + (LANDING_RING[1] - LANDING_RING[0]) * d[1] / 255.0
        x, y, z = row["pos"][0] + rad * math.cos(ang), row["pos"][1] + rad * math.sin(ang), row["pos"][2] + LANDING_LIFT
        out.append({"id": mid, "base": LANDING_MARKER, "pos": [round(x, 1), round(y, 1), round(z, 1)], "rot": [0.0, 0.0, 0.0],
                    "scale": 1.0, "kind": "marker", "fk": ids(f"ref:{mid}"), "space": "exterior", "cell": list(cell_of(x, y)),
                    "persistent": False, "disabled": row.get("disabled", False), "visible_when_distant": False,
                    "dont_havok_settle": False})
    return out


def plan_spaces(P: dict, ids: Ids, tmp: Path, named: set | None = None, start: dict | None = None) -> dict:
    """Every space's refs as rows of ours; interiors with their copied header and navmesh source.

    `named`: the enable parents the place's quest states name (states.named_parents). A ref is enabled at the game's
    start unless one of our states says otherwise: an enable parent carried from the source that no state names (a
    Civil War garrison switch, a source quest's ritual marker) is dropped with its flags, so the ref shows as the
    studio shows it. None keeps every parent. `start`: the start state's parents {id: on}; each is built enabled or
    Initially Disabled as it lists."""
    refs, interiors, by_our = [], [], {}
    for sid, S in P["spaces"].items():
        if sid == "exterior":
            light_of = source_light_fields(P["place"].get("source_id"))
            for r in map(norm_ref, S["refs"]):
                if r.get("removed"):
                    continue
                got = light_of.get(r.get("src"))
                if got and got["base"] == r.get("base"):  # the source ref's own light fields while its base is the source's
                    r = {**{k: v for k, v in got.items() if k != "base"}, **r}
                row = {**r, "fk": ids(f"ref:{r['id']}"), "space": "exterior", "cell": list(cell_of(*r["pos"][:2])),
                       "persistent": "persistent" in (r.get("flags") or []) or bool(r.get("persistent")),
                       "disabled": is_disabled(r),
                       "visible_when_distant": "visible_when_distant" in (r.get("flags") or []),  # a landmark: LOD from afar
                       "dont_havok_settle": r.get("dont_havok_settle") is True or dont_havok_settle(r, r.get("flags"))}
                row.pop("flags", None)
                refs.append(row)
                by_our[r["id"]] = row
                refs += landing_markers(row, ids)
                row["base"] = rain_copy(row.get("base"))   # a critter spawner: the world's copy that spawns in rain
            continue
        sp = S["space"]
        plugin, cell_edid = resolve_copy(sp["copy_of"]) if sp.get("copy_of") else (None, None)
        src_rows = []
        src = {}
        src_plugins: list[str] = []
        if plugin:
            out = tmp / f"src_{sid}.json"
            # the cell as the game shows it with the source's load order: each holder's version in load order, the
            # last holder's version of a ref (or navmesh, or the header) winning, a ref its winner deletes gone
            got = []
            for cand in plugin.split("|"):
                cell = source_cell(cand, cell_edid, out)
                if cell is not None:
                    got.append((cand, cell))
            if not got:
                problem(f"space {sid}: no plugin of {sp['copy_of']} holds an interior cell {cell_edid}")
                continue
            plugin, src = got[-1]
            src = dict(src)
            src_plugins = [cand for cand, _ in got]
            win_refs: dict[str, dict] = {}
            win_navs: dict[str, dict] = {}
            for _, held in got:
                win_refs.update((r["fk"], r) for r in held["refs"])
                win_navs.update((n["fk"], n) for n in held["navmesh"])
            src["refs"] = list(win_refs.values())
            src["navmesh"] = list(win_navs.values())
            room = None
            if sp.get("room"):  # one room of a cell the source shares between houses (the Build recipe's room rule)
                part = room_partition(sp["copy_of"], src["refs"], tmp)
                room = part["rooms"].get(sp["room"])
                if room is None:
                    problem(f"space {sid}: room {sp['room']} is not a door of {sp['copy_of']} that leads out of it "
                            f"(its doors: {sorted(part['rooms'])})")
            from tools.places import leftovers
            named_src = {x["src"] for x in S["refs"] if x.get("src")}
            for r in src["refs"]:
                if "pos" not in r or r.get("deleted") or r.get("base_type") in ("NPC_", "LVLN"):
                    continue  # people are ours (people.jsonl), never the source's
                if r["fk"] not in named_src and leftovers.why(r, None):
                    continue  # the source's story leftovers (tools/places/leftovers.py) stay in the source
                if room is not None and r["fk"] not in room["refs"]:
                    continue
                if not in_cut(sp.get("cut"), r["pos"]):
                    continue  # a cut copy keeps only the part of the source cell inside its box
                src_rows.append(r)
            if sp.get("cut"):
                room = {"mesh": {"verts": [], "tris": []}}  # its navmesh is meshed from what it keeps, not the source's
        kept = {r["fk"] for r in src_rows}
        changes = {r["src"]: r for r in S["refs"] if r.get("src") and (not plugin or r["src"] in kept)}
        fk_of_src = {}
        for r in src_rows:
            ch = changes.get(r["fk"], {})
            if ch.get("removed"):
                continue
            # a copied ref is known by its space and source ref whether or not the place files list a change to it
            # (the studio's change row carries the source id as its id): its form id is the same before and after an
            # edit, and its own in every copy of the room
            our_id = ch["id"] if ch.get("id") and ch["id"] != r["fk"] else f"{sid}/{r['fk']}"
            row = {"id": our_id, "src": r["fk"], "base": ch.get("base", r["base"]), "kind": ch.get("kind", kind_of(r)),
                   "base_edid": r.get("base_edid") if "base" not in ch else None,
                   "pos": ch.get("pos", r["pos"]), "rot": ch.get("rot", r["rot"]), "scale": ch.get("scale", r.get("scale", 1.0)),
                   "src_flags": r.get("flags", 0), "src_door": r.get("door"), "src_linked": r.get("linked"),
                   "primitive": ch.get("primitive", r.get("primitive")),
                   "src_enable_parent": r.get("enable_parent"), "lock": ch.get("lock", r.get("lock")),
                   "owner": ch.get("owner"), "door": ch.get("door"), "seat": ch.get("seat"), "persistent": bool(r.get("persistent")),
                   "name": ch.get("name"), "key": ch.get("key"),   # a room's inner door the place names and keys
                   "disabled": is_disabled(ch) if "flags" in ch or "disabled" in ch else bool(int(r.get("flags") or 0) & 0x800),
                   "dont_havok_settle": "base" not in ch and dont_havok_settle(r, r.get("flags"))}
            row.update({"fk": ids(f"ref:{our_id}"), "space": sid})
            refs.append(row)
            by_our[our_id] = row
            fk_of_src[r["fk"]] = row["fk"]
        for r in map(norm_ref, S["refs"]):
            if r.get("removed") or (r.get("src") and (not plugin or r["src"] in kept)):
                continue
            if r.get("src") and plugin:
                continue  # a row of a source ref outside the kept room: not in this copy
            row = {**r, "fk": ids(f"ref:{r['id']}"), "space": sid, "disabled": is_disabled(r)}
            refs.append(row)
            by_our[r["id"]] = row
        # source links within the copy follow the copy; links out of it are dropped
        for row in refs:
            if row["space"] != sid or not row.get("src"):
                continue
            row["linked"] = [{"ref": fk_of_src[x["ref"]], "keyword": x["keyword"]} for x in row.pop("src_linked") or []
                             if x["ref"] in fk_of_src]
            ep = row.pop("src_enable_parent")
            if ep in fk_of_src:
                row["enable_parent"] = fk_of_src[ep]
        interiors.append({"space": sid, "fk": ids(f"space:{sid}"), "edid": f"ANP_{sid}",
                          "name": sp.get("name") or src.get("name") or sid, "copy": {"plugin": plugin, "cell": src.get("fk")} if plugin else None,
                          "copy_of": sp.get("copy_of"), "room": sp.get("room"), "music": sp.get("music"),
                          "light": sp.get("light"), "water": sp.get("water"), "sky": sp.get("sky") is True, "owner": sp.get("owner"), "room_mesh": room and room["mesh"],
                          "cut": sp.get("cut") if plugin else None,
                          "parent": sp.get("parent") or "exterior",
                          "src_navmesh": list(dict.fromkeys(n["fk"] for n in src.get("navmesh", []))),
                          "src_plugins": src_plugins, "fk_of_src": fk_of_src})
        if isinstance(sp.get("cut"), dict) and sp["cut"].get("empty"):
            interiors[-1]["made_new"] = True   # a room made new from a kit: its stairs are walked as ramps
    # links our place files write by our ids (exterior rows, added rows) become form keys; one to nothing is a problem
    import re
    is_key = re.compile(r".+:[0-9A-Fa-f]{6}$").match
    for row in refs:
        for ln in row.get("linked") or []:
            if not is_key(str(ln.get("ref"))):
                tgt = by_our.get(ln.get("ref"))
                if tgt is None:
                    problem(f"refs.jsonl: {row['id']}: linked ref {ln.get('ref')} is not in the place")
                    ln["drop"] = True
                else:
                    ln["ref"] = tgt["fk"]
            if not ln.get("keyword"):
                ln["keyword"] = ""
        if row.get("linked"):
            row["linked"] = [ln for ln in row["linked"] if not ln.get("drop")]
        ep = row.get("enable_parent")
        if isinstance(ep, dict):  # {ref, flags} as the source writes it
            row["enable_parent_flags"] = ep.get("flags")
            ep = row["enable_parent"] = ep.get("ref")
        if ep and not is_key(str(ep)):
            tgt = by_our.get(ep)
            if tgt is None:
                problem(f"refs.jsonl: {row['id']}: enable parent {ep} is not in the place")
                row.pop("enable_parent")
            else:
                row["enable_parent"] = tgt["fk"]
    if named is not None:
        drop_unnamed_parents(refs, by_our, named)
    for pid, on in (start or {}).items():   # a state's parent starts as the start state lists it (Initially Disabled when off)
        if pid in by_our:
            by_our[pid]["disabled"] = not on
    return {"refs": refs, "interiors": interiors, "by_id": by_our}


def drop_unnamed_parents(refs: list[dict], by_our: dict, named: set) -> list[str]:
    """Drop each built row's enable parent (a form key by now) that is no row named by a state of ours, with its flags:
    the row is then enabled at the game's start, as the studio shows it. Returns the ids of the rows let go."""
    our_of = {r["fk"]: rid for rid, r in by_our.items()}
    gone = []
    for row in refs:
        ep = row.get("enable_parent")
        if ep and our_of.get(ep, ep) not in named:
            row.pop("enable_parent")
            row.pop("enable_parent_flags", None)
            gone.append(row.get("id"))
    return gone


def kind_of(r: dict) -> str:
    return {"STAT": "static", "DOOR": "door", "FURN": "furniture", "CONT": "container", "LIGH": "light", "ACTI": "activator",
            "MSTT": "static", "FLOR": "plant", "TREE": "tree", "IDLM": "marker", "SOUN": "sound"}.get(r.get("base_type", ""), "clutter")


def pair_doors(S: dict) -> list[str]:
    """Each load door's teleport and arrival marker, both ways (the contract's door pair, place-studio.md). A place
    door names its partner by door.to_space + door.to_ref (the partner's id, or its source ref key in a copied space);
    the partner's own door field may be absent (it is paired from this side). One using door x lands at x's
    door.to_pos / to_rot when the place files give it (beside the partner, in the partner's space); else at
    `marker_by` (the source's marker carried to our door, or in front of the partner). Where the partner has its own
    door.arrival (kept on the deck or ground it opens onto by the drafting and the hands), that is where one stands:
    a stale to_pos never puts the door's navmesh triangle on a roof. Coming out into the world one faces away from
    the door one came through, into the street, as Skyrim's doors do."""
    by_id = S["by_id"]
    by_src = {(r["space"], r.get("src")): r for r in S["refs"] if r.get("src")}
    notes, pairs = [], []
    for r in S["refs"]:
        d = r.get("door")
        if not d or not d.get("to_space"):
            continue
        other = by_id.get(d["to_ref"]) or by_src.get((d["to_space"], d["to_ref"]))
        if other is None:
            problem(f"door {r['id']}: partner {d['to_space']}/{d['to_ref']} is not in the place")
            continue
        pairs.append((r, other))
    paired = set()
    for a, b in pairs:
        for x, y in ((a, b), (b, a)):
            d = x.get("door") or {}
            if d.get("to_pos") is not None and d.get("to_space") in (None, y["space"]):
                at = {"pos": [float(v) for v in d["to_pos"]], "rot": [float(v) for v in d.get("to_rot") or [0, 0, 0]]}
            else:
                at = marker_by(y, x)
            arr = (y.get("door") or {}).get("arrival")
            if d.get("to_pos") is None and arr is not None and len(arr) >= 3:
                # no way out of its own: the door one comes out of holds where one stands, facing away from it
                at = {**at, "pos": [float(v) for v in arr[:3]]}
                dx, dy = arr[0] - y["pos"][0], arr[1] - y["pos"][1]
                if y["space"] == "exterior" and math.hypot(dx, dy) > 1:
                    at["rot"] = [0.0, 0.0, round(math.atan2(dx, dy) % (2 * math.pi), 5)]
            x["teleport"] = {"to": y["fk"], **at}
            x["persistent"] = True
            paired.add(x["fk"])
    for r in S["refs"]:
        if r.get("src_door") and r["fk"] not in paired:
            notes.append(f"door {r['id']}: the source's load door has no partner in the place; built as a plain door")
    for r in S["refs"]:
        r.pop("src_door", None)
    return notes


def named_keys(S: dict, ids: Ids) -> None:
    """Names in formids.json a quest form finds a place's forms by (`placement.existing`): each room with one way in
    from outside gets `door:<room>` (its outside door) and `door:<room>-in` (the door's inner face), to lock, open or
    mark it; a ref whose row carries `formid_key` (a quest state's enable parent) gets `ref:<formid_key>`."""
    for r in S["refs"]:
        if r.get("formid_key"):
            ids.alias(f"ref:{r['formid_key']}", r["fk"])
    ins: dict[str, list[tuple[dict, dict]]] = {}
    for r in S["refs"]:
        t = r.get("teleport")
        if r["space"] != "exterior" or not t:
            continue
        other = next((x for x in S["refs"] if x["fk"] == t["to"]), None)
        if other is not None and other["space"] != "exterior":
            ins.setdefault(other["space"], []).append((r, other))
    for sid, pairs in ins.items():
        if len(pairs) == 1:
            ids.alias(f"door:{sid}", pairs[0][0]["fk"])
            ids.alias(f"door:{sid}-in", pairs[0][1]["fk"])


def marker_by(door: dict, partner: dict) -> dict:
    """The arrival marker standing by `door` (where one lands using `partner`).
    - `door` is a copy of a source load door: the marker its source partner's teleport named (copies keep their frame);
    - `partner` is a copy of a source load door: the source's marker by the source partner, moved rigidly from that
      source door to `door` (our door stands in for it);
    - else DOOR_MARKER_UNITS in front of the door (its local -Y), facing away from it."""
    sd = door.get("src_door") or {}
    if sd.get("partner_to_pos") is not None:
        return {"pos": sd["partner_to_pos"], "rot": sd["partner_to_rot"]}
    sp = partner.get("src_door") or {}
    if sp.get("partner_pos") is not None:
        p, q = relative_move(sp["partner_pos"], sp["partner_rot"], door["pos"], door["rot"], sp["to_pos"], sp["to_rot"])
        return {"pos": p, "rot": q}
    fwd = rotation(*door["rot"]) @ np.array([0.0, -DOOR_MARKER_UNITS, 0.0])
    p = np.asarray(door["pos"], float) + fwd
    return {"pos": [float(v) for v in p], "rot": [0.0, 0.0, float(door["rot"][2]) + math.pi]}


# ---- navmesh --------------------------------------------------------------------------------------------------------

def raw_fid(index: int, local: int) -> int:
    return (index << 24) | local


def nav_fid(key: str) -> int:
    f, local = split_key(key)
    if f == PLUGIN:
        return raw_fid(NAV_SELF, local)
    if f in NAV_MASTERS:
        return raw_fid(NAV_MASTERS.index(f), local)
    raise SystemExit(f"navmesh: {key} is in no master of the navmesh contract ({NAV_MASTERS})")


def tri_near(n, p) -> tuple[int, float]:
    """The triangle nearest p in plan and height together, and how far it is: a roof or deck over the spot never wins
    over the ground a step away beside it (a door's arrival under an overhang stands on the ground, not on the
    overhang's top). (-1, inf) for a mesh with no triangles."""
    t = np.asarray(n.tris["v"], np.int64)
    if not len(t):
        return -1, float("inf")
    v = np.asarray(n.verts, np.float64)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    px, py, pz = float(p[0]), float(p[1]), float(p[2])
    d1 = (px - b[:, 0]) * (a[:, 1] - b[:, 1]) - (a[:, 0] - b[:, 0]) * (py - b[:, 1])
    d2 = (px - c[:, 0]) * (b[:, 1] - c[:, 1]) - (b[:, 0] - c[:, 0]) * (py - c[:, 1])
    d3 = (px - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (py - a[:, 1])
    inside = ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))
    cen = (a + b + c) / 3
    d = np.where(inside, 0.0, np.hypot(cen[:, 0] - px, cen[:, 1] - py)) + np.abs(cen[:, 2] - pz)
    i = int(np.argmin(d))
    return i, float(d[i])


def tri_under(n, p) -> int:
    return tri_near(n, p)[0]


def add_door_tri(n, door_raw: int, at) -> int:
    from tools.navmesh import nvnm
    ti = tri_under(n, at)
    if ti < 0:
        return -1
    n.tris["flags"][ti] |= nvnm.DOOR
    n.doors = np.concatenate([n.doors, np.array([(ti, nvnm.PATHING_DOOR, door_raw)], nvnm.DOOR_TRI)])
    return ti


def nvmi_interior(navm: int, cell: int, centre, edge_navms, doors) -> bytes:
    import struct
    from tools.navmesh import nvnm
    b = [struct.pack("<II3ff", navm, 0, *[float(c) for c in centre], 0.0)]
    el = sorted(set(edge_navms))
    b.append(struct.pack(f"<I{len(el)}I", len(el), *el))
    b.append(struct.pack("<I", 0))
    ds = sorted(set(doors))
    b.append(struct.pack("<I", len(ds)) + b"".join(struct.pack("<II", nvnm.PATHING_DOOR, d) for d in ds))
    b.append(struct.pack("<BIII", 0, nvnm.PATHING_CELL, 0, cell))
    return b"".join(b)


def navm_record(fid: int, nv_bytes: bytes) -> str:
    from tools.navmesh import stitch
    from tools.navmesh.esm import pack_subrecord
    return base64.b64encode(stitch.record(b"NAVM", fid, pack_subrecord(b"NVNM", nv_bytes))).decode()


def _plugin_path(file: str) -> Path:
    data = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games" / "skyrimse")) / "Data"
    p = data / file
    if p.exists():
        return p
    mods = Path.home() / ".argonia" / "stack" / "MO2" / "mods"
    for d in sorted(mods.iterdir()) if mods.is_dir() else []:
        if (d / file).exists():
            return d / file
    assets = data.parent / "newworld-assets"   # the asset mods, where the extractor also finds a source's plugin
    for d in sorted(assets.iterdir()) if assets.is_dir() else []:
        if (d / file).exists():
            return d / file
    raise SystemExit(f"{file} not in {data}, the staged mods nor the asset mods")


_SRC_NAVM: dict[str, dict[str, bytes | None]] = {}  # plugin file -> navmesh form key -> its NVNM bytes (None: not in it)
_SRC_NAMES: dict[str, list[str]] = {}  # plugin file -> its masters then itself (a raw form id's index into these)


def source_names(plugin: str) -> list[str]:
    from tools.navmesh import esm
    if plugin not in _SRC_NAMES:
        _SRC_NAMES[plugin] = esm.masters(_plugin_path(plugin)) + [plugin]
    return _SRC_NAMES[plugin]


def raw_key(names: list[str], raw: int) -> str:
    """A raw form id of a plugin as a form key: its top byte indexes the plugin's masters, anything past them is its own."""
    return key_of(names[min(raw >> 24, len(names) - 1)], raw & 0xFFFFFF)


def source_navms(plugin: str, want: set[str]) -> dict[str, bytes | None]:
    """The interior navmeshes `want` (form keys) as `plugin` holds them: one read of the plugin for every key not
    asked of it before, so a run that asks for all its interiors' keys at once reads each plugin once."""
    from tools.navmesh import esm
    got = _SRC_NAVM.setdefault(plugin, {})
    miss = set(want) - got.keys()
    if miss:
        names = source_names(plugin)
        got.update(dict.fromkeys(miss))
        for rec in esm.records(_plugin_path(plugin), {b"NAVM"}, {b"CELL"}):
            k = raw_key(names, rec.fid)
            if k in miss:
                got[k] = next((p for s, p in esm.subrecords(rec.data) if s == b"NVNM"), None)
    return got


def source_interior_navmesh(I: dict) -> dict[str, dict]:
    """The source cell's own navmeshes by form key, each read from the plugin of the source whose version wins (the
    one no other holder masters): {tris, verts, cover, links: [(type, target navmesh key, triangle)]}. A link into
    another navmesh of the cell is kept; one out of the cell is opened. Door triangles are cleared (ours are set from
    our door pairs)."""
    from tools.navmesh import nvnm
    want = list(dict.fromkeys(I["src_navmesh"]))
    srcs: dict[str, tuple] = {}
    for pl in I.get("src_plugins") or [I["copy"]["plugin"]]:
        try:
            names = source_names(pl)
        except SystemExit:
            continue
        for key, payload in source_navms(pl, set(want)).items():
            if payload is None or key not in want:
                continue
            if key not in srcs or srcs[key][2] in names[:-1]:  # a plugin mastered on the holder so far overrides it
                srcs[key] = (nvnm.decode(payload), names, pl)
    srcs = {key: v for key, v in srcs.items() if len(v[0].tris)}
    out = {}
    for key in sorted(srcs):
        n, names, _ = srcs[key]
        tris = n.tris.copy()
        links = []
        for k in range(3):
            for i in np.flatnonzero(tris["flags"] & nvnm.EDGE_LINK[k]):
                e = int(tris["e"][i][k])
                ln = n.links[e] if 0 <= e < len(n.links) else None
                target = raw_key(names, int(ln["navm"])) if ln is not None else None
                if target in srcs and 0 <= int(ln["tri"]) < len(srcs[target][0].tris):
                    links.append((int(ln["type"]), target, int(ln["tri"])))
                    tris["e"][i][k] = len(links) - 1
                else:
                    tris["flags"][i] &= ~nvnm.EDGE_LINK[k] & 0xFFFF
                    tris["e"][i][k] = -1
        tris["flags"] &= ~nvnm.DOOR & 0xFFFF
        out[key] = {"tris": tris, "verts": n.verts.copy(), "cover": n.cover.copy(), "links": links}
    return out


def cut_navmesh(meshes: dict[str, dict], cut: dict) -> dict[str, dict]:
    """The source cell's navmeshes cut to a copy's box (in_cut) as the copy's refs are, each triangle by its centre
    (a floor piece kept by its origin reaches past the box, and its triangles with it): each neighbour, edge link and
    cover triangle into a triangle left out dropped, those kept renumbered."""
    from tools.navmesh import nvnm
    keep, newidx = {}, {}
    for key, m in meshes.items():
        V = np.asarray(m["verts"], float)
        mid = V[np.asarray(m["tris"]["v"], np.int64)].mean(1) if len(m["tris"]) else np.zeros((0, 3))
        k = np.flatnonzero([in_cut(cut, c) for c in mid]).astype(np.int64)
        keep[key] = k
        newidx[key] = {int(old): new for new, old in enumerate(k)}
    out = {}
    for key, m in meshes.items():
        t = m["tris"][keep[key]].copy()
        new, links = newidx[key], []
        for i in range(len(t)):
            for k in range(3):
                e = int(t["e"][i][k])
                if t["flags"][i] & nvnm.EDGE_LINK[k]:
                    ty, target, tri = m["links"][e]
                    nt = newidx.get(target, {}).get(int(tri))
                    if nt is None:
                        t["flags"][i] &= ~nvnm.EDGE_LINK[k] & 0xFFFF
                        t["e"][i][k] = -1
                    else:
                        links.append((ty, target, nt))
                        t["e"][i][k] = len(links) - 1
                elif e >= 0:
                    t["e"][i][k] = new.get(e, -1)
        cover = np.array([new[int(c)] for c in m["cover"] if int(c) in new], "<i2")
        out[key] = {"tris": t, "verts": m["verts"], "cover": cover, "links": links}
    return {key: m for key, m in out.items() if len(m["tris"])}


def nav_islands(meshes: dict[str, dict]) -> int:
    """How many walkable islands a cell's navmeshes make: triangles joined by a shared edge or an edge link are one."""
    from tools.navmesh import nvnm
    par: dict = {}

    def root(x):
        while par.setdefault(x, x) != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for key, m in meshes.items():
        t = m["tris"]
        for i in range(len(t)):
            root((key, i))
            for k in range(3):
                e = int(t["e"][i][k])
                if t["flags"][i] & nvnm.EDGE_LINK[k]:
                    _, target, tri = m["links"][e]
                    par[root((key, i))] = root((target, tri))
                elif 0 <= e < len(t):
                    par[root((key, i))] = root((key, e))
    return len({root(x) for x in list(par)})


COVER_PLAN, COVER_Z = 96.0, 128.0  # a standing point is on a mesh within these (check.STOP_PLAN_TOL, STOP_Z_TOL)


def room_stands(I: dict, S: dict, names: list | None = None) -> list[list[float]]:
    """Where one must stand in an interior: each arrival of a load door into it and each piece of furniture in it (a
    bed, a seat, a work station: the stops of the people's routines; none where nobody of the place lives, so a wreck
    keeps its maker's mesh though a mess bench stands off it). `names`, when given, gets each stand's ref id (a
    door's arrival: the door's) in the same order."""
    refs = S.get("refs") or []
    space_of = {r["fk"]: r["space"] for r in refs}
    doors = [x for x in refs if space_of.get((x.get("teleport") or {}).get("to")) == I["space"]]
    furn = [] if I.get("nobody") else \
        [r for r in refs if r["space"] == I["space"] and r.get("kind") == "furniture" and not r.get("disabled")]
    if names is not None:
        names += [r.get("id") or r["fk"] for r in doors + furn]
    out = [x["teleport"]["pos"] for x in doors] + [r["pos"] for r in furn]
    return [[float(v) for v in p] for p in out]


def uncovered(meshes: dict[str, dict], points: list, missed: list | None = None) -> int:
    """How many of `points` stand on none of `meshes` (within COVER_PLAN of a triangle in plan, COVER_Z of its mean
    height). A source room meshed only in part (a counter's corner, the ground floor of a house whose beds are up
    the stair) is meshed again from its collision, as a cell with no navmesh is."""
    from tools.places.check import _seg_d
    tri = [np.asarray(m["verts"], float)[np.asarray(m["tris"]["v"], np.int64)] for m in meshes.values() if len(m["tris"])]
    if not tri:
        return len(points)
    T = np.concatenate(tri)
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    zc = T[:, :, 2].mean(axis=1)
    miss = 0
    for p in points:
        px, py = p[0], p[1]
        d1 = (px - b[:, 0]) * (a[:, 1] - b[:, 1]) - (a[:, 0] - b[:, 0]) * (py - b[:, 1])
        d2 = (px - c[:, 0]) * (b[:, 1] - c[:, 1]) - (b[:, 0] - c[:, 0]) * (py - c[:, 1])
        d3 = (px - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (py - a[:, 1])
        inside = ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))
        dp = np.where(inside, 0.0, np.minimum(np.minimum(_seg_d(px, py, a, b), _seg_d(px, py, b, c)), _seg_d(px, py, c, a)))
        if not ((dp <= COVER_PLAN) & (np.abs(zc - p[2]) <= COVER_Z)).any():
            miss += 1
            if missed is not None:
                missed.append(p)
    return miss


def join_by_zones(I: dict, got: list[dict], room_walk: list[dict]) -> dict | None:
    """A source room meshed in pieces its maker never linked (Katlas Farm's stable: the stair's landing and the loft
    share a corner and no link), joined by our walking zones there: the zones' stats when the room is then one island
    (`got` changed in place), else None and the room is meshed again."""
    from tools.places import walknav
    st = walknav.apply_interior(got, room_walk)
    I["src_islands"] = nav_islands({0: {"tris": got[0]["nv"].tris, "links": []}})
    return st if I["src_islands"] == 1 else None


def interior_navmesh(I: dict, S: dict, ids: Ids) -> list[dict]:
    """An interior's navmesh: its room's island (a `room` copy); else the source cell's own navmeshes (a cut copy's
    cut to its box, cut_navmesh) when they make one walkable island (a source cell meshed in pieces that do not join is meshed again from its collision by the
    caller: `src_islands` on the interior says how many it had)."""
    from tools.navmesh import nvnm
    rm = I.get("room_mesh")
    if rm and rm["tris"]:
        return [mesh_navm(I, ids, rm["verts"], rm["tris"])]
    cut = I.get("cut")
    if (rm and not cut) or not I["copy"] or not I["src_navmesh"] or (cut and cut.get("empty")):
        return []
    meshes = source_interior_navmesh(I)
    if cut:   # a cut copy walks on the source's own mesh inside its box, when that is one island over its stands
        meshes = cut_navmesh(meshes, cut)
    I["src_islands"] = nav_islands(meshes)
    if I["src_islands"] != 1 and not I.get("zones"):   # a walking zone of ours may join them (join_by_zones)
        return []
    names, missed = [], []
    stands = room_stands(I, S, names)
    I["src_uncovered"] = uncovered(meshes, stands, missed)
    I["src_uncovered_at"] = [names[stands.index(p)] for p in missed]
    if I["src_uncovered"]:
        return []
    ours = {key: ids.local(f"navm:{I['space']}:{split_key(key)[1]:06X}") for key in meshes}
    cell_raw = raw_fid(NAV_SELF, split_key(I["fk"])[1])
    out = []
    for key, m in meshes.items():
        links = [(ty, raw_fid(NAV_SELF, ours[target]), tri) for ty, target, tri in m["links"]]
        nv = nvnm.Nvnm(0, None, cell_raw, m["verts"], m["tris"], np.array(links, nvnm.LINK) if links else np.zeros(0, nvnm.LINK))
        nv.cover = m["cover"]
        out.append({"fid": raw_fid(NAV_SELF, ours[key]), "nv": nv, "space": I["space"], "cell_raw": cell_raw})
    return out


def recast_refs(rows: list[dict], work: Path, tag: str, ground: bool, ramps: bool = False) -> tuple[list, list]:
    """Collision of `rows` (refs of one interior) meshed by the same Recast run as the world's (ArgoniaNav, the same
    params): moved into synthetic cells, meshed, moved back and welded. `ground`: a plane just under the lowest
    collision (the floor a room's walls stand on), cut away outside the collision's bounds. `ramps`: each stair
    walked as a ramp over its treads (stair_ramps), the room meshed on the finer voxel (params.ROOM).
    -> (verts, tris)."""
    from tools.navmesh import params
    from tools.navmesh.__main__ import NAV_BIN, build_tool as nav_tool

    def coll_of(r):
        f, local = split_key(r["base"])
        return {"base": f"{local:06X}:{f}", "pos": r["pos"], "rot": r.get("rot") or [0.0, 0.0, 0.0],
                "scale": r.get("scale", 1.0), "formKey": r["fk"], "box": collision_box(r)}
    tris, _ = place_collide([coll_of(r) for r in rows])
    if not len(tris):
        return [], []
    if ramps:
        extra = stair_ramps(rows, lambda r: place_collide([coll_of(r)])[0])
        if len(extra):
            tris = np.concatenate([np.asarray(tris, float).reshape(-1, 3, 3), extra]).astype(np.asarray(tris).dtype)
    # the room's mesh is a function of its collision, the Recast parameters and the mesher: kept by them
    nav_tool()
    kept = tool_cache("interior_navmesh", [hashlib.sha256(np.ascontiguousarray(tris, np.float64).tobytes()).hexdigest(),
                                           tag, bool(ground), params.recast(ramps), file_sha(Path(NAV_BIN))])
    if kept.exists():
        got = json.loads(kept.read_text())
        return got["verts"], got["tris"]
    out = _recast_refs(tris, work, tag, ground, ramps)
    tmp = kept.with_suffix(".json.tmp")
    kept.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps({"verts": out[0], "tris": out[1]}))
    kept_answer(tmp, kept, 2000)
    return out


def _recast_refs(tris, work: Path, tag: str, ground: bool, room: bool = False) -> tuple[list, list]:
    from tools.navmesh import params, stitch
    from tools.navmesh.__main__ import NAV_BIN, build_tool as nav_tool
    lo, hi = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
    span = hi[:2] - lo[:2]
    ncx, ncy = int(span[0] // (CELL - 512)) + 1, int(span[1] // (CELL - 512)) + 1
    shift = np.array([256.0 - lo[0], 256.0 - lo[1], 0.0])  # the south-west corner 256 units into cell (0, 0)
    deep = float(lo[2]) - 2.0 if ground else -1.0e6
    mg = params.BORDER_SAMPLES + 2  # samples of margin round the box: ArgoniaNav's window reaches past the cell
    rows_n, cols_n = ncy * 32 + 1 + 2 * mg, ncx * 32 + 1 + 2 * mg
    d = work / f"int_{tag}"
    (d / "in").mkdir(parents=True, exist_ok=True)
    np.full((rows_n, cols_n), deep, np.float32).tofile(d / "in" / "height.f32")
    np.full((rows_n, cols_n), np.nan, np.float32).tofile(d / "in" / "water.f32")
    np.zeros((rows_n, cols_n), np.uint8).tofile(d / "in" / "flags.u8")
    np.zeros((ncy, ncx), np.uint8).tofile(d / "in" / "skip.u8")
    (tris + shift).astype(np.float32).tofile(d / "in" / "objects.f32")
    (d / "in" / "grid.json").write_text(json.dumps({"rows": rows_n, "cols": cols_n, "x0": -mg * 128.0, "ytop": float(ncy * CELL) + mg * 128.0, "step": 128.0,
                                                    "cells": [0, 0, ncx - 1, ncy - 1], "build_id": f"interior:{tag}", "water": -1e9,
                                                    "params": params.recast(room), "objects": len(tris)}, indent=1))
    nav_tool()
    r = subprocess.run([str(NAV_BIN), "cells", "--in", str(d / "in"), "--out", str(d)], env=DOTNET_ENV, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"interior navmesh {tag}: ArgoniaNav failed\n{(r.stdout + r.stderr)[-2000:]}")
    verts, tri_l, index = [], [], {}
    for p in sorted((d / "raw").glob("cy*.bin")):
        for m in stitch.read_raw(p):
            local = []
            for v in m.verts:
                k = (round(v[0] * 2), round(v[1] * 2), round(v[2] * 2))
                if k not in index:
                    index[k] = len(verts)
                    verts.append([v[0] - shift[0], v[1] - shift[1], v[2]])
                local.append(index[k])
            for t in m.tris:
                cx_ = sum(m.verts[t[q]][0] for q in range(3)) / 3 - shift[0]
                cy_ = sum(m.verts[t[q]][1] for q in range(3)) / 3 - shift[1]
                if ground and not (lo[0] + 32 < cx_ < hi[0] - 32 and lo[1] + 32 < cy_ < hi[1] - 32):
                    continue  # the ground plane outside the room's walls
                tri_l.append([local[t[0]], local[t[1]], local[t[2]]])
    import shutil
    shutil.rmtree(d)
    used = sorted({i for t in tri_l for i in t})
    remap = {o: n for n, o in enumerate(used)}
    return [[float(c) for c in verts[i]] for i in used], [[remap[i] for i in t] for t in tri_l]


def mesh_navm(I: dict, ids: Ids, verts: list, tris: list) -> dict:
    from tools.navmesh import nvnm, stitch
    if len(tris) > 0x7FFF or len(verts) > 0xFFFF:  # NVNM counts triangles in 16 signed bits and vertices in 16
        problem(f"space {I['space']}: its generated navmesh has {len(tris)} triangles and {len(verts)} vertices, more than "
                f"one navmesh record holds (32767 and 65535)")
    mesh = stitch.Mesh(0, 0, verts, tris, [0] * len(tris))
    nb = stitch.neighbours(mesh)
    tr = np.zeros(len(mesh.tris), nvnm.TRI)
    for i, t in enumerate(mesh.tris):
        tr[i] = (t, nb[i], nvnm.FOUND, 0)
    cell_raw = raw_fid(NAV_SELF, split_key(I["fk"])[1])
    fid = raw_fid(NAV_SELF, ids.local(f"navm:{I['space']}:generated"))
    n = nvnm.Nvnm(0, None, cell_raw, np.asarray(mesh.verts, np.float32), tr)
    return {"fid": fid, "nv": n, "space": I["space"], "cell_raw": cell_raw}


def generate_interior_navmesh(I: dict, S: dict, ids: Ids, work: Path, walk=()) -> list[dict]:
    """An interior's navmesh when its source has none: its own collision meshed (recast_refs, with a ground plane),
    and in a room made new from a kit each stair walked as a ramp (stair_ramps; a carried room keeps its mesher as
    it was: ramps over its stairs left islands in Helstrom's jail). walk: the room's walking zones; an island a join
    of theirs ties in (a stair's flight, the floor over it) is reached by that join, so it is kept."""
    rows = [r for r in S["refs"] if r["space"] == I["space"] and not r.get("disabled")
            and (r.get("kind") not in ("marker", "light", "door") or collision_box(r))]
    arrivals = [d["door"]["to_pos"] for d in S["refs"] if (d.get("door") or {}).get("to_space") == I["space"]
                and d["door"].get("to_pos")]
    # a kit's room keeps where one stands on its own door's row, no way out written on the door outside
    arrivals += [d["door"]["arrival"][:3] for d in S["refs"] if d["space"] == I["space"]
                 and len((d.get("door") or {}).get("arrival") or []) >= 3 and d["door"].get("to_space") != I["space"]]
    arrivals += [p for w in walk if w.get("kind") == "join" for p in w["points"]]

    def geometry():
        verts, tris = recast_refs(rows, work, I["space"], ground=True, ramps=bool(I.get("made_new")))
        if I.get("made_new") and tris:
            verts, tris = reached_only(verts, tris, arrivals)
        return verts, tris
    # a room's mesh kept by its own rows, its arrivals and every mesh and code it read (rowcache): a change in another
    # room or outdoors reuses it whole; the shared test makes it afresh and compares (ARGONIA_ROWCACHE_VERIFY)
    from tools.places.draft import rowcache
    verts, tris = rowcache.cached(f"build-room-mesh/{I['space']}", geometry,
                                  args=[rows, arrivals, bool(I.get("made_new")), *own_pieces(rows)], pickled=True)
    return [mesh_navm(I, ids, verts, tris)] if tris else []


def reached_only(verts: list, tris: list, arrivals: list) -> tuple[list, list]:
    """A generated room mesh less its islands no way in reaches (the ground plane's remnants under a room made new,
    walked by nobody, where a walk to a thing standing over one would end): the islands under the arrivals (in plan,
    within 96 in height), else the largest."""
    from tools.places.kit import _components
    comp = _components(tris)
    V = np.asarray(verts, float)
    keep = set()
    for p in arrivals:
        best = None
        for i, t in enumerate(tris):
            a, b, c = V[t[0]], V[t[1]], V[t[2]]
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-9:
                continue
            l1 = ((b[1] - c[1]) * (p[0] - c[0]) + (c[0] - b[0]) * (p[1] - c[1])) / d
            l2 = ((c[1] - a[1]) * (p[0] - c[0]) + (a[0] - c[0]) * (p[1] - c[1])) / d
            if min(l1, l2, 1 - l1 - l2) < -0.02:
                continue
            dz = abs(l1 * a[2] + l2 * b[2] + (1 - l1 - l2) * c[2] - p[2])
            if dz <= 96 and (best is None or dz < best[0]):
                best = (dz, comp[i])
        if best:
            keep.add(best[1])
    if not keep:
        sizes: dict = {}
        for c in comp:
            sizes[c] = sizes.get(c, 0) + 1
        keep = {max(sizes, key=sizes.get)}
    kept = [t for t, c in zip(tris, comp) if c in keep]
    used = sorted({i for t in kept for i in t})
    remap = {o: n for n, o in enumerate(used)}
    return [list(verts[i]) for i in used], [[remap[i] for i in t] for t in kept]


STAIR = re.compile(r"stair", re.I)
RAMP_STEP = 32.0      # the stair's treads read every this along its run
RAMP_INSET = 32.0     # the ramp stands this far in from the stair's side walls
RAMP_LIFT = 24.0      # the most a ramp is lifted over the line of its end treads to clear the nosings (under a climb)


RAMP_TRODDEN = 0.6   # of a stair's straight ramp, the share that lies over its treads (Coldbrine's shaft stair, wound round its pool, far under)


def trodden(pts: np.ndarray, treads: np.ndarray) -> float:
    """The share of a ramp's points with a tread of the stair in plan under or over them, within a riser's height."""
    a, b, c = (treads[None, :, i] for i in range(3))
    q = pts[:, None]
    side = [(v[..., 0] - u[..., 0]) * (q[..., 1] - u[..., 1]) - (v[..., 1] - u[..., 1]) * (q[..., 0] - u[..., 0]) for u, v in ((a, b), (b, c), (c, a))]
    inside = np.all([x >= 0 for x in side], axis=0) | np.all([x <= 0 for x in side], axis=0)
    return float((inside & (np.abs(treads[None, :, :, 2].mean(2) - q[..., 2]) <= RAMP_LIFT + 56.0)).any(1).mean())


def stair_ramps(rows: list[dict], coll_of) -> np.ndarray:
    """A stair walked as Bethesda's hand-laid navmesh walks it: a ramp from its lowest tread to its highest over the
    stair's run, as wide as its treads less RAMP_INSET a side. Its risers stand higher than the agent's climb (the
    Ayleid stairs' rise 40 to 56 a tread), so Recast alone leaves each flight an island. rows: the room's refs; a
    stair is a static or building whose base's editor id names a stair; coll_of(row) -> its collision triangles
    (n, 3, 3) in the room. -> the ramps' triangles (n, 3, 3), wound to face up."""
    from tools.places.draft import io
    edid = {k: (v.get("edid") or "") for k, v in io.catalogue_bases({r["base"] for r in rows}).items()}
    out = []
    for r in rows:
        name = r.get("base_edid") or edid.get(r["base"], "")
        if r.get("kind") not in ("static", "building") or not STAIR.search(name):
            continue
        t = np.asarray(coll_of(r), float).reshape(-1, 3, 3)
        if not len(t):
            continue
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        up = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-9) > 0.6
        C = t[up].mean(1)
        if len(C) < 4:
            continue
        rz = float((r.get("rot") or [0, 0, 0])[2])
        ax, ay = np.cos(-rz), np.sin(-rz)          # the piece's own +X in the room (clockwise turns, Rz(-rz))
        u = (C[:, 0] - r["pos"][0]) * ax + (C[:, 1] - r["pos"][1]) * ay           # along the run
        w = -(C[:, 0] - r["pos"][0]) * ay + (C[:, 1] - r["pos"][1]) * ax          # across it
        mid = np.abs(w) <= max(np.percentile(np.abs(w), 50), 48.0)   # the treads' middle half
        bins = {}
        for uu, zz in zip(u[mid], C[mid, 2]):
            k = int(np.floor(uu / RAMP_STEP))
            bins[k] = max(bins.get(k, -1e9), zz)
        if len(bins) < 3:
            continue
        ks = sorted(bins)
        lo_k, hi_k = min(ks, key=lambda k: bins[k]), max(ks, key=lambda k: bins[k])
        if bins[hi_k] - bins[lo_k] < 48.0 or lo_k == hi_k:
            continue    # no rise: a landing, not a stair
        u0, u1 = (lo_k + 0.5) * RAMP_STEP, (hi_k + 0.5) * RAMP_STEP
        half = max(float(np.percentile(np.abs(w), 95)) - RAMP_INSET, 32.0)
        z0, z1 = bins[lo_k], bins[hi_k]

        def at(uu, ww, z):
            return [r["pos"][0] + uu * ax - ww * ay, r["pos"][1] + uu * ay + ww * ax, z]
        # a strip from the lowest tread to the highest, its ends on the end treads, bowed up (a half sine, at most
        # RAMP_LIFT) just enough to lie over every nosing between (a nosing over the ramp would cut it)
        step = 1 if hi_k > lo_k else -1
        ks_run = list(range(lo_k, hi_k + step, step))
        bow = 0.0
        for i, k in enumerate(ks_run[1:-1], 1):
            s = math.sin(math.pi * i / (len(ks_run) - 1))
            line = z0 + (z1 - z0) * ((k + 0.5) * RAMP_STEP - u0) / (u1 - u0)
            if k in bins and s > 0.2:
                bow = max(bow, (bins[k] - line) / s)
        bow = min(max(bow, 0.0), RAMP_LIFT)
        prof = []
        for i, k in enumerate(ks_run):
            uu = (k + 0.5) * RAMP_STEP
            line = z0 + (z1 - z0) * (uu - u0) / (u1 - u0)
            prof.append((uu, line + bow * math.sin(math.pi * i / (len(ks_run) - 1))))
        strip = [at((ua + ub) / 2, ww, (za + zb) / 2) for (ua, za), (ub, zb) in zip(prof[:-1], prof[1:])
                 for ww in np.linspace(-0.8 * half, 0.8 * half, 5)]
        if trodden(np.asarray(strip), t[up]) < RAMP_TRODDEN:
            continue    # a stair that winds round a well: a straight ramp over it would walk people on air
        for (ua, za), (ub, zb) in zip(prof[:-1], prof[1:]):
            a, b, c, d = at(ua, -half, za), at(ua, half, za), at(ub, half, zb), at(ub, -half, zb)
            for tri in ((a, b, c), (a, c, d)):
                tri = np.asarray(tri, float)
                if np.cross(tri[1] - tri[0], tri[2] - tri[0])[2] < 0:
                    tri = tri[::-1]
                out.append(tri)
    return np.asarray(out, float).reshape(-1, 3, 3)


def components(tris: list) -> np.ndarray:
    """Each triangle's walkable island: triangles sharing an edge are one island."""
    par = list(range(len(tris)))

    def root(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    edge = {}
    for i, t in enumerate(tris):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            k = (min(a, b), max(a, b))
            if k in edge:
                par[root(i)] = root(edge[k])
            else:
                edge[k] = i
    return np.array([root(i) for i in range(len(tris))], np.int64)


ROOM_RULE = "4"  # bump when room_partition's rule changes: its cache is keyed by it


def room_partition(copy_of: str, refs: list[dict], work: Path) -> dict:
    """The rooms of a source cell several houses share (the Build recipe's room rule; no hand numbers): the whole
    cell's collision (doors open) is meshed by our Recast run; a room is the island reached from one of the cell's
    load doors that lead out; every source ref belongs to the door island its position is nearest (islands reached from
    any door of the cell compete, so refs behind a door that leads nowhere stay in no room). Cached under
    out/places/rooms by the source refs' hash. -> {"rooms": {door fk: {"refs": set, "mesh": {verts, tris}}}}."""
    placed_rows = []
    for r in refs:  # the C# reader's rows (fk, base_type) or a bundle's (id, kind): one shape
        if "pos" not in r or r.get("deleted") or r.get("base_type") in ("NPC_", "LVLN") or r.get("kind") in ("actor", "npc"):
            continue
        d = r.get("door") or None
        placed_rows.append({"fk": r.get("fk") or r["id"], "base": r["base"], "pos": r["pos"], "rot": r.get("rot"),
                            "scale": r.get("scale", 1.0), "kind": kind_of(r) if "base_type" in r else r.get("kind"),
                            "out": bool(d) and (d.get("to_space") is not None if "to_space" in d else True),
                            "primitive": r.get("primitive")})
    src, cell = copy_of.split("/", 1)
    stamp = OUT / "bundles" / f"src.{src}" / "bundle.json"  # one key per source cell, whoever asks (drafter, studio, build)
    h = hashlib.sha256(f"{copy_of}|{sha256(stamp) if stamp.exists() else json.dumps([[r['fk'], r['pos']] for r in placed_rows])}|{ROOM_RULE}".encode()).hexdigest()[:20]
    cache = OUT / "rooms" / f"{copy_of.replace('/', '__')}.{h}.json"
    if cache.exists():
        got = json.loads(cache.read_text())
        return {"rooms": {k: {"refs": set(v["refs"]), "mesh": v["mesh"]} for k, v in got["rooms"].items()}}
    solid = [r for r in placed_rows if r["kind"] not in ("marker", "light", "door") or collision_box(r)]
    verts, tris = recast_refs(solid, work, "rooms", ground=False)
    V = np.asarray(verts, np.float64)
    comp = components(tris)
    cen = V[np.asarray(tris)].mean(axis=1)

    def island(p):
        return int(comp[np.argmin(np.linalg.norm(cen - np.asarray(p), axis=1))])
    doors = [r for r in placed_rows if r["kind"] == "door"]
    seed = {r["fk"]: island(r["pos"]) for r in doors}
    out_doors = {r["fk"] for r in doors if r["out"]}
    isl = sorted(set(seed.values()))
    best = np.full(len(placed_rows), np.inf)
    owner = np.full(len(placed_rows), -1)
    P = np.asarray([r["pos"] for r in placed_rows], np.float64)
    for c in isl:
        cc = cen[comp == c]
        d = np.array([np.linalg.norm(cc - p, axis=1).min() for p in P])
        better = d < best
        best[better], owner[better] = d[better], c
    rooms = {}
    for fk in sorted(out_doors):
        c = seed[fk]
        ti = np.nonzero(comp == c)[0]
        used = sorted({int(v) for t in ti for v in tris[t]})
        remap = {o: n for n, o in enumerate(used)}
        rooms[fk] = {"refs": sorted(placed_rows[i]["fk"] for i in np.nonzero(owner == c)[0]),
                     "mesh": {"verts": [verts[i] for i in used], "tris": [[remap[v] for v in tris[t]] for t in ti]}}
    cache.parent.mkdir(parents=True, exist_ok=True)
    tmpf = cache.with_suffix(".tmp")
    tmpf.write_text(json.dumps({"copy_of": copy_of, "rooms": rooms}))
    tmpf.replace(cache)
    return {"rooms": {k: {"refs": set(v["refs"]), "mesh": v["mesh"]} for k, v in rooms.items()}}


def joined_ground(land, touched: set, patched: dict) -> np.ndarray:
    """The ground a place's walking mesh is made on: the world file's (its road beds in it) with the place's own land laid
    over it, on the place's cells and their first ring, which it ships; further out the very ground the world's standing mesh was
    made on, so that those cells come out the world's own. A road bed laid since that mesh was made (8 to 16 units) made
    every cell along the road unlike the world's, out past the last ring, and no join was found."""
    g, ours, out = land.grid, land.finished(), np.array(land.standing(), np.float32)
    for cx, cy in {(x + dx, y + dy) for x, y in touched for dx in (-1, 0, 1) for dy in (-1, 0, 1)}:
        r, c = max((g.cy_top - cy) * 32, 0), max((cx - g.cx0) * 32, 0)
        cell = slice(r, (g.cy_top - cy) * 32 + 33), slice(c, (cx - g.cx0) * 32 + 33)
        out[cell] = ours[cell]
    for (gx, gy), v in patched.items():
        out[g.cy_top * 32 + 32 - gy, gx - g.cx0 * 32] = v * 8.0
    return out


def exterior_navmesh(touched: set, objects, patched: dict, polylines, out: Path, cleared=(), carry=None, walk=(),
                     arrivals=None) -> tuple[list[dict], dict]:
    """tools.navmesh over the window (touched cells + NAV_RING rings) with the place's land and collision, cut
    round everything the world has placed there (its refs shards, as the world's own navmesh is) but the world
    refs the place switches off (`cleared`: their positions); the touched cells and their first ring are ours
    (their seams are re-split at the changed neighbour), the second ring must come out byte-equal to the world's
    own NAVM (the join is then edge for edge). The owner's walking zones outside (`walk`, walk.jsonl rows) are applied
    after the carried mesh and before the seams are linked (walknav.apply_exterior). `arrivals`: a kit place's (or its
    group's) outside door arrivals, given for a kit place alone: the mesh inside its shut shells is dropped (shut_in)."""
    from tools.navmesh import __main__ as nav, meshes, nvnm, stitch, world
    from tools.navmesh import placed as placed_mod
    land = world.Land.load(WORLD_DIR)
    xs = [c[0] for c in touched]
    ys = [c[1] for c in touched]
    past = edge_cells(objects, land) if arrivals is not None else set()
    cells = world.navmesh_cells(land) | past if past else None
    heights = joined_ground(land, touched, patched)

    def rings(n):
        out_, cur = [set(touched)], set(touched)
        for _ in range(n):
            nxt = {(x + dx, y + dy) for x, y in cur for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            out_.append(nxt - cur)
            cur = nxt
        return out_

    # grow the window until its last trusted ring (the one inside the cut edge) matches the world's own NAVM:
    # we ship ring 1 and every cell inside that came out different, so every link out lands on an unchanged mesh
    reach = NAV_RING
    while True:
        box = (min(xs) - reach, min(ys) - reach, max(xs) + reach, max(ys) + reach)
        was = stitch.STACKED, meshes.PROFILE
        stitch.STACKED = True  # decks and steps on a cell line: seams split and linked by height too
        meshes.PROFILE = "NewWorld"  # the world's placed meshes are found by the new world's mod order
        try:
            res = nav.build(out, box, WORLD_DIR, run_check=False, objects=objects, heights=heights, polylines=polylines, land=land,
                            refs=WORLD_DIR / "refs", cleared=cleared, cells=cells)
        finally:
            stitch.STACKED, meshes.PROFILE = was
        pl = res.get("placed") or {}
        # a clear row on a ref the writer places from its own folders (an ecology harvest pod, a critter spawner) is
        # in no shard and never in the navmesh: counted apart, never a mismatch (2026-12-20: 16 harvest pods of the
        # gideon group failed every member's refresh as "not of one build")
        n_clear = len({tuple(float(v) for v in q) for q in cleared})   # a group's members may clear one ref each
        elsewhere = len(placed_mod.unsharded(WORLD_DIR, cleared)) if pl.get("cleared") != n_clear else 0
        if (pl.get("cleared") or 0) + elsewhere < n_clear or pl.get("unresolved"):
            problem(f"navmesh: the world's refs shards hold {pl.get('cleared')} of the {n_clear - elsewhere} world refs the place clears, and "
                    f"{pl.get('unresolved')} of their meshes are not read: the world file and out/newworld/plugin/refs are not of one build")
        built, world_rows = {}, {}
        for p in sorted((out / "navm").glob("cy*.jsonl.gz")):
            for ln in gzip.open(p, "rt"):
                e = json.loads(ln)
                built[(e["x"], e["y"])] = e
        for p in sorted((WORLD_NAV / "navm").glob("cy*.jsonl.gz")):
            cy = int(p.name[2:6])
            if box[1] <= cy <= box[3]:
                for ln in gzip.open(p, "rt"):
                    e = json.loads(ln)
                    world_rows[(e["x"], e["y"])] = e
        R = rings(reach)

        def differ(cells):
            return [c for c in sorted(cells) if (c in built or c in world_rows)
                    and built.get(c, {}).get("navm") != world_rows.get(c, {}).get("navm")]
        inner = set().union(*R[2:reach])          # rings 2 .. reach-1: built far enough from the cut to be trusted
        # what differs through to the last ring by a chain of seams from the place's own cells; a cell unlike the world's
        # apart from them (a road laid since the world's mesh was made) is none of the place's doing and keeps the world's
        last = sorted(R[reach - 1] & shipped_differ(R[0] | R[1], set(differ(inner))))
        if not last or reach >= NAV_RING + 3:
            break
        reach += 1
    nav.drop_inputs(out)
    ring1 = R[0] | R[1]
    seam = {"reach": reach, "placed": {k: pl.get(k) for k in ("refs", "collidable", "fed", "cleared")}, "trusted_cells": sum(1 for c in inner if c in built or c in world_rows),
            "differ": [list(c) for c in differ(inner)], "last_ring_differ": [list(c) for c in last]}
    if seam["last_ring_differ"]:
        problem(f"navmesh: {reach} rings out from the place its cells still come out unlike the world's "
                f"({seam['last_ring_differ'][:6]}): the place's navmesh cannot be joined to the world's edge for edge")
    ship = ring1 | shipped_differ(ring1, {tuple(c) for c in seam["differ"]})
    mine = []
    navi = json.loads((out / "navi.json").read_text())
    nvmis = {}
    from tools.navmesh.esm import subrecords
    import struct
    rec = base64.b64decode(navi["navi"])
    for s, p in subrecords(rec[24:]):
        if s == b"NVMI":
            nvmis[struct.unpack_from("<I", p, 0)[0]] = p
    for c in sorted(ship):
        e = built.get(c)
        if e is None:
            if c in world_rows:  # the world's mesh stays in the game, linked to neighbours that no longer answer it
                problem(f"navmesh: cell {c[0]},{c[1]} has walkable ground in the world and none once the place stands on it")
            continue
        rec = base64.b64decode(e["navm"])
        nv = nvnm.decode(next(p for s, p in subrecords(rec[24:]) if s == b"NVNM"))
        fid = struct.unpack_from("<I", rec, 12)[0]
        mine.append({"fid": fid, "nv": nv, "space": "exterior", "cell": list(c), "nvmi": nvmis.get(fid)})
    kept = []   # the world's own meshes round the shipped ones, which stay in the game as they are
    for c, e in sorted(world_rows.items()):
        if c in ship:
            continue
        rec = base64.b64decode(e["navm"])
        kept.append({"fid": struct.unpack_from("<I", rec, 12)[0], "space": "exterior",
                     "nv": nvnm.decode(next(p for s, p in subrecords(rec[24:]) if s == b"NVNM"))})
    if carry is not None:   # a wholesale place's own mesh in its footprint (carried_navmesh); its links are made below
        seam["carried"] = carry(mine)
    if walk:                # the owner's walking zones (walk.jsonl), after the hand-change rules
        from tools.places import walknav
        seam["walk"] = walknav.apply_exterior(mine, list(walk))
    seam["one_way_unlinked"] = unlink_one_way(mine, kept)
    # a carried cell meets a generated one up to a climb and a detail error apart in height (carrynav.WELD_Z)
    seam["joined_edges"] = join_seams(mine, 48.0 if carry is not None else 32.0)
    if arrivals is not None:
        from tools.places import shut_in
        seam["shut_in"] = shut_in.drop(mine, objects, arrivals)
        own_edge_cells(mine, past)
    return mine, {"box": list(box), "seam": seam}   # never its timings: the result is kept and made again to compare


def edge_cells(objects, land) -> set:
    """The cells past the province's walked edge (the world makes no walking mesh there) that a kit place's solids
    stand in: a quarter built out over the border is walked like the rest of its town."""
    from tools.navmesh import world
    if objects is None or not len(objects):
        return set()
    c = np.floor(np.asarray(objects, float).reshape(-1, 3, 3)[:, :, :2].mean(axis=1) / CELL).astype(int)
    x0, y0, x1, y1 = land.box
    return {(int(x), int(y)) for x, y in np.unique(c, axis=0) if x0 < x < x1 and y0 < y < y1} - world.navmesh_cells(land)


def own_edge_cells(mine: list[dict], cells: set) -> None:
    """The navmeshes of `cells` (edge_cells) become records of ours: the world file has none for them to override, so
    each takes our plugin's index before the number the world would give the cell, and every link into it follows."""
    from tools.navmesh.stitch import SELF
    ours = {n["fid"]: raw_fid(NAV_SELF, n["fid"] & 0xFFFFFF) for n in mine
            if n["space"] == "exterior" and tuple(n["cell"]) in cells and n["fid"] >> 24 == SELF}
    for n in mine:
        links = n["nv"].links
        for j in range(len(links)):
            to = ours.get(int(links[j]["navm"]))
            if to is not None:
                links[j]["navm"] = to
                n["joined"] = True   # its NVMI names the meshes it links to: made again (finish_navmesh)
        if n["fid"] in ours:
            n["fid"], n["nvmi"] = ours[n["fid"]], None


def walk_cells(rows: list[dict]) -> set:
    """The cells an owner's walking zones outside reach (each outline's or join's box, a join's reach round it): the
    build ships them, so the zones are applied to meshes of ours."""
    from tools.places import walknav
    got = set()
    for r in rows:
        pts = r.get("points") if r.get("kind") == "join" else r.get("outline")
        if not pts:
            continue
        pad = walknav.REACH if r.get("kind") == "join" else 0.0
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        got |= {(cx, cy) for cx in range(math.floor((min(xs) - pad) / CELL), math.floor((max(xs) + pad) / CELL) + 1)
                for cy in range(math.floor((min(ys) - pad) / CELL), math.floor((max(ys) + pad) / CELL) + 1)}
    return got


def source_navmesh(P: dict) -> bool:
    """A wholesale place whose walking mesh is its source's own (place.json `wholesale.navmesh: "source"`)."""
    return ((P["place"].get("wholesale") or {}).get("navmesh")) == "source"


def footprint_cells(place: dict) -> set:
    """The cells the footprint's polygon (and the carried triangles' reach past it, 512) overlaps."""
    from tools.places import carrynav as cn
    r = place["radius_m"] * 70 + 512.0
    ax, ay = place["fit"]["anchor"][:2]
    ring = cn.planes(cn.ccw(cn.disk((ax, ay), r)))
    return {(cx, cy) for cx in range(math.floor((ax - r) / CELL), math.floor((ax + r) / CELL) + 1)
            for cy in range(math.floor((ay - r) / CELL), math.floor((ay + r) / CELL) + 1)
            if cn.intersect([(*p, 0.0) for p in cn.cell_box((cx, cy))], ring) is not None}


def drawn_ways(people: list[dict]) -> list[list[tuple]]:
    """The ways drawn by hand into people's stops (a routine stop's `route`, outside), each from the stop before it
    through the drawn points to the stop: the walking mesh under them is the preferred way (Bethesda's preferred-path
    triangles, which the game's pathfinding takes first). Their own stop ends are left to the found way."""
    out = []
    for p in people:
        for st in p.get("routine") or []:
            pts = st.get("route") or []
            if pts and ((st.get("at") or {}).get("space") or "exterior") == "exterior":
                out.append([(float(q[0]), float(q[1]), False) for q in pts])
    return out


def carried_navmesh(mine: list[dict], given: dict, ways=()) -> dict:
    """Write a wholesale place's source navmesh into the shipped cells its footprint touches (place.json
    `wholesale.navmesh: "source"`; docs/design/place-studio.md, Navmesh): inside the footprint the source's own
    triangles (srcnav.place_carry of `given`, what srcnav.carry_inputs takes of the place: carried at the place's one
    transform, ground vertices on our ground), in its zones
    (what was deleted, moved or added by hand, and what re-grounding made too steep) and round it the generated mesh,
    cut on our cell lines and joined with shared vertices (carrynav). Each changed cell's NVNM is replaced whole and its
    links opened; unlink_one_way and join_seams then join every shipped seam edge for edge, as for a generated place."""
    from tools.places import carrynav as cn
    from tools.places.draft import srcnav
    g = srcnav.place_carry(given)
    region = cn.Region(cn.disk(g["centre"], g["radius"]), g["zones"])
    by_cell = {tuple(n["cell"]): n for n in mine if n["space"] == "exterior"}
    ring = cn.planes(region.outer)
    changed = {c for c in by_cell if cn.intersect([(*p, 0.0) for p in cn.cell_box(c)], ring) is not None}
    for tri, _, _ in g["tris"] + g["moved"]:
        changed |= {cell_of(p[0], p[1]) for p in tri}
    missing = sorted(c for c in changed if c not in by_cell)
    for c in missing:
        problem(f"navmesh: the carried mesh reaches cell {c[0]},{c[1]}, which the window does not ship")
    changed -= set(missing)
    outside = sorted({(c[0] + dx, c[1] + dy) for c in changed for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(by_cell))
    if outside:
        problem(f"navmesh: cells {outside[:6]} beside the carried mesh are not shipped: its seams there cannot be joined")
    generated = {}
    for c in changed:
        nv = by_cell[c]["nv"]
        v = np.asarray(nv.verts, float)
        generated[c] = [(v[t].tolist(), int(f)) for t, f in zip(nv.tris["v"].astype(int), nv.tris["flags"])]
    neighbours = {}
    for c, n in by_cell.items():
        if c in changed:
            continue
        v = np.asarray(n["nv"].verts, float)
        x0, y0 = c[0] * CELL, c[1] * CELL
        on = (np.abs(v[:, 0] - x0) < 0.5) | (np.abs(v[:, 0] - x0 - CELL) < 0.5) | (np.abs(v[:, 1] - y0) < 0.5) | (np.abs(v[:, 1] - y0 - CELL) < 0.5)
        neighbours[c] = v[on].tolist()
    on_moved = [lambda t, po=po: srcnav.on_surface(po, t) for po in g["moved_on"]]
    cells, mv = cn.place_cells(g["tris"] + g["moved"], generated, region, g["ground"].water, neighbours, on_moved)
    st = {"cells": len(changed), "carried_in": len(g["tris"]), **g["stats"], **mv, "tris": 0, "carried_tris": 0,
          "slivers": 0, "t_junctions": 0, "nonmanifold_edges": 0, "min_area": None}
    for c in sorted(changed):
        n = by_cell[c]
        cell = cells.get(c)
        if cell is None:
            problem(f"navmesh: cell {c[0]},{c[1]} has no walkable triangle once the carried mesh is written")
            continue
        if ways:
            cn.prefer_along(cell, ways)
        n["nv"] = cn.to_nvnm(cell, n["nv"])
        n["joined"] = True
        n["nvmi"] = None
        s = cell["stats"]
        st["tris"] += s["tris"]
        st["carried_tris"] += sum(1 for t in cell["tags"] if t >= 0)
        st["slivers"] += s["slivers"]
        st["nonmanifold_edges"] += s["nonmanifold_edges"]
        st["t_junctions"] += cn.t_junctions(cell)
        if s["min_area"] is not None:
            st["min_area"] = round(float(min(st["min_area"] or 1e9, s["min_area"])), 2)
    return st


@functools.lru_cache(maxsize=1)
def beds_since_the_mesh() -> dict[tuple[int, int], str]:
    """{cell: a digest of the ground its mesh was made on} for each cell whose ground was patched since the world's walking mesh was
    made (a road's bed): there alone does what joined_ground stands on differ from the world file."""
    from tools.navmesh import world
    land = world.Land.load(WORLD_DIR)
    f = WORLD_DIR / world.PATCHED / "manifest.json"
    if not f.exists():
        return {}
    now, then, g, out = land.finished(), land.standing(), land.grid, {}
    for cx, cy in json.loads(f.read_text())["cells"]:
        (north, south), (west, east) = g.cell_rows(cy), g.cell_cols(cx)
        was = then[north:south + 1, west:east + 1]
        if not np.array_equal(was, now[north:south + 1, west:east + 1]):
            out[cx, cy] = hashlib.sha256(was.tobytes()).hexdigest()[:16]
    return out


def beds_beside(touched: set) -> list:
    """Those of them a place's mesh reaches past its own first ring: a place with none is made as it was before them."""
    far = NAV_RING + 4
    return sorted([*c, d] for c, d in beds_since_the_mesh().items()
                  if 1 < min((max(abs(c[0] - x), abs(c[1] - y)) for x, y in touched), default=far + 1) <= far)


def kept_exterior_navmesh(pid: str, touched: set, objects, patched: dict, polylines, work: Path, cleared, walk, shut,
                          ways, given: dict | None) -> tuple[list[dict], dict]:
    """The outdoor walking mesh of one place, kept by the content of what it was given and every file it read (rowcache): a
    change of the place that moves none of it (a person's spot, a package, a plant) keeps it whole. `given`: a wholesale
    place's own part (srcnav.carry_inputs), which counts by what a walker meets of the place (srcnav.carry_key)."""
    from tools.places.draft import rowcache, srcnav
    carry = functools.partial(carried_navmesh, given=given, ways=ways) if given is not None else None
    return rowcache.cached(
        f"build-navmesh/{pid}", functools.partial(exterior_navmesh, touched, objects, patched, polylines, work, cleared, carry,
                                                  walk, shut),
        args=[sorted(touched), objects, sorted(patched.items()), polylines, cleared,
              srcnav.carry_key(given) if given is not None else False,
              ways, walk, file_sha(WORLD_ESM), *([shut] if shut is not None else []), *(["beds", b] if (b := beds_beside(touched)) else [])],
        pickled=True, work=work, code=MESH_STEP if given is None else None)     # a mesh the generator makes alone, by its declared version


def shipped_differ(ship: set, differ: set) -> set:
    """The cells further out that came out unlike the world's and are shipped: those that touch the shipped block
    along a seam, cell by cell (its seams were built against ours). A cell unlike the world's whose every neighbour
    keeps the world's own mesh keeps the world's too: the world's meshes answer each other edge for edge, and ours
    would answer none of them."""
    got, grow = set(), True
    while grow:
        grow = False
        for c in sorted(differ - got):
            if any((c[0] + dx, c[1] + dy) in ship | got for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                got.add(c)
                grow = True
    return got


def unlink_one_way(navs: list[dict], kept: list[dict] = ()) -> int:
    """Open every edge link of a shipped mesh that the other side does not answer: another shipped mesh (the stitch
    can leave a few), or one of the world's meshes round them that stays as it is (`kept`: a link the ring's build
    made into its own copy of that mesh, which the world's does not have); join_seams then pairs the shipped edges
    again edge for edge. Returns how many links were opened."""
    from tools.navmesh import nvnm
    by_fid = {n["fid"] & 0xFFFFFF: n for n in navs if n["space"] == "exterior"}
    others = {n["fid"] & 0xFFFFFF: n for n in kept if n["fid"] & 0xFFFFFF not in by_fid}

    def answers(o, tt, fid, i):
        t = o["nv"].tris[tt]
        return any(t["flags"] & nvnm.EDGE_LINK[q] and int(o["nv"].links[t["e"][q]]["navm"]) & 0xFFFFFF == fid
                   and int(o["nv"].links[t["e"][q]]["tri"]) == i for q in range(3))
    drop = []
    for f, n in by_fid.items():
        nv = n["nv"]
        for i, t in enumerate(nv.tris):
            for k in range(3):
                if not t["flags"] & nvnm.EDGE_LINK[k]:
                    continue
                L = nv.links[t["e"][k]]
                o = by_fid.get(int(L["navm"]) & 0xFFFFFF) or others.get(int(L["navm"]) & 0xFFFFFF)
                tt = int(L["tri"])
                if o is not None and (not 0 <= tt < len(o["nv"].tris) or not answers(o, tt, f, i)):
                    drop.append((n, i, k))
    for n, i, k in drop:
        n["nv"].tris["e"][i][k] = -1
        n["nv"].tris["flags"][i] &= ~nvnm.EDGE_LINK[k] & 0xFFFF
        n["joined"] = True
    for n in {id(n): n for n, _, _ in drop}.values():
        prune_links(n["nv"])
    return len(drop)


def prune_links(nv) -> int:
    """Drop every edge link no triangle edge names (an opened link's row), renumbering the rest: the NVNM's link table
    and the NVMI's list of linked navmeshes, read from it, then say only what is joined. Returns how many went."""
    from tools.navmesh import nvnm
    if not len(nv.tris) or not len(nv.links):
        return 0
    linked = [(nv.tris["flags"] & nvnm.EDGE_LINK[k]) != 0 for k in range(3)]
    used = np.unique(np.concatenate([nv.tris["e"][linked[k], k] for k in range(3)]).astype(np.int64))
    used = used[(used >= 0) & (used < len(nv.links))]
    gone = len(nv.links) - len(used)
    if gone:
        remap = -np.ones(len(nv.links), np.int64)
        remap[used] = np.arange(len(used))
        for k in range(3):
            nv.tris["e"][linked[k], k] = remap[nv.tris["e"][linked[k], k]]
        nv.links = nv.links[used].copy()
    return gone


SEAM_SNAP = 1.0  # two border vertices on one cell line closer than this along it are one vertex; farther, one splits


def split_seam_edge(nv, i: int, k: int, m) -> int:
    """Split triangle i's edge k (a to b) at the point m on it: i keeps a to m, a new triangle takes m to b with i's
    old edge from b, and the triangle across that edge is told. Returns the new triangle's index."""
    from tools.navmesh import nvnm
    nv.verts = np.vstack([nv.verts, np.asarray(m, nv.verts.dtype)[None]])
    vm = len(nv.verts) - 1
    t = nv.tris[i].copy()
    k1, k2 = (k + 1) % 3, (k + 2) % 3
    b, c = int(t["v"][k1]), int(t["v"][k2])
    j = len(nv.tris)
    nt = t.copy()
    nt["v"][k], nt["v"][k1], nt["v"][k2] = vm, b, c
    nt["e"][k], nt["e"][k1], nt["e"][k2] = -1, t["e"][k1], i
    nt["flags"] = int(t["flags"]) & ~(nvnm.EDGE_LINK[k] | nvnm.EDGE_LINK[k2]) & 0xFFFF
    t["v"][k1] = vm
    t["e"][k1] = j
    t["flags"] = int(t["flags"]) & ~nvnm.EDGE_LINK[k1] & 0xFFFF
    nv.tris[i] = t
    nv.tris = np.append(nv.tris, nt[None])
    nb = int(nt["e"][k1])
    if nb >= 0 and not nt["flags"] & nvnm.EDGE_LINK[k1]:  # the triangle across b to c now meets the new one
        for q in range(3):
            T = nv.tris[nb]
            if int(T["e"][q]) == i and not T["flags"] & nvnm.EDGE_LINK[q] and {int(T["v"][q]), int(T["v"][(q + 1) % 3])} == {b, c}:
                nv.tris["e"][nb][q] = j
    return j


def join_seams(navs: list[dict], tol_z: float = 32.0) -> int:
    """Join, edge for edge, every open edge on the seam between two shipped cells to the matching open edge across it
    (heights within tol_z): a portal link both ways. The two sides' border vertices are matched first: a vertex of one
    side that falls inside an open edge of the other, more than SEAM_SNAP from its ends, splits that edge there, so
    the sides meet one edge to one edge (a side split where the other is not would leave the extra piece open).
    Returns how many pairs joined."""
    from tools.navmesh import nvnm
    by_cell = {tuple(n["cell"]): n for n in navs if n["space"] == "exterior"}

    def open_edges(n, line_axis, line_v):
        """The mesh's open edges lying on one cell line: (the edge's span along the line, triangle, edge, mean height)."""
        nv, out = n["nv"], []
        v = np.asarray(nv.verts, np.float64)
        for k in range(3):
            a, b = v[nv.tris["v"][:, k]], v[nv.tris["v"][:, (k + 1) % 3]]
            on = (nv.tris["e"][:, k] == -1) & ((nv.tris["flags"] & nvnm.EDGE_LINK[k]) == 0) \
                & (np.abs(a[:, line_axis] - line_v) < 1) & (np.abs(b[:, line_axis] - line_v) < 1)
            for i in np.flatnonzero(on):
                key = tuple(sorted((round(float(a[i, 1 - line_axis])), round(float(b[i, 1 - line_axis])))))
                out.append((key, int(i), k, (float(a[i, 2]) + float(b[i, 2])) / 2))
        return sorted(out)

    def match_vertices(n, o, axis, line_v):
        """Split n's open edges on the line at o's border vertices inside them (at a like height). Returns how many."""
        nv, done = n["nv"], 0
        pts = {}
        ov = np.asarray(o["nv"].verts, np.float64)
        for _, j, q, _ in open_edges(o, axis, line_v):
            for w in (o["nv"].tris["v"][j][q], o["nv"].tris["v"][j][(q + 1) % 3]):
                pts[int(w)] = ov[int(w)]
        # a vertex's snap: SEAM_SNAP, or under half the way to the next border vertex of its own side, so two vertices
        # o keeps apart (a sliver edge on the seam) are told apart here too and the sliver gets its own partner
        us = sorted((float(p[1 - axis]), w) for w, p in pts.items())
        snap = {}
        for r, (u, w) in enumerate(us):
            gaps = [abs(u - us[r + d][0]) for d in (-1, 1) if 0 <= r + d < len(us)]
            snap[w] = min([SEAM_SNAP] + [g / 2 - 0.01 for g in gaps if g / 2 - 0.01 > 0.01])
        for _, i, k, _ in open_edges(n, axis, line_v):
            v = np.asarray(nv.verts, np.float64)
            a, b = v[nv.tris["v"][i][k]], v[nv.tris["v"][i][(k + 1) % 3]]
            lo, hi = sorted((a[1 - axis], b[1 - axis]))
            for w, p in pts.items():
                u = p[1 - axis]
                if lo + snap[w] < u < hi - snap[w]:
                    f = (u - a[1 - axis]) / (b[1 - axis] - a[1 - axis])
                    m = a + f * (b - a)
                    if abs(m[2] - p[2]) <= tol_z:
                        m[axis] = line_v
                        split_seam_edge(nv, i, k, m)
                        n["joined"] = True
                        return 1  # the edges changed: look again
        return done

    def link(n, i, k, fid, ti):
        nv = n["nv"]
        nv.links = np.append(nv.links, np.array([(nvnm.PORTAL, fid, ti)], nvnm.LINK))
        nv.tris["e"][i][k] = len(nv.links) - 1
        nv.tris["flags"][i] |= nvnm.EDGE_LINK[k]
        n["joined"] = True

    joined = 0
    for (cx, cy), n in sorted(by_cell.items()):
        for axis, o_cell in ((0, (cx + 1, cy)), (1, (cx, cy + 1))):
            o = by_cell.get(o_cell)
            if o is None:
                continue
            v = (cx + 1) * CELL if axis == 0 else (cy + 1) * CELL
            while match_vertices(n, o, axis, v) + match_vertices(o, n, axis, v):
                pass
            mine_e, theirs = open_edges(n, axis, v), open_edges(o, axis, v)
            # pair by the longest shared stretch of seam at a like height (the two sides may split the seam differently)
            pairs = []
            for ka, i, k, za in mine_e:
                for kb, j, q, zb in theirs:
                    ov = min(ka[1], kb[1]) - max(ka[0], kb[0])
                    if ov > 0 and abs(za - zb) <= tol_z and ov >= 0.5 * min(ka[1] - ka[0], kb[1] - kb[0]):
                        pairs.append((-ov, i, k, j, q))
            used_a, used_b = set(), set()
            for _, i, k, j, q in sorted(pairs):
                if (i, k) in used_a or (j, q) in used_b:
                    continue
                used_a.add((i, k))
                used_b.add((j, q))
                link(n, i, k, o["fid"], j)
                link(o, j, q, n["fid"], i)
                joined += 1
    return joined


def let_go() -> None:
    """What planning read and keeps in memory, dropped before the writer runs beside this process: the plans are on the disk
    and the writer reads them there. What is asked again is read again."""
    import functools
    import gc
    from tools.navmesh import meshes
    NAV_INPUTS[0] = None
    for o in gc.get_objects():
        if isinstance(o, functools._lru_cache_wrapper) and (getattr(o, "__module__", None) or "").startswith("tools."):
            o.cache_clear()
    from tools.places import draft_bundle, neighbour_land
    from tools.places.assets import resolve
    draft_bundle._catalogue.clear()
    neighbour_land._cache.clear()
    meshes._RESOLVERS.clear()
    resolve._default = None
    meshes.let_go()


NAV_INPUTS: list = [None]      # the plan's own navmesh inputs (navgroup), saved beside its plan
IDS_KEPT_FOR: list = [None]     # the places whose new form ids this run writes into their files (None: every one it plans)
INPUTS_ONLY: list = [False]     # plan only as far as the navmesh inputs (a group neighbour's, navgroup)


def save_ids(pid: str, ids) -> None:
    """A place's new form ids into its own files; a draft check's named place alone (a neighbour's serve its write only)."""
    if IDS_KEPT_FOR[0] is None or pid in IDS_KEPT_FOR[0]:
        ids.save()


def exterior_doors(S: dict) -> list[dict]:
    """The place's exterior load doors with the point one arrives at by each (its partner's teleport): what a group's
    exterior meshes need of a member to cut their door triangles."""
    by_fk = {r["fk"]: r for r in S["refs"]}
    out = []
    for r in S["refs"]:
        t = r.get("teleport")
        if not t or r.get("kind") == "marker" or r["space"] != "exterior" or t["to"] not in by_fk:
            continue
        out.append({"id": r["id"], "fk": r["fk"], "to": t["to"], "at": by_fk[t["to"]]["teleport"]["pos"]})
    return out


def neighbour_inputs(q: str, places: Path, out: Path) -> dict:
    """A group neighbour's navmesh inputs: stored ones made from its present place files, else planned here alone."""
    from tools.places import navgroup
    files = built_files(places / q)
    got, where = navgroup.find_inputs(q, files, [out, navgroup.MAIN_OUT, navgroup.READY_OUT])
    if got is not None:
        log(f"navmesh group: {q}'s inputs from {where}")
        return got
    log(f"navmesh group: NO STORED INPUTS of {q} for its present place files: planning its navmesh inputs here")
    if os.environ.get("ARGONIA_NAV_INPUTS_CHILD") != "1":
        # planned in a process of its own, so what a neighbour's plan loads (its people, stock, catalogue) is let go
        # before this place's navmesh: a giovesse refresh's parent held Gideon's and South Watch's plans, 2 GB
        import subprocess
        r = subprocess.run([sys.executable, "-c", "import sys; from pathlib import Path; from tools.places import build as B; "
                            "B.neighbour_inputs(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))", q, str(places), str(out)],
                           env={**os.environ, "ARGONIA_NAV_INPUTS_CHILD": "1"}, cwd=str(ROOT), stderr=subprocess.PIPE, text=True)
        print(r.stderr or "", end="", file=sys.stderr, flush=True)
        got, where = navgroup.find_inputs(q, files, [out])
        if r.returncode == 0 and got is not None:
            return got
        if r.returncode == 1 and (r.stderr or "").strip():   # its own error, which a second plan would only meet again
            raise NeighbourFailed(q, r.stderr.strip().splitlines()[-1].strip())
        log(f"navmesh group: {q}'s inputs child failed (rc {r.returncode}): planning them in this process")
    was = list(PROBLEMS), dict(STEP_TIMES), INPUTS_ONLY[0], NAV_INPUTS[0]
    INPUTS_ONLY[0] = True
    try:
        got = plan_place(q, places / q, out, False, plan_only=True).get("inputs") or {
            "touched": [], "objects": [], "patched": {}, "polylines": [], "cleared": [], "walk": [], "doors": []}
    finally:
        # the neighbour's plan set NAV_INPUTS to its own: this place's are put back, or its stored inputs are the
        # neighbour's (2026-12-20: Giovesse's navinputs.pkl held South Watch's, one cleared row and its walk)
        PROBLEMS[:], INPUTS_ONLY[0], NAV_INPUTS[0] = was[0], was[2], was[3]
        STEP_TIMES.clear()
        STEP_TIMES.update(was[1])
    navgroup.save_inputs(out / "navinputs" / q, got, files)
    return got


# The outside mesh the generator makes is kept (rowcache) by its true inputs: what it is given (the touched cells, the solids'
# triangles, the patched ground, the roads and paths, the cleared refs, the walking zones, the outside arrivals), the world
# file, every file it reads (the refs shards, the world's land and mesh, each model), and its method, by this step's
# declared version in tools/output_versions.json. The version is bumped by hand when the method changes what comes out;
# tools/places/meshcode.py says when the method's code moved, and its test is red until that is answered.
MESH_STEP = "places-navmesh"


def group_navmesh(pid: str, members: list[str], mine_in: dict, places: Path, out: Path, world_raw: int):
    """The group's one exterior mesh (navgroup): made over the union of the members' inputs, the generator reusing
    every cell whose own inputs held, finished with every member's exterior doors, each cell's row kept once in the
    group's store with the member that carries it. Returns (the store's rows file, nav info, notes)."""
    from tools.places import navgroup
    from tools.places.draft import rowcache
    parts = {pid: mine_in}
    for q in members:
        if q != pid:
            parts[q] = neighbour_inputs(q, places, out)
    land_cells = {(math.floor(g[0] / 32), math.floor(g[1] / 32)) for d in parts.values() for g in d["patched"]}
    U = navgroup.union(parts, navgroup.owners(land_cells, members, places))
    gdir = navgroup.store_dir(out, members)
    arrivals = sorted([float(x) for x in d["at"][:3]] for d in U["doors"])
    args = [sorted(U["touched"]), U["objects"], sorted(U["patched"].items()), U["polylines"], U["cleared"],
            U["walk"], file_sha(WORLD_ESM), arrivals]

    def make():
        from tools.places import edits
        edits.PEOPLE_LAZY = True
        try:
            return exterior_navmesh(set(U["touched"]), U["objects"], U["patched"], U["polylines"], gdir, U["cleared"],
                                    None, U["walk"], arrivals)
        finally:
            edits.PEOPLE_LAZY = False
    ext, info = rowcache.cached(f"build-navmesh/group.{'+'.join(members)}", make, args=args, pickled=True, work=gdir,
                                code=MESH_STEP)
    refs = []
    for d in U["doors"]:   # each exterior door and the point one arrives at by it (finish_navmesh's lookup)
        refs.append({"id": d["id"], "fk": d["fk"], "space": "exterior", "teleport": {"to": d["to"]}})
        refs.append({"id": d["id"] + ":to", "fk": d["to"], "space": "partner", "kind": "marker", "teleport": {"pos": d["at"]}})
    rows, notes = finish_navmesh(ext, {"refs": refs}, world_raw)
    own = navgroup.owners({tuple(r["cell"]) for r in rows}, members, places)
    key = hashlib.sha256(pickle.dumps(args, protocol=5)).hexdigest()
    store = navgroup.save_rows(out, members, rows, own, key)
    info["group"] = {"members": members, "cells": len(rows), "carried": sum(1 for c in own.values() if c == pid)}
    return store, info, notes


def finish_navmesh(navs: list[dict], S: dict, world_fid: int, doors_in: str | None = None) -> tuple[list[dict], list[str]]:
    """Door triangles both sides; then each NAVM record and its NVMI. `doors_in` "interior": only the doors inside
    rooms (a group's exterior meshes take their doors in group_navmesh)."""
    from tools.navmesh import nvnm
    doors_of: dict[int, list[int]] = {}
    by_space: dict[str, list[dict]] = {}
    by_cell: dict[tuple, dict] = {}
    for n in navs:
        by_space.setdefault(n["space"], []).append(n)
        if n["space"] == "exterior":
            by_cell[tuple(n["cell"])] = n
    by_fk = {r["fk"]: r for r in S["refs"]}
    notes = []
    for r in S["refs"]:
        t = r.get("teleport")
        if not t or r.get("kind") == "marker":
            continue  # a prison marker's teleport is an arrest's, never a way people walk: no door triangle
        if doors_in == "interior" and r["space"] == "exterior":
            continue
        at = by_fk[t["to"]]["teleport"]["pos"]  # one arrives by r through the partner: the partner's marker stands by r
        if r["space"] == "exterior":  # the arrival's own cell first, then the cells round it (an arrival by a cell line)
            cx, cy = cell_of(at[0], at[1])
            cand = [by_cell[c] for c in [(cx, cy)] + [(cx + dx, cy + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
                    if c in by_cell]
        else:
            cand = by_space.get(r["space"], [])
        # the mesh that holds the triangle nearest the arrival: an interior may have several, a cell line may run by
        near = [(tri_near(n["nv"], at)[1], i) for i, n in enumerate(cand)]
        near = [x for x in near if x[0] < float("inf")]
        if not near:
            notes.append(f"door {r['id']}: no navmesh under its arrival point")
            continue
        n = cand[min(near)[1]]
        if add_door_tri(n["nv"], nav_fid(r["fk"]), at) >= 0:
            doors_of.setdefault(n["fid"], []).append(nav_fid(r["fk"]))
    out = []
    for n in navs:
        nv = n["nv"]
        nvnm.build_grid(nv)
        centre = nv.verts.mean(axis=0) if len(nv.verts) else np.zeros(3)
        doors = doors_of.get(n["fid"], [])
        if n["space"] == "exterior":
            mi = n["nvmi"]
            if mi is None or doors or n.get("joined"):  # rebuild the NVMI with the doors and joins: same layout as the stitch's
                edge = sorted({int(x) for x in nv.links["navm"]})
                pref = float(np.mean((nv.tris["flags"] & nvnm.PREFERRED) > 0)) if len(nv.tris) else 0.0
                mi = nvnm.nvmi(n["fid"], centre, edge, doors, world_fid, tuple(n["cell"]), preferred=pref)
        else:
            edge = sorted({int(x) for x in nv.links["navm"]})
            mi = nvmi_interior(n["fid"], n["cell_raw"], centre, edge, doors)
        out.append({"space": n["space"], "cell": n.get("cell"), "record": navm_record(n["fid"], nvnm.encode(nv)),
                    "nvmi": base64.b64encode(mi).decode(), "tris": int(len(nv.tris)), "doors": len(doors)})
    return out, notes


def walked_through(r: dict) -> bool:
    """A gate (a door that leads nowhere else, with no collision box of its own) is walked through: Skyrim's navmesh
    runs under its doors and an actor opens them, so the navmesh is never cut round one."""
    return r.get("kind") == "door" and not r.get("door") and collision_box(r) is None


def collision_objects(refs: list[dict]):
    rows = []
    for r in refs:
        box = collision_box(r)
        if r["space"] != "exterior" or (r.get("kind") not in SOLID_KINDS and box is None) or r.get("disabled"):
            continue
        if walked_through(r):
            continue
        f, local = split_key(r["base"])
        rows.append({"base": f"{local:06X}:{f}", "pos": r["pos"], "rot": r["rot"], "scale": r.get("scale", 1.0), "formKey": r["fk"],
                     "box": box})
    if not rows:
        return None, {"refs": 0}
    from tools.places.draft import rowcache   # kept by the pieces it was given and the meshes it read
    return rowcache.cached("build-collision", lambda: place_collide(rows), args=[*rows, *own_pieces(rows)], pickled=True)


def own_pieces(rows: list[dict]) -> list:
    """[{base: (editor id, model)}] of our own pieces among `rows`, [] with none: what a kept mesh was made from beside
    the files it read. Their table is read once a process, before any kept result records its reads, so a mesh made
    without a kit's rows stood after they came (Highwater's cavern, 2026-12-25)."""
    from tools.places import own_bases
    keys = {r["base"] for r in rows}
    keys |= {f"{own_bases.PLUGIN}:{k.split(':')[0]}" for k in keys if k.endswith(":" + own_bases.PLUGIN)}
    if not any(own_bases.is_own(k) for k in keys):
        return []
    got = {b["key"]: (b["edid"], b["model"]) for b in own_bases.own_rows() if b["key"] in keys}
    return [{k: got.get(k) for k in sorted(keys) if own_bases.is_own(k)}]


def place_collide(rows: list[dict]):
    """`placed.collide` of a place's refs, outdoors or in a room: a place's mod meshes and bases are found by the new
    world's mod order (a room copied from a mod is meshed from its own pieces' collision, never from the few vanilla
    ones alone). Our own bases (ArgoniaOwn.esp, built with the places, never in the game's data) are meshed from their
    own models' collision, as the source pieces they copy are."""
    from tools.navmesh import meshes, placed
    from tools.navmesh.__main__ import game_data
    was, meshes.PROFILE = meshes.PROFILE, "NewWorld"
    try:
        return placed.collide(rows, game_data(), own_collision_models())
    finally:
        meshes.PROFILE = was


def own_collision_models() -> dict[str, str]:
    """Our own bases' models by the collide rows' base key (`<local:06X>:ArgoniaOwn.esp`)."""
    from tools.places import own_bases
    out = {}
    for b in own_bases.own_rows():
        f, local = split_key(b["key"])
        out[f"{local:06X}:{f}"] = b["model"]
    return out


# ---- one place --------------------------------------------------------------------------------------------------------

def plan_place(pid: str, pdir: Path, out: Path, no_navmesh: bool, plan_only: bool = False) -> dict:
    import shutil
    import tempfile
    (out / "tmp").mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f"{pid}.", dir=out / "tmp"))  # this run's own: runs side by side never collide
    try:
        return _plan_place(pid, pdir, out, no_navmesh, plan_only, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---- shrines ----------------------------------------------------------------------------------------------------

SHRINE = {  # the vanilla blessing, measured on Skyrim.esm's TempleBlessingScript shrines
    "spell_from": "Skyrim.esm:0FB999",      # AltarStendarrSpell: Self, Fire and Forget, a fortify effect for 28800 s, then Cure Disease 25
    "mgef_from": "Skyrim.esm:0FB991",       # FortifyBlockFFSelf: Fire and Forget, Self, 28800 s; its keyword + DispelWithKeywords make blessings replace each other
    "swap_effect": "Skyrim.esm:0FB991",     # the spell's fortify effect, replaced by ours
    "remove_msg": "Skyrim.esm:10E4F9",      # AltarRemoveMsg, shared by every vanilla shrine
    "magnitude": 10, "duration": 28800,     # vanilla: 25 for Health, Magicka, Stamina; 10 for every other blessed value
    "activator": "Hist", "spell": "Blessing of the Hist", "message": "You are blessed by the Hist.",
    "effect_text": "Resist <mag>% of disease for <dur> seconds.",
}
# What a record's blessing gives, in the words of its shrine-blessing give: words -> (actor value, name, magnitude,
# effect text). Vanilla's magnitudes: 25 for Health, Magicka, Stamina; 10 for every other blessed value.
BLESSING_WORDS = [
    (r"water ?breathing", ("WaterBreathing", "Waterbreathing", 10, "Can breathe underwater for <dur> seconds.")),
    (r"resist(?:ance to)? poison", ("PoisonResist", "Resist Poison", 10, "Resist <mag>% of poison for <dur> seconds.")),
    (r"resist(?:ance to)? disease", ("ResistDisease", "Resist Disease", 10, SHRINE["effect_text"])),
    (r"resist(?:ance to)? fire", ("ResistFire", "Resist Fire", 10, "Resist <mag>% of fire damage for <dur> seconds.")),
    (r"fortify health", ("Health", "Fortify Health", 25, "Health is increased by <mag> points for <dur> seconds.")),
    (r"regenerates? stamina", ("StaminaRate", "Fortify Stamina Regen", 10,
                               "Stamina regenerates <mag>% faster for <dur> seconds.")),
    (r"fortify alchemy", ("AlchemyModifier", "Fortify Alchemy", 10, "Potions you make are <mag>% stronger for <dur> seconds.")),
    (r"fortify heavy armou?r", ("HeavyArmorModifier", "Fortify Heavy Armor", 10,
                                "Heavy Armor skill is increased by <mag> points for <dur> seconds.")),
]
RACE_CLAUSE = re.compile(r"\bfor an? (Argonian)\b", re.I)    # "..., and for an Argonian, ..., a blessing of X"
RACE_FORM = {"argonian": "Skyrim.esm:013740"}               # ArgonianRace


def blessing_effects(detail: str | None) -> list[dict]:
    """The effects a shrine's blessing gives, read from the record's shrine-blessing words in the order said: each
    {actor_value, name, magnitude, text, race?, race_is?}. Words after "for an Argonian" give that race alone and the
    words before it every other race. Nothing named: vanilla's shape on Resist Disease."""
    detail = detail or ""
    m = RACE_CLAUSE.search(detail)
    parts = [(detail[:m.start()], m.group(1).lower(), False), (detail[m.end():], m.group(1).lower(), True)] if m \
        else [(detail, None, None)]
    out = []
    for text, race, race_is in parts:
        found = sorted((mm.start(), v) for pat, v in BLESSING_WORDS for mm in [re.search(pat, text, re.I)] if mm)
        for _, (av, name, mag, txt) in found:
            row = {"actor_value": av, "name": name, "magnitude": mag, "text": txt}
            if race:
                row.update(race=RACE_FORM[race], race_is=race_is)
            out.append(row)
    if not out:
        out = [{"actor_value": "ResistDisease", "name": "Resist Disease", "magnitude": SHRINE["magnitude"],
                "text": SHRINE["effect_text"]}]
    return out


def plan_shrines(P: dict, S: dict, ids: Ids) -> list[dict]:
    """Each shrine of place.json stations (the Hist `found` there: the source's own, one the agent placed by hand, or
    the one the tools `added`) becomes the vanilla temple shrine: the ref keeps its id and form key, its base becomes
    an activator of ours with the old base's model and TempleBlessingScript, whose blessing is a spell of ours (what
    the record's shrine-blessing give names, `blessing_effects`, each at a fixed magnitude for eight hours, an effect
    for one race conditioned on it), a message of ours and vanilla's remove message."""
    from tools.places import people as ppl
    out = []
    pid_ = P["place"]["place_id"]
    detail = next((g.get("detail") for g in jsonl(DB / "place_give.jsonl")
                   if g["place_id"] == pid_ and g["give_kind_id"] == "shrine-blessing"), None)
    effects = blessing_effects(detail)
    stn = P["place"].get("stations") or {}
    shrine_ids = list(dict.fromkeys(list((stn.get("found") or {}).get("shrine") or [])
                                    + [r.get("id") for r in stn.get("added") or [] if r.get("station") == "shrine"]))
    for i, sid in enumerate(shrine_ids):
        ref = S["by_id"].get(sid)
        if ref is None:
            problem(f"place.json: stations shrine {sid} is not a ref of the place")
            continue
        n = ppl._edid(ref["id"])
        pid = ids.path.parent.name
        acti, spel, mesg, mgef = (ids(f"{k}:shrine:{ref['id']}") for k in ("acti", "spel", "mesg", "mgef"))
        out.append({
            "ref": ref["fk"], "ref_id": ref["id"],
            "activator": {"fk": acti, "edid": f"ANP_{pid}_Shrine_{n}", "name": SHRINE["activator"], "model_from": ref["base"],
                          "scripts": [{"name": "TempleBlessingScript", "props": [
                              {"name": "TempleBlessing", "type": "object", "value": spel},
                              {"name": "BlessingMessage", "type": "object", "value": mesg},
                              {"name": "AltarRemoveMsg", "type": "object", "value": SHRINE["remove_msg"]}]}]},
            "mgefs": [{"fk": mgef if k == 0 else ids(f"mgef:shrine:{ref['id']}:{e['actor_value']}"),
                       "edid": f"ANP_{pid}_{e['actor_value']}FFSelf" + (f"_{n}" if k or i else ""), "from": SHRINE["mgef_from"],
                       "actor_value": e["actor_value"], "name": e["name"], "description": e["text"],
                       "magnitude": e["magnitude"], "race": e.get("race"), "race_is": e.get("race_is")}
                      for k, e in enumerate(effects)],
            "spell": {"fk": spel, "edid": f"ANP_{pid}_Blessing_{n}", "name": SHRINE["spell"], "from": SHRINE["spell_from"],
                      "swap_effect": SHRINE["swap_effect"], "duration": SHRINE["duration"]},
            "message": {"fk": mesg, "edid": f"ANP_{pid}_BlessingMsg_{n}", "text": SHRINE["message"]},
        })
        ref["base"] = acti  # last: the navmesh and the clearance read the old base's model
    return out


# ---- travel -----------------------------------------------------------------------------------------------------

TRAVEL = {  # vanilla's carriage (Skyrim.esm DialogueCarriageSystem), measured: a start-game-enabled quest holding the
    # topics; each destination's INFO gates on the player's gold and runs a fragment that takes the fare and
    # fast-travels (Game.FastTravel, which works with map travel off, as the carriages do in Survival). One compiled
    # script (papyrus/TIF_ARG_BoatTravel.psc) serves every line of every mode; its properties are set per INFO.
    # Each destination's topic has a second line after the ride, with no gold condition, as each of vanilla's
    # carriage destinations does: the player short of the fare is told it, so the choice is always there to take.
    # Its words are the operator's own (FARE_SHORT).
    "script": "TIF_ARG_BoatTravel", "gold": "Skyrim.esm:00000F", "quest_name": "Passage",
    "lines": {
        "boat": {"hub": "I need passage.", "hub_reply": "Where to? Say the name.",
                 "prompt": "Take me to {name} ({fare} gold).", "reply": "{name}, then. Sit low in the boat."},
        "coach": {"hub": "I need a ride.", "hub_reply": "We keep to the old road. Where to?",
                  "prompt": "Take me to {name} ({fare} gold).", "reply": "{name}, then. Climb up and hold on."},
        "rootworm": {"hub": "I would ride the rootworm.", "hub_reply": "The worm follows the roots. Which tree?",
                     "prompt": "To the tree at {name} ({fare} gold).", "reply": "{name}. Breathe out. Do not fight it.",
                     # the passage as vanilla's carriage does it (CarriageSystemScript: fade out, hold, move, fade back),
                     # with a camera shake (Game.ShakeCamera) and a box of text while the screen is held black; the
                     # imods are Skyrim.esm's, measured by editor id: FadeToBlackImod 0F756D, FadeToBlackHoldImod
                     # 0F756E, FadeToBlackBackImod 0F756F
                     "journey": "The rootworm takes you into its mouth. Then there is only the dark, and warm mud pressing on every side. You feel the worm drive itself through the tunnels among the Hist's roots, faster than any boat could carry you. At last it turns upward. Light breaks through the mud above you.",
                     "shake": 0.5},
    },
}


TRAVEL_IMODS = {"FadeOut": "Skyrim.esm:0F756D", "FadeHold": "Skyrim.esm:0F756E", "FadeBack": "Skyrim.esm:0F756F"}


FARE_SHORT = ROOT / "newworld" / "sources" / "travel" / "fare_short.json"
COMMA_AND = re.compile(r"(?i)\w,\s+and\s+(?:I|you|he|she|it|we|they|the|this|that|there|nobody|no one|her|his|its|their|my|your)\b")


def fare_short_lines(path: Path = FARE_SHORT) -> dict[str, str]:
    """Each travel operator's own words to a player short of the fare, by person id ({fare} the route's fare)."""
    return json.loads(path.read_text())["lines"] if path.exists() else {}


def fare_short_problems(lines: dict[str, str]) -> list[str]:
    """Every operator says it differently: no two lines alike, each names the fare, none joins two clauses by a comma
    and "and" (owner, chat, 2026-12-07)."""
    out, seen = [], {}
    for who, line in lines.items():
        if "{fare}" not in line:
            out.append(f"{who}: the fare-short line does not name the fare ({{fare}})")
        if COMMA_AND.search(line):
            out.append(f"{who}: two clauses joined by a comma and \"and\": {line!r}")
        key = re.sub(r"\W+", " ", line.lower()).strip()
        if key in seen:
            out.append(f"{who}: says the same fare-short line as {seen[key]}: {line!r}")
        seen.setdefault(key, who)
    return out


def arrival(dest: str, markers: dict) -> str | None:
    """Where a passage to a place lands: the place's map marker in the world ESM (every settlement has one, on its
    ground); None when the world gives none, and the route then waits on that place."""
    return markers.get("ANW_MapMarker_" + dest.replace("-", "_"))


XMARKER_HEADING = "Skyrim.esm:000034"


def arrival_id(dest: str, mode: str) -> str:
    """The id of the ref a ride of `mode` comes up at in `dest`: helstrom.ARRIVALROOTWORM."""
    return f"{dest}.ARRIVAL{mode.upper()}"


def stop_arrival(dest: str, mode: str, places: Path = PLACES) -> dict | None:
    """Where a ride of `mode` comes up in `dest`, as Bethesda's carriages land on a heading marker beside each stop
    (WhiterunCarriageMarker, an XMarkerHeading by the stables): the destination's own exterior ref of that id, placed by
    its drafter at the stop beside the operator, facing the way a rider walks on. {pos, rot}, or None while the place
    has none (the ride then lands on the place's map marker)."""
    f = places / dest / "spaces" / "exterior" / "refs.jsonl"
    want = arrival_id(dest, mode)
    for r in (jsonl(f) if f.exists() else []):
        if r.get("id") == want and not r.get("removed"):
            return {"pos": [float(v) for v in r["pos"][:3]], "rot": [float(v) for v in (r.get("rot") or [0, 0, 0])[:3]]}
    return None


def return_operator(dest: str, mode: str, back_to: str, places: Path = PLACES) -> bool:
    """Whether someone at `dest` sends the player back to `back_to` by `mode`: a person of the destination's people
    with the mode's stop as a service whose destinations name `back_to` (or name none). Every route is a pair, as
    Morrowind's silt striders: a ride is offered only where the ride back is."""
    f = places / dest / "people.jsonl"
    for n in (jsonl(f) if f.exists() else []):
        for s in n.get("services") or []:
            if s.get("kind") == f"{mode}-stop" and (not s.get("destinations") or back_to in s["destinations"]):
                return True
    return False


def travel_part(pid: str) -> str:
    """The travel network's part in a place's plan, what plan_travel reads and no more: its stops, its routes nearest
    first with their fares and shown names, where each comes up and whether someone there sends the player back, and its
    operators' own fare-short lines; never a row's reason."""
    routes = travel_routes(pid)
    ends = {f"{m}:{r['to_place_id']}": [stop_arrival(r["to_place_id"], m), return_operator(r["to_place_id"], m, pid)]
            for m, rs in routes.items() for r in rs}
    stops = [[s["travel_mode_id"], s["give_seq"]] for s in jsonl(DB / "travel_stop.jsonl") if s["place_id"] == pid]
    names = {r["id"]: r["name"] for r in jsonl(DB / "place.jsonl")} if routes else {}
    ways = {m: [[r["to_place_id"], r["fare"], names.get(r["to_place_id"])] for r in rs] for m, rs in routes.items()}
    short = {w: t for w, t in fare_short_lines().items() if w.startswith(pid + ".")} if stops else {}
    return json.dumps([stops, ways, ends] + ([short] if short else []), sort_keys=True)


def travel_routes(pid: str) -> dict[str, list[dict]]:
    """The place's routes by mode, from the network (travel_route), nearest first."""
    out: dict[str, list[dict]] = {}
    for r in sorted(jsonl(DB / "travel_route.jsonl"), key=lambda r: (r["travel_mode_id"], r["distance_m"])):
        if r["from_place_id"] == pid:
            out.setdefault(r["travel_mode_id"], []).append(r)
    return out


def plan_travel(P: dict, people: dict, ids: Ids, facts: dict) -> tuple[list[dict], list[str]]:
    """The place's travel service, as vanilla's carriages do it: per place a quest of ours (start-game-enabled); per
    operator of a stop (the person whose people.jsonl service is the stop's give) a top-level topic, whose line links
    one topic per route of the stop's mode; each destination's INFO needs the operator's travel faction and the
    route's fare in gold, and runs TIF_ARG_BoatTravel with the destination's arrival point and the fare. The arrival
    point is a heading marker of this place's own (persistent, in the world's persistent cell) standing where the
    destination's drafter set its stop's arrival ref (stop_arrival), else the destination's map marker. A route whose
    destination has neither, or nobody there yet to send the player back (return_operator: every route is a pair), is
    not offered: it is returned as waiting on that place (the record keeps the promise). A stop with nobody serving it
    is a problem."""
    pid = P["place"]["place_id"]
    routes = travel_routes(pid)
    stops = [s for s in jsonl(DB / "travel_stop.jsonl") if s["place_id"] == pid]
    if not stops:
        return [], []
    from tools.places import people as ppl
    names = {r["id"]: r["name"] for r in jsonl(DB / "place.jsonl")}
    markers = facts.get("map_markers") or {}
    line = {"fk": ids("quest:boat"), "edid": f"ANP_{pid}_Travel", "name": TRAVEL["quest_name"]}
    out = {"place_id": pid, "script": TRAVEL["script"], "gold": TRAVEL["gold"], "quest": line, "boatmen": []}
    waiting: list[str] = []
    npcs = (people or {}).get("npcs", [])
    for s in stops:
        mode = s["travel_mode_id"]
        ops = [n for n in npcs if mode in (n.get("travel") or {})]
        if not ops:
            problem(f"travel: the {mode} stop (give {s['give_seq']}) has nobody serving it: people.jsonl lists no "
                    f"service at seq {s['give_seq']}")
            continue
        words = TRAVEL["lines"][mode]
        for n in ops:
            who = n["id"]
            e = ppl._edid(who)
            short = fare_short_lines().get(who)
            if short is None:
                problem(f"travel: {who} has no fare-short line of their own in {FARE_SHORT.relative_to(ROOT)}")
                continue
            key = f"{mode}:{who}" if mode != "boat" else who   # a boatman's keys stand from before the other modes
            hub = {"topic": ids(f"dial:boat:{key}"), "info": ids(f"info:boat:{key}"), "edid": f"ANP_{pid}_{mode.title()}_{e}_Hub",
                   "prompt": words["hub"], "reply": words["hub_reply"]}
            dests = []
            for r in routes.get(mode, []):
                did = r["to_place_id"]
                mk = arrival(did, markers)
                if mk is None:
                    waiting.append(f"{mode} to {names[did]} ({did}): waits on that place (no arrival point in {WORLD})")
                    continue
                if not return_operator(did, mode, pid):
                    waiting.append(f"{mode} to {names[did]} ({did}): waits on that place (nobody there sends the player "
                                   f"back by {mode} yet)")
                    continue
                end = stop_arrival(did, mode)
                if end is not None:   # the destination's heading marker at its stop: this line's own copy lands there
                    end = {"fk": ids(f"marker:arrival:{mode}:{did}"), "base": XMARKER_HEADING, **end}
                    mk = end["fk"]
                jny = None
                if words.get("journey"):
                    jny = {"fk": ids(f"mesg:journey:{mode}:{did}"), "edid": f"ANP_{pid}_{mode.title()}_{ppl._edid(did)}Journey",
                           "text": words["journey"], "shake": words.get("shake", 0.0), "imods": dict(TRAVEL_IMODS)}
                dests.append({"place": did, "name": names[did], "marker": mk, "arrival": end, "fare": r["fare"], "journey": jny,
                              "topic": ids(f"dial:boat:{key}:{did}"), "info": ids(f"info:boat:{key}:{did}"),
                              "edid": f"ANP_{pid}_{mode.title()}_{e}_{ppl._edid(did)}",
                              "prompt": words["prompt"].format(name=names[did], fare=r["fare"]),
                              "reply": words["reply"].format(name=names[did]),
                              "short_info": ids(f"info:boat:{key}:{did}:short"),
                              "short": short.format(fare=r["fare"])})
            if not dests:   # every ride of this stop waits on its far end: no line until one is offered
                continue
            out["boatmen"].append({"who": who, "mode": mode, "npc": n["fk"], "faction": n["travel"][mode],
                                   "branch": ids(f"brnc:boat:{key}"), "branch_edid": f"ANP_{pid}_{mode.title()}_{e}_Branch",
                                   "hub": hub, "dests": dests})
    return ([out] if out["boatmen"] else []), sorted(set(waiting))


# the seconds from the plan's start at which each of its steps ended, for the last plan made in this process: kept beside
# the plan (plan_times.json), never in it (a plan made again the same must read the same)
STEP_TIMES: dict[str, float] = {}


def _plan_place(pid: str, pdir: Path, out: Path, no_navmesh: bool, plan_only: bool, tmp: Path) -> dict:
    t0 = time.time()
    STEP_TIMES.clear()
    P = read_place(pdir)
    ids = Ids(pdir.parent, pid)
    notes: list[str] = []
    from tools.places import states as quest_states
    qs = quest_states.load(pdir)
    S = plan_spaces(P, ids, tmp, quest_states.named_parents(qs), (quest_states.default(qs) or {}).get("parents"))
    STEP_TIMES['spaces'] = round(time.time() - t0, 1)
    notes += pair_doors(S)
    named_keys(S, ids)
    for r in P["paths"]:
        r.setdefault("points", [])
    path_cells = set()
    for p in P["paths"]:
        for x, y, *_ in p["points"]:
            path_cells.add(cell_of(x, y))
    ext_cells = {tuple(r["cell"]) for r in S["refs"] if r["space"] == "exterior"}
    land_cells = {tuple(r["cell"]) for r in P["land"]}
    from tools.places import paint as pt
    good_paint = []
    for r in P["paint"]:
        try:
            pt.check_row(r)
            good_paint.append(r)
        except pt.PaintError as e:
            problem(f"paint.jsonl: {e}")
    P["paint"] = good_paint
    path_cells |= pt.cells_of(P["paint"])
    clear_cells = {cell_of(*r["pos"][:2]) for r in P["clear"]}
    ask = set()
    for c in ext_cells | land_cells | path_cells | clear_cells:
        ask |= {(c[0] + dx, c[1] + dy) for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)}
    from tools.places import neighbour_land
    beside = neighbour_land.ground_rows(pid, pdir.parent)   # the places whose ground meets this one's
    ask |= {(c[0] + dx, c[1] + dy) for m in beside for c in m["cells"] for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    facts = world_facts(ask, tmp)
    STEP_TIMES['facts'] = round(time.time() - t0, 1)
    from tools.navmesh import world as navworld
    land_build = navworld.Land.load(WORLD_DIR).build_id
    if land_build not in (facts.get("description") or ""):
        raise SystemExit(f"the world ESM is not of the land build {land_build} its navmesh inputs hold: rebuild the world first")
    land, patched, land_changed = plan_land(P["land"], facts, neighbour_land.rows_for(pid, land_reach(land_cells), pdir.parent))
    STEP_TIMES['land'] = round(time.time() - t0, 1)
    path_walked: set = set()
    from tools.places.draft import walkclear as wcl
    grassless = {t["fk"] for t in facts["ltex"] if "grass" in t and not t["grass"]}
    zero = wcl.zero_vertices(wcl.walks(pid, pdir.parent), P["paint"], lambda k: k in grassless)
    for m in beside:
        m["zero"] = wcl.zero_vertices(wcl.walks(m["place"], pdir.parent), m["paint"], lambda k: k in grassless)
    path_layers = plan_paths(P["paths"], facts, path_walked, P["paint"], zero, beside, pid, {(r["x"], r["y"]) for r in land})
    STEP_TIMES['paths'] = round(time.time() - t0, 1)
    clear = plan_clear(P["clear"], facts)
    STEP_TIMES['clear'] = round(time.time() - t0, 1)
    facts["patched"] = patched  # the land as built: people's stops outside are seated on it
    from tools.places import people as ppl
    people = ppl.plan(P, S, ids, facts, notes)
    from tools.places import foes as own_foes
    foes = own_foes.plan(pid, P.get("foes") or [], {I["space"] for I in S["interiors"]}, ids, problem)
    STEP_TIMES['people'] = round(time.time() - t0, 1)
    from tools.places.stock import plan as stockplan  # the place's stock (place-studio.md, Stock), before the navmesh reads the refs
    stock = stockplan.plan(P, S, people, ids, problem, notes)
    from tools.places import homes as houses
    homes = houses.plan(pid, pdir, P["people"], people, S["refs"], stock, ids, problem)   # a house the player can buy
    STEP_TIMES['stock'] = round(time.time() - t0, 1)
    # land rows: heights and path layers merged per cell
    by_cell = {(r["x"], r["y"]): r for r in land}
    for c, quads in path_layers.items():
        f = facts["by_cell"].get(c)
        if f is None or f.get("land") is None:
            problem(f"path reaches cell {c}, which the world has no LAND for")
            continue
        row = by_cell.setdefault(c, {"x": c[0], "y": c[1], "land": f["land"]})
        row["quads"] = quads
    bare = {c for c, r in by_cell.items() if "heights" not in r}
    near = neighbour_land.rows_for(pid, land_reach(bare), pdir.parent) if bare else []
    if near:   # a cell only our paths repaint is a whole LAND too: it carries the heights the other places' rows give it
        for r in plan_land(P["land"], facts, near, also=bare)[0]:
            if (r["x"], r["y"]) in bare:
                by_cell[(r["x"], r["y"])]["heights"] = r["heights"]
    # navmesh
    nav_info = {}
    navs: list[dict] = []
    group_store = None
    NAV_INPUTS[0] = None
    if not no_navmesh:
        solid = [r for r in S["refs"] if r["space"] == "exterior" and (r.get("kind") in SOLID_KINDS or collision_box(r))]
        touched = {tuple(r["cell"]) for r in solid} | land_changed | path_walked
        if source_navmesh(P):   # every cell the carried mesh can reach is ours, so its ring round them is shipped too
            touched |= footprint_cells(P["place"])
        walk_ext = [r for r in P["walk"] if (r.get("space") or "exterior") == "exterior"]
        touched |= walk_cells(walk_ext)
        if touched:
            objects, tally = collision_objects(S["refs"])
            STEP_TIMES['collision'] = round(time.time() - t0, 1)
            ways = drawn_ways(P["people"])
            polylines = navworld.road_polylines() + [[(x, y, False) for x, y, *_ in p["points"]] for p in P["paths"]] + ways
            carried_own = source_navmesh(P)
            cleared_at = [r["pos"] for r in clear if not r.get("actor")]
            from tools.places import navgroup
            mine_in = {"touched": sorted(touched), "objects": objects, "patched": dict(patched), "polylines": polylines,
                       "cleared": cleared_at, "walk": walk_ext, "doors": exterior_doors(S)}
            NAV_INPUTS[0] = mine_in
            if INPUTS_ONLY[0]:   # a neighbour's navmesh inputs alone, for its group's mesh (navgroup)
                return {"inputs": mine_in}
            members = [] if carried_own else navgroup.group(pid, pdir.parent, NAV_RING)
            shut = (sorted([float(x) for x in d["at"][:3]] for d in mine_in["doors"])   # a kit place's shells are shut
                    if not carried_own and navgroup.is_kit(pdir) else None)
            if members:   # one mesh over the group's union, each cell carried by one member (navgroup)
                group_store, nav_info, gnotes = group_navmesh(pid, members, mine_in, pdir.parent, out,
                                                              nav_fid(facts["worldspace"]))
                notes += gnotes
                ext = []
            else:
                from tools.places.draft import srcnav
                ext, nav_info = kept_exterior_navmesh(pid, touched, objects, patched, polylines, out / "navmesh" / pid, cleared_at,
                                                      walk_ext, shut, ways, srcnav.carry_inputs(pid, pdir.parent) if carried_own else None)
            STEP_TIMES['exterior navmesh'] = round(time.time() - t0, 1)
            nav_info["collision"] = tally
            notes += [f"walking zone: {w}" for w in (nav_info.get("seam", {}).get("walk") or {}).get("refused", [])]
            navs += ext
        copied = [I for I in S["interiors"] if I["copy"] and not I.get("room_mesh")]
        for pl in dict.fromkeys(pl for I in copied for pl in I["src_plugins"]):  # each source plugin is read once
            try:
                source_navms(pl, {k for I in copied if pl in I["src_plugins"] for k in I["src_navmesh"]})
            except SystemExit:
                pass
        for I in S["interiors"]:
            room_walk = [r for r in P["walk"] if r.get("space") == I["space"]]
            I["zones"], wst = bool(room_walk), None
            I["nobody"] = not P["people"]   # a wreck, a ruin: no routine ever stops at its seats and beds
            got = interior_navmesh(I, S, ids)
            if got and I.get("src_islands", 1) > 1:
                wst = join_by_zones(I, got, room_walk)
                got = got if wst is not None else []
            if not got:
                got = generate_interior_navmesh(I, S, ids, tmp, room_walk)
                if got:
                    why = (f"the source's navmesh is in {I['src_islands']} pieces that do not join" if I.get("src_islands", 0) > 1
                           else f"the source's navmesh misses {I['src_uncovered']} of the room's arrivals and furniture "
                           f"({', '.join(I.get('src_uncovered_at') or [])}): the room is meshed from its collision instead"
                           if I.get("src_uncovered") else "the source has no navmesh over the kept room")
                    notes.append(f"interior {I['space']}: {why}; generated ({sum(len(n['nv'].tris) for n in got)} triangles)")
                else:
                    problem(f"space {I['space']}: no navmesh (the source has none and its collision gives no floor): "
                            f"nobody can walk in it")
            if room_walk and got:   # the owner's walking zones in the room (walk.jsonl)
                from tools.places import walknav
                wst = wst if wst is not None else walknav.apply_interior(got, room_walk)
                nav_info.setdefault("walk_rooms", {})[I["space"]] = wst
                notes += [f"walking zone in {I['space']}: {w}" for w in wst.get("refused", [])]
            navs += got
    # a shipped mesh may lie past the cells asked of the world (an inner ring that came out unlike the world's, when
    # the window grew): its cell is asked too, so the plugin holds the cell its navmesh is written into
    from tools.places import navgroup
    carried = navgroup.rows_of(group_store, pid) if group_store else []
    beyond = ({tuple(n["cell"]) for n in navs if n["space"] == "exterior"} | {tuple(r["cell"]) for r in carried}) - ask
    if beyond:
        more = world_facts(beyond, tmp)
        facts["cells"] += more["cells"]
        facts["by_cell"].update(more["by_cell"])
        ask |= beyond
    world_raw = nav_fid(facts["worldspace"])
    nav_rows, n2 = finish_navmesh(navs, S, world_raw, doors_in="interior" if group_store else None)
    nav_rows += carried
    STEP_TIMES['finish navmesh'] = round(time.time() - t0, 1)
    notes += n2
    if source_navmesh(P) and not no_navmesh:
        from tools.places.carrynav import door_faults
        notes += door_faults(navs, S)
    boats, waiting = plan_travel(P, people, ids, facts)
    STEP_TIMES['travel'] = round(time.time() - t0, 1)
    notes += [f"travel: {x}" for x in waiting]
    shrines = plan_shrines(P, S, ids)  # after the navmesh: it swaps the shrine refs' bases, which the navmesh reads
    from tools.places import kit_blocks
    blocks, said = kit_blocks.apply(S["refs"], pdir, ids, facts["by_cell"], cell_of)   # a kit's streets, a model a block
    notes += said
    from tools.places.own_bases import plan_own
    own = plan_own(S["refs"], ids, pid, S["interiors"])  # our own bases: the place's copies, the refs and the rooms' water swapped to them
    own += blocks
    if not plan_only:
        from tools.places import joined
        fixed, said = joined.apply(S["refs"], pid, ids, facts["by_cell"], cell_of)   # what stands fixed, a model a square
        own += fixed
        notes += said
        save_ids(pid, ids)  # a plan-only run never writes form ids: it may run beside a build
    plan = {
        "place_id": pid, "world": {"worldspace": facts["worldspace"], "top_cell": facts["top_cell"], "esm": WORLD,
                                   "asked": sorted(list(c) for c in ask)},
        "cells": sorted([{"x": c[0], "y": c[1], "cell": facts["by_cell"][c]["fk"]} for c in ask if c in facts["by_cell"]],
                        key=lambda r: (r["x"], r["y"])),
        "refs": S["refs"], "interiors": [{k: v for k, v in I.items() if k != "fk_of_src"} for I in S["interiors"]],
        "land": sorted(by_cell.values(), key=lambda r: (r["x"], r["y"])), "clear": clear,
        # each land texture the world file holds: its editor id and whether it grows grass (walkclear reads the
        # ground the build wrote by it)
        "ltex": {t["fk"]: {"edid": t.get("edid"), "grass": bool(t["grass"])} for t in facts["ltex"] if "grass" in t},
        "navmesh": {"masters": NAV_MASTERS, "self": PLUGIN, "navi": key_of("Skyrim.esm", NAVI_FID), "navm": nav_rows,
                    **({"group": {"store": str(group_store)}} if group_store else {})},
        "_navinputs": NAV_INPUTS[0],
        "people": people, "foes": foes, "boats": boats, "travel_waiting": waiting, "shrines": shrines, "own": own, "stock": stock, "notes": notes,
        **({"homes": homes} if homes else {}),
        "stats": {"nav": nav_info},     # never its seconds (plan_times.json): the same plan made again is the same file
    }
    return plan


def world_stamp(pid: str, asked) -> dict:
    """What of the world file the place's plan stands on (tools/places/worldparts.py): the cells it asked the world
    for (its own and the ring its navmesh joins) and the map markers its travel lines land on."""
    from tools.places import worldparts
    arrivals = {"ANW_MapMarker_" + r["to_place_id"].replace("-", "_") for rs in travel_routes(pid).values() for r in rs}
    return worldparts.stamp(WORLD_ESM, asked, arrivals)


def shard_homes(pid: str) -> list[Path]:
    """Where a plan of this place may already stand: the places build's own out, the draft check's, and any out
    named in ARGONIA_PLACES_SHARDS_FROM (paths joined by the path separator)."""
    more = [Path(x) for x in os.environ.get("ARGONIA_PLACES_SHARDS_FROM", "").split(os.pathsep) if x]
    from tools.places import handover, outlink
    main = outlink.main_tree(ROOT)   # a lane's worktree: the main tree's plans, taken only under this tree's key
    return [OUT, OUT / "draft_check" / pid, *more, *([main / "out" / "places"] if main else []),
            *(d.parents[1] for d in handover.kept_shards(pid))]


def shared_shard(pid: str, pdir: Path, out: Path, no_navmesh: bool, code_free: bool = False) -> Path | None:
    """Another build's plan of this place copied into this one's shard when its key is the key this build would plan
    under (the place files, the code, the stock and travel, the world records it read): a draft check and the places
    build plan the same place once between them. Returns where it came from, or None."""
    import shutil
    for home in shard_homes(pid):
        src = home / "shards" / pid
        if home.resolve() == out.resolve() or not all((src / f).exists() for f in ("plan.json", "world.json", "key.txt", "problems.json", "files.json")):
            continue
        try:
            held = (src / "key.txt").read_text()
            was = json.loads((src / "world.json").read_text())
            if key_stands(held, pdir, world_stamp(pid, was["cells"])["key"], key_suffix(pid, pdir.parent, no_navmesh), src,
                          code_free) is None:
                continue
            if not ids_stand(pdir, src):   # planned on other form ids than the place's now
                continue
            dst = out / "shards" / pid
            dst.mkdir(parents=True, exist_ok=True)
            for f in ("plan.json", "world.json", "problems.json", "files.json", "code.json", "keyparts.json", IDS_FILE):
                if not (src / f).exists():
                    continue
                tmp = dst / f"{f}.tmp"
                shutil.copyfile(src / f, tmp)
                os.replace(tmp, dst / f)
            if (src / "key.txt").read_text() != held:   # planned again while it was copied: plan here instead
                (dst / "key.txt").unlink(missing_ok=True)
                continue
            (dst / "key.txt").write_text(held)
            return src
        except (OSError, ValueError, KeyError):
            continue
    return None


IDS_FILE = "formids.sha"   # in a shard: the place's form id map its plan was made with, by content


def ids_digest(pdir: Path) -> str:
    """The place's form id map by content (all its parts as one map)."""
    from tools.places import formids
    try:
        ids = formids.read(pdir)
    except (OSError, ValueError):
        return ""
    return hashlib.sha256(json.dumps(ids, sort_keys=True).encode()).hexdigest()


def ids_stand(pdir: Path, shard: Path) -> bool:
    """Whether a plan's form ids are the place's still. The build writes the map, so it is no part of the plan's key;
    a map changed by another hand (an id renumbered off another lane's) leaves the place files as they were, and the
    plan stood on the old ids until the plugin's write failed on two records with one FormKey (2026-12-09). A plan made
    before its map was kept is held to the map ref by ref, and keeps the map's digest when it holds."""
    now = ids_digest(pdir)
    f = shard / IDS_FILE
    if f.exists():
        return f.read_text().strip() == now
    try:
        from tools.places import formids
        ids = formids.read(pdir)
        plan = json.loads((shard / "plan.json").read_text())
    except (OSError, ValueError):
        return False
    for r in plan.get("refs") or []:
        fk, have = r.get("fk"), ids.get(f"ref:{r.get('id')}")
        if fk and have is not None and fk != key_of(PLUGIN, have):
            return False
    f.write_text(now)
    return True


def kept_problems(pid: str, shard: Path, keep_going: bool) -> bool:
    """The problems a kept plan was planned with, listed as planning lists them; False when there are any and the
    build does not keep going (a build stops on any, planned now or before)."""
    p = shard / "problems.json"
    probs = json.loads(p.read_text()) if p.exists() else []
    for m in probs:
        print(f"{pid}: {m}")
    return keep_going or not probs


def alone_here(a) -> bool:
    """Whether this build writes its named places alone: in a lane's worktree (under .claude/worktrees, or
    ARGONIA_PLACES_ALONE=1), unless `--whole-plugin` or ARGONIA_PLACES_WHOLE=1 asks for every place. Every other tree
    (the main tree, the shared test's tree, the play machine's update) writes the merged plugin. 2026-12-19: South Watch alone wrote at 1.41 GB, inside the merged plugin at 3.87 to 4.67 GB."""
    if getattr(a, "whole_plugin", False) or os.environ.get("ARGONIA_PLACES_WHOLE") == "1":
        return False
    if getattr(a, "alone", False):   # a draft check's, whatever tree it runs in
        return True
    return os.environ.get("ARGONIA_PLACES_ALONE") == "1" or "/.claude/worktrees/" in str(ROOT.resolve())


def plan_elsewhere(q: str, out: Path, root: Path) -> Path | None:
    """Another out's plan of a place, made from the same place files: this tree's own build (which a draft check's own
    out dir does not see), main's or the shared test's."""
    from tools.places import navgroup
    files = built_files(root / q)
    if ":without." in key_suffix(q, root, False):   # those plans hold the neighbour this run set aside
        return None
    return next((o / "shards" / q for o in (OUT, navgroup.MAIN_OUT, navgroup.READY_OUT)
                 if o.resolve() != out.resolve() and (o / "shards" / q / "plan.json").exists()
                 and _read_json(o / "shards" / q / "files.json") == files), None)


def group_shards(out: Path, root: Path, named, games: list[str]) -> list[str]:
    """Every member of a named place's navmesh group is written with it (its cells are carried by one member each),
    and each member's plan takes its exterior rows from the group's store as it stands now. A member with no plan
    here takes this tree's own (`build <member>` run in the tree, which a draft check's out dir does not see), main's or
    the shared test's plan when that was made from the same place files; with none, the write refuses, naming the build
    to run."""
    import shutil
    from tools.places import navgroup
    need = set()
    for pid in named:
        need |= set(navgroup.group(pid, root, NAV_RING))
    for q in sorted(need):
        sh = out / "shards" / q
        if (sh / "plan.json").exists():
            continue
        got = plan_elsewhere(q, out, root)
        if got is None:
            raise SystemExit(f"write: {q} is in the navmesh group of {', '.join(sorted(named))} and has no plan here, nor one "
                             f"of its present files on main: run `python -m tools.places build {q}` first")
        log(f"write: {q}'s plan taken from {got} (made from the same place files): NOT planned again here")
        shutil.copytree(got, sh, dirs_exist_ok=True)
    games = sorted(set(games) | need) if need else games
    for q in games:
        f = out / "shards" / q / "plan.json"
        if not f.exists():
            continue
        plan = json.loads(f.read_text())
        if navgroup.refresh_plan(plan, out):
            atomic_json(f, plan)
            log(f"write: {q}'s exterior navmesh rows taken from its group's store as it stands now")
    return games


def torn_ground(shards: list[str], root: Path) -> list[str]:
    """Each land cell two of the plans about to be written disagree on, among the places whose ground meets."""
    from tools.places import neighbour_land
    by = {Path(s).parent.name: Path(s) for s in shards}
    met = [p for p in by if any(q in by for q in neighbour_land.ground_group(p, root))]
    return neighbour_land.disagreeing({p: {"land": (_read_json(by[p]) or {}).get("land")} for p in met})


def _read_json(f: Path):
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def of_these_files(q: str, root: Path, sh: Path) -> None:
    """Drops a neighbour's plan made of other files than it has now: its ground and mesh would be read as they no longer
    are. Asked before a draft check counts who is to be planned (2026-12-25: Thorn's old plan counted as standing, was
    dropped after, and Ysan's write found none)."""
    if (sh / "plan.json").exists() and _read_json(sh / "files.json") != built_files(root / q):
        (sh / "plan.json").unlink()


def with_stale_members(out: Path, root: Path, ids: list[str]) -> list[str]:
    """The named places and every member of their navmesh groups whose plan here no longer stands on the world file
    (world_stands), or who has none here nor on main: such a member is planned in this run too, asked before the long
    plans are made and never found missing at the write. None is left out of the write, since each group cell is
    carried by one member and a member left out takes its cells with it while the others' meshes still link into them.
    2026-12-20: Gideon's lane plugin left Giovesse out (its plan read world records a rebuild moved); Gideon's 604DEE
    linked 134 times into Giovesse's 604DEF, which the game then held as the world's own mesh."""
    from tools.places import navgroup, neighbour_land
    got = list(ids)
    for pid in ids:
        for q in navgroup.group(pid, root, NAV_RING):
            sh = out / "shards" / q
            if q not in got and (sh / "plan.json").exists() and membership_moved(q, root, sh):
                log(f"build: {q} is in {pid}'s navmesh group and its plan was made with other neighbours set aside: planned here too")
                got.append(q)
            elif q not in got and (sh / "plan.json").exists() and not world_stands(q, sh):
                log(f"build: {q} is in {pid}'s navmesh group and its plan reads world records a rebuild moved: planned here too")
                got.append(q)
            elif q not in got and not (sh / "plan.json").exists() and (root / q / "place.json").exists() \
                    and plan_elsewhere(q, out, root) is None:
                log(f"build: {q} is in {pid}'s navmesh group and has no plan here, nor one of its present files on main: planned here too")
                got.append(q)
        for q in neighbour_land.ground_group(pid, root):
            sh = out / "shards" / q
            if q not in got and (sh / "plan.json").exists() and ground_moved(sh, root / q):
                log(f"build: {q}'s ground meets {pid}'s and its plan was made on other paths or paint than are there now: planned here too")
                got.append(q)
    return got


def beside(out: Path, root: Path, ids: list[str]) -> list[str]:
    """The named places and each other place that writes a cell one of them writes, when no plan of its present files
    stands here or in another tree: the write compares the two in that cell, so it is planned here. The plans that do
    stand of the places within reach (the checks' own ring, with_neighbours) are brought into `out`; a place farther off
    is neither read nor planned."""
    from tools.places import navgroup, neighbour_land, variant
    cells = {p: navgroup.place_cells(root / p) | neighbour_land.ground_cells(root / p) for p in {*variant.game_places(root), *ids}}
    got, r = list(ids), NAV_RING + 4
    mine = set().union(*(cells[p] for p in ids))
    for q in sorted(set(cells) - set(ids)):
        if not any(abs(x - a) <= r and abs(y - b) <= r for x, y in cells[q] for a, b in mine):
            continue
        sh = out / "shards" / q
        of_these_files(q, root, sh)
        unnamed_from_elsewhere(q, root, out, ids)
        if (sh / "plan.json").exists() and world_stands(q, sh) and not membership_moved(q, root, sh):
            continue
        if cells[q] & mine:
            log(f"build: {q} writes {len(cells[q] & mine)} of the same cells and no plan of its present files stands: planned here too")
            got.append(q)
        else:
            log(f"build: {q} is within reach, shares no cell and has no standing plan: left out")
    return got


def torn_for(shards: list[str], root: Path, named) -> tuple[list[str], list[str]]:
    """(the torn cells a named place writes, those between two others): a lane's write answers for the first alone."""
    every = torn_ground(shards, root)
    if not every:
        return [], []
    by = {Path(s).parent.name: s for s in shards}
    mine = [t for p in named if p in by for q in by if q != p for t in torn_ground([by[p], by[q]], root)]
    return list(dict.fromkeys(mine)), [t for t in every if not any(re.search(rf"(: | and ){re.escape(p)} ", t) for p in named)]


def with_neighbours(out: Path, named, places) -> list[str]:
    """The named places and every place whose planned cells lie within the navmesh ring of theirs (what the checks
    read of other places: the seams of land and navmesh with a neighbour, check.this_place), by each shard's world.json
    cells (a small file)."""
    def cells(pid):
        try:
            return {tuple(c[:2]) if isinstance(c, list) else (c["x"], c["y"])
                    for c in json.loads((out / "shards" / pid / "world.json").read_text())["cells"]}
        except (OSError, ValueError, KeyError, TypeError):
            return set()
    mine = set().union(*(cells(p) for p in named)) if named else set()
    r = NAV_RING + 4
    keep = set(named)
    for pid in places:
        if pid not in keep and any(abs(x - a) <= r and abs(y - b) <= r for x, y in cells(pid) for a, b in mine):
            keep.add(pid)
    return [p for p in places if p in keep]


NAVONLY_KEEP = ("place_id", "world", "cells", "ltex", "land")


NAVONLY_DOOR_DROPS = ("teleport", "lock", "owner")   # what names a record the cut leaves out


def navmesh_only_shard(out: Path, plan_path: Path) -> str:
    """A navmesh group member a lane's write did not name, as the lane's checks need it and no more: its exterior
    navmesh rows (the named place's seam triangles link into them), its land (the seams of the ground), the exterior
    load doors those meshes' door triangles name (their teleports, locks and owners left out: the rooms, keys and people those name are not written) and
    those doors' own bases; never its other refs, rooms or people. Kept at out/navonly/<place>/plan.json, keyed by the
    member's plan by content, so an unchanged member is cut once and reused (South Watch's group: the write's peak 2.05
    to 1.46 GB, measured 2026-12-20)."""
    src = f"{plan_content(plan_path)} {'-'.join(NAVONLY_DOOR_DROPS)}"
    d = out / "navonly" / plan_path.parent.name
    f, k = d / "plan.json", d / "source.sha"
    if f.exists() and k.exists() and k.read_text() == src:
        return str(f)
    plan = json.loads(plan_path.read_text())
    cut = {key: plan[key] for key in NAVONLY_KEEP if key in plan}
    cut["navmesh"] = dict(plan["navmesh"], navm=[n for n in plan["navmesh"]["navm"] if n["space"] == "exterior"])
    cut["refs"] = [{key: v for key, v in r.items() if key not in NAVONLY_DOOR_DROPS} for r in plan.get("refs") or []
                   if r["space"] == "exterior" and r.get("kind") == "door" and r.get("teleport")]
    bases = {r["base"] for r in cut["refs"]}
    cut["own"] = [o for o in plan.get("own") or [] if o.get("fk") in bases]
    cut.update(interiors=[], clear=[], travel_waiting=[], notes=[])
    d.mkdir(parents=True, exist_ok=True)
    atomic_json(f, cut)
    k.write_text(src)
    log(f"write: {plan_path.parent.name} carried as its exterior navmesh, land and load doors alone (not named here)")
    return str(f)


def written_shards(out: Path, places: list[str], stands=None) -> list[str]:
    """The plans the plugin is written from: each place of this tree's places that has one. The shards folder is
    shared by every checkout, so a shard of a place this tree does not hold (another lane's test place) is left out.
    `stands(pid, shard)` says whether a plan still reads the world file as it is: a plan of a place this build did not
    name whose world records moved (a world rebuild re-placed its plants) cannot be written over the new world file,
    so it is left out and named, and that place's own build brings it back."""
    got = []
    for p in sorted((out / "shards").glob("*/plan.json")):
        pid = p.parent.name
        if pid not in set(places):
            continue
        if stands is not None and not stands(pid, p.parent):
            log(f"write: {pid} left out: its plan reads world records a rebuild moved; "
                f"`python -m tools.places worldparts {pid}`, then build it")
            continue
        got.append(str(p))
    return got


def unnamed_from_elsewhere(pid: str, root: Path, out: Path, named) -> Path | None:
    """A place this build did not name, whose plan here is missing or stands on world records a rebuild moved, takes
    another build's plan of it (shard_homes: the main tree's, ARGONIA_PLACES_SHARDS_FROM) when that plan is of this
    tree's files and the world file as it is, so the plugin holds every place; never a plan of other files.
    2026-12-14: the main tree's six old plans were left out of a one-place build, which wrote a plugin of one place."""
    if pid in named or not (root / pid / "place.json").exists():
        return None
    shard = out / "shards" / pid
    free = any_code()
    if (shard / "plan.json").exists() and world_stands(pid, shard):
        if not free:
            return None
        try:   # a fast update: the plan here stands only when it is of these files, whatever code made it
            held = (shard / "key.txt").read_text()
            was = json.loads((shard / "world.json").read_text())
            if key_stands(held, root / pid, world_stamp(pid, was["cells"])["key"], held[64:], shard, True) \
                    and ids_stand(root / pid, shard):
                return None
        except (OSError, ValueError, KeyError):
            pass
        for f in ("plan.json", "key.txt"):   # of other files: never written; another build's plan or left out
            (shard / f).unlink(missing_ok=True)
    return shared_shard(pid, root / pid, out, False, free) or shared_shard(pid, root / pid, out, True, free)


def world_stands(pid: str, shard: Path) -> bool:
    """Whether a place's plan stands on the world file's records as they are (its world.json against world_stamp)."""
    wj = shard / "world.json"
    if not wj.exists():
        return False
    was = json.loads(wj.read_text())
    return was.get("key") == world_stamp(pid, was["cells"])["key"]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places build")
    ap.add_argument("places", nargs="*")
    ap.add_argument("--places-dir", default=str(PLACES))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--no-navmesh", action="store_true")
    ap.add_argument("--whole-plugin", action="store_true", help="in a lane, write every place (a lane writes its named "
                    "places and their neighbours alone)")
    ap.add_argument("--alone", action="store_true", help="write the named places and those whose cells reach theirs, "
                    "whatever tree this is (a draft check's build)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--keep-going", action="store_true", help="build despite problems (they are still listed): to see what else fails")
    ap.add_argument("--plan", action="store_true", help="plan only (no navmesh, no plugin): list every problem, exit 1 if any")
    ap.add_argument("--no-write", action="store_true", help="make and keep the named places' plans; write no plugin "
                    "(a refresh plans its places side by side this way, then writes the plugin once)")
    a = ap.parse_args(argv)
    t0 = time.time()
    root, out = Path(a.places_dir), Path(a.out)
    from tools.places import variant
    ids = a.places or variant.game_places(root)   # a variant draft never reaches the layer plugin
    if any(variant.is_variant(p) for p in ids):
        print("a variant draft is never built: `variant use` it first", file=sys.stderr)
        return 2
    # a place on an isle lies in a worldspace of its own (docs/design/worldspaces.md): the layer plugin writes the
    # mainland's cells, so an isle place is refused by name until its writes go through worldspaces.to_world
    # (docs/phases/nw-09-build-quest-places.md)
    from tools.newworld import worldspaces as WS
    home, main_ws = WS.homes(), WS.mainland()
    isle = [f"{p} ({home[p]})" for p in ids if home.get(p, main_ws) != main_ws]
    if isle:
        print("a place on an isle cannot be built into the layer plugin yet: " + ", ".join(isle), file=sys.stderr)
        return 2
    if a.places:
        if a.alone and alone_here(a):
            from tools.places import navgroup
            for q in {q for p in ids for q in navgroup.group(p, root, NAV_RING)} - set(ids):
                of_these_files(q, root, out / "shards" / q)
        ids = with_stale_members(out, root, list(ids))
        if a.alone and alone_here(a):
            ids = beside(out, root, ids)
    # another place's id files are its own lane's and main's to write: Ysan's landing left Thorn's changed (2026-12-25)
    IDS_KEPT_FOR[0] = set(a.places) if a.alone else None
    ids += [p for p in sorted(GROUND_AGAIN) if p not in ids]
    build_tool()
    world_sha = sha256(WORLD_ESM)
    report = {"remade_this_run": {}, "world_sha256": world_sha}
    for pid in ids:
        pdir = root / pid
        if not (pdir / "place.json").exists():
            raise SystemExit(f"no place files at {pdir}")
        shard = out / "shards" / pid
        # the plan stands while the world records its last build read are the world file's still (world.json)
        was = None if a.force or a.plan or pid in GROUND_AGAIN or not (shard / "world.json").exists() else json.loads((shard / "world.json").read_text())
        kp = shard / "key.txt"
        key = was and kp.exists() and key_stands(kp.read_text(), pdir, world_stamp(pid, was["cells"])["key"],
                                                 key_suffix(pid, root, a.no_navmesh), shard)
        if key and (shard / "plan.json").exists() and not ids_stand(pdir, shard):
            log(f"build {pid}: its form ids changed since its plan (another hand renumbered one): planned again")
            key = None
        if key and (shard / "plan.json").exists():
            if kp.read_text() != key:   # the same files under the old key: the plan takes the new key in place
                kp.write_text(key)
            report["remade_this_run"][pid] = {"rebuilt": False}
            log(f"build {pid}: unchanged{code_moved(shard)}")
            if not kept_problems(pid, shard, a.keep_going):
                return 1
            continue
        got = None if a.force or a.plan or pid in GROUND_AGAIN else shared_shard(pid, pdir, out, a.no_navmesh)
        if got is not None:
            report["remade_this_run"][pid] = {"rebuilt": False, "shared_from": str(got)}
            log(f"build {pid}: its plan for these place files, world and code taken from {got}")
            if not kept_problems(pid, shard, a.keep_going):
                return 1
            continue
        t1 = time.time()
        PROBLEMS.clear()
        try:
            plan = plan_place(pid, pdir, out, a.no_navmesh or a.plan, plan_only=a.plan)
        except (Exception, SystemExit) as e:
            who, why = (e.pid, e.why) if isinstance(e, NeighbourFailed) else (pid, error_line(e))
            print(f"{PLAN_FAILED}{who}: {why}", flush=True)
            if not a.places or who in a.places:
                raise
            traceback.print_exc()
            return NEIGHBOUR_RC
        if PROBLEMS or a.plan:
            for m in PROBLEMS:
                print(f"{pid}: {m}")
            log(f"build {pid}: planned in {time.time() - t1:.1f} s; {len(PROBLEMS)} problems")
            if PROBLEMS and not a.keep_going:
                return 1
            if a.plan:
                continue
        world = world_stamp(pid, plan["world"]["asked"])
        nav_in = plan.pop("_navinputs", None)
        atomic_json(shard / "plan.json", plan)
        if nav_in is not None:
            from tools.places import navgroup
            navgroup.save_inputs(shard, nav_in, built_files(pdir))
        atomic_json(shard / "world.json", world)
        atomic_json(shard / "problems.json", list(PROBLEMS))
        atomic_json(shard / "files.json", built_files(pdir))   # what this plan read, by content (plan_stale)
        atomic_json(shard / "plan_times.json", dict(STEP_TIMES))   # each step's end, seconds from the plan's start
        (shard / IDS_FILE).write_text(ids_digest(pdir))         # the form ids it was made with (ids_stand)
        from tools.places import neighbour_land
        atomic_json(shard / "keyparts.json", {**key_parts(pdir, world["key"]),   # what its key was made of (plan_why)
                                              WHOLE_GROUND: neighbour_land.ground_key_whole(pid, root)})
        GROUND_AGAIN.discard(pid)
        atomic_json(shard / "code.json", code_files())
        kp.write_text(place_key(pdir, world["key"]) + key_suffix(pid, root, a.no_navmesh))
        report["remade_this_run"][pid] = {"rebuilt": True, "plan_s": round(time.time() - t1, 1), "notes": plan["notes"]}
        log(f"build {pid}: planned in {time.time() - t1:.1f} s; {len(plan['refs'])} refs, {len(plan['interiors'])} interiors, "
            f"{len(plan['land'])} land cells, {len(plan['clear'])} cleared, {len(plan['navmesh']['navm'])} navmeshes")
        from tools.places import timelog
        timelog.count("refs", len(plan["refs"]))
        for n in plan["notes"]:
            log(f"  note: {n}")
    if a.plan or a.no_write:
        return 0
    games = variant.game_places(root)
    if ids and alone_here(a):
        games = with_neighbours(out, ids, games)
        log(f"write: {', '.join(sorted(games))} alone (a lane's plugin: the named places and those whose cells reach "
            "theirs; the merged plugin is main's)")
    games = group_shards(out, root, ids, games)
    for pid in games:
        unnamed_from_elsewhere(pid, root, out, ids)
    shards = written_shards(out, games, stands=lambda pid, sh: pid in ids or world_stands(pid, sh))
    if ids and alone_here(a):   # a lane's plugin: a group member it did not name carries only what the seams need
        from tools.places import navgroup
        members = set().union(*(navgroup.group(pid, root, NAV_RING) for pid in ids)) - set(ids)
        shards = [navmesh_only_shard(out, Path(s)) if Path(s).parent.name in members else s for s in shards]
    from tools.places import navmeet
    shards = navmeet.shards(out, shards, root)   # two places near each other: each cell both ship is carried by one
    bad = torn_ground(shards, root) if not a.alone else []
    if a.alone:
        bad, others = torn_for(shards, root, a.places or ids)
        for t in others:
            print(f"main's: {t}", flush=True)
    if bad and (again := ground_again(bad, out, root)):   # a far change of the ground that reached a shared cell
        log(f"write: {', '.join(sorted(again))} laid {len(bad)} shared cells on ground that has moved since: planned again")
        GROUND_AGAIN.update(again)
        return main(argv)
    if bad:   # one LAND a cell: the last plan written would put its own ground there
        raise SystemExit(f"write: {len(bad)} land cells two places write differently, e.g. {'; '.join(bad[:3])}: build "
                         "those places again (their plans were made on other place files), then write")
    esp = out / "plugin" / PLUGIN
    esp.parent.mkdir(parents=True, exist_ok=True)
    t2 = time.time()
    # the items ladder's records (docs/design/items.md): the writer links the world file's copies when it carries
    # them, else writes these into the places plugin itself
    from tools.newworld.world import smithing
    from tools.places import room_music
    atomic_json(esp.parent / "items.json", smithing.records())
    atomic_json(esp.parent / "music.json", room_music.table())   # the hall and tavern pieces of each place (Write.OwnMusic)
    # the writer is a pure function of its inputs: the shards' plans, the items, the world file and the tool itself;
    # when none changed since the plugin on disk was written (a draft check after a build), it stands
    # a copied record keeps its id for life (copyids.json, committed as each place's formids.json is): the scenes and the
    # quests name it by that id, in plugins built at other times (2026-12-23: a fast update of Gideon renumbered 1,240 and
    # every new game crashed on a Helstrom wardrobe whose base had become a keyword). A lane's plugin adds none
    copy_ids = root / COPY_IDS
    kept = ["--ids-kept"] if alone_here(a) else []
    wk = write_key(esp, shards, world_sha, copy_ids)
    wkp = esp.parent / "write.key"
    if not a.force and esp.exists() and wkp.exists() and wkp.read_text() == wk:
        log("write: unchanged (its plans, items, world file and tool are those of the plugin on disk)")
        report["write_skipped"] = True
    else:
        wkp.unlink(missing_ok=True)
        __import__("tools.places.outlink", fromlist=["own_plugin"]).own_plugin(ROOT)
        plan = nav_in = None
        let_go()
        tool("write", str(esp), str(WORLD_ESM), "--ids", str(copy_ids), *kept, *shards)
        # no quadrant written with an alpha layer that weighs nothing (a hard square in the far terrain and the map)
        from tools.newworld.world import groundtex as _gtx
        if bad := _gtx.empty_layers(esp):
            raise SystemExit(f"write: {len(bad)} empty alpha layers in {esp.name}, e.g. {bad[:3]}")
        wkp.write_text(write_key(esp, shards, world_sha, copy_ids))   # with the ids this write gave
    # every place the plugin holds (each shard it is written from), beside "remade_this_run": read both through
    # tools/places/plugin_places.py, never by key
    report["all_places"] = sorted(Path(s).parent.name for s in shards)
    report["write_s"] = round(time.time() - t2, 1)
    report["total_s"] = round(time.time() - t0, 1)
    from tools.places import heavy_lock as _hl
    report["lock_wait_s"] = round(_hl.WAITED, 1)   # of total_s, spent waiting on another build's dotnet tool
    report["esp"] = str(esp.relative_to(ROOT)) if esp.is_relative_to(ROOT) else str(esp)
    report["esp_sha256"] = sha256(esp)
    atomic_json(out / "plugin" / "build.json", report)
    print(json.dumps(report, sort_keys=True))
    return 0
