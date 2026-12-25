"""The floater check reads a pot's own geometry over a fire: a pot whose mesh hangs clear of the flames (a wall pot
laid on the floor by the fire, its pot 44 units up) floats; one sitting on the logs is held. And `at --stand x,y,z
--eye` stands the eye over the floor truly under the point (a split-level entry), not over the z given."""
import numpy as np

from tools.places import shape
from tools.places.look import framing, geom, room
from tools.tests.test_places_room_new import _quads, _solid

S = 256.0


def _piece(i, model, kind, z, lo, hi, edid):
    m = np.eye(4)
    m[2, 3] = z
    return {"id": i, "model": model, "kind": kind, "m": m.tolist(), "lo": lo, "hi": hi, "edid": edid, "resolved": True}


def test_a_pot_clear_of_the_flames_floats_and_one_on_the_logs_is_held():
    shape.register("test/ff_floor.nif", *_quads([[(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)]]))
    shape.register("test/ff_fire.nif", *_solid(40, 40, 38))
    shape.register("test/ff_pot.nif", *_solid(18, 18, 50))
    floor = _piece("floor", "test/ff_floor.nif", "static", 0, [-S, -S, 0], [S, S, 1], "Floor")
    fire = _piece("fire", "test/ff_fire.nif", "static", 0, [-40, -40, 0], [40, 40, 38], "Campfire01Burning")
    g = room.pieces_floor([floor])
    over = _piece("pot", "test/ff_pot.nif", "furniture", 46, [-18, -18, 0], [18, 18, 50], "CraftingCookingPotSmArgonian")
    assert any(f["id"] == "pot" and f["fault"] == "floats" for f in geom.faults([floor, fire, over], g))
    on = _piece("pot", "test/ff_pot.nif", "furniture", 38, [-18, -18, 0], [18, 18, 50], "CraftingCookingPotSmArgonian")
    assert not any(f["id"] == "pot" for f in geom.faults([floor, fire, on], g))


def test_the_eye_stands_over_the_floor_truly_under_the_stand():
    shape.register("test/ff_low.nif", *_quads([[(-S, -S, -60), (S, -S, -60), (S, S, -60), (-S, S, -60)]]))
    low = _piece("low", "test/ff_low.nif", "static", 0, [-S, -S, -60], [S, S, -59], "Floor")
    c = framing.stand_camera([low], None, [0, 0, 0], [100, 100, -60], [140, 140, 0], 400, 300, eye_over=True)
    assert abs(c["pos"][2] - (-60 + framing.STAND_EYE)) < 1.5
    c = framing.stand_camera([low], None, [0, 0, 0], [100, 100, -60], [140, 140, 0], 400, 300)
    assert c["pos"][2] == 0.0   # without --eye the z given is the camera's own


class _Walk:
    def __init__(self, z):
        self.z = z

    def height(self, x, y):
        return self.z


def test_in_a_room_a_stand_z_names_the_floor_and_the_eye_is_a_standing_persons():
    """Helstrom's Raftwrights' Tower: `--stand 7192,-3932,5748` put the camera 20 units over the planks (half the
    frame dark floor, a rug at the lens). In a room the eye stands STAND_EYE over the walking floor under the point,
    whether the z given is the floor's or an eye's, and looks level along a heading."""
    shape.register("test/ff_planks.nif", *_quads([[(-S, -S, 5728), (S, -S, 5728), (S, S, 5728), (-S, S, 5728)]]))
    planks = _piece("planks", "test/ff_planks.nif", "static", 0, [-S, -S, 5728], [S, S, 5729], "Floor")
    for z in (5748, 5728, 5850):
        c = framing.stand_camera([planks], None, [0, 0, z], [0, 0, 5728], [0, 0, 6028], 400, 300, face=146,
                                 walk=_Walk(5728.0))
        assert abs(c["pos"][2] - (5728 + framing.STAND_EYE)) < 1.5
        assert abs(c["target"][2] - c["pos"][2]) / 4000 < 0.06 and (c["w"], c["h"]) == (400, 300)   # level, as a player looks


def test_a_trees_crown_never_holds_a_camera_inside_a_room():
    from tools.places.look import capture
    shape.register("test/ff_tree.nif", *_solid(40, 40, 900))
    tree = _piece("tree", "test/ff_tree.nif", "tree", 0, [-600, -600, 0], [600, 600, 1200], "TreeSwamp01")
    assert capture.camera_inside([300, 300, 1000], [tree], None, room=True) is None


def test_a_stand_over_deep_water_looks_from_its_surface_never_from_the_bed():
    """Gideon's river, 2026-12-23: an eye 160 under the water drew the bed's grass as a meadow over the river."""
    class River:
        def height(self, x, y):
            return -280.0 if x < 100 else -60.0

        def water(self, x, y):
            return 0.0
    deep = framing.stand_camera([], River(), [0, 0], [500, 0, 0], [600, 100, 100], 400, 300)
    assert deep["pos"][2] == framing.SWIM_EYE and deep["stood"]["on"] == "the water"
    wade = framing.stand_camera([], River(), [200, 0], [500, 0, 0], [600, 100, 100], 400, 300)
    assert wade["pos"][2] == -60 + framing.STAND_EYE and wade["stood"]["on"] == "ground"


def test_a_look_from_a_side_over_deep_water_also_stands_at_its_surface():
    """Thorn's wharf, 2026-12-24: `at <thing> --eye` stood 5 under the river, so its piles and boat stood on dry sand."""
    class River:
        def water(self, x, y):
            return 0.0

    def eye(bed):
        return framing.stand([0, 0, 0], [1, 0], 500.0, lambda x, y: bed, lambda e: None, ground=River())["pos"][2]
    assert eye(-117.0) == framing.SWIM_EYE
    assert eye(-40.0) == round(-40.0 + framing.geom.EYE, 2)   # he wades: his own eye
    assert framing.stand([0, 0, 0], [1, 0], 500.0, lambda x, y: -117.0, lambda e: None)["pos"][2] < 0   # a room: no water asked


def test_a_stand_draws_what_is_behind_the_thing_whole():
    """Ysan from its jetty's end: the view ended 2,000 units past the giant, and the trees behind it hung in the sky as
    crowns with no trunks. A person's view reaches far past the thing it looks at, however near that is."""
    c = framing.stand_camera([], None, [0, 0, 0], [500, 0, 0], [600, 100, 100], 400, 300)
    assert c["far"] >= 20000
