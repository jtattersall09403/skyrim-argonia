import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import gallery  # noqa: E402


def _drop(root, lane, name, at):
    d = root / lane
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_bytes(b"\xff\xd8x")
    with open(d / "captions.jsonl", "a") as fh:
        fh.write(json.dumps({"file": name, "at": at, "title": "T<" + name, "note": "n"}) + "\n")


def test_build_newest_first_and_only_new(tmp_path):
    root, out = tmp_path / "g", tmp_path / "out"
    _drop(root, "kits", "a.jpg", "2026-12-23T10:00Z")
    _drop(root, "rooms", "b.jpg", "2026-12-23T11:00Z")
    rows = gallery.build(str(out), str(root))
    assert [r["as"] for r in rows] == ["index.html", "img/rooms/b.jpg", "img/kits/a.jpg"]
    text = (out / "index.html").read_text()
    assert text.index("b.jpg") < text.index("a.jpg") and "T&lt;a.jpg" in text and "http" not in text
    _drop(root, "kits", "c.jpg", "2026-12-23T12:00Z")
    rows = gallery.build(str(out), str(root))
    assert [r["as"] for r in rows] == ["index.html", "img/kits/c.jpg"]
    assert len(gallery.build(str(out), str(root), all_=True)) == 4


def test_search_description_follows_the_title(tmp_path):
    gallery.build(str(tmp_path / "out"), str(tmp_path / "none"))
    text = (tmp_path / "out" / "index.html").read_text()
    assert '</title>\n<meta name="claude:search" content="' + gallery.SEARCH + '">' in text
    assert len(gallery.SEARCH) < 600 and 2 <= gallery.SEARCH.count(".") <= 4


def test_bad_caption_lines_are_skipped_and_said(tmp_path, capsys):
    root = tmp_path / "g"
    _drop(root, "kits", "a.jpg", "2026-12-23T10:00Z")
    with open(root / "kits" / "captions.jsonl", "a") as fh:
        fh.write('{"file": "a.jpg", \n[1]\n{"file": "gone.jpg"}\n{"title": "no file"}\n')
    _drop(root, "kits", "b.jpg", "not a time")
    assert gallery.main(["build", "--root", str(root), "--out", str(tmp_path / "out")]) == 0
    said = capsys.readouterr()
    assert [r["as"] for r in json.loads(said.out)] == ["index.html", "img/kits/a.jpg", "img/kits/b.jpg"]
    assert [f"captions.jsonl:{n}:" in said.err for n in range(1, 7)] == [False, True, True, True, True, False]


def test_newest_first_across_lanes_whatever_the_time_format(tmp_path):
    root = tmp_path / "g"
    _drop(root, "kits", "a.jpg", "2026-12-23T10:00:30Z")
    _drop(root, "rooms", "b.jpg", "2026-12-23 11:00")
    _drop(root, "places", "c.jpg", "2026-12-23T12:30+02:00")
    assert [r["file"] for r in gallery.collect(str(root))] == ["b.jpg", "c.jpg", "a.jpg"]


def _png(path, look=None):
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo
    info = PngInfo()
    if look:
        info.add_text("argonia-look", look)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (8, 8)).save(path, pnginfo=info)
    return str(path)


def test_add_refuses_a_stamped_look_still_with_the_clean_command(tmp_path, capsys):
    root = tmp_path / "g"
    for still in (_png(tmp_path / "a.png", "stamped"), _png(tmp_path / "out/places/look/main/old.png")):
        assert gallery.main(["add", "kits", still, "--title", "t", "--note", "n", "--root", str(root)]) == 1
        assert "--clean" in capsys.readouterr().err
    assert not root.exists()


def test_add_takes_a_clean_look_still_and_a_still_from_elsewhere(tmp_path):
    root = str(tmp_path / "g")
    for still in (_png(tmp_path / "out/places/look/main/c.png", "clean"), _png(tmp_path / "render.png")):
        assert gallery.add("kits", still, "t", "n", root).endswith(".jpg")
    assert sorted(r["file"] for r in gallery.collect(root)) == ["c.jpg", "render.jpg"]


def test_build_leaves_out_a_stamped_still_dropped_by_hand(tmp_path):
    root = tmp_path / "g"
    _drop(root, "kits", "a.jpg", "2026-12-23T10:00Z")
    _png(root / "kits" / "a.jpg".replace("jpg", "png"), "stamped")
    with open(root / "kits" / "captions.jsonl", "a") as fh:
        fh.write(json.dumps({"file": "a.png"}) + "\n")
    assert [r["file"] for r in gallery.collect(str(root))] == ["a.jpg"]


def test_a_kits_own_render_of_a_room_is_refused_and_one_piece_alone_is_not(tmp_path):
    shot = tmp_path / "hut.jpg"
    shot.write_bytes(b"\xff\xd8\xff\xe0 Blender:Date:2026/12/24 \xff\xd9")
    root = tmp_path / "g"
    with pytest.raises(ValueError, match="bare"):
        gallery.add("coldbrine", str(shot), "The hut", "x", str(root))
    gallery.add("coldbrine", str(shot), "The thatch", "x", str(root), piece=True)
    dropped = root / "coldbrine" / "yard.jpg"
    dropped.write_bytes(shot.read_bytes())
    with open(root / "coldbrine" / "captions.jsonl", "a") as fh:      # put in by hand, past `add`
        fh.write(json.dumps({"file": "yard.jpg", "at": "2026-12-26T00:00:00Z", "title": "t", "note": "n"}) + "\n")
        fh.write(json.dumps({"file": "yard.jpg", "at": "2026-12-20T00:00:00Z", "title": "before", "note": "n"}) + "\n")
    assert sorted(i["title"] for i in gallery.collect(str(root))) == ["The thatch", "before"]
