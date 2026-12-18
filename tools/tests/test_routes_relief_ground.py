"""Directions read the ground the player walks: the relief layer when it is on, the base with ROUTES_GROUND=base."""
import json

import numpy as np

from tools.newworld.world import relief_read
from tools.questform import routes as R


def _world(tmp_path, monkeypatch):
    (tmp_path / "terrain").mkdir()
    np.save(tmp_path / "terrain/heightmap.npy", np.zeros((4, 4), np.float32))
    np.save(tmp_path / "relief.npy", np.full((4, 4), 700.0, np.float32))
    (tmp_path / "terrain/build.json").write_text(json.dumps({"origin_world_x": 0, "origin_world_y": 512}))
    monkeypatch.setattr(R, "out_dir", lambda: tmp_path)
    monkeypatch.setattr(relief_read, "path", lambda out, name: tmp_path / "relief.npy")
    R.heights.cache_clear()


def test_relief_ground_is_read(tmp_path, monkeypatch):
    _world(tmp_path, monkeypatch)
    monkeypatch.delenv("ROUTES_GROUND", raising=False)
    assert R.height_at(10, 500) == 700.0 / 70.0
    R.heights.cache_clear()


def test_base_ground_on_request(tmp_path, monkeypatch):
    _world(tmp_path, monkeypatch)
    monkeypatch.setenv("ROUTES_GROUND", "base")
    assert R.height_at(10, 500) == 0.0
    R.heights.cache_clear()
