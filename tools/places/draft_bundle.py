"""The draft bundle: a place's files resolved for viewing, `out/places/bundles/draft.<place_id>/`, to the bundle
contract (docs/design/place-studio.md, Bundles). The exterior's refs as written; each interior the source's copy
with our changes over it, keeping only the room the build keeps (Build, recipe step 2); people, paths, cleared
plants and land patches as written; bases from the source and ground bundles; actor bases from the source.
Stamped with a key over the place files and the source and ground bundles' stamps; an unchanged key is not rebuilt.
Unknown fields are carried through untouched.

  python -m tools.places draft_bundle <place_id> [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import os
import shutil
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

from tools.places import cold, kit_table, neighbour_land

ROOT = Path(__file__).resolve().parents[2]
PLACES = Path(os.environ.get("PLACES_DIR") or ROOT / "newworld" / "places")   # the look audit points it at its golden scene
BUNDLES = ROOT / "out" / "places" / "bundles"
# A bundle ref's kind as the record type the build's room rule reads (tools.places.build.kind_of, inverted)
BASE_TYPE = {"static": "STAT", "door": "DOOR", "furniture": "FURN", "container": "CONT", "light": "LIGH",
             "activator": "ACTI", "plant": "FLOR", "tree": "TREE", "marker": "IDLM", "sound": "SOUN", "actor": "NPC_"}
FILES = ("people", "paths", "clear", "land", "walk", "paint", "states")
TOOL = "tools/places/draft_bundle.py v12"
def _catalogue_path(root: Path = ROOT) -> Path:
    """This tree's asset catalogue, else the nearest enclosing tree's (a lane's worktree has none of its own, as
    scene.data_out finds the bundles)."""
    for r in (root, *root.parents):
        p = r / "out" / "places" / "catalogue" / "bases.jsonl"
        if p.exists():
            return p
    return root / "out" / "places" / "catalogue" / "bases.jsonl"


CATALOGUE = _catalogue_path()


def read_bundles(root: Path = ROOT) -> Path:
    """The bundles to read source and ground bundles from: this tree's, else the nearest enclosing tree's (a lane's
    worktree has none of its own). Never a place to write a draft bundle."""
    for r in (root, *root.parents):
        if (r / "out" / "places" / "bundles").is_dir():
            return r / "out" / "places" / "bundles"
    return root / "out" / "places" / "bundles"
_catalogue: dict = {}


def _sha(f: Path) -> str:
    try:
        return hashlib.sha1(f.read_bytes()).hexdigest()
    except OSError:
        return "none"


def _every_row(p: Path, own: list) -> dict:
    """The catalogue's rows by key, with our own bases, the world file's copies and the lights."""
    rows = one_spelling({r["key"]: r for r in jsonl(p)})
    if rows:   # our own bases as the code has them now, so a base of ours added since the catalogue was built is known
        from tools.places.assets.catalogue import descriptor, is_nordic, kind
        for r in rows.values():       # marked by the rule as it is now, not as it was when the catalogue was made
            r["nordic"] = bool(r.get("nordic")) and is_nordic(r)
        for b in own:
            if b["key"] not in rows or any(b.get(f) != rows[b["key"]].get(f) for f in ("alt_tex", "model", "bounds")):
                b.update(nordic=False, kind=kind(b), source="argonia", has_model=True, text=descriptor(b, "Argonia"))
                rows[b["key"]] = b
        rows.update(world_copies(rows))
        for r in jsonl(p.with_name("lights.jsonl")):   # the lights have no model and stand in a list of their own
            rows.setdefault(r["key"], r)
    return rows


def catalogue(path: Path | None = None) -> dict:
    """The asset catalogue indexed by key, read once per file change (39,280 rows)."""
    p = Path(path or os.environ.get("PLACES_CATALOGUE") or CATALOGUE)
    m = p.stat().st_mtime_ns if p.exists() else None
    if _catalogue.get("at") != (str(p), m):
        _catalogue.clear()
        own: list = []
        if m is not None:
            from tools.places.own_bases import own_rows
            own = own_rows()
        rows = cold.opened("catalogue", (cold.stat_of(p, p.with_name("lights.jsonl")), _sha(WORLD_FORMIDS), hashlib.sha1(repr(own).encode()).hexdigest(),
                                         [_sha(ROOT / f) for f in ("tools/places/draft_bundle.py", "tools/places/assets/catalogue.py")]), lambda: _every_row(p, own))
        _catalogue.update(at=(str(p), m), rows=rows)
    return _catalogue["rows"]


def catalogue_row(key: str) -> dict:
    """One base's row as `catalogue` has it ({} for none): out of the whole where this process holds it already, else read
    alone (a studio that serves a look's meshes held the whole, 95 MB, for the few that wear other textures)."""
    if _catalogue.get("rows"):
        return catalogue().get(key) or {}
    from tools.places.draft import io
    path = Path(os.environ.get("PLACES_CATALOGUE") or CATALOGUE)
    if not path.exists():
        return {}
    at = (str(path), path.stat().st_mtime_ns)
    if _alone.get("at") != at:
        from tools.places.own_bases import own_rows
        _alone.clear()
        _alone.update(at=at, rows={b["key"]: b for b in own_rows()})
    if key not in _alone["rows"]:
        _alone["rows"][key] = io.catalogue_bases({key}, path).get(key) or {}
    return _alone["rows"][key]


_alone: dict = {}      # the rows catalogue_row read alone, our own bases first, for one state of the catalogue


def one_spelling(rows: dict) -> dict:
    """A base under one key: a plugin named in lower case in another's list of masters gave its bases a second row, and a
    row written with that spelling asks the build for a file no data folder holds."""
    def lowered(k):
        return (n := k.split(":")[0]) == n.lower()
    twice = {k.lower() for k in rows if not lowered(k)}
    return {k: r for k, r in rows.items() if not lowered(k) or k.lower() not in twice}


WORLD = "ArgoniaNewWorld.esm"
WORLD_FORMIDS = ROOT / "newworld" / "sources" / "world_formids.json"


def world_copies(rows: dict, registry: Path = WORLD_FORMIDS) -> dict:
    """The world file's copies of foreign bases (ForeignCopy.cs: a copy keeps its source's every field, its model
    among them, under an id of ours named `copy:<form id>:<plugin>` in the world's registry), as catalogue rows under
    their key in the world file, so a place that places one (a bone totem copied from Curse of Cipactli) draws and is
    judged whether or not the world places that base round the place. The catalogue reads no row of the world file."""
    try:
        ids = json.loads(registry.read_text(encoding="utf-8"))["ids"]
    except (OSError, ValueError, KeyError):
        return {}
    out = {}
    by_edid = {(r.get("plugin"), r.get("edid")): k for k, r in rows.items() if r.get("edid")}
    for block in ("base", "ground"):
        for name, fid in ids.get(block, {}).items():
            parts = name.split(":")
            if parts[0] == "critter-rain" and len(parts) == 3:   # a critter spawner that spawns in rain too (NewWorld.cs)
                src, ours = by_edid.get((parts[1], parts[2])), f"{WORLD}:{int(fid, 16):06X}"
                if src and ours not in rows:
                    out[ours] = {**rows[src], "key": ours, "copy_of": src, "edid": f"ANW_CritterRain_{parts[2]}"}
                continue
            if parts[0] != "copy" or len(parts) != 3:
                continue
            src, ours = f"{parts[2]}:{parts[1]}", f"{WORLD}:{int(fid, 16):06X}"
            if src in rows and ours not in rows:
                out[ours] = {**rows[src], "key": ours, "copy_of": src}
    return out


CRITTER_SPAWN = re.compile(r"^critterSpawn", re.I)


def rain_copy(base: str, rows: dict | None = None, registry: Path = WORLD_FORMIDS) -> str:
    """The world's copy of a master's critter spawner that spawns in rain too (NewWorld.cs RainSpawner, registered as
    `critter-rain:<plugin>:<editor id>`), for a base that is one; else the base itself. Skyrim's critterspawn starts
    nothing in rain or snow without the copy's bSpawnInPrecipitation, and Black Marsh rains a third of the time."""
    rows = rows if rows is not None else catalogue()
    r = rows.get(base) or {}
    if not CRITTER_SPAWN.match(str(r.get("edid") or "")) or str(base).startswith(WORLD + ":"):
        return base
    try:
        fid = json.loads(registry.read_text(encoding="utf-8"))["ids"]["base"].get(f"critter-rain:{r.get('plugin')}:{r['edid']}")
    except (OSError, ValueError, KeyError):
        return base
    return f"{WORLD}:{int(fid, 16):06X}" if fid else base


def jsonl(p: Path) -> list[dict]:
    p = Path(p)
    from tools.places.jsonrows import rows
    return rows(p.read_text(encoding="utf-8")) if p.exists() else []


def write_jsonl(p: Path, rows) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def place_json(place_id: str, places: Path) -> dict:
    return json.loads((places / place_id / "place.json").read_text(encoding="utf-8"))


def git(cwd: Path, *args, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, timeout=120, **kw)


def committed(place_id: str, places: Path = PLACES, bundles: Path = BUNDLES) -> tuple[Path, str]:
    """The place files as committed: (a places root holding <place_id>/, its id). Inside a git work tree that is
    a snapshot of HEAD:<places>/<place_id> under out/places/snapshots/, keyed by the path's tree sha, so a redraft
    in the working tree is never seen until it is committed. Outside git (tests), the folder itself and a hash of
    its files. PLACES_DRAFT_FROM=worktree (the look tool's own studio) reads the working tree as it stands, as the
    look tool's numbers do, so a picture and its numbers are of one state."""
    top = git(places, "rev-parse", "--show-toplevel", text=True)
    if top.returncode == 0 and os.environ.get("PLACES_DRAFT_FROM") != "worktree":
        rel = (places / place_id).resolve().relative_to(Path(top.stdout.strip()).resolve()).as_posix()
        t = git(places, "rev-parse", f"HEAD:{rel}", text=True)
        if t.returncode != 0:
            raise FileNotFoundError(f"{rel} is not committed")
        tree = t.stdout.strip()
        snaps = bundles.parent / "snapshots"
        root = snaps / f"{place_id}.{tree[:16]}"
        if not (root / place_id / "place.json").exists():  # a failed or empty snapshot is redone
            tmp = snaps / f".{place_id}.{tree[:16]}.{os.getpid()}.tmp"
            shutil.rmtree(tmp, ignore_errors=True)
            (tmp / place_id).mkdir(parents=True)
            arc = git(Path(top.stdout.strip()), "archive", "--format=tar", tree)  # from the top: a subdir limits it
            if arc.returncode != 0:
                raise RuntimeError(arc.stderr.decode()[-300:])
            with tarfile.open(fileobj=io.BytesIO(arc.stdout)) as tf:
                tf.extractall(tmp / place_id, filter="data")
            shutil.rmtree(root, ignore_errors=True)
            tmp.rename(root)
            for old in snaps.glob(f"{place_id}.*"):  # one snapshot per place is enough
                if old != root:
                    shutil.rmtree(old, ignore_errors=True)
        # the draft's identity leaves out edits/ (the owner's saves): saving a named copy commits a file there, and
        # that must not make the draft look changed to an open studio tab or to the saves made on it
        ls = git(Path(top.stdout.strip()), "ls-tree", tree, text=True)
        rows = [ln for ln in ls.stdout.splitlines() if not ln.endswith("\tedits")]
        return root, hashlib.sha256("\n".join(rows).encode()).hexdigest()
    pdir = places / place_id
    h = hashlib.sha256()
    for p in sorted(pdir.rglob("*")):
        if p.is_file() and "edits" not in p.relative_to(pdir).parts:
            h.update(str(p.relative_to(pdir)).encode())
            h.update(p.read_bytes())
    return places, h.hexdigest()


def key(place_id: str, places: Path = PLACES, bundles: Path = BUNDLES) -> str:
    """sha256 over the committed place's tree id and the source and ground bundles' bundle.json."""
    root, tree = committed(place_id, places, bundles)
    h = hashlib.sha256(TOOL.encode() + tree.encode())
    src_id = place_json(place_id, root).get("source_id")
    from tools.places import variant
    for b in (f"src.{src_id}", variant.ground(place_id)):
        bj = bundles / b / "bundle.json"
        h.update(b.encode() + (bj.read_bytes() if bj.exists() else b"-"))
    if used := kit_models(root / place_id):
        h.update(used.encode())
    h.update(neighbour_land.key(_neighbours(place_id, bundles, places)).encode())   # only the rows that reach its cells
    return h.hexdigest()


def kit_models(place: Path, statics: Path = kit_table.FOLDER) -> str:
    """The models that stand now at the kit statics a place's own rows use: a kit taken in again may give a key another
    model, and a bundle drawn before that shows the old one."""
    if not statics.exists():
        return ""
    rows = kit_table.used(place, statics)
    return json.dumps({k: r["model"] for k, r in rows.items()}) if rows else ""


def _neighbours(place_id: str, bundles: Path, places: Path = PLACES) -> list[dict]:
    """The other places' land rows that reach the cells this place's ground bundle draws (neighbour_land), read from
    the place files as they stand: the game's build applies them all together."""
    from tools.places import variant
    bj = bundles / variant.ground(place_id) / "bundle.json"
    meta = json.loads(bj.read_text()) if bj.exists() else {}
    return neighbour_land.rows_for(place_id, neighbour_land.cells_of(meta), places)


def current_key(place_id: str, bundles: Path = BUNDLES) -> str | None:
    bj = bundles / f"draft.{place_id}" / "bundle.json"
    try:
        return json.loads(bj.read_text())["stamp"]["key"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def stale(place_id: str, places: Path = PLACES, bundles: Path = BUNDLES) -> bool:
    return current_key(place_id, bundles) != key(place_id, places, bundles)


def copy_src(info: dict, src: Path) -> Path:
    """The source bundle a copied room is read from: the one its copy_of names (a room added from another place of
    our mods), else the place's own."""
    other = src.parent / f"src.{info['copy_of'].split('/', 1)[0]}"
    return other if other.is_dir() else src


def copy_space(info: dict, rows: list[dict], src: Path, dropped_out: list | None = None) -> list[dict]:
    """An interior: the source cell's refs (none of the source's story leftovers, tools/places/leftovers.py, listed in
    `dropped_out` when given; one room only when `room` names it, by the build's room_partition;
    only what lies in its `cut` box when it has one, the build's in_cut), with our rows over them: a row with `src`
    changes that ref (or drops it when `removed`), ignored when its src is outside the kept room; a row without `src`
    is added. The source is the bundle the room's copy_of names."""
    from tools.places.build import in_cut
    copied_from = info["copy_of"].split("/", 1)[1]
    from tools.places import leftovers
    srows = [r for r in jsonl(copy_src(info, src) / "spaces" / copied_from / "refs.jsonl")
             if not info.get("cut") or ("pos" in r and in_cut(info["cut"], r["pos"]))]
    # the source's story stays in the source: its actors, dead, blood, notes (tools/places/leftovers.py)
    from collections import ChainMap
    srows, dropped = leftovers.split(srows, rows, ChainMap(leftovers.bases_of(copy_src(info, src)), catalogue()))
    if dropped and dropped_out is not None:
        dropped_out += dropped
    if info.get("room"):  # one room of a shared cell: exactly the room the build makes (Build, the room rule)
        from tools.places.build import room_partition
        rows_b = [{"fk": r["id"], "base": r["base"], "pos": r["pos"], "rot": r.get("rot"), "scale": r.get("scale"),
                   "door": r.get("door"), "base_type": BASE_TYPE.get(r.get("kind"), "MISC")}
                  for r in srows if r.get("pos")]
        work = BUNDLES.parent / "work" / "draft_bundle"
        work.mkdir(parents=True, exist_ok=True)
        room = room_partition(info["copy_of"], rows_b, work)["rooms"].get(info["room"])
        keep = room["refs"] if room else set()
        srows = [r for r in srows if r["id"] in keep]
    out = {r["id"]: dict(r, layer="place", src=r["id"], seat={"mode": "free"}) for r in srows}
    for r in rows:
        s = r.get("src")
        if s:
            if s not in out:
                continue
            if r.get("removed"):
                out.pop(s)
                continue
            out[s] = out[s] | r
            out[r["id"]] = out.pop(s) if r["id"] != s else out[s]
        elif not r.get("removed"):
            out[r["id"]] = r
    return list(out.values())


def build(place_id: str, places: Path = PLACES, bundles: Path = BUNDLES, force: bool = False) -> dict:
    k = key(place_id, places, bundles)
    if not force and current_key(place_id, bundles) == k:
        return {"bundle_id": f"draft.{place_id}", "key": k, "rebuilt": False}
    live = places
    places, _ = committed(place_id, places, bundles)
    pdir = places / place_id
    place = place_json(place_id, places)
    src, ground = bundles / f"src.{place['source_id']}", bundles / f"ground.{place_id}"
    out = bundles / f".draft.{place_id}.{os.getpid()}.tmp"
    shutil.rmtree(out, ignore_errors=True)
    spaces, counts = [], {}
    used: dict[str, int] = {}
    others: list[Path] = []   # the source bundles of rooms copied from other places: their bases too
    try:
        from tools.places import units
        struct = units.source_units(place["source_id"], src.parent)
    except Exception as e:   # no structures: the studio's tap falls back to its own rule
        print(f"draft bundle {place_id}: no source units: {e!r}", flush=True)
        struct = {}
    for sdir in sorted(p for p in (pdir / "spaces").iterdir() if p.is_dir()):
        sid, rows = sdir.name, jsonl(sdir / "refs.jsonl")
        info = json.loads((sdir / "space.json").read_text(encoding="utf-8")) if (sdir / "space.json").exists() else {}
        if sid != "exterior" and info.get("copy_of"):
            dropped: list = []
            rows = copy_space(info, rows, src, dropped)
            if dropped:
                print(f"draft bundle {place_id}: room {sid}: the copy dropped {len(dropped)} source leftovers: "
                      + ", ".join(sorted({f"{d['edid']} ({d['why']})" for d in dropped})), flush=True)
            if copy_src(info, src) != src:
                others.append(copy_src(info, src))
        info = {"space_id": sid, "type": "exterior" if sid == "exterior" else "interior"} | info
        if sid == "exterior":   # each carried row's structure, for the studio's tap (units.source_units)
            rows = [dict(r, struct=struct[r["src"]]) if r.get("src") in struct else r for r in rows]
        if sid == "exterior" and (ground / "spaces" / "exterior" / "space.json").exists():
            info = json.loads((ground / "spaces" / "exterior" / "space.json").read_text()) | info
        (out / "spaces" / sid).mkdir(parents=True, exist_ok=True)
        (out / "spaces" / sid / "space.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
        write_jsonl(out / "spaces" / sid / "refs.jsonl", rows)
        spaces.append(sid)
        counts[sid] = len(rows)
        for r in rows:
            if r.get("base"):
                used[r["base"]] = used.get(r["base"], 0) + 1
    for f in sorted((pdir / "agent-edits").glob("*.json")) if (pdir / "agent-edits").is_dir() else []:
        for op in json.loads(f.read_text(encoding="utf-8")).get("ops") or []:   # a hand's piece from the whole pool
            b = (op.get("ref") or {}).get("base") if op.get("op") == "ref.add" else None
            if b:
                used[b] = used.get(b, 0) + 1
    # every base a ref uses: the source bundle first (then the ground's), else the catalogue; none: reported
    bases = {r["key"]: r for f in (*(o / "bases.jsonl" for o in others), ground / "bases.jsonl", src / "bases.jsonl")
             for r in jsonl(f)}
    cat, missing = None, []
    for bk, n in sorted(used.items()):
        if bk not in bases:
            cat = cat if cat is not None else catalogue()
            if bk in cat:
                bases[bk] = cat[bk]
            else:
                missing.append({"missing_base": bk, "refs": n})
        elif isinstance(bases[bk].get("water"), str):   # a placed water whose type a bundle names only by key
            cat = cat if cat is not None else catalogue()
            if isinstance((cat.get(bk) or {}).get("water"), dict):
                bases[bk] = {**bases[bk], "water": cat[bk]["water"]}
        if bases.get(bk, {}).get("type") in ("SOUN", "SoundMarker") and "sound" not in bases[bk]:   # how far it is heard
            cat = cat if cat is not None else catalogue()
            if isinstance((cat.get(bk) or {}).get("sound"), dict):
                bases[bk] = {**bases[bk], "sound": cat[bk]["sound"]}
    # the model's alternate textures (the catalogue's alt_tex: a named shape drawn with another texture set) as the
    # game will draw them with our plugin (own_bases.alt_tex: a replaced dead Hist's crown takes our clear set), so
    # the studio asks for the base's own variant of its model
    from tools.places import own_bases
    cat = cat if cat is not None else catalogue()
    for bk in used:
        b, row = bases.get(bk), cat.get(bk) or {}
        if b and row.get("alt_tex") and b.get("model") == row.get("model"):
            bases[bk] = {**b, "alt_tex": own_bases.alt_tex(bk, row["alt_tex"])}
    write_jsonl(out / "bases.jsonl", bases.values())
    write_jsonl(out / "npcs.jsonl", jsonl(src / "npcs.jsonl"))
    for name in FILES:
        write_jsonl(out / f"{name}.jsonl", jsonl(pdir / f"{name}.jsonl"))
    write_jsonl(out / "neighbour_land.jsonl", _neighbours(place_id, bundles, live))   # drawn, never saved from here
    gmeta = json.loads((ground / "bundle.json").read_text()) if (ground / "bundle.json").exists() else {}
    stamp_in = {f"src.{place['source_id']}": (json.loads((src / "bundle.json").read_text()).get("stamp") or {})
                .get("inputs") if (src / "bundle.json").exists() else None,
                f"ground.{place_id}": (gmeta.get("stamp") or {}).get("inputs")}
    meta = {"bundle_id": f"draft.{place_id}", "kind": "draft", "title": f"{place_id} (draft)",
            "plugins": gmeta.get("plugins"), "worldspace": gmeta.get("worldspace"), "anchor": gmeta.get("anchor"),
            "cells": gmeta.get("cells"), "spaces": spaces,
            "stamp": {"key": k, "draft_key": place.get("draft_key"), "inputs": stamp_in, "tool": TOOL, "missing_bases": missing,
                      "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}}
    (out / "bundle.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    # draft.<id> is a symlink to a finished folder, swapped in one atomic rename: no request sees a half bundle.
    # Each build has a folder of its own, so a forced rebuild of the same key never empties the one being served
    final = bundles / f"draft.{place_id}"
    ver = bundles / f".draft.{place_id}.{k[:16]}.{time.time_ns():x}"
    out.rename(ver)
    link = bundles / f".draft.{place_id}.{os.getpid()}.link"
    link.unlink(missing_ok=True)
    link.symlink_to(ver.name)
    if final.exists() and not final.is_symlink():
        shutil.rmtree(final)
    os.replace(link, final)
    for old in bundles.glob(f".draft.{place_id}.*"):
        if old == ver:
            continue
        if not old.name.endswith((".tmp", ".link")):
            shutil.rmtree(old, ignore_errors=True)
        elif time.time() - old.lstat().st_mtime > 3600:  # left by a build that died: no live build takes an hour
            shutil.rmtree(old, ignore_errors=True) if old.is_dir() and not old.is_symlink() else old.unlink(missing_ok=True)
    try:   # the place's map follows its draft bundle (tools/places/placemap.py, keyed): a change the map shows redraws it
        from tools.places import placemap
        placemap.ensure(place_id, bundles, bundles.parent / "maps")
    except Exception as e:  # noqa: BLE001 - the studio asks for the map again and says why it has none
        print(f"place map {place_id}: {e!r}", file=sys.stderr)
    return {"bundle_id": f"draft.{place_id}", "key": k, "rebuilt": True, "refs": counts, "missing_bases": missing}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places draft_bundle")
    ap.add_argument("place_id")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    r = build(a.place_id, force=a.force)
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
