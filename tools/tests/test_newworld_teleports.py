"""Teleport cells of the new world (tools/newworld/teleports.py): every arrival on land above the water, in the
place's own cell, clear of placed objects; the console names."""
import json

import numpy as np

from tools.newworld import teleports as tp
from tools.newworld.world import units as su
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def world(tmp_path, h, cx0=-3, cy_top=-150, refs=()):
    """A tiny built world: land manifest, heightmap, cells.json and refs under <tmp>/plugin."""
    p = tmp_path / "plugin"
    (p / "land").mkdir(parents=True)
    (p / "refs" / "flora").mkdir(parents=True)
    g = {"build_id": "t", "width": h.shape[1], "height": h.shape[0], "origin_x": cx0 * 4096.0,
         "origin_y": (cy_top + 1) * 4096.0, "water": 0.0}
    (p / "land" / "manifest.json").write_text(json.dumps({"grid": g, "marker": {"cell": [cx0, cy_top]}}))
    np.save(p / "land" / "limited.npy", np.rint(h / su.VHGT_STEP_UNITS).astype(np.int32))  # VHGT steps, as land.py writes
    (p / "cells.json").write_text(json.dumps({"cells": {}}))
    (p / "refs" / "flora" / "cy-150.jsonl").write_text("".join(json.dumps({"x": x, "y": y}) + "\n" for x, y in refs))
    return p, su.Grid("t", h.shape[1], h.shape[0], g["origin_x"], g["origin_y"], 0.0)


def test_coc_name():
    assert tp.coc_name("Fort Gysilla") == "ANWFortGysilla"
    assert tp.coc_name("Uzu-Tegh") == "ANWUzuTegh"
    assert tp.coc_name("Wreck of the Silt Bride") == "ANWWreckOfTheSiltBride"


