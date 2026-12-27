"""maproads: road share per texel, the emphasis and the DDS it writes (uncompressed, full mips)."""
import struct

import numpy as np

from tools.newworld import maproads as mr

GRID = {"cx0": 0, "cy_top": 31}


def road_field(n=1024):
    """One tile of vertices: a north-south major road down column 100 (distance in dm from its centre line)."""
    cols = np.arange(n)
    d = np.abs(cols - 100) * 18.3                       # a vertex is 128 units, 18.3 dm
    return np.tile(d, (n, 1)).astype(np.float32), np.ones((n, n), np.uint8)


def test_cover_marks_the_road_texel_only():
    road, cls = road_field()
    cov = mr.cover_for(road, cls, GRID, 0, 0, 256)       # 4 vertices a texel
    assert cov.shape == (256, 256)
    assert cov[:, 25].min() > 0                           # column 100 / 4 = texel 25
    assert cov[:, 25].max() <= 1
    assert cov[:, 60].max() == 0                          # open ground
    assert cov[:, 25].mean() < 1                          # a 6.9 m road is under one 512-unit texel


def test_cover_outside_the_land_is_zero():
    road, cls = road_field()
    cov = mr.cover_for(road, cls, GRID, 640, 0, 256)
    assert not cov.any()


def test_a_road_is_a_darker_line_on_light_ground():
    rgb = np.full((12, 12, 3), 0.5, np.float32)
    cov = np.zeros((12, 12))
    cov[4, 4], cov[9, 9] = 1.0, 0.1
    out = mr.emphasise(rgb, cov, ratio=0.75)
    assert np.allclose(out[4, 4], 0.5 * 0.75)
    assert np.allclose(out[0, 0], 0.5)                    # far from a road: untouched
    assert 0.5 * 0.75 < out[4, 5, 0] < 0.5                # its neighbour is drawn into the line
    assert 0.5 * 0.75 < out[9, 9, 0] < 0.5
    assert (out <= rgb + 1e-9).all()


def test_a_road_is_pale_earth_on_dark_ground():
    rgb = np.full((12, 12, 3), 0.18, np.float32)
    cov = np.zeros((12, 12))
    cov[4, :] = 1.0
    out = mr.emphasise(rgb, cov, pale=2.2)
    lum = out @ np.array([0.299, 0.587, 0.114])
    assert np.allclose(lum[4], max(0.18 * 2.2, mr.PALE_LEAST), atol=1e-3) and out[4, 4, 0] > out[4, 4, 1] > out[4, 4, 2]
    assert np.allclose(out[0], 0.18)


def test_dds_is_uncompressed_with_the_full_mip_chain(tmp_path):
    rng = np.random.default_rng(1)
    rgb = rng.random((256, 256, 3)).astype(np.float32)
    p = tmp_path / "t.dds"
    p.write_bytes(mr.dds_bytes(rgb))
    h, w, _, _, mip = struct.unpack_from("<5I", p.read_bytes(), 12)
    assert (h, w, mip) == (256, 256, 8)
    assert mr.dds_mips(p) == 8
    back = mr.read_dds(p)
    assert np.abs(back - rgb).max() < 1 / 255
    assert p.stat().st_size == 128 + sum(4 * (256 >> i) ** 2 for i in range(8))


def test_cover_grid_takes_a_land_with_one_vertex_more_than_its_cells():
    road = np.full((1025 + 1024, 33), 9999, np.float32)     # the land's vertex rows run one past its cells'
    cls = np.zeros(road.shape, np.uint8)
    road[300:700, 10] = 0
    cls[300:700, 10] = 2
    cov = mr.cover_grid(8, {"cells_x": 1, "cells_y": 64}, road, cls)
    assert cov.shape == (512, 8)
    assert cov[75:170, 2].min() > 0 and cov[:, 3:].max() == 0


def test_textures_and_check_read_the_machines_names_and_count_the_mips(tmp_path):
    d = tmp_path / "textures" / "terrain" / "argoniablackmarsh"
    d.mkdir(parents=True)
    rgb = np.zeros((256, 256, 3), np.float32)
    (d / "argoniablackmarsh.32.-96.0.dds").write_bytes(mr.dds_bytes(rgb))
    (d / "argoniablackmarsh.32.-96.0_n.dds").write_bytes(b"x")          # a normal map: not ours to touch
    (d / "argoniablackmarsh.16.-96.0.dds").write_bytes(b"x")            # another level
    found = mr.textures(tmp_path, "ArgoniaBlackMarsh")
    assert [(p.name, x, y) for p, x, y in found] == [("argoniablackmarsh.32.-96.0.dds", -96, 0)]
    assert mr.check(tmp_path, "ArgoniaBlackMarsh") == []
    raw = bytearray((d / "argoniablackmarsh.32.-96.0.dds").read_bytes())
    raw[28:32] = (1).to_bytes(4, "little")                              # xLODGen's own: no mips
    (d / "argoniablackmarsh.32.-96.0.dds").write_bytes(bytes(raw))
    assert "1 mips" in mr.check(tmp_path, "argoniablackmarsh")[0]
    assert "no LOD32 texture" in mr.check(tmp_path / "x", "argoniablackmarsh")[0]
