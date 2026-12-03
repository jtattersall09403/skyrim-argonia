"""A piece of a base no bundle holds yet is read from the catalogue, not reported as a missing base."""
from tools.places.look.scene import fill_from_catalogue


def test_fills_only_what_the_bundles_lack():
    bases = {"A:1": {"key": "A:1", "edid": "Old"}}
    cat = {"A:1": {"key": "A:1", "edid": "Catalogue"}, "B:2": {"key": "B:2", "edid": "Boat"}}
    got = fill_from_catalogue(bases, {"A:1", "B:2", "C:3"}, cat)
    assert got == ["B:2"]
    assert bases["A:1"]["edid"] == "Old"       # a bundle's row is never replaced
    assert bases["B:2"]["edid"] == "Boat"
    assert "C:3" not in bases                  # in no catalogue either: still missing


def test_nothing_wanted_reads_no_catalogue():
    assert fill_from_catalogue({"A:1": {}}, {"A:1"}, catalogue=None) == []


def test_an_idle_marker_has_no_model_and_is_kept_as_a_marker(tmp_path):
    import json
    from tools.places.assets.catalogue import descriptor, kind
    from tools.places.draft import io
    b = {"key": "Skyrim.esm:0A0B0C", "edid": "WarmHandsIdleMarker", "type": "IDLM", "name": None, "model": None,
         "bounds": None, "plugin": "Skyrim.esm", "keywords": []}
    assert kind(b) == "marker" and "idle marker" in descriptor(b, "Skyrim")
    (tmp_path / "bases.jsonl").write_text(json.dumps(dict(b, kind="marker", has_model=False)) + "\n")
    got = io.catalogue_bases({b["key"]}, tmp_path / "bases.jsonl")
    assert got[b["key"]]["edid"] == "WarmHandsIdleMarker" and got[b["key"]]["has_model"] is False
