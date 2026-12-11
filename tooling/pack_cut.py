#!/usr/bin/env python3
"""Cut the staged mod packs to what the records reach: a loose model or texture nothing reaches is deleted.

A model is reached when a plugin (any staged mod's, the game's or our own built world and places) or a config names
it, when our still copies are made from it (tools/newart/still.py), when it lies in a folder the engine reads by name (actors, terrain, LOD, effects, markers), or when a reached
model names it. A texture is reached when a reached model, a plugin or a config names it by its exact path, when it
replaces a path some archive holds, when it is a map of a reached texture (`x_n.dds` beside `x.dds`), or when the
engine reads its folder by name (terrain, LOD, faces, the interface, the sky). The asset pool, the studio, the
checks and the world build all start from records, so nothing reads the rest. Only a row that is staged under its current key and already pushed to the play machine is cut (the
machine keeps every file; stack.py verify compares the machine with installed.json, never with this folder), and a
mod that packs its own archives is left whole. A restage lays the row whole again and the next tidy cuts it again.

  python3 tooling/pack_cut.py [--dry-run]     what goes, by mod, and the room it frees (the list kept in the state)
  python3 tooling/pack_cut.py --listed        delete exactly what the last dry run listed
The scan is cached under ~/.argonia/state/pack-cut.json, keyed by what is staged; it runs again only when that changes.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HOME = Path(os.environ.get("HOME", "/home/ubuntu"))
STACK = Path(os.environ.get("ARGONIA_STACK", HOME / ".argonia/stack"))
ASSETS = Path(os.environ.get("ARGONIA_NW_ASSETS", HOME / "games/skyrimse/newworld-assets"))
DATA = Path(os.environ.get("ARGONIA_DATA", HOME / "games/skyrimse/Data"))
STATE = Path(os.environ.get("TIDY_STATE", HOME / ".argonia/state"))
REPO = Path(__file__).resolve().parents[1]
MAIN = Path(os.environ.get("ARGONIA_MAIN", HOME / "skyrim-argonia"))  # the main tree: the built world and places

PLUGINS = (".esp", ".esm", ".esl")
TEXT = (".pex", ".json", ".jsonl", ".ini", ".txt", ".xml", ".btt", ".bto", ".swf", ".dll", ".toml", ".yaml", ".hkx")
ENGINE = ("terrain\\", "lod\\", "actors\\character\\", "interface\\", "sky\\", "landscape\\lod\\", "effects\\",
          "cubemaps\\", "water\\", "dyndolod\\")
ENGINE_MESHES = ("actors\\", "terrain\\", "lod\\", "dyndolod\\", "animobjects\\", "sky\\", "interface\\",
                 "effects\\", "magic\\", "water\\", "cameras\\", "markers\\", "marker", "_1stperson\\")
MAP = re.compile(r"_(n|msn|s|g|e|m|p|sk|b|bl|em|d|h|rim|spec|glow|env|envmask|mask)$")
EXT = re.compile(rb"\.(dds|nif)", re.I)
PRINTABLE = [c in (0x20, 0x21) or 0x23 <= c <= 0x7e or c >= 0x80 for c in range(256)]
RUN = re.compile(rb"[\x20\x21\x23-\x7e\x80-\xff]{1,255}?\.(dds|nif)(?![\x20\x21\x23-\x7e\x80-\xff])", re.I)  # cp1252 too; a quote ends a JSON path


def names(data: bytes, nif: bool = False) -> set[str]:
    """Every .dds and .nif path the bytes name, as a printable run (in a NIF, the run cut to its length-prefixed
    string, so a path is read exactly)."""
    out = set()
    if nif:
        # a NIF's strings are length-prefixed and run on with no gap: the byte after a path is the next string's
        # length, often a printable one ("...04.dds0"), so each path is read by its own length, never by what follows
        for m in EXT.finditer(data):
            e = m.end()
            for st in range(e - 5, max(e - 260, 3), -1):
                if not PRINTABLE[data[st]]:
                    break
                if int.from_bytes(data[st - 4:st], "little") == e - st:
                    out.add(data[st:e].decode("cp1252", "replace").lower())
                    break
    for m in RUN.finditer(data):
        s, e = m.start(), m.end()
        if nif:
            for st in range(s, e - 4):
                if st >= 4 and int.from_bytes(data[st - 4:st], "little") == e - st:
                    s = st
                    break
        out.add(data[s:e].decode("cp1252", "replace").lower())
    return out


def norm(t: str) -> str:
    """A data path under its root folder: `arch\\x.dds` for textures, `arch\\x.nif` for meshes."""
    t = t.replace("/", "\\").lower().strip().lstrip("\\")
    root = "textures\\" if t.endswith(".dds") else "meshes\\"
    if t.startswith(root):
        return t[len(root):]
    i = t.rfind("\\" + root)  # an authoring tool's absolute path; never a folder whose name merely ends in the word
    return t[i + len(root) + 1:] if i >= 0 else t


def _refs(p: str) -> set[str]:
    try:
        b = Path(p).read_bytes()
    except OSError:
        return set()
    return {norm(t) for t in names(b, p.lower().endswith(".nif"))}


def files(roots, ext) -> list[str]:
    out = []
    for r in roots:
        for dp, _, fn in os.walk(r):
            out += [os.path.join(dp, f) for f in fn if f.lower().endswith(ext)]
    return out


def _scan(paths, workers) -> set[str]:
    out = set()
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(_refs, paths, chunksize=100):
            out |= r
    return out


def meshes(mod: Path) -> dict[str, Path]:
    return {rel: f for f, rel in loose(mod, "meshes", ".nif")}


def alias_sources(table: Path = REPO / "mods" / "texture-aliases.json") -> set[str]:
    """The textures stack.py copies to the path a mesh names (mods/texture-aliases.json): the stage reads them."""
    try:
        return {norm(src) for _, src in json.loads(table.read_text())["aliases"].values()}
    except (OSError, ValueError, KeyError):
        return set()


def held_sources() -> set[str]:
    """The held models our still, swaying and hidden-card copies are made from (tools/newart/still.py, listed in
    newworld/sources/own/still_models.json): no plugin names them, since ours place the copy, yet `still build` reads
    them every update, so they are reached."""
    sys.path.insert(0, str(REPO))
    try:
        from tools.newart import still
        return {norm(m) for m in [*still.models(), *still.rigs(), *still.hides(), *still.marks()]}
    except Exception:   # a tree without the still copies' list: nothing more is reached
        return set()


def referenced(roots, mods: Path, workers: int = 2, plugin_roots=()) -> set[str]:
    """What the records reach: every model a plugin (any staged mod's, the game's, ours) or a config names, every
    model in a folder the engine reads by name, the models those models name, and every texture any of them names."""
    refs = _scan(files([*roots, *plugin_roots], PLUGINS + TEXT), workers)
    refs |= alias_sources() | held_sources()
    every = {}
    for r in roots:
        for mod in sorted(Path(r).iterdir()) if Path(r).is_dir() else ():
            if mod.is_dir():
                for rel, f in meshes(mod).items():
                    every.setdefault(rel, []).append(str(f))
    todo = {m for m in every if m in refs or m.startswith(ENGINE_MESHES)}
    done = set()
    while todo:
        got = _scan([f for m in todo for f in every[m]], workers)
        done |= todo
        refs |= got
        todo = {m for m in got if m in every and m not in done}
    return refs


def archived(roots) -> set[str]:
    """Every texture and model path any archive holds (a loose file at one of them replaces it)."""
    sys.path.insert(0, str(REPO))
    from tools.navmesh import bsa
    out = set()
    for r in roots:
        for p in Path(r).rglob("*.bsa"):
            try:
                out |= {norm(k) for k in bsa.Archive(bsa.local(p)).files if k.lower().endswith((".dds", ".nif"))}
            except (ValueError, OSError):
                continue
    return out


def loose(mod: Path, root: str, ext: str) -> list[tuple[Path, str]]:
    """(file, path under root) for every loose file of a mod with that extension, whatever the folders' case."""
    out = []
    for t in mod.iterdir() if mod.is_dir() else ():
        if t.is_dir() and t.name.lower() == root:
            out += [(f, str(f.relative_to(t)).replace("/", "\\").lower()) for f in t.rglob("*")
                    if f.is_file() and f.suffix.lower() == ext]
    return out


