"""The published pages are the lead's: a landing's gate skips them and records what is owed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pages  # noqa: E402


def test_consistency_leaves_the_pages_to_the_lead(monkeypatch, tmp_path):
    from tools.newworld import consistency
    monkeypatch.setattr(consistency, "digest_stale", lambda r: [])
    monkeypatch.setenv("PAGES_DEFERRED", "1")
    assert consistency.generated_state(tmp_path) == {"digest": []}


def test_owe_records_only_what_is_behind(monkeypatch, tmp_path):
    monkeypatch.setattr(pages, "OWED", tmp_path / "owed.json")
    monkeypatch.setattr(pages, "behind", lambda t: {"atlas": "Atlas behind: x"})
    pages.owe(tmp_path)
    assert json.loads((tmp_path / "owed.json").read_text()) == {"atlas": {"why": "Atlas behind: x"}}
    assert pages.main(["status"]) == 1
    monkeypatch.setattr(pages, "behind", lambda t: {})
    pages.owe(tmp_path)
    assert pages.main(["status"]) == 0


def test_the_landing_gate_picks_few_tests_and_stops_at_its_budget(monkeypatch, capsys):
    import land_gate
    many = [f"tools/places/m{i}.py" for i in range(200)] + ["ruff.toml", "tools/__init__.py", "Makefile"]
    assert len(land_gate.tests_for(many)) <= land_gate.MAX_TESTS
    assert land_gate.tests_for(["ruff.toml", "tools/__init__.py", "Makefile", "tooling/tests/conftest.py"]) == []
    assert land_gate.step("tests", ["sleep", "5"], "x", budget=1) is False   # cut off is red, never passed
    assert "budget" in capsys.readouterr().out
