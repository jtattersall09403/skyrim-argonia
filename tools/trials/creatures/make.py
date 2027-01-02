"""What the creature trials share: their plugin and their compiled scripts."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
MASTERS = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", "ArgoniaNewWorld.esm")


def prop(name: str, type_: str, value) -> dict:
    return {"name": name, "type": type_, "value": value}


def plugin(name: str, trial: dict, out: Path, scripts: Path = HERE / "papyrus") -> None:
    from tooling import papyrus_compile as C
    home = Path.home()
    out.mkdir(parents=True, exist_ok=True)
    (out / "Scripts").mkdir(exist_ok=True)
    src = out / "trial.json"
    src.write_text(json.dumps(trial, indent=1))
    build = home / ".argonia/scratch/creatures/trial-plugin"
    env = dict(os.environ, DOTNET_ROOT=str(home / ".dotnet"))
    subprocess.run([str(home / ".dotnet/dotnet"), "build", "-v", "q", "-o", str(build / "bin"), f"-p:BaseIntermediateOutputPath={build}/obj/",
                    str(HERE / "plugin/Trial.csproj")], check=True, env=env)
    subprocess.run([str(home / ".dotnet/dotnet"), str(build / "bin/Trial.dll"), str(src), str(out / name), *MASTERS], check=True, env=env)
    src.unlink()
    for s in sorted({r["script"] for r in trial["quests"]}):
        subprocess.run([str(C.EXE), "-g", "skyrim", "-f", str(C.FLAGS), "-i", ";".join(map(str, (scripts, C.SKSE, C.SOURCES))), "-o",
                        str(out / "Scripts"), "-q", "--ignorecwd", str(scripts / f"{s}.psc")], check=True, cwd=out)
