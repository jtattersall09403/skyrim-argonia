

def test_the_kept_source_readings_are_checked_against_a_fresh_reading(tmp_path, monkeypatch):
    """The doors' source readings are kept across runs (15 s a Helstrom check read them afresh); the shared test reads
    them again and a difference is a red of the cache, which drops it."""
    from tools.places.draft import doors as D, rowcache
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    b = tmp_path / "bundles" / "src.x" / "spaces" / "exterior"
    b.mkdir(parents=True)
    (b.parent.parent / "bases.jsonl").write_text("")
    (b / "refs.jsonl").write_text('{"id": "d1", "kind": "door", "base": "a", "pos": [0, 0, 0]}\n')
    D._PAIRS.clear(); D._SRC.clear()
    assert D._src_index(tmp_path / "bundles") == {"d1": ("src.x", "exterior")}
    assert D.cache_verify(tmp_path / "bundles") == []
    monkeypatch.setattr(D, "_src_index_build", lambda bundles=None: {"d2": ("src.x", "exterior")})
    bad = D.cache_verify(tmp_path / "bundles")
    assert bad and "doors-src-index" in bad[0] and not (rowcache.root() / "doors-src-index").exists()
