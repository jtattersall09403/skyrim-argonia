"""relief_paint.plan paints its rows in a pool: the bytes equal one worker's, on a tiny synthetic plugin."""
from __future__ import annotations

import json
import shutil

from tools.newworld.world import relief_paint as RP
from tools.newworld.world import texture as tx

QB = 3


def test_pool_equals_one_worker(tmp_path, monkeypatch):
    plugin = tmp_path / "plugin"
    (plugin / "tex").mkdir(parents=True)
    (plugin / "land").mkdir()
    cxs, cys = [0, 1, 2, 3], [5, 6, 7]
    grid = {"cx0": 0, "cy_top": 7}
    (plugin / "land/manifest.json").write_text(json.dumps({"grid": grid}))
    names = [f"cy{cy:+04d}.bin" for cy in cys]
    (plugin / "tex/manifest.json").write_text(json.dumps({"quad_bytes": QB, "shards": names}))
    for n in names:
        (plugin / "tex" / n).write_bytes(b"\x00" * (len(cxs) * 4 * QB))
    want = {(0, 5), (2, 5), (1, 6), (3, 6), (2, 7)}
    monkeypatch.setattr(RP, "cells", lambda p: want)
    monkeypatch.setattr(tx, "LC", tmp_path)
    (tmp_path / "legend.json").write_text("{}")
    monkeypatch.setattr(RP, "painter", lambda legend: object())
    monkeypatch.setattr(tx, "encode_row", lambda p, g, cy, cols=None: (bytes([cy % 256]) * ((cols[1] - cols[0] + 1) if cols else len(cxs)) * 4 * QB, {}))
    monkeypatch.setattr(RP, "row_keys", lambda p, g, legend, wants: {cy: str(cy) for cy in wants})
    one = RP.plan(plugin, workers=1)
    shutil.rmtree(plugin / RP.KEPT)          # nothing kept: the pool paints every row itself
    many = RP.plan(plugin, workers=2)
    assert one == many and sorted(one) == names
    row = one["cy+005.bin"]
    assert row[:4 * QB] == bytes([5]) * 4 * QB and row[4 * QB:8 * QB] == b"\x00" * 4 * QB


def test_runs_join_short_gaps():
    assert RP.runs([1, 2, 3, 8, 20, 21]) == [(1, 8), (20, 21)]
    assert RP.runs([]) == []
