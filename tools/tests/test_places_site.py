"""A place's site judged before anything is laid (tools/places/site.py)."""
from tools.places import site


def judge(**kw):
    me = {"id": "pg", "footprint_radius_m": 40}
    args = dict(table={(0, 0): {"margin": 0}, (0, -1): {"margin": 0}, (-1, 0): {"margin": 0}, (-1, -1): {"margin": 0}},
                navm=None, places=[me], roads=[], height=lambda x, y: 100.0, sea=0.0, water_cells={}, flora=[], eco=[])
    args.update(kw)
    return site.judge(me, 2048.0, 2048.0, 1000.0, **args)


def test_a_clean_site_passes_and_says_what_is_near():
    faults, notes = judge(roads=[[(0.0, 9000.0, False), (9000.0, 9000.0, False)]])
    assert faults == []
    assert any(n.startswith("road: the nearest 6,952 units (99.3 m)") for n in notes)


def test_the_margin_band_and_a_cell_without_world_navmesh_are_faults():
    faults, _ = judge(table={(0, 0): {"margin": 1}})
    assert any(f.startswith("margin: cell 0,0") for f in faults)
    faults, _ = judge(navm=set())
    assert any(f.startswith("navmesh: dry cell 0,0") for f in faults)


def test_a_place_too_near_steep_ground_and_sea_are_faults():
    near = {"id": "farm", "world_x": 4000.0, "world_y": 2048.0, "footprint_radius_m": 40}
    faults, _ = judge(places=[{"id": "pg"}, near])
    assert any(f.startswith("places: farm is 1,952 units (27.9 m)") for f in faults)
    faults, _ = judge(height=lambda x, y: x * 2.0)          # 63 degrees everywhere
    assert any(f.startswith("slope:") for f in faults)
    faults, _ = judge(height=lambda x, y: -10.0)
    assert any(f.startswith("water:") for f in faults)


def test_a_hostile_in_the_place_is_a_fault_unless_cleared_and_the_wild_round_it_is_said():
    inside = {"x": 2300.0, "y": 2048.0, "hostile": True, "kind": "bandit"}
    wild = {"x": 9000.0, "y": 2048.0, "hostile": True, "kind": "hackwing"}
    calm = {"x": 2100.0, "y": 2048.0, "hostile": False, "kind": "pigeon"}
    faults, notes = judge(eco=[inside, wild, calm])
    assert [f for f in faults if f.startswith("creatures")] == [
        "creatures: hostile bandit 252 units (3.6 m) from the centre at 2300,2048, in the place "
        "(clear it in clear.jsonl, or site the place away)"]
    assert any("hackwing" in n for n in notes) and not any("pigeon" in n for n in notes + faults)
    faults, _ = judge(eco=[inside], cleared=[(2300.0, 2048.0)])
    assert faults == []


def test_plants_on_the_footprint_are_counted_by_class():
    _, notes = judge(flora=[{"x": 2048.0, "y": 2048.0, "cls": "boulder"}, {"x": 9000.0, "y": 0.0, "cls": "tree"}])
    assert "plants: on the footprint 1 boulder" in notes
