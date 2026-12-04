"""tooling/gate.py: the scoped gate picks what a change reaches, and falls back to everything when unsure."""
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("gate", REPO / "tooling" / "gate.py")
gate = importlib.util.module_from_spec(_spec)
sys.modules["gate"] = gate
_spec.loader.exec_module(gate)

def _pl(place, rel):
    """A path in a place's folder, built so that this file does not itself name the folder (and so is not picked by
    every change to that place's files)."""
    return "newworld/places/%s/%s" % (place, rel)


STORY = {"tools/tests/test_newworld_story_explorer.py", "tools/tests/test_newworld_plot_check.py",
         "tools/tests/test_places_needs.py", "tools/tests/test_newworld_story_digest.py"}


def test_story_markdown_runs_the_explorer_consistency_and_story_tests_only():
    p = gate.pick(["story/design/owner-bar.md"])
    assert not p.full
    assert p.stages == {"storyexplorer", "consistency"}  # the consistency checker reads the story pages too
    assert STORY <= p.tests
    assert len(p.tests) < 15
    assert "tooling/tests/test_job_guard.py" not in p.tests


def test_docs_markdown_is_scoped():
    p = gate.pick(["docs/PLAN.md"])
    assert not p.full and p.stages == {"storyexplorer"} and STORY <= p.tests


def test_skse_change_runs_the_skse_check_alone():
    p = gate.pick(["skse/ArgoniaDodgeBuffer/core/buffer.h"])
    assert not p.full and p.stages == {"skse"} and p.tests <= {"tooling/tests/test_gate.py"}


def test_unknown_path_runs_everything():
    p = gate.pick(["somewhere/new.txt"])
    assert p.full and "matches no rule" in p.reason


def test_map_or_gate_change_runs_everything():
    assert gate.pick(["tooling/gate_map.toml"]).full     # no base map to compare with
    assert gate.pick(["tooling/gate.py"]).full
    assert gate.pick(["tools/tests/conftest.py"]).full


def test_module_change_runs_the_tests_that_import_it():
    p = gate.pick(["tools/newworld/story_explorer.py"])
    assert not p.full
    assert "tools/tests/test_newworld_story_explorer.py" in p.tests
    assert "storyexplorer" in p.stages


def test_quest_data_runs_the_quest_stages():
    p = gate.pick(["story/data/quest_lines/bc01.json"])
    assert {"adaptation", "questtext", "questform", "reach"} <= p.stages


def test_picker_error_runs_everything(monkeypatch, capsys):
    def boom(*a, **k):
        raise RuntimeError("broken map")
    monkeypatch.setattr(gate, "pick", boom)
    assert gate.main(["plan", "docs/PLAN.md"]) == 0
    assert "FULL" in capsys.readouterr().out


def test_bad_map_entry_errors(tmp_path):
    m = tmp_path / "map.toml"
    m.write_text('full = []\n[[rule]]\nglobs = ["docs/*"]\ntests = ["tools/tests/no_such_test.py"]\n')
    try:
        gate.pick(["docs/x.md"], mapfile=m)
    except FileNotFoundError:
        return
    raise AssertionError("a missing test in the map must raise (and so run everything)")


def test_import_closure_follows_relative_imports_and_path_chains(tmp_path):
    (tmp_path / "tools" / "pkg").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "tools" / "__init__.py").write_text("")
    (tmp_path / "tools" / "pkg" / "__init__.py").write_text("")
    (tmp_path / "tools" / "pkg" / "a.py").write_text("from . import b\nprint(b.X)\n")
    (tmp_path / "tools" / "pkg" / "b.py").write_text('X = ROOT / "data" / "things"\n')
    files, named = gate.Index(tmp_path).closure(tmp_path / "tools" / "pkg" / "a.py")
    assert "tools/pkg/b.py" in files and "data/things" in named


