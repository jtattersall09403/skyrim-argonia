"""One pass for places (tools/places/refresh.py): the named places built once (one write of the plugin), then checked
once, a rerun skipping what is current; a check stale only by code is owed, never failed, by the consistency stage;
and the deploy still refuses any place whose check did not read the exact plugin it sends."""
import copy
import json
from pathlib import Path

from tools.newworld import consistency as CO
from tools.places import build as B
from tools.places import check as C
from tools.places import handover
from tools.places import refresh as R
from tools.tests.test_newworld_consistency import causes, ctx
from tools.tests.test_places_check_stamp import setup as stamped_place

REPO = Path(__file__).resolve().parents[2]


def fake_tree(tmp_path, monkeypatch, ids=("a", "b")):
    pdir = tmp_path / "newworld/places"
    out = tmp_path / "out/places"
    (out / "plugin").mkdir(parents=True)
    for p in ids:
        (pdir / p).mkdir(parents=True)
    from tools.places import variant
    monkeypatch.setattr(variant, "game_places", lambda root: list(ids))
    calls = []

    def build(argv):
        calls.append(("build", [x for x in argv if not x.startswith("--") and "/" not in x]))
        (out / "plugin" / B.PLUGIN).write_bytes(b"esp-" + str(len(calls)).encode())
        return 0

    def check(argv):
        names = [x for x in argv if not x.startswith("--") and "/" not in x]
        calls.append(("check", names))
        sha = R.esp_sha(out)
        for p in names:
            (out / "shards" / p).mkdir(parents=True, exist_ok=True)
            (out / "shards" / p / "check.json").write_text(json.dumps({"esp_sha256": sha}))
        return 0

    monkeypatch.setattr(B, "main", build)
    monkeypatch.setattr(C, "main", check)
    monkeypatch.setattr(handover, "current_check", lambda root, o, pid: ({}, True, "current"))
    monkeypatch.setattr(R, "ground_behind", lambda pid: False)
    return pdir, out, calls


def test_a_place_the_world_moved_under_is_brought_level_before_the_build(tmp_path, monkeypatch):
    """After a world rebuild a place's clear rows may name plants the world no longer places: refresh extracts its
    ground again and runs the clearance stage first, and only for the places whose ground the world moved."""
    pdir, out, calls = fake_tree(tmp_path, monkeypatch)
    from tools.places import draft, extract
    monkeypatch.setattr(R, "ground_behind", lambda pid: pid == "b")
    monkeypatch.setattr(extract, "main", lambda argv: calls.append(("extract", argv)) or 0)
    monkeypatch.setattr(draft, "main", lambda argv: calls.append(("draft", argv)) or 0)
    assert R.main(["--places-dir", str(pdir), "--out", str(out)]) == 0
    assert calls[:3] == [("extract", ["--ground", "b"]), ("draft", ["clearance", "b", "--whole"]), ("build", ["a", "b"])]


def test_a_failed_bring_level_builds_nothing(tmp_path, monkeypatch):
    pdir, out, calls = fake_tree(tmp_path, monkeypatch)
    from tools.places import draft, extract
    monkeypatch.setattr(R, "ground_behind", lambda pid: True)
    monkeypatch.setattr(extract, "main", lambda argv: 0)
    monkeypatch.setattr(draft, "main", lambda argv: 1)
    assert R.main(["--places-dir", str(pdir), "--out", str(out)]) == 1
    assert calls == []


def test_a_write_that_fails_on_a_duplicate_form_key_is_a_failed_build_never_a_check(tmp_path, monkeypatch, capsys):
    """hel-land42: the C# writer stopped on two records with one FormKey (SystemExit with its output); the refresh let
    it out without its marker, and check_my_place read the older shards as green."""
    pdir, out, calls = fake_tree(tmp_path, monkeypatch)

    def dup(argv):
        raise SystemExit("ArgoniaPlacesBuild write failed\nUnhandled exception. System.ArgumentException: Two records "
                         "with the same FormKey were encountered: 016347:ArgoniaNWPlaces.esp")
    monkeypatch.setattr(B, "main", dup)
    assert R.main(["--places-dir", str(pdir), "--out", str(out)]) == 1
    err = capsys.readouterr().err
    assert "refresh: the build failed" in err and "same FormKey" in err
    assert not [c for c in calls if c[0] == "check"]


