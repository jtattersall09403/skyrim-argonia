"""A record of our own plugin on a list (Argonia.esp's spell tomes on Gideon's court mage, 2026-12-20) is linked by
mastering the plugin, never copied; a master that cannot be read is refused with the record and why, never a crash in
DropDangling. `newworld ownplugin-selftest` makes both cases."""
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"
OURS = Path.home() / "skyrim-argonia" / "out"


@pytest.mark.deploy
def test_a_tome_of_our_own_plugin_is_linked_and_a_missing_master_is_refused():
    if not DOTNET.exists() or not (OURS / "Argonia.esp").exists():
        pytest.skip("~/.dotnet or out/Argonia.esp is absent")
    env = {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
           "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=env, capture_output=True,
                       text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "ownplugin-selftest", str(OURS),
                        "900001:Argonia.esp"], cwd=REPO, env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "linked: True" in r.stdout and "foreign copy refused" in r.stdout, r.stdout[-2000:]
