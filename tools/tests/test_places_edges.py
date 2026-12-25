"""tools/places/draft/edges.py: a street's bare hard edge and a door's undressed apron (docs/design/road-edges.md)."""
from tools.places.draft import edges

STREET = {"id": "s", "kind": "street", "style": "street", "width": 256, "points": [[0, 0], [7000, 0]]}  # 100 m


def door(x=3500, y=600):
    return {"id": "d", "kind": "door", "pos": [x, y, 0], "door": {"to_space": "inside"}}


def test_a_bare_side_is_a_hard_edge_and_a_dressed_one_is_not():
    left = [{"id": f"r{i}", "kind": "plant", "pos": [i * 1400.0, 300, 0]} for i in range(6)]   # every 20 m, left
    got = edges.faults(left, [STREET])
    assert len(got) == 1 and "on its right" in got[0] and "bare hard edge" in got[0]
    right = [{"id": f"q{i}", "kind": "rock", "pos": [i * 1400.0, -300, 0]} for i in range(6)]
    assert edges.faults(left + right, [STREET]) == []


def test_a_plant_on_the_street_dresses_nothing_and_a_boardwalk_has_no_edge():
    on = [{"id": f"r{i}", "kind": "plant", "pos": [i * 1400.0, 0, 0]} for i in range(6)]
    assert len(edges.faults(on, [STREET])) == 2
    assert edges.faults([], [{**STREET, "kind": "walkway", "style": "boardwalk"}]) == []


def test_a_door_needs_two_pieces_beside_it_off_the_street():
    side = [{"id": f"w{i}", "kind": "plant", "pos": [i * 700.0, sgn * 300, 0]} for i in range(11) for sgn in (1, -1)]
    one = [{"id": "b", "kind": "container", "pos": [3600, 700, 0]}]
    got = edges.faults(side + [door()] + one, [STREET])
    assert len(got) == 1 and "undressed apron" in got[0]
    two = one + [{"id": "c", "kind": "clutter", "pos": [3400, 750, 0]}]
    assert edges.faults(side + [door()] + two, [STREET]) == []
    lit = one + [{"id": "f", "kind": "other", "kit": {"fire": "brazier-1"}, "pos": [3400, 750, 0]}]      # a kit's brazier, modelled in its building
    assert edges.faults(side + [door()] + lit, [STREET]) == []


def test_the_check_fails_only_on_a_finding_the_place_does_not_owe(tmp_path):
    bare = edges.faults([], [STREET])
    assert len(bare) == 2 and edges.ratchet(bare, tmp_path) == bare
    (tmp_path / edges.OWED).write_text('{"key": "edge s left"}\n')
    assert edges.ratchet(bare, tmp_path) == [bare[1]] and "on its right" in bare[1]
    assert edges.key_of("door d: an undressed apron, 0 piece(s)") == "apron d"
