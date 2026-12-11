"""A trader shows what the trader sells (tools/places/displays.py) and no spot is over-lit (interiors.lit_spots)."""
from tools.places import displays, interiors

BASES = {"sword": {"type": "WEAP", "edid": "SaxhleelSword"}, "nord": {"type": "STAT", "edid": "1stPersonKeening",
         "model": "weapons/keening/1stpersonkeening.nif"}, "knife": {"type": "WEAP", "edid": "GutKnife"},
         "fish": {"type": "INGR", "edid": "Salmon"}}


def test_a_display_model_at_a_stand_fails_and_a_listed_item_passes():
    rows = [{"id": "a", "base": "nord", "pos": [10, 0, 0]}, {"id": "b", "base": "sword", "pos": [20, 0, 0]}]
    bad = displays.faults({"r": rows}, BASES, [("Bex", "r", [0, 0, 0], {"sword"})])
    assert len(bad) == 1 and "a (1stPersonKeening)" in bad[0] and "display model" in bad[0]


def test_an_unlisted_weapon_fails_only_where_the_trader_sells_gear():
    rows = [{"id": "k", "base": "knife", "pos": [10, 0, 0]}]
    assert displays.faults({"r": rows}, BASES, [("Smith", "r", [0, 0, 0], {"sword"})])
    assert displays.faults({"r": rows}, BASES, [("Fishwife", "r", [0, 0, 0], {"fish"})]) == []


def test_a_ware_is_judged_at_the_nearest_traders_stand():
    rows = [{"id": "b", "base": "sword", "pos": [200, 0, 0]}]
    traders = [("Fishwife", "r", [0, 0, 0], {"fish", "knife"}), ("Smith", "r", [250, 0, 0], {"sword"})]
    assert displays.faults({"r": rows}, BASES, traders) == []


def test_a_spot_reached_by_seven_lights_fails():
    table = {"L": {"radius": 256, "flags": "Dynamic"}}
    rows = [{"id": f"l{i}", "base": "L", "pos": [i, 0, 100]} for i in range(7)]
    rows.append({"id": "t", "base": "table", "kind": "furniture", "pos": [0, 0, 0]})
    assert len(interiors.lit_spots(rows, table)) == 1
    assert interiors.lit_spots(rows[1:], table) == []


def test_a_bundle_base_with_no_model_takes_the_catalogues():
    from tools.places.look.scene import fill_from_catalogue
    bases = {"A": {"key": "A", "model": None, "type": "Armor"}}
    got = fill_from_catalogue(bases, {"A"}, {"A": {"key": "A", "model": "x/inv.nif"}})
    assert got == ["A"] and bases["A"]["model"] == "x/inv.nif" and bases["A"]["type"] == "Armor"


def test_a_model_with_a_broken_vertex_still_makes_a_cloud():
    import numpy as np
    from tools.places import shape
    T = np.array([[[0, 0, 0], [10, 0, 0], [0, 10, 0]], [[0, 0, 0], [np.nan, 0, 0], [0, 1, 0]]], float)
    P, N, s = shape.cloud(T)
    assert len(P) and np.isfinite(P).all()


def test_a_model_of_more_triangles_than_the_point_budget_ends():
    import numpy as np
    from tools.places import shape
    T = np.tile(np.array([[[0, 0, 0], [1, 0, 0], [0, 1, 0]]], float), (shape.MAX_POINTS // 2, 1, 1))
    P, _, _ = shape.cloud(T)
    assert 0 < len(P) <= shape.MAX_POINTS
