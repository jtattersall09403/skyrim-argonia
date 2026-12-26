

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


def test_a_raised_piece_keeps_its_lift_inside_its_face():
    import numpy as np
    from tools.places.kit_ground import land_change
    n = 30
    z = np.full((n, n), 176.0)                                         # the street
    for gx in range(10, 14):
        z[n - 1 - 20, gx] = 240.0                                      # a slope of 60 a step: not a face
        for gy in range(10, 14):
            z[n - 1 - gy, gx] = 784.0                                  # a podium's top, its wall running down to the street
    z[n - 1 - 10, 13] = 616.0                                          # a step part way down its face
    land = {"x": np.arange(n) * 128.0, "y": (n - 1 - np.arange(n)) * 128.0, "z": z, "weight": np.ones((n, n))}
    feet = {(gx, gy) for gx in range(9, 15) for gy in range(9, 15)} | {(gx, 20) for gx in range(10, 14)}
    region = {(gx, gy) for gx in range(n) for gy in range(n)}
    got = land_change(land, region, lambda gx, gy: 0.0, feet)
    assert got[(11, 11)] == 784.0                                      # wholly inside the podium: lifted
    assert got[(10, 11)] == 176.0 and got[(13, 13)] == 176.0           # its face and corner: the street's height
    assert got[(9, 11)] == 176.0                                       # the street before it: no spike
    assert got[(12, 10)] == 176.0                                      # beside the part-way step: still the street's
    assert got[(11, 20)] == 240.0                                      # a foot on a slope keeps the kit's height


def test_only_the_kit_rows_that_change_are_rewritten():
    import json
    from tools.places.kit_ground import merged
    a = '{"cell": [0, 0], "verts": [[1, 1, 8.0]], "by": "kit"}'    # an odd spacing: kept byte for byte when unchanged
    b = '{"cell":[1,0],"verts":[[1,1,8.0]],"by":"agent"}'
    c = '{"cell":[2,0],"verts":[[1,1,8.0]],"by":"kit"}'
    rows = [{"cell": [0, 0], "verts": [[1, 1, 8.0]], "by": "kit"}, {"cell": [2, 0], "verts": [[1, 1, 16.0]], "by": "kit"}]
    text, n = merged("\n".join([a, b, c]) + "\n", rows)
    lines = text.splitlines()
    assert n == 1 and lines[0] == a and lines[1] == b and json.loads(lines[2])["verts"] == [[1, 1, 16.0]]


def test_a_fine_ground_without_a_weight_changes_only_where_its_floors_were_eased_in():
    """A small place's LAND.npz is our own ground a metre apart with its floors levelled into it (Ysan): no weight."""
    import numpy as np

    from tools.places.kit_ground import fine_change
    x, y = -10.0 + 70.0 * np.arange(20), 5.0 + 70.0 * np.arange(20)
    z = np.tile(x / 128 * 16, (20, 1))                                    # 16 units a vertex eastward
    before = z.copy()
    assert fine_change(dict(x=x, y=y, z=z), before) == {}
    z[np.ix_(np.abs(y - 512) < 190, np.abs(x - 640) < 200)] = 160.0       # a floor levelled at 160 round (5, 4)
    got = fine_change(dict(x=x, y=y, z=z), before)
    assert got[(4, 4)] == 96.0 and got[(5, 4)] == 80.0 and got[(6, 4)] == 64.0
    assert set(got) == {(gx, gy) for gx in (4, 5, 6) for gy in (3, 4, 5)}


def test_a_cell_held_by_a_place_outside_the_run_is_left_to_it_and_the_edge_takes_its_height(tmp_path):
    import json

    from tools.places.kit_ground import beside
    (tmp_path / "north").mkdir()
    (tmp_path / "north" / "land.jsonl").write_text(json.dumps({"cell": [0, 1], "verts": [[0, 3, 24.0], [5, 5, 8.0]], "by": "kit"}) + "\n")
    ours = {"south": [{"cell": [0, 0], "verts": [[31, 3, 16.0], [32, 3, 16.0], [32, 4, 40.0]], "by": "kit"},
                      {"cell": [0, 1], "verts": [[0, 3, 16.0]], "by": "kit"}]}
    got, left = beside(ours, tmp_path)
    assert left == {(0, 1): "north"}
    assert [(r["cell"], r["verts"]) for r in got["south"]] == [([0, 0], [[31, 3, 16.0], [32, 3, 24.0]])]


def test_a_dyke_between_two_beds_stands_at_the_kits_height():
    import numpy as np
    from tools.places import kit_ground as G
    z = np.full((5, 5), 48.0)
    z[:, 2] = 200.0                       # a bank of earth, one vertex wide, 152 over the lower bed
    land = dict(z=z, weight=np.ones((5, 5)), x=np.arange(5) * 128.0, y=np.arange(4, -1, -1) * 128.0)
    feet = {(i, j) for i in range(5) for j in range(5)}
    dyke = G.dykes(feet, {(i, j) for i in (0, 1, 3, 4) for j in range(5)}, {(2, 0)})      # a wall stands at its south end
    assert dyke == {(2, j) for j in range(1, 5)}
    got = G.land_change(land, feet, lambda x, y: 0.0, feet, dyke=dyke)
    assert got[2, 3] == 200.0 and got[2, 0] == 48.0 and G.land_change(land, feet, lambda x, y: 0.0, feet)[2, 3] == 48.0
    assert G.FIELD.search("ARGThoPaddy_18_17") and not G.FIELD.search("ARGThoFieldShelter")
