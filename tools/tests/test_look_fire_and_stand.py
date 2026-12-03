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
