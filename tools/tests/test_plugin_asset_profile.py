"""The plugin tools read a model as the game's profile lays it: a mod's loose meshes (King of the Murkmire's
argonia\\clutter fences) are found through the profile's install record, in any case, though no plugin of the load
order sits in that mod's folder (ArgoniaPlugin Surface.Assets.Profile; the model check of `plugin.sh quests`)."""
import json
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"


def _env(stack):
    return {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
            "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "ARGONIA_STACK": str(stack),
            "ARGONIA_NW_ASSETS": str(stack / "none"), "ARGONIA_DERIVED": str(stack / "derived")}


def test_a_profile_mods_loose_mesh_is_found_in_any_case(tmp_path):
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, capture_output=True, text=True,
                       env=_env(tmp_path))
    assert b.returncode == 0, b.stdout[-2000:]
    stack = tmp_path / "stack"
    mesh = stack / "MO2/mods/kotm/Meshes/Argonia/Clutter/SaxhleelFence02.nif"
    mesh.parent.mkdir(parents=True)
    mesh.write_bytes(b"NIF")
    (stack / "installed-NewWorld.json").write_text(json.dumps(
        {"files": {"meshes/argonia/clutter/saxhleelfence02.nif": ["kotm", "x"]}}))
    data = tmp_path / "Data"
    data.mkdir()
    (data / "Skyrim.esm").write_bytes(b"TES4")
    dll = str(out / "ArgoniaPlugin.dll")
    got = tmp_path / "got.nif"
    r = subprocess.run(["dotnet", dll, "asset", "meshes\\argonia\\clutter\\SaxhleelFence02.nif",
                        str(got), str(data / "Skyrim.esm")], cwd=REPO, env=_env(stack), capture_output=True, text=True)
    assert r.returncode == 0 and got.read_bytes() == b"NIF", r.stdout + r.stderr
    r = subprocess.run(["dotnet", dll, "asset", "meshes\\argonia\\clutter\\absent.nif", str(got),
                        str(data / "Skyrim.esm")], cwd=REPO, env=_env(stack), capture_output=True, text=True)
    assert r.returncode != 0


def test_a_model_we_make_is_found_in_its_derived_folder(tmp_path):
    """2026-12-20: the city kit's statics and the Eye's made models live in derived folders the update lays loose, and
    the model check called all nine missing from the load order."""
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, capture_output=True, text=True,
                       env=_env(tmp_path))
    assert b.returncode == 0, b.stdout[-2000:]
    stack = tmp_path / "stack"
    mesh = stack / "derived/argonia-gideon/meshes/Argonia/Gideon/ARGGidArena.nif"
    mesh.parent.mkdir(parents=True)
    mesh.write_bytes(b"KIT")
    data = tmp_path / "Data"
    data.mkdir()
    (data / "Skyrim.esm").write_bytes(b"TES4")
    got = tmp_path / "got.nif"
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "asset", "Meshes\\Argonia\\Gideon\\ARGGidArena.nif",
                        str(got), str(data / "Skyrim.esm")], cwd=REPO, env=_env(stack), capture_output=True, text=True)
    assert r.returncode == 0 and got.read_bytes() == b"KIT", r.stdout + r.stderr


def test_a_seat_refuses_a_model_it_cannot_read_never_its_bounds(tmp_path):
    """2026-12-20: the floor reader stood a kit shell's unread model in by its bounds, whose top is the roof, and seated
    MN06's cellar tally and chest 240 units up without a word."""
    if not DOTNET.exists():
        pytest.skip("~/.dotnet is absent")
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, capture_output=True, text=True,
                       env=_env(tmp_path))
    assert b.returncode == 0, b.stdout[-2000:]
    data = tmp_path / "Data"
    data.mkdir()
    (data / "Skyrim.esm").write_bytes(b"TES4")
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "surface-strict", "Argonia\\Gideon\\ARGGidWatchShell.nif",
                        str(data / "Skyrim.esm")], cwd=REPO, env=_env(tmp_path / "stack"), capture_output=True, text=True)
    assert r.stdout.startswith("refused: the model Argonia\\Gideon\\ARGGidWatchShell.nif"), r.stdout + r.stderr
