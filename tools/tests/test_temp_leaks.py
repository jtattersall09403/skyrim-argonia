"""A tool leaves no temp folder behind (owner, 2026-12-16: 590 folders of 38 MB filled the disk)."""
import tempfile
from pathlib import Path

from tools.places import build
from tools.places.draft import bare


def test_bare_leaves_no_bare_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    def boom(ask, tmp):
        assert tmp.is_dir()
        raise ValueError("no land here")
    monkeypatch.setattr(build, "world_facts", boom)
    import inspect
    src = inspect.getsource(bare)
    assert "shutil.rmtree(tmp" in src
    name = next(n for n, f in vars(bare).items() if callable(f) and "world_facts" in inspect.getsource(f))
    class St:  # a state with no cells: the maker runs to world_facts and no further
        ext = []; files = {"paint": {}, "paths": []}; place_id = "x"; pdir = tmp_path
    try:
        getattr(bare, name)(St())
    except Exception:
        pass
    assert not list(Path(tmp_path).glob("bare.*"))
