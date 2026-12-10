"""The approach rule: calm life round a built place's ways in, at Skyrim's numbers round its villages."""
import json

import numpy as np

from tools.newworld.ecology import approach as A, country as C, place as P


def _villages(tmp_path):
    f = tmp_path / "v.json"
    stat = lambda m: {"median": m, "min": 0, "max": m * 2}
    f.write_text(json.dumps({"wild_calm": {"100": stat(3.5), "200": stat(12.5)}, "critters": {"100": stat(6.5), "200": stat(26.5)},
                             "nearest_calm_m": stat(78.0), "nearest_hostile_m": stat(69.0), "road_calm_a_cell": stat(0.265),
                             "road_critters_a_cell": stat(0.3), "road_reach_m": 600.0, "critter_bases": ["Skyrim.esm:0C9AF7"],
                             "ratio_calm": {"100": stat(1.03), "200": stat(1.29)}, "ratio_critters": {"100": stat(1.13), "200": stat(1.54)},
                             "road_ratio_calm": 1.34, "road_ratio_critters": 0.84}))
    return f


def _place(tmp_path, refs=()):
    places, shards = tmp_path / "places", tmp_path / "shards"
    d = places / "camp"
    (d / "spaces/exterior").mkdir(parents=True)
    (d / "place.json").write_text("{}")
    (d / "arrival.json").write_text(json.dumps({"x": 1000.0, "y": 1000.0}))
    (d / "approaches.json").write_text(json.dumps({"ways": [{"id": "road", "threshold": [1500, 1000],
                                                              "route": [[9000, 1000], [3000, 1000]]}]}))
    (d / "paths.jsonl").write_text(json.dumps({"points": [[0, 0], [0, 1000, 5]]}) + "\n")
    (d / "spaces/exterior/refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    (shards / "camp").mkdir(parents=True)
    (shards / "camp/plan.json").write_text("{}")
    (places / "camp@variant").mkdir()
    (places / "camp@variant/place.json").write_text("{}")
    return places, shards


def test_measures_round_up_skyrims_medians(tmp_path):
    m = A.measures(_villages(tmp_path))
    assert m["rings"] == {100.0: (4, 7), 200.0: (13, 27)}
    assert m["nearest_calm_m"] == 78.0 and m["nearest_hostile_m"] == 69.0
    assert m["ratio"] == {100.0: (1.03, 1.13), 200.0: (1.29, 1.54)} and m["road_ratio"] == (1.34, 0.84)


def test_ways_in_are_the_arrival_then_each_threshold(tmp_path):
    places, shards = _place(tmp_path)
    assert A.built(places, shards) == ["camp"]                        # never a variant
    pts, routes = A.ways("camp", places)
    assert pts == [(1000.0, 1000.0), (1500.0, 1000.0)]
    assert routes == [[(9000.0, 1000.0), (3000.0, 1000.0), (1500.0, 1000.0)]]   # the route ends at its threshold
    walk = A.walk_points("camp", places)
    assert tuple(walk[0]) == (0, 0) and tuple(walk[-1]) == (0, 1000) and len(walk) > 3


def test_a_places_own_critters_count(tmp_path, monkeypatch):
    places, shards = _place(tmp_path, [{"base": "Skyrim.esm:0C9AF7", "pos": [10, 20, 30]},
                                       {"base": "Skyrim.esm:000001", "pos": [5, 5, 5]}])
    monkeypatch.setattr(P, "SHARDS", shards)
    assert A.own_critters(places, A.critter_bases(_villages(tmp_path))) == [(10.0, 20.0)]


def _plugin(tmp_path, rows):
    pl = tmp_path / "plugin"
    (pl / "ecology").mkdir(parents=True, exist_ok=True)
    (pl / "land").mkdir(exist_ok=True)
    (pl / "land/manifest.json").write_text(json.dumps({"grid": {"cx0": -5, "cells_x": 10, "cy_bottom": -5, "cy_top": 5}}))
    (pl / "ecology/actors.json").write_text(json.dumps({"actors": [{"name": "calm", "hostile": False},
                                                                   {"name": "foe", "hostile": True}]}))
    (pl / "ecology/cy+000.jsonl").write_text("".join(json.dumps(dict({"sight_m": 78.0}, **r, id="approach/camp/0,0/x/0")) + "\n" for r in rows))
    return pl


def test_faults_a_place_with_no_calm_animal_near_its_arrival(tmp_path, monkeypatch):
    places, shards = _place(tmp_path)
    monkeypatch.setattr(P, "SHARDS", shards)
    v = _villages(tmp_path)
    near = {"actor": "calm", "x": 1000 + 50 * 70, "y": 1000}
    assert A.faults(_plugin(tmp_path, [near]), places, v) == []
    far = dict(near, x=1000 + 120 * 70)
    got = A.faults(_plugin(tmp_path, [far]), places, v)
    assert len(got) == 1 and "camp: the nearest calm animal 120 m" in got[0]
    foe = {"actor": "foe", "x": 1000 + 30 * 70, "y": 1000}
    got = A.faults(_plugin(tmp_path, [near, foe]), places, v)
    assert len(got) == 1 and "a hostile 30 m from its arrival" in got[0]


def test_a_place_outside_the_build_is_not_judged(tmp_path, monkeypatch):
    places, shards = _place(tmp_path)
    monkeypatch.setattr(P, "SHARDS", shards)
    pl = _plugin(tmp_path, [])
    (pl / "land/manifest.json").write_text(json.dumps({"grid": {"cx0": 50, "cells_x": 2, "cy_bottom": 50, "cy_top": 51}}))
    assert A.faults(pl, places, _villages(tmp_path)) == []


def test_the_approach_rows_stand_on_carried_ground_and_off_the_pad_only():
    ref = {"id": "approach/camp/0,0/marsh-rat/0", "cell": [1, 0], "x": 5000 + 30 * 70, "y": 100, "hostile": False}
    assert P.clear_faults(ref, {(1, 0)}, {(1, 0)}, {(1, 0): [(5000.0, 100.0)]}) == []
    assert "under" in P.clear_faults(dict(ref, x=5000 + 5 * 70), {(1, 0)}, {(1, 0)}, {(1, 0): [(5000.0, 100.0)]})[0]
    assert "carried" in P.clear_faults(dict(ref, id="0,0/marsh-rat/0"), {(1, 0)}, {(1, 0)}, {})[0]
    assert P.pad_flags(ref) == 8 and P.pad_flags({"id": "0,0/x/0"}) == 10


def test_villages_measures_beyond_the_edge():
    """A village of four doors 10 m round its middle: a deer 50 m out, a chicken (the village's own) 20 m out, a wolf
    80 m out, a spawner 30 m out; the middle's road cell holds the deer."""
    U, M = 70.0, 2000.0
    doors = [(M + x * U, M + y * U, True) for x, y in ((10, 0), (-10, 0), (0, 10), (0, -10))]
    o = {"cells": {(0, 0): {"edid": "RiverwoodExterior01", "tex": {9}}, (1, 0): {"edid": "", "tex": {9}},
                   (5, 5): {"edid": "", "tex": set()}},
         "navm": {(0, 0), (1, 0), (5, 5)}, "ltex": {9: "LDirtPath01"},
         "race": {1: "DeerRace", 2: "ChickenRace", 3: "WolfRace"},
         "npc": {11: {"race": 1, "tplt": None, "aggr": 0, "conf": 0, "ring": 1},
                 12: {"race": 2, "tplt": None, "aggr": 0, "conf": 0, "ring": 0},
                 13: {"race": 3, "tplt": None, "aggr": 1, "conf": 2, "ring": 1}},
         "lvln": {}, "acti": {0x0C9AF7: ("critterSpawnInsects_Many", [])},
         "achr": [(11, M + 60 * U, M, False, None), (12, M, M + 30 * U, False, None), (13, M - 90 * U, M, False, None)],
         "refr": [(0x0C9AF7, M, M - 40 * U, False, None)] + [(99, x, y, d, None) for x, y, d in doors]}
    res = C.villages(o)
    v = res["villages"]["Riverwood"]
    assert v["edge_m"] == 10 and v["wild_calm"] == {"100": 1, "200": 1} and v["nearest_calm_m"] == 50
    assert v["nearest_critter_m"] == 30 and v["nearest_hostile_m"] == 80
    assert res["critter_bases"] == ["Skyrim.esm:0C9AF7"]
    assert np.isclose(res["nearest_calm_m"]["median"], 50)
    # the one country cell holds a deer: the village's 100 m ring (one deer over its area) against it
    s5 = (5 * 4096 + 100.0, 5 * 4096 + 100.0)
    o["achr"].append((11, *s5, False, None))
    res = C.villages(o)
    area = np.pi * (110 ** 2 - 10 ** 2) / 1e6
    assert np.isclose(res["ratio_calm"]["100"]["median"], (1 / area) / res["country_per_km2"]["calm"], rtol=0.01)


def test_way_faults_names_each_bare_way_in(tmp_path, monkeypatch):
    places, shards = _place(tmp_path)
    monkeypatch.setattr(P, "SHARDS", shards)
    v = _villages(tmp_path)
    pl = _plugin(tmp_path, [{"actor": "calm", "x": 1000 + 20 * 70, "y": 1000, "hostile": False}])
    assert A.way_faults("camp", places, pl, v) == []               # 20 m from the arrival, 13 m from the threshold
    pl = _plugin(tmp_path, [{"actor": "calm", "x": 1000 - 75 * 70, "y": 1000, "hostile": False}])
    got = A.way_faults("camp", places, pl, v)
    assert len(got) == 1 and "its way in at 1500,1000" in got[0]   # 75 m from the arrival, 82 m from the threshold


def test_a_world_file_before_the_rule_is_not_judged(tmp_path, monkeypatch):
    """A place the approach rule has not laid yet (the stage not run since it landed) waits, never fails."""
    places, shards = _place(tmp_path)
    pl = _plugin(tmp_path, [])
    (pl / "ecology/cy+000.jsonl").write_text(json.dumps({"actor": "calm", "x": 9e6, "y": 0, "id": "0,0/x/0"}) + "\n")
    assert not A.laid("camp", pl / "ecology")
    assert A.way_faults("camp", places, pl, _villages(tmp_path)) == []


def test_a_calm_animal_just_past_the_distance_in_its_sample_counts(tmp_path, monkeypatch):
    """The rule picks a 1.8 m sample within 78 m; the animal stands anywhere in it (Jal-Veesa's east way: 78.2 m)."""
    places, shards = _place(tmp_path)
    monkeypatch.setattr(P, "SHARDS", shards)
    v = _villages(tmp_path)
    pl = _plugin(tmp_path, [{"actor": "calm", "x": 1000 - 78.2 * 70, "y": 1000, "hostile": False},
                            {"actor": "calm", "x": 1500 + 78.2 * 70, "y": 1000, "hostile": False}])
    assert A.way_faults("camp", places, pl, v) == []


def test_every_walk_has_small_life_by_day_within_reach(tmp_path, monkeypatch):
    """A walled town's streets lie past the approach rule's reach: the check reads every walk, not only the ways in;
    a night-only critter counts for nothing by day, a spawner the place set itself counts."""
    places, shards = _place(tmp_path)
    monkeypatch.setattr(P, "SHARDS", shards)
    v = _villages(tmp_path)
    pl = _plugin(tmp_path, [{"actor": "calm", "x": 90000, "y": 0, "hostile": False}])
    (pl / "ecology/critters").mkdir()
    (pl / "ecology/critters/cy+000.jsonl").write_text(json.dumps({"x": 0, "y": 500, "time": "night"}) + "\n")
    assert "points of its walks have no calm animal" in A.walk_faults("camp", places, pl, v)[0]
    (pl / "ecology/critters/cy+000.jsonl").write_text(json.dumps({"x": 0, "y": 500, "time": "day"}) + "\n")
    assert A.walk_faults("camp", places, pl, v) == []
    (pl / "ecology/critters/cy+000.jsonl").write_text("")
    places, shards = _place(tmp_path / "own", [{"base": "Skyrim.esm:0C9AF7", "pos": [0, 500, 0]}])
    assert A.walk_faults("camp", places, pl, v) == []


def test_each_way_in_has_a_day_critter_within_skyrims_median(tmp_path, monkeypatch):
    """Skyrim's villages have a critter spawner within 20.5 m of their edge (median); a calm animal 70 m off passed the
    old rule with none. A night-only row counts for nothing; a row the place set counts; an owed way in waits."""
    places, shards = _place(tmp_path)
    monkeypatch.setattr(P, "SHARDS", shards)
    v = _villages(tmp_path)
    data = json.loads(v.read_text())
    data["nearest_critter_m"] = {"median": 20.5, "min": 5, "max": 53}
    v.write_text(json.dumps(data))
    pl = _plugin(tmp_path, [{"actor": "calm", "x": 1000 + 20 * 70, "y": 1000, "hostile": False}])
    (pl / "ecology/critters").mkdir()
    (pl / "ecology/critters/cy+000.jsonl").write_text(
        json.dumps({"x": 1000, "y": 1100, "time": "night", "base": "Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly"}) + "\n")
    assert A.way_faults("camp", places, pl, v) == []
    assert len(A.critter_way_faults("camp", places, pl, v)) == 2          # the arrival and the threshold
    (pl / "ecology/critters/cy+000.jsonl").write_text(
        json.dumps({"x": -200, "y": 1000, "time": "day", "base": "Skyrim.esm:critterSpawnInsects_Bees"}) + "\n")
    got = A.critter_way_faults("camp", places, pl, v)
    assert len(got) == 1 and "1500,1000" in got[0]
    (places / "camp" / A.CRITTERS_OWED).write_text(json.dumps({"key": "1500,1000", "why": "owed"}) + "\n")
    assert A.critter_way_faults("camp", places, pl, v) == []
    (pl / "ecology/critters/cy+000.jsonl").write_text(
        json.dumps({"x": 1500, "y": 1100, "time": "day", "base": "Skyrim.esm:critterSpawnInsects_Bees"}) + "\n"
        + json.dumps({"x": 1000, "y": 1100, "time": "day", "base": "Skyrim.esm:critterSpawnInsects_Bees"}) + "\n")
    assert "names no finding now" in A.critter_way_faults("camp", places, pl, v)[0]


def test_a_calm_animal_in_sight_of_each_way_in_is_the_nearer_quarter_of_skyrims_villages():
    """Each way in is given calm animals within the nearest calm animal of the nearer quarter of Skyrim's villages (their
    25th percentile, in sight of the arrival), not the median a village keeps one (78 m, out of sight)."""
    import json as _j
    from pathlib import Path as _P
    m = A.measures()
    v = _j.loads(_P(A.VILLAGES).read_text())
    a = np.array([x["nearest_calm_m"] for x in v["villages"].values()], dtype=float)
    assert m["sight_calm_m"] == np.percentile(a, 25) < m["nearest_calm_m"]
    assert abs(m["sight_calm_m"] - 24.75) < 0.01


def test_rows_laid_at_another_in_sight_distance_wait_for_the_stage(tmp_path):
    """A world file whose approach rows were laid at an older distance is not judged at the new one: the place's
    wildlife check waits for the ecology-patch stage to lay them again."""
    v = _villages(tmp_path)
    pl = _plugin(tmp_path, [{"actor": "calm", "x": 0, "y": 0, "sight_m": 40.0}])
    assert not A.laid("camp", pl / "ecology", v)
    pl = _plugin(tmp_path, [{"actor": "calm", "x": 0, "y": 0}])
    assert A.laid("camp", pl / "ecology", v)
