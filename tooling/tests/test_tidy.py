"""tooling/tidy.py: a lane worktree goes only when its content is on main, compared by content; the bucket keeps
what is referenced or newest; a job's spool goes only once the job has ended and aged."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tidy  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}


def g(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True, env=ENV).stdout.strip()


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A bare origin, a main tree with a few files; lane() adds a worktree on its own branch."""
    for k, v in ENV.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(tidy, "JOBS", tmp_path / "jobs")
    monkeypatch.setattr(tidy, "STATE", tmp_path / "state")
    monkeypatch.setattr(tidy, "AGENTS", tmp_path / "claude")   # never the machine's own transcripts (a gigabyte)
    (tmp_path / "jobs").mkdir()
    origin, main = tmp_path / "o.git", tmp_path / "main"
    g(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    g(tmp_path, "clone", "-q", str(origin), str(main))
    g(main, "checkout", "-q", "-B", "main")
    write(main / "doc.md", "".join(f"line {i} of the plan stays as it is\n" for i in range(30)))
    write(main / "code.py", "def a():\n    return 1\n")
    write(main / "plugin/Argonia/Npcs/Old - 000001_Argonia.esp.yaml", "FormKey: 000001\n")
    g(main, "add", "-A")
    g(main, "commit", "-qm", "base")
    g(main, "push", "-q", "origin", "HEAD:main")
    g(main, "fetch", "-q", "origin")
    return main


def lane(main, name):
    wt = main / ".claude/worktrees" / name
    g(main, "worktree", "add", "-q", "-b", f"worktree-{name}", str(wt), "origin/main")
    return wt


def land_on_main(main, *lane_commits, before=None):
    """Main moves first (another lane's commit), then takes the lane's commits by cherry-pick: new ids."""
    write(main / "other.txt", f"another lane {time.time()}\n")
    g(main, "add", "other.txt")
    g(main, "commit", "-qm", "another lane")
    if before:
        before()
    for c in lane_commits:
        g(main, "cherry-pick", c)
    g(main, "push", "-q", "origin", "HEAD:main")
    g(main, "fetch", "-q", "origin")


def test_landed_by_rebase_with_new_ids(repo):
    wt = lane(repo, "a")
    write(wt / "code.py", "def a():\n    return 2\n")
    write(wt / "new.py", "x = 1\n")
    g(wt, "add", "-A")
    g(wt, "commit", "-qm", "lane a")
    c = g(wt, "rev-parse", "HEAD")
    assert [f for f, _ in tidy.unlanded(repo, wt)] == ["code.py", "new.py"]  # before it lands
    land_on_main(repo, c)
    assert g(repo, "rev-parse", "origin/main") != c
    assert tidy.unlanded(repo, wt) == []


def test_landed_then_main_moved_on(repo):
    """Main took the lane's change, then rewrote the same lines: the lane's version is in main's history."""
    wt = lane(repo, "a")
    write(wt / "code.py", "def a():\n    return 2\n")
    g(wt, "commit", "-qam", "lane a")
    land_on_main(repo, g(wt, "rev-parse", "HEAD"))
    write(repo / "code.py", "def a():\n    return 3  # later work\n")
    g(repo, "commit", "-qam", "later")
    g(repo, "push", "-q", "origin", "HEAD:main")
    g(repo, "fetch", "-q", "origin")
    assert tidy.unlanded(repo, wt) == []


def test_landed_among_parallel_edits_to_the_same_paragraph(repo):
    """The landing resolved a conflict: main never held the lane's exact file, but holds every clause it added."""
    wt = lane(repo, "a")
    write(wt / "doc.md", (wt / "doc.md").read_text().replace(
        "line 5 of the plan stays as it is\n", "line 5 of the plan: the placement check reads 120 actors; some routes are long.\n"))
    g(wt, "commit", "-qam", "lane a")
    text = (repo / "doc.md").read_text().replace(
        "line 5 of the plan stays as it is\n",
        "line 5 of the plan: the placement check reads 120\n  actors; and a clause main added in parallel.\n")
    write(repo / "doc.md", text)
    g(repo, "commit", "-qam", "landed by hand, re-wrapped, one clause replaced")
    g(repo, "push", "-q", "origin", "HEAD:main")
    g(repo, "fetch", "-q", "origin")
    left = tidy.unlanded(repo, wt)
    assert [f for f, _ in left] == ["doc.md"]  # "some routes are long." never reached main: real, kept
    write(repo / "doc.md", text.replace("in parallel.\n", "in parallel. some routes are long.\n"))
    g(repo, "commit", "-qam", "the last clause")
    g(repo, "push", "-q", "origin", "HEAD:main")
    g(repo, "fetch", "-q", "origin")
    assert tidy.unlanded(repo, wt) == []


def test_uncommitted_generated_files_superseded_by_a_later_run(repo):
    wt = lane(repo, "a")
    old = time.time() - 3600
    # the lane's build regenerated the record tree: a renamed record (form id in the name), never committed
    (wt / "plugin/Argonia/Npcs/Old - 000001_Argonia.esp.yaml").unlink()
    f = wt / "plugin/Argonia/Npcs/Old - 000002_Argonia.esp.yaml"
    write(f, "FormKey: 000002\n")
    os.utime(f, (old, old))
    write(wt / "doc.md", (repo / "doc.md").read_text())  # touched, identical to main
    assert [x for x, _ in tidy.unlanded(repo, wt)] == [
        "plugin/Argonia/Npcs/Old - 000001_Argonia.esp.yaml", "plugin/Argonia/Npcs/Old - 000002_Argonia.esp.yaml"]
    # main's later run of the generator
    g(repo, "mv", "plugin/Argonia/Npcs/Old - 000001_Argonia.esp.yaml", "plugin/Argonia/Npcs/Old - 000003_Argonia.esp.yaml")
    g(repo, "commit", "-qam", "plugin regenerated")
    g(repo, "push", "-q", "origin", "HEAD:main")
    g(repo, "fetch", "-q", "origin")
    assert tidy.unlanded(repo, wt) == []


def test_real_unlanded_work_is_kept(repo):
    wt = lane(repo, "a")
    write(wt / "code.py", "def a():\n    return 2\n")
    g(wt, "commit", "-qam", "lane a, never landed")
    write(wt / "notes.md", "an untracked file nobody committed\n")
    write(wt / "doc.md", (wt / "doc.md").read_text() + "an uncommitted paragraph of real work\n")
    land_on_main(repo)  # main moves on without it, and edits the same hand-written file elsewhere
    assert sorted(f for f, _ in tidy.unlanded(repo, wt)) == ["code.py", "doc.md", "notes.md"]
    # the snapshot never touched the lane's own index or files
    assert g(wt, "diff", "--cached", "--name-only") == "" and g(wt, "diff", "--name-only") == "doc.md"
    assert g(wt, "ls-files", "-o", "--exclude-standard") == "notes.md"


def test_hand_file_is_not_superseded_by_date(repo):
    """Only generated trees count as landed because main changed them later; a hand-written file never does."""
    wt = lane(repo, "a")
    f = wt / "code.py"
    write(f, "def a():\n    return 2\n")
    os.utime(f, (time.time() - 3600,) * 2)
    write(repo / "code.py", "def a():\n    return 1\n\n\ndef b():\n    return 5\n")
    g(repo, "commit", "-qam", "main edits the same file later")
    g(repo, "push", "-q", "origin", "HEAD:main")
    g(repo, "fetch", "-q", "origin")
    assert [x for x, _ in tidy.unlanded(repo, wt)] == ["code.py"]


def test_tidy_removes_landed_and_keeps_unlanded(repo, monkeypatch):
    done, kept = lane(repo, "done"), lane(repo, "kept")
    write(done / "code.py", "def a():\n    return 2\n")
    g(done, "commit", "-qam", "lane done")
    write(done / "out.log", "left behind, ignored by nobody\n")
    write(kept / "doc.md", (kept / "doc.md").read_text() + "work that never landed\n")

    def also_out_log():
        write(repo / "out.log", "left behind, ignored by nobody\n")
        g(repo, "add", "out.log")
        g(repo, "commit", "-qm", "the log too")

    land_on_main(repo, g(done, "rev-parse", "HEAD"), before=also_out_log)
    lines = []
    # fresh worktrees are not idle yet: nothing goes
    monkeypatch.setattr(tidy, "IDLE_H", 3)
    assert tidy.tidy_worktrees(repo, False, True, lines.append) == [] and done.is_dir()
    monkeypatch.setattr(tidy, "IDLE_H", 0)
    monkeypatch.setattr(tidy, "LOUD_H", 1e9)
    dry = tidy.tidy_worktrees(repo, True, True, lines.append)
    assert done.is_dir() and any("would remove worktree done" in s for s in dry)
    said = tidy.tidy_worktrees(repo, False, True, lines.append)
    assert not done.exists() and kept.is_dir()
    assert "worktree-done" not in g(repo, "branch", "--list") and "worktree-kept" in g(repo, "branch", "--list")
    assert any("removed worktree done" in s for s in said)
    k = next(s for s in said if "keep kept" in s)
    assert "doc.md" in k and "ABANDONED" not in k
    monkeypatch.setattr(tidy, "LOUD_H", 0)
    assert any(s.startswith("ABANDONED WORK") for s in tidy.tidy_worktrees(repo, False, True, lines.append))
    # a lane branch whose worktree someone removed by hand: the same rule on its tip
    g(repo, "branch", "worktree-gone-landed", g(repo, "rev-parse", "origin/main~1"))
    gone = lane(repo, "gone")
    write(gone / "code.py", "def never_landed():\n    return 9\n")
    g(gone, "commit", "-qam", "never landed")
    g(repo, "worktree", "remove", "--force", str(gone))
    said = tidy.tidy_worktrees(repo, False, True, lines.append)
    branches = g(repo, "branch", "--list")
    assert "worktree-gone-landed" not in branches and "worktree-gone" in branches
    assert any("keep branch worktree-gone " in s and "code.py" in s for s in said)
    # a second run changes nothing
    assert kept.is_dir() and (kept / "doc.md").read_text().endswith("work that never landed\n")


def test_in_use_worktree_is_kept_and_interrupted_removal_finishes(repo, monkeypatch):
    monkeypatch.setattr(tidy, "IDLE_H", 0)
    wt = lane(repo, "a")
    # a job_guard job started from it
    for ext, text in (("state", "running"), ("pid", str(os.getpid())), ("cwd", str(wt / "sub"))):
        (tidy.JOBS / f"build.{ext}").write_text(text)
    lines = []
    tidy.tidy_worktrees(repo, False, False, lines.append)
    assert wt.is_dir() and any("job build runs from it" in s for s in lines)
    (tidy.JOBS / "build.state").write_text("done")
    # a live session's lock, then a dead session's
    g(repo, "worktree", "lock", "--reason", f"claude agent a (pid {os.getpid()})", str(wt))
    tidy.tidy_worktrees(repo, False, False, lines.append)
    assert wt.is_dir()
    g(repo, "worktree", "unlock", str(wt))
    g(repo, "worktree", "lock", "--reason", "claude agent a (pid 2147483646 start 1)", str(wt))
    # a removal that was cut off after its proof: half the files gone, the marker there
    gd = Path(g(wt, "rev-parse", "--path-format=absolute", "--git-dir"))
    (gd / "tidy-landed").write_text("x")
    (wt / "code.py").unlink()
    tidy.tidy_worktrees(repo, False, False, lines.append)
    assert not wt.exists() and "worktree-a" not in g(repo, "branch", "--list")


def obj(key, gb, days_old, now):
    return {"key": key, "size": int(gb * 2**30), "mtime": now - days_old * 86400}


def test_bucket_keeps_referenced_or_newest():
    now = time.time()
    objects = [obj(f"nw/terrain/{b}/heightmap.npy", 0.1, d, now) for b, d in
               (("20261101T000000Z", 10), ("20261105T000000Z", 6), ("20261109T204317Z", 2), ("20261111T100156Z", 0.5))]
    objects += [obj(f"nw/plugin/{b}/ArgoniaNewWorld.esm", 0.3, d, now) for b, d in
                (("20261105T000000Z", 6), ("20261109T204317Z", 2), ("20261111T100156Z", 0.5))]
    objects += [obj("nw/lod/aaaa.tar", 1.6, 5, now), obj("nw/lod/bbbb.tar", 1.6, 3, now), obj("nw/lod/cccc.tar", 1.6, 2, now)]
    objects += [obj("mods/big.7z", 15, 30, now), obj("nw/maps/map.png", 0.01, 30, now), obj("nw/lodmodels/k.tar", 0.2, 9, now)]
    refs = {"nw/terrain/": {"20261109T204317Z": "helstrom's held ground", "20261111T100156Z": "the current terrain build"},
            "nw/plugin/": {"20261109T204317Z": "the world file on the play machine"},
            "nw/lod/": {"bbbb": "the LOD on argonia-play"}}
    delete, keep, other = tidy.bucket_plan(objects, refs, now)
    assert sorted(n for n, *_ in delete) == ["nw/lod/aaaa", "nw/plugin/20261105T000000Z", "nw/terrain/20261101T000000Z",
                                              "nw/terrain/20261105T000000Z"]
    kept = {n: why for n, _, _, why in keep}
    assert kept["nw/terrain/20261109T204317Z"] == "helstrom's held ground"
    assert kept["nw/plugin/20261111T100156Z"] == "the newest there" and kept["nw/lod/cccc"] == "the newest there"
    assert kept["nw/lod/bbbb"] == "the LOD on argonia-play"
    assert set(other) == {"mods/", "nw/maps/", "nw/lodmodels/"}
    assert not any(k.startswith(("mods/", "nw/maps/", "nw/lodmodels/")) for _, _, keys, _ in delete for k in keys)


def test_bucket_grace_keeps_what_was_just_written():
    now = time.time()
    objects = [obj("nw/lod/old.tar", 1, 0.2, now), obj("nw/lod/new.tar", 1, 0.1, now), obj("nw/lod/ancient.tar", 1, 9, now)]
    delete, keep, _ = tidy.bucket_plan(objects, {}, now)
    assert [n for n, *_ in delete] == ["nw/lod/ancient"]
    assert {n: w for n, _, _, w in keep}["nw/lod/old"].startswith("written under")


def test_stale_jobs_spare_live_and_recent(tmp_path):
    now, old = time.time(), time.time() - 5 * 86400

    def job(name, state, rc=None, pid="2147483646", t=old):
        for ext, text in (("state", state), ("pid", pid), ("log", "x"), ("cmd", "x")) + ((("rc", rc),) if rc else ()):
            f = tmp_path / f"{name}.{ext}"
            f.write_text(text)
            os.utime(f, (t, t))

    job("old-done", "done", rc="0")
    job("old.dotted-name", "done", rc="1")
    job("old-cut-off", "running")            # no rc: job_resume.sh still owes it a relaunch
    job("old-alive", "running", pid=str(os.getpid()))
    job("fresh", "done", rc="0", t=now)
    for n in (".seq", ".seq.lock", "gpu.lock", "gpu.lock.slot", "RESUMED-new"):
        (tmp_path / n).write_text("1")
    (tmp_path / "RESUMED-old").write_text("1")
    os.utime(tmp_path / "RESUMED-old", (old, old))
    assert [n for n, _ in tidy.stale_jobs(tmp_path, now, 2)] == ["RESUMED-old", "old-done", "old.dotted-name"]


def test_a_live_sessions_scratch_is_never_removed(tmp_path):
    """A session's scratch folder goes only when no process of the session runs, its transcript has not been
    written for SESSION_DAYS and nothing in it changed for the scratch age."""
    now, old = time.time(), time.time() - 10 * 86400
    tmp, projects = tmp_path / "tmp", tmp_path / "projects"
    base = tmp / f"claude-{os.getuid()}" / "-home-proj"

    def session(sid, transcript_age_days=None, in_project="-home-proj", sub=False):
        f = base / sid / "scratchpad" / "run.sh"
        write(f, "x")
        for q in (f, f.parent, f.parent.parent):
            os.utime(q, (old, old))                      # the scratch itself is old in every case
        if transcript_age_days is not None:
            t = projects / in_project / (f"{sid}/subagents/a.jsonl" if sub else f"{sid}.jsonl")
            write(t, "{}")
            for q in (t, *(t.parents[:2] if sub else ())):
                os.utime(q, (now - transcript_age_days * 86400,) * 2)

    session("ended", transcript_age_days=10)
    session("no-transcript")
    session("waiting", transcript_age_days=1)            # silent for a day (a long job, the owner away): live
    session("other-project", transcript_age_days=0.1, in_project="-home-proj--claude-worktrees-x")
    session("only-subagents-write", transcript_age_days=0.1, sub=True)
    session("has-process", transcript_age_days=10)       # e.g. its hold job still runs
    got = {p.name for p, _ in tidy.stale_scratch(now, 2, tmp=tmp, projects=projects, procs={"has-process"})}
    assert got == {"ended", "no-transcript"}
    # scratch written a minute ago is kept even when the session cannot be found at all
    write(base / "no-transcript" / "scratchpad" / "new.sh", "x")
    got = {p.name for p, _ in tidy.stale_scratch(now, 2, tmp=tmp, projects=projects, procs=set())}
    assert got == {"ended", "has-process"}


def test_session_procs_reads_this_process_tree(monkeypatch):
    sid = "test-session-of-tidy"
    # the child says it is ready only once it runs with its own environment: a process read between its fork and
    # its exec still shows its parent's
    p = subprocess.Popen(["sh", "-c", "echo ready; read x"], env={**os.environ, "CLAUDE_CODE_SESSION_ID": sid},
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)   # no exec after "ready": it empties environ a moment
    assert p.stdout.readline().strip() == "ready"
    try:
        assert sid in tidy.session_procs()
        assert tidy.session_live(sid, time.time(), tidy.session_procs(), projects=Path("/nonexistent"))
    finally:
        p.kill()
        p.wait()
    assert tidy.session_live(sid, time.time(), tidy.session_procs(), projects=Path("/nonexistent")) is None


def test_a_job_that_only_waits_is_left_out_on_request(tmp_path):
    def job(name, argv, cwd):
        (tmp_path / f"{name}.state").write_text("running\n")
        (tmp_path / f"{name}.pid").write_text(f"{os.getpid()}\n")
        (tmp_path / f"{name}.cmd").write_bytes(b"".join(a.encode() + b"\0" for a in argv))
        (tmp_path / f"{name}.cwd").write_text(f"{cwd}\n")

    job("hold", ["sleep", "14400"], "/main")
    job("hold2", ["/usr/bin/sleep", "4h"], "/main")
    job("build", ["tools/newworld/rebuild.sh", "run"], "/main")
    job("sleepy", ["bash", "-c", "sleep 5; make"], "/main")
    assert {n for n, _ in tidy.job_cwds(tmp_path)} == {"hold", "hold2", "build", "sleepy"}
    assert {n for n, _ in tidy.job_cwds(tmp_path, waits=False)} == {"build", "sleepy"}


def _age(p, days):
    t = time.time() - days * 86400
    os.utime(p, (t, t))


def test_old_subagent_transcripts(tmp_path):
    proj = tmp_path / "projects" / "-p"
    now = time.time()
    for sid in ("ended", "live"):
        top = proj / f"{sid}.jsonl"
        write(top, "{}")
        old, new = proj / sid / "subagents" / "old.jsonl", proj / sid / "subagents" / "new.jsonl"
        write(old, "x")
        write(new, "x")
        for q in (top, old, proj / sid / "subagents", proj / sid):
            _age(q, 10)
        if sid == "live":
            os.utime(new, (now, now))      # a live session wrote just now: its old subagent files stay
        else:
            _age(new, 5)
    got = tidy.old_subagent_transcripts(now, 7, tmp_path / "projects", set())
    assert [(p.parent.parent.name, p.name) for p, _ in got] == [("ended", "old.jsonl")]
    assert tidy.old_subagent_transcripts(now, 7, tmp_path / "projects", {"ended"}) == []
    assert (proj / "ended.jsonl").exists()


def test_vscode_servers_keep_newest_and_in_use(tmp_path):
    for i, n in enumerate(("Stable-a", "Stable-b", "Stable-c", "Stable-d")):
        write(tmp_path / n / "f", "x")
        _age(tmp_path / n, 10 - i)
    p = subprocess.Popen(["sleep", "30"], cwd=tmp_path / "Stable-b")
    try:
        assert {d.name for d, _ in tidy.old_vscode_servers(tmp_path)} == {"Stable-a", "Stable-c"}
    finally:
        p.kill()
        p.wait()
    assert {d.name for d, _ in tidy.old_vscode_servers(tmp_path)} == {"Stable-a", "Stable-b", "Stable-c"}


def test_claude_versions_keep_current_and_newest_other(tmp_path):
    for i, n in enumerate(("1", "2", "3", "4")):
        write(tmp_path / n, "x")
        _age(tmp_path / n, 10 - i)
    assert {d.name for d, _ in tidy.old_claude_versions(tmp_path, tmp_path / "2")} == {"1", "3"}


def test_pip_cache_only_when_big(tmp_path):
    write(tmp_path / "pip" / "a", "x" * 1000)
    assert tidy.big_pip_cache(tmp_path / "pip", 200) == []
    assert [p for p, _ in tidy.big_pip_cache(tmp_path / "pip", 0.0005)] == [tmp_path / "pip"]
    assert tidy.big_pip_cache(tmp_path / "none", 200) == []


def test_unnamed_stills_keep_what_a_ledger_names_and_new_ones(tmp_path):
    main, base = tmp_path / "main", tmp_path / "state" / "ingame-check"
    write(main / "newworld/places/p/walk-faults.jsonl", '{"stills": ["kept.png"]}\n')
    for n in ("kept.png", "gone.jpg", "new.png"):
        write(base / "w" / n, "x")
    old = time.time() - 10 * 86400
    for n in ("kept.png", "gone.jpg"):
        os.utime(base / "w" / n, (old, old))
    assert [p.name for p, _ in tidy.unnamed_stills(main, time.time(), 2, base, at_least=0)] == ["gone.jpg"]
    assert tidy.unnamed_stills(main, time.time(), 2, base) == []      # too little to read every ledger for


def test_raw_walk_films_go_once_cut_but_never_the_current_walk(tmp_path):
    for w in ("a", "b", "c"):
        write(tmp_path / w / "raw.mkv", "raw")
    for w in ("a", "c"):
        write(tmp_path / w / "film.mp4", "cut")
    write(tmp_path / "current", "c\n")
    assert [p for p, _ in tidy.raw_walk_films(tmp_path)] == [tmp_path / "a" / "raw.mkv"]
    assert tidy.raw_walk_films(tmp_path / "none") == []


def test_tidy_disk_applies_the_four_rules(tmp_path, monkeypatch):
    home = tmp_path / "home"
    monkeypatch.setattr(tidy, "HOME", home)
    monkeypatch.setattr(tidy, "STATE", home / ".argonia/state")
    monkeypatch.setattr(tidy, "JOBS", home / ".argonia/jobs")
    monkeypatch.setattr(tidy, "PIP_MB", 0.0005)
    monkeypatch.setattr(tidy, "session_procs", lambda: set())
    monkeypatch.setattr(tidy, "stale_scratch", lambda now: [])
    monkeypatch.setattr(tidy.shutil, "which", lambda *a, **k: str(home / ".local/share/claude/versions/2"))
    old = home / ".claude/projects/-p/s/subagents/a.jsonl"
    write(old, "x")
    for q in (old, old.parent, old.parent.parent):
        _age(q, 20)
    write(home / ".cache/pip/x", "y" * 1000)
    for n, d in (("Stable-a", 9), ("Stable-b", 1)):
        write(home / ".vscode/cli/servers" / n / "f", "x")
        _age(home / ".vscode/cli/servers" / n, d)
    for n, d in (("1", 9), ("2", 5), ("3", 1)):
        write(home / ".local/share/claude/versions" / n, "x")
        _age(home / ".local/share/claude/versions" / n, d)
    lines = []
    tidy.tidy_disk(tmp_path, True, lines.append)
    assert old.exists() and (home / ".cache/pip/x").exists()
    tidy.tidy_disk(tmp_path, False, lines.append)
    tidy.tidy_disk(tmp_path, False, lines.append)     # twice is safe
    assert not old.exists() and not (home / ".cache/pip").exists()
    assert not (home / ".vscode/cli/servers/Stable-a").exists() and (home / ".vscode/cli/servers/Stable-b").exists()
    assert not (home / ".local/share/claude/versions/1").exists()
    assert any("a subagent transcript" in l for l in lines)


def test_navmesh_rasters_go_once_their_build_ended(tmp_path):
    old = tmp_path / "out/places/draft_check/p/navmesh/in/height.f32"
    nested = tmp_path / "out/places/draft_check/p/navmesh/p/in/water.f32"
    new = tmp_path / "out/newworld/navmesh-samples/marsh/in/water.f32"
    keep = tmp_path / "out/places/draft_check/p/navmesh/in/cells.json"
    world = tmp_path / "out/newworld/plugin/navmesh/in/height.f32"
    for f in (old, nested, new, keep, world):
        write(f, "x")
    for f in (old, nested, keep, world):
        _age(f, 9)
    # ended builds: build.json written after the rasters; the sample's build runs still (no build.json yet)
    for d in (old.parent.parent, nested.parent.parent, world.parent.parent):
        write(d / "build.json", "{}")
    got = [p for p, _ in tidy.navmesh_rasters([tmp_path])]
    assert got == [old, nested]  # a running build's rasters, the json beside them and the world's own navmesh stay
    write(new.parent.parent / "build.json", "{}")
    _age(new.parent.parent / "build.json", 1)   # a build.json older than the rasters: a new build has begun
    assert new not in [p for p, _ in tidy.navmesh_rasters([tmp_path])]


def test_a_raster_a_new_round_wrote_since_the_listing_stays(tmp_path):
    import fcntl
    f = tmp_path / "navmesh/group/in/height.f32"
    write(f, "x")
    _age(f, 2)
    write(f.parent.parent / "build.json", "{}")
    _age(f.parent.parent / "build.json", 1)
    with open(tmp_path / "navmesh/.group.lock", "w") as lk:   # a build is in the folder
        fcntl.flock(lk, fcntl.LOCK_EX)
        assert not tidy.rm_raster(f) and f.exists()
    write(f, "y")                                             # the next round's, newer than the last build.json
    assert not tidy.rm_raster(f) and f.exists()
    _age(f, 2)
    assert tidy.rm_raster(f) and not f.exists()


def test_pack_cut_keeps_what_anything_names(tmp_path):
    import pack_cut
    mods = tmp_path / "mods"
    t = mods / "m" / "Textures" / "arch"
    for n in ("wall.dds", "wall_n.dds", "orphan.dds", "vanilla.dds"):
        write(t / n, "x")
    write(mods / "m" / "textures" / "terrain" / "w" / "tile.dds", "x")
    write(mods / "packed" / "a.bsa", "x")
    write(mods / "packed" / "textures" / "orphan2.dds", "x")
    write(mods / "skip" / "textures" / "orphan3.dds", "x")
    path = b"textures\\arch\\wall.dds"
    nif = b"\x00" + len(path).to_bytes(4, "little") + path
    assert pack_cut.names(nif, True) == {"textures\\arch\\wall.dds"}
    refs = {pack_cut.norm(x) for x in pack_cut.names(nif, True)}
    write(mods / "m" / "meshes" / "arch" / "wall.nif", "x")
    write(mods / "m" / "meshes" / "arch" / "lost.nif", "x")
    write(mods / "m" / "meshes" / "actors" / "c" / "skeleton.nif", "x")
    refs.add("arch\\wall.nif")
    got = pack_cut.unused(mods, refs, {"arch\\vanilla.dds"}, rows={"m", "packed"})
    # named, its map, a replacer, the engine's folder, a mod with its own archive and an unpushed row all stay
    assert sorted(p.name for p in got) == ["lost.nif", "orphan.dds"]
    plug = b"MODL" + b"\x10\x00" + b"Arch\\Wall.nif\x00" + b"x\\y.dds\x00"
    assert {pack_cut.norm(x) for x in pack_cut.names(plug)} == {"arch\\wall.nif", "x\\y.dds"}
    odd = b"\x00" + "dishes°.nif".encode("cp1252") + b"\x00" + b'{"model": "22mjymeshes/b1.nif"}'
    assert {pack_cut.norm(x) for x in pack_cut.names(odd)} == {"dishes°.nif", "22mjymeshes\\b1.nif"}
    assert pack_cut.plan(tmp_path / "nostack") == []  # nothing pushed: nothing cut, no scan


def test_pack_cut_keeps_texture_alias_sources(tmp_path):
    import json
    import pack_cut
    t = tmp_path / "a.json"
    t.write_text(json.dumps({"aliases": {"textures\\plants\\a.dds": ["bmv", "textures\\landscape\\plants\\a.dds"]}}))
    assert pack_cut.alias_sources(t) == {"landscape\\plants\\a.dds"}


def test_pack_cut_leaves_a_row_mid_stage(tmp_path):
    """A row being laid again (stage progress on disk) is never cut, though its old staged record was pushed."""
    import hashlib
    import json
    import pack_cut
    for d in ("staged", "push", "progress"):
        (tmp_path / d).mkdir()
    (tmp_path / "staged" / "bmv.files.json").write_text(json.dumps({"a": "h"}))
    (tmp_path / "push" / "sent.json").write_text(json.dumps({"bmv": hashlib.sha256(b"ah").hexdigest()}))
    assert pack_cut.pushed_rows(tmp_path) == {"bmv"}
    (tmp_path / "progress" / "bmv.json").write_text("{}")
    assert pack_cut.pushed_rows(tmp_path) == set()


def test_a_nif_path_followed_by_a_printable_length_byte_is_read():
    """A NIF string runs straight into the next string's 4-byte length; 48 is "0", which a printable-run reader takes
    for part of the path and so misses it (the bloatspore's texture, cut while its model was in use)."""
    import pack_cut as pc
    path = b"textures\\here there be monsters - curse of cipactli\\clutter\\bloatspore04.dds"
    nxt = b"textures\\architecture\\farmhouse\\mushroom04_n.dds"
    assert len(nxt) == 48
    data = b"\x00\x00\x00@" + len(path).to_bytes(4, "little") + path + len(nxt).to_bytes(4, "little") + nxt + b"\x00\x00"
    got = pc.names(data, True)
    assert path.decode() in got and nxt.decode() in got


def test_a_live_sessions_worktree_goes_once_idle_with_everything_on_main(repo, monkeypatch):
    monkeypatch.setattr(tidy, "IDLE_H", 0)
    monkeypatch.setattr(tidy, "LOCK_IDLE_H", 0)
    done, held = lane(repo, "done"), lane(repo, "held")
    write(held / "new.py", "x = 1\n")
    g(held, "add", "-A")
    g(held, "commit", "-qm", "work not on main")
    for wt in (done, held):
        g(repo, "worktree", "lock", "--reason", f"claude agent (pid {os.getpid()})", str(wt))
    tidy.tidy_worktrees(repo, False, True, lambda s: None)
    assert not done.exists() and held.is_dir()   # the lock keeps only unlanded work
    monkeypatch.setattr(tidy, "LOCK_IDLE_H", 1e9)
    keep = lane(repo, "fresh")
    g(repo, "worktree", "lock", "--reason", f"claude agent (pid {os.getpid()})", str(keep))
    tidy.tidy_worktrees(repo, False, True, lambda s: None)
    assert keep.is_dir()   # not idle long enough: its session's lock holds


def _age(p: Path, days: float):
    t = time.time() - days * 86400
    for q in [*p.rglob("*"), p] if p.is_dir() else [p]:
        os.utime(q, (t, t), follow_symlinks=False)


def test_place_builder_copies_of_gone_worktrees_go(tmp_path):
    import hashlib
    main, live = tmp_path / "main", tmp_path / "lane"
    live.mkdir()
    h = hashlib.sha1(str(live.resolve()).encode()).hexdigest()[:8]
    for n in ("main", "ArgoniaNav", h, "deadbeef"):
        (main / "out/tools" / n).mkdir(parents=True)
    assert [p.name for p, _ in tidy.old_place_tools(main, [live])] == ["deadbeef"]


def test_navmesh_samples_keep_their_verdicts(tmp_path):
    main = tmp_path
    d = main / "out/newworld/navmesh-samples/coast"
    for f in ("check.json", "build.json", "in/h.f32", "cache/c.json", "navi.json"):
        write(d / f, "x")
    _age(d, 2)
    assert sorted(p.name for p, _ in tidy.navmesh_sample_leftovers(main, time.time())) == ["cache", "in", "navi.json"]
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.navmesh.__main__ import keep_verdicts
    keep_verdicts(d)
    assert sorted(p.name for p in d.iterdir()) == ["build.json", "check.json"]


def test_keyed_answers_unused_for_days_go(tmp_path):
    c = tmp_path / "baseindex"
    write(c / "old.json", "x")
    write(c / "new.json", "x")
    _age(c / "old.json", 3)
    assert [p.name for p, _ in tidy.unused_keyed(c, time.time(), 2, "w")] == ["old.json"]


def test_look_tiles_and_a_lanes_old_stills_go(tmp_path, monkeypatch):
    monkeypatch.setattr(tidy, "HOME", tmp_path / "home")
    main, ln = tmp_path / "main", tmp_path / "lane"
    tiles = tmp_path / "home/.argonia/state/ingame-check/701-x-tiles"
    write(tiles / "t-r0c0.png", "x")
    write(tmp_path / "home/.argonia/state/ingame-check/701-x.png", "the still itself")
    write(main / "out/places/look/p/a.png", "main's still")
    write(ln / "out/places/look/p/old.png", "x")
    write(ln / "out/places/look/p/new.png", "x")
    write(main / "out/places/look/8bcca844t/p/lane.png", "a lane's, drawn through the main tree")
    _age(main / "out/places/look/8bcca844t/p/lane.png", 2)
    for p in (tiles, tmp_path / "home/.argonia/state/ingame-check/701-x.png", main / "out/places/look/p/a.png",
              ln / "out/places/look/p/old.png"):
        _age(p, 2)
    got = sorted(str(p.relative_to(tmp_path)) for p, _ in tidy.look_leftovers(main, [ln], time.time()))
    assert got == ["home/.argonia/state/ingame-check/701-x-tiles", "lane/out/places/look/p/old.png",
                   "main/out/places/look/8bcca844t/p/lane.png"]


def test_a_landed_lanes_own_out_goes_with_its_worktree(repo, monkeypatch):
    monkeypatch.setattr(tidy, "IDLE_H", 0)
    wt = lane(repo, "a")
    write(repo / ".git/info/exclude", "out/\n")   # out/ is ignored, as the real tree's .gitignore has it
    write(wt / "out/places/shards/p/check.json", "{}")
    tidy.tidy_worktrees(repo, False, True, lambda s: None)
    assert not wt.exists()


def test_transcripts_over_a_week_go_never_a_live_sessions(tmp_path):
    pr, now = tmp_path / "projects", time.time()
    for f in ("p/old.jsonl", "p/old/subagents/a.jsonl", "p/live.jsonl", "p/live/subagents/b.jsonl", "p/new.jsonl"):
        write(pr / f, "{}")
    for f in ("p/old.jsonl", "p/old", "p/live.jsonl", "p/live"):
        _age(pr / f, 8)
    got = sorted(str(p.relative_to(pr)) for p, _ in tidy.old_transcripts(now, projects=pr, procs={"live"}))
    assert got == ["p/old.jsonl", "p/old/subagents/a.jsonl"]
    for p, _ in tidy.old_transcripts(now, projects=pr, procs={"live"}):
        p.unlink()
    assert tidy.empty_dirs(pr) == [pr / "p/old/subagents", pr / "p/old"]


def test_gits_clean_up_runs_beside_the_tidy_never_inside_a_landing_or_an_update(repo):
    """2026-12-25: 6,915 loose objects: any git command, a landing's among them, could start git's own clean-up."""
    import fcntl
    said, started = [], []
    go = lambda: tidy.git_housekeeping(repo, False, said.append, start=lambda cmd, **k: started.append((cmd, k)))  # noqa: E731
    go()
    assert g(repo, "config", "gc.auto") == "0" and not started                 # few loose objects: only the setting
    (repo / ".git/gc.log").write_text("warning: There are too many unreachable loose objects")
    (repo / ".git/worktrees/x/rebase-merge").mkdir(parents=True)
    go()
    assert "mid-rebase" in said[-1]
    (repo / ".git/worktrees/x/rebase-merge").rmdir()
    with (repo / ".git/worktrees/x/land.lock").open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        held.write("make land (pid 1"); held.flush()
        assert tidy.git_waits(repo) is None                                    # a lane check is no landing
        held.seek(0); held.write("land.sh (pid 1, "); held.flush()
        go()
        assert "land.lock is held" in said[-1]
    write(tidy.STATE / "play-machine-updating", "")
    go()
    assert "update" in said[-1] and tidy.git_gc(repo, said.append, patience=-1) == 0   # asked again when its turn comes
    assert (repo / ".git/gc.log").exists() and not started
    (tidy.STATE / "play-machine-updating").unlink()
    go()
    assert started[0][0][-1] == "gc" and started[0][1]["start_new_session"]


def test_gits_clean_up_leaves_a_young_object_no_commit_holds(repo):
    (repo / ".git/gc.log").write_text("x")
    sha = subprocess.run(["git", "-C", str(repo), "hash-object", "-w", "--stdin"], input="a lane is mid-commit", capture_output=True, text=True).stdout.strip()
    said = []
    assert tidy.git_gc(repo, said.append) == 0 and "done in" in said[-1]
    assert not (repo / ".git/gc.log").exists() and g(repo, "cat-file", "-p", sha) == "a lane is mid-commit"


def test_the_worktree_tool_turns_gits_own_clean_up_off():
    assert "config gc.auto 0" in (Path(tidy.__file__).parent / "worktree.sh").read_text()


def test_nothing_but_stack_py_deletes_under_the_staged_mods(tmp_path, monkeypatch):
    """2026-12-09 14:10: the tidy's automatic cut (pack_cut, run at a landing) deleted 87 models and textures of seven
    staged mods that the game files reach (red-b26129). The staged mods are stack.py's alone."""
    import pytest
    import pack_cut
    import tidy
    monkeypatch.setattr(tidy, "STACK_ROOT", tmp_path / "stack")
    f = tmp_path / "stack" / "MO2" / "mods" / "m" / "meshes" / "a.nif"
    f.parent.mkdir(parents=True)
    f.write_text("x")
    with pytest.raises(RuntimeError, match="only stack.py changes"):
        tidy._rm(f)
    assert f.exists()
    assert "unused_pack_files" not in Path(tidy.__file__).read_text()
    monkeypatch.setattr(pack_cut, "plan", lambda *a, **k: [f])
    monkeypatch.setattr(pack_cut, "STACK", tmp_path / "stack")
    with pytest.raises(SystemExit, match="lists only"):
        pack_cut.main([])
    assert f.exists()


def test_pack_cut_keeps_the_models_our_still_copies_are_made_from(tmp_path, monkeypatch):
    """The cut took the held models of our still copies (no plugin names them: ours place the copy), and the update's
    still build went red; they are reached through tools/newart/still.py's list."""
    import pack_cut
    from tools.newart import still
    monkeypatch.setattr(still, "models", lambda: ["plants/CITSSugarCaneINGR.nif"])
    monkeypatch.setattr(still, "rigs", lambda: {})
    monkeypatch.setattr(still, "hides", lambda: {})
    assert "plants\\citssugarcaneingr.nif" in pack_cut.held_sources()



def test_a_sessions_pieces_go_once_raw_holds_them_and_its_raw_once_cut_and_read(tmp_path):
    """2026-12-10: 13 GB of walk film was each session twice (seg/ and raw.mkv), and no session's raw ever went."""
    s = "session-20261209-0757"
    write(tmp_path / s / "seg" / "a.mkv", "x" * 100)
    write(tmp_path / s / "raw.mkv", "x" * 100)
    write(tmp_path / (s + "b") / "seg" / "a.mkv", "x" * 100)          # raw not yet made: its pieces stay
    write(tmp_path / "session-20261210-0308b" / "seg" / "a.mkv", "x")  # recording now
    write(tmp_path / "current", "session-20261210-0308b\n")
    got = [p for p, _ in tidy.raw_walk_films(tmp_path)]
    assert got == [tmp_path / s / "seg"]
    write(tmp_path / s / "cut.done", "t")
    assert [p for p, _ in tidy.raw_walk_films(tmp_path)] == [tmp_path / s / "seg"]   # cut, not yet read
    write(tmp_path / s / "inspected.done", "t")
    got = [p for p, _ in tidy.raw_walk_films(tmp_path)]
    assert set(got) == {tmp_path / s / "seg", tmp_path / s / "raw.mkv", tmp_path / (s + "b") / "seg"}


# ------------------------------------------------------------------ one at a time, at once above the floor, a budget

@pytest.fixture
def bare(tmp_path, monkeypatch):
    monkeypatch.setattr(tidy, "STATE", tmp_path / "state")
    monkeypatch.setattr(tidy, "HOME", tmp_path / "home")
    monkeypatch.delenv("TIDY_FULL", raising=False)
    return tmp_path


def test_above_the_floor_returns_at_once_without_walking(bare, monkeypatch, capsys):
    monkeypatch.setattr(tidy, "FLOOR_GB", 0)
    walked = []
    for f in ("tidy_disk", "tidy_worktrees", "tidy_bucket", "idle_hours", "unlanded_commit"):
        monkeypatch.setattr(tidy, f, lambda *a, f=f, **k: walked.append(f))
    t = time.monotonic()
    assert tidy.tidy(False, True, True, False, bare) == 0
    assert time.monotonic() - t < 1 and walked == []
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1 and "above the floor" in out[0]


def test_a_second_tidy_says_already_running_and_returns(bare, capsys):
    import fcntl
    (bare / "state").mkdir()
    held = open(bare / "state/tidy.lock", "a+")
    fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
    held.write("pid 1 since 00:00:00")
    held.flush()
    t = time.monotonic()
    assert tidy.tidy(True, True, True, False, bare) == 0
    assert time.monotonic() - t < 1
    assert "already running (pid 1" in capsys.readouterr().out


def test_the_budget_stops_a_pass_that_never_ends(bare, monkeypatch, capsys):
    monkeypatch.setattr(tidy, "FLOOR_GB", 1e9)   # under the floor: the whole pass runs

    def endless(*a, **k):
        while True:
            tidy.tick()

    monkeypatch.setattr(tidy, "git", lambda *a, **k: subprocess.CompletedProcess(a, 0, "", ""))
    monkeypatch.setattr(tidy, "tidy_disk", endless)
    t = time.monotonic()
    assert tidy.tidy(False, True, True, False, bare, budget=0.5) == 0
    assert time.monotonic() - t < 2
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1 and "budget" in out[0]
    assert tidy._deadline == float("inf")


def test_a_git_call_past_the_budget_is_cut(monkeypatch, tmp_path):
    monkeypatch.setattr(tidy, "_deadline", time.monotonic() + 0.5)
    t = time.monotonic()
    with pytest.raises(tidy.OverBudget):
        tidy.git(tmp_path, "-c", "alias.wait=!sleep 5", "wait")
    assert time.monotonic() - t < 2


def test_a_killed_merges_files_go_after_an_hour(tmp_path):
    for n, age in ((".merge_file_old", 7200), (".merge_file_now", 60), ("kept", 7200)):
        (tmp_path / n).write_text("x")
        os.utime(tmp_path / n, (time.time() - age,) * 2)
    assert [f.name for f, _ in tidy.merge_leftovers([tmp_path], time.time())] == [".merge_file_old"]


def test_temp_leftovers_spare_young_and_held(tmp_path):
    """Our tools' temp folders go once untouched and held by no process; a young one and one a process stands in stay."""
    now = time.time()
    for n in ("argonia-strings1", "argonia-nostrings1", "bare.x1", "tmp.f1", "argonia-young", "bare.held", "other-tool"):
        write(tmp_path / n / "f", "x")
    write(tmp_path / "tmp.file", "x")
    (tmp_path / "Ab1Cd2").mkdir()
    (tmp_path / "Ab1Cd3").mkdir()
    write(tmp_path / "Ab1Cd3" / "f", "x")
    for n in ("argonia-strings1", "argonia-nostrings1", "bare.x1", "tmp.f1", "bare.held", "other-tool", "Ab1Cd2", "Ab1Cd3"):
        _age(tmp_path / n, 0.1)
    for f in ("tmp.file",):
        os.utime(tmp_path / f, (now - 7200, now - 7200))
    p = subprocess.Popen(["sleep", "30"], cwd=tmp_path / "bare.held")
    try:
        got = {q.name for q, _ in tidy.temp_leftovers(now, tmp_path, 90)}
    finally:
        p.kill()
        p.wait()
    assert got == {"argonia-strings1", "argonia-nostrings1", "bare.x1", "tmp.f1", "tmp.file", "Ab1Cd2"}


def test_temp_counts_flag_a_growing_prefix(tmp_path):
    for i in range(tidy.TEMP_LIMIT + 1):
        write(tmp_path / f"argonia-strings{i}" / "f", "x")
    write(tmp_path / "bare.1" / "f", "x")
    assert tidy.temp_counts(tmp_path) == {"argonia-strings*": tidy.TEMP_LIMIT + 1}



def test_a_live_agents_worktree_is_never_removed_at_its_landing(tmp_path, monkeypatch):
    """2026-12-18: the tidy at a landing removed two live agents' worktrees (no process stood in them between tool
    calls); an agent's worktree is kept while its transcript is warm and freed once it expires."""
    wt = tmp_path / "agent-a1234"
    wt.mkdir()
    t = tmp_path / "proj" / "repo" / "sess" / "subagents" / "agent-a1234.jsonl"
    t.parent.mkdir(parents=True)
    t.write_text("{}")
    now = t.stat().st_mtime
    assert "warm" in tidy.agent_warm(wt, tmp_path / "proj", now + 10 * 60)
    assert tidy.agent_warm(wt, tmp_path / "proj", now + 61 * 60) is None
    assert tidy.agent_warm(tmp_path / "lane-x", tmp_path / "proj", now) is None
    monkeypatch.setattr(tidy, "AGENTS", tmp_path / "proj")
    monkeypatch.setattr(tidy, "job_cwds", lambda *a, **k: [])
    os.utime(t, (time.time(), time.time()))
    assert "warm" in tidy.busy(wt)


def test_a_kit_pieces_older_builds_leave_the_decoded_cache(tmp_path):
    import os
    c, now = tmp_path / "kit-block", time.time()
    for name, h in (("A_lod_0-111", 9), ("A_lod_0-222", 5), ("A_lod_0-333", 1), ("A-444", 9), ("B-555", 1), ("B-666", 0)):
        write(c / f"{name}.npz", "x")
        os.utime(c / f"{name}.npz", (now - h * 3600,) * 2)
    assert sorted(p.stem for p, _ in tidy.superseded(c, now, 2, "w")) == ["A_lod_0-111", "A_lod_0-222"]


def test_sets_no_mark_names_and_earlier_packs_go(tmp_path):
    import os
    st, now = tmp_path / "state", time.time()
    for k in ("held", "old", "making"):
        write(st / "seals" / k / "manifest.json", "{}")
        if k != "making":
            os.utime(st / "seals" / k, (now - 3 * 86400,) * 2)
    assert tidy.unnamed_sets(st, now) == []                        # no mark's set on the disk: nothing goes
    write(st / "play-machine.json", '{"build": "held"}')
    assert [d.name for d, _ in tidy.unnamed_sets(st, now)] == ["old"]
    # a set just made from an older one keeps that one's folder date (fps5's was deleted while its update waited to copy it)
    write(st / "seals/old/manifest.json", json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))}))
    os.utime(st / "seals/old", (now - 2 * 86400,) * 2)
    assert tidy.unnamed_sets(st, now) == []
    write(st / "seals/old/manifest.json", json.dumps({"at": "2026-01-01T00:00:00Z"}))
    os.utime(st / "seals/old", (now - 2 * 86400,) * 2)
    write(st / "play-machine-updating", "")
    os.utime(st / "play-machine-updating", (now, now))
    assert tidy.unnamed_sets(st, now) == []                        # an update runs: its set and that set's base stand
    (st / "play-machine-updating").unlink()
    assert [d.name for d, _ in tidy.unnamed_sets(st, now)] == ["old"]
    mods = tmp_path / "mods"
    for n in ("built-a-111.tar", "built-a-222.tar", "built-b.tar", "x.7z.part", "x.7z"):
        write(mods / n, "x")
        os.utime(mods / n, (now - 3 * 86400,) * 2)
    got = [p.name for p, _ in tidy.old_archives(mods, {"built-a-222.tar"}, now, held=lambda p: p.name != "built-b.tar")]
    assert got == ["built-a-111.tar", "x.7z.part"]


