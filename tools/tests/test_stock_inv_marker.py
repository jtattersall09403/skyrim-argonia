"""A weapon we sell whose mesh has no inventory marker and whose drawn shapes are all turned half round shows in the
inventory and barter menus as a small dark speck (the Argonian Sword, helstrom F136): tools/places/stock/ground.py
`inv_defect` finds it, the stock check fails it unless newworld/sources/own/still_models.json "inv" marks it, and
tools/newart/still.py `marked` gives the copy the marker. Tiny synthetic meshes; no mod file is read."""
import json
import struct

import pytest

from tools.newart import still
from tools.places.stock import ground

ID = [1, 0, 0, 0, 1, 0, 0, 0, 1]
TURNED = [-1, 0, 0, 0, 1, 0, 0, 0, -1]          # half round about Y, the sword's long axis


def _nif(*shapes):
    """A NIF 20.2.0.7 with a BSFadeNode root and one BSTriShape per (rotation, hidden)."""
    head = b"Gamebryo File Format, Version 20.2.0.7\n" + struct.pack("<IBII", 0x14020007, 1, 12, 0) \
        + struct.pack("<I", 100) + b"\x01\x00" * 3
    strings = [b"Root", b"BSX"]
    root = struct.pack("<iIiI", 0, 0, -1, 0xE) + bytes(12) + struct.pack("<9ff", *ID, 1.0)
    root += struct.pack("<iI", -1, len(shapes)) + struct.pack(f"<{len(shapes)}i", *range(1, len(shapes) + 1)) + bytes(4)
    blocks = [bytearray(root)]
    for rot, hidden in shapes:
        blocks.append(bytearray(struct.pack("<iIiI", 1, 0, -1, 0xE | hidden) + bytes(12)
                                + struct.pack("<9ff", *rot, 1.0) + bytes(40)))
    return still._join(head, ["BSFadeNode", "BSTriShape"], [0] + [1] * len(shapes), strings, struct.pack("<I", 0),
                       blocks, struct.pack("<Ii", 1, 0))


def test_a_turned_shape_with_no_marker_is_a_speck():
    assert ground.inv_defect(_nif((TURNED, 0)))


def test_an_upright_shape_or_a_hidden_turned_one_is_not():
    assert ground.inv_defect(_nif((ID, 0))) is None
    assert ground.inv_defect(_nif((ID, 0), (TURNED, 1))) is None


def test_the_marked_copy_carries_the_iron_swords_marker_and_passes():
    held = _nif((TURNED, 0))
    copy = still.marked(held, [4712, 6283, 0, 1.2])
    m = still.marker_of(copy)
    assert m[:3] == (4712, 6283, 0) and abs(m[3] - 1.2) < 1e-6
    assert ground.inv_defect(copy) is None
    assert still.marked(copy, [1, 2, 3, 4.0]) == copy          # marking twice is the same
    assert still._blocks(copy)[5][1:-1] == still._blocks(held)[5][1:]   # every shape kept byte for byte


def test_the_argonian_sword_is_marked():
    assert still.marks()["shadowscale/shadowsword.nif"][:3] == [4712, 6283, 0]


@pytest.fixture
def cat(tmp_path, monkeypatch):
    p = tmp_path / "bases.jsonl"
    rows = [{"key": "Black Marsh North.esp:03E3F9", "edid": "ArgonianSword", "type": "WEAP", "name": "Argonian Sword",
             "model": "shadowscale/shadowsword.nif"}]
    p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    monkeypatch.setattr(ground, "CATALOGUE", p)
    ground.catalogue.cache_clear()
    yield p
    ground.catalogue.cache_clear()


def test_the_stock_check_fails_an_unmarked_speck_and_passes_the_marked_sword(cat, monkeypatch):
    read = lambda m: _nif((TURNED, 0))  # noqa: E731
    got = [b for b in ground.faults("helstrom", exists=lambda m: True, read=read) if "03E3F9" in b]
    assert got == []                                            # marked in still_models.json "inv"
    monkeypatch.setattr(still, "marks", lambda: {})
    got = [b for b in ground.faults("helstrom", exists=lambda m: True, read=read) if "03E3F9" in b]
    assert len(got) == 1 and "inventory speck" in got[0] and "ArgonianSword" in got[0] and "shadowsword.nif" in got[0]