BROWSER = "tools/" + "places/studio/web/test/"   # built, so that this file names no studio path
JS = "tools/" + "places/studio/web/js/"


def test_one_studio_module_runs_its_own_browser_tests_not_the_suite():
    assert not any(t.startswith(BROWSER) for t in gate.pick([JS + "agent.js"]).tests), "agent.js is not loaded by the page"
    picked = [t for t in gate.pick([JS + "people.js"]).tests if t.startswith(BROWSER)]
    assert picked and all("::" in t for t in picked) and len(picked) < 4, picked


def test_the_page_shell_runs_every_browser_test():
    assert BROWSER + "test_browser.py" in gate.pick([JS + "main.js"]).tests


def test_place_files_and_place_tools_run_no_browser_test():
    for c in [_pl("helstrom", "clear.jsonl"), "tools/" + "places/draft/clear.py", BROWSER + "units.test.mjs"]:
        p = gate.pick([c])
        assert not p.full and not any(t.startswith(BROWSER) for t in p.tests), (c, p.tests)


def _tree(tmp_path, files):
    for rel, text in {"tools/__init__.py": "", "tools/pkg/__init__.py": "", **files}.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text)
    return gate.Index(tmp_path)


def test_a_lazy_import_reaches_only_the_callers_of_its_function(tmp_path):
    idx = _tree(tmp_path, {
        "tools/pkg/hub.py": "def small():\n    return 1\n\ndef big():\n    from tools.pkg import heavy\n    return heavy.go()\n",
        "tools/pkg/heavy.py": "def go():\n    return 2\n",
        "tools/pkg/a.py": "from tools.pkg.hub import small\nsmall()\n",
        "tools/pkg/b.py": "from tools.pkg import hub\nhub.big()\n"})
    assert "tools/pkg/heavy.py" not in idx.closure(tmp_path / "tools/pkg/a.py")[0]
    assert "tools/pkg/heavy.py" in idx.closure(tmp_path / "tools/pkg/b.py")[0]


def test_a_path_held_in_a_module_name_reaches_only_its_users(tmp_path):
    (tmp_path / "data").mkdir()
    idx = _tree(tmp_path, {
        "tools/pkg/m.py": 'DB = ROOT / "data" / "db"\n\n\ndef f():\n    return DB\n\n\ndef g():\n    return 1\n',
        "tools/pkg/a.py": "from tools.pkg.m import g\n",
        "tools/pkg/b.py": "from tools.pkg.m import f\n"})
    assert "data/db" not in idx.closure(tmp_path / "tools/pkg/a.py")[1]
    assert "data/db" in idx.closure(tmp_path / "tools/pkg/b.py")[1]
    assert "data" not in idx.closure(tmp_path / "tools/pkg/b.py")[1], "a chain names its whole path, not its prefixes"


def test_every_mapped_stage_is_a_stage_with_a_make_target():
    import re
    import tomllib
    m = tomllib.loads((REPO / "tooling" / "gate_map.toml").read_text())
    named = set(m.get("stages", {}))
    for rule in m.get("rule", []):
        named |= set(rule.get("stages", []))
    makefile = (REPO / "Makefile").read_text()
    targets = set(re.findall(r"^([A-Za-z0-9_-]+):", makefile, re.M))
    check_all = re.search(r"^check-all:(.*)$", makefile, re.M).group(1).split()
    for s in named:
        assert s in gate.STAGES, s
        assert s == "skse" or s in targets, s
        assert s == "skse" or s in check_all, s


def test_records_quests_story_drafts_and_the_checker_run_the_consistency_stage():
    for path in ("newworld/story/data/db/place.jsonl", "newworld/sources/research/places/west.json",
                 "newworld/story/quests/main/mn01.yaml", "story/design/quests/lines/main-plot.md",
                 "newworld/places/helstrom/place.json", "story/data/db/faction.jsonl",
                 "tools/newworld/consistency.py", "tools/newworld/record_check.py"):
        p = gate.pick([path])
        assert "consistency" in p.stages, path
        assert p.full or "tools/tests/test_newworld_consistency.py" in p.tests, path


