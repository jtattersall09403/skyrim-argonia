"""The menus' cover picture and the loading fact's placement (tools/newart/menu_cover.py; owner #128, 2026-12-18)."""
import json
import struct
import sys

import numpy as np
import pytest
from PIL import Image

from tools.newart import menu_cover as mc
from tools.ui_theme import flash_still as fs, swf


def _movie(init: bytes) -> bytes:
    frame = swf.rect(0, 25600, 0, 14400) + struct.pack("<HH", 30 << 8, 1)
    tags = [swf.Tag(69, b"\x10\0\0\0"), swf.Tag(59, struct.pack("<H", 5) + init), swf.Tag(1, b""), swf.Tag(0, b"")]
    return swf.Movie(b"FWS", 10, frame, tags).to_bytes()


POOL = b"\x88\x30\x00\x05\x00LoadingTextFader\0Lock\0TR\0BR\0LevelMeterRect\0"


def test_unlock_text_leaves_the_fader_where_the_recipe_puts_it():
    out, found = mc.unlock_text(_movie(POOL))
    assert found and not mc.locked_text(out) and mc.locked_text(_movie(POOL))
    body = swf.read(out).tags[1].data
    assert b"\0--\0" in body and b"\0TR\0" in body and len(body) == len(POOL) + 2


def test_unlock_text_refuses_a_changed_class():
    assert mc.unlock_text(_movie(POOL.replace(b"BR\0", b"BR\0X\0BR\0")))[1] is False
    assert mc.unlock_text(_movie(b"\0nothing\0"))[1] is False


def test_add_cover_puts_the_picture_and_title_under_the_menu():
    pic = Image.new("RGB", (64, 36), (10, 20, 30))
    title = np.zeros((8, 16, 4), "u1")
    m = swf.read(mc.add_cover(_movie(POOL), pic, (0.35, 0.5), title, {"scale": 0.8, "right": 112, "top": 120, "list_up": 0.229}))
    codes = [t.code for t in m.tags]
    assert codes.index(56) < codes.index(1) and codes.count(39) == 2 and codes.count(36) == 2
    exp = next(t for t in m.tags if t.code == 56).data
    assert b"ArgoniaPicture\0" in exp and b"ArgoniaTitle\0" in exp
    shape = next(t for t in m.tags if t.code == 2).data
    assert swf.read_rect(swf.BitReader(shape, 2)) == (0, 64 * 20, 0, 36 * 20)
    assert b"__argoniaFit" in m.tags[codes.index(1) - 1].data and b"visibleRect" in m.tags[codes.index(1) - 1].data


def test_the_picture_is_carried_as_the_game_is_seen_to_draw_it():
    """One 1600 x 900 JPEG tag was never drawn in the game while the lossless title beside it was (#131, 2026-12-27)."""
    pic = Image.fromarray(np.random.default_rng(1).integers(0, 255, (900, 1600, 3), "u1"))
    blob = mc.add_cover(_movie(POOL), pic)
    assert mc.undrawn(blob) == []
    m = swf.read(blob)
    seen = np.zeros((900, 1600), bool)
    maps = {b.char_id: b.rgba for _, b in swf.bitmaps(m)}
    cut = mc.tiles(1600, 900)
    assert len(maps) == len(cut)
    for (x0, y0, x1, y1), rgba in zip(cut, maps.values()):
        assert np.array_equal(rgba[..., :3], np.asarray(pic)[y0:y1, x0:x1]); seen[y0:y1, x0:x1] = True
    assert seen.all()
    m.tags.insert(1, swf.Tag(21, struct.pack("<H", 9) + b"\xff\xd8"))
    m.tags.insert(1, mc.lossless_tag(65500, np.zeros((900, 1600, 4), "u1")))
    assert sorted(mc.undrawn(m.to_bytes())) == [9, 65500]


def test_the_menu_is_fitted_to_the_whole_screen_and_raised_whole():
    code = mc.fit_function((1600, 900), (0.35, 0.5), {"scale": 0.8, "right": 112, "top": 120, "list_up": 0.229, "width": 700}).bytes()
    assert b"skse" not in code and b"MenuHolder" in code


