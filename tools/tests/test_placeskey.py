"""The LOD's places key moves with what the LOD reads only (ask:narrow-staleness, docs/design/staleness.md)."""
import struct

from tools.newworld.world.placeskey import world_part


def sub(sig, d):
    return sig + struct.pack("<H", len(d)) + d


def rec(sig, fid, body):
    return sig + struct.pack("<IIIII", len(body), 0, fid, 0, 0)[:20] + body


def grup(label, kind, content):
    return b"GRUP" + struct.pack("<I", 24 + len(content)) + label + struct.pack("<iII", kind, 0, 0) + content


def plugin(tmp_path, room=b"a", person=b"Jeel", talk=b"Hello", pos=b"\0" * 24, base=b"rock.nif"):
    stat = grup(b"STAT", 0, rec(b"STAT", 0x800, sub(b"MODL", base)))
    npc = grup(b"NPC_", 0, rec(b"NPC_", 0x801, sub(b"FULL", person)))
    dial = grup(b"DIAL", 0, rec(b"DIAL", 0x802, sub(b"FULL", talk)))
    cell = grup(b"CELL", 0, rec(b"CELL", 0x803, sub(b"EDID", room)) +
                rec(b"REFR", 0x804, sub(b"NAME", struct.pack("<I", 0x800)) + sub(b"DATA", room * 24)))
    wrld = grup(b"WRLD", 0, rec(b"WRLD", 0x805, sub(b"EDID", b"W")) + grup(struct.pack("<I", 0x805), 1,
                rec(b"REFR", 0x806, sub(b"NAME", struct.pack("<I", 0x800)) + sub(b"DATA", pos))))
    p = tmp_path / "p.esp"
    p.write_bytes(rec(b"TES4", 0, sub(b"HEDR", b"x")) + stat + npc + dial + cell + wrld)
    return world_part(p)


def test_a_room_a_person_or_a_talk_line_leaves_the_key(tmp_path):
    k = plugin(tmp_path)
    assert plugin(tmp_path, room=b"b") == k
    assert plugin(tmp_path, person=b"Hoom") == k
    assert plugin(tmp_path, talk=b"Wayfarer") == k


def test_an_outdoor_move_or_a_base_change_moves_the_key(tmp_path):
    k = plugin(tmp_path)
    assert plugin(tmp_path, pos=b"\1" * 24) != k
    assert plugin(tmp_path, base=b"tree.nif") != k
