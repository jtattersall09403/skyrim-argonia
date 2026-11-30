"""A "tree" stands in a way by its wood alone: Helstrom's jungle undergrowth (ANW_KotM_ArgoniaTreeUndergrowth02Jungle,
argonia/trees/undergrowth02jungle.nif: one alpha-tested leaf-card shape, no opaque wood) on a road's shoulder blocks
no way, while a tree-kind piece with a solid body still does."""
import numpy as np
import pytest

from tools.places import shape, ways, xform

FERN = "argonia/trees/undergrowth02jungle.nif"
shape.register("test/ways/stump.nif", np.array(shape.box_tris([-40, -40, 0], [40, 40, 120])).reshape(-1, 3), np.arange(36))


class Flat:
    def height(self, x, y):
        return 0.0

    def water(self, x, y):
        return None


def files():
    return {"spaces": {"exterior": {"refs": []}}, "paths": [{"id": "p.1", "width": 160, "points": [[0, 0], [2000, 0]]}],
            "quests": [], "people": []}


def tree(i, model, lo, hi):
    return {"id": i, "base": "t:" + i, "kind": "tree", "edid": i, "model": model, "resolved": True,
            "m": xform.matrix([500, 20, 0], [0, 0, 0], 1.0), "lo": lo, "hi": hi}


def test_a_stump_in_the_way_blocks():
    got = ways.blockers(files(), [tree("stump", "test/ways/stump.nif", [-40, -40, 0], [40, 40, 120])], Flat())
    assert [b["id"] for b in got] == ["stump"]


def test_the_jungle_undergrowth_blocks_no_way(monkeypatch):
    from tools.places.look import outline
    monkeypatch.setattr(shape, "REAL", True)
    T = outline.model_tris(FERN)
    if T is None:
        pytest.skip("the model is not in this machine's profile")
    assert outline.model_tris(FERN, wood=True) is None             # leaf cards only: no wood
    lo, hi = T.reshape(-1, 3).min(0).tolist(), T.reshape(-1, 3).max(0).tolist()
    shape._MODEL.pop(FERN + shape.WOOD, None)
    assert ways.blockers(files(), [tree("fern", FERN, lo, hi)], Flat()) == []
