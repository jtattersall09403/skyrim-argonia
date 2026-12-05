import struct

from tools.places import portals


def sub(n: bytes, v: bytes) -> bytes:
    return n + struct.pack("<H", len(v)) + v


def rec(sig: bytes, fid: int, body: bytes) -> bytes:
    return sig + struct.pack("<IIIHHHH", len(body), 0, fid, 0, 0, 0, 0) + body


def grup(label: int, gt: int, inner: bytes) -> bytes:
    return b"GRUP" + struct.pack("<IIiHHI", 24 + len(inner), label, gt, 0, 0, 0) + inner


def plugin(refs: list[tuple[int, bool]]) -> bytes:
    hdr = sub(b"MAST", b"Skyrim.esm\0") + sub(b"DATA", bytes(8))
    out = b"TES4" + struct.pack("<IIIHHHH", len(hdr), 0, 0, 0, 0, 0, 0) + hdr
    cell = rec(b"CELL", 0x01000800, sub(b"EDID", b"ANP_Hall\0"))
    kids = b"".join(rec(b"REFR", 0x01000900 + i, sub(b"NAME", struct.pack("<I", base))
                        + (sub(b"XPOD", struct.pack("<II", 0x01000A00, 0x01000A01)) if joined else b""))
                    for i, (base, joined) in enumerate(refs))
    return out + grup(0x4C4C4543, 0, cell + grup(0x01000800, 6, grup(0x01000800, 9, kids)))


def test_a_portal_that_joins_no_rooms_fails_and_one_that_joins_two_passes():
    bad = portals.faults(plugin([(0x20, False), (0x20, True), (0x1F, False)]))
    assert len(bad) == 1 and bad[0].startswith("ANP_Hall: portal 01000900")
    assert portals.faults(plugin([(0x20, True)])) == []
