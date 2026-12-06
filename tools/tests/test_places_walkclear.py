"""A walk's corridor read on the land the place build writes (tools/places/draft/walkclear.py)."""
import json

import numpy as np

from tools.places.draft import walkclear as wc


def test_corridor_is_every_land_vertex_within_half_plus_reach():
    V = wc.corridor([[0.0, 0.0], [1280.0, 0.0]], 64.0, reach=74.0)
    assert len(V) and (np.abs(V[:, 1]) <= 138).all() and (V % 128 == 0).all()
    assert {round(y) for y in V[:, 1]} == {-128, 0, 128}


def _plan(tmp_path, grassy_on_line: float):
    out = tmp_path / "out"
    shard = out / "shards" / "p"
    shard.mkdir(parents=True)
    # cell (0, 0) quadrant 0: a grassless base, a grassy layer of the given weight on the walk's row (y = 0)
    alpha = [[i, grassy_on_line] for i in range(17)]
    land = [{"x": 0, "y": 0, "quads": [{"quadrant": 0, "base": "W:1", "layers": [{"texture": "W:2", "alpha": alpha}]}]}]
    (shard / "plan.json").write_text(json.dumps({"land": land}))
    t = out / "bundles" / "ground.p" / "spaces" / "exterior"
    t.mkdir(parents=True)
    (t / "terrain.json").write_text(json.dumps({"ltex": {"W:1": {"edid": "ANW_Ground_verge", "grasses": []},
                                                         "W:2": {"edid": "ANW_Ground_moss", "grasses": [{"key": "g"}]}}}))
    plug = tmp_path / "plugin"
    (plug / "tex").mkdir(parents=True)
    (plug / "land").mkdir()
    (plug / "tex/manifest.json").write_text(json.dumps({"max_layers": 6, "quad_bytes": 1 + 6 + 5 * 289, "key": "k"}))
    (plug / "land/manifest.json").write_text(json.dumps({"grid": {"cx0": 0, "cells_x": 1}}))
    (plug / "tex/materials.json").write_text(json.dumps([{"id": "verge", "grass": []}]))
    return out, plug


def test_a_grassy_layer_on_a_walk_is_a_fault_and_a_bare_one_is_not(tmp_path):
    out, plug = _plan(tmp_path, 0.4)
    g = wc.Ground("p", out, plug)
    G, why = g.at(np.array([[256.0, 0.0], [256.0, 512.0]]))
    assert abs(G[0] - 0.4) < 1e-6 and G[1] == 0 and why[0] == "ANW_Ground_moss"
    out2, plug2 = _plan(tmp_path / "b", 0.0)
    assert wc.Ground("p", out2, plug2).at(np.array([[256.0, 0.0]]))[0][0] == 0
