"""A light whose base no source of the place holds is known from the catalogue's own list of lights."""
import json

from tools.places import draft_bundle as D


def test_the_catalogue_knows_its_lights(monkeypatch, tmp_path):
    (tmp_path / "bases.jsonl").write_text(json.dumps({"key": "Skyrim.esm:000001", "edid": "A", "type": "STAT"}) + "\n")
    (tmp_path / "lights.jsonl").write_text(json.dumps({"key": "Skyrim.esm:0655EC", "type": "Light", "kind": "light",
                                                       "light": {"radius": 256}}) + "\n")
    D._catalogue.clear()
    assert D.catalogue(tmp_path / "bases.jsonl")["Skyrim.esm:0655EC"]["light"]["radius"] == 256
    D._catalogue.clear()
