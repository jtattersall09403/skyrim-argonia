"""A still cut into six enlarged, overlapping tiles beside it (tools/ingame/tiles.py)."""
from PIL import Image

from tools.ingame import tiles


def test_six_tiles_overlap_and_enlarge(tmp_path):
    p = tmp_path / "001-look.jpg"
    Image.new("RGB", (1280, 776), (90, 60, 30)).save(p)
    got = tiles.tiles(p, note="TEST CHANGES IN THIS STILL")
    assert [g.name for g in got] == [f"001-look-t{i}.jpg" for i in range(1, 7)]
    b = tiles.boxes(1280, 720)
    assert b[0] == (0, 0, 466, 400) and b[1][0] == 386   # neighbours share 80 px across a seam
    assert Image.open(got[0]).size == (466 * 3, 400 * 3)
    assert Image.open(p).getpixel((300, 10))[0] == 0   # the note's band burnt onto the still
