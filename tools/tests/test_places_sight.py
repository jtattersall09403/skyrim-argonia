"""The sight sheet names what the game names: a harvestable tree (Hanging Moss) by its name, a plain tree by its kind."""
from tools.places import sight


def test_a_harvestable_tree_is_named_and_a_plain_one_is_counted():
    bases = {"S:moss": {"type": "TREE", "name": "Hanging Moss", "model": "plants/florahangingmoss01.nif"},
             "S:willow": {"type": "TREE", "name": None, "model": "landscape/trees/willow01.nif"}}
    rows = [{"id": "p.a", "base": "S:moss", "pos": [0, 0, 0]}, {"id": "p.b", "base": "S:willow", "pos": [10, 0, 0]}]
    things, labels = sight._what(rows, bases, {}, 0.0, 0.0, None)
    assert ('a thing the game names "Hanging Moss"', 1) in labels
    assert not any("Hanging Moss" in t for t in things) and things


def test_woven_fences_are_called_so_not_walls():
    from tools.argonia_world.surroundings import kind_of
    assert kind_of("argonia/clutter/saxhleelfence02.nif alpafencewoven03")[1] == "woven fences"
    assert kind_of("architecture/whiterun/wrfence01.nif")[1] == "walls"


def test_feet_by_one_pass_over_the_labels_is_the_old_scan_to_the_byte():
    """2026-12-08: feet scanned the whole label grid once per foot (94 s of a Helstrom check)."""
    import numpy as np
    from tools.places import shape
    rng = np.random.default_rng(7)
    U = rng.uniform(0, 40, (90, 70)).astype(np.float32)
    U[rng.uniform(size=U.shape) < 0.2] = np.nan

    class S(shape.Posed):
        def __init__(self):
            self.under, self.i0, self.j0 = U, 10, -5

    s = S()
    new = s.feet()
    V = np.where(np.isnan(U), np.inf, U)
    pad = np.pad(V, 2, constant_values=np.inf)
    mn = np.full_like(V, np.inf)
    for di in range(5):
        for dj in range(5):
            mn = np.minimum(mn, pad[di:di + V.shape[0], dj:dj + V.shape[1]])
    lab = shape._label(np.isfinite(V) & (V <= mn + 2.0))
    old = []
    for k in range(1, int(lab.max()) + 1):
        ii, jj = np.nonzero(lab == k)
        if not len(ii):
            continue
        x, y = s.cell_xy(ii, jj)
        old.append({"at": [round(float(x.mean()), 1), round(float(y.mean()), 1)], "z": round(float(V[ii, jj].min()), 1),
                    "cells": int(len(ii))})
    old.sort(key=lambda f: f["z"])
    assert new == old and len(new) > 20