def test_one_build_then_one_check_of_every_place(tmp_path, monkeypatch):
    pdir, out, calls = fake_tree(tmp_path, monkeypatch)
    assert R.main(["--places-dir", str(pdir), "--out", str(out)]) == 0
    assert calls == [("build", ["a", "b"]), ("check", ["a", "b"])]
    sha = R.esp_sha(out)
    assert all(R.check_of(out, p)["esp_sha256"] == sha for p in "ab")


def test_a_rerun_skips_what_is_current(tmp_path, monkeypatch):
    pdir, out, calls = fake_tree(tmp_path, monkeypatch)
    R.main(["--places-dir", str(pdir), "--out", str(out)])
    calls.clear()
    monkeypatch.setattr(B, "main", lambda argv: calls.append(("build", argv)) or 0)   # the write unchanged
    assert R.main(["--places-dir", str(pdir), "--out", str(out)]) == 0
    assert [c[0] for c in calls] == ["build"]          # no check: every check reads this plugin and stands


def test_named_places_list_the_others_left_on_an_earlier_plugin(tmp_path, monkeypatch, capsys):
    pdir, out, calls = fake_tree(tmp_path, monkeypatch)
    R.main(["--places-dir", str(pdir), "--out", str(out)])
    R.main(["a", "--places-dir", str(pdir), "--out", str(out)])
    assert "refresh b" in capsys.readouterr().out


def test_deploy_refuses_any_check_not_of_this_exact_plugin(tmp_path, monkeypatch):
    from tools.places import handover
    monkeypatch.setattr(handover, "current_check", lambda root, o, pid: ({}, True, "by content"))
    out = tmp_path / "out/places"
    (out / "plugin").mkdir(parents=True)
    (out / "plugin/build.json").write_text(json.dumps({"esp_sha256": "NEW", "places": {"a": {}, "b": {}}}))
    for p, sha in (("a", "NEW"), ("b", "OLD")):
        (out / "shards" / p).mkdir(parents=True)
        (out / "shards" / p / "check.json").write_text(json.dumps({"esp_sha256": sha, "stamp": {}}))
    faults = R.deploy_faults(out)
    assert len(faults) == 1 and faults[0].startswith("b: its check does not stand for its inputs")
    # the places deploy reads this rule, and nothing lets an owed check through it
    sh = (REPO / "infra/gpu-box/places_deploy.sh").read_text()
    assert "refresh.deploy_faults(" in sh and "sys.exit(1 if bad else 0)" in sh


def test_code_only_staleness_is_owed_and_a_place_file_change_is_not(tmp_path, monkeypatch):
    root, pdir = stamped_place(tmp_path, monkeypatch)
    out = root / "out"
    rep = json.loads((out / "places/shards/fen/check.json").read_text())
    assert not handover.code_only_stale(rep, root, out, "fen")                 # current: nothing owed
    monkeypatch.setattr(C, "check_codes", lambda: {**rep["stamp"]["check_codes"], "doors": "other"})   # one check edited
    assert handover.code_only_stale(rep, root, out, "fen")
    ok, line = handover.built_check_current(root, out, "fen")
    assert not ok and "places refresh fen" in line
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id":"fen.a","pos":[8,0,0]}\n')   # and a ref moved
    assert not handover.code_only_stale(rep, root, out, "fen")


