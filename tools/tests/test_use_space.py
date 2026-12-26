"""Furniture a person uses keeps its use space, a way in and its feet held (tools/places/use_space.py).

The real test reads Gideon's Home23 room shell and the bed the stills showed with a timber through it (the pose of
2026-12-20, 73c6d59e5) from the local game data at run time; it is skipped where that data is absent (nothing
converted is committed)."""
import numpy as np
import pytest

from tools.places import settle, shape, use_space, xform

SHELL = "Argonia/Gideon/ARGGidHome23.nif"
BEDM = "clutter/upperclass/upperbedsingle01.nif"
POSE = [[0.0, 1.0, 0.0, -219.66], [-1.0, 0.0, 0.0, -68.95], [0.0, 0.0, 1.0, 237.97], [0.0, 0.0, 0.0, 1.0]]


@pytest.fixture
def real():
    was = shape.REAL
    shape.REAL = True
    yield
    shape.REAL = was


def _box(p):
    P = np.asarray(shape.model(p["model"]).P, float)
    return p | {"lo": P.min(0).tolist(), "hi": P.max(0).tolist()}


def test_home23_bed_with_a_timber_through_it_is_caught(real):
    try:
        ok = len(shape.model(SHELL).P) and len(shape.model(BEDM).P) and use_space.markers(BEDM)
    except Exception:  # noqa: BLE001 - no local game data on this machine
        ok = False
    if not ok:
        pytest.skip("the game's meshes are not on this machine")
    shell = _box({"id": "shell", "model": SHELL, "kind": "static", "m": np.eye(4).tolist()})
    bed = _box({"id": "bed", "model": BEDM, "kind": "furniture", "m": POSE})
    assert settle.cut(bed, [shell])[0] > 12        # the stroke's cut (0 before 897ca00b3)
    assert use_space.use_space(bed, [shell])[0] > 12
    assert any("sleeping place" in f for f in use_space.faults(bed, [shell]))


def test_home36_bed_over_its_stair_head_is_not_held(real):
    # b32dc76d4^: the bed lay across the stair top and passed; b32dc76d4 put it on the landing floor
    shell_m, bed_m = "Argonia/Gideon/ARGGidHome36.nif", "argonia/furniture/bedsingle01.nif"
    try:
        ok = len(shape.model(shell_m).P) and len(shape.model(bed_m).P)
    except Exception:  # noqa: BLE001 - no local game data on this machine
        ok = False
    if not ok:
        pytest.skip("the game's meshes are not on this machine")
    shell = _box({"id": "shell", "model": shell_m, "kind": "static", "m": np.eye(4).tolist()})
    on_stair = _box({"id": "bed", "model": bed_m, "kind": "furniture",
                     "m": [[0, 1, 0, 51.01], [-1, 0, 0, 49.99], [0, 0, 1, 236.71], [0, 0, 0, 1]]})
    on_landing = _box({"id": "bed", "model": bed_m, "kind": "furniture",
                       "m": [[-1, 0, 0, 211.01], [0, -1, 0, 1.99], [0, 0, 1, 237.99], [0, 0, 0, 1]]})
    assert use_space.held(on_stair, [shell]) < use_space.HELD
    assert use_space.held(on_landing, [shell]) >= use_space.HELD


