"""A room's stair flight the mesher left an island is kept when a hand-laid join ties it in."""
from tools.places import build
from tools.places.build import reached_only

FLOOR = [[0, 0, 0], [100, 0, 0], [0, 100, 0]]
FLIGHT = [[200, 0, 14], [300, 0, 60], [200, 100, 14]]


def test_an_island_is_kept_by_a_join_point_and_dropped_without_one():
    verts, tris = FLOOR + FLIGHT, [[0, 1, 2], [3, 4, 5]]
    arrival = [20, 20, 0]
    assert len(reached_only(verts, tris, [arrival])[1]) == 1
    assert len(reached_only(verts, tris, [arrival, [210, 20, 18]])[1]) == 2


def test_a_kit_rooms_own_door_row_keeps_its_floor(monkeypatch, tmp_path):
    """The hold of a ship under a larger deck: no door outside says where one stands, the room's own door row does."""
    seen = []
    monkeypatch.setattr(build, "recast_refs", lambda *a, **k: ([[0, 0, 0]], [[0, 0, 0]]))
    monkeypatch.setattr(build, "own_pieces", lambda rows: [])
    monkeypatch.setattr(build, "reached_only", lambda v, t, arrivals: (seen.extend(arrivals), (v, t))[1])
    monkeypatch.setattr(build, "mesh_navm", lambda *a: {})
    from tools.places.draft import rowcache
    monkeypatch.setattr(rowcache, "cached", lambda key, make, **k: make())
    refs = [{"space": "Hold", "kind": "door", "door": {"arrival": [135, -27, 2, 0], "to_space": "exterior"}},
            {"space": "Hold", "kind": "door", "door": {"arrival": [9, 9, 9], "to_space": "Hold"}}]
    build.generate_interior_navmesh({"space": "Hold", "made_new": True}, {"refs": refs}, None, tmp_path)
    assert seen == [[135, -27, 2]]
