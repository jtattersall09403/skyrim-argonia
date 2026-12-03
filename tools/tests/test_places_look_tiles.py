"""`look tiles <image>`: six enlarged tiles, nine more for a wide image, the caption strip kept out."""
import json

from PIL import Image

from tools.places.look import tiles


def test_a_studio_still_gives_six_enlarged_overlapping_tiles(tmp_path):
    img = tmp_path / "s.png"
    Image.new("RGB", (1200, 800), "red").save(img)
    r = tiles.cut(img)
    assert len(r["tiles"]) == 6 and r["caption_strip_px"] == 0
    bx = tiles.boxes(1200, 800, 3, 2)
    assert bx[0][2] - bx[1][0] == tiles.OVERLAP and bx[0][3] - bx[3][1] == tiles.OVERLAP
    assert bx[2][2] == 1200 and bx[5][3] == 800
    assert Image.open(r["tiles"][0]).size == ((bx[0][2] - bx[0][0]) * 3, (bx[0][3] - bx[0][1]) * 3)


def test_an_ingame_still_keeps_its_caption_strip_out_and_a_wide_one_gets_nine_more(tmp_path):
    img = tmp_path / "g.jpg"
    Image.new("RGB", (1700, 760), "blue").save(img)
    img.with_suffix(".json").write_text(json.dumps({"caption": "at 1,2,3", "reads": "music x"}))
    r = tiles.cut(img)
    assert r["caption_strip_px"] == 40 and r["caption"] == "at 1,2,3\nmusic x"
    assert len(r["tiles"]) == 15
    bx = tiles.boxes(1700, 720, 3, 2)
    assert bx[5][3] == 720   # the grid ends where the picture does, the strip left out
    assert Image.open(tmp_path / "g-tiles" / "t-r2c3.png").height == (bx[5][3] - bx[5][1]) * 3
