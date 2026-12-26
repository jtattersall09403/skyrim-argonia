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


def with_types(data: bytes, types: list[tuple[int, str]]) -> bytes:
    recs = b"".join(b"MUSC" + struct.pack("<IIIHHHH", len(b), 0, 0x02000000 | i, 0, 0, 0, 0) + b
                    for i, e in types for b in [sub(b"EDID", e.encode() + b"\0")])
    return data + b"GRUP" + struct.pack("<I4sIHHI", 24 + len(recs), b"MUSC", 0, 0, 0, 0) + recs


def test_a_hall_plays_its_type_from_the_world_file_or_from_our_plugin():
    """A type made in our plugin counts for its own place and kind alone; a carried type copied into it never does."""
    data = with_types(plugin([("Hall", 0x02000900), ("Inn", 0x02000901), ("Other", 0x02000900), ("Kotm", 0x02000902), ("Old", 0x010901E3)]),
                      [(0x900, "ANW_MUSHall_a_b"), (0x901, "ANW_MUSTavern_a_b"), (0x902, "KotM_MUSTown")])
    assert [b.split(":")[0] for b in room_music.faults(data)] == ["Kotm"]
    done = {"hall": {"a-b", "c"}, "tavern": {"a-b"}}
    of = {"Hall": ("hall", "a-b"), "Inn": ("tavern", "a-b"), "Other": ("hall", "c"), "Old": ("hall", "c")}
    assert [b.split(":")[0] for b in room_music.kind_faults(data, of, done)] == ["Other"]


def test_the_writers_table_holds_each_places_made_pieces():
    t = room_music.table()
    assert t["hall"]["tsonac"] == ["hall-tsonac-1", "hall-tsonac-2"] and len(t["tavern"]["tsonac"]) == 3
