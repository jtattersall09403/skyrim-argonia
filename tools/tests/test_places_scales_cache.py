"""The source-scale index is read from its disk cache while no source refs file changed, and remade when one does."""
import json

from tools.places.draft import scales as S


def test_the_index_cache_follows_the_refs_files(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_CACHE", str(tmp_path / "cache"))
    f = tmp_path / "b/src.x/spaces/exterior/refs.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"id": "r1", "base": "B", "scale": 2}) + "\n")
    for want in (2.0, 2.0, 3.0):
        if want == 3.0:
            f.write_text(json.dumps({"id": "r1", "base": "B", "scale": 3}) + "\n")
        S._BY_ID.clear()
        S._BY_BASE.clear()
        S._READ.clear()
        assert S.source_scale("B", tmp_path / "b") == want
    assert len(list((tmp_path / "cache").glob("scales-*.json"))) == 1


def test_a_scale_accepted_after_looking_no_longer_fails_and_a_stale_row_does(tmp_path, monkeypatch):
    from tools.places import accept
    monkeypatch.setattr(accept, "STILLS", tmp_path / "stills")
    still = tmp_path / "stills" / "p" / "a.png"
    still.parent.mkdir(parents=True)
    still.write_bytes(b"png")
    found = ["piece Black Marsh.esm:1BEB4D (Skyrim.esm:097F54): scale 0.75, its source ref Black Marsh.esm:1BEB4D stands at 0.69",
             "piece p.POST (K:1): added building at scale 1, the sources place its base at 0.41 x2"]
    assert S.key_of(found[0]) == "scale Black Marsh.esm:1BEB4D"
    row = {"check": "scales", "ids": ["Black Marsh.esm:1BEB4D"], "still": str(still),
           "why": "the owner set the two sacks to this size himself, so it stays"}
    (tmp_path / "place.json").write_text(json.dumps({"draft": {"accepted_checks": [row]}}))
    assert S.ratchet(found, tmp_path) == found[1:]
    (tmp_path / "place.json").write_text(json.dumps({"draft": {"accepted_checks": [dict(row, ids=["p.GONE"])]}}))
    got = S.ratchet(found, tmp_path)
    assert found[0] in got and any("stale accepted entry scales" in f for f in got)


def test_an_owed_row_keyed_by_the_first_word_of_a_spaced_id_still_holds(tmp_path):
    f = "piece King of the Murkmire.esp:1C1D25 (K:08EAD6): scale 1.35, its source ref King of the Murkmire.esp:1C1D25 stands at 1.39"
    (tmp_path / S.OWED).write_text(json.dumps({"key": "scale King"}) + "\n")
    assert S.ratchet([f], tmp_path) == []