def test_consistency_owes_a_code_only_stale_check_and_fails_a_file_change():
    d = {"place": {"draft": {"plan": {"gives": [{"kind": "trader-general", "by": "the stall"}],
                                      "look": [{"line": "posts", "by": "posts"}],
                                      "structures": [{"structure": "walls", "what": "hall", "verdict": "kept",
                                                      "why": "the record's hall"}]}}},
         "rel": "newworld/places/a/place.json", "people": 20, "spaces": [], "spots": set(),
         "check": {"results": {}}, "check_newer": False, "check_why": "the checks' code changed", "check_owed": True}
    got, rep = causes(ctx(drafts={"a": d}), "draft")
    assert "the built check is stale against the draft" not in got
    assert any("places refresh" in f.what for f in rep.owed)
    hard = copy.deepcopy(d)
    hard["check_owed"] = False
    assert "the built check is stale against the draft" in causes(ctx(drafts={"a": hard}), "draft")[0]
    assert CO.code_only_stale is handover.code_only_stale


def test_an_interrupt_between_extract_and_clearance_leaves_the_place_behind(tmp_path, monkeypatch):
    """The ground extract moves the place's stamp level at once: until its clearance stage finishes the place stays
    owed, so a rerun after a crash between the two runs the clearance, never builds on stale clear rows."""
    from tools.places import draft, extract
    from tools.places import worldparts as WP
    monkeypatch.setattr(B, "OUT", tmp_path)
    monkeypatch.setattr(WP, "ground_stamp", lambda pid: {"s": 1})
    monkeypatch.setattr(WP, "changed", lambda st: [])
    monkeypatch.setattr(extract, "main", lambda argv: 0)
    monkeypatch.setattr(draft, "main", lambda argv: 1)
    R.owed_mark("b").parent.mkdir(parents=True)
    R.owed_mark("b").write_text("x")
    assert R.ground_behind("b") and not R.ground_behind("a")
    assert R.bring_level(["b"])[0] == 1 and R.ground_behind("b")
    monkeypatch.setattr(draft, "main", lambda argv: 0)
    assert R.bring_level(["b"]) == (0, ["b"]) and not R.ground_behind("b")


def test_a_stored_red_is_judged_again_when_the_check_code_changes():
    """Reed-Sill's stored draft red came from a partial recheck path cured in check.py; no per-check key moved, so
    the red stood as current until removed by hand."""
    from tools.places import check as C, handover
    rep = {"results": {"draft": {"ok": False, "n": 17}, "streets": {"ok": True, "n": 0}}}
    assert handover.red_under_old_code(rep, {"check_code": "old"})
    assert not handover.red_under_old_code(rep, {"check_code": C.check_code_key()})
    assert not handover.red_under_old_code({"results": {"streets": {"ok": True}}}, {"check_code": "old"})


def test_the_agents_command_takes_the_shared_tests_refresh():
    from pathlib import Path
    s = (Path(__file__).resolve().parents[2] / "tooling/check_my_place.sh").read_text()
    assert "tools.places refresh" in s and "tools.places build" not in s


def test_the_agents_check_refuses_when_its_build_failed():
    """A failed plugin write left the shards of an older build; check_my_place read them and judged the wrong files."""
    from pathlib import Path
    s = (Path(__file__).resolve().parents[2] / "tooling/check_my_place.sh").read_text()
    build = s.index("refresh: the build failed|ArgoniaPlacesBuild")
    assert build < s.index("tools.places.verdicts") and build < s.index("place_stamp.py write")
    assert "exit 1" in s[build:s.index("tools.places.verdicts")]
    r = (Path(__file__).resolve().parents[2] / "tools/places/refresh.py").read_text()
    assert r.count("refresh: the build failed") >= 2      # the plugin write and the bringing level both say it


