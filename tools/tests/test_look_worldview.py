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
    assert bases[0]["model"] == "a/b.nif" and bases[0]["alt_tex"][0]["shape"] == "Road:0"
    assert bases[0]["key"] == rows[0]["base"] == "Skyrim.esm:Road@world"      # the world's copy, never the mod's own base


def test_the_converter_draws_a_world_copy_in_its_stages_skin(tmp_path, monkeypatch):
    from tools.places import assets
    monkeypatch.setenv("PLACES_OUT", str(tmp_path))
    alt = [{"shape": "Road:0", "index": 0, "textures": {"diffuse": "a.dds", "normal": None}}]
    worldview.keep_swaps([{"key": "Skyrim.esm:Road@world", "alt_tex": alt}, {"key": "Skyrim.esm:Rock"}])
    got = assets.swap_of("Skyrim.esm:Road@world")
    assert [(a["shape"], a["textures"]["diffuse"]) for a in got] == [("Road:0", "a.dds")]


def _shard(d: Path, name: str, rows: list) -> None:
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_the_plants_the_stage_clears_leave_the_still(tmp_path, monkeypatch):
    monkeypatch.setattr(worldview, "FLORA", tmp_path / "flora")
    _shard(tmp_path / "flora", "cy+036.jsonl", [{"id": "a", "fid": "5b45b2"}, {"id": "b", "fid": "000001"}])
    laid = tmp_path / "laid"
    (laid / "roads").mkdir(parents=True)
    (laid / "roads/clear.json").write_text(json.dumps({"rows": {"a": 36}}))
    assert worldview.cleared([tmp_path / "none", laid]) == {"ArgoniaNewWorld.esm:5B45B2"}
    assert worldview.cleared([tmp_path / "none"]) == set()


def test_a_plant_the_road_stages_laid_goes_by_its_spot(tmp_path, monkeypatch):
    monkeypatch.setattr(worldview, "WORLD_REFS", tmp_path / "refs")
    _shard(tmp_path / "refs/roads", "cy+000.jsonl", [{"x": 10.2, "y": 20.4}])
    assert worldview.written_spots() == {worldview.spot(10.0, 20.0)}
