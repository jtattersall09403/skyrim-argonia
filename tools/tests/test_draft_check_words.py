"""A `draft check` call that cannot run is refused before it waits for its turn on the machine."""
import pytest

from tools.places import __main__ as places
from tools.places import heavy_lock
from tools.places.draft import check


@pytest.mark.parametrize("words", [["thorn", "--only", "lights,rest"], ["thorn", "--only"], ["--help"], [], ["thorn", "gideon"]])
def test_a_call_that_cannot_run_never_asks_for_the_machine(words, monkeypatch, capsys):
    def asked(*a, **k):
        raise AssertionError("it waited for the machine")
    monkeypatch.setattr(heavy_lock, "heavy_lock", asked)
    assert places.main(["draft", "check", *words]) == 2
    assert "usage:" in capsys.readouterr().out


def test_a_good_call_is_let_through_and_an_unknown_rule_is_said():
    assert check.misasked(["thorn", "--only", "lights,rooms"]) is None
    assert check.misasked(["thorn", "--no-build"]) is None
    assert "no rule is called rest" in check.misasked(["thorn", "--only", "lights,rest"])