def _reg(name, boxes, kind="static"):
    t = np.concatenate([np.asarray(shape.box_tris(lo, hi), float).reshape(-1, 3, 3) for lo, hi in boxes])
    shape.register(name, t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
    return _box({"id": name, "model": name, "kind": kind, "m": xform.matrix([0, 0, 0], [0, 0, 0], 1.0)})


def _bed(name):
    # a bed 100 wide (x) and 200 long (y), mattress top at 40, sleep marker entered from both long sides
    b = _reg(name, [([-50, -100, 0], [50, 100, 40])], "furniture")
    use_space.register(name, [(0.0, 0.0, 40.0, 0.0, use_space.SLEEP, 4 | 8)])
    return b


FLOOR = ([-400, -400, -10], [400, 400, 0])


def test_a_wall_over_the_mattress_takes_the_sleepers_place():
    bed = _bed("test/use/bed1.nif")
    room = _reg("test/use/room1.nif", [FLOOR, ([25, -400, 0], [40, 400, 300])])    # a wall 25 into the bed
    assert use_space.use_space(bed, [room])[0] > use_space.DEPTH
    assert use_space.faults(bed, [room])


def test_a_wall_touching_the_beds_side_is_contact():
    bed = _bed("test/use/bed2.nif")
    room = _reg("test/use/room2.nif", [FLOOR, ([45, -400, 0], [60, 400, 300])])    # its face 5 inside the bounds
    assert use_space.use_space(bed, [room])[0] <= use_space.DEPTH
    assert use_space.faults(bed, [room]) == []


def test_a_bed_boxed_in_on_both_entry_sides_has_no_way_in():
    bed = _bed("test/use/bed3.nif")
    room = _reg("test/use/room3.nif", [FLOOR, ([52, -400, 0], [70, 400, 300]), ([-70, -400, 0], [-52, 400, 300])])
    assert not any(e["clear"] for e in use_space.entries(bed, [room]))
    assert any("no way in" in f for f in use_space.faults(bed, [room]))


def test_a_bed_hung_half_off_a_platform_is_not_held():
    bed = _bed("test/use/bed4.nif")
    room = _reg("test/use/room4.nif", [([-400, -400, -10], [400, 0, 0])])       # the platform ends under its middle
    assert use_space.held(bed, [room]) < use_space.HELD
    assert any("floor under it" in f for f in use_space.faults(bed, [room]))


def test_a_bed_across_a_stair_head_is_not_held_by_the_treads():
    bed = _bed("test/use/bed5.nif")
    # the landing under the bed's head half; under its foot half, treads stepping down 20 a tread
    room = _reg("test/use/room5.nif", [([-400, 0, -10], [400, 400, 0])]
                + [([-60, -30 * (k + 1), -20 * (k + 1) - 10], [60, -30 * k, -20 * (k + 1)]) for k in range(5)])
    assert use_space.held(bed, [room]) < use_space.HELD
    whole = _reg("test/use/room6.nif", [FLOOR])
    assert use_space.held(bed, [whole]) == 1.0


def _sack(name, tilt):
    # a sack 30 wide, 20 deep and 50 tall as modelled; makers lay it on its side (a quarter turn about its x), here
    # along y from -25 to 25
    t = np.asarray(shape.box_tris([-15, -10, 0], [15, 10, 50]), float).reshape(-1, 3, 3)
    shape.register(name, t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
    return {"id": name, "model": name, "kind": "container", "edid": "MiscSack02Small",
            "m": xform.matrix([0, -25, 10] if tilt else [0, 0, 0], [tilt, 0, 0], 1.0)}


def test_a_sack_laid_on_its_side_between_its_two_ends_walls_can_be_opened():
    # laid over, its 50 runs along y: walls 3 past each end, its long sides (x) open; heights are read over the floor,
    # never along the sack's own z (Giovesse's produce sack, 2026-12-20: refused on an open floor)
    room = _reg("test/use/room7.nif", [FLOOR, ([-400, 28, 0], [400, 40, 300]), ([-400, -40, 0], [400, -28, 300])])
    assert use_space.container_faults(_sack("test/use/sack1.nif", 1.5708), [room]) == []


def test_a_sack_laid_on_its_side_between_two_walls_cannot_be_opened():
    room = _reg("test/use/room8.nif", [FLOOR, ([18, -400, 0], [30, 400, 300]), ([-30, -400, 0], [-18, 400, 300])])
    assert any("no side to open" in f for f in use_space.container_faults(_sack("test/use/sack2.nif", 1.5708), [room]))


def test_a_small_table_with_a_drawer_is_opened_from_the_seat_at_it():
    # its back to the wall, a chair before it: a desk; the same chair before a chest is in the way of who kneels there
    room = _reg("test/use/room9.nif", [FLOOR, ([18, -400, 0], [30, 400, 300])])
    chair = _reg("test/use/chair9.nif", [([-40, -10, 0], [-20, 10, 90])])
    use_space.register("test/use/chair9.nif", [(-30, 0, 30, 0, use_space.SIT, 1)])
    small = dict(_sack("test/use/night9.nif", 1.5708), edid="NightTable")
    assert use_space.container_faults(small, [room, chair]) == []
    said = use_space.container_faults(dict(small, edid="Chest01"), [room, chair])
    assert any("no side to open" in f for f in said)


def test_a_flame_is_in_nobodys_way_and_a_hung_pot_needs_no_floor():
    # Gideon's bath inn and smithy, 2026-12-25: the kit's own hearth flame read as a body before the pot and the bench
    wall = _reg("test/use/room10.nif", [FLOOR, ([18, -400, 0], [30, 400, 300])])
    fire = _reg("test/use/fire10.nif", [([-60, -30, 0], [-18, 30, 70])])
    small = dict(_sack("test/use/night10.nif", 1.5708), edid="NightTable")
    assert use_space.container_faults(small, [wall, dict(fire, edid="Oven")])
    assert use_space.container_faults(small, [wall, dict(fire, edid="FXfireWithEmbersLogs01")]) == []
    pot = dict(_reg("test/use/pot10.nif", [([-20, -20, 40], [20, 20, 70])]), kind="furniture", edid="CraftingCookingPotSm")
    use_space.register("test/use/pot10.nif", [(0, 60, 0, 0, use_space.SIT, 1)])
    assert any("floor under it" in f for f in use_space.faults(dict(pot, edid="Bench"), []))
    assert not any("floor under it" in f for f in use_space.faults(pot, []))


def test_a_hood_over_the_heads_of_who_cooks_leaves_the_pot_its_way_in():
    # Gideon's Lodge5, 2026-12-26: a pot on a raised hearth, its cook's marker on the floor; the smoke hood 1.9 m over that floor was
    # read as in the cook's way, the standing height being counted from the pot's own foot
    pot = dict(_reg("test/use/pot11.nif", [([-20, 29, 42], [20, 64, 70])], "furniture"), edid="CraftingCookingPotSm")
    use_space.register("test/use/pot11.nif", [(0, 0, 0, 0, use_space.SIT, 2)])
    hood = _reg("test/use/hood11.nif", [([-40, 0, 135], [40, 90, 170])])
    assert use_space.faults(pot, [hood]) == []
    low = _reg("test/use/hood12.nif", [([-40, 0, 100], [40, 90, 170])])
    assert any("no way in" in f for f in use_space.faults(pot, [low]))


def test_a_round_urn_is_opened_from_any_side():
    # walls before and behind it: a chest there has no side to kneel at, an urn as broad as it is deep is opened from its open end
    room = _reg("test/use/room_urn.nif", [FLOOR, ([17, -400, 0], [30, 400, 300]), ([-30, -400, 0], [-17, 400, 300])])

    def store(name, deep):
        t = np.asarray(shape.box_tris([-12, -deep, 0], [12, deep, 50]), float).reshape(-1, 3, 3)
        shape.register(name, t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
        return {"id": name, "model": name, "kind": "container", "edid": "Store", "m": xform.matrix([0, 0, 0], [0, 0, 0], 1.0)}
    assert use_space.container_faults(store("test/use/urn.nif", 12), [room]) == []
    assert any("no side to open" in f for f in use_space.container_faults(store("test/use/kist.nif", 24), [room]))
