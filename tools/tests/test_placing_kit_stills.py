"""A kit's space is drawn only furnished, and the list of loose things its builder chooses from is names and sizes."""
import json

from tools.places.placing import held, kit_stills


def test_a_bare_space_is_not_drawn(tmp_path):
    say = lambda **f: (tmp_path / "furnish.json").write_text(json.dumps(f)) and kit_stills.bare(tmp_path)
    assert kit_stills.bare(tmp_path) == "it stands bare"
    assert say(things=[dict(id="g", role="goods")]) == "it stands bare"
    assert "loose" in say(things=[dict(id="b", role="bed")])
    assert say(things=[dict(id="b", role="bed"), dict(id="g", role="goods")]) is None
    assert say(things=[dict(id="b", role="bed")], no_loose="under water") is None


def test_a_rooms_pieces_are_read_from_its_own_refs():
    rec = dict(refs=[dict(id="a", mesh="ARGCbHutInside", type="STAT", slot=None, position=[0, 0, 0], yaw=.5)])
    assert kit_stills.placements(rec) == [dict(mesh="ARGCbHutInside", type="STAT", position=[0, 0, 0], yaw=.5, scale=1.0, slot=None)]


def test_an_editors_id_is_read_as_words():
    assert held.plain("CIPHTBMRedSnapperMeat") == "red snapper meat"
    assert held.plain("FoodCarrot01") == "food carrot"
    assert held.plain("DLC2FoodAshYam") == "food ash yam"
    assert "cup" in held.casts()