def _slow():
    while True:
        tidy.tick()


def test_a_step_past_its_share_never_keeps_the_budget_from_the_rest(tmp_path, monkeypatch):
    """2026-12-24: every scan of a pass ran before its first deletion, so 7.5 GB of rasters stood at 8 GB free while each
    pass spent its 90 s on finding transcripts and stills."""
    kept, ran = tmp_path / "steps.json", []
    steps = [("big slow", True, _slow), ("big", True, lambda: ran.append("big")), ("small slow", False, _slow),
             ("small", False, lambda: ran.append("small")), ("broken", False, lambda: 1 / 0), ("last", False, lambda: ran.append("last"))]
    monkeypatch.setattr(tidy, "_deadline", time.monotonic() + 3)
    left = tidy.run_steps(steps, lambda s: None, kept)
    assert ran == ["big", "small", "last"] and left == ["big slow cut", "small slow cut", "broken failed"]


def test_the_next_pass_takes_up_what_the_last_left(tmp_path):
    steps = [(n, n == "big", lambda: None) for n in ("big", "a", "b", "c")]
    order = [s[0] for s in tidy.step_order(steps, {"big": "done", "a": "done", "b": "cut", "c": "unreached"})]
    assert order == ["big", "c", "b", "a"]


def test_a_cut_step_leaves_done_what_it_had_found(tmp_path):
    for n in ("a", "b"):
        write(tmp_path / n, "x")

    def find():
        yield tmp_path / "a", "why"
        raise tidy.OverBudget

    said = []
    with pytest.raises(tidy.OverBudget):
        tidy.delete_items(find(), False, said.append)
    assert not (tmp_path / "a").exists() and (tmp_path / "b").exists() and "deleted 1 (why" in said[0]


