"""The quest check makes the scenes plugin again only when something it is made of moved, and reads back only the scenes
whose own inputs moved (tools/questform/scenes_key.py). 2026-12-25: one changed scene of 74 read all 74 back, 388 s."""
import json

from tools.questform import scenes_key as K


def _tree(tmp_path):
    forms, rum = tmp_path / "forms", tmp_path / "rumours"
    forms.mkdir(); rum.mkdir()
    for s in ("quest.scene.a", "quest.scene.b"):
        (forms / f"{s}.json").write_text(json.dumps({"id": s, "at": 1}))
    talk = tmp_path / "newworld/story/talk"; talk.mkdir(parents=True)
    (talk / "p.json").write_text("{}")
    places = tmp_path / "ArgoniaNWPlaces.esp"; places.write_bytes(b"places")
    other = tmp_path / "ArgoniaNewWorld.esm"; other.write_bytes(b"world")
    return forms, rum, talk, places, [other, places]


def test_the_plugin_stands_until_something_it_is_made_of_moves(tmp_path):
    forms, rum, talk, places, order = _tree(tmp_path)
    key = lambda: K.whole(forms, rum, places, tmp_path / "none.esp", order, tmp_path)
    k = key()
    assert key() == k
    for f, said in ((forms / "quest.scene.a.json", "{}"), (rum / "quest.main.x.json", "{}"), (talk / "p.json", "[]"),
                    (places, "moved"), (order[0], "moved")):
        f.write_text(said)
        assert (n := key()) != k, f.name
        k = n


def test_only_the_scene_whose_own_inputs_moved_is_read_back(tmp_path):
    forms, *_ = _tree(tmp_path)
    held, slices = tmp_path / "held", {"quest.scene.a": "s1", "quest.scene.b": "s2"}
    first = K.each(forms, slices)
    assert K.owed(first, held) == ["quest.scene.a", "quest.scene.b"]
    K.keep(first, held)
    assert K.owed(K.each(forms, slices), held) == []
    assert K.owed(K.each(forms, {**slices, "quest.scene.b": "a post by it moved"}), held) == ["quest.scene.b"]
    (forms / "quest.scene.a.json").write_text(json.dumps({"id": "quest.scene.a", "at": 2}))
    assert K.owed(K.each(forms, slices), held) == ["quest.scene.a"]


def test_a_place_change_no_scene_reads_leaves_the_plugin_standing(tmp_path):
    """The key held the whole places file, so any place's change seeded all 74 scenes again (2026-12-25, 204 s)."""
    from tools.tests import test_places_view_keys as V
    forms, rum, _talk, _places, order = _tree(tmp_path)
    built = V._built(tmp_path / "ArgoniaScenes.esp")
    (forms / "quest.scene.a.json").write_text('{"ref": "000A03:ArgoniaNWPlaces.esp"}')
    def key(name, **kw):
        (tmp_path / name).mkdir()
        return K.whole(forms, rum, V._wide(tmp_path / name / "ArgoniaNWPlaces.esp", **kw), built, order[:1], tmp_path)
    k = key("a")
    assert key("b", far_actor_x=60000.0) == k
    assert key("c", cont_count=5) == k
    assert key("d", named_x=60000.0) != k      # the thing the scene names, moved
