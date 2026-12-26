"""A piece whose own place is taken is moved along its own floor, never down into a pit or up on a stand."""
from types import SimpleNamespace as N

import pytest

pytest.importorskip("shapely")
from tools.places.placing import gives


def thing(z):
    return N(pose=[1.0, 1.0, z, 0.0])


def test_a_chest_is_not_moved_to_another_level(monkeypatch):
    row = dict(id="chest", piece="locked chest", role="container", must=True, put={"against": "n", "in": "stand"})
    room = N(pieces={"locked chest": {}}, things={}, parts={"stand": {"at": [0, 0, 1.2]}})
    monkeypatch.setattr(gives, "wall_places", lambda *_a: [({"against": "s"}, thing(0.0)), ({"against": "e"}, thing(1.2))])
    why = {"chest": "taken"}
    got = gives.elsewhere(room, [row], why)
    assert room.things["chest"].pose[2] == 1.2 and not why and got == [row]
    room.things.clear()
    monkeypatch.setattr(gives, "wall_places", lambda *_a: [({"against": "s"}, thing(0.0))])
    assert gives.elsewhere(room, [row], {"chest": "taken"}) == [row] and not room.things
