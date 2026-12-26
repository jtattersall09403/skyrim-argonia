"""tooling/land.sh: a lane with a green lane check for its exact tree lands in seconds by rebase and push; no stamp or
a moved tree is refused; a true conflict names its files; ledgers merge by union and by id; a push race retries."""
import json
import os
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@t", "LANE_KEEP": "1", "LAND_NO_MAIN_CHECK": "1", "PY": str(Path.home() / ".argonia/venv/bin/python")}


def git(cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True, text=True, env=ENV).stdout.strip()


def setup(tmp):
    origin, main = tmp / "origin.git", tmp / "main"
    git(tmp, "init", "-q", "--bare", "-b", "main", str(origin))
    git(tmp, "clone", "-q", str(origin), str(main))
    for f in ("land.sh", "land_gate.py", "jsonl_id_merge.py", "ledgers.py", "git_merge_setup.sh", "atlas_merge.py", "cpu_turn.py"):
        (main / "tooling").mkdir(exist_ok=True)
        shutil.copy(REPO / "tooling" / f, main / "tooling" / f)
    shutil.copytree(REPO / "tooling/guards", main / "tooling/guards")
    shutil.copy(REPO / ".gitattributes", main / ".gitattributes")
    (main / "newworld/places/fen").mkdir(parents=True)
    (main / "newworld/places/fen/walk-faults.jsonl").write_text('{"id": "F001", "state": "open"}\n')
    (main / "docs").mkdir()
    (main / "docs/owner-items.jsonl").write_text('{"n": 1}\n')
    (main / "a.txt").write_text("a\n\n\n\nz\n")
    git(main, "add", "-A"); git(main, "commit", "-qm", "base"); git(main, "push", "-q", "origin", "main")
    lane = tmp / "lane"
    git(main, "worktree", "add", "-q", "-b", "lane", str(lane))
    return main, lane


def stamp(lane):
    gd = Path(git(lane, "rev-parse", "--absolute-git-dir"))
    # the lane's own change exactly as the gate computes it (its ledgers left out)
    patch = subprocess.run(["python3", "-c", "import sys; sys.path.insert(0, 'tooling'); import land_gate as G; "
                            "print(G.patch_id('origin/main'))"], cwd=lane, capture_output=True, text=True, env=ENV).stdout.strip()
    (gd / "land-gate.json").write_text(json.dumps({"tree": git(lane, "rev-parse", "HEAD^{tree}"), "patch": patch,
                                                   "main": git(lane, "rev-parse", "origin/main"),
                                                   "inputs": git(lane, "diff", "--name-only", "origin/main...HEAD").split(), "at": "t"}))


def land(main, lane):
    return subprocess.run(["bash", str(main / "tooling/land.sh"), str(lane)], capture_output=True, text=True,
                          env={**ENV, "ARGONIA_STATE": str(main.parent / "state")})   # the landings log stays the test's


def main_moves(main, path, text):
    git(main, "pull", "-q", "origin", "main")
    (main / path).write_text(text)
    git(main, "commit", "-qam", f"main {path}"); git(main, "push", "-q", "origin", "main")


def test_no_stamp_or_a_moved_tree_is_refused(tmp_path):
    main, lane = setup(tmp_path)
    (lane / "a.txt").write_text("b\n\n\n\nz\n"); git(lane, "commit", "-qam", "lane")
    r = land(main, lane)
    assert r.returncode == 1 and "no green lane check" in r.stderr
    stamp(lane)
    (lane / "a.txt").write_text("c\n\n\n\nz\n"); git(lane, "commit", "-qam", "after the check")
    assert "no green lane check" in land(main, lane).stderr


