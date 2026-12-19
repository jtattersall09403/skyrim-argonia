import struct

from tools.newart import loading_check as lc


def _rec(fid: int, edid: str, conds: list[int]) -> bytes:
    sub = lambda t, v: t + struct.pack("<H", len(v)) + v
    d = sub(b"EDID", edid.encode() + b"\0") + b"".join(sub(b"CTDA", bytes([f]) + bytes(31)) for f in conds)
    return b"LSCR" + struct.pack("<IIIII", len(d), 0, fid, 0, 0) + d


def _esp(*recs: bytes) -> bytes:
    body = b"".join(recs)
    grup = b"GRUP" + struct.pack("<I", 24 + len(body)) + b"LSCR" + bytes(12) + body
    return b"TES4" + struct.pack("<I", 0) + bytes(16) + grup


def test_or_before_never_fails():
    assert lc.faults(_esp(_rec(0x6469B, "CrimeAutoAttack", [1, 0])))


def test_never_alone_and_ours_pass():
    assert lc.faults(_esp(_rec(0x6469B, "CrimeAutoAttack", [0]), _rec(0x5000800, "ARG_Load_x", [1, 0]))) == []
    assert lc.faults(_esp(_rec(0x5000801, "ARG_Load_y", [0, 1])))
