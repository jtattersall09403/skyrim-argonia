from tools.places.reach import mesh_space


def test_a_room_plan_name_finds_its_prefixed_mesh():
    assert mesh_space("01Ship", {"ANP_01Ship", "exterior"}) == "ANP_01Ship"


def test_exterior_and_unknown_stay():
    assert mesh_space("exterior", {"ANP_01Ship", "exterior"}) == "exterior"
    assert mesh_space("Nowhere", {"exterior"}) == "Nowhere"