def test_ledgers_merge_and_a_conflict_names_its_files(tmp_path, monkeypatch):
    main, lane = setup(tmp_path)
    (lane / "newworld/places/fen/walk-faults.jsonl").write_text('{"id": "F001", "state": "cured"}\n')
    (lane / "docs/owner-items.jsonl").write_text('{"n": 1}\n{"n": 2}\n')
    git(lane, "commit", "-qam", "lane"); stamp(lane)
    main_moves(main, "newworld/places/fen/walk-faults.jsonl", '{"id": "F001", "state": "open"}\n{"id": "F002", "state": "open"}\n')
    main_moves(main, "docs/owner-items.jsonl", '{"n": 1}\n{"n": 3}\n')
    monkeypatch.setitem(ENV, "PY", "python3")
    # the lane's stamp is for its tree before the rebase; the gate's --holds sees its patch unchanged? the stamp's
    # patch is a stand-in here, so land.sh would rerun the lane check: give it a passing make
    (lane / "Makefile").write_text("land:\n\t@true\n")
    git(lane, "add", "Makefile"); git(lane, "commit", "-qm", "mk"); stamp(lane)
    r = land(main, lane)
    assert r.returncode == 0, r.stderr
    git(main, "pull", "-q", "origin", "main")
    wf = (main / "newworld/places/fen/walk-faults.jsonl").read_text()
    assert '"F001", "state": "cured"' in wf and "F002" in wf
    assert (main / "docs/owner-items.jsonl").read_text().count("\n") == 3
    lane2 = tmp_path / "lane2"
    git(main, "worktree", "add", "-q", "-b", "lane2", str(lane2))
    (lane2 / "a.txt").write_text("L\n\n\n\nz\n"); git(lane2, "commit", "-qam", "l2"); stamp(lane2)
    main_moves(main, "a.txt", "M\n\n\n\nz\n")
    r = land(main, lane2)
    assert r.returncode == 1 and "conflict with main in: a.txt" in r.stderr


def test_a_push_race_rebases_and_pushes_again(tmp_path):
    main, lane = setup(tmp_path)
    (lane / "b.txt").write_text("lane\n"); git(lane, "add", "b.txt"); git(lane, "commit", "-qm", "lane"); stamp(lane)
    (lane / "Makefile").write_text("land:\n\t@true\n")
    git(lane, "add", "Makefile"); git(lane, "commit", "-qm", "mk"); stamp(lane)
    hook = tmp_path / "origin.git/hooks/pre-receive"     # the first push loses a race: main moved meanwhile
    hook.write_text(f"#!/bin/sh\n[ -f {tmp_path}/raced ] && exit 0\ntouch {tmp_path}/raced\nexit 1\n")
    hook.chmod(0o755)
    r = land(main, lane)
    assert r.returncode == 0 and "pushed" in r.stdout, r.stderr


# a stand-in digest made from the tables, with the revision and counts lines the real one carries
STUB_DIGEST = '''import hashlib
from pathlib import Path


def refresh_digest(root, dry):
    rows = (root / "newworld/story/data/db/place.jsonl").read_text()
    out = root / "story/design/world/index.md"
    new = f"# digest\\n\\nrevision `{hashlib.sha256(rows.encode()).hexdigest()[:16]}`\\n\\nCounts: {rows.count('+')} hooks\\n"
    if out.exists() and out.read_text() == new:
        return []
    out.write_text(new)
    return ["story/design/world/index.md"]
'''


