"""Neighbouring kit places share one walking mesh (tools/places/navgroup.py): which places are of one group."""
import json

from tools.places import kit_ground, navgroup


def _place(root, pid, kind, refs, land=()):
    d = root / pid
    (d / "spaces" / "exterior").mkdir(parents=True)
    (d / "place.json").write_text(json.dumps({"place_id": pid, "kind": kind}))
    (d / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps({"pos": p}) + "\n" for p in refs))
    (d / "land.jsonl").write_text("".join(json.dumps({"cell": list(c), "verts": [], "by": "kit"}) + "\n" for c in land))


def test_group_joins_kit_places_within_the_ring_only(tmp_path):
    _place(tmp_path, "a", "kit", [[100, 100, 0]])
    _place(tmp_path, "b", "kit", [[4096 * 3 + 10, 100, 0]])
    _place(tmp_path, "c", "kit", [[4096 * 20, 100, 0]])
    _place(tmp_path, "d", "wholesale", [[4096 * 1, 100, 0]])
    assert navgroup.group("a", tmp_path, 3) == ["a", "b"]
    assert navgroup.group("c", tmp_path, 3) == []
    assert navgroup.group("d", tmp_path, 3) == []


def test_kit_ground_gives_cells_by_the_same_nearest_rule():
    import numpy as np
    pins = {"a": (0.0, 0.0), "b": (4096 * 4.0, 0.0)}
    X = np.array([100.0, 4096 * 4 + 100.0])
    rows = kit_ground.rows_by_place(X, np.array([100.0, 100.0]), np.array([1.0, 1.0]), pins)
    for p, rs in rows.items():
        for r in rs:
            assert kit_ground.nearest(pins, (r["cell"][0] + 0.5) * 4096, (r["cell"][1] + 0.5) * 4096) == p
