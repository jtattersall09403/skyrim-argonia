"""A green landing gate stands for its lane while the lane's own change is the same and main changed nothing it read;
the queue then lands without running it again."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_gate as G  # noqa: E402


def git(root, *a):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "PATH": "/usr/bin:/bin", "HOME": str(root)}
    return subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True, text=True, env=env).stdout


def test_a_green_gate_stands_until_main_changes_what_it_read(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "REPO", tmp_path)
    (tmp_path / "tools").mkdir()
    for f in ("a.py", "other.py"):
        (tmp_path / "tools" / f).write_text("x = 1\n\n\n\nz = 1\n")
    git(tmp_path, "init", "-q", "-b", "main"); git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "b")
    git(tmp_path, "branch", "base"); git(tmp_path, "checkout", "-qb", "lane")
    (tmp_path / "tools/a.py").write_text("x = 2\n\n\n\nz = 1\n"); git(tmp_path, "commit", "-qam", "lane")
    G.stamp_path().write_text(json.dumps({"patch": G.patch_id("base"), "main": git(tmp_path, "rev-parse", "base").strip(),
                                          "inputs": G.inputs_of(["tools/a.py"], []), "at": "now"}))
    assert G.holds("base")
    git(tmp_path, "checkout", "-q", "base"); (tmp_path / "tools/other.py").write_text("x = 3\n")
    git(tmp_path, "commit", "-qam", "main moved elsewhere"); git(tmp_path, "checkout", "-q", "lane")
    git(tmp_path, "rebase", "-q", "base")
    assert G.holds("base")                                  # rebased, its own change the same, main touched nothing read
    assert G.main(["--base", "base"]) == 0                  # a gate that stands names the rebased tree, as land.sh asks
    assert json.loads(G.stamp_path().read_text())["tree"] == git(tmp_path, "rev-parse", "HEAD^{tree}").strip()
    git(tmp_path, "checkout", "-q", "base"); (tmp_path / "tools/a.py").write_text("x = 1\n\n\n\nz = 2\n")
    git(tmp_path, "commit", "-qam", "main changed the lane's file"); git(tmp_path, "checkout", "-q", "lane")
    git(tmp_path, "rebase", "-q", "base")
    assert G.holds("base") is None


def test_a_draft_fault_already_red_on_main_does_not_block(monkeypatch, capsys):
    import land_gate as L
    seen = {"lane": {"FAIL a", "FAIL b"}, "main": {"FAIL a"}}
    monkeypatch.setattr(L, "_git", lambda *a: "")
    monkeypatch.setattr(L, "_faults", lambda pid, cwd: (1, seen["lane" if cwd == L.REPO else "main"], ""))
    monkeypatch.setattr(L.Path, "exists", lambda self: True)
    assert not L.draft_check("p", "origin/main")            # b is the lane's own fault
    seen["lane"] = {"FAIL a"}
    assert L.draft_check("p", "origin/main")                # a was red on main already
    assert "already red on main" in capsys.readouterr().out


def test_a_green_gate_survives_a_rebase_over_ledger_rows_and_other_places_tools(tmp_path, monkeypatch):
    """2026-12-08: place-doors' green stamp was voided after a rebase that merged other lanes' rows into the ledgers
    and others' changes to tools/places; the whole lane check ran again and timed out. No place lane landed for hours."""
    monkeypatch.setattr(G, "REPO", tmp_path)
    (tmp_path / "newworld/places/p").mkdir(parents=True); (tmp_path / "tools/places").mkdir(parents=True)
    (tmp_path / ".gitattributes").write_text("docs/led.jsonl merge=union\n")
    (tmp_path / "docs").mkdir(); (tmp_path / "docs/led.jsonl").write_text("r0\n")
    (tmp_path / "newworld/places/p/place.json").write_text("{}\n")
    (tmp_path / "newworld/places/p/people.jsonl").write_text("a\n")
    (tmp_path / "tools/places/t.py").write_text("x = 1\n")
    git(tmp_path, "init", "-q", "-b", "main"); git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "b")
    git(tmp_path, "branch", "base"); git(tmp_path, "checkout", "-qb", "lane")
    (tmp_path / "newworld/places/p/people.jsonl").write_text("a\nb\n")
    (tmp_path / "docs/led.jsonl").write_text("r0\nmine\n")
    git(tmp_path, "commit", "-qam", "lane")
    paths = ["newworld/places/p/people.jsonl", "docs/led.jsonl"]
    G.stamp_path().write_text(json.dumps({"patch": G.patch_id("base"), "main": git(tmp_path, "rev-parse", "base").strip(),
                                          "inputs": G.inputs_of(paths, []), "at": "now"}))
    git(tmp_path, "checkout", "-q", "base")
    (tmp_path / "docs/led.jsonl").write_text("r0\ntheirs\n"); (tmp_path / "tools/places/t.py").write_text("x = 2\n")
    git(tmp_path, "commit", "-qam", "another lane"); git(tmp_path, "checkout", "-q", "lane")
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", "rebase", "-q", "base"],
                   capture_output=True, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)})
    assert G.holds("base"), G.carry("base")


