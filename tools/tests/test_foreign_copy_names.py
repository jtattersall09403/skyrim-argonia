"""A record ForeignCopy copies out of a localized plugin keeps its name (owner, #128 item 33): read without its
string tables, every copy of a Skyrim, DLC or Creation Club record reached the game with an empty name (ingredients
shown as <missing name>, chests with no prompt). `newworld copyname-selftest` copies, writes and reads back."""
import os
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
DOTNET = Path.home() / ".dotnet"
DATA = Path.home() / "games/skyrimse/Data"


@pytest.mark.deploy
def test_a_copy_of_a_localized_record_keeps_its_name():
    if not DOTNET.exists() or not (DATA / "ccBGSSSE037-Curios.esl").exists():
        pytest.skip("~/.dotnet or the game's Data is absent")
    env = {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
           "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=env, capture_output=True,
                       text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "copyname-selftest", str(DATA),
                        "ccBGSSSE037-Curios.esl", "ccBGSSSE037_Saltrice"], cwd=REPO, env=env, capture_output=True,
                       text=True)
    assert r.returncode == 0 and '"Saltrice"' in r.stdout, r.stdout[-2000:] + r.stderr[-2000:]


@pytest.mark.deploy
def test_a_copy_finds_its_mods_loose_strings_apart_from_the_plugin():
    """The catalogue unpacks a plugin apart from its mod's strings folder (lower case, in the staged mod): the copy
    still keeps its name (#128 item 33: nine Bonemold weapons reached the world file nameless)."""
    mod = Path.home() / ".argonia/stack/MO2/mods/bonemold-weapon-pack/strings"
    if not DOTNET.exists() or not mod.is_dir() or not (REPO / "out/places/catalogue/plugins").is_dir():
        pytest.skip("~/.dotnet, the staged Bonemold mod or the catalogue is absent")
    env = {**os.environ, "DOTNET_ROOT": str(DOTNET), "PATH": f"{DOTNET}:{os.environ['PATH']}",
           "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}
    out = REPO / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["flock", "-o", str(Path.home() / ".argonia/dotnet-build.lock"), "dotnet", "build", "-c",
                        "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=REPO, env=env, capture_output=True,
                       text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "copyname-selftest", str(DATA),
                        "BSMBonemoldSet.esp", "BSMAnBonemoldDagger"], cwd=REPO, env=env, capture_output=True,
                       text=True)
    assert r.returncode == 0 and '"Bonemold Dagger"' in r.stdout, r.stdout[-2000:] + r.stderr[-2000:]
