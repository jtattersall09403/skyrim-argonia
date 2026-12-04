from tools.places.look.geom import hangs


def test_a_tapestry_hangs_from_what_its_top_meets():
    # a Saxhleel tapestry hung from a rod on a post is held by the rod, as a banner is
    assert hangs({"edid": "ALPAClutterTapestry01", "model": "argonia/clutter/saxhleeltapestry01.nif"})
    assert hangs({"edid": "SomeBanner", "model": ""})
    assert not hangs({"edid": "CrateSmall01", "model": "clutter/common/cratesmall01.nif"})
