"""A change to a place tool owes the proving places' checks only when their green runs loaded that module."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import every_place_stamp as E  # noqa: E402


def test_module_no_proving_place_loads_owes_nothing(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    assert E.touches_shared(["tools/places/kit_intake.py"])          # no record yet: owed, to be safe
    (tmp_path / "place-modules.json").write_text(json.dumps(
        {p: {"check": ["tools/places/check.py"], "build": ["tools/places/build.py"]} for p in E.PROVING}))
    assert not E.touches_shared(["tools/places/kit_intake.py"])
    assert E.touches_shared(["tools/places/check.py"])
    assert E.touches_shared(["newworld/sources/stock/x.json"])
