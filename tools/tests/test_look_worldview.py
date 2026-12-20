import json
from pathlib import Path

from tools.places.look import worldview


def test_spot_id_is_a_safe_place_id():
    assert worldview.spot_id(-169506, -67820) == "world.m169500_m67800"


def test_own_rows_carry_base_model_alt_and_degrees(tmp_path: Path):
    d = tmp_path / "roads"
    d.mkdir()
    (d / "bases.json").write_text(json.dumps({"schema": 1, "bases": [
        {"ref": "Skyrim.esm:Road", "alt_textures": [{"shape": "Road:0", "index": 0, "slots": ["a.dds", "a_n.dds"]}]}]}))
    (d / "cy+000.jsonl").write_text(json.dumps({"base": "Skyrim.esm:Road", "model": "a\\b.nif", "x": 10, "y": 0, "z": 5,
                                                "rx": 0.0, "ry": 0.0, "rz": 3.14159265, "scale": 1.0, "cls": "road_body"})
                                    + "\n" + json.dumps({"base": "Skyrim.esm:Road", "model": "a\\b.nif", "x": 9999, "y": 0,
                                                         "z": 5, "rx": 0, "ry": 0, "rz": 0, "scale": 1.0}) + "\n")
    rows, bases = worldview.own_rows([tmp_path], 0, 0, 100)
    assert len(rows) == 1 and abs(rows[0]["rot"][2] - 3.14159265) < 1e-6
    assert bases[0]["model"] == "a/b.nif" and bases[0]["alt_tex"][0]["shape"] == "Road"
