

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
