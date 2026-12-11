"""The shared test makes every kept result afresh: one a lane reused that differs is a red of the cache, dropped."""
from tools.places.draft import rowcache


def test_a_kept_result_that_differs_from_a_fresh_one_is_a_red_and_is_dropped(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    monkeypatch.delenv("ARGONIA_ROWCACHE_VERIFY", raising=False)
    assert rowcache.cached("x", lambda: 1, args=["a"], pickled=True) == 1
    assert rowcache.cached("x", lambda: 2, args=["a"], pickled=True) == 1      # a lane reuses the kept result
    reds = tmp_path / "reds.txt"
    monkeypatch.setenv("ARGONIA_ROWCACHE_VERIFY", "1")
    monkeypatch.setenv("ARGONIA_ROWCACHE_REDS", str(reds))
    assert rowcache.cached("x", lambda: 2, args=["a"], pickled=True) == 2      # the shared test makes it afresh
    assert "x: a kept result differs" in reds.read_text()
    monkeypatch.delenv("ARGONIA_ROWCACHE_VERIFY")
    assert rowcache.cached("x", lambda: 3, args=["a"], pickled=True) == 2      # the fresh one is kept now
    reds.unlink()
    monkeypatch.setenv("ARGONIA_ROWCACHE_VERIFY", "1")
    rowcache.cached("x", lambda: 2, args=["a"], pickled=True)
    assert not reds.exists()                                                    # the same: no red


def test_a_result_holding_its_timings_is_refused(tmp_path, monkeypatch):
    """build-navmesh kept its nav.build timings (inputs_s 8.8 then 5.1): the shared test's fresh copy never matched."""
    import pytest
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    with pytest.raises(ValueError, match="timings"):
        rowcache.cached("n", lambda: ([], {"box": [0], "times": {"recast_s": 8.2}}), args=["a"], pickled=True)