def test_the_steps_that_free_the_most_come_first(tmp_path):
    names = [(s[0], s[1]) for s in tidy.tidy_steps(tmp_path, True, print)]
    assert [n for n, _ in names[:4]] == ["worktrees", "cached mod archives", "kit checkouts", "navmesh input rasters"]
    first = [f for _, f in names]
    assert first == sorted(first, reverse=True) and ("worktrees", True) in names and ("transcripts", False) in names
    with pytest.raises(SystemExit, match="no step wrong"):
        tidy.tidy_disk(tmp_path, True, print, only={"wrong"})


def test_an_abandoned_worktrees_verdicts_are_met_again_by_the_next_pass(repo, monkeypatch):
    wt = lane(repo, "a")
    write(wt / "new.py", "a line of work main never held at all\n")
    first = tidy.unlanded(repo, wt)
    time.sleep(1.1)   # the next snapshot is another commit
    monkeypatch.setattr(tidy, "_file_unlanded", lambda *a: pytest.fail("worked out again"))
    assert tidy.unlanded(repo, wt) == first and first


def test_the_worktree_step_goes_on_after_the_last_one_judged(repo, monkeypatch):
    for n in ("a", "b", "c"):
        lane(repo, n)
    seen = []

    def busy(wt, lock=None):
        seen.append(wt.name)
        if len(seen) == 2:
            raise tidy.OverBudget
        return "x"
    monkeypatch.setattr(tidy, "busy", busy)
    with pytest.raises(tidy.OverBudget):
        tidy.tidy_worktrees(repo, False, True, lambda s: None)
    tidy.tidy_worktrees(repo, False, True, lambda s: None)
    assert seen[:2] == ["a", "b"] and seen[2:] == ["c", "a", "b"]