MAP_TEXT = (REPO / "tooling" / "gate_map.toml").read_text()
NEW_RULE = '\n[[rule]]\nglobs = ["tools/zzz/*"]\ntests = ["tooling/tests/test_gate.py"]\n'


def _pick_map(new_text, tmp_path):
    m = tmp_path / "map.toml"
    m.write_text(new_text)
    return gate.pick(["tooling/gate_map.toml"], mapfile=m, base_map=MAP_TEXT)


def test_a_map_edit_adding_one_entry_runs_that_entrys_tests_not_everything(tmp_path):
    p = _pick_map(MAP_TEXT + NEW_RULE, tmp_path)
    assert not p.full and p.tests == {"tooling/tests/test_gate.py"} and not p.stages
    assert "tools/zzz/*" in gate.summary(p, 100)


def test_a_map_edit_to_the_full_list_a_stage_or_named_direct_runs_everything(tmp_path):
    assert _pick_map(MAP_TEXT.replace("full = [", 'full = [\n  "extra.txt",'), tmp_path).full
    assert _pick_map(MAP_TEXT.replace('atlas = "tools.newworld.atlas_state"', 'atlas = "tools.newworld.map_page"'), tmp_path).full
    assert _pick_map(MAP_TEXT.replace("named_direct = [", 'named_direct = ["x/y.py", '), tmp_path).full


def test_a_removed_entry_runs_the_tests_it_named_if_they_still_exist(tmp_path):
    base = MAP_TEXT + '\n[[rule]]\nglobs = ["tools/zzz/*"]\nstages = ["skse"]\ntests = ["tooling/tests/test_gate.py", "tooling/tests/gone.py"]\n'
    m = tmp_path / "map.toml"
    m.write_text(MAP_TEXT)
    p = gate.pick(["tooling/gate_map.toml"], mapfile=m, base_map=base)
    assert not p.full and p.tests == {"tooling/tests/test_gate.py"} and p.stages == {"skse"}


def test_a_map_edit_merges_with_the_other_changed_files(tmp_path):
    m = tmp_path / "map.toml"
    m.write_text(MAP_TEXT + NEW_RULE)
    p = gate.pick(["tooling/gate_map.toml", "docs/PLAN.md"], mapfile=m, base_map=MAP_TEXT)
    assert not p.full and "tooling/tests/test_gate.py" in p.tests and "storyexplorer" in p.stages


def test_the_gate_code_still_runs_everything_with_a_map_edit():
    assert gate.pick(["tooling/gate_map.toml", "tooling/gate.py"], base_map=MAP_TEXT).full


def test_a_full_run_is_refused_without_a_deploy_or_a_phase_close(capsys):
    assert gate.main(["run", "--all"]) == 2
    assert gate.main(["run", "--all", "--why", "landing"]) == 2
    assert "only for a deploy or a phase's close" in capsys.readouterr().err
    import subprocess
    r = subprocess.run(["make", "-s", "full-why", "WHY=landing"], cwd=REPO, capture_output=True, text=True)
    assert r.returncode != 0 and "GATE_BASE=origin/main" in r.stderr
    assert subprocess.run(["make", "-s", "full-why", "WHY=phase-close"], cwd=REPO).returncode == 0


def test_a_full_run_the_change_forces_names_the_file_that_forced_it():
    line = gate.summary(gate.pick(["Makefile"]), 10)
    assert line.startswith("gate: FULL") and "Makefile" in line and "expected only when such a file changes" in line


def test_an_edits_only_change_picks_only_the_validity_check():
    for path in (_pl("jal-veesa", "edits/save-1.json"), _pl("jal-veesa", "edits/notes.jsonl"),
                 _pl("jal-veesa@pipeline", "edits/save-2.json")):
        p = gate.pick([path])
        assert not p.full and p.stages == {"editsvalid"} and p.tests == set(), path
        assert p.inert == [path]


