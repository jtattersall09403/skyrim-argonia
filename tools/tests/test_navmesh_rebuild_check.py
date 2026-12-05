"""A navmesh check whose input rasters the tidy deleted builds them again, and says so (tools/navmesh/__main__.py)."""
import json

import pytest

from tools.navmesh import __main__ as nav


def test_check_rebuilds_gone_rasters_from_the_plugin(tmp_path, monkeypatch, capsys):
    (tmp_path / "build.json").write_text(json.dumps({"box": [1, 2, 3, 4], "plugin": "/p"}))
    calls = []

    def fake_build(out, box, plugin, run_check):
        calls.append((out, box, str(plugin), run_check))
        return {"check": {"green": True}, "times": {"check_s": 1.5}}

    monkeypatch.setattr(nav, "build", fake_build)
    assert nav.check(tmp_path) == {"green": True, "check_s": 1.5}
    assert calls == [(tmp_path, [1, 2, 3, 4], "/p", True)]
    assert "rebuilding them" in capsys.readouterr().out


def test_a_place_navmesh_names_the_place_build(tmp_path):
    (tmp_path / "build.json").write_text(json.dumps({"box": [1, 2, 3, 4]}))
    with pytest.raises(SystemExit, match="rebuild the place"):
        nav.check(tmp_path)
