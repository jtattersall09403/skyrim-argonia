"""An editor marker stands in no way: the world's critter spawner (critterSpawnInsects_ManyNocturnalOnly, an
activator whose model is markers/crittermarkers/crittermarker01.nif, invisible in the game) in a road blocks nothing,
while a solid activator of the same size still does."""
import numpy as np

from tools.places import shape, ways, xform

BOX = np.array(shape.box_tris([-64, -64, 0], [64, 64, 136])).reshape(-1, 3)
shape.register("markers/crittermarkers/crittermarker01.nif", BOX, np.arange(36))
shape.register("test/ways_marker/solid.nif", BOX, np.arange(36))


class Flat:
    def height(self, x, y):
        return 0.0

    def water(self, x, y):
        return None


def files():
    return {"spaces": {"exterior": {"refs": []}}, "paths": [{"id": "p.1", "width": 160, "points": [[0, 0], [2000, 0]]}],
            "quests": [], "people": []}


def piece(i, edid, model):
    return {"id": i, "base": "a:" + i, "kind": "activator", "edid": edid, "model": model, "resolved": True,
            "m": xform.matrix([500, 0, 0], [0, 0, 0], 1.0), "lo": [-64, -64, 0], "hi": [64, 64, 136]}


def test_a_critter_spawner_blocks_no_way():
    got = ways.blockers(files(), [piece("spawn", "critterSpawnInsects_ManyNocturnalOnly",
                                        "markers/crittermarkers/crittermarker01.nif")], Flat())
    assert got == []


def test_a_solid_activator_still_blocks():
    got = ways.blockers(files(), [piece("crate", "SomeCrate", "test/ways_marker/solid.nif")], Flat())
    assert [b["id"] for b in got] == ["crate"]
