"""`look <place> delete a b c` removes every thing named, or refuses the whole delete loudly (Gideon, 2026-12-20:
only the first was deleted and the rest said nothing)."""
import pytest

from tools.places.look import verbs


class _Scene:
    def __init__(self, known):
        self.known = known

    def resolve(self, name):
        if name not in self.known:
            raise KeyError(name)
        return {"name": name, "pieces": self.known[name]}


@pytest.fixture
def scene(monkeypatch):
    monkeypatch.setattr(verbs, "_rows", lambda sc, th: [{"id": i} for i in th["pieces"]])
    monkeypatch.setattr(verbs, "carried_lights", lambda sc, rows: [])
    monkeypatch.setattr(verbs, "_filed", lambda r: dict(r))
    return _Scene({"a": ["A"], "b": ["B"], "c": ["C1", "C2"], "empty": []})


def test_every_name_is_deleted(scene):
    ops = verbs._hand(scene, "delete", ["a", "b", "c"], {})
    assert [o["id"] for o in ops] == ["A", "B", "C1", "C2"] and {o["op"] for o in ops} == {"ref.remove"}


def test_a_name_with_nothing_refuses_the_whole_delete(scene):
    with pytest.raises(ValueError, match="empty has no pieces"):
        verbs._hand(scene, "delete", ["a", "empty"], {})
    with pytest.raises(KeyError):
        verbs._hand(scene, "delete", ["a", "nosuch"], {})


def test_a_name_given_twice_is_removed_once(scene):
    assert [o["id"] for o in verbs._hand(scene, "delete", ["a", "a"], {})] == ["A"]
