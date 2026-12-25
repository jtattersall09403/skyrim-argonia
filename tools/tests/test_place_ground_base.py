"""Every place tool that reads the world's land for a place's own land rows reads the world file's (Land.finished, its road
beds in it): the build lays the rows over that file, and rows cut on Land.heights() left a hill in Fort Thornmoth's court."""
import re
from pathlib import Path

import tools.places

PLACES = Path(tools.places.__file__).parent


def test_no_place_tool_reads_the_land_before_its_road_beds():
    bad = [f"{f.relative_to(PLACES)}:{n}" for f in PLACES.rglob("*.py") if "navmesh" in (text := f.read_text())
           for n, line in enumerate(text.splitlines(), 1) if re.search(r"\b(?:L|W|land)\.heights\(\)", line)]
    assert not bad, f"read Land.finished(), the ground the build lays a place's rows over: {bad}"
