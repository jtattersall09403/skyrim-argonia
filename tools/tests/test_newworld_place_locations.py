"""A place's location (docs/design/blocks.md, "A place's location"): one per built place, named as its record names it,
its kind's keywords, its region, the exterior cells it covers (mapdata.place_locations), and the read-back rows that
hold the written file to it (music/readback.location_rows). The record itself is proved by `nwmap selftest`
(test_newworld_nwmap.py)."""
import json

from tools.newworld.music import readback as R
from tools.newworld.world import mapdata as M

C = 4096


def place(tmp, pid, rows):
    d = tmp / pid / "spaces" / "exterior"
    d.mkdir(parents=True)
    (d / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def rec(pid, name, kind, x, y):
    return {"id": pid, "name": name, "place_kind_id": kind, "region_id": "murk-wood", "world_x": x, "world_y": y}


def test_a_built_place_covers_the_cells_of_its_own_buildings_marker_and_music(tmp_path):
    tmp = tmp_path
    place(tmp, "town-a", [{"kind": "building", "pos": [10, 10, 0]}, {"kind": "door", "pos": [C + 5, 10, 0]},
                                    {"kind": "tree", "pos": [5 * C, 10, 0]}])
    place(tmp, "town-a@variant", [{"kind": "building", "pos": [10, 10, 0]}])
    rows = {"town-a": rec("town-a", "Town A", "town", 100, 100), "ruin-b": rec("ruin-b", "Ruin B", "ayleid-ruin", 0, 0)}
    markers = [{"place": "town-a", "cell": [0, 1]}]
    locs = M.place_locations(rows, tmp, markers, [{"kind": "place", "id": "town-a", "cell": [0, -1]}], {"town-a": [[2, 0]]})
    assert [l["place"] for l in locs] == ["town-a"]   # a variant and a place not built get none
    a = locs[0]
    assert a["name"] == "Town A" and a["keywords"] == ["LocTypeTown", "LocTypeHabitation"] and a["region"] == "murk-wood"
    assert a["cells"] == [[0, -1], [0, 0], [0, 1], [1, 0], [2, 0]]   # never the tree's cell
    assert a["marker"] == "ANW_MapMarker_town_a" and M.LOC_FIRST <= int(a["fid"], 16) <= M.LOC_LAST


def test_a_cell_two_places_claim_is_the_nearer_ones(tmp_path):
    tmp = tmp_path
    place(tmp, "a", [{"kind": "building", "pos": [10, 10, 0]}, {"kind": "building", "pos": [C + 10, 10, 0]}])
    place(tmp, "b", [{"kind": "building", "pos": [C + 4000, 10, 0]}, {"kind": "building", "pos": [2 * C + 10, 10, 0]}])
    rows = {"a": rec("a", "A", "village", 0, 0), "b": rec("b", "B", "outpost", 2 * C + 2000, 0)}
    by = {l["place"]: l["cells"] for l in M.place_locations(rows, tmp, [], [], {})}
    assert by == {"a": [[0, 0]], "b": [[1, 0], [2, 0]]}


def test_a_cell_two_places_claim_is_the_ones_whose_rooms_open_there(tmp_path):
    """A fort's markers in a city's street never take the street, though the fort's centre is nearer (Thorn, 41 doors)."""
    way = {"kind": "door", "pos": [C + 10, 10, 0], "door": {"to_space": "House"}}
    place(tmp_path, "city", [way, {"kind": "building", "pos": [2 * C + 10, 10, 0]}])
    place(tmp_path, "fort", [{"kind": "marker", "pos": [C + 10, 10, 0]}, {"kind": "building", "pos": [10, 10, 0]},
                             {**way, "removed": True}, {"kind": "door", "pos": [C + 10, 10, 0]}])
    rows = {"city": rec("city", "City", "city", 4 * C, 0), "fort": rec("fort", "Fort", "fort", C, 0)}
    by = {l["place"]: l["cells"] for l in M.place_locations(rows, tmp_path, [], [], {})}
    assert by == {"city": [[1, 0], [2, 0]], "fort": [[0, 0]]}


def test_form_ids_are_stable_and_distinct():
    given = set()
    ids = [M.loc_fid(p, given) for p in ("helstrom", "jal-veesa", "outpost-m6-m66")]
    assert len(set(ids)) == 3 and ids[0] == M.loc_fid("helstrom", set())


def header():
    return {"regions": [{"edid": "ANW_Region_murk_wood", "map_name": "Murkwood"}],
            "locations": [{"edid": "ANW_Loc_World", "name": "Black Marsh", "parent": None},
                          {"edid": "ANW_Loc_murk_wood", "name": "Murkwood", "parent": "ANW_Loc_World"},
                          {"edid": "ANW_Loc_Place_town_a", "name": "Town A", "parent": "ANW_Loc_murk_wood",
                           "keywords": ["LocTypeTown", "LocTypeHabitation"]}]}


PLAN = [{"place": "town-a", "name": "Town A", "region": "murk-wood", "keywords": ["LocTypeHabitation", "LocTypeTown"],
         "cells": [[0, 0]]}]


def test_readback_passes_a_place_location_on_its_cells():
    cells = {(0, 0): {"region": "ANW_Region_murk_wood", "location": "ANW_Loc_Place_town_a"},
             (1, 0): {"region": "ANW_Region_murk_wood", "location": "ANW_Loc_murk_wood"}}
    rows = R.location_rows(header(), cells, PLAN)
    assert all(r[2] for r in rows), rows


def test_readback_fails_a_cell_left_on_the_region_and_a_wrong_name():
    cells = {(0, 0): {"region": "ANW_Region_murk_wood", "location": "ANW_Loc_murk_wood"}}
    rows = R.location_rows(header(), cells, PLAN)
    assert not rows[3][2] and rows[2][2]
    h = header()
    h["locations"][2]["name"] = "Black Marsh"
    assert not R.location_rows(h, cells, PLAN)[2][2]


def test_readback_accepts_a_place_over_a_border_under_its_own_region_only():
    h = header()
    h["regions"].append({"edid": "ANW_Region_other", "map_name": "Other"})
    h["locations"].append({"edid": "ANW_Loc_other", "name": "Other", "parent": "ANW_Loc_World"})
    cells = {(0, 0): {"region": "ANW_Region_other", "location": "ANW_Loc_Place_town_a"}}
    assert R.location_rows(h, cells, PLAN)[0][2]
    assert not R.location_rows(h, cells, [])[0][2]
    h["locations"][2]["parent"] = "ANW_Loc_other"  # parented to a region not its record's: the place row fails it
    assert not R.location_rows(h, cells, PLAN)[2][2]