def test_the_draft_checks_key_is_the_place_and_the_place_tools_not_all_of_tools(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "REPO", tmp_path)
    for d in ("newworld/places/p", "tools/places", "tools/other"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "newworld/places/p/people.jsonl").write_text("a\n")
    (tmp_path / "tools/places/t.py").write_text("x = 1\n"); (tmp_path / "tools/other/o.py").write_text("y = 1\n")
    git(tmp_path, "init", "-q", "-b", "main"); git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "b")
    k = G._draft_key("p", tmp_path)
    (tmp_path / "tools/other/o.py").write_text("y = 2\n"); git(tmp_path, "commit", "-qam", "elsewhere in tools")
    assert G._draft_key("p", tmp_path) == k
    (tmp_path / "tools/places/t.py").write_text("x = 2\n"); git(tmp_path, "commit", "-qam", "the place tools")
    assert G._draft_key("p", tmp_path) != k


def test_a_step_that_writes_from_the_lanes_own_files_commits_them_and_never_refuses(tmp_path, monkeypatch):
    """hel-land27/30/38: a green check refused for files its own steps wrote (form ids, then canonical order)."""
    import subprocess
    import land_gate as LG
    r = tmp_path / "r"
    r.mkdir()
    sh = lambda c: subprocess.run(["bash", "-c", c], cwd=r, check=True, capture_output=True, text=True).stdout   # noqa: E731
    (r / "a.jsonl").write_text('{"id":"b"}\n{"id":"a"}\n')
    sh("git init -q -b main && git add -A && git -c user.email=a@b -c user.name=a commit -qm base")
    monkeypatch.setattr(LG, "REPO", r)
    monkeypatch.setenv("GIT_AUTHOR_NAME", "a"); monkeypatch.setenv("GIT_AUTHOR_EMAIL", "a@b")
    monkeypatch.setenv("GIT_COMMITTER_NAME", "a"); monkeypatch.setenv("GIT_COMMITTER_EMAIL", "a@b")
    assert LG.commit_own(["a.jsonl"], "nothing") is False
    (r / "a.jsonl").write_text('{"id":"a"}\n{"id":"b"}\n')
    assert LG.commit_own(["a.jsonl"], "the place files in canonical order")
    assert sh("git status --porcelain") == "" and "canonical order" in sh("git log -1 --format=%s")
    src = (Path(LG.__file__)).read_text()
    # every step that writes from the lane's own files commits them in a lane; none says "commit them ... make land again"
    assert src.count("commit_own(") >= 4 and "then make land again\\n{r.stdout}" not in src


def test_the_form_ids_its_own_runs_wrote_are_committed_even_when_listed_first(tmp_path, monkeypatch):
    """hel-land42: the first porcelain line lost its leading space to a strip, its name read "ewworld/...", nothing was
    committed, the green check went unstamped and the landing was refused."""
    import subprocess
    import land_gate as LG
    r = tmp_path / "r"
    (r / "newworld/places/p").mkdir(parents=True)
    f = r / "newworld/places/p/formids.json"
    f.write_text('{"a": 1}\n')
    sh = lambda c: subprocess.run(["bash", "-c", c], cwd=r, check=True, capture_output=True, text=True).stdout   # noqa: E731
    sh("git init -q -b main && git add -A && git -c user.email=a@b -c user.name=a commit -qm base")
    for k in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(k, "a")
    for k in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(k, "a@b")
    monkeypatch.setattr(LG, "REPO", r)
    f.write_text('{"a": 1, "b": 2}\n')
    assert LG.commit_tool_written() == ["newworld/places/p/formids.json"]
    assert sh("git status --porcelain") == ""


