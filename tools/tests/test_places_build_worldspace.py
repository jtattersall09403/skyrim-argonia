"""The place builder reads the worldspace places stand in by name, from the worldspaces plan beside the world file,
never the first or only one of a split file (tools/ArgoniaPlaces/Build/Common.cs C.World; docs/design/worldspaces.md).
On the small world's split file: skipped where it is not built."""
import json
import shutil
import subprocess

import pytest

from tools.places import build as PB

SMALL = PB.ROOT / "out" / "newworld-small" / "plugin"
ESM = SMALL / "ArgoniaNewWorld.esm"


def _plan():
    return json.loads((SMALL / "worldspaces.json").read_text())


@pytest.mark.skipif(not (ESM.exists() and (SMALL / "worldspaces.json").exists()) or shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None,
                    reason="the small world's split file is not built here")
def test_the_builder_reads_the_mainland_of_a_split_world_by_name(tmp_path):
    plan = _plan()
    assert plan["isles"], "the small world's file is not split"
    PB.build_tool()
    box = plan["mainland"]["limit_box"]
    req = tmp_path / "req.json"
    req.write_text(json.dumps({"cells": [[box[0], box[1]]]}))
    out = tmp_path / "out.json"
    r = subprocess.run(["dotnet", str(PB.TOOL), "world", str(ESM), str(req), str(out)], env=PB.DOTNET_ENV,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads(out.read_text())["world_edid"] == plan["mainland"]["edid"]
