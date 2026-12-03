from types import SimpleNamespace

from tools.places.look import hands


def test_a_walkway_with_a_level_deck_is_a_deck_steps_can_leave(monkeypatch):
    fake = SimpleNamespace(decks=lambda rows, bases: [], deck_rect=lambda b: (50.0, (-100.0, -20.0, 100.0, 20.0)))
    monkeypatch.setattr(hands, "_walk", lambda: fake)
    monkeypatch.setattr(hands, "platform_top", lambda b: None)
    row = {"id": "w", "base": "k", "kind": "building", "pos": [0.0, 0.0, 500.0], "scale": 1.0}
    sc = SimpleNamespace(bases={"k": {"model": "x/murkmirewalkwaylong01.nif"}})
    got = hands.decks(sc, [row])
    assert got and got[0][1] == 550.0


def test_a_carried_walk_the_source_filed_as_a_static_is_a_deck_when_named(monkeypatch):
    """Jal-Veesa's landing walk 0M1146 (MurkmireWalkwayShort02) is a static with a walk height: named to lay steps
    from, it is read for its deck; among other rows a static stays no deck."""
    fake = SimpleNamespace(decks=lambda rows, bases: [], deck_rect=lambda b: (64.0, (-448.0, -512.0, -29.0, 647.0)))
    monkeypatch.setattr(hands, "_walk", lambda: fake)
    monkeypatch.setattr(hands, "platform_top", lambda b: None)
    row = {"id": "w", "base": "k", "kind": "static", "walk": 122.0, "pos": [0.0, 0.0, 502.0], "scale": 1.0}
    sc = SimpleNamespace(bases={"k": {"model": "argonia/blackwood/walkway05.nif"}})
    assert hands.decks(sc, [row]) == []
    got = hands.decks(sc, [row], named=True)
    assert got and got[0][1] == 566.0


def test_a_walkway_whose_origin_stands_off_its_deck_reads_its_widest_level():
    """walkway05.nif's origin is at its end, past the boards: no collision over it, so the walk height read there is
    the record's top (122, its posts); the deck is the widest level of upward faces (its boards at 60 to 64), not the
    two small faces of its foot beam at -15."""
    import numpy as np
    from tools.places.draft import walk

    def quad(x0, y0, x1, y1, z):
        return [[[x0, y0, z], [x1, y0, z], [x1, y1, z]], [[x0, y0, z], [x1, y1, z], [x0, y1, z]]]
    up = np.array(quad(-448, -512, -29, 647, 64.0) + quad(-60, -40, -20, 40, -15.5), float)
    assert walk.widest_level(up) == 64.0
