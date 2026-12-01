"""The new world's load order for a forms-only quest seed, one path a line: the game's masters, Magic Expanded's plugin, every master of the
places plugin found where the place build finds it, then ArgoniaNewWorld.esm and ArgoniaNWPlaces.esp.

    python3 -m tools.questform.provingground.loadorder [--world <dir>] [--places <dir>]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MAIN = Path(os.environ.get("ARGONIA_MAIN", "/home/ubuntu/skyrim-argonia"))   # built outputs live in the main tree's out/


MAGIC_PLUGIN = "Magic.esp"   # Magic Expanded: the plugin of the Mark and Recall tomes the magic station holds


def order(world: Path, places: Path) -> list[Path]:
    from tools.navmesh import esm
    from tools.places import build
    data = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games" / "skyrimse")) / "Data"
    out = [data / f for f in ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm")]
    nw, pl = world / "ArgoniaNewWorld.esm", places / "ArgoniaNWPlaces.esp"
    out.append(build._plugin_path(MAGIC_PLUGIN))     # the Mark and Recall tomes' own plugin (station 35)
    for m in esm.masters(pl) if pl.exists() else []:
        if m == "ArgoniaNewWorld.esm":
            continue
        p = build._plugin_path(m)
        if p not in out:
            out.append(p)
    return out + [nw] + ([pl] if pl.exists() else [])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default=str(MAIN / "out/newworld/plugin"))
    ap.add_argument("--places", default=str(MAIN / "out/places/plugin"))
    a = ap.parse_args(argv)
    for p in order(Path(a.world), Path(a.places)):
        if not p.exists():
            print(f"not found: {p}", file=sys.stderr)
            return 1
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
