#!/usr/bin/env python3
"""Cut the staged mod packs to what can be used: a loose texture nothing names is deleted from the build VM's stack.

A texture is used when a model (.nif), a plugin, a script or a config of any staged mod, of the new world's asset
folders or of the game's Data names it; when it replaces a path some archive holds; when it is a map of a used
texture (`x_n.dds` beside `x.dds`); or when the engine finds it by its folder alone (terrain, LOD, faces, the
interface, the sky). Nothing names the rest, so nothing reads it: not the studio, the checks, the world build or
the game. Only a row that is staged under its current key and already pushed to the play machine is cut (the
machine keeps every file; stack.py verify compares the machine with installed.json, never with this folder), and a
mod that packs its own archives is left whole. A restage lays the row whole again and the next tidy cuts it again.

  python3 tooling/pack_cut.py [--dry-run]     what goes, by mod, and the room it frees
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

READ = (".nif", ".esp", ".esm", ".esl", ".pex", ".json", ".ini", ".txt", ".xml", ".btt", ".bto", ".swf", ".dll",
        ".hkx", ".toml", ".yaml")
ENGINE = ("terrain\\", "lod\\", "actors\\character\\", "interface\\", "sky\\", "landscape\\lod\\", "effects\\",
          "cubemaps\\", "water\\", "dyndolod\\")
MAP = re.compile(r"_(n|msn|s|g|e|m|p|sk|b|bl|em|d|h|rim|spec|glow|env|envmask|mask)$")
DDS = re.compile(rb"[\x20-\x7e]{1,255}\.dds", re.I)


def names(data: bytes, nif: bool = False) -> set[str]:
    """Every .dds path the bytes name: each printable run that ends in .dds (a superset of a NIF's length-prefixed
    strings; what is kept is judged by the path and also by its file name alone, so a run's leading bytes never
    lose a texture)."""
    return {m.group().decode("ascii").lower() for m in DDS.finditer(data)}


def norm(t: str) -> str:
    t = t.replace("/", "\\").lower().strip().lstrip("\\")
    i = t.rfind("textures\\")
    return t[i + 9:] if i >= 0 else t


def _refs(p: str) -> set[str]:
    try:
        b = Path(p).read_bytes()
    except OSError:
        return set()
    return {norm(t) for t in names(b, p.lower().endswith(".nif"))}


def readers(roots) -> list[str]:
    out = []
    for r in roots:
        for dp, _, fn in os.walk(r):
            out += [os.path.join(dp, f) for f in fn if f.lower().endswith(READ)]
    return out


def referenced(roots, workers: int = 2) -> set[str]:
    files, out = readers(roots), set()
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(_refs, files, chunksize=200):
            out |= r
    return out


def archived(roots) -> set[str]:
    """Every texture path any archive holds (a loose file at one of them replaces it)."""
    sys.path.insert(0, str(REPO))
    from tools.navmesh import bsa
    out = set()
    for r in roots:
        for p in Path(r).rglob("*.bsa"):
            try:
                out |= {norm(k) for k in bsa.Archive(bsa.local(p)).files if k.lower().endswith(".dds")}
            except (ValueError, OSError):
                continue
    return out


def textures(mod: Path) -> list[tuple[Path, str]]:
    """(file, path under textures\\) for every loose .dds of a mod, whatever the folders' case."""
    out = []
    for t in mod.iterdir() if mod.is_dir() else ():
        if t.is_dir() and t.name.lower() == "textures":
            out += [(f, str(f.relative_to(t)).replace("/", "\\").lower()) for f in t.rglob("*")
                    if f.is_file() and f.suffix.lower() == ".dds"]
    return out


def used(rel: str, refs: set[str], arcs: set[str], bases: set[str]) -> bool:
    if rel in refs or rel in arcs or rel.startswith(ENGINE):
        return True
    return MAP.sub("", rel[:-4].rsplit("\\", 1)[-1]) in bases


def unused(mods: Path, refs: set[str], arcs: set[str], rows: set[str] | None = None) -> list[Path]:
    bases = {MAP.sub("", r[:-4].replace("/", "\\").rsplit("\\", 1)[-1]) for r in refs if r.endswith(".dds")}
    out = []
    for mod in sorted(mods.iterdir()) if mods.is_dir() else ():
        if rows is not None and mod.name not in rows:
            continue
        if any(f.suffix.lower() == ".bsa" for f in mod.iterdir()):
            continue
        out += [f for f, rel in textures(mod) if not used(rel, refs, arcs, bases)]
    return out


def pushed_rows(stack: Path = STACK) -> set[str]:
    """Rows staged under their key whose laid files the play machine already has (stack.py push's sent.json)."""
    sent_f = stack / "push" / "sent.json"
    sent = json.loads(sent_f.read_text()) if sent_f.exists() else {}
    out = set()
    for n, d in sent.items():
        hf = stack / "staged" / f"{n}.files.json"
        if hf.exists():
            own = json.loads(hf.read_text())
            if hashlib.sha256("".join(sorted(f"{k}{h}" for k, h in own.items())).encode()).hexdigest() == d:
                out.add(n)
    return out


def stack_key(stack: Path = STACK) -> str:
    h = hashlib.sha256()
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
    out = [f for f in unused(mods, referenced(roots, workers), archived(roots), rows) if f.stat().st_nlink == 1]
    STATE.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"key": key, "files": len(out)}))
    (STATE / "pack-cut-files.txt").write_text("".join(f"{f}\n" for f in out))
    return out


def mark_cut(stack: Path = STACK):
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / "pack-cut.json").write_text(json.dumps({"key": stack_key(stack), "files": 0}))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    fs = plan()
    by = {}
    for f in fs:
        m = f.relative_to(STACK / "MO2" / "mods").parts[0]
        by[m] = by.get(m, 0) + f.stat().st_size
    for m, n in sorted(by.items(), key=lambda x: -x[1]):
        print(f"{m}: {len([f for f in fs if f.relative_to(STACK / 'MO2' / 'mods').parts[0] == m])} files, {n / 2**20:.0f} MB")
    print(f"{'would free' if a.dry_run else 'freed'} {sum(by.values()) / 2**30:.2f} GB in {len(fs)} unused textures")
    if not a.dry_run:
        for f in fs:
            f.unlink(missing_ok=True)
        mark_cut()
    return 0


if __name__ == "__main__":
    sys.exit(main())
