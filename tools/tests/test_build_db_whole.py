"""A database build that stops part-way deletes and changes no table (tools/newworld/build_db.py)."""
import json
import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def test_a_build_that_fails_leaves_every_table_as_it_was(tmp_path, monkeypatch):
    from PIL import Image

    from tools.newworld import build_db
    from tools.newworld import frame as f
    root, out = tmp_path / "newworld", tmp_path / "out"
    shutil.copytree(REPO / "newworld/story/data/db", root / "story/data/db")
    shutil.copy(REPO / "newworld/story/data/schema.sql", root / "story/data/schema.sql")
    (out / "raster").mkdir(parents=True)
    (out / "symbols.json").write_text(json.dumps([]))
    (out / "cell_region.json").write_text(json.dumps({}))
    Image.new("L", (4, 4)).save(out / "raster" / "water.png")
    monkeypatch.setattr(f, "ROOT", root)
    monkeypatch.setattr(f, "OUT", out)

    def stop():
        raise RuntimeError("a source row is wrong")
    monkeypatch.setattr(build_db, "load_give_kinds", stop)
    d = root / "story/data/db"
    before = {p.name: p.read_bytes() for p in d.iterdir()}
    with pytest.raises(RuntimeError, match="a source row is wrong"):
        build_db.build()
    assert {p.name: p.read_bytes() for p in d.iterdir()} == before and len(before) > 100
