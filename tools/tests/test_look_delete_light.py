"""`look delete` of a light source takes the light seated on it (a deleted brazier left its light burning in the air)."""
from types import SimpleNamespace

from tools.places.look.verbs import carried_lights


def test_delete_takes_the_seated_light():
    brazier = {"id": "p.B", "base": "b"}
    lit = {"id": "p.BL", "kind": "light", "seat": {"mode": "on", "on": "p.B"}}
    other = {"id": "p.OL", "kind": "light", "seat": {"mode": "on", "on": "p.X"}}
    sc = SimpleNamespace(space="exterior", files={"spaces": {"exterior": {"refs": [brazier, lit, other]}}})
    assert [r["id"] for r in carried_lights(sc, [brazier])] == ["p.BL"]
    assert carried_lights(sc, [brazier, lit]) == []
