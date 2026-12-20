"""The new world's load order for a forms-only quest seed, one path a line: the game's masters, every master of the
places plugin and of Argonia.esp (the magic station's tomes) found where the place build finds it, then Argonia.esp,
ArgoniaNewWorld.esm and ArgoniaNWPlaces.esp, as the play machine loads them (infra/gpu-box/stack.ps1): the places
plugin masters Argonia.esp when a place sells one of its records (a court mage's spell tomes).

    python3 -m tools.questform.provingground.loadorder [--world <dir>] [--places <dir>]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MAIN = Path(os.environ.get("ARGONIA_MAIN", "/home/ubuntu/skyrim-argonia"))   # built outputs live in the main tree's out/


def argonia_esp() -> Path:
    """Argonia.esp built from this tree's own plugin/ (a lane's worktree builds it beside the forms it tests), else
    the main tree's."""
    own = REPO / "out/Argonia.esp"
    return own if own.exists() else MAIN / "out/Argonia.esp"


MAGIC_PLUGIN = "Magic.esp"   # Magic Expanded: the plugin of the Mark and Recall tomes the magic station holds


def order(world: Path, places: Path) -> list[Path]:
    from tools.navmesh import esm
    from tools.places import build
    data = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games" / "skyrimse")) / "Data"
    out = [data / f for f in ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm")]
    nw, pl = world / "ArgoniaNewWorld.esm", places / "ArgoniaNWPlaces.esp"
    arg = argonia_esp()
    # the magic station's tomes: Magic Expanded's own, and ours in Argonia.esp, whose masters (the magic mods and
    # the rest of the stack it is built over) come with it, in its own order
    masters = (esm.masters(arg) if arg.exists() else [MAGIC_PLUGIN]) + (esm.masters(pl) if pl.exists() else [])
    for m in masters:
        if m in ("ArgoniaNewWorld.esm", arg.name):
            continue
        p = build._plugin_path(m)
        if p not in out:
            out.append(p)
    return out + ([arg] if arg.exists() else []) + [nw] + ([pl] if pl.exists() else [])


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
