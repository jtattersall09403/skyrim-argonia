#!/usr/bin/env python3
"""The staged mods' record against the disk: every file installed-NewWorld.json lists is on disk in its mod (loose,
whatever its case, or in one of the mod's own archives; a `..\\name` beside the game in MO2's root). Installed mods
are never thinned: a place drafted later carries from them, so every file is kept whether anything uses it yet or not.

    python3 tooling/stack_record.py check          missing files, by mod; exit 1 when any is missing (0 is the rule)
    python3 tooling/stack_record.py rows           the mods with a file missing, to stage again:
                                                   python3 infra/gpu-box/stack.py stage --again $(... rows)
    python3 tooling/stack_record.py reach [--json FILE]
                                                   of the missing, which the game reaches now (by mod, with examples):
                                                   what a player met missing, for the walk

"Reached" is computed here from the files themselves, never from tooling/pack_cut.py's notion of used (which cut
reached files twice). A missing file is reached when:
  - its path, or its path below its top folder (meshes\\, textures\\, sound\\ ...), is named as a string by any plugin
    on this machine (the game's, every staged mod's, the asset mods', our built world's and places'; compressed
    records read inflated), by any model on disk in any staged mod, or by our place files and still copies;
  - it overrides a path some archive (the game's or a mod's) holds: a loose override the mod needs;
  - it is a weight or map variant of a reached file (x_0.nif / x_1.nif; a texture map x_n.dds of a reached x.dds);
  - it is not a model, a texture or a sound file judged by name: scripts, configs, interface, animations, plugins,
    archives, faces, voice, LOD and terrain are reached by the engine by convention and are never judged unreached;
    nor is a far copy (x_lod.nif, x_lod_flat.nif), which the LOD build reads beside its model by name.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HOME = Path(os.environ.get("HOME", "/home/ubuntu"))
STACK = Path(os.environ.get("ARGONIA_STACK", HOME / ".argonia/stack"))
DATA = Path(os.environ.get("ARGONIA_DATA", HOME / "games/skyrimse/Data"))
ASSETS = Path(os.environ.get("ARGONIA_NW_ASSETS", HOME / "games/skyrimse/newworld-assets"))
STATE = Path(os.environ.get("TIDY_STATE", HOME / ".argonia/state"))
MAIN = Path(os.environ.get("ARGONIA_MAIN", HOME / "skyrim-argonia"))
REPO = Path(__file__).resolve().parents[1]
RECORD = "installed-NewWorld.json"
PLUGINS = (".esp", ".esm", ".esl")
JUDGED = (".nif", ".dds", ".wav", ".xwm", ".tri")     # files judged by name; everything else is reached by convention
CONVENTION = ("facegendata\\", "sound\\voice\\", "\\lod\\", "lod\\", "terrain\\", "interface\\", "scripts\\",
              "actors\\character\\animations", "dyndolod\\", "skse\\", "seq\\", "strings\\", "grass\\")
MAP = re.compile(r"_(n|msn|s|g|e|m|p|sk|b|bl|em|d|h|rim|spec|glow|env|envmask|mask|cube|a|r)\.dds$")
EXT = rb"nif|dds|wav|xwm|tri|hkx|fuz|egm|egt|btr|bto|btt|bsa|esp|esm|esl|swf|pex|psc|lip|kf|seq"
RUN = re.compile(rb"[\x20-\x7e]{1,255}?\.(?:" + EXT + rb")(?![A-Za-z0-9])", re.I)


def norm(s: str) -> str:
    s = s.strip().replace("/", "\\").lower()
    while s.startswith(("\\", ".\\")):
        s = s[1:] if s[0] == "\\" else s[2:]
    return s[5:] if s.startswith("data\\") else s


def strings(b: bytes) -> set[str]:
    out = set()
    for m in RUN.finditer(b):
        t = m.group(0).decode("latin-1")
        # a run may start in a neighbouring field's bytes: every tail after a separator counts as well
        t = norm(t)
        out.add(t)
        for i, c in enumerate(t):
            if c in " :=\"'|,;" and i + 1 < len(t):
                out.add(norm(t[i + 1:]))
    return out


def plugin_bytes(path: Path) -> bytes:
    """A plugin's bytes with every compressed record inflated (so a model path inside one is read)."""
    raw = path.read_bytes()
    out = [raw]

    def walk(b: bytes, i: int, end: int):
        while i + 24 <= end:
            typ, size = b[i:i + 4], int.from_bytes(b[i + 4:i + 8], "little")
            if typ == b"GRUP":
                if size < 24:
                    return
                walk(b, i + 24, min(i + size, end))
                i += size
                continue
            flags = int.from_bytes(b[i + 8:i + 12], "little")
            body = b[i + 24:i + 24 + size]
            if flags & 0x40000 and len(body) > 4:
                try:
                    out.append(zlib.decompress(body[4:]))
                except zlib.error:
                    pass
            i += 24 + size

    walk(raw, 0, len(raw))
    return b"\n".join(out)


def _plugin_names(path: str) -> set[str]:
    try:
        return strings(plugin_bytes(Path(path)))
    except OSError:
        return set()


def _file_names(path: str) -> set[str]:
    try:
        return strings(Path(path).read_bytes())
    except OSError:
        return set()


def record() -> dict[str, str]:
    """Data path (lower case, backslashes) -> its mod, as the stage recorded it."""
    d = json.loads((STACK / RECORD).read_text())
    return {norm(k): v[0] for k, v in d["files"].items()}


def disk(mod: Path) -> set[str]:
    out = set()
    for root, _, fs in os.walk(mod):
        rel = os.path.relpath(root, mod)
        for f in fs:
            out.add(norm(os.path.join(rel, f) if rel != "." else f))
    return out


