"""The navmesh's caches are keyed by the content they are made from: a placed row (cell row) by its height samples
(base plus relief, as the raster is) and its references; a stitched cell by its own raw mesh and those two cells out.
A change to one cell's ground or one reference re-keys only what reads it. Synthetic arrays, no world build."""
import numpy as np

from tools.navmesh import params, placed, stitch

CELL = placed.CELL
STEP = 128.0
FRAME = (0.0, 40 * CELL, STEP)
WINDOW = (0, 8 * (CELL // params.CELL_SIZE), 0, 40 * (CELL // params.CELL_SIZE))


def ground():
    return np.zeros((int(40 * CELL // STEP) + 4, int(8 * CELL // STEP) + 4), np.float32)


def thing(x, y):
    return {"k": "rock", "pos": [x, y, 0.0], "rot": [0, 0, 0], "scale": 1.0, "box": None, "inside": True, "who": "flora",
            "reach": 300.0}


def key(h, xs, s):
    return placed.row_key("code", WINDOW, FRAME, h, 8, s, xs, {"rock": b"d"})


def test_the_same_content_is_the_same_key():
    assert key(ground(), [thing(500, 20 * CELL + 5)], 20) == key(ground(), [thing(500, 20 * CELL + 5)], 20)


def test_a_changed_height_rekeys_its_row_and_not_a_far_one():
    h = ground()
    near, far = [thing(500, 10 * CELL + 5)], [thing(500, 30 * CELL + 5)]
    k10, k30 = key(h, near, 10), key(h, far, 30)
    h2 = h.copy()
    r = int((FRAME[1] - (10 * CELL + 5)) // STEP)
    h2[r, 3] += 25.0  # a relief hill under the near thing
    assert key(h2, near, 10) != k10
    assert key(h2, far, 30) == k30


def test_a_moved_reference_rekeys_its_row_only():
    h = ground()
    a, b = [thing(500, 10 * CELL + 5)], [thing(500, 30 * CELL + 5)]
    ka, kb = key(h, a, 10), key(h, b, 30)
    a2 = [thing(540, 10 * CELL + 5)]
    assert key(h, a2, 10) != ka
    assert key(h, b, 30) == kb


def test_a_code_key_change_rekeys():
    h, xs = ground(), [thing(500, 10 * CELL + 5)]
    assert placed.row_key("other", WINDOW, FRAME, h, 8, 10, xs, {"rock": b"d"}) != key(h, xs, 10)


def test_a_stitched_cells_key_reads_its_ring_of_two_and_no_further():
    cells = [(x, y) for x in range(-8, 9) for y in range(-8, 9)]
    d = {c: bytes([abs(c[0]) + 1, abs(c[1]) + 1]) * 8 for c in cells}
    salt = b"s"
    before = {c: stitch.cell_key(salt, d, c) for c in cells}
    d[(0, 0)] = b"changed-raw-mesh"
    after = {c: stitch.cell_key(salt, d, c) for c in cells}
    changed = {c for c in cells if before[c] != after[c]}
    assert changed == {(x, y) for x in range(-2, 3) for y in range(-2, 3)}
