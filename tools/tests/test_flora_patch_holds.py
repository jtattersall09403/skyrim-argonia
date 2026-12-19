"""A patch row's cells outside the world's ground are left out of the patch plan (patch.holds)."""
from tools.newworld.place import patch


def test_holds_only_cells_the_ground_covers():
    grid = {"cy_top": 10, "cx0": 0}
    shape = (64, 64)                       # two cells by two: cx 0..1, cy 9..10
    assert patch.holds(grid, shape, 0, 10) and patch.holds(grid, shape, 1, 9)
    assert not patch.holds(grid, shape, 2, 10)
    assert not patch.holds(grid, shape, 0, 11) and not patch.holds(grid, shape, 0, 8)
