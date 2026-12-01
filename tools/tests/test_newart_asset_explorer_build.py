"""The asset explorer builds from the committed asset records, whatever data files lie beside them in
newworld/sources/art/ (a json with no `versions` is not an asset and is passed over; a record missing its id is refused
by name). Built into a temporary folder from stub models and measures at each brief's size."""
import json

import pytest

from tools.newart import asset_explorer as ae


def test_every_committed_art_file_is_an_asset_or_passed_over():
    ids = [a["id"] for a in ae.asset_records()]
    assert "faction-emblems" in ids and "stone-glaive" in ids


def test_the_page_builds_from_the_committed_records_into_a_tmp_folder(tmp_path):
    src, work = tmp_path / "src", tmp_path / "work"
    for a in ae.asset_records():
        rule, meas = a.get("size", {}), {}
        for v in a["versions"]:
            if rule.get("rule") == "length":
                size = [rule["length_m"], 1.0, rule["beam_m"]]
            elif rule.get("rule") == "across":
                size = [rule["across_m"], 1.0, rule["across_m"]]
            elif rule.get("rule") == "height":
                size = [0.2, rule["weapon_m"], 0.2]
            else:
                size = [1.0, 1.0, 1.0]
            meas[v["id"]] = {"size_m": size}
            p = src / f"models/{a['id']}.{v['id']}.gltf.json"
            p.parent.mkdir(parents=True, exist_ok=True); p.write_text("{}")
        for s in a["stages"]:
            for f, _ in s.get("images", []):
                p = src / f"img/{f}"
                p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b"x")
        (work / a["id"]).mkdir(parents=True); (work / a["id"] / "measures.json").write_text(json.dumps(meas))
    pub = ae.build(work=work, src=src, site=tmp_path / "site")
    cat = json.loads((tmp_path / "site/data/catalog.json").read_text())
    assert {a["id"] for a in cat["assets"]} == {a["id"] for a in ae.asset_records()}
    assert "index.html" in pub["files"]


def test_a_record_without_its_id_is_refused_by_name(tmp_path):
    (tmp_path / "data.json").write_text(json.dumps({"rows": []}))
    (tmp_path / "bad.json").write_text(json.dumps({"versions": [], "stages": [], "best": "x"}))
    with pytest.raises(SystemExit, match="bad.json has versions but no id"):
        ae.asset_records(tmp_path)