def textures(mod: Path) -> list[tuple[Path, str]]:
    return loose(mod, "textures", ".dds")


def used(rel: str, refs: set[str], arcs: set[str], bases: set[str]) -> bool:
    if rel in refs or rel in arcs:
        return True
    if rel.endswith(".nif"):
        return rel.startswith(ENGINE_MESHES)
    return rel.startswith(ENGINE) or MAP.sub("", rel[:-4]) in bases


def unused(mods: Path, refs: set[str], arcs: set[str], rows: set[str] | None = None) -> list[Path]:
    """Models no record reaches and textures nothing reached names, in the given rows; a mod with its own
    archive stays whole."""
    bases = {MAP.sub("", r[:-4]) for r in refs if r.endswith(".dds")}
    out = []
    for mod in sorted(mods.iterdir()) if mods.is_dir() else ():
        if rows is not None and mod.name not in rows:
            continue
        if mod.name.startswith("argonia-") or any(f.suffix.lower() == ".bsa" for f in mod.iterdir()):
            continue
        out += [f for f, rel in [*textures(mod), *loose(mod, "meshes", ".nif")] if not used(rel, refs, arcs, bases)]
    return out


def pushed_rows(stack: Path = STACK) -> set[str]:
    """Rows staged under their key whose laid files the play machine already has (stack.py push's sent.json). A row
    with stage progress on disk (stack.py's progress/<row>.json, cleared when the stage finishes) is being laid
    again: its old staged record still matches what was sent, but its folder is the new copy half laid, never cut."""
    sent_f = stack / "push" / "sent.json"
    sent = json.loads(sent_f.read_text()) if sent_f.exists() else {}
    out = set()
    for n, d in sent.items():
        if (stack / "progress" / f"{n}.json").exists():
            continue
        hf = stack / "staged" / f"{n}.files.json"
        if hf.exists():
            own = json.loads(hf.read_text())
            if hashlib.sha256("".join(sorted(f"{k}{h}" for k, h in own.items())).encode()).hexdigest() == d:
                out.add(n)
    return out


