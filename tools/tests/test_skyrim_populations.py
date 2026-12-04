"""The Skyrim population measurement's pure helpers, on synthetic data (no game files)."""
import struct

from tools.places.skyrim_populations.extract import subs
from tools.places.skyrim_populations.report_data import q, stats


def sub(sig: bytes, data: bytes) -> bytes:
    return sig + struct.pack("<H", len(data)) + data


def test_subs_plain():
    b = sub(b"EDID", b"Abc\0") + sub(b"DATA", b"\x01\x02")
    assert subs(b) == [("EDID", b"Abc\0"), ("DATA", b"\x01\x02")]


def test_subs_xxxx_long_size():
    big = b"x" * 70000
    b = sub(b"XXXX", struct.pack("<I", len(big))) + b"VMAD" + struct.pack("<H", 0) + big + sub(b"EDID", b"z\0")
    out = subs(b)
    assert [s for s, _ in out] == ["VMAD", "EDID"]
    assert out[0][1] == big and out[1][1] == b"z\0"


def test_percentile_and_stats():
    assert q([4], .5) == 4
    assert q([1, 2, 3, 4, 5], .5) == 3
    assert q([1, 2, 3, 4], .25) == 1.75
    s = stats([5, 1, 3, 2, 4])
    assert (s["n"], s["min"], s["med"], s["mean"], s["max"], s["q25"], s["q75"]) == (5, 1, 3, 3, 5, 2, 4)
