"""The read-back of a package's Unlock On Arrival (tools/ArgoniaPlaces/Build People.UnlockOnArrival, used by `dump`):
a templated package's inputs carry no names, the template holds them, so the read must find the input through the
template. Read on vanilla: Belethor's shop package and Alvor's household meal open their doors; a guard's meal does not."""
import os
import subprocess
from pathlib import Path

import pytest

from tools.places import build

SKYRIM = Path(os.environ.get("ARGONIA_DATA") or Path.home() / "games/skyrimse/Data") / "Skyrim.esm"


@pytest.mark.skipif(not SKYRIM.exists() or not (Path.home() / ".dotnet/dotnet").exists(), reason="needs Skyrim.esm and dotnet (the build VM)")
def test_the_read_back_finds_vanilla_unlock_on_arrival():
    build.build_tool()
    r = subprocess.run(["dotnet", str(build.TOOL), "unlockread", "Skyrim.esm", "Skyrim.esm:02BE19", "Skyrim.esm:01CB09",
                        "Skyrim.esm:10C524"], env=build.DOTNET_ENV, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    got = dict(line.split()[1:3] for line in r.stdout.splitlines() if "unlock_on_arrival=" in line)
    assert got == {"WhiterunBelethorGeneralGoodsSellPackage": "unlock_on_arrival=true",
                   "AlvorSigridDortheEat20x1": "unlock_on_arrival=true",
                   "GuardRiftenEatDayShift20x4": "unlock_on_arrival=false"}