def test_a_kept_red_check_of_old_code_does_not_stand_either(tmp_path, monkeypatch):
    """The refresh found Reed-Sill's red current through a check kept by content (checks/<key>.json)."""
    import json
    from tools.places import check as C, handover
    shard = tmp_path / "out/places/shards/p"; (shard / "checks").mkdir(parents=True)
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    red = {"results": {"draft": {"ok": False, "n": 17}}, "stamp": {"check_code": "old"}}
    (shard / "check.json").write_text(json.dumps(red))
    (shard / "checks/k.json").write_text(json.dumps(red))
    monkeypatch.setattr(C, "stamp_stale", lambda stamp, pdir, sh: [])
    from tools.places import outlink
    monkeypatch.setattr(outlink, "place_out", lambda out, pid: tmp_path / "out")
    assert handover.current_check(tmp_path, tmp_path / "out", "p")[1] is False


def test_a_kept_check_does_not_make_a_place_current_when_its_plan_on_disk_is_of_other_files(tmp_path, monkeypatch):
    """Ashgate: an undo brought back files checked before; the kept check stood, the plan on disk was the undone
    change's, and the quests read the hold door where the undone change had put it."""
    from tools.places import handover, refresh
    out = tmp_path / "out/places"; (out / "shards/p").mkdir(parents=True)
    (out / "shards/p/key.txt").write_text("PLAN-OF-UNDONE-CHANGE\n")
    (out / "shards/p/check.json").write_text("{\"esp_sha256\": \"sha\"}")
    monkeypatch.setattr(refresh, "exact", lambda out, pid, sha: True)
    monkeypatch.setattr(handover, "current_check",
                        lambda root, o, pid: ({"stamp": {"plan_key": "PLAN-OF-THESE-FILES"}}, True, "kept check stands"))
    assert refresh.current(tmp_path, out, "p", "sha")[0] is False
    (out / "shards/p/key.txt").write_text("PLAN-OF-THESE-FILES\n")
    assert refresh.current(tmp_path, out, "p", "sha")[0] is True


def test_a_lane_refresh_with_no_names_makes_only_the_places_its_change_touches(tmp_path, monkeypatch):
    """2026-12-07: lanes ran a bare `tools.places refresh` (every place) for a change to one place or none."""
    import subprocess
    from tools.places import refresh
    main, lane = tmp_path / "main", tmp_path / "lane"
    g = lambda cwd, c: subprocess.run(c, shell=True, cwd=cwd, check=True, capture_output=True)
    main.mkdir()
    g(main, "git init -q -b main && mkdir -p newworld/places/a newworld/places/b && echo 1 > newworld/places/a/people.jsonl"
            " && echo 1 > newworld/places/b/people.jsonl && git add -A && git -c user.email=a@b -c user.name=a commit -qm one"
            " && git remote add origin . && git fetch -q origin main:refs/remotes/origin/main")
    g(main, f"git worktree add -q --detach {lane}")
    g(lane, "echo 2 >> newworld/places/b/people.jsonl")
    monkeypatch.delenv("READY_IN_TREE", raising=False)
    monkeypatch.chdir(lane)
    assert refresh.lane_places(["a", "b"]) == ["b"]
    monkeypatch.chdir(main)
    assert refresh.lane_places(["a", "b"]) == ["a", "b"]


def test_a_landing_tried_again_on_unchanged_places_reuses_the_draft_check(tmp_path, monkeypatch):
    import importlib.util
    import subprocess
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("land_gate", Path(__file__).resolve().parents[2] / "tooling/land_gate.py")
    lg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lg)
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    t = tmp_path / "t"
    (t / "newworld/places/p").mkdir(parents=True)
    (t / "tools").mkdir()
    (t / "newworld/places/p/people.jsonl").write_text("1\n")
    (t / "tools/x.py").write_text("")
    subprocess.run("git init -q && git add -A && git -c user.email=a@b -c user.name=a commit -qm one", shell=True,
                   cwd=t, check=True)
    runs = []
    monkeypatch.setattr(lg, "_draft_run", lambda pid, cwd: runs.append(pid) or
                        subprocess.CompletedProcess([], 1, "FAIL p: a fault (0123456789)\n", ""))
    assert lg._faults("p", t)[1] == {"FAIL p: a fault"} and lg._faults("p", t)[0] == 1 and runs == ["p"]
    (t / "newworld/places/p/people.jsonl").write_text("2\n")
    lg._faults("p", t)
    assert runs == ["p", "p"]