def test_two_lanes_that_remade_the_digest_both_land(tmp_path):
    """2026-12-24: the digest's revision line conflicted at each rebase of any lane that changed the tables."""
    main, lane = setup(tmp_path)

    def rows(a, b):   # two places' rows, apart: each lane changes its own
        return "".join(f'{{"id": "{i}", "hooks": "{"+" * n}"}}\n' for i, n in (("a", a), ("x", 0), ("y", 0), ("z", 0), ("b", b)))

    for f, text in (("tools/__init__.py", ""), ("tools/newworld/__init__.py", ""), ("tools/newworld/story_digest.py", ""),
                    ("tools/newworld/worldfile.py", "DB_SOURCES = []\n"), ("tools/newworld/refresh.py", STUB_DIGEST),
                    (".gitignore", "__pycache__/\n"), ("newworld/story/data/db/place.jsonl", rows(0, 0))):
        (main / f).parent.mkdir(parents=True, exist_ok=True)
        (main / f).write_text(text)
    (main / "story/design/world").mkdir(parents=True)

    def remake(repo):
        subprocess.run(["python3", "-c", "from pathlib import Path; from tools.newworld import refresh as R; "
                        "R.refresh_digest(Path('.').resolve(), False)"], cwd=repo, check=True,
                       env={**ENV, "PYTHONDONTWRITEBYTECODE": "1"})
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "tables")

    remake(main); git(main, "push", "-q", "origin", "main")
    git(lane, "reset", "-q", "--hard", "main")
    lane2 = tmp_path / "lane2"
    git(main, "worktree", "add", "-q", "-b", "lane2", str(lane2))
    for repo, text in ((lane, rows(1, 0)), (lane2, rows(0, 2))):
        (repo / "newworld/story/data/db/place.jsonl").write_text(text)
        remake(repo); stamp(repo)
    for repo in (lane, lane2):
        r = land(main, repo)
        assert r.returncode == 0, r.stdout + r.stderr
    git(main, "pull", "-q", "origin", "main")
    merged = (main / "story/design/world/index.md").read_text()
    assert "Counts: 3 hooks" in merged                       # made from both lanes' rows, neither lane's copy
    remake_nothing = subprocess.run(["python3", "-c", "from pathlib import Path; from tools.newworld import refresh as R; "
                                     "print(R.refresh_digest(Path('.').resolve(), False))"], cwd=main,
                                    capture_output=True, text=True, env={**ENV, "PYTHONDONTWRITEBYTECODE": "1"})
    assert remake_nothing.stdout.strip() == "[]"


def lane_check(lane):
    r = subprocess.run([str(Path.home() / ".argonia/venv/bin/python"), "tooling/land_gate.py", "--base", "origin/main"],
                       cwd=lane, capture_output=True, text=True, env={**ENV, "PAGES_DEFERRED": "1", "CPU_TURN_OFF": "1"})
    assert r.returncode == 0, r.stdout + r.stderr


def py_lane(tmp):
    main, lane = setup(tmp)
    git(main, "pull", "-q", "origin", "main")
    (main / "tools/tests").mkdir(parents=True)
    (main / "tools/x.py").write_text("A = 1\n\n\n\n\nB = 2\n")
    (main / "tools/tests/test_x.py").write_text("def test_x():\n    assert True\n")
    git(main, "add", "-A"); git(main, "commit", "-qm", "x"); git(main, "push", "-q", "origin", "main")
    git(lane, "pull", "-q", "--rebase", "origin", "main")
    (lane / "tools/x.py").write_text("A = 10\n\n\n\n\nB = 2\n"); git(lane, "commit", "-qam", "lane x")
    lane_check(lane)
    return main, lane


def test_main_moved_elsewhere_lands_with_nothing_rerun(tmp_path):
    main, lane = py_lane(tmp_path)
    main_moves(main, "b.txt", "main\n") if (main / "b.txt").exists() else None
    (main / "c.txt").write_text("c\n"); git(main, "add", "c.txt"); git(main, "commit", "-qm", "c"); git(main, "push", "-q", "origin", "main")
    r = land(main, lane)
    assert r.returncode == 0 and "re-ran nothing" in r.stdout, r.stdout + r.stderr


def test_main_moved_a_file_the_lane_check_read_reruns_only_its_checks(tmp_path):
    main, lane = py_lane(tmp_path)
    main_moves(main, "tools/x.py", "A = 1\n\n\n\n\nB = 3\n")
    r = land(main, lane)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "re-ran the checks of 1 file(s)" in r.stdout and "tools/x.py" in r.stdout


