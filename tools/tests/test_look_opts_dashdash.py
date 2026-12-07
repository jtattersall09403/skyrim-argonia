from tools.places.look.verbs import _opts


def test_bare_double_dash_ends_flags_and_is_dropped():
    pos, o = _opts(["--why", "w", "--", "Skyrim.esm:0C227B", "helstrom.X", "-62081,46560"], {"why": True})
    assert pos == ["Skyrim.esm:0C227B", "helstrom.X", "-62081,46560"]
    assert o == {"why": "w"}


def test_words_after_double_dash_are_never_flags():
    pos, o = _opts(["a", "--", "--why"], {"why": True})
    assert pos == ["a", "--why"] and o == {}