def test_a_lane_whose_tooling_is_behind_mains_is_told_to_rebase_first(tmp_path):
    """2026-12-10: a lane branched before a tool change ran the old check_my_place with the new flag and crashed."""
    import subprocess
    import land_gate as G
    r = tmp_path / "r"
    (r / "tooling").mkdir(parents=True)
    (r / "tooling/x.sh").write_text("a\n")
    (r / "tooling/gate_files.txt").write_text("# the checks' files\ntooling/x.sh\n")
    (r / "tooling/projection.py").write_text("a\n")
    git = "git -c user.email=a@b -c user.name=a"
    run = lambda c: subprocess.run(c, shell=True, cwd=r, check=True, capture_output=True)   # noqa: E731
    run(f"git init -q -b main && git add -A && {git} commit -qm base && git branch lane")
    (r / "tooling/x.sh").write_text("b\n")
    (r / "tooling/projection.py").write_text("b\n")   # read by no check: never a reason to rebase
    (r / "tooling/tests").mkdir()
    (r / "tooling/tests/t.py").write_text("x\n")
    run(f"git add -A && {git} commit -qm tool && git checkout -q lane")
    assert G.tooling_behind("main", r) == ["tooling/x.sh"]
    run("git rebase -q main")
    assert G.tooling_behind("main", r) == []


def test_a_rebase_over_files_no_check_reads_keeps_the_checks_kept_result(tmp_path):
    """2026-12-10: Helstrom's landing 82 passed its place checks (50 minutes), then lost them to a rebase over
    projection.py and other tooling no check reads."""
    import subprocess
    src = Path(__file__).resolve().parents[1] / "same_inputs.sh"
    r = tmp_path / "r"
    (r / "tooling").mkdir(parents=True)
    (r / "tools").mkdir()
    (r / "docs").mkdir()
    (r / "tooling/gate_files.txt").write_text("tooling/check.sh\n")
    (r / "tooling/check.sh").write_text('source "$(dirname "$0")/same_inputs.sh" "$0" "$@"\necho ran\n')
    (r / "tooling/same_inputs.sh").write_text(src.read_text())
    (r / "tooling/projection.py").write_text("a\n")
    (r / "tools/build.py").write_text("a\n")
    (r / "docs/x.md").write_text("a\n")
    git = "git -c user.email=a@b -c user.name=a"
    env = {**__import__("os").environ, "SAME_INPUTS_DIR": str(tmp_path / "kept"), "ARGONIA_STATE": str(tmp_path / "st")}
    run = lambda c: subprocess.run(c, shell=True, cwd=r, check=True, capture_output=True, text=True, env=env)   # noqa: E731
    run(f"git init -q -b main && git add -A && {git} commit -qm base")
    key = lambda: run("bash tooling/check.sh").stdout.splitlines()[0]   # noqa: E731
    k0 = key()
    for f in ("tooling/projection.py", "docs/x.md"):
        (r / f).write_text("b\n")
        run(f"git add -A && {git} commit -qm other")
        assert key() == k0                                   # read by no check: the kept result stands
    (r / "tools/build.py").write_text("b\n")
    run(f"git add -A && {git} commit -qm code")
    assert key() != k0


def test_the_preflight_says_every_refusal_at_once(monkeypatch, capsys):
    """2026-12-10: Helstrom's landing 83 ran 37 minutes before "rebase first", and 84 was then refused "cards named":
    each refusal needed no build, and the second was learned only after the first was cured."""
    import land_gate as G
    monkeypatch.setattr(G, "tooling_behind", lambda base: ["tooling/land_gate.py"])
    asked = []
    monkeypatch.setattr(G, "step", lambda name, cmd, cure, budget=None: asked.append(name) or name != "ledgers one row a key")
    assert G.preflight("origin/main") == ["rebase first", "ledgers one row a key"]   # each asked whatever came before
    assert set(asked) >= {"no-assets guard", "ledgers one row a key", "red lesson", "skill lessons", "cards named"}
    monkeypatch.setattr(G, "step", lambda name, cmd, cure, budget=None: False)
    assert G.preflight("origin/main") == ["rebase first", "no-assets guard", "ledgers one row a key",
                                          "nothing of another lane's undone", "red lesson", "skill lessons", "cards named"]   # all said, not the first only
    sh = (Path(__file__).resolve().parents[1] / "check_my_place.sh").read_text()
    assert sh.index("--preflight origin/main") < sh.index("same_inputs.sh")   # before the long run