def test_the_title_and_the_list_give_way_to_every_panel_and_come_back():
    """Load's panel lay across the title, half dimmed, and Continue showed through its edge (#131, 2026-12-27)."""
    code = mc.fit_function((1600, 900), (0.35, 0.5), {"scale": 0.8, "right": 112, "top": 120, "list_up": 0.229, "width": 700}).bytes()
    assert ("," + ",".join(mc.PANEL_STATES) + ",").encode() in code and b"MainListHolder" in code
    shut = set(mc.PANEL_STATES)
    # StartMenu's states and the EndAnims of its timeline (startmenu.swf, sprite 371), by where each leads
    for s in ("MainConfirm", "CharacterLoad", "CharacterSelection", "SaveLoad", "SaveLoadConfirm", "DeleteSaveConfirm", "DLC",
              "MarketplaceConfirm", "Login"):
        assert {s, s + "StartAnim"} <= shut
    assert not shut & {"Main", "MainStartAnim", "PressStart", "MainConfirmEndAnim", "CharacterSelectionEndAnim", "DLCEndAnim"}
    assert {"SaveLoadEndAnim", "SaveLoadConfirmEndAnim", "DeleteSaveConfirmEndAnim", "MarketplaceConfirmEndAnim"} <= shut


def test_visible_rect_is_what_show_all_shows():
    assert mc.visible_rect(1920, 1080) == {"x": 0, "y": 0, "width": 1280, "height": 720}
    r = mc.visible_rect(1000, 1000)
    assert r["width"] == 1280 and r["height"] == 1280 and r["y"] == -280
    r = mc.visible_rect(2520, 1080)
    assert r["height"] == 720 and r["x"] == -200


def test_as_fontconfig_maps_faces_and_imports_them():
    html = b'<font face="$ArgoniaLoadingFont">x</font>'
    m = swf.read(_movie(POOL))
    m.tags.insert(1, swf.Tag(37, struct.pack("<H", 9) + html))
    assert mc.as_fontconfig(m, {"$ArgoniaLoadingFont": "IM Fell Double Pica"}) == 1
    assert b'face="IM Fell Double Pica"' in m.tags[1].data
    imp = next(t for t in m.tags if t.code == 71).data
    assert imp.startswith(b"gfxfontlib.swf\0") and b"IM Fell Double Pica\0" in imp


def _exporter(tmp_path, monkeypatch, body: str):
    """A stand-in for Ruffle's exporter: `body` run with the exporter's arguments."""
    exe = tmp_path / "exporter"
    exe.write_text(f"#!{sys.executable}\nimport json, sys, time\n{body}")
    exe.chmod(0o755)
    monkeypatch.setattr(fs, "EXPORTER", exe)
    monkeypatch.setattr(fs, "STAGE_DIR", tmp_path / "stage")


def test_screens_never_hold_two_menus_at_once(tmp_path, monkeypatch):
    log = tmp_path / "runs.jsonl"
    _exporter(tmp_path, monkeypatch, f"""start = time.monotonic()
time.sleep(0.05)
open(sys.argv[2], "wb").write(b"png")
print("argonia: driven argonia: captured", file=sys.stderr)
movies = [a for a in sys.argv[1:] if a.endswith(".swf")]
open({str(log)!r}, "a").write(json.dumps([start, time.monotonic(), movies]) + "\\n")
""")
    from tools.places.assets import resolve
    monkeypatch.setattr(resolve, "default", lambda: type("R", (), {"read": lambda s, p: _movie(POOL)})())
    monkeypatch.setattr(mc, "render_fonts", lambda *a: _write(tmp_path / "lib.swf", _movie(POOL)))
    monkeypatch.setattr(mc, "library_faces", lambda *a: (set(), set()))
    monkeypatch.setattr(mc, "fontconfig_maps", lambda *a: {})
    monkeypatch.setattr(mc, "translation_table", lambda: {})
    shapes = mc.SHAPES[:2]
    made = mc.render_screens(tmp_path / "menus", tmp_path / "out", shapes=shapes)
    runs = sorted(json.loads(ln) for ln in log.read_text().splitlines())
    assert len(made) == len(runs) == len(mc.SCREENS) * len(shapes)
    together = [r[2] for r in runs if len(r[2]) != 1]
    assert not together, f"menus held by one exporter run: {together}"
    overlap = [(a[2], b[2]) for a, b in zip(runs, runs[1:]) if b[0] < a[1]]
    assert not overlap, f"menus drawn at once: {overlap}"


def test_a_still_that_takes_the_machine_is_stopped_and_named(tmp_path, monkeypatch):
    _exporter(tmp_path, monkeypatch, """try:
    held = bytearray(fs_cap + 1)
except MemoryError:
    sys.exit("memory allocation failed")
""".replace("fs_cap", str(fs.EXPORTER_BYTES)))
    _write(tmp_path / "messagebox.swf", _movie(POOL))
    _write(tmp_path / "lib.swf", b"")
    with pytest.raises(RuntimeError, match="messagebox.swf.*stopped"):
        mc.draw(tmp_path / "messagebox.swf", tmp_path / "s.png", mc.Asm(), 320, 180, False, tmp_path / "lib.swf")
    assert fs.EXPORTER_BYTES < 1_500_000_000


def _write(f, raw):
    f.write_bytes(raw)
    return f
