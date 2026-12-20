"""db-water rewrites its two tables alone (tools/newworld/water_db.py water_only, the rebuild's db-water stage)."""
import json
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_water_only_rewrites_its_two_tables_and_nothing_else(tmp_path, monkeypatch):
    from tools.newworld import water_db
    from tools.newworld import frame as f
    root, out = tmp_path / "newworld", tmp_path / "out"
    shutil.copytree(REPO / "newworld/story/data/db", root / "story/data/db")
    shutil.copy(REPO / "newworld/story/data/schema.sql", root / "story/data/schema.sql")
    tb = json.loads((root / "story/data/db/terrain_build.jsonl").read_text().splitlines()[0])
    body = json.loads((root / "story/data/db/water_body.jsonl").read_text().splitlines()[0])
    (out / "terrain").mkdir(parents=True)
    (out / "terrain/build.json").write_text(json.dumps(dict(tb, id="T2")))
    (out / "water_classified.json").write_text(json.dumps([dict(body, id="wb-new", flows=body["flows"], flow_deg=None,
                                                                 set_by="derived", why="a test")]))
    monkeypatch.setattr(f, "ROOT", root)
    monkeypatch.setattr(f, "OUT", out)
    before = {p.name: p.read_bytes() for p in (root / "story/data/db").glob("*.jsonl")}
    water_db.water_only()
    after = {p.name: p.read_bytes() for p in (root / "story/data/db").glob("*.jsonl")}
    assert {n for n in before if before[n] != after.get(n)} == {"terrain_build.jsonl", "water_body.jsonl"}
    assert [json.loads(x)["id"] for x in after["water_body.jsonl"].decode().splitlines()] == ["wb-new"]
    assert json.loads(after["terrain_build.jsonl"].decode().splitlines()[0])["id"] == "T2"
