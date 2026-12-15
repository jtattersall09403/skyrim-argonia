"""The worldspaces' borders listed in their cells, and the world map's blank cloud: a patch over the world file as it stands (docs/design/worldspaces.md,
"Borders"; the rebuild's stage `border`).

    python3 -m tools.newworld.border apply --plugin out/newworld/plugin
    python3 -m tools.newworld.border check --plugin out/newworld/plugin

A border region stops the player and frames the world map only in the cells that list it: each exterior cell lists
its worldspace's border region when the cell's square meets the inside of the border's polygon, and no other cell
does (Bethesda's rule, measured on Skyrim.esm and Dragonborn.esm by `check`). Each worldspace names the blank
cloud model (WRLD MODL), so the world map draws no cloud over our land: without one the game draws Skyrim's own cloud
bank at the origin, clear only over Skyrim's outline. `apply` writes the lists and the cloud model into
ArgoniaNewWorld.esm in place (ArgoniaPlugin `nwborders apply`); a file already so is not written, so the step run
again changes nothing, and it touches no other record. It also writes each worldspace's map pan box (WRLD MNAM NW and SE
cells, worldspaces.map_boxes: its border's cells, SOUTH_MARGIN further south) from <plugin>/worldspaces.json, so a world
file made before the rule takes it without a rebuild; `check` fails while an MNAM differs. `check` reads the file back: every border cell by the
rule, every worldspace's cloud model the blank one, every marker the game moves a player to inside its worldspace's border and bounds, and the rule against
Bethesda's own borders (5610 cells of Tamriel, 599 of Solstheim).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DLL = REPO / "out/tools/ArgoniaPlugin/ArgoniaPlugin.dll"
DATA = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games/skyrimse")) / "Data"
ESM = "ArgoniaNewWorld.esm"
STACK = Path(os.environ.get("ARGONIA_STACK") or Path.home() / ".argonia/stack")
CLOUD = "meshes/sky/blankworldmapcloudbank.nif"   # NewWorldBorders.CloudModel, under meshes


def cloud_laid(stack: Path = STACK, profile: str = "NewWorld") -> str | None:
    """The mod of the NewWorld profile that lays the blank cloud model loose, or None: a missing model would bring the
    game's own cloud bank back over the map."""
    modlist = stack / "MO2/profiles" / profile / "modlist.txt"
    if not modlist.exists():
        return None
    for line in modlist.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("+") and (stack / "MO2/mods" / line[1:].strip() / CLOUD).is_file():
            return line[1:].strip()
    return None


def write_boxes(plugin_dir: Path) -> str:
    """<plugin>/map-boxes.json, each worldspace's pan box from the worldspaces plan and the built cells; its path."""
    import json
    from tools.newworld import worldspaces
    from tools.newworld.world import mapdata
    g, _ = mapdata.grid(plugin_dir)
    plan = json.loads((plugin_dir / "worldspaces.json").read_text())
    path = plugin_dir / "map-boxes.json"
    path.write_text(json.dumps(worldspaces.map_boxes(plan, [g.cx0, g.cy_bottom, g.cx0 + g.cells_x - 1, g.cy_top]), indent=1))
    return str(path)


def plugin(*a: str) -> int:
    env = {**os.environ, "DOTNET_ROOT": str(Path.home() / ".dotnet"), "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1",
           "PATH": f"{Path.home() / '.dotnet'}:{os.environ.get('PATH', '')}"}
    return subprocess.run(["dotnet", str(DLL), "nwborders", *a], cwd=REPO, env=env).returncode


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=("apply", "check"))
    ap.add_argument("--plugin", default="out/newworld/plugin", help="the world's plugin folder")
    a = ap.parse_args(argv)
    esm = str((REPO / a.plugin / ESM) if not Path(a.plugin).is_absolute() else Path(a.plugin) / ESM)
    if a.step == "apply":
        return plugin("apply", esm, str(DATA), f"--boxes={write_boxes(Path(esm).parent)}")
    with open(Path(esm).parent / "border-check.txt", "w") as out:
        rc = 0
        for args in (("check", esm, f"--boxes={write_boxes(Path(esm).parent)}"), ("bethesda", str(DATA))):
            p = subprocess.run(["dotnet", str(DLL), "nwborders", *args], cwd=REPO, capture_output=True, text=True,
                               env={**os.environ, "DOTNET_ROOT": str(Path.home() / ".dotnet")})
            sys.stdout.write(p.stdout + p.stderr)
            out.write(p.stdout)
            rc = rc or p.returncode
        mod = cloud_laid()
        line = (f"  PASS the blank map cloud {CLOUD} is laid in the NewWorld profile by {mod}" if mod else
                f"  FAIL the blank map cloud {CLOUD} is laid by no enabled mod of the NewWorld profile ({STACK})")
        print(line)
        out.write(line + "\n")
        rc = rc or (0 if mod else 1)
    return rc


if __name__ == "__main__":
    sys.exit(main())