def test_edits_beside_place_files_are_picked_as_the_place_files_are():
    p = gate.pick([_pl("jal-veesa", "edits/save-1.json"), _pl("jal-veesa", "place.json")])
    assert "consistency" in p.stages and "editsvalid" in p.stages and p.tests
    assert p.inert == [_pl("jal-veesa", "edits/save-1.json")]
    assert "consistency" in gate.pick([_pl("jal-veesa", "place.json")]).stages


QUEST_STAGES = {"questform", "reach", "questtext", "storyexplorer"}
TOOL_TESTS = {"tools/tests/test_playtest.py", "tools/tests/test_questform.py", "tools/tests/test_places_studio.py",
              "tools/tests/test_places_truth.py", "tools/tests/test_newworld_story_explorer.py"}


def test_one_places_refs_or_place_json_runs_its_data_checks_not_the_tools_or_the_quest_stages():
    for path in (_pl("jal-veesa", "spaces/exterior/refs.jsonl"), _pl("jal-veesa", "place.json"),
                 _pl("jal-veesa", "people.jsonl"), _pl("jal-veesa", "formids.json")):
        p = gate.pick([path])
        assert not p.full and p.stages == {"consistency"}, path
        assert "tools/tests/test_newworld_consistency.py" in p.tests, path
        assert not (p.tests & TOOL_TESTS) and len(p.tests) < 15, (path, sorted(p.tests))


def test_a_place_file_the_quest_compiler_or_the_explorer_reads_runs_the_quest_stages():
    for path in (_pl("jal-veesa", "quests.jsonl"), _pl("jal-veesa", "ledger.jsonl")):
        p = gate.pick([path])
        assert not p.full and QUEST_STAGES | {"consistency"} == p.stages, path


def test_a_tree_root_file_and_a_place_the_code_names_still_pick_by_name():
    assert "tools/tests/test_places_truth.py" in gate.pick(["newworld/places/formid_blocks.json"]).tests
    assert "tools/tests/test_places_look.py" in gate.pick([_pl("jal-veesa", "place.json")]).tests


def test_a_place_skills_text_runs_nothing_but_the_dialogue_skill_still_runs_its_lints():
    p = gate.pick([".claude/skills/place-people/SKILL.md", ".claude/skills/place-lessons/SKILL.md"])
    assert not p.full and not p.tests and not p.stages
    d = gate.pick([".claude/skills/dialogue-write/SKILL.md"])
    assert "tooling/tests/test_dialogue_lint_place_rules.py" in d.tests


def test_edits_run_only_their_own_validity_check_with_a_skill_beside_them(monkeypatch):
    seen = []
    monkeypatch.setattr(gate.subprocess, "run", lambda cmd, **k: seen.append(cmd) or type("R", (), {"returncode": 0})())
    monkeypatch.setattr(gate, "_make", lambda t: 0)
    plan = gate.pick([_pl("jal-veesa", "edits/s.json"), ".claude/skills/place-people/SKILL.md"])
    assert gate.run(plan, []) == 0
    assert seen[-1][-1] == _pl("jal-veesa", "edits/s.json") and ".claude" not in " ".join(seen[-1])


def test_a_rules_not_globs_leave_those_paths_to_a_more_exact_rule():
    rule = {"globs": ["newworld/*"], "not": ["newworld/places/*/*"]}
    assert not gate._rule_hit("newworld/places/a/place.json", rule)
    assert gate._rule_hit("newworld/places/formid_blocks.json", rule)