def test_a_kit_checkout_goes_only_idle_on_origin_and_holding_nothing_else(repo, monkeypatch):
    write(repo / ".git/info/exclude", "work/\n__pycache__/\n")
    for n in ("done", "built", "edited", "ahead", "used"):
        lane(repo, n)
    at = repo / ".claude/worktrees"
    write(at / "done/__pycache__/x.pyc", "x")
    write(at / "built/work/out.nif", "a build's output, ignored")
    write(at / "edited/code.py", "changed\n")
    write(at / "ahead/new.py", "x\n")
    g(at / "ahead", "add", "-A")
    g(at / "ahead", "commit", "-qm", "not pushed")
    monkeypatch.setattr(tidy, "busy", lambda wt, lock=None: "in use" if wt.name == "used" else None)
    monkeypatch.setattr(tidy, "idle_hours", lambda wt, enough=0: 1)
    tidy.kit_checkouts(repo, False, print)
    assert (at / "done").exists()          # not idle long enough
    monkeypatch.setattr(tidy, "idle_hours", lambda wt, enough=0: 5)
    tidy.kit_checkouts(repo, True, print)
    assert (at / "done").exists()          # a dry run
    tidy.kit_checkouts(repo, False, print)
    assert sorted(p.name for p in at.iterdir()) == ["ahead", "built", "edited", "used"]
    monkeypatch.setattr(tidy, "idle_hours", lambda wt, enough=0: 25)      # its export, idle a day, is made again on need
    tidy.kit_checkouts(repo, False, print)
    assert sorted(p.name for p in at.iterdir()) == ["ahead", "edited", "used"]


