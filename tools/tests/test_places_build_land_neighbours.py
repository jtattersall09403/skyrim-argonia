"""plan_land writes the other places' land rows into every cell it overrides, so two places' LAND overrides of one
cell agree whichever the plugin writes last (the tears between Gideon and Giovesse, 2026-12-20)."""
import base64

import numpy as np

from tools.newworld.world import quantize
from tools.places import build as B


def _facts(cells):
    by = {}
    for cx, cy in cells:
        off, d = quantize.encode(np.zeros((33, 33), np.int64))
        by[(cx, cy)] = {"x": cx, "y": cy, "land": f"L{cx}_{cy}", "offset": off,
                        "deltas": base64.b64encode(d.tobytes()).decode()}
    return {"by_cell": by}


def _steps(row):
    h = row["heights"]
    return quantize.decode(float(h["offset"]), np.frombuffer(base64.b64decode(h["deltas"]), np.int8).reshape(33, 33))


def test_a_ring_cell_carries_the_neighbours_heights():
    facts = _facts([(x, y) for x in range(-3, 5) for y in range(-3, 4)])
    a = [{"cell": [0, 0], "verts": [[16, 32, 80.0]]}]          # place a: a bump on the edge cells 0,0 and 1,0 share
    b = [{"cell": [1, 0], "verts": [[16, 16, -160.0]]}]        # place b: a hollow in the middle of cell 1,0
    out_a, _, _ = B.plan_land(a, facts, b)
    out_b, _, _ = B.plan_land(b, facts, a)
    ca = {(r["x"], r["y"]): _steps(r) for r in out_a}
    cb = {(r["x"], r["y"]): _steps(r) for r in out_b}
    both = set(ca) & set(cb)
    assert (1, 0) in both
    for c in both:
        assert np.array_equal(ca[c], cb[c]), c
    assert ca[(1, 0)][16, 16] == -20 and cb[(1, 0)][16, 0] == 10


def test_no_neighbours_is_as_before():
    facts = _facts([(x, y) for x in range(-3, 4) for y in range(-3, 4)])
    a = [{"cell": [0, 0], "verts": [[16, 16, 80.0]]}]
    assert B.plan_land(a, facts)[0] == B.plan_land(a, facts, [])[0]


def test_a_cell_only_our_paths_repaint_carries_the_neighbours_heights():
    facts = _facts([(x, y) for x in range(-3, 5) for y in range(-3, 4)])
    b = [{"cell": [1, 0], "verts": [[16, 16, -160.0]]}]        # place b's hollow; place a only repaints cell 1,0
    out = {(r["x"], r["y"]): _steps(r) for r in B.plan_land([], facts, b, also={(1, 0), (-2, -2)})[0]}
    assert set(out) == {(1, 0)} and out[(1, 0)][16, 16] == -20
