"""The interiors check's bed-to-wall distance is read in slices: the same least distance, without arrays of every point
against every wall (8.5 GB for one bed in Helstrom, 2026-12-15)."""
import numpy as np

from tools.places import interiors as I


def test_the_sliced_least_distance_is_the_whole_one():
    rng = np.random.default_rng(1)
    P = rng.uniform(-500, 500, (3000, 2))
    A = rng.uniform(-500, 500, (700, 2))
    B = A + rng.uniform(-80, 80, (700, 2))
    whole = float(I._seg_dist(P, A, B).min())
    assert I._seg_dist_min(P, A, B, pairs=5000) == whole
    assert I._seg_dist_min(P[:0], A, B) == float("inf")
