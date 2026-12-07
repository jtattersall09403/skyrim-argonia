"""Script properties read back from a written plugin: the old layout naming a form of ours, a form not held, a form of
the wrong type each fail; the newer layout naming the plugin's own list passes."""
import struct
import zlib

from tools.newworld.world import vmad


def _sub(sig, data):
    return sig + struct.pack("<H", len(data)) + data


def _wstr(s):
    return struct.pack("<H", len(s)) + s.encode()


def _vmad(fmt, fid, ver=None):
    obj = struct.pack("<IhH", fid, -1, 0) if fmt == 1 else struct.pack("<HhI", 0, -1, fid)
    prop = _wstr("CritterTypes") + bytes([1, 1]) + obj + _wstr("fLeashDepth") + bytes([4, 1]) + struct.pack("<f", 500.0)
    return struct.pack("<hhH", ver or (4 if fmt == 1 else 5), fmt, 1) + _wstr("critterspawn") + b"\x00" + struct.pack("<H", 2) + prop


def _rec(sig, fid, subs, compress=False):
    body = b"".join(subs)
    flags = 0
    if compress:
        body, flags = struct.pack("<I", len(body)) + zlib.compress(body), 0x40000
    return sig + struct.pack("<IIIIHH", len(body), flags, fid, 0, 44, 0) + body


def _plugin(tmp_path, spawner_vmad, list_sig=b"FLST"):
    hdr_subs = _sub(b"HEDR", struct.pack("<fII", 1.7, 2, 0x800)) + _sub(b"MAST", b"Skyrim.esm\0") + _sub(b"DATA", bytes(8)) \
        + _sub(b"MAST", b"Update.esm\0") + _sub(b"DATA", bytes(8))
    out = b"TES4" + struct.pack("<IIIIHH", len(hdr_subs), 1, 0, 0, 44, 0) + hdr_subs
    for sig, rec in ((list_sig, _rec(list_sig, 0x02000801, [_sub(b"EDID", b"ANW_CritterList_X\0")])),
                     (b"ACTI", _rec(b"ACTI", 0x02000802, [_sub(b"EDID", b"ANW_CritterSpawn_X\0"), _sub(b"VMAD", spawner_vmad)], True))):
        out += b"GRUP" + struct.pack("<I", 24 + len(rec)) + sig + struct.pack("<iHHHH", 0, 0, 0, 0, 0) + rec
    p = tmp_path / "w.esm"
    p.write_bytes(out)
    return p


def test_the_new_layout_naming_our_own_list_binds(tmp_path):
    n, bad = vmad.faults(_plugin(tmp_path, _vmad(2, 0x02000801)))
    assert n == 1 and bad == []


def test_the_old_layout_naming_a_form_of_ours_fails(tmp_path):
    n, bad = vmad.faults(_plugin(tmp_path, _vmad(1, 0x02000801)))
    assert len(bad) == 1 and "old layout" in bad[0]


def test_the_old_layout_naming_skyrims_form_passes(tmp_path):
    assert vmad.faults(_plugin(tmp_path, _vmad(1, 0x000A914D)))[1] == []


def test_a_form_not_held_or_of_the_wrong_type_fails(tmp_path):
    assert "no record" in vmad.faults(_plugin(tmp_path, _vmad(2, 0x02000999)))[1][0]
    assert "not the FLST" in vmad.faults(_plugin(tmp_path, _vmad(2, 0x02000801), list_sig=b"MISC"))[1][0]
    assert "past the plugin" in vmad.faults(_plugin(tmp_path, _vmad(2, 0x05000801)))[1][0]


def _spawner(rain):
    obj = struct.pack("<HhI", 0, -1, 0x02000801)
    props = [_wstr("CritterTypes") + bytes([1, 1]) + obj]
    if rain is not None:
        props.append(_wstr("bSpawnInPrecipitation") + bytes([5, 1]) + bytes([1 if rain else 0]))
    return struct.pack("<hhH", 5, 2, 1) + _wstr("critterspawn") + b"\x00" + struct.pack("<H", len(props)) + b"".join(props)


def test_a_spawner_of_ours_that_starts_nothing_in_rain_fails(tmp_path):
    assert vmad.rain_faults(_plugin(tmp_path, _spawner(True))) == (1, [])
    for rain in (False, None):
        n, bad = vmad.rain_faults(_plugin(tmp_path, _spawner(rain)))
        assert n == 1 and "in rain" in bad[0]