def archive_files(paths) -> set[str]:
    sys.path.insert(0, str(REPO))
    from tools.navmesh import bsa
    out = set()
    for p in paths:
        try:
            out |= {norm(f) for f in bsa.Archive(bsa.local(p)).files}
        except (ValueError, OSError):
            continue
    return out


def missing(rec: dict[str, str] | None = None) -> dict[str, list[str]]:
    rec = record() if rec is None else rec
    mods = STACK / "MO2" / "mods"
    by: dict[str, list[str]] = {}
    for k, m in rec.items():
        by.setdefault(m, []).append(k)
    out = {}
    for m, ks in sorted(by.items()):
        d = mods / m
        if not d.is_dir():
            continue   # a row laid elsewhere (a tool, the root): not the mods' record to judge
        # a file the record lists as `..\\name` goes beside the game, not into Data: MO2's root folder
        have = disk(d) | archive_files(sorted(d.glob("*.bsa"))) | {"..\\" + k for k in disk(mods.parent / "root")}
        gone = sorted(k for k in ks if k not in have and not k.endswith(".bsa"))
        if gone:
            out[m] = gone
    return out


def name_sources() -> tuple[list[str], list[str]]:
    """(plugins, other files whose strings name assets)."""
    plugins, files = [], []
    for root in (DATA, STACK / "MO2" / "mods", ASSETS, MAIN / "out"):
        for dp, dn, fs in os.walk(root):
            if root == MAIN / "out" and any(x in dp for x in ("/.venv", "/node_modules")):
                dn[:] = []
                continue
            for f in fs:
                lf = f.lower()
                if lf.endswith(PLUGINS):
                    plugins.append(os.path.join(dp, f))
                elif root == STACK / "MO2" / "mods" and lf.endswith((".nif", ".ini", ".json", ".txt", ".xml", ".pex")):
                    files.append(os.path.join(dp, f))
    for f in (MAIN / "newworld" / "places").rglob("*.json*"):
        files.append(str(f))
    for f in (MAIN / "tools" / "newart").glob("*.json"):
        files.append(str(f))
    return sorted(set(plugins)), files


def names(workers: int = 4) -> set[str]:
    plugins, files = name_sources()
    out: set[str] = set()
    with ProcessPoolExecutor(workers) as ex:
        for s in ex.map(_plugin_names, plugins, chunksize=4):
            out |= s
        for s in ex.map(_file_names, files, chunksize=64):
            out |= s
    return out


def tail(k: str) -> str:
    return k.split("\\", 1)[1] if "\\" in k else k


def reached(k: str, named: set[str], arcs: set[str]) -> str | None:
    """Why the game reaches k (a missing file), or None."""
    if not k.endswith(JUDGED):
        return "reached by convention (not a model, texture or sound)"
    if any(c in k for c in CONVENTION):
        return "read by the engine by its folder"
    if re.search(r"_lod(_flat)?(_\d)?\.(nif|dds)$|lod\.(nif|dds)$", k):
        return "a far (LOD) copy, read by the LOD build by its name"
    if k in named or tail(k) in named:
        return "named"
    if k in arcs:
        return "overrides an archived file"
    if k.endswith((".nif",)) and re.search(r"_[01]\.nif$", k):
        twin = k[:-6] + ("_1.nif" if k.endswith("_0.nif") else "_0.nif")
        if twin in named or tail(twin) in named:
            return "weight twin of a named model"
    if k.endswith(".dds"):
        base = MAP.sub(".dds", k)
        if base != k and (base in named or tail(base) in named):
            return "a map of a named texture"
    return None


def reach_report(workers: int = 4) -> dict:
    gone = missing()
    named = names(workers)
    arcs = archive_files(sorted(DATA.glob("*.bsa")) + sorted((STACK / "MO2" / "mods").glob("*/*.bsa")))
    rep = {"missing": sum(map(len, gone.values())), "reached": {}, "unreached": {}}
    for m, ks in gone.items():
        for k in ks:
            why = reached(k, named, arcs)
            if why:
                rep["reached"].setdefault(m, []).append([k, why])
            else:
                rep["unreached"].setdefault(m, []).append(k)
    return rep


def check() -> tuple[int, list[str]]:
    """Missing files by mod: (count, lines)."""
    gone = missing()
    n = sum(map(len, gone.values()))
    lines = [f"{m}: {len(ks)} missing (e.g. {ks[0]})" for m, ks in sorted(gone.items(), key=lambda x: -len(x[1]))]
    return n, lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("verb", choices=("check", "reach", "rows"))
    ap.add_argument("--json")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    if a.verb == "check":
        n, lines = check()
        print("\n".join(lines))
        print(f"{n} files of the staged mods' record are missing from the disk")
        return 1 if n else 0
    if a.verb == "rows":
        print(" ".join(sorted(missing())))
        return 0
    rep = reach_report(a.workers)
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1))
    nr = sum(map(len, rep["reached"].values()))
    nu = sum(map(len, rep["unreached"].values()))
    print(f"{rep['missing']} missing: {nr} reached in {len(rep['reached'])} mods, {nu} unreached")
    for m, ks in sorted(rep["reached"].items(), key=lambda x: -len(x[1])):
        print(f"  reached {m}: {len(ks)}")
    ex = [f"{m}|{k} ({w})" for m, ks in rep["reached"].items() for k, w in ks[:2]][:10]
    print("examples:\n  " + "\n  ".join(ex))
    return 0


if __name__ == "__main__":
    sys.exit(main())