def test_a_lane_branch_gates_its_whole_change(tmp_path):
    """A committed, clean lane tree run with plain `make check` compared nothing (2026-12-01): in a lane the base is
    origin/main."""
    import subprocess
    from tooling import gate
    g = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True, text=True)
    g("init", "-q", "-b", "main"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (tmp_path / "a").write_text("1"); g("add", "a"); g("commit", "-qm", "one")
    g("update-ref", "refs/remotes/origin/main", "HEAD")
    assert gate.lane_branch(tmp_path) is False          # on main
    g("checkout", "-qb", "lane")
    assert gate.lane_branch(tmp_path) is False          # a lane with nothing of its own yet
    (tmp_path / "a").write_text("2"); g("commit", "-qam", "two")
    assert gate.lane_branch(tmp_path) is True


def test_the_owners_rulings_and_items_run_only_their_readers_tests():
    for f in ("docs/owner-rulings.md", "docs/owner-items.jsonl"):
        p = gate.pick([f])
        assert not p.full and not p.stages
        assert p.tests == {"tooling/tests/test_owner_inbox.py", "tools/tests/test_places_rulings.py",
                           "tooling/tests/test_ai_clause.py"}


def test_the_scan_cache_on_disk_gives_the_same_closure_without_parsing(tmp_path, monkeypatch):
    monkeypatch.setenv("GATE_SCAN_CACHE", str(tmp_path / "scan.pickle"))
    for name in ("_SCANS", "_CLOSURES", "_SCAN_DISK"):
        monkeypatch.setattr(gate, name, {})
    monkeypatch.setattr(gate, "_SCAN_DIRTY", [])
    files = {"tools/pkg/a.py": "from tools.pkg import b\n", "tools/pkg/b.py": 'P = "story/x.json"\n'}
    first = _tree(tmp_path / "r", files).closure(tmp_path / "r/tools/pkg/a.py")
    gate.save_scan_cache()
    assert (tmp_path / "scan.pickle").exists()
    for name in ("_SCANS", "_CLOSURES", "_SCAN_DISK"):
        monkeypatch.setattr(gate, name, {})
    monkeypatch.setattr(gate, "_scan", lambda *a: (_ for _ in ()).throw(AssertionError("parsed again")))
    assert _tree(tmp_path / "r", files).closure(tmp_path / "r/tools/pkg/a.py") == first


def test_the_green_key_follows_the_tree_the_base_and_the_built_checks(tmp_path, monkeypatch):
    import subprocess
    r = tmp_path / "r"

    def git(*a):
        return subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True, text=True,
                              env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                                   "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin", "HOME": str(tmp_path)})
    r.mkdir()
    git("init", "-q", "-b", "main")
    (r / ".gitignore").write_text("out/\n")
    (r / "a.txt").write_text("a\n")
    git("add", "-A")
    git("commit", "-qm", "a")
    k = gate.green_key(None, [], None, repo=r)
    assert k and k == gate.green_key(None, [], None, repo=r)
    assert gate.green_key("main", [], None, repo=r) != k                 # another scope
    (r / "out/places/shards/fen").mkdir(parents=True)
    (r / "out/places/shards/fen/check.json").write_text('{"esp_sha256": "x"}')
    k2 = gate.green_key(None, [], None, repo=r)
    assert k2 != k                                                       # a built check the stages read moved
    (r / "a.txt").write_text("b\n")
    assert gate.green_key(None, [], None, repo=r) is None                 # dirty: no key, never a stamp
    git("commit", "-qam", "b")
    k3 = gate.green_key(None, [], None, repo=r)
    assert k3 not in (k, k2, None)                                       # new content
    monkeypatch.setenv("GATE_GREEN_DIR", str(tmp_path / "g"))
    assert gate.green_stamp(k3) is None
    gate.write_green(k3, "gate: scoped")
    assert gate.green_stamp(k3)["scope"] == "gate: scoped"


def test_a_ruff_rule_change_runs_only_the_lint():
    """ruff.toml is read only by the lint, which runs over the whole tree at every gate: never a full run."""
    plan = gate.pick(["ruff.toml"])
    assert not plan.full and not plan.tests and not plan.stages
