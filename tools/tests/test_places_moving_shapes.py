"""A shape that moves on its own (a rock's circling birds: rockl01.nif holds a 330 by 425 unit rock and three
animated birds whose rest pose is 3,000 units out) is not where the model stands: model_tris, the stored bounds and
so the shape cloud leave it out; and the shape index never serves a key made from another source or converter."""
import numpy as np

from tools.places import shape
from tools.places.assets import glb, nifglb
from tools.places.look import outline

# rockl01.nif's numbers: the rock's extent, and one bird's rest-pose offset
ROCK = ((-165.28, -208.93, -59.63), (167.99, 217.23, 229.35))
BIRD_AT = (2919.18, -26.07, 891.35)


def _box(lo, hi):
    T = shape.box_tris(lo, hi)
    P = T.reshape(-1, 3).astype(np.float32)
    return P, np.arange(len(P), dtype=np.uint32)


def _rock_glb(tmp_path):
    g = glb.Builder()
    mat = g.material({"name": "m"})
    for name, (lo, hi), matrix, extras in (
            ("birdOPreyRoot03", ROCK, None, {}),
            ("BirdOPreyBody03:0", ((-40, -92, -14), (40, 48, 5)), [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, *BIRD_AT, 1], {"moves": True})):
        P, I = _box(lo, hi)
        g.node(name, matrix, [{"attributes": {"POSITION": g.accessor(P, "VEC3", minmax=True)},
                               "indices": g.accessor(I, "SCALAR"), "material": mat, "mode": 4}], extras)
    f = tmp_path / "rock.glb"
    f.write_bytes(g.glb({}))
    return f


def test_model_tris_leaves_out_the_birds(monkeypatch, tmp_path):
    f = _rock_glb(tmp_path)
    from tools.places import assets
    monkeypatch.setattr(assets, "mesh_info", lambda k, *a, **kw: {"tris": 24, "glb": str(f)})
    outline._TRIS.clear()
    T = outline.model_tris("landscape/rocks/rockl01.nif").reshape(-1, 3)
    outline._TRIS.clear()
    assert np.allclose(T.min(0), ROCK[0], atol=0.1) and np.allclose(T.max(0), ROCK[1], atol=0.1)


def test_bounds_leave_out_what_moves():
    rock = {"P": np.array(ROCK, np.float32), "m": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]}
    bird = {"P": np.zeros((1, 3), np.float32), "m": [1, 0, 0, BIRD_AT[0], 0, 1, 0, BIRD_AT[1], 0, 0, 1, BIRD_AT[2]], "moves": True}
    assert nifglb.bounds([rock, bird])[1][0] < 200
    assert nifglb.bounds([bird])[1][0] > 2900       # nothing else drawn: the moving shape is the model


def test_index_never_serves_a_key_made_from_another_source(monkeypatch, tmp_path):
    monkeypatch.setenv("PLACES_OUT", str(tmp_path))
    monkeypatch.setattr(shape, "_INDEX", {"rock.nif": {"key": "old", "from": [["bsa", "a.bsa", 1], 11]}})
    monkeypatch.setattr(shape, "_made_from", lambda m: [["loose", "rock.nif", 9, 9], 11])
    (tmp_path / "shapes" / f"v{shape.VERSION}").mkdir(parents=True)
    (tmp_path / "shapes" / f"v{shape.VERSION}" / "old.npz").write_bytes(b"x")
    monkeypatch.setattr(shape, "_glb_key_fresh", lambda m: ("new", None))
    assert shape._glb_key("rock.nif") == ("new", None)
    assert shape._INDEX["rock.nif"] == {"key": "new", "from": [["loose", "rock.nif", 9, 9], 11]}
    monkeypatch.setattr(shape, "_INDEX", {"rock.nif": "old"})   # an entry of the old form is never trusted
    assert shape._index_key("rock.nif") is None
