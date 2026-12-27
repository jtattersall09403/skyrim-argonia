"""tools/savecarry ess, espids and update_check, on files made here: a save, a plugin and a saves folder."""
from __future__ import annotations

import json
import struct
import zlib

from tools.savecarry import espids, ess, update_check


def ws(s: str) -> bytes:
    return struct.pack("<H", len(s)) + s.encode()


def make_save(path, plugins, fids, refs):
    """A save as the reader measures them: header, a 1x1 screenshot, an uncompressed body with the plugins, the
    location table, the form id array and change forms of `refs` (RefIDs, type 0 = a place in `fids`, the first 1)."""
    head = struct.pack("<II", 12, 7) + ws("Seeks-Far") + struct.pack("<I", 5) + ws("Argonia") + ws("002.37.27") \
        + ws("ArgonianRace") + struct.pack("<Hff", 0, 1.0, 2.0) + b"\0" * 8 + struct.pack("<II", 1, 1) \
        + struct.pack("<H", 0)
    pre_head = b"TESV_SAVEGAME" + struct.pack("<I", len(head)) + head + b"\0" * 4
    pre = len(pre_head)
    info = bytes([len(plugins)]) + b"".join(ws(p) for p in plugins) + struct.pack("<H", 0)
    body = bytes([78]) + struct.pack("<I", len(info)) + info
    loc_at = len(body)
    body += b"\0" * 40 + b"\0" * 60
    cf_at = len(body)
    for r in refs:
        body += bytes([r >> 16 & 255, r >> 8 & 255, r & 255]) + struct.pack("<I", 0) + bytes([0, 1]) + bytes([2, 0]) + b"xy"
    cf_end = len(body)
    fa_at = len(body)
    body += struct.pack("<I", len(fids)) + struct.pack(f"<{len(fids)}I", *fids)
    loc = struct.pack("<10I", pre + fa_at, 0, 0, 0, pre + cf_at, pre + cf_end, 0, 0, 0, len(refs))
    body = body[:loc_at] + loc + body[loc_at + 40:]
    path.write_bytes(pre_head + struct.pack("<II", len(body), len(body)) + body)


def test_save_header_and_changed_forms(tmp_path):
    f = tmp_path / "Save1_x_20261213164328_5_1.ess"
    make_save(f, ["Skyrim.esm", "ArgoniaQuests.esp"], [0x018001A1, 0x00012EB7], [1, 2, 0x400005])
    h = ess.read(f)
    assert (h["name"], h["level"], h["race"], h["plugins"]) == ("Seeks-Far", 5, "ArgonianRace", ["Skyrim.esm", "ArgoniaQuests.esp"])
    held = ess.changed_forms(f)
    assert held == {"ArgoniaQuests.esp": {0x8001A1}, "Skyrim.esm": {0x012EB7, 0x5}}


def test_lz4_block_literals_and_overlapping_match():
    assert ess.lz4_block(bytes([0x50]) + b"hello", 5) == b"hello"
    assert ess.lz4_block(bytes([0x32]) + b"abc" + b"\x03\x00" + bytes([0x00]), 9) == b"abcabcabc"


def rec(typ: bytes, fid: int, edid: str = "", compress=False) -> bytes:
    data = b"EDID" + struct.pack("<H", len(edid) + 1) + edid.encode() + b"\0" if edid else b"DATA\x00\x00"
    flags = 0
    if compress:
        data, flags = struct.pack("<I", len(data)) + zlib.compress(data), 0x40000
    return typ + struct.pack("<IIIII", len(data), flags, fid, 0, 0) + data


def make_esp(path, recs):
    tes4 = b"TES4" + struct.pack("<IIIII", 10, 0, 0, 0, 0) + b"MAST\x04\x00ab\0\0"
    inner = b"".join(recs)
    path.write_bytes(tes4 + b"GRUP" + struct.pack("<I", 24 + len(inner)) + b"QUST" + b"\0" * 12 + inner)


def test_esp_records_and_diff(tmp_path):
    a, b = tmp_path / "a.esp", tmp_path / "b.esp"
    make_esp(a, [rec(b"QUST", 0x01000800, "Q1"), rec(b"REFR", 0x01000801), rec(b"QUST", 0x00000005, "Over")])
    make_esp(b, [rec(b"QUST", 0x01000900, "Q1", compress=True), rec(b"DOOR", 0x01000801)])
    ra, rb = espids.records(a), espids.records(b)
    assert ra == {0x800: ("QUST", "Q1"), 0x801: ("REFR", "")}   # the master's record overridden is not ours
    d = espids.diff(ra, rb)
    assert any(x.startswith("moved  QUST Q1") for x in d) and any(x.startswith("reused 0x000801") for x in d)
    assert espids.held_gone({0x800, 0x801}, rb) == [0x800]


def test_newest_leaves_the_machines_saves():
    names = ["Save3_a_20261212000000_5_1.ess", "Autosave1_b_20261213164328_5_1.ess", "ArgoniaWalk_c_20261214000000_5_1.ess",
             "Autosave1_b_20261213164328_5_1.skse"]
    assert update_check.newest(names) == "Autosave1_b_20261213164328_5_1.ess"


def test_update_check_copies_never_writes_and_lists_gone(tmp_path):
    saves, seal = tmp_path / "Saves", tmp_path / "seal"
    saves.mkdir()
    seal.mkdir()
    name = "Autosave1_00_20261213164328_5_1"
    make_save(saves / f"{name}.ess", ["Skyrim.esm", "ArgoniaQuests.esp"], [0x018001A1, 0x01000800], [1, 2])
    (saves / f"{name}.skse").write_bytes(b"co")
    before = {p.name: p.read_bytes() for p in saves.iterdir()}
    make_esp(seal / "ArgoniaQuests.esp", [rec(b"QUST", 0x01000800, "Q1")])
    rc = update_check.main(["--seal", str(seal), "--from", str(saves), "--to", str(tmp_path / "carry")])
    assert rc == 0
    assert {p.name: p.read_bytes() for p in saves.iterdir()} == before
    assert (tmp_path / "carry/saves" / f"{name}.skse").read_bytes() == b"co"
    rep = json.loads((tmp_path / "carry/latest.json").read_text())
    assert rep["plugins"]["ArgoniaQuests.esp"] == {"held": 2, "checked": True, "gone": ["8001A1"]}



def test_update_script_runs_the_check_and_never_stops_on_it():
    from pathlib import Path
    sh = (Path(__file__).resolve().parents[2] / "tooling/update_play_machine.sh").read_text()
    line = next(x for x in sh.splitlines() if "tools.savecarry.update_check" in x)
    assert "finish" not in line and "fail" not in line
