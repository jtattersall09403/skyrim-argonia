"""A room's stair flight the mesher left an island is kept when a hand-laid join ties it in."""
from tools.places.build import reached_only

FLOOR = [[0, 0, 0], [100, 0, 0], [0, 100, 0]]
FLIGHT = [[200, 0, 14], [300, 0, 60], [200, 100, 14]]


def test_an_island_is_kept_by_a_join_point_and_dropped_without_one():
    verts, tris = FLOOR + FLIGHT, [[0, 1, 2], [3, 4, 5]]
    arrival = [20, 20, 0]
    assert len(reached_only(verts, tris, [arrival])[1]) == 1
    assert len(reached_only(verts, tris, [arrival, [210, 20, 18]])[1]) == 2
