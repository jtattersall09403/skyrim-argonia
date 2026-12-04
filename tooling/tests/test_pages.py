"""The published pages are the lead's: a landing's gate skips them and records what is owed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gate  # noqa: E402
import pages  # noqa: E402


def test_a_landing_gate_skips_the_page_stages(monkeypatch):
    ran = []
    monkeypatch.setattr(gate, "_make", lambda s: ran.append(s) or 0)
    monkeypatch.setattr(gate.subprocess, "run", lambda *a, **k: type("R", (), {"returncode": 0})())
    monkeypatch.setenv("PAGES_DEFERRED", "1")
    gate._run(gate.Plan(full=True, reason="t"), [])
    assert "atlas" not in ran and "storyexplorer" not in ran and "consistency" in ran
    ran.clear()
    monkeypatch.delenv("PAGES_DEFERRED")
    gate._run(gate.Plan(full=True, reason="t"), [])
    assert "atlas" in ran and "storyexplorer" in ran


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