def test_converted_models_go_longest_unused_first_and_only_as_many_as_needed(tmp_path):
    now, d = time.time(), tmp_path / "out/places/assets/mesh/00"
    for n, h in (("old", 9), ("older", 12), ("new", 1)):
        write(d / n, "x" * 100)
        os.utime(d / n, (now, now - h * 3600))
    assert [p.name for p, _ in tidy.converted_models(tmp_path, now, 50)] == ["older"]
    assert [p.name for p, _ in tidy.converted_models(tmp_path, now, 1e9)] == ["older", "old"]
    assert list(tidy.converted_models(tmp_path, now, -1)) == []


def test_a_place_tools_unread_pieces_go(tmp_path, monkeypatch):
    import os
    monkeypatch.setattr(tidy, "HOME", tmp_path / "home")
    now, p = time.time(), tmp_path / "out/places"
    for rel, d in (("shapes/v5/a.npz", 5), ("shapes/v6/b.npz", 0), ("assets/mesh/00/c.glb", 5), ("assets/reports/r.json", 5),
                   ("cache/hulls/k/d.json", 5), ("cache/yaml/e.json", 5)):
        write(p / rel, "x")
        os.utime(p / rel, (now - d * 86400,) * 2)
    write(tmp_path / "home/.argonia/cache/placing/outdoors/p/survey-1.pickle.gz", "x")
    os.utime(tmp_path / "home/.argonia/cache/placing/outdoors/p/survey-1.pickle.gz", (now - 5 * 86400,) * 2)
    write(tmp_path / "home/.argonia/plugin-bin/src-old/x.dll", "x")
    os.utime(tmp_path / "home/.argonia/plugin-bin/src-old", (now - 5 * 86400,) * 2)
    assert sorted(f.name for f, _ in tidy.unread_place_caches(tmp_path, now, 2)) == ["a.npz", "c.glb", "d.json", "src-old", "survey-1.pickle.gz"]


