"""tools/newworld/map_page.py: the terrain picture drawn a band of rows at a time is the one drawn whole."""
import json

import numpy as np
from PIL import Image

from tools.newworld import map_page as m


def test_the_bands_meet_as_if_the_terrain_were_drawn_whole(tmp_path, monkeypatch):
    rng = np.random.default_rng(3)
    (tmp_path / "terrain").mkdir()
    (tmp_path / "raster").mkdir()
    np.save(tmp_path / "terrain" / "heightmap.npy", rng.normal(0, 4000, (40, 50)).astype(np.float32))
    monkeypatch.setattr(m.f, "OUT", tmp_path)
    monkeypatch.setattr(m.f, "WIDTH_PX", 60)
    monkeypatch.setattr(m.f, "HEIGHT_PX", 45)
    x, y = m.f.px_to_world(5.0, 5.0)               # the heightmap starts inside the frame: its margins are the masks'
    (tmp_path / "terrain" / "build.json").write_text(json.dumps({
        "water_level_units": 10.0, "origin_world_x": float(x), "origin_world_y": float(y), "sample_units": m.f.UNITS_PER_PX}))
    for n in ("water", "foreign"):
        Image.fromarray((rng.random((45, 60)) * 255).astype(np.uint8)).save(tmp_path / "raster" / f"{n}.png")
    got = {}
    for band in (1, 7, 1000):
        monkeypatch.setattr(m, "BAND", band)
        im, kind = m.terrain_image(1.0)
        assert kind == "terrain" and im.size == (60, 45)
        got[band] = im.tobytes()
    assert got[1] == got[7] == got[1000]
