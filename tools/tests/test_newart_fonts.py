"""tools/newart/fonts.py: every text of the game in the one face he chose (docs/design/menus.md, "One face everywhere")."""
import struct

import pytest

from tools.newart import fonts, menus
from tools.ui_theme import swf

FACE = "IM Fell Double Pica"


def _font(fid, name, adv=10240, codes=range(65, 91)):
    return swf.Tag(75, swf.define_font3(fid, name, [swf.Glyph(c, b"\x10\x00", adv, (0, 0, 0, 0)) for c in codes], 15000, 5000, 0), True)


def _field(fid, text, face="$EverywhereMediumFont", size=20, w=100, h=30, flags=0):
    html = f'<p align="left"><font face="{face}" size="{size}" color="#ffffff" letterSpacing="0.000000" kerning="0">{text}</font></p>'.encode()
    d = struct.pack("<H", fid) + swf.rect(0, w * 20, 0, h * 20) + bytes([0x80 | flags, 0x02]) + b"\0" + html + b"\0"
    return swf.Tag(37, d, True)


def _movie(*tags):
    return swf.Movie(b"FWS", 10, swf.rect(0, 25600, 0, 14400) + b"\0\x1e\x01\0", [*tags, swf.Tag(1, b""), swf.Tag(0, b"")]).to_bytes()


def _held(tag):
    return swf.parse_define_font3(tag.data)


def test_a_name_nothing_maps_or_that_shows_another_face_fails():
    fc = menus.spec()["fonts"]
    assert fonts.unmapped(["$EverywhereFont", "$DaedricFont"], fc["maps"] | {"$DaedricFont": "Daedric"}, FACE, fc["kept"]) == []
    assert "nothing maps it" in fonts.unmapped(["$NewModFont"], fc["maps"], FACE, fc["kept"])[0]
    assert "not IM Fell" in fonts.unmapped(["$EverywhereFont"], {"$EverywhereFont": "Futura Condensed"}, FACE, fc["kept"])[0]
    assert fonts.unmapped(["$everywherefont"], fc["maps"], FACE, fc["kept"]) == []          # a book may spell it so


def test_every_mapped_name_is_his_or_kept_with_its_reason():
    fc = menus.spec()["fonts"]
    assert fc["face"] == FACE and set(fc["faces"]) == {FACE}
    for name, face in fc["maps"].items():
        assert face == FACE or fc["kept"].get(name), name
    assert all(len(why) > 8 for why in fc["kept"].values())
    assert {"$DialogueFont", "$EverywhereFont", "$EverywhereBoldFont", "$EverywhereMediumFont", "$SkyrimBooks", "$ConsoleFont",
            "$StartMenuFont", "$CClub_Font", "$CClub_Font_Bold", "$ArgoniaLoadingFont"} <= {n for n, f in fc["maps"].items() if f == FACE}


def test_a_face_inside_a_movie_is_exchanged_in_place_and_a_kept_one_left():
    blob = _movie(_font(3, "Futura Condensed"), _font(4, "Daedric"), _field(5, "A", face="Futura Condensed"))
    ours = _held(_font(1, FACE, adv=12000))
    out = fonts.exchange(blob, ours, FACE, ["Daedric"])
    assert fonts.embedded(out) == [(3, FACE, True), (4, "Daedric", True)]
    assert fonts.fields(out)[0]["faces"] == [FACE]
    assert fonts.exchange(out, ours, FACE, ["Daedric"]) == out


def test_letters_are_set_smaller_only_where_the_text_would_leave_its_box():
    ours, old = _held(_font(1, FACE, adv=12000, codes=range(32, 91))), _held(_font(1, "old", adv=8000, codes=range(32, 91)))
    blob = _movie(_field(5, "$LONG"), _field(6, "$SHORT"), _field(7, "x"))
    table, olds = {"$LONG": "ABCDEFGHIJ", "$SHORT": "AB"}, {"$EverywhereMediumFont": old}
    z = fonts.sizes(blob, {}, "a.swf", table, ours, olds)
    assert set(z) == {5}
    f = fonts.fields(fonts.resize(blob, z))[0]
    assert fonts.width(ours, "ABCDEFGHIJ", f["size"]) <= f["w"] and f["size"] >= 15
    assert fonts.sizes(blob, {"widen": {"a.swf": {"5": 40}}}, "a.swf", table, ours, olds) == {}
    assert fonts.fields(fonts.widened(blob, {"5": -40}))[0]["w"] == 136
    row = fonts.sizes(blob, {"same": {"a.swf": [[5, 6]]}}, "a.swf", table, ours, olds)
    assert row[5] == row[6]


def test_a_text_of_one_line_stays_one_line_in_a_tall_box():
    ours, old = _held(_font(1, FACE, adv=12000, codes=range(32, 91))), _held(_font(1, "old", adv=8000, codes=range(32, 91)))
    f = {"size": 20, "spacing": 0, "wraps": True, "w": 96, "h": 60}
    k = fonts.fit(f, "ABCDE FGHIJ", ours, old)
    assert k < 1 and fonts.lines(ours, "ABCDE FGHIJ", 20 * k, 0, 96) == 1


def _own():
    try:
        return fonts.load_order().read("interface\\fontconfig.txt")
    except Exception:
        return None


@pytest.mark.skipif(_own() is None, reason="the game's files are on the build machine")
def test_every_name_the_game_and_its_mods_map_is_in_one_of_the_two_lists():
    fc = menus.spec()["fonts"]
    own = fonts.maps_of(_own().decode("utf-8-sig"))
    assert fonts.unmapped(own, own | fc["maps"], FACE, fc["kept"]) == []


def test_a_book_of_ours_asks_for_no_face_the_game_lacks():
    import re
    import subprocess
    from pathlib import Path
    root = Path(menus.__file__).resolve().parents[2]
    out = subprocess.run(["git", "grep", "-hoiE", r"face *= *\\?['\"][^'\"\\]+", "--", "plugin", "newworld/places", "newworld/story", "story"],
                         cwd=root, capture_output=True, text=True).stdout
    fc = menus.spec()["fonts"]; names = {re.split(r"['\"]", ln)[-1] for ln in out.splitlines()}
    assert fonts.unmapped({n for n in names if n.startswith("$")}, fc["maps"] | dict.fromkeys(fc["kept"], "kept"), FACE, fc["kept"]) == []
