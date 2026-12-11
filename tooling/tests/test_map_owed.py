"""The world map check: markers the built world file was never given are owed, not failed (2026-12-11: giving every
place a marker type turned 143 new markers into map check failures against the fixed world file)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("map_owed", Path(__file__).resolve().parents[1] / "map_owed.py")
mo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mo)

BUILT = {"markers": [{"place": "helstrom", "type": "City"}, {"place": "outpost-2-m68", "type": "Camp"}]}
FRESH = {"markers": [{"place": "helstrom", "type": "City"}, {"place": "outpost-2-m68", "type": "Docks"},
                     {"place": "agia-nero", "type": "ImperialTower"}]}


def test_a_new_places_marker_is_owed_not_failed():
    fails, owed = mo.split("nwmap check: ...\n  FAIL ANW_MapMarker_agia_nero missing\n", BUILT, FRESH)
    assert fails == [] and any("1 new markers" in o and "agia_nero" in o for o in owed)


def test_a_marker_the_world_file_should_hold_still_fails():
    fails, _ = mo.split("  FAIL ANW_MapMarker_helstrom missing\n  FAIL ANW_MapMarker_helstrom at (1, 2, 3)\n",
                        BUILT, FRESH)
    assert fails == ["FAIL ANW_MapMarker_helstrom missing", "FAIL ANW_MapMarker_helstrom at (1, 2, 3)"]


def test_a_retyped_marker_is_owed_and_lod_rules_are_not_judged():
    fails, owed = mo.split("  FAIL rule 3: x\n  FAIL planned object model a\\b.nif has no rule\n"
                           "  FAIL ANW_MapMarker_outpost_2_m68 type Camp\n", BUILT, FRESH)
    assert fails == [] and any("outpost_2_m68 Camp -> Docks" in o for o in owed)


def test_markers_the_plugin_carries_are_owed_no_more():
    """The marker plugin read with the world file: the check finds them, so nothing is owed."""
    fails, owed = mo.split("nwmap check: ...\n", BUILT, FRESH)
    assert fails == [] and owed == []


def test_a_wrong_type_the_places_did_not_change_and_a_double_fail():
    fails, _ = mo.split("  FAIL ANW_MapMarker_helstrom type Town\n  FAIL ANW_MapMarker_agia_nero double: x\n", BUILT, FRESH)
    assert fails == ["FAIL ANW_MapMarker_helstrom type Town", "FAIL ANW_MapMarker_agia_nero double: x"]
