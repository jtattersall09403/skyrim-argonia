"""A room's furniture never shuts a bed off from its ways in (tools.places.kit walk)."""
from tools.places.kit import off_the_mesh

FLOOR = [[0, 0, 0], [200, 0, 0], [200, 200, 0], [0, 200, 0]]
UP = [[x, y, 231] for x, y, _ in FLOOR]


def test_a_bed_upstairs_is_cut_off_until_the_stair_joins():
    verts = FLOOR + [[x + 400, y, z] for x, y, z in UP]
    tris = [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7]]
    beds = [("down", [100, 100, 0]), ("up", [500, 100, 231])]
    assert off_the_mesh(verts, tris, [[20, 20, 0]], beds) == ["up"]
    joined = tris + [[1, 4, 2], [4, 7, 2]]      # the stair between the two floors' edges
    assert off_the_mesh(verts, joined, [[20, 20, 0]], beds) == []


def test_a_bed_on_the_floor_above_is_not_reached_from_below():
    assert off_the_mesh(FLOOR, [[0, 1, 2], [0, 2, 3]], [[20, 20, 0]], [("up", [100, 100, 231])]) == ["up"]


def test_the_things_in_the_way_are_the_fewest_that_open_it():
    from tools.places.kit import in_the_way
    things = [f"t{i}" for i in range(11)]
    assert in_the_way(things, lambda gone: {"t3", "t8"} <= gone) == ["t3", "t8"]
    assert in_the_way(things, lambda gone: False) == []
    assert in_the_way([], lambda gone: True) == []


def _box(lo, hi):
    """A box's twelve triangles."""
    import itertools
    import numpy as np
    c = np.array(list(itertools.product(*zip(lo, hi))), float)
    return c[np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])]


def _two_rooms(gap: float):
    """Two floors either side of a wall 40 thick at y 0, a doorway `gap` wide in it at x 0."""
    import numpy as np
    solid = np.concatenate([_box((-300, -300, -10), (300, 300, 0)), _box((-300, -20, 0), (-gap / 2, 20, 200)), _box((gap / 2, -20, 0), (300, 20, 200))])
    V = [[-60, -40, 0], [60, -40, 0], [0, -200, 0], [-60, 40, 0], [60, 40, 0], [0, 200, 0]]
    return V, [[0, 1, 2], [3, 5, 4]], solid


def test_a_doorway_the_mesher_left_is_joined_and_a_slit_is_not():
    from tools.places.kit import links, off_the_mesh
    V, T, solid = _two_rooms(60)
    comp = [0, 1]
    got = links(V, T, solid, {1}, {0}, comp)
    assert len(got) == 1 and got[0][0][1] == -40 and got[0][1][1] == 40
    assert off_the_mesh(V, T, [[0, -150, 0]], [("bed", [0, 150, 0])]) == ["bed"]
    assert off_the_mesh(V, T, [[0, -150, 0]], [("bed", [0, 150, 0])], got) == []
    V, T, solid = _two_rooms(16)
    assert links(V, T, solid, {1}, {0}, comp) == []
