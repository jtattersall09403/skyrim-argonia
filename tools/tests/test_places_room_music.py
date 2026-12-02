import struct

from tools.places import room_music


def sub(n: bytes, v: bytes) -> bytes:
    return n + struct.pack("<H", len(v)) + v


def plugin(cells: list[tuple[str, int | None]]) -> bytes:
    hdr = b"".join(sub(b"MAST", m.encode() + b"\0") + sub(b"DATA", bytes(8))
                   for m in ("Skyrim.esm", "ArgoniaNewWorld.esm"))
    out = b"TES4" + struct.pack("<IIIHHHH", len(hdr), 0, 0, 0, 0, 0, 0) + hdr
    recs = b""
    for i, (edid, mus) in enumerate(cells):
        body = sub(b"EDID", edid.encode() + b"\0") + (sub(b"XCMO", struct.pack("<I", mus)) if mus is not None else b"")
        recs += b"CELL" + struct.pack("<IIIHHHH", len(body), 0, 0x02000800 + i, 0, 0, 0, 0) + body
    return out + b"GRUP" + struct.pack("<I4sIHHI", 24 + len(recs), b"CELL", 0, 0, 0, 0) + recs


def test_a_room_on_a_carried_or_vanilla_type_or_none_fails():
    bad = room_music.faults(plugin([("Ours", 0x01090189), ("Kotm", 0x02001022), ("Vanilla", 0x0002D4C2),
                                    ("None", None), ("x_MerchantChests", None)]))
    assert [b.split(":")[0] for b in bad] == ["Kotm", "Vanilla", "None"]


def test_every_room_on_the_worlds_types_passes():
    assert room_music.faults(plugin([("A", 0x01090189), ("B", 0x010901E0)])) == []
