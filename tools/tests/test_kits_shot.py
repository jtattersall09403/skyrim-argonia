"""The kit's quick picture (tools/kits/shot.py)."""
import numpy as np


def test_a_texture_kept_in_bytes_gives_the_same_colours():
    """The largest copy stays in its file's bytes (a view of Gideon held 767 MB of textures as numbers, 2026-12-25): what is
    read from it is what the whole picture as numbers gave, to the bit."""
    from tools.kits.shot import sample
    rng = np.random.default_rng(1)
    whole = rng.integers(0, 256, (16, 8, 3), np.uint8)
    half = rng.random((8, 4, 3)).astype("f4")
    uv, level = rng.random((500, 2)).astype("f4") * 3 - 1, rng.random(500) * 1.4
    got = sample([whole, half], uv, level)
    assert got.dtype == np.float32
    assert (got == sample([np.asarray(whole, "f4") / 255, half], uv, level)).all()
