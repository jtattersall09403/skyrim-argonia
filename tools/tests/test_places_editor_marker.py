"""A furniture marker the game never draws (its every shape an EditorMarker) is judged neither floating nor buried
(tools/places/look/geom.py `editor_only`), so `draft check` and `look probe --all` leave it alone."""
from tools.places import assets
from tools.places.look import geom


def _info(model, **_):
    if "hammertable" in model:
        return {"materials": [{"shape": "EditorMarker"}]}
    return {"materials": [{"shape": "Crate01:0"}, {"shape": "EditorMarker"}]}


def test_only_an_all_marker_model_is_editor_only(monkeypatch):
    monkeypatch.setattr(assets, "mesh_info", _info)
    monkeypatch.setattr(geom, "_EDITOR_ONLY", {})
    assert geom.editor_only("test/editor_marker/hammertablemarker.nif")
    assert not geom.editor_only("test/editor_marker/crate.nif")        # a crate with a marker beside its body shows


def test_a_model_that_does_not_read_is_not_editor_only(monkeypatch):
    def boom(model, **_):
        raise OSError("unread")
    monkeypatch.setattr(assets, "mesh_info", boom)
    monkeypatch.setattr(geom, "_EDITOR_ONLY", {})
    assert not geom.editor_only("test/editor_marker/unread.nif")