def test_two_lanes_appending_work_status_both_land(tmp_path, monkeypatch):
    """docs/work-status.jsonl and the other append-only logs merge by union: two lanes that each append a mark both
    land, with both marks kept (the reader orders them by time, never by line)."""
    main, lane = setup(tmp_path)
    monkeypatch.setitem(ENV, "PY", "python3")
    logs = ("docs/work-status.jsonl", "docs/projection-history.jsonl", "newworld/places/fen/timelog.jsonl")
    git(main, "pull", "-q", "origin", "main")
    for f in logs:
        (main / f).write_text('{"at": "2026-12-05T00:00:00Z"}\n')
    git(main, "add", "-A"); git(main, "commit", "-qm", "logs"); git(main, "push", "-q", "origin", "main")
    lanes = []
    for name in ("la", "lb"):
        wt = tmp_path / name
        git(main, "worktree", "add", "-q", "-b", name, str(wt), "origin/main")
        for f in logs:
            with (wt / f).open("a") as h:
                h.write(json.dumps({"at": "2026-12-05T01:00:00Z", "lane": name}) + "\n")
        (wt / "Makefile").write_text("land:\n\t@true\n")
        git(wt, "add", "-A"); git(wt, "commit", "-qm", name); stamp(wt)
        lanes.append(wt)
    for wt in lanes:
        r = land(main, wt)
        assert r.returncode == 0, r.stderr
    git(main, "pull", "-q", "origin", "main")
    for f in logs:
        t = (main / f).read_text()
        assert '"la"' in t and '"lb"' in t and t.count("\n") == 3, f


def test_what_the_checks_own_runs_wrote_is_committed_and_never_refuses_a_green_landing(tmp_path):
    """2026-12-08: a Helstrom landing's green gate was thrown away twice in an hour (668 s lost): the place's build
    for its check had written its form ids, and land.sh refused the "uncommitted changes"."""
    main, lane = setup(tmp_path)
    (main / "newworld/places/fen/formids.json").write_text("{}\n")
    git(main, "add", "-A"); git(main, "commit", "-qm", "ids"); git(main, "push", "-q", "origin", "main")
    git(lane, "pull", "-q", "origin", "main")
    (lane / "a.txt").write_text("b\n\n\n\nz\n"); git(lane, "commit", "-qam", "lane")
    stamp(lane)
    (lane / "newworld/places/fen/formids.json").write_text('{"fen.A": 1}\n')   # the check's build gave an id
    r = land(main, lane)
    assert r.returncode == 0 and "committed what the check's own runs wrote" in r.stdout, r.stdout + r.stderr
    (lane / "a.txt").write_text("c\n\n\n\nz\n")                                  # anything else still refuses
    r = land(main, lane)
    assert r.returncode == 1 and "uncommitted changes" in r.stderr


def test_card_marks_of_an_earlier_try_are_dropped_so_no_row_keeps_a_pre_rebase_sha(tmp_path):
    """2026-12-19: a push race left the first try's `Cards marked` commit in the lane; after the rebase it named shas that no
    longer existed (cure-ask:i131-9-25e93ee9b), and the ledger's check failed them."""
    main, lane = setup(tmp_path)
    (lane / "b.txt").write_text("b\n")
    git(lane, "add", "b.txt"); git(lane, "commit", "-qm", "the lane's work")
    (lane / "docs/owner-items.jsonl").write_text('{"n": 1}\n{"n": 2}\n')
    git(lane, "commit", "-qam", "Cards marked: ask:x")
    stamp(lane)
    main_moves(main, "a.txt", "a\n\n\n\nzz\n")
    r = land(main, lane)
    assert r.returncode == 0, r.stderr
    log = git(main, "log", "--format=%s", "origin/main")
    assert "the lane's work" in log and "Cards marked: ask:x" not in log


def test_one_landing_command_at_a_time_in_a_worktree(tmp_path):
    """2026-12-24: a lane's `make land` overlapped its own rebase and committed main's old place files (1a65937ae)."""
    import fcntl
    main, lane = setup(tmp_path)
    (lane / "a.txt").write_text("b\n\n\n\nz\n"); git(lane, "commit", "-qam", "lane"); stamp(lane)
    lock = Path(git(lane, "rev-parse", "--absolute-git-dir")) / "land.lock"
    with open(lock, "w") as fh:
        fh.write("make land (pid 1, since 20:00:00)"); fh.flush()
        fcntl.flock(fh, fcntl.LOCK_EX)
        r = land(main, lane)
        assert r.returncode == 1 and "make land (pid 1" in r.stderr and "pushed" not in r.stdout
        g = subprocess.run([ENV["PY"], "tooling/land_gate.py", "--base", "origin/main"], cwd=lane, capture_output=True, text=True, env=ENV)
        assert g.returncode == 1 and "REFUSED: make land (pid 1" in g.stderr
    r = land(main, lane)
    assert r.returncode == 0 and "pushed" in r.stdout, r.stderr