def test_a_rebase_that_changes_the_lane_checks_own_rules_checks_the_lanes_change_again(tmp_path, monkeypatch):
    """2026-12-10, red-f3a5a7: a lane checked before b05593f2b (draft/* also runs test_places_draft.py) rebased onto it
    and landed "re-ran nothing": main had brought no file the lane's change reads, only the check's own rules."""
    monkeypatch.setattr(G, "REPO", tmp_path)
    (tmp_path / "tooling").mkdir(); (tmp_path / "tools/places/draft").mkdir(parents=True)
    (tmp_path / "tooling/gate_files.txt").write_text("tooling/land_gate.py\n")
    (tmp_path / "tooling/land_gate.py").write_text("rule 1\n")
    (tmp_path / "tools/places/draft/doors.py").write_text("x = 1\n")
    git(tmp_path, "init", "-q", "-b", "main"); git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "b")
    git(tmp_path, "branch", "base"); git(tmp_path, "checkout", "-qb", "lane")
    (tmp_path / "tools/places/draft/doors.py").write_text("x = 2\n")
    git(tmp_path, "commit", "-qam", "lane")
    G.stamp_path().write_text(json.dumps({"patch": G.patch_id("base"), "main": git(tmp_path, "rev-parse", "base").strip(),
                                          "inputs": G.inputs_of(["tools/places/draft/doors.py"], []), "at": "now"}))
    git(tmp_path, "checkout", "-q", "base")
    (tmp_path / "tooling/land_gate.py").write_text("rule 2\n")
    git(tmp_path, "commit", "-qam", "the gate's rules"); git(tmp_path, "checkout", "-q", "lane")
    subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", "rebase", "-q", "base"],
                   capture_output=True, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)})
    files, why = G.carry("base")
    assert files == ["tools/places/draft/doors.py"] and "own rules" in why


def test_a_places_figures_and_notes_void_no_green_check_and_a_dirty_file_is_refused_at_the_start(tmp_path, monkeypatch, capsys):
    """2026-12-25: Fort Thornmoth's 47 minute lane check, green, wrote no stamp: the place's own figures' file stood
    uncommitted. The whole check ran again, as its own time log had changed the folder its kept pass was keyed by."""
    monkeypatch.setattr(G, "REPO", tmp_path)
    monkeypatch.setattr(G, "blackout_on", lambda: False)
    place, figures = tmp_path / "newworld/places/p", tmp_path / "docs/place-progress"
    place.mkdir(parents=True); figures.mkdir(parents=True)
    (place / "place.json").write_text("{}\n"); (place / "timelog.jsonl").write_text("{}\n"); (figures / "p.json").write_text("{}\n")
    git(tmp_path, "init", "-q", "-b", "main"); git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "b")
    git(tmp_path, "branch", "base"); git(tmp_path, "checkout", "-qb", "lane")
    (place / "place.json").write_text('{"a": 1}\n')
    assert G.main(["--base", "base"]) == 2                      # in its first second, by the file's name
    assert "place.json" in capsys.readouterr().out
    git(tmp_path, "commit", "-qam", "lane")
    G.stamp_path().write_text(json.dumps({"patch": G.patch_id("base"), "main": git(tmp_path, "rev-parse", "base").strip(),
                                          "inputs": G.inputs_of(["newworld/places/p/place.json"], []), "at": "now"}))
    was = git(tmp_path, "rev-parse", "HEAD:newworld/places/p").strip()
    (figures / "p.json").write_text('{"n": 90}\n')
    (place / "timelog.jsonl").write_text("{}\n{}\n"); (place / "STATE.md").write_text("done\n")
    assert G.dirty_reads() == [] and G.committed()              # uncommitted, they stop no stamp
    git(tmp_path, "add", "-A"); git(tmp_path, "commit", "-qm", "figures and notes")
    assert G.main(["--base", "base"]) == 0                      # committed, the green check stands
    now = git(tmp_path, "rev-parse", "HEAD:newworld/places/p").strip()
    assert was != now and G.same_place("p", was, now)           # and so does the place's whole draft check
    (place / "place.json").write_text('{"a": 2}\n'); git(tmp_path, "commit", "-qam", "a row")
    assert not G.same_place("p", was, git(tmp_path, "rev-parse", "HEAD:newworld/places/p").strip())
    assert G.holds("base") is None
