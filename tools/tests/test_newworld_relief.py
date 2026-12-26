"""The relief layer: laid by the ground patch under its rows, only in the cells it changes, removed by its switch;
its noise anchored to the picture's grid, so a block's lift is the province's."""
from __future__ import annotations

import json

import numpy as np
import pytest

from tools.newworld.world import patches as P
from tools.newworld.world import relief_layer as RL
from tools.newworld.world import relief_read as RR
from tools.tests.test_newworld_ground_base import _plugin


def _cover(plugin):
    """The terrain heights and landcover arrays a reader of heights opens, flat land, beside the plugin."""
    out = plugin.parent
    lim = np.load(plugin / "land/limited.npy")
    (out / "terrain").mkdir(exist_ok=True)
    np.save(out / "terrain/heightmap.npy", lim.astype(np.float32) * 8)
    lc = out / "landcover"
    lc.mkdir(exist_ok=True)
    for n, dt in (("slope", np.uint8), ("relief", np.int8), ("habitat", np.uint8), ("flags", np.uint8)):
        np.save(lc / f"{n}.npy", np.zeros(lim.shape, dt) + (1 if n == "habitat" else 0))
    (lc / "legend.json").write_text(json.dumps({"habitats": ["none", "meadow", "cliff_face"], "origin_world": [0.0, 0.0],
                                                "sample_units": 128.0, "shape": list(lim.shape)}))


def _relief(plugin, delta, enabled=True):
    d = plugin.parent / "relief"
    d.mkdir(exist_ok=True)
    np.save(d / "delta.npy", delta.astype(np.int16))
    g, _ = P._grid(plugin)
    cells = sorted({(int(g.cx0 + c // 32), int(g.cy_top - r // 32)) for r, c in np.argwhere(delta != 0)})
    (d / "manifest.json").write_text(json.dumps({"key": "k", "enabled": enabled, "cells": [list(c) for c in cells]}))


def test_the_layer_changes_only_its_cells_and_its_switch_gives_the_base_back(tmp_path):
    plugin = _plugin(tmp_path)
    _cover(plugin)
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


def test_every_reader_reads_the_new_heights_while_on_and_the_base_while_off(tmp_path):
    plugin = _plugin(tmp_path)
    _cover(plugin)
    out = plugin.parent
    lim = np.load(plugin / "land/limited.npy")
    delta = np.zeros(lim.shape, np.int16)
    delta[:, 66:90] = np.arange(24) * 60         # a ramp of 75 degrees inside one cell column, past landcover's cliff slope
    delta[:, 90:] = 23 * 60
    _relief(plugin, delta)
    patches = tmp_path / "p.jsonl"
    patches.write_text("")
    P.apply(plugin, patches)
    hm = np.load(RR.path(out, "heightmap"))
    want = np.where(delta != 0, (lim + delta) * 8.0, np.load(out / "terrain/heightmap.npy"))
    assert np.array_equal(hm, want.astype(np.float32))
    assert np.array_equal(np.load(RR.path(out, "limited")), lim + delta)
    slope, hab = np.load(RR.path(out, "slope")), np.load(RR.path(out, "habitat"))
    assert slope[44:48, 70:86].min() > 45 and slope[:10, :10].max() == 0
    assert (hab[44:48, 70:86] == 2).all() and (hab[:10, :10] == 1).all()
    assert abs(RR.Lift(out)(76 * 128.0, -45 * 128.0) - 10 * 60 * 8) < 1e-6
    m = out / "relief/manifest.json"            # the hills made again: no reader is given ground that owes them
    m.write_text(json.dumps(dict(json.loads(m.read_text()), key="moved", content="moved")))
    for read in (lambda: RR.path(out, "heightmap"), lambda: RR.lc(out / "landcover", "slope")):
        with pytest.raises(RR.StaleGround):
            read()
    _relief(plugin, delta, enabled=False)
    P.apply(plugin, patches)
    assert RR.path(out, "heightmap") == out / "terrain/heightmap.npy" and RR.Lift(out)(76 * 128.0, -45 * 128.0) == 0
