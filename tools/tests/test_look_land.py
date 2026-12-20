import pytest

from tools.places.look.verbs import land_ops

PLACE = {"fit": {"anchor": [0.0, 0.0], "patch_max": 105.0}, "radius_m": 120}


def test_land_raises_a_bounded_eased_mound_as_land_patches_against_the_rows():
    files = {"place": PLACE, "land": [{"cell": [0, 0], "verts": [[2, 2, 10.0]]}]}
    ops = land_ops(files, None, ["256,256", "300", "40"], {"why": "a mound under legs"})
    assert all(op["op"] == "land.patch" for op in ops)
    v = {(r, c): (b, a) for op in ops if op["cell"] == [0, 0] for r, c, b, a in op["verts"]}
    assert v[(2, 2)] == (10.0, 50.0)                 # the centre: before the row's 10, after 10 + 40
    assert all(a - b < 40 for (r, c), (b, a) in v.items() if (r, c) != (2, 2))   # eased away from the centre


def test_land_refuses_past_the_bound_or_outside_the_footprint():
    files = {"place": PLACE, "land": [{"cell": [0, 0], "verts": [[2, 2, 90.0]]}]}
    with pytest.raises(ValueError, match="land bound"):
        land_ops(files, None, ["256,256", "300", "40"], {"why": "x"})
    with pytest.raises(ValueError, match="footprint"):
        land_ops({"place": PLACE, "land": []}, None, ["8300,0", "300", "40"], {"why": "x"})



def test_a_cell_of_carried_ground_is_bounded_by_the_ground_cap_as_the_draft_check_bounds_it():
    """A cell whose land row is the source's ground carried (`by` ground, beyond patch_max) may still be eased: the
    row it merges into is bounded by the ground cap; a plain row by patch_max."""
    from tools.places.draft.ground import CAP
    files = {"place": PLACE, "land": [{"cell": [0, 0], "by": "ground", "verts": [[2, 2, -200.0]]}]}
    ops = land_ops(files, None, ["256,256", "300", "-40"], {"why": "a cut where a walk climbs a ledge"})
    v = {(r, c): (b, a) for op in ops if op["cell"] == [0, 0] for r, c, b, a in op["verts"]}
    assert v[(2, 2)] == (-200.0, -240.0) and CAP >= 240


def test_land_level_makes_the_core_flat_and_eases_back_at_the_radius():
    """`land --level z`: every vertex inside the core comes to z whatever it stood at; the rim keeps its height."""
    from tools.places.seat import Ground
    slope = [float(2 * c) for r in range(33) for c in range(33)]   # rising 2 a vertex eastward
    g = Ground({(0, 0): slope}, {})
    ops = land_ops({"place": PLACE, "land": []}, g, ["2048,2048", "800"], {"why": "a square", "level": "32"})
    after = {}
    for op in ops:
        for r, c, b, a in op["verts"]:
            after[(op["cell"][0] * 32 + c, op["cell"][1] * 32 + r)] = a
    core = [(gx, gy) for gx, gy in after if ((gx * 128 - 2048) ** 2 + (gy * 128 - 2048) ** 2) ** 0.5 <= 800 * 0.6]
    assert core and all(g.vertex(gx, gy) + after[(gx, gy)] == pytest.approx(32.0, abs=0.1) for gx, gy in core)
    rim = [dz for (gx, gy), dz in after.items() if ((gx * 128 - 2048) ** 2 + (gy * 128 - 2048) ** 2) ** 0.5 > 760]
    assert all(abs(dz) < 3 for dz in rim)


def test_a_land_stroke_reseats_only_what_stands_on_the_land_it_moved():
    """Giovesse, 2026-12-20: a graded strip left 39 plants at their old height inside it. The stroke carries a
    ref.move for each ground-seated ref whose seat the new land changes (and its riders), and none for the rest."""
    from tools.places.look.verbs import land_riders
    from tools.places.seat import Ground
    g = Ground({(0, 0): [0.0] * 33 * 33, (1, 0): [0.0] * 33 * 33}, {})
    refs = [{"id": "fern", "pos": [256.0, 256.0, 3.0], "seat": {"mode": "above", "dz": 0.0}},     # inside, off its rule
            {"id": "lamp", "pos": [256.0, 256.0, 60.0], "seat": {"mode": "on", "on": "fern", "dz": 57.0}},
            {"id": "far", "pos": [3800.0, 3800.0, 0.0], "seat": {"mode": "above", "dz": 0.0}},     # beyond the radius
            {"id": "free", "pos": [256.0, 300.0, 5.0], "seat": {"mode": "free"}}]
    files = {"place": PLACE, "land": [], "spaces": {"exterior": {"refs": refs}}}
    ops = land_ops(files, g, ["256,256", "300", "40"], {"why": "a mound"})
    moves = {o["id"]: o["after"]["pos"][2] for o in land_riders(files, g, ops)}
    assert set(moves) == {"fern", "lamp"}
    assert abs(moves["fern"] - 40.0) < 1.0 and abs(moves["lamp"] - (60.0 + moves["fern"] - 3.0)) < 1e-6