# ------------------------------------------------------------------ the disk's own time (2026-12-25)

def test_a_jobs_start_runs_no_second_pass_soon_after_one(bare, monkeypatch, capsys):
    """25 Dec: under the floor every job's start walked every worktree again, up to 90 s each, and 18 of 25 freed nothing."""
    monkeypatch.setattr(tidy, "FLOOR_GB", 1e9)
    monkeypatch.setattr(tidy, "git", lambda *a, **k: subprocess.CompletedProcess(a, 0, "", ""))
    ran, free = [], [13.0]
    monkeypatch.setattr(tidy, "free_gb", lambda: free[0])
    monkeypatch.setattr(tidy, "tidy_disk", lambda *a, **k: ran.append(1) or [])
    go = lambda **k: tidy.tidy(False, True, True, False, bare, **k)  # noqa: E731
    go()
    go()
    assert len(ran) == 1 and "a pass ended 0 min ago" in capsys.readouterr().out
    free[0] = 11.4          # the disk lost more than AGAIN_GB
    go()
    assert len(ran) == 2
    free[0] = 4.9           # nearly full: always
    go()
    go()
    assert len(ran) == 4
    go(only={"worktrees"})  # asked for by name: always
    assert len(ran) == 5
    free[0] = 13.0
    (bare / "state/tidy-last.json").write_text('{"at": %f, "free": 13.0}' % (time.time() - 21 * 60))
    go()
    assert len(ran) == 6


