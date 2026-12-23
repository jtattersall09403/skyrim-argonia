import json
import os
import sys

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
