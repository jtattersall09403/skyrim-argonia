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


def test_a_places_plugin_mastering_argonia_esp_loads_after_it(tmp_path, monkeypatch):
    """Gideon's court mage sells Argonia.esp's spell tomes, so its places plugin masters Argonia.esp: the scenes and
    quests builds load Argonia.esp before the world file and the places plugin, as the play machine does."""
    from tools.navmesh import esm
    from tools.places import build
    monkeypatch.setattr(loadorder, "REPO", tmp_path / "lane")
    arg = tmp_path / "lane/out/Argonia.esp"
    arg.parent.mkdir(parents=True)
    arg.write_bytes(b"TES4")
    (tmp_path / "w").mkdir()
    (tmp_path / "p").mkdir()
    (tmp_path / "p/ArgoniaNWPlaces.esp").write_bytes(b"TES4")
    masters = {"Argonia.esp": ["Skyrim.esm"], "ArgoniaNWPlaces.esp": ["Skyrim.esm", "Argonia.esp", "ArgoniaNewWorld.esm"]}
    monkeypatch.setattr(esm, "masters", lambda p: masters[p.name])
    monkeypatch.setattr(build, "_plugin_path", lambda m: tmp_path / "data" / m)
    got = [p.name for p in loadorder.order(tmp_path / "w", tmp_path / "p")]
    assert got.count("Argonia.esp") == 1
    assert got.index("Argonia.esp") < got.index("ArgoniaNewWorld.esm") < got.index("ArgoniaNWPlaces.esp")
