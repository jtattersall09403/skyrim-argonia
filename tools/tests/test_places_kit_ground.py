

def test_the_kit_height_holds_under_the_feet_and_falls_to_ours_inside_the_region():
    import numpy as np
    from tools.places.kit_ground import land_change
    n = 40
    land = {"x": np.arange(n) * 128.0, "y": (n - 1 - np.arange(n)) * 128.0,   # row 0 north: gy runs n-1 .. 0
            "z": np.full((n, n), 800.0), "weight": np.ones((n, n))}
    region = {(gx, gy) for gx in range(0, 30) for gy in range(0, n)}
    got = land_change(land, region, lambda gx, gy: 0.0, {(5, 5)}, band=8)
    assert got[(5, 5)] == 800.0                       # under the foot: the kit's height
    assert 0 < got[(9, 5)] < got[(7, 5)] < 800.0      # falling away from it
    assert (5 + 9, 5) not in got                      # past the band: ours untouched
    assert all(gx < 30 for gx, _ in got)              # never outside the region


def test_a_cell_a_place_already_holds_stays_its_own_whatever_the_pins():
    from tools.places.kit_ground import rows_by_place
    pins = {"a": (0.0, 0.0), "b": (100000.0, 0.0)}
    far = 90000.0   # nearest b's pin, but a holds the cell
    got = rows_by_place([far], [0.0], [1.0], pins, held={(21, 0): "a", (21, -1): "a"})
    assert [r["cell"] for r in got["a"]] and not got["b"]
