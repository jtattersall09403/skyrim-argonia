"""The scenes' and quests' keys hold what they read of Argonia.esp (tools/questform/argonia_view.py), never its bytes:
2026-12-15, a change of the plugin header's author line alone (plugin/Argonia/RecordData.yaml) rebuilt 74 scenes and
every quest."""
import struct
from pathlib import Path

from tools.questform import argonia_view

DEPLOY = Path(__file__).resolve().parents[2] / "infra/gpu-box/places_deploy.sh"


def _sub(sig: str, data: bytes) -> bytes:
    return sig.encode() + struct.pack("<H", len(data)) + data


def _rec(sig: str, fid: int, subs: bytes) -> bytes:
    return sig.encode() + struct.pack("<IIIIHH", len(subs), 0, fid, 0, 44, 0) + subs


def _grup(label: bytes, body: bytes) -> bytes:
    return b"GRUP" + struct.pack("<I", 24 + len(body)) + label + struct.pack("<iII", 0, 0, 0) + body


def _plugin(path: Path, author: bytes = b"us", count: int = 3, masters=(b"Skyrim.esm",), spell: bytes = b"Flare",
            screen: bytes = b"A fact about the marsh") -> Path:
    hdr = _rec("TES4", 0, _sub("HEDR", struct.pack("<fiI", 1.7, count, 0x800)) + _sub("CNAM", author + b"\0")
               + b"".join(_sub("MAST", m + b"\0") + _sub("DATA", bytes(8)) for m in masters))
    body = _grup(b"SPEL", _rec("SPEL", 0x01000800, _sub("EDID", b"ARG_Spell\0") + _sub("FULL", spell + b"\0"))) \
        + _grup(b"LSCR", _rec("LSCR", 0x01000801, _sub("EDID", b"ARG_Load\0") + _sub("DESC", screen + b"\0")))
    path.write_bytes(hdr + body)
    return path


def test_the_header_and_the_loading_screens_never_move_the_view_and_a_record_or_a_master_does(tmp_path):
    base = argonia_view.digest(_plugin(tmp_path / "a.esp"))
    assert argonia_view.digest(_plugin(tmp_path / "b.esp", author=b"The Elder Scrolls Argonia", count=9)) == base
    assert argonia_view.digest(_plugin(tmp_path / "c.esp", screen=b"Another fact")) == base
    assert argonia_view.digest(_plugin(tmp_path / "d.esp", spell=b"Flare II")) != base
    assert argonia_view.digest(_plugin(tmp_path / "e.esp", masters=(b"Skyrim.esm", b"Update.esm"))) != base


def test_the_scenes_and_the_quests_are_keyed_by_the_view_never_by_the_plugins_bytes():
    s = DEPLOY.read_text()
    for fn in ("scenes_in()", "quests_in()"):
        body = s[s.index(fn):s.index("\n", s.index(fn))]
        assert '"$(argonia_view)"' in body and '"$argonia"' not in body, fn
