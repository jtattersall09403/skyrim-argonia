"""The lane check asks each world stage that reads a changed file whether its reads still name all its code."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tooling"))
import land_gate  # noqa: E402


def test_a_changed_stage_tool_has_its_stage_asked_what_it_reads():
    """2026-12-23: smithing.py began to import rowcache.py and no lane check asked its stage."""
    assert {"smithing", "esm"} <= set(land_gate.world_stages_of(["tools/newworld/world/smithing.py"]))
    assert "smithing" in land_gate.world_stages_of(["tools/places/draft/rowcache.py"])


def test_a_place_file_or_a_doc_asks_no_stage():
    assert land_gate.world_stages_of(["newworld/places/helstrom/refs.jsonl", "docs/PLAN.md"]) == []
