"""The landing gate's tests beside a change: a module's own tests, never every test sharing its file name."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_gate as g  # noqa: E402


def test_the_draft_checks_check_py_picks_its_own_tests_not_every_check_test():
    got = [t for t in g.tests_for(["tools/places/draft/check.py"]) if t not in g.SWEEPS]
    # its own tests, the draft package's own test (which imports it) and that of the module beside it which calls it, never
    # every check test
    assert got and all("draft_check" in t or t in ("tools/tests/test_places_draft.py", "tools/tests/test_draft_whole.py") for t in got)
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
    assert 'tooling/land_gate.py --tests-since "$tsince"' in sh


def test_a_changed_skill_picks_the_tests_that_read_it():
    """2026-12-11: text-review's SKILL.md was rewritten and test_writing_rules_source.py, which reads it, never ran."""
    assert "tools/tests/test_writing_rules_source.py" in g.tests_for([".claude/skills/text-review/SKILL.md"])
    assert "tools/tests/test_writing_rules_source.py" in g.tests_for([".claude/skills/dialogue-write/bans.yaml"])


def test_a_database_change_remakes_the_story_digest():
    """A table, the schema or the generator changed: the gate remakes story/design/world (the deploy check found it
    behind after a stock change landed)."""
    assert g.digest_sources_changed(["newworld/story/data/db/stock_loose.jsonl"])
    assert g.digest_sources_changed(["newworld/story/data/schema.sql"])
    assert g.digest_sources_changed(["tools/newworld/story_digest.py"])
    assert not g.digest_sources_changed(["newworld/places/helstrom/place.json"])


def test_a_world_source_picks_its_readers_tests_and_the_pin_keyed_by_it():
    """An ecology roster changed and the soundscape's generated design went stale unseen; a place's stock source
    changed and the six places' stock pin went stale unseen."""
    assert "tools/tests/test_newworld_soundscape.py" in g.tests_for(["newworld/sources/ecology/regions/cape-percar.json"])
    assert "tools/tests/test_stock_ladder.py" in g.tests_for(["newworld/sources/stock/places/helstrom.json"])


def test_any_code_or_doc_change_runs_the_repo_sweeps():
    got = g.tests_for(["tools/places/check.py"])
    assert all(s in got for s in g.SWEEPS)
    assert not any(s in g.tests_for(["newworld/places/helstrom/timelog.jsonl"]) for s in g.SWEEPS)


def test_parse_faults_skips_a_deleted_data_file(tmp_path, monkeypatch):
    """A stage that removes a data file (the markers stage emptying the marker plugin) leaves nothing to parse."""
    import land_gate as g
    monkeypatch.setattr(g, "REPO", tmp_path)
    (tmp_path / "bad.json").write_text("{")
    assert g.parse_faults(["gone/RecordData.yaml", "gone.json"]) == []
    assert g.parse_faults(["bad.json"])


