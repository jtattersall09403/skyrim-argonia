"""The world file's map step (ArgoniaPlugin NewWorldMap.cs, `nwmap apply`): the file comes out the same bytes from the
first apply as from every later one, its STAT group in one order (`nwmap selftest`: a small world file with statics of
its own and a master's planned as trees, applied three times; no game data). The LOD's keys and a built place's stamp
are read from the file, so an apply that moved bytes would make both stale."""
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"


def _env():
    return {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
            "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}


def test_apply_writes_the_same_file_from_its_first_run(tmp_path):
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=_env(),
                       capture_output=True, text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "nwmap", "selftest", str(tmp_path)], cwd=REPO,
                       env=_env(), capture_output=True, text=True)
    assert r.returncode == 0 and "nwmap selftest: PASS" in r.stdout, r.stdout + r.stderr


def test_the_marker_plugin_carries_only_what_the_world_file_lacks(tmp_path):
    """`nwmarkers selftest`: the marker plugin (NewWorldMarkers.cs) holds the one new and the one retyped marker (the
    world file's own reference by its form id), nothing it holds as it is; the check reads both files green; a plugin
    with a record other than a worldspace, a cell or a marker is refused; after a rebuild that gives the world file
    every marker, the old plugin is refused by its key and its marker is a double, and the plugin written again holds
    no record at all (no stale worldspace override); a form id entry is never changed."""
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=_env(),
                       capture_output=True, text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "nwmarkers", "selftest", str(tmp_path)], cwd=REPO,
                       env=_env(), capture_output=True, text=True)
    assert r.returncode == 0 and "nwmarkers selftest: PASS" in r.stdout, r.stdout + r.stderr