def test_landing_is_dry_in_own_cell_and_clear_of_refs(tmp_path):
    h = np.full((3 * 32 + 1, 3 * 32 + 1), -200.0)  # 3 x 3 cells of water
    h[40:60, 40:60] = 12.0  # an island in the middle cell, barely above the water as Helstrom's marsh is
    centre_x, centre_y = -3 * 4096 + 50 * 128, -149 * 4096 - 50 * 128
    p, g = world(tmp_path, h, refs=[(centre_x, centre_y)])  # a tree on the island's centre
    refs = tp.refs_by_cell(p, None)
    own = (int(centre_x // 4096), int(centre_y // 4096))
    lnd = tp.landing(g, h, refs, centre_x, centre_y, own)
    assert lnd["own_cell"] and lnd["cell"] == list(own)
    r, c = lnd["sample"]
    assert h[r - 1:r + 2, c - 1:c + 2].min() >= tp.LAND_MIN  # land above the water, all round
    assert np.hypot(lnd["x"] - centre_x, lnd["y"] - centre_y) >= tp.CLEAR  # not inside the tree
    assert lnd["z"] > h[r, c]


def test_landing_falls_back_to_a_neighbour_cell(tmp_path):
    h = np.full((3 * 32 + 1, 3 * 32 + 1), -200.0)
    h[5:20, 5:20] = 40.0  # dry land only in the north-west cell
    p, g = world(tmp_path, h)
    lnd = tp.landing(g, h, {}, -2 * 4096 + 2048.0, -150 * 4096 - 2048.0, (-2, -151))  # the middle cell, all water
    assert not lnd["own_cell"] and lnd["cell"] == [-3, -150]


def test_check_flags_a_landing_in_water(tmp_path):
    h = np.full((32 + 1, 32 + 1), 50.0)
    h[10:20, 10:20] = -100.0
    p, g = world(tmp_path, h, cx0=-8, cy_top=-148)
    (p / "map").mkdir()
    x, y = -8 * 4096 + 15 * 128, -147 * 4096 - 15 * 128  # in the pond
    doc = {"build_id": "t", "cells": [{"coc": "ANWHelstrom", "cell": [-8, -148]}],
           "teleports": [{"kind": "place", "id": "helstrom", "coc": "ANWHelstrom", "cell": [-8, -148], "place_cell": [-8, -148],
                          "x": x, "y": y, "z": 0.0, "own_cell": True}]}
    (p / "map" / "teleports.json").write_text(json.dumps(doc))
    bad = tp.check(p, None)
    assert any("not above the water" in b for b in bad)


def test_a_built_place_keeps_landings_out_of_its_buildings_and_on_its_patched_ground(tmp_path):
    h = np.full((32 + 1, 32 + 1), 40.0)
    p, g = world(tmp_path, h, cx0=-8, cy_top=-148)
    built = tmp_path / "places"
    (built / "helstrom" / "spaces" / "exterior").mkdir(parents=True)
    (built / "helstrom" / "place.json").write_text("{}")
    (built / "helstrom@other" / "spaces" / "exterior").mkdir(parents=True)   # a variant draft: never built, never read
    (built / "helstrom@other" / "place.json").write_text("{}")
    (built / "helstrom@other" / "land.jsonl").write_text(json.dumps({"cell": [-8, -148], "verts": [[16, 16, 900.0]]}) + "\n")
    cx, cy = -8 * 4096 + 16 * 128, -148 * 4096 + 16 * 128  # the cell's middle
    house = {"pos": [cx, cy, 40.0], "scale": 1.0, "seat": {"foot": [-600, -200, -380, 200]}}
    (built / "helstrom" / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(house) + "\n")
    # the place's land patch sinks a strip east of the house under the water
    verts = [[r, c, -100.0] for r in range(33) for c in range(20, 33)]
    (built / "helstrom" / "land.jsonl").write_text(json.dumps({"cell": [-8, -148], "verts": verts}) + "\n")
    hh = tp.ground(p, g, built)
    refs = tp.refs_by_cell(p, built)
    lnd = tp.landing(g, hh, refs, cx, cy, (-8, -148))
    assert np.hypot(lnd["x"] - cx, lnd["y"] - cy) >= 600  # outside the house's footprint
    assert lnd["x"] < -8 * 4096 + 20 * 128  # not on the patched-down strip
    # a landing by the house (the world's ground and refs alone allowed it) is a fault
    (p / "map").mkdir()
    doc = {"build_id": "t", "cells": [{"coc": "ANWHelstrom", "cell": [-8, -148]}],
           "teleports": [{"kind": "place", "id": "helstrom", "coc": "ANWHelstrom", "cell": [-8, -148], "place_cell": [-8, -148],
                          "x": cx + 200, "y": cy, "z": 100.0, "own_cell": True}]}
    (p / "map" / "teleports.json").write_text(json.dumps(doc))
    got = [b for b in tp.check(p, built) if "keep-out" in b]
    assert got and "helstrom's None" not in got[0] and "newworld/places/helstrom/spaces/exterior/refs.jsonl" in got[0] \
        and "units off, keep-out" in got[0] and "lands at (" in got[0]            # what stands there, told in full
    assert not any("keep-out" in b for b in tp.check(p, None))
    # a critter spawner (an activator with no body) beside the landing is no keep-out (2026-12-10: bees by the arrival)
    bees = {"kind": "activator", "pos": [cx + 230, cy, 40.0], "seat": {"mode": "above", "dz": 60.0}}
    (built / "helstrom" / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(bees) + "\n")
    assert not any("keep-out" in b for b in tp.check(p, built))


def test_a_places_own_arrival_point_is_its_landing(tmp_path, monkeypatch):
    h = np.full((32 + 1, 32 + 1), 50.0)
    p, g = world(tmp_path, h, cx0=-3, cy_top=-149)
    cx, cy = -3 * 4096 + 2048.0, -149 * 4096 + 2048.0
    built = tmp_path / "places"
    (built / "pg").mkdir(parents=True)
    db = tmp_path / "db"
    db.mkdir()
    (db / "place.jsonl").write_text(json.dumps({"id": "pg", "name": "Proving Ground", "world_x": cx, "world_y": cy}) + "\n")
    monkeypatch.setattr(tp, "DB", db)
    monkeypatch.setattr(tp, "WALK", [])
    monkeypatch.setattr(tp, "START_PLACE", "pg")
    assert tp.arrival(built, "pg") is None
    (built / "pg" / "arrival.json").write_text(json.dumps({"x": cx - 1600, "y": cy, "face": [cx, cy], "why": "post 1"}))
    lnd = tp.build(p, built, write=False)["teleports"][0]
    assert abs(lnd["x"] - (cx - 1600)) <= 128 and abs(lnd["y"] - cy) <= 128     # at post 1, not the middle
    assert abs(lnd["rot_z"] - np.pi / 2) < 0.2                                    # facing east along the path


def test_the_ground_is_in_game_units_from_the_limited_steps(tmp_path):
    h = np.full((33, 33), 160.0)  # Helstrom's marsh: 20 VHGT steps
    p, g = world(tmp_path, h, cx0=-8, cy_top=-148)
    assert np.load(p / "land" / "limited.npy").max() == 20
    assert float(tp.ground(p, g, None).max()) == 160.0
    lnd = tp.landing(g, tp.ground(p, g, None), {}, -8 * 4096 + 2048.0, -148 * 4096 + 2048.0, (-8, -148))
    assert lnd["z"] == 160.0 + 32.0  # above the ground, not 108 units under it


def test_landings_prove_every_teleport_before_the_plants_are_placed(tmp_path, monkeypatch, capsys):
    h = np.full((32 + 1, 32 + 1), 50.0)
    cx = -3 * 4096 + 16 * 128
    cy = -149 * 4096 - 16 * 128
    p, g = world(tmp_path, h, refs=[(cx, cy)])   # a plant of the build before, on the place's centre
    db = tmp_path / "db"
    db.mkdir()
    (db / "place.jsonl").write_text(json.dumps({"id": "no-such-place", "name": "Helstrom", "world_x": cx, "world_y": cy}) + "\n")
    monkeypatch.setattr(tp, "DB", db)
    monkeypatch.setattr(tp, "WALK", [])
    monkeypatch.setattr(tp, "START_PLACE", "no-such-place")
    assert tp.main(["landings", "--plugin", str(p)]) == 0
    assert "1 found" in capsys.readouterr().out and not (p / "map").exists()     # nothing written
    early = tp.build(p, None, write=False, world_refs=False)["teleports"][0]
    assert (early["x"], early["y"]) == (cx, cy)                                  # the old plant keeps nothing clear
    late = tp.build(p, None, write=False)["teleports"][0]
    assert np.hypot(late["x"] - cx, late["y"] - cy) >= tp.CLEAR
    # a walk check whose kind of water is nowhere near its anchor is named, and the proof is red
    monkeypatch.setattr(tp, "WALK", [{"name": "ANWWalkPond", "check": "G", "what": "a pond", "water": "pond", "near": [-3, -150]}])
    assert tp.main(["landings", "--plugin", str(p)]) == 1
    assert "ANWWalkPond: no bank of pond" in capsys.readouterr().out


def test_a_built_place_lands_at_its_way_in_not_its_map_point(tmp_path):
    """Travel lands at a built place's landing or its way in from the road, facing its middle; a place with only
    paths falls back to the path point nearest its middle and says so (the map point put the owner at Helstrom's edge)."""
    b = tmp_path / "places"
    ext = b / "town" / "spaces" / "exterior"
    ext.mkdir(parents=True)
    (ext / "refs.jsonl").write_text("".join(json.dumps({"pos": [x, 0.0, 0.0]}) + "\n" for x in (0.0, 1000.0, 2000.0)))
    path = lambda pts, **k: json.dumps({"kind": "path", "points": pts, **k}) + "\n"
    (b / "town" / "paths.jsonl").write_text(path([[5000.0, 0, 0], [3000.0, 0, 0]]) + path([[900.0, 50, 0], [1500.0, 0, 0]], to="The Hist Road"))
    a = tp.arrival(b, "town")
    assert (a["x"], a["y"]) == (1500.0, 0.0) and a["face"] == [1000.0, 0.0] and not a.get("fallback")
    (b / "town" / "walk.jsonl").write_text(json.dumps({"id": "town.walk.jetty", "kind": "walk", "outline": [[0, 0, 0], [200, 0, 0], [200, 200, 0], [0, 200, 0]]}) + "\n")
    assert tp.arrival(b, "town")["by"].startswith("landing")
    (b / "town" / "walk.jsonl").unlink()
    (b / "town" / "paths.jsonl").write_text(path([[5000.0, 0, 0], [2100.0, 0, 0]]))
    a = tp.arrival(b, "town")
    assert a["fallback"] and (a["x"], a["y"]) == (2100.0, 0.0)
    assert tp.arrival(b, "nowhere") is None


def test_a_new_game_starts_at_ashgate_landings_landing(tmp_path, monkeypatch):
    """The start is Ashgate Landing's own landing, in the cell coc ArgoniaNWStart names (owner, #118)."""
    rows = [json.loads(x) for x in (tp.DB / "place.jsonl").read_text().splitlines() if x.strip()]
    import re
    src = lambda m: re.search(r"^START_PLACE = \"([^\"]+)\"", (tp.REPO / m).read_text(), re.M).group(1)
    assert src("tools/newworld/teleports.py") == src("tools/newworld/world/mapdata.py") == "outpost-m13-m65"
    assert next(p["name"] for p in rows if p["id"] == "outpost-m13-m65") == "Ashgate Landing"
    monkeypatch.setattr(tp, "START_PLACE", "outpost-m13-m65")
    h = np.full((32 + 1, 32 + 1), 50.0)
    p, g = world(tmp_path, h, cx0=-3, cy_top=-149)
    cx, cy = -3 * 4096 + 2048.0, -149 * 4096 + 2048.0
    db = tmp_path / "db"
    db.mkdir()
    (db / "place.jsonl").write_text(json.dumps({"id": tp.START_PLACE, "name": "Ashgate Landing", "world_x": cx, "world_y": cy}) + "\n")
    monkeypatch.setattr(tp, "DB", db)
    monkeypatch.setattr(tp, "WALK", [])
    doc = tp.build(p, None, write=False)
    own = doc["teleports"][0]
    assert doc["start"]["place"] == tp.START_PLACE and own["coc"] == tp.START_CELL
    assert (doc["start"]["x"], doc["start"]["y"]) == (own["x"], own["y"]) and tp.start_faults(doc) == []
    doc["start"]["place"] = "stormhold"
    assert tp.start_faults(doc)