def test_an_ended_lanes_landed_worktree_goes_after_half_an_hour(repo, tmp_path, monkeypatch):
    (tmp_path / "state").mkdir(exist_ok=True)
    agents = tmp_path / "claude"
    t = agents / "repo" / "sess" / "subagents" / "agent-a1.jsonl"
    write(t, '{"type":"tool_use","input":{"command":"cd ~/argonia-wt/warm && ls"}}\n' * 10 +
             '{"type":"tool_use","input":{"command":"du ~/argonia-wt/ended"}}\n' * 9 +
             '{"type":"text","text":"~/argonia-wt/ended was landed"}\n')
    monkeypatch.setattr(tidy, "AGENTS", agents)
    monkeypatch.setattr(tidy, "idle_hours", lambda wt, enough=0: 0.6)
    monkeypatch.setattr(tidy, "MAIN", repo)
    lanes = {}
    for n in ("warm", "ended", "unlanded", "young"):
        lanes[n] = tmp_path / "argonia-wt" / n
        g(repo, "worktree", "add", "-q", "-b", n, str(lanes[n]), "origin/main")
        if n != "young":
            os.utime(repo / ".git/worktrees" / n / "gitdir", (time.time() - 4 * 3600,) * 2)
    write(tmp_path / "argonia-wt" / (tidy.TIDIED + "old") / "x.txt", "left by a cut pass")
    write(lanes["unlanded"] / "new.py", "x = 1\n")
    tidy.tidy_worktrees(repo, False, True, lambda s: None)
    assert {n for n, p in lanes.items() if p.is_dir()} == {"warm", "unlanded", "young"}
    assert not list((tmp_path / "argonia-wt").glob(tidy.TIDIED + "*"))
    with open(t, "a") as f:   # read on from where the last pass ended
        f.write('{"type":"tool_use","input":{"file_path":"/home/u/argonia-wt/later/x.py"}}\n' * 10 + '{"type":"tool_use" "/argonia-wt/half')
    assert tidy.lanes_worked() == {"warm", "later"}
    os.utime(t, (time.time() - 61 * 60,) * 2)
    assert tidy.lanes_worked() == set()


