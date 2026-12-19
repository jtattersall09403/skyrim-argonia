"""mappreview: a synthetic shard and palette give known colours; the haze and image-space maths."""
import numpy as np

from tools.newworld import mappreview as mp


def quad(n, mats, alphas):
    a = np.zeros((5, 17, 17), np.uint8)
    for k, v in enumerate(alphas):
        a[k] = v
    return bytes([n]) + bytes(mats) + a.tobytes()


def test_layers_composite_over_base():
    pal = np.zeros((256, 3))
    pal[0], pal[1] = (1, 0, 0), (0, 0, 1)
    c = mp.quadrant_colours(quad(2, [0, 1, 255, 255, 255, 255], [128]), pal)
    assert c.shape == (17, 17, 3)
    assert np.allclose(c[3, 3], (1 - 128 / 255, 0, 128 / 255))


def test_cell_row_order_and_downsample():
    pal = np.zeros((256, 3))
    for i in range(4):
        pal[i] = (i / 3, 0, 0)
    shard = b"".join(quad(1, [i, 255, 255, 255, 255, 255], []) for i in range(4))  # BL BR TL TR
    out = mp.cell_colours(shard, 1, pal, 2)
    assert out.shape == (2, 2, 3)
    assert np.allclose(out[0, 0, 0], 2 / 3) and np.allclose(out[0, 1, 0], 1)   # north row: TL, TR
    assert np.allclose(out[1, 0, 0], 0) and np.allclose(out[1, 1, 0], 1 / 3)   # south row: BL, BR


def test_haze_math():
    p = mp.load_params(None)
    p["cs"] = {"density": 1.0, "inscatter": [0.5, 0.5, 0.5], "original_fog_amount": 1.0}
    p["fog_far"] = [255, 0, 0]
    assert np.allclose(mp.haze_colour(p), (1, 0.5, 0.5))                       # clamped sum
    assert np.isclose(float(mp.transmittance(p, 1000.0)), 0.5)                 # 2^(-(1/1000) * 1000)
    p["imgs"] = {"saturation": 1, "brightness": 1, "contrast": 1, "tint_amount": 0, "tint_rgb": [0, 0, 0]}
    img = mp.compose(np.array([[[0.0, 0.0, 0.0]]]), np.array([[1000.0]]), p)
    assert np.allclose(img[0, 0], (0.5, 0.25, 0.25))                           # ground*T + haze*(1-T)


def test_image_space():
    im = {"saturation": 0.0, "brightness": 1.0, "contrast": 1.0, "tint_amount": 0.0, "tint_rgb": [0, 0, 0]}
    c = mp.image_space(np.array([1.0, 0.0, 0.0]), im)
    assert np.allclose(c, 0.299)                                               # grey of the luma
    im.update(saturation=1.0, tint_amount=0.5, tint_rgb=[0, 255, 0])
    assert np.allclose(mp.image_space(np.array([1.0, 0.0, 0.0]), im), (0.5, 0.5, 0))
    im.update(tint_amount=0.0, brightness=0.5, contrast=2.0)
    assert np.allclose(mp.image_space(np.array([0.5, 0.5, 0.5]), im), 0.0)    # 0.25 -> 0.5 + (0.25-0.5)*2 -> clamp
