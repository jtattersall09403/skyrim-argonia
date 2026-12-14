"""The scenes' and quests' keys hold what they read of the places plugin (tools/questform/places_view.py): a change
to a record either reads moves the key; a change to a placed thing far from their own placements does not.

2026-12-14: the view once printed nothing (a variable read before it was set), so the scenes' key held no part of the
places plugin and a place change skipped the scenes wrongly."""
import struct
from pathlib import Path

from tools.questform import places_view

DEPLOY = Path(__file__).resolve().parents[2] / "infra/gpu-box/places_deploy.sh"


def _sub(sig: str, data: bytes) -> bytes:
    return sig.encode() + struct.pack("<H", len(data)) + data


def _rec(sig: str, fid: int, subs: bytes) -> bytes:
    return sig.encode() + struct.pack("<IIIIHH", len(subs), 0, fid, 0, 44, 0) + subs


def _grup(label: bytes, gtype: int, body: bytes) -> bytes:
    return b"GRUP" + struct.pack("<I", 24 + len(body)) + label + struct.pack("<iII", gtype, 0, 0) + body


def _cell(fid: int, grid: tuple[int, int], placed: bytes) -> bytes:
    return _rec("CELL", fid, _sub("XCLC", struct.pack("<2iI", *grid, 0))) + _grup(struct.pack("<I", fid), 9, placed)


def _placed(sig: str, fid: int, base: int, x: float) -> bytes:
    return _rec(sig, fid, _sub("NAME", struct.pack("<I", base)) + _sub("DATA", struct.pack("<6f", x, 10.0, 0, 0, 0, 0)))


def _plugin(path: Path, stat_model: bytes = b"a.nif", actor_x: float = 10.0, near_x: float = 20.0,
            far_x: float = 50000.0) -> Path:
    hdr = _rec("TES4", 0, _sub("HEDR", struct.pack("<fiI", 1.7, 3, 0x800)))
    stat = _grup(b"STAT", 0, _rec("STAT", 0x01000800, _sub("MODL", stat_model)))
    cells = _grup(b"CELL", 0,
                  _cell(0x01000900, (0, 0), _placed("REFR", 0x01000901, 0x01000800, near_x)
                        + _placed("ACHR", 0x01000902, 0x01000800, actor_x))
                  + _cell(0x01000A00, (12, 0), _placed("REFR", 0x01000A01, 0x01000800, far_x)))
    path.write_bytes(hdr + stat + cells)
    return path


def _built(path: Path) -> Path:
    """A scenes or quests plugin placing one thing in the first cell (grid 0, 0)."""
    hdr = _rec("TES4", 0, _sub("HEDR", struct.pack("<fiI", 1.7, 1, 0x800)) + _sub("MAST", b"places.esp\0"))
    path.write_bytes(hdr + _grup(b"CELL", 0, _grup(struct.pack("<I", 0x00000900), 9,
                                                   _placed("REFR", 0x01000001, 0x00000800, 30.0))))
    return path


def test_a_record_the_scenes_or_quests_read_moves_the_view(tmp_path):
    built = [_built(tmp_path / "ArgoniaScenes.esp"), _built(tmp_path / "ArgoniaQuests.esp")]
    for plugins in (built[:1], built[1:]):   # the scenes' key, then the quests'
        base = places_view.digest(_plugin(tmp_path / "a.esp"), plugins)
        assert places_view.digest(_plugin(tmp_path / "b.esp", stat_model=b"b.nif"), plugins) != base   # a form
        assert places_view.digest(_plugin(tmp_path / "c.esp", actor_x=99.0), plugins) != base   # where a person stands
        assert places_view.digest(_plugin(tmp_path / "d.esp", near_x=99.0), plugins) != base   # round a placement
        assert places_view.digest(_plugin(tmp_path / "e.esp", far_x=60000.0), plugins) == base   # far: read by neither


def test_the_scenes_and_quests_keys_both_hold_the_view():
    src = DEPLOY.read_text()
    for step in ("scenes_in() {", "quests_in() {"):
        body = src[src.index(step):src.index("}", src.index(step))]
        assert '"$(view)"' in body, step
