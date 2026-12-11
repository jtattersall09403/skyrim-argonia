"""The landing gate's tests beside a change: a module's own tests, never every test sharing its file name."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_gate as g  # noqa: E402


def test_the_draft_checks_check_py_picks_its_own_tests_not_every_check_test():
    got = g.tests_for(["tools/places/draft/check.py"])
    # its own tests, and the draft package's own test (which imports it), never every check test
    assert got and all("draft_check" in t or t == "tools/tests/test_places_draft.py" for t in got)
    assert "tools/tests/test_talk_check.py" not in got and "tools/tests/test_places_check.py" not in got


def test_a_module_with_its_own_test_file_keeps_it():
    assert "tools/tests/test_places_check.py" in g.tests_for(["tools/places/check.py"])


def test_the_tables_refresh_progress_lines_are_not_files():
    """The refresh's own progress lines (a stockdb load alone) are not remade files: only its last line lists them."""
    out = "tables: only people or stock sources changed (1): stockdb load alone\n\n"
    assert g.tables_made(out) == []
    assert g.tables_made("tables: only people or stock sources changed (1): stockdb load alone\n"
                         "newworld/db/stock.csv newworld/db/wealth.json\n") == ["newworld/db/stock.csv", "newworld/db/wealth.json"]
    assert g.tables_made("") == []


def test_a_time_log_runs_no_place_check():
    assert g.places_of(["newworld/places/proving-ground/timelog.jsonl"]) == []
    # a walk's fault rows: no draft check reads them, so a ledger commit never waits minutes on a place's check
    assert g.places_of(["newworld/places/proving-ground/walk-faults.jsonl"]) == []
    assert g.places_of(["newworld/places/proving-ground/people.jsonl"]) == ["proving-ground"]


def test_a_quest_record_or_line_change_runs_the_places_promises_check():
    assert g.quest_text_changed(["newworld/story/quests/main/mn01.yaml"])
    assert g.quest_text_changed(["story/data/quest_lines/mn01.json"])
    assert not g.quest_text_changed(["tools/ArgoniaPlugin/QuestForm.cs"])


def test_the_promises_check_names_a_row_whose_quest_words_went(tmp_path):
    import json
    from tools.places import promises
    d = tmp_path / "p"
    d.mkdir()
    (d / "promises.jsonl").write_text(json.dumps({"id": "p01", "said": [{"key": "gone", "where": "MN01 stage 50 journal",
                                                                        "words": "old"}]}) + "\n")
    got = promises.said_faults("outpost-m13-m65", d)
    assert any("p01" in x and "no longer said" in x for x in got)
    assert any(x.startswith("unsaid:") for x in got)


def test_a_changed_script_picks_the_tests_that_run_it():
    """2026-12-08: tooling/land.sh changed and test_land.py, which runs it, was never picked; four tests went red."""
    assert "tooling/tests/test_land.py" in g.tests_for(["tooling/land.sh"])
    assert "tooling/tests/test_ready_build.py" in g.tests_for(["tooling/ready_build.sh"])
    assert "tooling/tests/test_land.py" in g.tests_for(["tooling/land_gate.py"])   # a module a test runs as a file


def test_a_changed_tool_data_file_picks_the_tests_that_read_it():
    """The quest form's schema gained result words; the paper playtest's test reads it and holds its handling level."""
    assert "tools/tests/test_playtest.py" in g.tests_for(["tools/questform/schema.json"])


def test_a_package_module_picks_the_packages_own_test_through_its_caller():
    """2026-12-10: draft/doors.py changed and test_places_draft.py (which reaches it through draft.check) was not run;
    it stayed red on main unseen."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import land_gate as G
    assert "tools/tests/test_places_draft.py" in G.tests_for(["tools/places/draft/doors.py"])


def test_the_shared_test_runs_every_unit_test_the_changes_reach():
    """2026-12-10: main read ready for hours with test_places_draft.py red; the shared test ran no unit test."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import land_gate as G
    many = ["tools/places/build.py", "tools/places/draft/doors.py", "tools/places/check.py", "tooling/projection.py"]
    assert len(G.tests_for(many, cap=10_000)) > G.MAX_TESTS >= len(G.tests_for(many))
    sh = (Path(__file__).resolve().parents[1] / "ready_build.sh").read_text()
    assert 'tooling/land_gate.py --tests-since "$last"' in sh


def test_a_changed_skill_picks_the_tests_that_read_it():
    """2026-12-11: text-review's SKILL.md was rewritten and test_writing_rules_source.py, which reads it, never ran."""
    assert "tools/tests/test_writing_rules_source.py" in g.tests_for([".claude/skills/text-review/SKILL.md"])
    assert "tools/tests/test_writing_rules_source.py" in g.tests_for([".claude/skills/dialogue-write/bans.yaml"])
