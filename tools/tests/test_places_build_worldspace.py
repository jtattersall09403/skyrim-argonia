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


@pytest.mark.skipif(shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None, reason="no dotnet here")
def test_a_copy_names_the_worlds_ladder_copy_and_a_link_into_no_master_fails_by_name():
    """Write.LinkWorldCopies: a copied outfit naming a ladder item the world file carries names the world's copy; a link
    left into a plugin that is not a master fails the write naming the record, its place and the key."""
    PB.build_tool()
    r = subprocess.run(["dotnet", str(PB.TOOL), "linktest"], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got["linked"] == "World.esm:000123"
    assert "ANW_A_Outfit" in got["failed"] and "place fx" in got["failed"] and "Asset.esp:000900" in got["failed"]


@pytest.mark.skipif(shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None, reason="no dotnet here")
def test_a_world_navmesh_two_places_carry_alike_is_written_once_and_unlike_fails_naming_both():
    """Write.ClaimNav: the same bytes under one navmesh key are one record (the second place logs it and writes
    nothing); different bytes fail the write naming both places and the key."""
    PB.build_tool()
    r = subprocess.run(["dotnet", str(PB.TOOL), "navtest"], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "reed-sill carries it as jal-veesa does; written once" in r.stdout
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got["first"] is True and got["same"] is False and got["other"] is True
    assert "jal-veesa" in got["failed"] and "reed-sill" in got["failed"] and "W.esm:000A" in got["failed"]
    # a copy that is the world's own mesh is no change: the place that did change the cell writes it, in either order
    assert got["yields"] is False and got["takes"] is True and got["writes"] == ["jal-veesa", "camp"]
    assert "camp and nenria both change it" in got["both"]


@pytest.mark.skipif(shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None, reason="no dotnet here")
def test_a_carried_creatures_levelled_death_item_becomes_fixed_loot():
    """Decision 0035: a creature copied in with its own levelled death item (King of the Murkmire's bog blight) drops
    fixed loot: its level-1 entries in a list of ours, never the level-12 one."""
    PB.build_tool()
    r = subprocess.run(["dotnet", str(PB.TOOL), "deathtest"], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got == {"fixed": True, "items": ["Places.esp:000900x2"]}


@pytest.mark.skipif(shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None, reason="no dotnet here")
def test_a_copied_room_without_sky_loses_both_sky_flags_and_one_with_sky_keeps_them():
    """Write.Sky: a room whose space says no sky (the default) is written without ShowSky, UseSkyLighting or a sky
    region, as Skyrim.esm's rooms; one whose space says "sky": true keeps the source's."""
    PB.build_tool()
    r = subprocess.run(["dotnet", str(PB.TOOL), "skytest"], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert "ShowSky" not in got["off"] and "UseSkyLighting" not in got["off"] and "PublicArea" in got["off"]
    assert got["off_region"] is True
    assert "ShowSky" in got["on"] and "UseSkyLighting" in got["on"] and got["on_region"] is False



@pytest.mark.skipif(shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None, reason="no dotnet here")
def test_a_rooms_light_in_its_space_reaches_the_built_cell():
    """Write.Light: a room's space.json "light" sets the cell's lighting template, inherited whole, and any of its own
    ambient, directional and directional fade written on the cell (a softened room: a dim directional, a low fade)."""
    PB.build_tool()
    r = subprocess.run(["dotnet", str(PB.TOOL), "lighttest"], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got["template"] == "Skyrim.esm:0A1B2C"
    assert got["inherits"] == 0x7FF & ~0x1 & ~0x2 & ~0x40   # all but the ambient, directional colour and directional fade
    assert got["above"] == 40                               # a kit cave's six-sided ambient: what comes from above on Z-
    assert got["directional"] == [40, 36, 30] and abs(got["fade"] - 0.2) < 1e-6


@pytest.mark.skipif(shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None, reason="no dotnet here")
def test_a_rooms_water_in_its_space_reaches_the_built_cell():
    """Write.RoomWater: a room's space.json "water" floods the copied cell at one level, with the type it says."""
    PB.build_tool()
    r = subprocess.run(["dotnet", str(PB.TOOL), "roomwatertest"], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert "HasWater" in got["flags"] and got["height"] == -590 and got["type"] == "Skyrim.esm:000018"
