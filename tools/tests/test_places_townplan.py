"""The town plan check: no house on the world road's bed; in a city every road's way in met by a street and every
porch on a walk."""
import numpy as np

from tools.places import townplan

SQ = [[-100, -100], [100, -100], [100, 100], [-100, 100]]


def _map(kind="city", designed=True, house_at=(0.0, 0.0), porch_at=(0.0, -150.0)):
    return {"kind": kind, "models": {"m/house.nif": {"rings": [SQ]}}, "base_models": {"k:house": "m/house.nif"},
            "refs": [{"id": "p.house", "kind": "building", "base": "k:house", "pos": list(house_at), "rot": [0, 0, 0],
                      "scale": 1}],
            "ways_in": [{"id": "road:1:0", "kind": "road", "label": "the road from A", "at": [5000, 0],
                         "designed": designed}],
            "porches": [{"ref": "p.house", "at": list(porch_at), "dir": [0, -1], "door": None}],
            "roads": [{"id": "1", "pts": [[2000, -2000], [2000, 2000]]}],
            "paths": [{"id": "p.lane", "points": [[-500, -200], [500, -200]]}]}


def road_under(x0, x1):
    return lambda P: np.where((P[:, 0] >= x0) & (P[:, 0] <= x1), 1.0, 0.0)


def test_a_city_that_holds():
    assert townplan.faults("p", _map(), road_under(5000, 6000)) == []


def test_a_house_on_the_road_bed():
    got = townplan.faults("p", _map(), road_under(-100, 100))
    assert len(got) == 1 and "world road's painted bed" in got[0]


def test_an_unmet_way_in_and_a_porch_off_any_walk():
    got = townplan.faults("p", _map(designed=False, porch_at=(0, 800)), road_under(5000, 6000))
    assert any("no street of the place meets" in g for g in got)
    assert any("from any walk" in g for g in got)


def test_a_village_is_held_only_to_the_road_bed():
    got = townplan.faults("p", _map(kind="village", designed=False, porch_at=(0, 800)), road_under(5000, 6000))
    assert got == []


def test_a_gate_over_the_road_stands_on_its_legs():
    M = _map(porch_at=(0.0, -150.0))
    legs = [[[-400, -100], [-200, -100], [-200, 100], [-400, 100]], [[200, -100], [400, -100], [400, 100], [200, 100]]]
    M["models"]["m/house.nif"] = {"rings": [[[-400, -100], [400, -100], [400, 100], [-400, 100]]], "feet": legs}
    assert townplan.faults("p", M, road_under(-150, 150)) == []      # the road runs between the legs, under the span
    assert townplan.faults("p", M, road_under(-400, 150))            # a leg in the bed is still on the road


def test_a_models_feet_are_its_columns_that_start_on_the_ground():
    from tools.places.placemap import foot_columns
    C = np.array([[0, 0, 0.0, 400.0], [8, 0, 300.0, 400.0], [16, 0, 5.0, 380.0]])   # a leg, the span, a leg
    assert foot_columns(C).tolist() == [True, False, True]


def test_the_kits_own_road_is_the_road():
    """A kit's street or bridge wall on the world road's bed is that road coming in; the same piece added by hand is a fault."""
    import json
    import tempfile
    from pathlib import Path
    d = Path(tempfile.mkdtemp())
    (d / "spaces/exterior").mkdir(parents=True)
    (d / "spaces/exterior/refs.jsonl").write_text(json.dumps({"id": "a", "kit": "wall-1"}) + "\n" + json.dumps({"id": "b"}) + "\n")
    assert townplan.own_rows(d) == {"a"} and townplan.own_rows(d / "none") == set()
