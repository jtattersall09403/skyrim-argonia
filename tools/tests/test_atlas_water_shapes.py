"""The Atlas's water rings are closed, inside the map and have no long edge. A body touching the raster's edge was
traced as an open contour; the page closed it, joining its two far ends, and drew a huge blue wedge over the map."""
import numpy as np
from PIL import Image

from tools.newworld import map_page


def test_a_body_on_the_rasters_edge_traces_closed_rings(tmp_path, monkeypatch):
    r = np.zeros((200, 300), np.uint8)
    r[:, :40] = 1                      # a sea along the whole west edge, touching top and bottom
    r[60:90, 120:160] = 2              # a lake inside
    r[150:, 250:] = 3                  # a bay in the south-east corner
    Image.fromarray(r).save(tmp_path / "water_classified.png")
    monkeypatch.setattr(map_page.f, "OUT", tmp_path)
    shapes = map_page.water_shapes([])
    assert set(shapes) == {1, 2, 3}
    assert map_page.shape_faults(shapes, 300 * map_page.SCALE, 200 * map_page.SCALE) == []


def test_the_check_finds_an_open_ring():
    assert map_page.shape_faults({1: [[0, 0, 1, 0, 100, 90]]}, 200, 200)
