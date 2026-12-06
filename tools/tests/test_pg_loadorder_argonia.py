"""The proving ground's load order takes Argonia.esp built from the tree running it, else the main tree's."""
from tools.questform.provingground import loadorder


def test_own_build_first(tmp_path, monkeypatch):
    monkeypatch.setattr(loadorder, "REPO", tmp_path / "lane")
    monkeypatch.setattr(loadorder, "MAIN", tmp_path / "main")
    assert loadorder.argonia_esp() == tmp_path / "main/out/Argonia.esp"
    own = tmp_path / "lane/out/Argonia.esp"
    own.parent.mkdir(parents=True)
    own.write_bytes(b"TES4")
    assert loadorder.argonia_esp() == own