def test_the_check_commits_nothing_when_head_moved_since_it_read(tmp_path):
    main, lane = setup(tmp_path)
    code = ("import sys, subprocess, os; sys.path.insert(0, 'tooling'); import land_gate as G; from pathlib import Path\n"
            "G._HEAD = G._git('rev-parse', 'HEAD')\n"
            "Path('a.txt').write_text(sys.argv[1] + '\\n')\n"
            "assert G.commit_own(['a.txt'], 'the first')\n"      # its own commit moves the head it stands on
            "Path('a.txt').write_text('old\\n')\n"
            "if sys.argv[1] == 'moved': subprocess.run(['git', 'commit', '-q', '--allow-empty', '-m', 'another hand'])\n"
            "else: os.makedirs(G._git('rev-parse', '--absolute-git-dir') + '/rebase-merge')\n"
            "G.commit_own(['a.txt'], 'the second')\n")
    for how, said in (("moved", "HEAD moved from"), ("rebase", "a rebase is at work")):
        r = subprocess.run([ENV["PY"], "-c", code, how], cwd=lane, capture_output=True, text=True, env=ENV)
        assert r.returncode == 1 and said in r.stderr and "a.txt" in r.stderr, r.stderr
        assert "the second" not in git(lane, "log", "--format=%s")
        git(lane, "checkout", "-q", "HEAD", "--", "a.txt")


def test_a_lane_that_takes_main_back_is_refused_until_it_says_so(tmp_path):
    """a6ccda761, 2026-12-24: a tree saved from an older main, committed over a newer one, undid 27 files of two lanes."""
    main, lane = setup(tmp_path)
    old = (main / "a.txt").read_text()
    main_moves(main, "a.txt", "a\nanother lane's\n")
    (main / "docs/new").mkdir()
    (main / "docs/new/b.md").write_text("b\n")
    git(main, "add", "-A"); git(main, "commit", "-qm", "main adds"); git(main, "push", "-q", "origin", "main")
    git(lane, "fetch", "-q"); git(lane, "rebase", "-q", "origin/main")
    (lane / "a.txt").write_text(old)
    (lane / "own.txt").write_text("own\n")
    git(lane, "rm", "-q", "docs/new/b.md"); git(lane, "add", "-A"); git(lane, "commit", "-qm", "records")
    stamp(lane)
    r = land(main, lane)
    assert r.returncode == 1 and "a.txt: back to its version before" in r.stderr and "docs/new/b.md: deleted" in r.stderr and "own.txt" not in r.stderr
    git(lane, "commit", "-q", "--amend", "-m", "records\n\nUndoes: a.txt - it was wrong\nUndoes: docs/new/ - not used")
    r = land(main, lane)
    assert r.returncode == 0, r.stderr


def test_what_a_tool_writes_again_and_what_the_lane_changes_onward_are_let_through(tmp_path):
    main, lane = setup(tmp_path)
    f = "newworld/places/fen/formids.json"
    (main / f).write_text("1"); git(main, "add", "-A"); git(main, "commit", "-qm", "ids"); git(main, "push", "-q", "origin", "main")
    main_moves(main, f, "2"); main_moves(main, "a.txt", "b\n")
    git(lane, "fetch", "-q"); git(lane, "rebase", "-q", "origin/main")
    (lane / f).write_text("1"); (lane / "a.txt").write_text("c\n")
    git(lane, "commit", "-qam", "lane")
    r = subprocess.run(["python3", str(REPO / "tooling/guards/undoes.py")], cwd=lane, capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stdout
