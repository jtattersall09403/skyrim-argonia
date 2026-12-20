"""The kit roads' level lines and the bed layer (tools/newworld/roadkit.py, tools/newworld/world/patches.py)."""
import json

import numpy as np

from tools.newworld import roadkit as rk
from tools.newworld.world import patches


def test_level_spine_marks_spans_and_world_frame():
    L = {"origin": [1000.0, 2000.0], "water_units": 10.0,
         "stations": [[0, 0, 1.0], [10, 0, 1.0], [20, 0, 2.0]], "spans": [{"from": 12, "to": 18, "kind": "deck"}]}
    s, z, span = rk.level_spine(L, step=1.0)
    assert np.allclose(s[0], [1000, 2000]) and np.isclose(s[-1][0], 1000 + 20 * rk.UPM)
    assert np.isclose(z[0], 10 + rk.UPM) and np.isclose(z[-1], 10 + 2 * rk.UPM)
    assert span[15] and not span[5] and not span[19]


def test_line_key_moves_with_the_plan_line_only():
    a = rk.line_key([[0, 0], [5, 5]])
    assert a == rk.line_key([[0.001, 0], [5, 5, 3.0]])
    assert a != rk.line_key([[0, 0], [5, 6]])


def test_patch_rows_read_from_several_files(tmp_path):
    row = {"id": "x", "why": "w", "cell": [0, 0], "verts": [[0, 0, 5]]}
    f1, f2 = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    f1.write_text(json.dumps(row) + "\n")
    f2.write_text(json.dumps({**row, "id": "y"}) + "\n")
    assert [r["id"] for r in patches.read_rows([f1, f2, tmp_path / "missing.jsonl"])] == ["x", "y"]
