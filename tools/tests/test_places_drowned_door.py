"""A door deep under water is swum to: no path is asked of it; a gull's flying effect floats by nature."""
from tools.places import classify
from tools.places.seat import Ground


def sea(water):
    return Ground({(c, d): [-1500.0] * 33 * 33 for c in range(-2, 2) for d in range(-2, 2)}, {}, water)


def test_only_a_door_well_under_the_water_is_swum_to():
    assert sea(0.0).swum_to([0, 0, -750])
    assert not sea(0.0).swum_to([0, 0, -40])       # a quay door at the tide line is walked to
    assert not sea(None).swum_to([0, 0, -750])     # dry land below sea level


def test_a_flying_gull_is_an_effect_and_an_animal_is_not():
    assert classify.effect({"model": "actors/seagull/seagullfxnonest.nif"})
    assert not classify.effect({"model": "actors/deer/deer.nif"})


def test_a_drowned_leaf_is_read_from_the_water_off_its_face_and_not_from_the_surface(monkeypatch):
    import numpy as np
    from tools.places import signhang
    from tools.places.draft import doors
    leaf = np.array([[-40, 0, -760], [40, 0, -760], [40, 0, -640], [-40, 0, -640]], float)
    monkeypatch.setattr(doors, "_pose_pts", lambda d, b: (leaf, None))
    quad = lambda y, z0, z1: np.array([[(-200, y, z0), (200, y, z0), (200, y, z1)],        # noqa: E731
                                       [(-200, y, z0), (200, y, z1), (-200, y, z1)]], float)
    walls = {"deck": quad(30.0, -640, 300), "front": quad(60.0, -900, 0), "back": quad(-60.0, -900, 0)}
    monkeypatch.setattr(signhang, "_mesh", lambda r, b: walls[r["id"]])
    kind = sorted(doors.BUILT)[0]
    door = {"id": "d", "kind": "door", "base": "x", "pos": [0, 0, -700], "door": {"arrival": [0, 250, -1]}}
    piece = lambda i: {"id": i, "kind": kind, "base": "x", "pos": [0, 0, -700]}        # noqa: E731
    seen = lambda *ids, g=sea(0.0): doors.hidden_leaves([door, *map(piece, ids)], {}, g)        # noqa: E731
    assert not seen("deck")                      # between the leaf and the surface only
    assert seen("deck", g=None)                  # a door on land is read from its arrival
    assert not seen("front")                     # one face is open
    assert seen("front", "back")
