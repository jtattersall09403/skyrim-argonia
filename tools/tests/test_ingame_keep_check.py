from tools.ingame.keep_check import decide


def test_kept_when_same_build_running():
    assert decide(True, "a" * 64, "a" * 64) == (True, "a" * 12)


def test_refusals():
    assert not decide(True, "a" * 64, "a" * 64, new_game=True, proof=True)[0]
    assert "not running" in decide(False, "a", "a")[1]
    assert "holds build" in decide(True, "a" * 64, "b" * 64)[1]
    assert "unknown" in decide(True, None, "b" * 64)[1]
