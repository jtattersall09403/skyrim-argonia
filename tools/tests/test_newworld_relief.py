"""The relief layer: laid by the ground patch under its rows, only in the cells it changes, removed by its switch;
its noise anchored to the picture's grid, so a block's lift is the province's."""
from __future__ import annotations

import json

import numpy as np

from tools.newworld.world import patches as P
from tools.newworld.world import relief_layer as RL
from tools.tests.test_newworld_ground_base import _plugin


def _relief(plugin, delta, enabled=True):
    d = plugin.parent / "relief"
    d.mkdir(exist_ok=True)
    np.save(d / "delta.npy", delta.astype(np.int16))
    g, _ = P._grid(plugin)
    cells = sorted({(int(g.cx0 + c // 32), int(g.cy_top - r // 32)) for r, c in np.argwhere(delta != 0)})
    (d / "manifest.json").write_text(json.dumps({"key": "k", "enabled": enabled, "cells": [list(c) for c in cells]}))


def test_the_layer_changes_only_its_cells_and_its_switch_gives_the_base_back(tmp_path):
    plugin = _plugin(tmp_path)
    lim = np.load(plugin / "land/limited.npy")
    delta = np.zeros(lim.shape, np.int16)
    delta[40:52, 70:84] = 30                     # inside cell column 2, cell row 1 from the north
    _relief(plugin, delta)
    patches = tmp_path / "p.jsonl"
    patches.write_text("")
    doc = P.apply(plugin, patches)
    assert doc["cells"] and doc["relief_key"] == "k"
    assert P.check(plugin, patches) == []
    g, _ = P._grid(plugin)
    near = {(cx + dx, cy + dy) for cx, cy in [tuple(c) for c in doc["cells"]] for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    for p in (plugin / "patch/land").glob("cy*.bin"):
        base = (plugin / "land" / p.name).read_bytes()
        got, cy = p.read_bytes(), int(p.name[2:-4])
        for i in range(g.cells_x):
            if (g.cx0 + i, cy) not in near:
                assert got[i * P.CELL_BYTES:(i + 1) * P.CELL_BYTES] == base[i * P.CELL_BYTES:(i + 1) * P.CELL_BYTES]
    _relief(plugin, delta, enabled=False)        # switched off: the base alone
    assert P.apply(plugin, patches)["cells"] == [] and not list((plugin / "patch/land").glob("cy*.bin"))


def test_noise_is_the_same_whatever_block_it_is_made_in():
    R, C = np.ogrid[100:164, 200:264]
    whole = RL.fbm(R.astype(float), C.astype(float), 300, 5)
    R2, C2 = np.ogrid[132:164, 232:264]
    part = RL.fbm(R2.astype(float), C2.astype(float), 300, 5)
    assert np.array_equal(whole[32:, 32:], part)
