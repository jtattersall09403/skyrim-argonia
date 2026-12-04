"""The piece index's signs and banners (tools/places/search/signs.py)."""
from tools.places.search import signs


def test_trade_board_names_its_trade():
    ok, phrase, tags = signs.sign_words({"key": "X:1", "edid": "SignWHBlacksmith01",
                                         "model": "clutter/signage/windhelm/signwhblacksmith01.nif", "source": "skyrim"})
    assert ok and "smith" in tags and "shop" in tags and "smith" in phrase


def test_road_sign_is_a_way_marker_not_a_shop():
    ok, phrase, tags = signs.sign_words({"key": "X:2", "edid": "RoadSignRiverwood01R",
                                         "model": "clutter/signage/roadsigns/roadsignriverwood01r.nif"})
    assert ok and "shop" not in tags and "way marker" in phrase


def test_palette_holds_each_kind_and_the_faction_banners():
    p = signs.palette()
    kinds = {v["kind"] for v in p.values()}
    assert {"faction-banner", "dunmer-shop-banner", "board-sign", "argonian-disc", "argonian-hanging",
            "embroidered-banner"} <= kinds
    disc = p["ArgonianLakeHouse.esl:000010"]
    ok, phrase, tags = signs.sign_words({"key": "ArgonianLakeHouse.esl:000010", "edid": "00GV_WallArt01",
                                         "source": "mud-mother-grove"})
    assert ok and "argonian" in tags and "woven" in tags and disc["shows"] in phrase


def test_a_plain_piece_is_not_a_sign():
    assert signs.sign_words({"key": "X:3", "edid": "TableRoundRustic01", "model": "furniture/table.nif"})[0] is False


def test_cross_stitch_banners_are_not_offered_as_argonian_or_woven():
    p = signs.palette()
    stitched = [k for k, v in p.items() if "Incaendo" in v.get("shows", "")]
    assert stitched
    for k in stitched:
        v = p[k]
        assert v["kind"] == "embroidered-banner"
        text = f"{v['shows']} {v['words']} {v['says']}".lower()
        assert "cross-stitch" in text and "woven" not in text
        assert "argonian" not in v["words"]
