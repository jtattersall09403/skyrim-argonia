"""Our own bases cut the walking mesh by their models' collision, as the source pieces they copy do: ArgoniaOwn.esp is
built with the places and is never in the game's data, so its bases are looked up in own_bases, not by MODL."""
import pytest

from tools.places import build, own_bases


def test_every_own_base_has_a_collide_key():
    own = build.own_collision_models()
    assert own["000A27:ArgoniaOwn.esp"] == own_bases.STATICS[own_bases.MUD_DWELLING_ENTRANCE]["model"]
    assert len(own) == len(own_bases.own_rows())


def test_an_own_entrance_cuts_as_its_source_does():
    from tools.navmesh.__main__ import game_data
    if not (game_data() / "Black Marsh.esm").exists():
        pytest.skip("no game data on this machine")
    row = {"pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0, "formKey": "x", "box": None}
    own, t_own = build.place_collide([dict(row, base="000A27:ArgoniaOwn.esp")])
    src, _ = build.place_collide([dict(row, base="1D90E4:Black Marsh.esm")])
    assert t_own["no_base"] == 0 and len(own) == len(src) > 0
