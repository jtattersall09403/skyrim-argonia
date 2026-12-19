"""The deploy checks' keys read only what each check reads of a plugin (tools/places/plugin_parts.py)."""
import struct

from tools.places import plugin_parts as PP


def sub(sig, data):
    return sig + struct.pack("<H", len(data)) + data


def rec(sig, fid, subs, flags=0):
    body = b"".join(subs)
    return sig + struct.pack("<IIIII", len(body), flags, fid, 0, 0) + body


def grup(label, gtype, items):
    body = b"".join(items)
    return b"GRUP" + struct.pack("<I", 24 + len(body)) + label + struct.pack("<iII", gtype, 0, 0) + body


def plugin(tmp_path, ref_pos=(0.0, 0.0, 0.0), marker_pos=(10.0, 0.0, 0.0), vmad=b"\x05\x00\x02\x00\x00\x00",
           quest_flags=b"\x01"):
    head = rec(b"TES4", 0, [sub(b"HEDR", b"\0" * 12), sub(b"MAST", b"Skyrim.esm\0"), sub(b"DATA", b"\0" * 8)])
    pos = lambda p: sub(b"DATA", struct.pack("<6f", *p, 0, 0, 0))
    stat = rec(b"REFR", 0x01000801, [sub(b"NAME", struct.pack("<I", 0x0001F00D)), pos(ref_pos)])
    mark = rec(b"REFR", 0x01000802, [sub(b"NAME", struct.pack("<I", 0x00000034)), pos(marker_pos)])
    cell = rec(b"CELL", 0x01000800, [sub(b"XCLC", b"\0" * 12)])
    world = rec(b"WRLD", 0x0000003C, [sub(b"EDID", b"Tamriel\0")])
    wgrp = grup(b"WRLD", 0, [world, grup(struct.pack("<I", 0x3C), 1, [
        grup(b"\0\0\0\0", 4, [grup(b"\0\0\0\0", 5, [cell, grup(struct.pack("<I", 0x01000800), 6, [
            grup(struct.pack("<I", 0x01000800), 9, [stat, mark])])])])])])
    act = rec(b"ACTI", 0x01000900, [sub(b"EDID", b"A\0"), sub(b"VMAD", vmad)])
    qust = rec(b"QUST", 0x01000901, [sub(b"EDID", b"Q\0"), sub(b"DNAM", quest_flags)])
    p = tmp_path / f"p{hash((ref_pos, marker_pos, vmad, quest_flags)) & 0xFFFF}.esp"
    p.write_bytes(head + grup(b"ACTI", 0, [act]) + grup(b"QUST", 0, [qust]) + wgrp)
    return p


def keys(p):
    return {k: PP.parts(p, k) for k in ("borders", "vmad", "seq")}


def test_a_moved_reference_moves_no_key(tmp_path):
    assert keys(plugin(tmp_path)) == keys(plugin(tmp_path, ref_pos=(500.0, 0.0, 0.0)))


def test_each_check_moves_for_what_it_reads(tmp_path):
    a = keys(plugin(tmp_path))
    b = keys(plugin(tmp_path, marker_pos=(9000.0, 0.0, 0.0)))
    assert a["borders"] != b["borders"] and a["vmad"] == b["vmad"] and a["seq"] == b["seq"]
    c = keys(plugin(tmp_path, vmad=b"\x05\x00\x02\x00\x01\x00"))
    assert a["vmad"] != c["vmad"] and a["borders"] == c["borders"] and a["seq"] == c["seq"]
    d = keys(plugin(tmp_path, quest_flags=b"\x11"))
    assert a["seq"] != d["seq"] and a["borders"] == d["borders"] and a["vmad"] == d["vmad"]
