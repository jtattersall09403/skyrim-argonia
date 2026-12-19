"""The placement check's key (tools/questform/placecheck_key.py) moves for what placecheck reads and for nothing else: a
line of talk changed reuses its last verdict; a placed thing moved, a near thing of the places moved, or another
plugin of the load order changed runs it again."""
import struct
from pathlib import Path

from tools.questform import placecheck_key
from tools.tests.test_places_view_keys import _grup, _placed, _plugin, _rec, _sub


def _quests(path: Path, x: float = 30.0, line: bytes = b"hello") -> Path:
    hdr = _rec("TES4", 0, _sub("HEDR", struct.pack("<fiI", 1.7, 1, 0x800)) + _sub("MAST", b"ArgoniaNWPlaces.esp\0"))
    talk = _grup(b"DIAL", 0, _rec("DIAL", 0x01000010, _sub("FULL", line + b"\0")))
    cells = _grup(b"CELL", 0, _grup(struct.pack("<I", 0x00000900), 9, _placed("REFR", 0x01000001, 0x00000800, x)))
    path.write_bytes(hdr + talk + cells)
    return path


def test_the_key_moves_only_for_what_placecheck_reads(tmp_path):
    d = tmp_path / "a"
    d.mkdir()
    places = _plugin(d / "ArgoniaNWPlaces.esp")
    other = d / "Other.esp"
    other.write_bytes(b"one")
    q = _quests(d / "ArgoniaQuests.esp")
    order = [other, places, q]
    base = placecheck_key.key(q, "tool-1", order)
    assert placecheck_key.key(_quests(q, line=b"howdy"), "tool-1", order) == base   # talk
    _quests(q)
    _plugin(places, far_x=60000.0)
    assert placecheck_key.key(q, "tool-1", order) == base                            # far in the places
    _plugin(places, near_x=99.0)
    assert placecheck_key.key(q, "tool-1", order) != base                            # near a placement
    _plugin(places)
    assert placecheck_key.key(_quests(q, x=31.0), "tool-1", order) != base            # a placed thing
    _quests(q)
    assert placecheck_key.key(q, "tool-2", order) != base                            # the tool
    other.write_bytes(b"two")
    assert placecheck_key.key(q, "tool-1", order) != base                            # another plugin