def test_a_verdict_stands_only_for_the_game_files_it_was_judged_on(tmp_path, monkeypatch):
    """2026-12-08: check_my_place showed Jal-Veesa's streets red 5 for game files 76fa666a, reused from a run on
    ca107a5e because the place's own inputs were unchanged; its own check on 76fa666a was 24/24 green. A check reads
    the whole plugin: its verdict stands only for that plugin's hash, and its own inputs as checked."""
    from tools.places import handover
    out = tmp_path / "out/places"
    (out / "plugin").mkdir(parents=True)
    (out / "plugin/build.json").write_text(json.dumps({"esp_sha256": "76fa666a", "all_places": ["jal-veesa"]}))
    (out / "shards/jal-veesa").mkdir(parents=True)
    (out / "shards/jal-veesa/check.json").write_text(json.dumps({"esp_sha256": "ca107a5e"}))
    monkeypatch.setattr(handover, "current_check", lambda root, o, pid: ({}, True, "by content"))
    assert not R.stands(out, "jal-veesa")
    assert not R.current(tmp_path, out, "jal-veesa", "76fa666a")[0]
    (out / "shards/jal-veesa/check.json").write_text(json.dumps({"esp_sha256": "76fa666a"}))
    assert R.stands(out, "jal-veesa") and R.current(tmp_path, out, "jal-veesa", "76fa666a")[0]


def test_several_places_are_checked_at_once_each_admitted_as_its_own_check(monkeypatch, capsys, tmp_path):
    """2026-12-08: a refresh of every place checked them one after another in one process; each is now its own process,
    admitted by memory as that place's check, its lines printed whole in the order named."""
    import subprocess
    from tools.places import refresh as R, check as C
    started = []

    class P:
        def __init__(self, cmd, **kw):
            started.append(cmd[cmd.index("check") + 1])
            self.pid, self.returncode = cmd[cmd.index("check") + 1], (1 if "helstrom" in cmd else 0)

        def communicate(self):
            return f"check {self.pid}: done\n", None
    monkeypatch.setattr(subprocess, "Popen", P)
    monkeypatch.delenv("ARGONIA_HEAVY_HELD", raising=False)
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    assert R.check_all(["helstrom", "outpost-m6-m66"], tmp_path, tmp_path) == 1
    assert started == ["helstrom", "outpost-m6-m66"]
    assert capsys.readouterr().out == "check helstrom: done\ncheck outpost-m6-m66: done\n"
    # inside a job admitted for its children's memory: one process, one after another, as before
    monkeypatch.setenv("ARGONIA_HEAVY_HELD", "1")
    seen = []
    monkeypatch.setattr(C, "main", lambda argv: seen.append(argv) or 0)
    assert R.check_all(["helstrom", "outpost-m6-m66"], tmp_path, tmp_path) == 0 and seen[0][:2] == ["helstrom", "outpost-m6-m66"]


def test_places_are_planned_side_by_side_then_the_plugin_written_once(monkeypatch, capsys, tmp_path):
    """2026-12-08: a remake planned nine places one after another (955 s). Each place's plan is its own process
    (`build <place> --no-write`), admitted by memory; the plugin is written once after."""
    import subprocess
    from tools.places import refresh as R
    started = []

    class P:
        def __init__(self, cmd, **kw):
            started.append(cmd[cmd.index("build") + 1:cmd.index("build") + 3])
            self.pid, self.returncode = cmd[cmd.index("build") + 1], 0

        def communicate(self):
            return f"build {self.pid}: unchanged\\n", None
    monkeypatch.setattr(subprocess, "Popen", P)
    monkeypatch.delenv("ARGONIA_HEAVY_HELD", raising=False)
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    assert R.plan_all(["helstrom", "jal-veesa"], tmp_path, tmp_path) == 0
    assert started == [["helstrom", "--no-write"], ["jal-veesa", "--no-write"]]
    assert capsys.readouterr().out == "build helstrom: unchanged\\nbuild jal-veesa: unchanged\\n"
    monkeypatch.setenv("ARGONIA_HEAVY_HELD", "1")
    assert R.plan_all(["helstrom", "jal-veesa"], tmp_path, tmp_path) == 0 and len(started) == 2


