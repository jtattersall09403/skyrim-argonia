"""A pot hangs in its spit or frame: neither the rooms' cut rule nor the overlap rule reads the pair as a fault."""
from tools.places.rooms_rest import hangs


def test_a_frame_is_told_by_what_hangs_from_it():
    assert hangs({"kind": "static", "why": "what pot-1 hangs from, over its fire"})
    assert hangs({"kind": "static", "why": "the pot hangs from its hooks"})
    assert not hangs({"kind": "furniture", "why": "the pot hangs from its hooks"})
    assert not hangs({"kind": "static", "why": "bread for the morning"})
    assert not hangs(None)


def test_a_room_named_shopfloor_has_walls():
    from tools.places.interiors import WALL_NOT
    assert not WALL_NOT.search("ArgoniaKitGideon_ARGGidShopfloor") and WALL_NOT.search("ImpSmFloor01")
