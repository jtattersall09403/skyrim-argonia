"""The map trees' crowns (tools/newworld/world/maptrees.py): a leafy crown is closed in its middle, and its drawing keeps its cover."""
import numpy as np

from tools.newworld.world import maptrees as M


def ring(n=256, hole=0.35):
    yy, xx = np.mgrid[:n, :n]
    d = np.hypot(yy - n / 2, xx - n / 2) / (n / 2)
    a = np.zeros((n, n, 4))
    a[(d < 0.9) & (d > hole)] = (150, 20, 30, 255)
    return a


def test_a_crown_that_is_a_ring_from_above_is_closed_with_its_own_leaves():
    leaf = ring()
    top = leaf.copy()
    bark = np.hypot(*(np.mgrid[:256, :256] - 128.0)) < 30
    top[bark] = (160, 160, 160, 255)                          # the pale trunk seen through the hole
    green = lambda im: (im[:, :, 0] > 100) & (im[:, :, 1] < 60) & (im[:, :, 3] > 0)
    out = M.close(top, leaf, leaf, (128.0, 128.0), 0.9 * 128)
    assert M.openness(top, green(top), (128.0, 128.0), 115) > 0.4
    assert M.openness(out, green(out), (128.0, 128.0), 115) < 0.2


def test_a_crown_leafy_in_its_middle_is_left_as_drawn():
    leaf = ring(hole=-1)
    assert (M.close(leaf, leaf, leaf, (128.0, 128.0), 115.0) == leaf).all()


def test_the_shared_textures_smaller_copies_keep_each_crowns_cover():
    rng = np.random.default_rng(1)
    top = np.full((M.SIZE, M.SIZE, 4), 90, np.uint8)
    top[:, :, 3] = np.where(rng.random((M.SIZE, M.SIZE)) < 0.4, 255, 0)
    levels = M.sheet([(top, top)])
    for im in levels[:5]:
        s = M.SIZE * im.shape[1] // M.SHEET
        assert abs((im[:s, :s, 3] >= M.TEST).mean() - 0.4) < 0.2
    raw = M.dds(levels[-2:])
    assert raw[:4] == b"DDS " and raw[28] == 2


def test_every_kind_the_plan_can_draw_has_its_own_place_in_the_shared_texture():
    seen = np.zeros((M.HIGH, M.SHEET), bool)
    for n in range(256):
        for side in (False, True):
            x, y, w, h = M.slot(n, side)
            assert x + w <= M.SHEET and 0 <= y and y + h <= M.HIGH and not seen[y:y + h, x:x + w].any()
            seen[y:y + h, x:x + w] = True


def kapok(n=128):
    """A tree from the side: leaves to row 60, a trunk 10 wide, roots that spread over the last rows."""
    im = np.zeros((n, n, 4), np.uint8)
    im[4:60, 14:114] = (30, 60, 20, 255)
    im[60:128, 59:69] = (200, 200, 180, 255)
    for i in range(28):
        im[100 + i, 59 - i:69 + i] = (200, 200, 180, 255)
    return im


def test_the_side_of_a_tree_with_wide_roots_stands_on_its_trunk():
    out = M.trunk(kapok())
    on = out[:, :, 3] > 0
    assert (out[:60] == kapok()[:60]).all() and on[127].any()
    assert on[60:].sum(1).max() <= 12                         # no star of roots where the two sides cross on the map


def test_a_side_without_a_trunk_is_left_as_drawn():
    bush = kapok()
    bush[60:128, 14:114] = (30, 60, 20, 255)
    assert (M.trunk(bush) == bush).all()
