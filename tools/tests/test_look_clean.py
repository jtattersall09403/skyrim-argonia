"""`look ... --clean`: a still with nothing drawn on it, marked so the owner's gallery takes it."""
import sys
from pathlib import Path

import pytest
from PIL import Image

from tools.places.look import daemon, verbs

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tooling"))
import gallery  # noqa: E402


def test_the_stamp_and_the_clean_mark_are_what_the_gallery_reads(tmp_path):
    clean, stamped = tmp_path / "c.png", tmp_path / "s.png"
    for f in (clean, stamped):
        Image.new("RGB", (400, 200), (10, 90, 30)).save(f)
    daemon.mark(str(clean), daemon.CLEAN)
    daemon.caption(str(stamped), "commit abc123")
    assert Image.open(clean).getcolors() == [(400 * 200, (10, 90, 30))]   # nothing drawn
    assert Image.open(stamped).getpixel((3, 195)) != (10, 90, 30)
    assert gallery.look_refusal(str(clean)) is None
    assert "--clean" in gallery.look_refusal(str(stamped))


def test_clean_is_only_for_one_still_with_nothing_asked_to_be_drawn():
    for verb, args in (("at", ["x"]), ("in", ["room", "view", "door"]), ("in", ["room", "overview", "--arrival", "door"])):
        verbs.check_clean(verb, args)
    for verb, args in (("overview", []), ("at", ["x", "--mesh"]), ("in", ["room", "strip", "x"]), ("in", ["room", "overview"])):
        with pytest.raises(ValueError, match="--clean"):
            verbs.check_clean(verb, args)
