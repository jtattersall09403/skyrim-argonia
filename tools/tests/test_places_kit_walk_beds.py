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
