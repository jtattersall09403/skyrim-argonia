"""A bunk built into a room's own model is a bed people sleep in."""
import json

from tools.places import kit_beds


def test_rows_on_a_built_bed_become_furniture_once(tmp_path):
    (tmp_path / "spaces/Ward").mkdir(parents=True)
    (tmp_path / "place.json").write_text(json.dumps({"kit": {"built_beds": [{"form": "x:Bunk", "lie": {}, "enter": []}]}}))
    f = tmp_path / "spaces/Ward/refs.jsonl"
    f.write_text("".join(json.dumps({"id": i, "base": b, "kind": "static"}) + "\n" for i, b in (("a", "bunk"), ("b", "wall"))))
    said = []

    def take_in(rows):
        said.append(rows)
        return {"x:Bunk": "bunk"}, {}
    assert kit_beds.take(tmp_path, take_in) == {"Ward": 1}
    assert kit_beds.take(tmp_path, take_in) == {}
    assert said[0]["x:Bunk"]["kind"] == "bed"
    assert [json.loads(x)["kind"] for x in f.read_text().splitlines()] == ["furniture", "static"]
