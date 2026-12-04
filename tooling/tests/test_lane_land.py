"""tooling/lane_land.sh: a lane lands by rebase, the main tree follows, the worktree and branch go; a dirty lane, a
red gate and a conflict are refused with nothing pushed."""
import os
import shutil
import subprocess
from pathlib import Path

import pytest

TOOLING = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
       "JOBS_DIR": "/nonexistent", "LAND_READY_SKIP_BUILD": "1"}


def g(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True, env=ENV).stdout.strip()


def land(main, wt, gate="true"):
    return subprocess.run([str(main / "tooling/lane_land.sh"), str(wt)], capture_output=True, text=True,
                          env={**ENV, "LANE_GATE": gate, "HOME": str(main.parent)})


@pytest.fixture
def repo(tmp_path):
    origin, main = tmp_path / "o.git", tmp_path / "main"
    g(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    g(tmp_path, "clone", "-q", str(origin), str(main))
    g(main, "checkout", "-q", "-B", "main")
    (main / "tooling").mkdir()
    for f in ("lane_land.sh", "land_ready.sh", "tidy.py", "level_main.sh", "level_main.py"):
        shutil.copy(TOOLING / f, main / "tooling" / f)
    (main / "a.txt").write_text("a\n")
    (main / "b.txt").write_text("b\n")
    g(main, "add", "-A")
    g(main, "commit", "-qm", "base")
    g(main, "push", "-q", "-u", "origin", "main")
    return main


def lane(main, name):
    wt = main / ".claude/worktrees" / name
    g(main, "worktree", "add", "-q", "-b", f"worktree-{name}", str(wt), "origin/main")
    return wt


def other_lane_lands(main, tmp_path, f="b.txt", text="b from another lane\n"):
    c = tmp_path / "c"
    if not c.exists():
        g(tmp_path, "clone", "-q", str(tmp_path / "o.git"), str(c))
    g(c, "pull", "-q")
    (c / f).write_text(text)
    g(c, "commit", "-qam", "another lane")
    g(c, "push", "-q", "origin", "HEAD:main")


def test_lands_by_rebase_and_removes_the_worktree(repo, tmp_path):
    wt = lane(repo, "x")
    (wt / "a.txt").write_text("a from lane x\n")
    g(wt, "commit", "-qam", "lane x")
    other_lane_lands(repo, tmp_path)
    (repo / "notes.txt").write_text("the lead's uncommitted edit\n")
    r = land(repo, wt)
    assert r.returncode == 0, r.stdout + r.stderr
    assert not wt.exists() and "worktree-x" not in g(repo, "branch", "--list")
    assert g(repo, "rev-parse", "HEAD") == g(tmp_path / "o.git", "rev-parse", "main")
    assert (repo / "a.txt").read_text() == "a from lane x\n" and (repo / "b.txt").read_text() == "b from another lane\n"
    assert (repo / "notes.txt").exists()
    assert g(repo, "log", "--format=%s", "-2") == "lane x\nanother lane"


def test_rerun_after_the_push_finishes_the_job(repo, tmp_path):
    """Interrupted between the push and the removal: the second run finds nothing to land and tidies up."""
    wt = lane(repo, "x")
    (wt / "a.txt").write_text("a from lane x\n")
    g(wt, "commit", "-qam", "lane x")
    g(wt, "push", "-q", "origin", "HEAD:main")
    r = land(repo, wt, gate="false")  # the gate is not run again: nothing is left to land
    assert r.returncode == 0, r.stdout + r.stderr
    assert not wt.exists() and (repo / "a.txt").read_text() == "a from lane x\n"


def test_refuses_dirty_red_and_conflicting(repo, tmp_path):
    wt = lane(repo, "x")
    (wt / "a.txt").write_text("a from lane x\n")
    g(wt, "commit", "-qam", "lane x")
    before = g(tmp_path / "o.git", "rev-parse", "main")
    (wt / "scratch.log").write_text("left behind\n")
    r = land(repo, wt)
    assert r.returncode != 0 and "uncommitted or untracked" in r.stderr
    (wt / "scratch.log").unlink()
    r = land(repo, wt, gate="false")
    assert r.returncode != 0 and "gate is red" in r.stderr
    assert g(tmp_path / "o.git", "rev-parse", "main") == before and wt.is_dir()
    other_lane_lands(repo, tmp_path, "a.txt", "a from another lane\n")
    r = land(repo, wt)
    assert r.returncode != 0 and "conflicts" in r.stderr
    assert wt.is_dir() and g(wt, "status", "--porcelain") == "" and (wt / "a.txt").read_text() == "a from lane x\n"
    r = land(repo, repo)
    assert r.returncode != 0 and "main tree" in r.stderr


def test_a_hold_job_does_not_block_the_fast_forward_and_a_working_job_does(repo, tmp_path):
    jobs = tmp_path / "jobs"
    jobs.mkdir()

    def job(name, argv):
        (jobs / f"{name}.state").write_text("running\n")
        (jobs / f"{name}.pid").write_text(f"{os.getpid()}\n")
        (jobs / f"{name}.cmd").write_bytes(b"".join(a.encode() + b"\0" for a in argv))
        (jobs / f"{name}.cwd").write_text(f"{repo}\n")

    def run(wt):
        return subprocess.run([str(repo / "tooling/lane_land.sh"), str(wt)], capture_output=True, text=True,
                              env={**ENV, "LANE_GATE": "true", "HOME": str(repo.parent), "JOBS_DIR": str(jobs)})

    job("hold", ["sleep", "14400"])
    wt = lane(repo, "k1")
    (wt / "a.txt").write_text("a1\n")
    g(wt, "commit", "-qam", "k1")
    r = run(wt)
    assert r.returncode == 0 and "main tree is level with origin/main at" in r.stdout, r.stdout + r.stderr
    assert (repo / "a.txt").read_text() == "a1\n"

    job("nw-rebuild", ["tools/newworld/rebuild.sh", "run"])
    wt = lane(repo, "k2")
    (wt / "a.txt").write_text("a2\n")
    g(wt, "commit", "-qam", "k2")
    r = run(wt)
    assert r.returncode == 0 and "job nw-rebuild runs from it" in r.stdout, r.stdout + r.stderr
    assert (repo / "a.txt").read_text() == "a1\n"
    assert (jobs / "level-pending").read_text().strip() == str(repo)   # job_guard levels it when the job ends


def _home_with_venv(main):
    """The lane_land's $HOME: a venv whose python and ruff are this run's."""
    import sys
    b = main.parent / ".argonia/venv/bin"
    b.mkdir(parents=True, exist_ok=True)
    for name, real in (("python", sys.executable), ("ruff", shutil.which("ruff") or str(Path(sys.executable).with_name("ruff")))):
        if not (b / name).exists():
            (b / name).symlink_to(real)


def test_ruff_refuses_a_changed_python_file_before_the_gate(repo):
    _home_with_venv(repo)
    wt = lane(repo, "x")
    (wt / "m.py").write_text("print(undefined_name)\n")
    g(wt, "add", "m.py")
    g(wt, "commit", "-qm", "lane x")
    r = land(repo, wt, gate="echo GATE-RAN")
    assert r.returncode != 0 and "ruff faults" in r.stderr and "GATE-RAN" not in r.stdout


def test_a_green_stamp_of_the_rebased_tree_skips_the_gate_and_nothing_else_does(repo, tmp_path):
    import sys
    _home_with_venv(repo)
    shutil.copy(TOOLING / "gate.py", repo / "tooling/gate.py")
    g(repo, "add", "tooling/gate.py")
    g(repo, "commit", "-qm", "gate")
    g(repo, "push", "-q", "origin", "main")
    wt = lane(repo, "x")
    (wt / "a.txt").write_text("a from lane x\n")
    g(wt, "commit", "-qam", "lane x")
    stamps = tmp_path / "stamps"
    env = {**ENV, "LANE_GATE": "", "HOME": str(repo.parent), "GATE_GREEN_DIR": str(stamps)}
    run = lambda: subprocess.run([str(repo / "tooling/lane_land.sh"), str(wt)], capture_output=True, text=True, env=env)
    r = run()          # no stamp: the gate runs (`make check` with no Makefile: red, refused)
    assert r.returncode != 0 and "gate is red" in r.stderr, r.stdout + r.stderr
    key = subprocess.run([sys.executable, "-B", "-c", "import sys; sys.path.insert(0, 'tooling'); import gate; "
                          "print(gate.green_key('origin/main', [], None))"], cwd=wt, capture_output=True, text=True,
                         env={**env, "GATE_PY": str(repo.parent / ".argonia/venv/bin/python")}).stdout.strip()
    assert key and key != "None", g(wt, 'status', '--porcelain')
    stamps.mkdir()
    (stamps / key).write_text('{"key": "%s", "scope": "gate: scoped", "at": "now"}' % key)
    r = run()          # the same tree and scope ran green: landed without rerunning
    assert r.returncode == 0 and "green stamp found" in r.stdout, r.stdout + r.stderr


def ready(main, wt):
    return subprocess.run([str(main / "tooling/land_ready.sh"), str(wt)], capture_output=True, text=True,
                          env={**ENV, "HOME": str(main.parent)})


def test_ready_names_the_conflicting_files_and_moves_nothing(repo, tmp_path):
    wt = lane(repo, "r")
    (wt / "a.txt").write_text("a from lane r\n")
    g(wt, "commit", "-qam", "lane r")
    head = g(wt, "rev-parse", "HEAD")
    assert ready(repo, wt).returncode == 0
    other_lane_lands(repo, tmp_path, "a.txt", "a from another lane\n")
    r = ready(repo, wt)
    assert r.returncode != 0 and "conflicts with origin/main in: a.txt" in r.stderr and "git rebase origin/main" in r.stderr
    assert g(wt, "rev-parse", "HEAD") == head and g(wt, "status", "--porcelain") == ""


def test_merge_commits_are_squashed_and_the_lane_then_lands(repo, tmp_path):
    wt = lane(repo, "m")
    (wt / "a.txt").write_text("a from lane m\n")
    g(wt, "commit", "-qam", "lane m")
    other_lane_lands(repo, tmp_path)
    g(wt, "fetch", "-q", "origin")
    g(wt, "merge", "-q", "--no-edit", "origin/main")
    tree = g(wt, "rev-parse", "HEAD^{tree}")
    r = ready(repo, wt)
    assert r.returncode == 0, r.stderr
    assert "squashed" in r.stdout and g(wt, "rev-parse", "HEAD^{tree}") == tree
    assert g(wt, "rev-list", "--merges", "origin/main..HEAD") == ""
    assert land(repo, wt).returncode == 0
    assert g(tmp_path / "o.git", "show", "main:a.txt") == "a from lane m"
