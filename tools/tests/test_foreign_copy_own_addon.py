"""ForeignCopy's beast-addon ordering reads an addon our own world file already holds (a Linked copy, such as the
world's ladder items) from the file being written, never as a plugin on disk: ArgoniaNewWorld.esm is not in Data
while the esm stage writes it, and the lookup threw FileNotFoundException (`newworld addon-selftest`)."""
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"


def test_an_addon_of_our_own_file_is_read_from_the_file_being_written():
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    env = {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
           "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=env, capture_output=True,
                       text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "addon-selftest"], cwd=REPO, env=env,
                       capture_output=True, text=True)
    assert r.returncode == 0 and "addon selftest: PASS" in r.stdout, r.stdout + r.stderr
