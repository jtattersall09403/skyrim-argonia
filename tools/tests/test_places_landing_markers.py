import math

from tools.places import build as B


def test_an_insect_spawner_gets_landing_markers_within_its_leash_and_others_none():
    ids = lambda key: f"ArgoniaNWPlaces.esp:{abs(hash(key)) % 0xFFFFFF:06X}"
    row = {"id": "hist-bugs-1", "base": "Skyrim.esm:0D96C3", "pos": [1000.0, 2000.0, 50.0], "disabled": False}
    got = B.landing_markers(row, ids)
    assert len(got) == B.LANDING_PER and all(g["base"] == "Skyrim.esm:022201" for g in got)
    for g in got:
        assert math.dist(g["pos"][:2], row["pos"][:2]) < 1000    # the insects look for a plant within 1000 units
        assert g["pos"][2] == 90.0 and g["space"] == "exterior"
    assert B.landing_markers({"id": "x", "base": "Skyrim.esm:000F42", "pos": [0, 0, 0]}, ids) == []
    assert B.landing_markers({"id": "y", "base": "Black Marsh.esm:0D96C3", "pos": [0, 0, 0]}, ids) == []
