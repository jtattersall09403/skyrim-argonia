"""PlaceCheck's inside rule (ArgoniaPlugin PlaceCheck.cs): a quest thing a little into the surface it rests on (as the
seat keeps a hand-set spot, sunk up to 24) is bedded, not inside; one swallowed by most of its thickness fails
(`placecheck --selftest`; no game data)."""
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"


def _env():
    return {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}", "DOTNET_CLI_TELEMETRY_OPTOUT": "1"}


@pytest.mark.skipif(not (DOTNET / "dotnet").exists(), reason="no dotnet")
def test_bedded_things_pass_and_swallowed_ones_fail(tmp_path):
    out = tmp_path / "bin"
    b = subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=_env(),
                       capture_output=True, text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "placecheck", "--selftest"], cwd=REPO, env=_env(),
                       capture_output=True, text=True)
    assert r.returncode == 0 and "placecheck selftest: PASS" in r.stdout, r.stdout + r.stderr