def test_a_worktree_a_running_command_names_is_in_use(tmp_path):
    wt = tmp_path / "argonia-wt" / "x"
    wt.mkdir(parents=True)
    assert tidy.busy(wt) is None
    p = subprocess.Popen([sys.executable, "-c", "input()", f"--places-dir={wt}/newworld/places"], stdin=subprocess.PIPE, cwd="/")
    try:
        assert "was given it" in tidy.busy(wt)
        assert tidy.busy(wt.parent / "x2") is None
    finally:
        p.communicate(b"\n")


def test_every_deletion_leaves_its_line_however_quiet(bare, monkeypatch, capsys):
    monkeypatch.setattr(tidy, "FLOOR_GB", 1e9)
    monkeypatch.setattr(tidy, "git", lambda *a, **k: subprocess.CompletedProcess(a, 0, "", ""))
    monkeypatch.setattr(tidy, "tidy_disk", lambda main, dry, log, *a: [log("deleted 3 (x)"), log("keep y: in use")] and [])
    tidy.tidy(False, True, True, False, bare)
    assert "deleted 3" not in capsys.readouterr().out
    lines = (bare / "state/tidy.log").read_text().splitlines()
    assert len(lines) == 1 and lines[0].endswith("Z deleted 3 (x)")


def test_a_clean_worktree_on_mains_own_commit_is_judged_without_a_merge(repo, monkeypatch):
    wt = lane(repo, "level")
    monkeypatch.setattr(tidy, "snapshot", lambda wt: (_ for _ in ()).throw(AssertionError("merged")))
    assert tidy.unlanded(repo, wt) == []
    write(wt / "new.py", "x = 1\n")
    with pytest.raises(AssertionError, match="merged"):
        tidy.unlanded(repo, wt)


def _at(f, hours, size=10):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(b"x" * size)
    os.utime(f, (time.time() - hours * 3600,) * 2)
    return f


def test_an_earlier_table_goes_two_hours_after_its_last_use_and_the_newest_never(tmp_path):
    for n, h in (("catalogue.a.table", 9), ("catalogue.b.table", 5), ("catalogue.c.table", 1), ("Skyrim - Misc.d.table", 90)):
        _at(tmp_path / n, h)
    assert sorted(f.name for f, _ in tidy.old_tables(tmp_path, time.time())) == ["catalogue.a.table", "catalogue.b.table"]


def test_a_row_of_the_draft_check_keeps_its_newest_two_results_and_as_many_as_fit(tmp_path):
    for k in range(5):
        _at(tmp_path / f"build-navmesh/city/{k}.json", k, 2**20)
        _at(tmp_path / f"lane-ways/camp/{k}.json", k)
    assert sorted(f.name for f, _ in tidy.kept_results(tmp_path, mb=3)) == ["3.json", "4.json"]
    assert sorted(f.name for f, _ in tidy.kept_results(tmp_path, mb=1)) == ["2.json", "3.json", "4.json"]


def test_a_page_built_to_be_sent_goes_two_hours_later(tmp_path):
    pad = tmp_path / f"claude-{os.getuid()}/s/1/scratchpad"
    for n, h in (("old", 3), ("new", 1)):
        _at(pad / n / tidy.PAGE_BUILD, h)
        os.utime(pad / n, (time.time() - h * 3600,) * 2)
    _at(pad / "work/file", 30)
    assert [p.name for p, _ in tidy.page_builds(time.time(), tmp=tmp_path)] == ["old"]


def test_a_built_roads_working_models_and_a_taken_kit_export_go_after_a_day(tmp_path):
    for r, h in (("108", 30), ("27", 2)):
        for n in ("done.json", "site.ok", "export.ok", "site/atlas/a.bin", "ProjectDraft/refs/c.jsonl"):
            _at(tmp_path / r / n, h)
        for d in ("site/atlas", "site"):
            os.utime(tmp_path / r / d, (time.time() - h * 3600,) * 2)
    _at(tmp_path / "9/site/a", 30)                   # never built through
    assert [p.relative_to(tmp_path).as_posix() for p, _ in tidy.road_sites(tmp_path, time.time())] == ["108/site.ok", "108/export.ok", "108/site"]
    for n, h in (("a/work/a", 40), ("b/work/b", 3)):
        _at(tmp_path / "lanes" / n / "export.done", 40)
        _at(tmp_path / "lanes" / n / "draft/m.nif", h)
    assert [p.name for p, _ in tidy.kit_exports(tmp_path / "lanes", time.time())] == ["a"]