def test_under_the_cap_the_tests_most_changes_reach_go_first():
    """red-be2414's cure changed records_jobs.sh, projection.py and land_gate.py among seven paths; the cap kept the
    first twelve in path order and test_papyrus_walk_live.py, which runs records_jobs.sh, went red on main."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import land_gate as G
    paths = ["tooling/projection.py", "tooling/tick_readings.py", "tooling/land_gate.py", "tools/ingame/walklist.py",
             "infra/gpu-box/records_jobs.sh", "tooling/card_marks.py", "tools/tests/test_walk_end.py"]
    assert len(G.tests_for(paths, cap=10_000)) > G.MAX_TESTS
    assert "tooling/tests/test_papyrus_walk_live.py" in G.tests_for(paths)
    assert "tooling/tests/test_papyrus_walk_live.py" in G.tests_for(["tooling/projection.py"], cap=10_000)


def test_a_gate_file_change_runs_the_landing_tests_whatever_the_cap():
    """red-8a4f73: a land_gate.py change among nineteen paths had test_land.py cut by the count cap and landed red."""
    paths = ["tooling/land_gate.py", "infra/gpu-box/places_deploy.sh", "infra/gpu-box/deploy_keys.sh",
             "tools/places/build.py", "tools/places/check.py", "tools/places/refresh.py", "tooling/deploy_check.py",
             "tools/output_versions.py", "docs/design/gate.md"]
    got = g.tests_for(paths)
    assert "tooling/tests/test_land.py" in got and "tooling/tests/test_land_gate_picks.py" in got
    # past the cap stand only what runs whatever the cap: the sweeps, the landing's tests, a changed script's readers
    kept = [t for t in got if "test_land" in t or t in g.SWEEPS
            or any(sc in (g.REPO / t).read_text(errors="ignore") for sc in paths if sc.endswith(".sh"))]
    assert len(got) <= max(g.MAX_TESTS, len(kept))


def test_a_changed_script_runs_the_tests_that_read_it_whatever_the_cap():
    """red-3098b8: plugin.sh's quests step moved among many paths; test_update_play_machine.py, which reads the script by
    its path, was cut by the count cap and landed red."""
    paths = ["tools/ArgoniaPlugin/plugin.sh", "tooling/land_gate.py", "infra/gpu-box/places_deploy.sh",
             "infra/gpu-box/deploy_keys.sh", "tools/places/build.py", "tools/places/check.py", "tools/places/refresh.py",
             "tooling/deploy_check.py", "tools/output_versions.py", "tooling/projection.py", "tooling/tick_readings.py",
             "tools/ingame/walklist.py", "tooling/card_marks.py"]
    assert "tooling/tests/test_update_play_machine.py" in g.tests_for(paths)


def test_a_stand_rule_or_trader_list_change_checks_every_places_stands():
    assert g.stands_changed(["tools/places/displays.py"])
    assert g.stands_changed(["newworld/sources/stock/places/outpost-m13-m65.json"])
    assert not g.stands_changed(["newworld/sources/research/places/northwest.json", "tools/places/check.py"])


def test_a_changed_script_picks_every_reader_up_to_the_shared_script_bound(tmp_path, monkeypatch):
    """A sixth test naming a script once switched the pick off (the bound was five) and the rule went red on main."""
    (tmp_path / "tooling/tests").mkdir(parents=True)
    for i in range(g.READERS_MAX):
        (tmp_path / f"tooling/tests/test_r{i}.py").write_text('"tools/x/run.sh"')
    monkeypatch.setattr(g, "REPO", tmp_path)
    monkeypatch.setattr(g, "TEST_DIRS", ("tooling/tests",))
    monkeypatch.setattr(g, "MAX_TESTS", 2)
    got = g.tests_for(["tools/x/run.sh"])
    assert all(f"tooling/tests/test_r{i}.py" in got for i in range(g.READERS_MAX))


def test_a_test_the_shared_test_recorded_red_on_main_never_stops_a_lane_that_did_not_change_it(tmp_path, monkeypatch):
    """2026-12-15: test_newworld_worldfile.py, red on main from another lane's landing, stopped every lane whose change
    reached it (250 s a try). The lane's own change to that test, or a record of a commit the lane does not stand on,
    leaves it in."""
    import json
    import subprocess
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=g.REPO, capture_output=True, text=True).stdout.strip()
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    (tmp_path / "tests-judged.json").write_text(json.dumps({"commit": head, "red": ["tools/tests/test_x.py"]}))
    assert g.mains_red(["tools/a.py"]) == {"tools/tests/test_x.py": head}
    assert g.mains_red(["tools/tests/test_x.py"]) == {}
    (tmp_path / "tests-judged.json").write_text(json.dumps({"commit": "0" * 40, "red": ["tools/tests/test_x.py"]}))
    assert g.mains_red(["tools/a.py"]) == {}


def test_a_step_of_the_place_tools_is_not_asked_in_a_tree_without_them(tmp_path, monkeypatch):
    """A test's own small repo has no tools/places: every `-m tools...` step could only fail there on its import, and
    one added without a guard reddened test_land.py on main (c12553da2)."""
    monkeypatch.setattr(g, "REPO", tmp_path)
    cmd = [sys.executable, "-m", "tools.places.sources_in_use"]
    assert g.step("sources in use", cmd, "")
    (tmp_path / "tools/places").mkdir(parents=True)
    assert not g.place_tool_absent(cmd) and not g.place_tool_absent(["bash", "x.sh"])


def test_a_stock_source_or_a_people_source_picks_its_place(tmp_path, monkeypatch):
    """Goods are written outside the place's folder: a change of them alone picked no place, and wrong wares reached main."""
    monkeypatch.setattr(g, "REPO", tmp_path)
    for f in ("newworld/sources/stock/places/a.json", "newworld/sources/stock/places/b.json", "newworld/places/a/place.json"):
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text("{}")
    assert g.stocked(["newworld/sources/stock/places/a.json"]) == ["a"]
    assert g.stocked(["newworld/sources/people/b.json", "newworld/sources/people/none.json"]) == ["b"]
    assert g.places_of(["newworld/sources/stock/places/a.json", "newworld/sources/people/b.json"]) == ["a"]


def test_a_module_picks_the_tests_of_the_module_beside_it_that_calls_it():
    """2026-12-25: a rule added to questform/rules.py refused every sketch with a door: only the sketch's own test reads one."""
    assert "tools/tests/test_questform_sketch.py" in g.tests_for(["tools/questform/rules.py"])


def test_a_change_of_the_mesh_code_runs_the_test_that_reads_it():
    """A kept walking mesh stands by a declared version: every file its row states picks the test, under any cap."""
    for p in ("tools/navmesh/bsa.py", "tools/navmesh/ArgoniaNav/Program.cs", "tools/places/build.py"):
        assert g.MADE_BY_TEST in g.tests_for([p], cap=0), p
    assert g.MADE_BY_TEST not in g.tests_for(["tools/places/check.py"], cap=0)


def test_mesh_code_changed_with_no_word_of_it_stops_the_lane_that_changed_it_alone(monkeypatch, capsys):
    """On trial or not: a kept walking mesh stands by its declared version (tools/places/meshcode.py)."""
    said = {"rc": 0, "out": "tools/navmesh/bsa.py\ntools/navmesh/ArgoniaNav/*.cs*\n"}
    ran = []
    monkeypatch.setattr(g.subprocess, "run", lambda *a, **k: ran.append(a) or g.subprocess.CompletedProcess(a, said["rc"], said["out"], "Boom"))
    assert g.mesh_stated(["tools/places/check.py"]) and not ran                      # no mesh code: nothing runs
    assert not g.mesh_stated(["tools/navmesh/bsa.py"], "abc1") and "same" in capsys.readouterr().out
    assert "told" in ran[-1][0][2] and ran[-1][0][3:] == ["abc1", "tools/navmesh/bsa.py"]      # the file, function and lines are asked for
    assert not g.mesh_stated(["tools/navmesh/ArgoniaNav/Program.cs"])
    capsys.readouterr()
    assert g.mesh_stated(["tools/navmesh/stitch.py"]) and "main's own" in capsys.readouterr().out
    said["out"] = "\n"
    assert g.mesh_stated(["tools/navmesh/bsa.py"])
    said["rc"] = 1
    assert not g.mesh_stated(["tools/navmesh/bsa.py"])                               # code that cannot be read is no pass
