"""A look verb's flags take their value after a space or joined by '=': `--stand=-76030,44240` (a value starting with
'-' can only be passed joined) once fell into the positional words, and the camera stood at the default instead."""
from tools.places.look.verbs import _opts

FLAGS = {"stand": True, "eye": False, "from": True}


def test_value_after_a_space():
    pos, o = _opts(["thing", "--stand", "100,200", "--eye"], FLAGS)
    assert pos == ["thing"] and o == {"stand": "100,200", "eye": True}


def test_value_joined_by_equals_even_when_negative():
    pos, o = _opts(["thing", "--stand=-76030,44240", "--from=sw"], FLAGS)
    assert pos == ["thing"] and o == {"stand": "-76030,44240", "from": "sw"}


def test_unknown_flag_stays_positional():
    pos, o = _opts(["thing", "--nope=1"], FLAGS)
    assert pos == ["thing", "--nope=1"] and o == {}
