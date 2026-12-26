"""The other places' land rows a place draws (tools/places/neighbour_land.py): made-up places, never a live one."""
import json
import os

from tools.places import neighbour_land
from tools.places.seat import Ground


def _place(root, pid, rows):
    d = root / pid
    d.mkdir(parents=True)
    (d / "land.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_rows_reach_only_drawn_cells_and_their_ring(tmp_path):
    _place(tmp_path, "me", [{"cell": [0, 0], "verts": [[1, 1, 5]]}])
    _place(tmp_path, "next", [{"cell": [1, 0], "verts": [[0, 0, 7]]}, {"cell": [9, 9], "verts": [[0, 0, 1]]}])
    rows = neighbour_land.rows_for("me", [(0, 0)], tmp_path)
    assert rows == [{"cell": [1, 0], "verts": [[0, 0, 7]], "place": "next"}]


def test_key_moves_only_for_a_row_that_reaches(tmp_path):
    _place(tmp_path, "me", [])
    _place(tmp_path, "next", [{"cell": [1, 0], "verts": [[0, 0, 7]]}, {"cell": [9, 9], "verts": [[0, 0, 1]]}])
    k0 = neighbour_land.key(neighbour_land.rows_for("me", [(0, 0)], tmp_path))
    p = tmp_path / "next" / "land.jsonl"
    p.write_text(json.dumps({"cell": [1, 0], "verts": [[0, 0, 7]]}) + "\n" + json.dumps({"cell": [9, 9], "verts": [[0, 0, 50]]}) + "\n")
    os.utime(p, ns=(1, 1))
    assert neighbour_land.key(neighbour_land.rows_for("me", [(0, 0)], tmp_path)) == k0   # far cell: not stale
    p.write_text(json.dumps({"cell": [1, 0], "verts": [[0, 0, 8]]}) + "\n")
    os.utime(p, ns=(2, 2))
    assert neighbour_land.key(neighbour_land.rows_for("me", [(0, 0)], tmp_path)) != k0


def test_ground_takes_own_and_neighbour_rows_the_builds_way():
    g = Ground({(0, 0): [0.0] * 1089, (1, 0): [0.0] * 1089}, {}, None, None)
    g.apply_patches([{"cell": [0, 0], "verts": [[5, 32, 40]]},
                     {"cell": [1, 0], "verts": [[5, 0, 40]], "place": "next"},     # the same vertex, agreeing
                     {"cell": [1, 0], "verts": [[6, 0, 9]], "place": "next"},
                     {"cell": [0, 0], "verts": [[6, 32, 3]]}])                     # disagreeing: a clash, listed
    assert g.cells[(0, 0)][5 * 33 + 32] == 40 and g.cells[(1, 0)][5 * 33] == 40
    assert len(g.clashes) == 1


def test_cells_of_reads_a_ground_bundle_meta():
    assert neighbour_land.cells_of({"cells": [[-1, 2], {"cell": [3, 4]}]}) == [(-1, 2), (3, 4)]


def test_another_look_at_the_world_is_no_neighbour(tmp_path):
    """The folders `look --world` leaves beside each other hold one road's bed each: they never add up."""
    for pid in ("world.100_200", "world.100_300", "village"):
        d = tmp_path / pid
        d.mkdir()
        (d / "land.jsonl").write_text('{"cell": [0, 0], "verts": [[1, 1, 113]]}\n')
    assert [r["place"] for r in neighbour_land.rows_for("world.100_200", [(0, 0)], tmp_path)] == ["village"]