def test_places_that_share_a_walking_mesh_or_ground_are_planned_by_one_process(monkeypatch, tmp_path):
    """2026-12-23: Giovesse and South Watch planned side by side each planned Gideon too, and made the one walking mesh
    of the three for itself (374 s of an update)."""
    from tools.places import navgroup, neighbour_land
    from tools.places import refresh as R
    kin = {"gideon", "giovesse", "south-watch"}
    monkeypatch.setattr(navgroup, "group", lambda pid, *a: kin if pid in ("giovesse", "gideon") else {pid})
    monkeypatch.setattr(neighbour_land, "ground_group", lambda pid, *a: kin if pid in kin else {pid})
    assert R.clusters(["giovesse", "helstrom", "south-watch"], tmp_path) == [["giovesse", "south-watch"], ["helstrom"]]


def test_a_red_is_judged_again_when_the_checks_version_is_bumped(monkeypatch):
    """A change of the checks that changes a verdict bumps places-check's version (tools/output_versions.json); the
    key moves with it and never with the source alone."""
    from tools import output_versions as V
    before = C.check_code_key()
    t = V.table()
    t["places-check"] = {**t["places-check"], "version": t["places-check"]["version"] + 1}
    monkeypatch.setattr(V, "table", lambda: t)
    assert C.check_code_key() != before


def test_checks_runs_only_the_named_checks_and_leaves_the_check_of_its_old_plugin(tmp_path, monkeypatch):
    """The fast update (tooling/fast_places.sh): build, then only the chosen checks; a red one fails; the place's
    check keeps its earlier plugin's sha, so the next full pass checks it whole."""
    pdir, out, calls = fake_tree(tmp_path, monkeypatch, ids=("a",))
    (out / "shards/a").mkdir(parents=True)
    (out / "shards/a/check.json").write_text(json.dumps({"esp_sha256": "old", "results": {}}))
    ran = []

    def recheck(pid, o, p, names):
        ran.append((pid, names))
        r = json.loads((o / "shards" / pid / "check.json").read_text())
        r["results"] = {n: {"ok": n != "doors"} for n in names}
        (o / "shards" / pid / "check.json").write_text(json.dumps(r))
        return 0

    monkeypatch.setattr(R, "bring_level", lambda ids: (0, []))
    monkeypatch.setattr(R, "plan_all", lambda ids, p, o: 0)
    monkeypatch.setattr(C, "recheck", recheck)
    argv = ["a", "--checks", "doors,plugin", "--places-dir", str(pdir), "--out", str(out)]
    assert R.main(argv) == 1   # doors red
    assert ran == [("a", ("doors", "plugin"))] and ("check", ["a"]) not in calls
    assert R.check_of(out, "a")["esp_sha256"] == "old"
    assert R.main(["a", "--checks", "nosuch", "--places-dir", str(pdir), "--out", str(out)]) == 2


def test_a_green_check_of_another_plugin_whose_code_alone_moved_runs_that_check_alone():
    """2026-12-15: one new check ran all twenty-five checks of five places (Helstrom's 1,068 s) because the plugin had
    been written again since: a green check stands on a newer plugin, so only the moved check runs."""
    from pathlib import Path
    s = (Path(__file__).resolve().parents[1] / "places/refresh.py").read_text()
    assert "if exact(out, pid, sha) or green(out, pid):" in s
