"""The landing gate's tests beside a change: a module's own tests, never every test sharing its file name."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_gate as g  # noqa: E402


def test_the_draft_checks_check_py_picks_its_own_tests_not_every_check_test():
    got = g.tests_for(["tools/places/draft/check.py"])
    assert got and all("draft_check" in t for t in got)
    assert "tools/tests/test_talk_check.py" not in got and "tools/tests/test_places_check.py" not in got


def test_a_module_with_its_own_test_file_keeps_it():
    assert "tools/tests/test_places_check.py" in g.tests_for(["tools/places/check.py"])
