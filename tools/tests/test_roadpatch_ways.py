"""The road paint's reading of where the road stages laid their pieces (roadpatch.Ways)."""
import json

import numpy as np

from tools.newworld.world import roadpatch as R


def test_ways_kit_and_mud(tmp_path):
    (tmp_path / "refs/roadkit").mkdir(parents=True)
    (tmp_path / "refs/roads").mkdir(parents=True)
    # a kit spine along x at y=0 (game units), a chunk at (7000, 7000)
    (tmp_path / "refs/roadkit/paint.json").write_text(json.dumps({"points": [[x, 0] for x in range(0, 7001, 70)]}))
    (tmp_path / "refs/roads/cy+000.jsonl").write_text(json.dumps({"x": 7000, "y": 7000, "cls": "road_chunk"}) + "\n")
    w = R.Ways(tmp_path)
    xm = np.array([50.0, 50.0, 50.0, 100.0])
    ym = np.array([1.0, 5.0, 20.0, 101.0])
    rd = np.array([1.0, 5.0, 20.0, 3.0])        # each vertex's distance to its own nearest road
    kit, mud = w.at(xm, ym, rd)
    assert kit.tolist() == [True, True, False, False]   # 20 m off is past KIT_NEAR_M; the last is nearer its own road
    assert mud.tolist() == [False, False, False, True]  # within MUD_R_M of the chunk


def test_ways_absent(tmp_path):
    w = R.Ways(tmp_path)
    kit, mud = w.at(np.zeros(3), np.zeros(3), np.zeros(3))
    assert not kit.any() and not mud.any()


def test_a_rows_ways_are_those_within_reach_of_it(tmp_path):
    # the road paint's per-row key reads the laid ways near its row of cells, never the province's
    (tmp_path / "refs/roadkit").mkdir(parents=True)
    (tmp_path / "refs/roadkit/paint.json").write_text(json.dumps({"points": [[0, 0], [0, 70 * 500]]}))
    w = R.Ways(tmp_path)
    near = w.near_row(-10.0, 10.0)
    assert near == R.Ways(tmp_path).near_row(-10.0, 10.0)
    (tmp_path / "refs/roadkit/paint.json").write_text(json.dumps({"points": [[0, 0], [0, 70 * 600]]}))  # a far point moved
    assert R.Ways(tmp_path).near_row(-10.0, 10.0) == near
    (tmp_path / "refs/roadkit/paint.json").write_text(json.dumps({"points": [[70, 0], [0, 70 * 600]]}))  # a near one
    assert R.Ways(tmp_path).near_row(-10.0, 10.0) != near
