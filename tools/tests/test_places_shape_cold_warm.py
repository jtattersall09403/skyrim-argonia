"""tools/places/shape.py: a model read for the first time (cache empty) is the model every later run reads (cache kept):
the same cloud, normals and columns, so a check gives the same verdict cold and warm."""
import numpy as np

from tools.places import shape


def _fence_tris():
    # a slanted slab: faces of several normals, so the thinned cloud and its stored normals differ from the full ones
    a = shape.box_tris((0, 0, 0), (300, 12, 90))
    b = a.copy()
    b[:, :, 2] += b[:, :, 0] * 0.2
    return np.concatenate([a, b + np.array([0, 40, 0])])


def _read(monkeypatch, tmp_path, tris, fresh_memory=True):
    monkeypatch.setenv("PLACES_OUT", str(tmp_path))
    monkeypatch.setattr(shape, "REAL", True)
    monkeypatch.setattr(shape, "_glb_key", lambda k: ("fencekey", None))
    from tools.places.look import outline
    monkeypatch.setattr(outline, "model_tris", lambda k: tris)
    shape._MODEL.clear()
    shape._POSED.clear()
    m = shape.model("fence.nif")
    return m, m.P.copy(), m.N.copy(), m.cols.copy(), m.D[0].copy(), m.D[1].copy()


def test_first_read_is_the_kept_read(monkeypatch, tmp_path):
    cold = _read(monkeypatch, tmp_path, _fence_tris())          # nothing kept: made and written
    assert (tmp_path / "shapes" / f"v{shape.VERSION}" / "fencekey.npz").exists()
    warm = _read(monkeypatch, tmp_path, None)                   # kept: read back (the mesh is not read again)
    for a, b in zip(cold[1:], warm[1:]):
        assert a.shape == b.shape and np.array_equal(a, b)
    assert cold[0].spacing == warm[0].spacing


def test_a_read_model_keeps_no_file_open(monkeypatch, tmp_path):
    import os
    _read(monkeypatch, tmp_path, _fence_tris())                 # made and kept
    fd = "/proc/self/fd"
    before = len(os.listdir(fd))
    _read(monkeypatch, tmp_path, _fence_tris())                 # read back from its kept file, the cloud too
    assert len(os.listdir(fd)) == before


def test_a_kept_file_tidied_away_under_a_run_is_made_again(monkeypatch, tmp_path):
    want = _read(monkeypatch, tmp_path, _fence_tris())
    shape._MODEL.clear()
    m = shape.model("fence.nif")
    (tmp_path / "shapes" / f"v{shape.VERSION}" / "fencekey.npz").unlink()
    assert np.array_equal(m.P, want[1])
