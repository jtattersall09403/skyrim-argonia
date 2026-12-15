from tools.newworld import settings_cities as sc

TEXT = """    Objects:
      - Name: ''
        Object: FF0003:ArgoniaNewWorld.esm
      - Name: ''
        Object: FF0009:ArgoniaNewWorld.esm
"""


def test_rewrite_points_each_city_at_its_marker():
    ids = sc.want({"ANW_MapMarker_archon": "FF0009", "ANW_MapMarker_black_rose": "FF0015"}, ["archon", "black-rose"])
    out = sc.rewrite(TEXT, ids)
    assert sc.held(out) == ["FF0009", "FF0015"]
    assert out.count("Name: ''") == 2


def test_missing_marker_fails():
    import pytest
    with pytest.raises(SystemExit):
        sc.want({}, ["archon"])
