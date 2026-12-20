"""A record names its plugin in any case ("journey to baan malur.esp"); the world file's writer finds the file on disk
in its own case (ArgoniaPlugin ForeignCopy.PluginPath, `newworld pluginpath <data> <file>`)."""
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"


def _env():
    return {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
            "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}


def test_a_plugin_named_in_another_case_is_found(tmp_path):
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=_env(), capture_output=True,
                       text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    data = tmp_path / "Data"
    data.mkdir()
    (data / "Journey to Baan Malur.esp").write_bytes(b"TES4")
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "pluginpath", str(data),
                        "journey to baan malur.esp"], cwd=REPO, env=_env(), capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip() == str(data / "Journey to Baan Malur.esp"), r.stdout + r.stderr
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "pluginpath", str(data), "absent.esp"],
                       cwd=REPO, env=_env(), capture_output=True, text=True)
    assert r.returncode != 0 and "a worktree needs the main tree's out/places/catalogue" in r.stderr


def test_our_own_built_plugin_in_out_is_found(tmp_path):
    """Argonia.esp's spell tomes stand on a court mage's list: the places build reads our own plugin from out/, as
    extract.search_dirs does."""
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=_env(), capture_output=True,
                       text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    (tmp_path / "Data").mkdir()
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "Ours.esp").write_bytes(b"TES4")
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "pluginpath", str(tmp_path / "Data"),
                        "Ours.esp"], cwd=tmp_path, env=_env(), capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip() == str(tmp_path / "out" / "Ours.esp"), r.stdout + r.stderr
