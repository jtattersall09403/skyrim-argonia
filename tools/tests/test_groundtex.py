"""The grass rule on roads and the ground's normal maps (tools/newworld/world/groundtex.py)."""
import json

import numpy as np

from tools.newworld.world import groundtex as g

GRASSY, ROAD = {"meadow", "moss"}, {"gravel", "verge"}


def test_a_road_quadrant_on_a_grassy_base_takes_the_heaviest_grassless_road_texture_as_base():
    keys = ["meadow", "gravel", "verge", "rock"]
    w = np.zeros((289, 4))
    w[:, 0], w[:, 1], w[:, 2], w[:, 3] = 0.5, 0.3, 0.1, 0.1
    w[0, 1] = 0.9
    assert g.choose_base([0, 1, 2, 3], keys, w, GRASSY, ROAD) == [1, 0, 2, 3]


def test_a_quadrant_no_road_reaches_keeps_its_order():
    keys = ["meadow", "gravel"]
    w = np.full((289, 2), 0.2)
    assert g.choose_base([0, 1], keys, w, GRASSY, ROAD) == [0, 1]


def test_the_check_fails_a_grassy_base_and_grass_on_the_road_line():
    lay = [("gravel", {i: 0.95 for i in range(289)}), ("rock", {i: 0.05 for i in range(289)})]
    assert g.quadrant_faults("meadow", lay, GRASSY, ROAD) == ["a road quadrant on a grassy base"]
    assert g.quadrant_faults("rock", lay, GRASSY, ROAD) == []
    # any grassy weight on a road vertex grows its grass at full density: 0.004 (one byte) is a fault
    lay = [("gravel", {0: 0.996}), ("moss", {0: 0.004})]
    assert g.quadrant_faults("rock", lay, GRASSY, ROAD) == ["1 road vertices under grassy weight over 0"]
    lay = [("gravel", {0: 0.9}), ("moss", {0: 0.3})]
    assert g.quadrant_faults("rock", lay, GRASSY, ROAD) == [f"1 road vertices under grassy weight over {g.rule()['grass_on_road_max']}"]


def test_every_normal_the_sources_give_is_a_normal_map():
    for mid, n in json.loads(g.SOURCES.read_text())["normals"].items():
        assert n["normal"].lower().endswith("_n.dds"), mid


def test_the_check_fails_an_alpha_layer_with_no_opacity_the_far_terrain_bakes_as_a_square():
    lay = [("moss", {0: 0.5}), ("rock", {})]
    assert g.quadrant_faults("meadow", lay, GRASSY, ROAD) == ["an alpha layer rock with no opacity (a hard square in the far terrain)"]
    assert g.quadrant_faults("meadow", lay[:1], GRASSY, ROAD) == []


def test_empty_layers_names_a_plugins_quadrant_with_an_alpha_layer_of_no_opacity(monkeypatch, tmp_path):
    def fake_scan(path, on_land=None):
        on_land(0x10, {0: {"base": "b", "layers": [["moss", {1: 0.4}], ["rock", {}]]}, 1: {"base": "b", "layers": [["moss", {2: 0.1}]]}}, {})
        return {}, {}
    monkeypatch.setattr(g, "scan", fake_scan)
    assert g.empty_layers(tmp_path / "x.esp") == ["land 00000010 quadrant 0: alpha layer rock has no opacity"]
