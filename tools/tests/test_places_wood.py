"""A tree stands in a sight line by its wood alone: model_tris(wood=True) keeps the opaque shapes (bark, a log, a
stump) and leaves out the alpha-tested cards (leaves, branches, ivy, splinters: measured on treeaspen01,
treepineforestlog01blank and cypress stump02a); spacing's Sight tests a tree's wood, and a tree with none blocks
nothing."""
import numpy as np

from tools.places import shape
from tools.places import spacing as S
from tools.places.assets import glb
from tools.places.look import outline

TRUNK = ((-30, -30, 0), (30, 30, 600))
LEAVES = ((-300, -300, 400), (300, 300, 700))


def _tree_glb(tmp_path, trunk=True):
    g = glb.Builder()
    bark = g.material({"name": "bark"})
    leaf = g.material({"name": "leaf", "alphaMode": "MASK", "alphaCutoff": 0.5})
    for name, (lo, hi), mat in (("TreeBark", TRUNK, bark), ("TreeLeaves", LEAVES, leaf))[0 if trunk else 1:]:
        P = shape.box_tris(lo, hi).reshape(-1, 3).astype(np.float32)
        g.node(name, None, [{"attributes": {"POSITION": g.accessor(P, "VEC3", minmax=True)},
                             "indices": g.accessor(np.arange(len(P), dtype=np.uint32), "SCALAR"), "material": mat, "mode": 4}])
    f = tmp_path / ("tree.glb" if trunk else "bush.glb")
    f.write_bytes(g.glb({}))
    return f


def _serve(monkeypatch, files):
    from tools.places import assets
    monkeypatch.setattr(assets, "mesh_info", lambda k, *a, **kw: {"tris": 24, "glb": str(files[k])})
    outline._TRIS.clear()


def test_wood_is_the_opaque_shapes(monkeypatch, tmp_path):
    _serve(monkeypatch, {"tree.nif": _tree_glb(tmp_path)})
    T = outline.model_tris("tree.nif", wood=True).reshape(-1, 3)
    assert np.allclose(T.min(0), TRUNK[0]) and np.allclose(T.max(0), TRUNK[1])
    A = outline.model_tris("tree.nif").reshape(-1, 3)
    assert np.allclose(A.max(0), LEAVES[1])
    outline._TRIS.clear()


def test_sight_tests_a_trees_wood_and_a_bush_of_leaves_blocks_nothing(monkeypatch, tmp_path):
    files = {"tree.nif": _tree_glb(tmp_path), "bush.nif": _tree_glb(tmp_path, trunk=False)}
    _serve(monkeypatch, files)
    monkeypatch.setenv("PLACES_OUT", str(tmp_path))
    monkeypatch.setattr(shape, "REAL", True)
    monkeypatch.setattr(shape, "_glb_key", lambda k: (k.split(".")[0] + "key", None))
    shape._MODEL.clear()
    shape._POSED.clear()

    class Flat:
        def height(self, x, y):
            return 0.0

    def piece(model, x):
        return {"id": model, "kind": "tree", "model": model, "resolved": True, "m": [[1, 0, 0, x], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                "lo": [-300, -300, 0], "hi": [300, 300, 700]}
    sight = S.Sight(Flat(), [piece("tree.nif", 1000)])
    assert sight.blocker([0, 0, 110], [2000, 0, 110]) == "tree.nif"        # through the trunk
    assert sight.blocker([0, 0, 650], [2000, 0, 650]) is None              # over the trunk, through the leaves
    bush = S.Sight(Flat(), [piece("bush.nif", 1000)])
    assert bush.blocker([0, 0, 500], [2000, 0, 500]) is None
    shape._MODEL.clear()
    shape._POSED.clear()
    outline._TRIS.clear()
