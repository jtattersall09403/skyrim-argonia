"""A relief paint row whose inputs stand is the last run's bytes; a row whose inputs moved is painted again."""
import json

from tools.newworld.world import relief_paint as RP


def test_a_row_whose_inputs_stand_is_kept_and_a_moved_one_painted(tmp_path, monkeypatch):
    plugin = tmp_path / "plugin"
    (plugin / "tex").mkdir(parents=True)
    (plugin / "land").mkdir()
    (plugin / "tex/manifest.json").write_text(json.dumps({"quad_bytes": 1, "shards": ["cy+001.bin", "cy+002.bin"]}))
    (plugin / "land/manifest.json").write_text(json.dumps({"grid": {"cx0": 0, "cy_top": 5}}))
    lc = tmp_path / "lc"
    lc.mkdir()
    (lc / "legend.json").write_text("{}")
    monkeypatch.setattr(RP, "cells", lambda p: {(0, 1), (0, 2)})
    from tools.newworld.world import texture as tx
    monkeypatch.setattr(tx, "LC", lc)
    keys = {1: "a", 2: "b"}
    monkeypatch.setattr(RP, "row_keys", lambda *a: dict(keys))
    painted = []
    monkeypatch.setattr(RP, "_init_pool", lambda *a: None)
    monkeypatch.setattr(RP, "_paint", lambda cy: painted.append(cy) or (cy, b"row%d" % cy))
    assert RP.plan(plugin, workers=1) == {"cy+001.bin": b"row1", "cy+002.bin": b"row2"} and painted == [1, 2]
    painted.clear()
    keys[2] = "moved"
    assert RP.plan(plugin, workers=1) == {"cy+001.bin": b"row1", "cy+002.bin": b"row2"} and painted == [2]
