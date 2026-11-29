"""A source worldspace's land, without game files: the VHGT decode."""
import struct

import numpy as np

from tools.newworld import source_land


def test_vhgt_decode():
    d = np.zeros((33, 33), np.int8)
    d[0, 0], d[1, 0], d[0, 1] = 2, 1, 3          # column 0 runs north from the offset; each row runs east
    h = source_land.vhgt(struct.pack("<f", 10.0) + d.tobytes() + b"\0\0\0")
    assert h[0, 0] == (10 + 2) * 8 and h[1, 0] == (10 + 3) * 8 and h[0, 1] == (10 + 2 + 3) * 8 and h[0, 32] == h[0, 1]
