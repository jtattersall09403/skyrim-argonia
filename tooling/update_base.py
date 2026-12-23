#!/usr/bin/env python3
"""What a fast update of named places starts from, and the made model folders its plugins draw.

    python3 tooling/update_base.py base              the key of the set of game files the update starts from
    python3 tooling/update_base.py kits <set> <plugin>...   the derived folders whose models those plugins name and the
                                                     set does not hold itself, one a line

base: the newest by commit of the set the play machine holds (play-machine.json) and the last checked one
(copyable.json, else ready.json), of those still on the disk, not marked bad, with every copied file as it was made
(the world file is not asked: the update names the one it sends). Under the blackout trial an update marks nothing
checked, so the set the machine holds is the newer; the sets these marks name are never pruned (deploy_keys.sh
seal_make).

kits: a kit's models live in ~/.argonia/derived/argonia-<name>/ (made on the machine, never committed). A plugin names
them as `argonia\\<name>\\...`, so the folders a set of plugins needs are read from the plugins, never from a list
somebody must remember to extend.
"""
from __future__ import annotations

import json
import mmap
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seal_whole  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("ARGONIA_STATE") or Path.home() / ".argonia" / "state")
DERIVED = Path(os.environ.get("ARGONIA_DERIVED") or Path.home() / ".argonia" / "derived")


def _mark(p: Path) -> dict:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def usable(d: Path) -> bool:
    """A set on the disk whose copied files are as they were made (faces are baked into it by an update)."""
    if not (d / "manifest.json").is_file() or (d / "bad").exists():
        return False
    outside = {f"{n} ({o['path']})" for n, o in _mark(d / "manifest.json").get("outside", {}).items()}
    return not [m for m in seal_whole.moved(d, "derived/argonia-faces/") if not any(o in m for o in outside)]


def older(a: str, b: str) -> bool:
    """Whether commit a is an ancestor of b."""
    return subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", a, b],
                          capture_output=True).returncode == 0


def base(state: Path = STATE) -> str | None:
    checked = _mark(state / "copyable.json") or _mark(state / "ready.json")
    held = _mark(state / "play-machine.json")
    sets = [m for m in (checked, held) if m.get("build") and usable(state / "seals" / m["build"])]
    if len(sets) == 2 and not older(checked.get("commit", ""), held.get("commit", "")):
        return checked["build"]
    return sets[-1]["build"] if sets else None


NAMED = re.compile(rb"argonia[\\/]([a-z0-9_-]+)[\\/]", re.I)


def named(plugin: Path) -> set[str]:
    """The folders under argonia\\ the plugin's paths name, lower case."""
    if not plugin.is_file() or not plugin.stat().st_size:
        return set()
    with plugin.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        return {x.group(1).decode().lower() for x in NAMED.finditer(m)}


def kits(held: Path, plugins: list[Path], derived: Path = DERIVED) -> list[str]:
    want = set().union(*(named(p) for p in plugins)) if plugins else set()
    out = []
    for d in sorted(derived.glob("argonia-*")):
        if (held / "derived" / d.name).is_dir():
            continue
        has = {x.name.lower() for sub in d.iterdir() if sub.name.lower() == "meshes"
               for a in sub.iterdir() if a.name.lower() == "argonia" for x in a.iterdir()}
        if has & want:
            out.append(d.name)
    return out


def main(argv: list[str]) -> int:
    if argv[:1] == ["base"] and len(argv) == 1:
        b = base()
        if b:
            print(b)
        return 0 if b else 1
    if argv[:1] == ["kits"] and len(argv) > 2:
        print("\n".join(kits(Path(argv[1]), [Path(p) for p in argv[2:]])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
