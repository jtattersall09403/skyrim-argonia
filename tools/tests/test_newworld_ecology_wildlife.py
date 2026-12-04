"""The ecology stage's benign wildlife round built places: what a held cell takes and what the check demands."""
from collections import Counter

import numpy as np

from tools.newworld.ecology import place as P

HELD = {(0, 0), (1, 0)}
CARRIED = {(1, 0)}
CLEAR = {(0, 0): [(1000.0, 1000.0)]}


def ref(x, y, cell=(0, 0), hostile=False):
    return {"id": "r", "cell": list(cell), "x": x, "y": y, "hostile": hostile}


def test_benign_clear_of_built_things_passes_in_a_held_cell():
    assert P.clear_faults(ref(1000 + 30 * 70, 1000), HELD, CARRIED, CLEAR) == []


def test_hostile_in_a_held_cell_fails():
    assert "hostile" in P.clear_faults(ref(3000, 3000, hostile=True), HELD, CARRIED, CLEAR)[0]


def test_too_near_a_built_thing_fails():
    assert "under" in P.clear_faults(ref(1000 + 5 * 70, 1000), HELD, CARRIED, CLEAR)[0]


def test_on_carried_ground_fails():
    assert "carried" in P.clear_faults(ref(5000, 100, cell=(1, 0)), HELD, CARRIED, CLEAR)[0]


def test_outside_held_cells_is_not_judged():
    assert P.clear_faults(ref(1000, 1000, cell=(5, 5), hostile=True), HELD, CARRIED, CLEAR) == []


def _cells():
    return {(0, 0): {"region_id": "marsh", "danger_band_id": "D1"}, (3, 3): {"region_id": "coast", "danger_band_id": "D2"}}


def test_a_place_with_no_wildlife_round_it_fails():
    faults = []
    by_place = {"camp": {(x, 0) for x in range(40)}}
    res = {"place_benign_expected": {"camp": 12.0}}
    P.check_wildlife(res, _cells(), by_place, set(), Counter(), Counter({"marsh": 3, "coast": 2}), faults)
    assert any("camp: 0 benign" in f for f in faults)


def test_a_region_with_no_benign_wildlife_fails():
    faults = []
    P.check_wildlife({"place_benign_expected": {}}, _cells(), {}, set(), Counter(), Counter({"marsh": 3}), faults)
    assert faults == ["coast: no benign wildlife placed"]


def test_only_the_builds_cells_are_judged():
    """The small world's block judges only the regions it holds; the province's other regions are not its faults."""
    g = {"cx0": 0, "cells_x": 2, "cy_bottom": 0, "cy_top": 1}
    faults = []
    P.check_wildlife({}, P.in_grid(_cells(), g), {}, set(), Counter(), Counter({"marsh": 1}), faults)
    assert faults == []


def test_an_older_build_without_the_expectation_fails():
    faults = []
    P.check_wildlife({}, _cells(), {"camp": {(0, 0)}}, set(), Counter(), Counter({"marsh": 1, "coast": 1}), faults)
    assert any("older ecology build" in f for f in faults)


def test_a_place_at_skyrims_rate_passes():
    faults = []
    by_place = {"camp": {(x, 0) for x in range(40)}}
    got = Counter({(x, 0): 1 for x in range(11)})
    P.check_wildlife({"place_benign_expected": {"camp": 12.0}}, _cells(), by_place, set(), got,
                     Counter({"marsh": 11, "coast": 1}), faults)
    assert faults == []


def test_keep_clear_takes_samples_out_of_every_mask():
    class CV(P.Cellview):
        def __init__(self):
            self.h = np.zeros((33, 33))
            self.ox, self.oy, self.i, self.north = 0.0, 4096.0, 0, 0
            self.masks = {"any": np.ones((33, 33), bool)}
            self.surface = {"water-fresh": np.ones((33, 33), bool)}
    cv = CV()
    cv.keep_clear([(2048.0, 2048.0)], P.CLEAR_M)
    assert not cv.masks["any"][16, 16] and cv.masks["any"][0, 0]
    assert not cv.surface["water-fresh"][16, 16]


def test_a_country_is_filled_to_its_owed_count_and_an_empty_cell_hands_its_share_on():
    from collections import Counter
    from tools.newworld.ecology.place import country_target
    owed, given = Counter(), Counter()
    got = []
    for rate, can in [(0.4, True), (0.4, False), (0.4, True), (0.4, True), (0.4, True)]:   # the second: open water
        t = country_target(owed, given, "m13", rate)
        given["m13"] += t if can else 0
        got.append(t)
    assert sum(given.values()) == round(0.4 * 5) and got[1] == 1 and got[2] == 1   # the water cell's one placed next


def test_prey_beside_a_predator_over_skyrims_share_fails():
    prey = [(0, 0, 100.0, 100.0), (0, 0, 3000.0, 3000.0)]
    assert P.prey_faults(prey, [(0, 0, 100.0, 1000.0)])          # one of two within 30 m: 50% > 8.7%
    assert not P.prey_faults(prey, [(0, 0, 100.0, 100.0 + P.PREY_GAP_M * 70.0 + 1)])
    assert P.prey_faults(prey, [(1, 0, 100.0, 1000.0)])          # a neighbour cell's hostile counts


def test_the_hostile_pass_keeps_its_gap_from_the_cells_benign_animals():
    import inspect
    src = inspect.getsource(P.build)
    assert "for q in placed + near if q[\"hostile\"] != hostile], PREY_GAP_M)" in src and "cv.masks, cv.surface = kept" in src


def test_a_cell_mostly_of_marsh_ground_is_classed_shore():
    class CV(P.Cellview):
        def __init__(self, hab):
            self.water = np.zeros((33, 33), bool)
            self.hab = np.full((33, 33), hab, dtype=object)
            self.canopy = np.zeros((33, 33))
    assert CV("reed_marsh").cls() == "shore"
    assert CV("coastal_grassland").cls() == "open"


def test_the_walked_country_is_round_a_built_place_and_denser_by_skyrims_measure():
    assert P.walked_factor() > 1.5          # Skyrim's road cells against its open country
    assert P.walked_cells({"no-such-place": {(0, 0)}}) == set()     # an unbuilt place has no walked country
