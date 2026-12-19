from tools.newworld import settings_cities as sc

TEXT = """Items:
- FF0003:ArgoniaNewWorld.esm
- FF0009:ArgoniaNewWorld.esm
"""


def test_rewrite_points_each_city_at_its_marker():
    ids = sc.want({"ANW_MapMarker_archon": "FF0009", "ANW_MapMarker_black_rose": "FF0015"}, ["archon", "black-rose"])
    out = sc.rewrite(TEXT, ids)
    assert sc.held(out) == ["FF0009", "FF0015"]
    assert out.count("- FF") == 2


def test_the_lists_hold_what_the_source_names():
    import json
    src = json.loads(sc.CITIES.read_text())
    assert len(sc.held(sc.YAML.read_text())) == len(src["cities"]) == 8
    assert len(sc.held(sc.RETIRED_YAML.read_text())) == len(src["retired"]) == 7
    assert not set(src["cities"]) & set(src["retired"])
    assert src["retired_why"]


def test_check_targets_the_cities_list_and_the_retired_list(tmp_path, monkeypatch, capsys):
    import json
    src = json.loads(sc.CITIES.read_text())
    markers = {sc.marker_id(n): f"FF{i:04X}" for i, n in enumerate(src["cities"] + src["retired"])}
    for label, name, f in (("city", "cities", "c.yaml"), ("retired", "retired", "r.yaml")):
        (tmp_path / f).write_text("Items:\n" + "".join(f"- {markers[sc.marker_id(n)]}:ArgoniaNewWorld.esm\n" for n in src[name]))
    assert sc.one("check", "city", tmp_path / "c.yaml", src["cities"], markers) == 0
    assert sc.one("check", "retired", tmp_path / "r.yaml", src["retired"], markers) == 0
    (tmp_path / "r.yaml").write_text("Items:\n- FFFFFF:ArgoniaNewWorld.esm\n")
    assert sc.one("check", "retired", tmp_path / "r.yaml", src["retired"], markers) == 1


def test_missing_marker_fails():
    import pytest
    with pytest.raises(SystemExit):
        sc.want({}, ["archon"])
