"""No set of game files is made while a placed thing a form list of ours names lacks the persistent flag (2026-12-26:
the settings page's lists named world map markers without it, and every new game crashed)."""
import struct
from pathlib import Path

from tools.places import placed_links as PL

ROOT = Path(__file__).resolve().parents[2]


def _sub(sig, data):
    return sig + struct.pack("<H", len(data)) + data


def _rec(sig, fid, subs, flags=0):
    return sig + struct.pack("<IIIIHH", len(subs), flags, fid, 0, 44, 0) + subs


def _grup(label, kind, body):
    return b"GRUP" + struct.pack("<I4sIII", 24 + len(body), label, kind, 0, 0) + body


def _plugin(path, masters, groups):
    head = _sub(b"HEDR", struct.pack("<fII", 1.7, 1, 0x800)) + b"".join(
        _sub(b"MAST", m.encode() + b"\0") + _sub(b"DATA", b"\0" * 8) for m in masters)
    path.write_bytes(_rec(b"TES4", 0, head) + b"".join(groups))
    return path


def _marker(flags, fid=0x00FF0009, kind=8):
    return _grup(b"CELL", 0, _grup(b"\0" * 4, kind, _rec(b"REFR", fid, _sub(b"NAME", struct.pack("<I", 0x10)), flags)))


def _set(tmp_path, world_flags, over=None):
    w = _plugin(tmp_path / "World.esm", [], [_marker(world_flags)])
    a = _plugin(tmp_path / "Ours.esp", ["World.esm"], [_grup(b"FLST", 0, _rec(
        b"FLST", 0x01000800, _sub(b"EDID", b"ARG_List\0") + _sub(b"LNAM", struct.pack("<I", 0x00FF0009))))])
    m = _plugin(tmp_path / "Markers.esp", ["World.esm"], [] if over is None else [_marker(over)])
    return [w, a, m]


def test_a_listed_marker_without_the_flag_is_refused(tmp_path):
    n, refs, out = PL.faults(_set(tmp_path, 0))
    assert (n, refs) == (1, 1) and len(out) == 2
    assert "ARG_List names FF0009:world.esm" in out[1]
    assert PL.main([str(p) for p in _set(tmp_path, 0)]) == 1


def test_a_flagged_marker_passes_whether_the_world_file_or_a_later_plugin_flags_it(tmp_path):
    assert PL.faults(_set(tmp_path, 0x400))[2] == []
    assert PL.faults(_set(tmp_path, 0, over=0x400))[2] == []


def test_a_later_plugin_that_drops_the_flag_is_refused(tmp_path):
    assert len(PL.faults(_set(tmp_path, 0x400, over=0))[2]) == 2


def test_a_flagged_reference_in_a_temporary_group_is_refused(tmp_path):
    assert "temporary group" in PL.faults([_plugin(tmp_path / "W.esm", [], [_marker(0x400, kind=9)])])[2][0]


def test_both_ways_to_a_set_run_it_before_the_set_is_made_and_no_switch_skips_it():
    fast = (ROOT / "tooling/fast_places.sh").read_text()
    full = (ROOT / "infra/gpu-box/places_deploy.sh").read_text()
    assert fast.index("tools.places.placed_links") < fast.index('mv "$d.part" "$SEAL_DIR/$key"')
    call = full.index("tools.places.placed_links")
    assert full.index("links-into") < call < full.index('seal_make "$lay_key"')
    line = full[full.rindex("\n", 0, call):full.index("\n", call)]
    assert "bonly" not in line and "skip" not in line


def test_the_marker_writers_set_the_flag():
    src = ROOT / "tools/ArgoniaPlugin"
    assert "MajorRecordFlagsRaw = NewWorldMarkers.Persistent" in (src / "NewWorldMap.cs").read_text()
    assert "MajorRecordFlagsRaw = Persistent" in (src / "NewWorldMarkers.cs").read_text()
