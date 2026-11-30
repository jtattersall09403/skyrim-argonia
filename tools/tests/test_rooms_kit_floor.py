"""The Argonian room kit's shells as measured units (tools/places/kit/floor.py): each shell's floor height, outline and
`with` pieces come from real triangles, every layout piece stands inside the outline at that height, every doorway is
clear of the shell door's arrival, and a layout that could not be laid says why."""
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "newworld/sources/rooms/argonian-kit.json"
CATALOGUE_CANDIDATES = [ROOT / "out/places/catalogue/bases.jsonl", Path.home() / "skyrim-argonia/out/places/catalogue/bases.jsonl"]
WALLS = ("MurkmireHousePartionIntWall03", "MurkmireHousePartionIntWall03Door")


def _kit():
    return json.loads(KIT.read_text())


def _inside(poly, x, y, margin=0.0):
    """A point in the convex counter-clockwise outline, `margin` units in from every edge (negative lets it out)."""
    for i in range(len(poly)):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % len(poly)]
        ex, ey = bx - ax, by - ay
        if (ex * (y - ay) - ey * (x - ax)) / max(math.hypot(ex, ey), 1e-9) < margin:
            return False
    return True


def test_every_shell_is_measured_as_a_unit():
    for s in _kit()["shells"]:
        assert isinstance(s["floor_z"], (int, float)) and len(s["floor_shape"]) >= 3, s["edid"]
        assert s["floor_area_m2"] > 0 and isinstance(s["upper_levels"], bool) and isinstance(s["with"], list), s["edid"]
        assert "floor_rect" not in s, s["edid"]
        for w in s["with"]:
            assert {"base", "pos", "rot_z", "why"} <= set(w), (s["edid"], w)


def test_with_pieces_resolve_in_the_catalogue():
    cat = None
    for p in CATALOGUE_CANDIDATES:
        if p.exists():
            cat = {json.loads(line)["key"] for line in p.open()}
            break
    if cat is None:
        pytest.skip("catalogue bases.jsonl absent")
    for s in _kit()["shells"]:
        for w in s["with"]:
            assert w["base"] in cat, (s["edid"], w)


def test_every_layout_piece_stands_inside_the_floor_shape_at_floor_z():
    for s in _kit()["shells"]:
        for lay in s["layouts"]:
            for p in lay["pieces"]:
                assert p["piece"] in WALLS, (s["edid"], p)
                assert p["pos"][2] == s["floor_z"], (s["edid"], lay["name"], p)
                assert _inside(s["floor_shape"], p["pos"][0], p["pos"][1], -30), (s["edid"], lay["name"], p)
                assert 0.9 <= p["scale"] <= 1.12, (s["edid"], p)
        if "partion" in s["edid"].lower():
            assert not any(lay["pieces"] for lay in s["layouts"]), s["edid"]


def test_every_doorway_is_clear_of_the_arrival():
    for s in _kit()["shells"]:
        arr = (s.get("door") or {}).get("arrival")
        for lay in s["layouts"]:
            assert bool(lay["doorways"]) == bool(lay["pieces"]), (s["edid"], lay["name"])
            for dx, dy in lay["doorways"]:
                if arr:
                    assert math.hypot(dx - arr[0], dy - arr[1]) >= 100 - 1e-6, (s["edid"], lay["name"], [dx, dy], arr)


def test_a_dropped_layout_says_why_and_open_is_kept():
    for s in _kit()["shells"]:
        assert s["layouts"] and s["layouts"][0]["name"] == "open", s["edid"]
        for d in s["layouts_dropped"]:
            assert d["name"] and d["why"], s["edid"]