def stack_key(stack: Path = STACK) -> str:
    h = hashlib.sha256(Path(__file__).read_bytes())  # a change of these rules scans again
    for d in (stack / "staged", ASSETS):
        for f in sorted(d.glob("*")) if d.is_dir() else ():
            h.update(f"{f.name}{f.stat().st_mtime_ns}".encode())
    return h.hexdigest()[:16]


def plan(stack: Path = STACK, workers: int = 2) -> list[Path]:
    """The unused textures of the pushed rows that hold their only link (a file the asset folder shares by hard link
    frees nothing); the reference scan cached by stack_key, so an unchanged, already cut stack costs nothing."""
    mods = stack / "MO2" / "mods"
    rows = pushed_rows(stack)
    if not rows:
        return []
    cache, key = STATE / "pack-cut.json", stack_key(stack)
    try:
        c = json.loads(cache.read_text())
        if c.get("key") == key and not c.get("files"):
            return []          # this stack was cut and nothing was staged since
    except (OSError, ValueError):
        pass
    roots = [mods, ASSETS, DATA]
    ours = [MAIN / "out" / "newworld" / "plugin", MAIN / "out" / "places" / "plugin", MAIN / "out" / "places" / "catalogue"]
    out = [f for f in unused(mods, referenced(roots, mods, workers, ours), archived(roots), rows) if f.stat().st_nlink == 1]
    STATE.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"key": key, "files": len(out)}))
    (STATE / "pack-cut-files.txt").write_text("".join(f"{f}\n" for f in out))
    return out


def missing(stack: Path = STACK, workers: int = 2) -> dict[str, list[str]]:
    """Files of the pushed rows that their staged record lists, that something reaches, and that are not on disk:
    row -> the record's paths. A cut by an older reading of these rules leaves such files; `--missing` names them so
    they are laid back from the row's archive (stack.py stage --only ROW --into DIR), never the whole stack."""
    mods = stack / "MO2" / "mods"
    roots = [mods, ASSETS, DATA]
    ours = [MAIN / "out" / "newworld" / "plugin", MAIN / "out" / "places" / "plugin", MAIN / "out" / "places" / "catalogue"]
    refs, arcs = referenced(roots, mods, workers, ours), archived(roots)
    bases = {MAP.sub("", r[:-4]) for r in refs if r.endswith(".dds")}
    out: dict[str, list[str]] = {}
    for row in sorted(pushed_rows(stack)):
        mod = mods / row
        if not mod.is_dir() or row.startswith("argonia-") or any(f.suffix.lower() == ".bsa" for f in mod.iterdir()):
            continue
        have = {rel for _, rel in [*textures(mod), *loose(mod, "meshes", ".nif")]}
        own = json.loads((stack / "staged" / f"{row}.files.json").read_text())
        gone = [k for k in own if k.lower().endswith((".dds", ".nif")) and norm(k) not in have
                and used(norm(k), refs, arcs, bases)]
        if gone:
            out[row] = sorted(gone)
    return out


def mark_cut(stack: Path = STACK):
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / "pack-cut.json").write_text(json.dumps({"key": stack_key(stack), "files": 0}))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--listed", action="store_true", help="delete what the last --dry-run listed, if nothing was staged since")
    ap.add_argument("--missing", action="store_true", help="list, by row, the reached files a row's record holds that are not on disk")
    a = ap.parse_args(argv)
    if a.missing:
        gone = missing()
        print(json.dumps(gone, indent=1))
        print(f"{sum(len(v) for v in gone.values())} reached files missing in {len(gone)} rows", file=sys.stderr)
        return 1 if gone else 0
    if a.listed:
        c = json.loads((STATE / "pack-cut.json").read_text())
        if c.get("key") != stack_key():
            raise SystemExit("pack_cut: something was staged since the listing; run --dry-run again")
        fs = [Path(x) for x in (STATE / "pack-cut-files.txt").read_text().splitlines() if x]
        fs = [f for f in fs if f.is_file()]
    else:
        fs = plan()
    by = {}
    for f in fs:
        m = f.relative_to(STACK / "MO2" / "mods").parts[0]
        by[m] = by.get(m, 0) + f.stat().st_size
    for m, n in sorted(by.items(), key=lambda x: -x[1]):
        print(f"{m}: {len([f for f in fs if f.relative_to(STACK / 'MO2' / 'mods').parts[0] == m])} files, {n / 2**20:.0f} MB")
    print(f"{'would free' if a.dry_run else 'freed'} {sum(by.values()) / 2**30:.2f} GB in {len(fs)} unused models and textures")
    if not a.dry_run:   # 2026-12-09: the tidy's cut deleted 87 models and textures the game files reach (red-b26129)
        raise SystemExit("pack_cut lists only: the staged mods are changed by stack.py's own commands alone "
                         "(stage, prune, evict), never by this or any other tool")
    return 0


if __name__ == "__main__":
    sys.exit(main())
