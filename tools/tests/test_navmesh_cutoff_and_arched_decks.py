"""A road or place in a cut-off piece fails the navmesh stage unless the accepted list holds it; an arched deck's
low ends are walked on (route 331's Dunmer bridge, #131 items 37-39)."""
import json

import numpy as np

from tools.navmesh import floors
from tools.navmesh.__main__ import cut_off_faults


def test_cut_off_road_and_place_fail_unless_accepted(tmp_path):
    acc = tmp_path / "a.json"
    acc.write_text(json.dumps({"places": {"wreck": "islet"}, "road": {"10,20": "shelf"}}))
    shut = {"places": [{"id": "wreck"}, {"id": "town"}], "road": [[10.2, 19.8, 5.0], [-152042, 128690, 40.0]]}
    assert cut_off_faults(shut, acc) == ["town", [-152042, 128690]]


def _quad(x0, x1, z0, z1):
    a, b, c, d = [x0, 0, z0], [x1, 0, z1], [x1, 50, z1], [x0, 50, z0]
    return [[a, b, c], [a, c, d]]


def test_an_arched_decks_low_ends_are_kept_and_a_foot_under_it_left_out():
    t = np.array(_quad(0, 60, 0, 10) + _quad(500, 560, 290, 293) + _quad(500, 560, -300, -300), float)
    up = np.ones(len(t), bool)
    keep = floors._top_band(t, up)
    assert keep[:2].all() and keep[2:4].all() and not keep[4:].any()
