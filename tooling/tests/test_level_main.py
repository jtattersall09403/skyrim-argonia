"""tooling/level_main.sh: the main tree (the studio serves it) brought level with origin/main. Stale leftovers (copies
of committed work) are cleared; real unlanded work, the owner's edits folders and his autosave (under out/) are never
touched; a level that real work blocks says which files and exits non-zero with nothing lost; a level put off while a
job runs from the main tree is done by job_guard when that job ends."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

TOOLING = Path(__file__).resolve().parents[1]


def env_for(tmp):
    return {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
            "HOME": str(tmp / "home"), "JOBS_DIR": str(tmp / "home/.argonia/jobs"), "JOB_GUARD_NO_SYSTEMD": "1",
            "DISK_FLOOR_GB": "0", "LEVEL_MAIN_GRACE_S": "0", "LEVEL_MAIN_INBOX": f"{sys.executable} {tmp / 'inbox.py'}"}


def g(env, cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True, env=env).stdout.strip()


def commit_in(env, clone, files, msg):
    g(env, clone, "pull", "-q", "origin", "main")
    for f, text in files.items():
        p = clone / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    g(env, clone, "add", "-A")
    g(env, clone, "commit", "-qm", msg)
    g(env, clone, "push", "-q", "origin", "HEAD:main")


@pytest.fixture
def scene(tmp_path):
    env = env_for(tmp_path)
    (tmp_path / "home/.argonia/jobs").mkdir(parents=True)
    # the owner inbox stand-in: records each call, answers a post with an issue url
    (tmp_path / "inbox.py").write_text(
        "import sys, json\nopen(sys.argv[0] + '.log', 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
        "print('https://github.com/x/y/issues/7')\n")
    origin, main, other = tmp_path / "o.git", tmp_path / "main", tmp_path / "other"
    g(env, tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    g(env, tmp_path, "clone", "-q", str(origin), str(main))
    g(env, main, "checkout", "-q", "-B", "main")
    (main / "tooling").mkdir()
    for f in ("level_main.py", "level_main.sh", "tidy.py", "lane_land.sh", "land_ready.sh", "job_guard.sh"):
        shutil.copy(TOOLING / f, main / "tooling" / f)
    files = {".gitignore": "out/\n", "a.txt": "a1\n", "b.txt": "b1\n", "c.txt": "c0\n", "d.txt": "d1\n",
             "newworld/places/p1/place.json": "{\"v\": 1}\n"}
    for f, t in files.items():
        (main / f).parent.mkdir(parents=True, exist_ok=True)
        (main / f).write_text(t)
    g(env, main, "add", "-A")
    g(env, main, "commit", "-qm", "base")
    (main / "c.txt").write_text("c1\n")
    g(env, main, "commit", "-qam", "c1")
    g(env, main, "push", "-q", "-u", "origin", "main")
    g(env, tmp_path, "clone", "-q", str(origin), str(other))
    # what other lanes land meanwhile
    commit_in(env, other, {"a.txt": "a2\n", "n.txt": "new\n", "newworld/places/p1/place.json": "{\"v\": 2}\n"}, "landed")
    return env, main, other, tmp_path


def level(env, main, *args, hook=None):
    e = {**env, **({"LEVEL_MAIN_TEST_HOOK": hook} if hook else {})}
    return subprocess.run([str(main / "tooling/level_main.sh"), "--tree", str(main), *args], capture_output=True,
                          text=True, env=e)


def leftovers(main):
    """(a) an identical copy of what landed, (b) an older committed copy, (c) an untracked identical file,
    (d) real unlanded edits, and the owner's own uncommitted save in a place's edits folder."""
    (main / "a.txt").write_text("a2\n")
    (main / "c.txt").write_text("c0\n")
    (main / "n.txt").write_text("new\n")
    (main / "d.txt").write_text("d1 with real unlanded edits\n")
    (main / "newworld/places/p1/edits").mkdir(parents=True)
    (main / "newworld/places/p1/edits/owner.json").write_text("{\"ops\": [1]}\n")


def test_level_clears_stale_copies_keeps_real_work_and_the_owners_files_and_fast_forwards(scene):
    env, main, other, tmp = scene
    leftovers(main)
    auto = main / "out/places/autosave/p1.json"
    r = level(env, main, hook=f"mkdir -p {auto.parent} && echo '{{\"rev\": 9}}' > {auto}")   # (e) written mid-level
    assert r.returncode == 3, r.stdout + r.stderr
    assert g(env, main, "rev-parse", "HEAD") == g(env, other, "rev-parse", "HEAD")
    assert (main / "a.txt").read_text() == "a2\n" and (main / "c.txt").read_text() == "c1\n"
    assert (main / "n.txt").read_text() == "new\n" and (main / "newworld/places/p1/place.json").read_text() == "{\"v\": 2}\n"
    assert (main / "d.txt").read_text() == "d1 with real unlanded edits\n"
    assert json.loads(auto.read_text()) == {"rev": 9}
    assert (main / "newworld/places/p1/edits/owner.json").read_text() == "{\"ops\": [1]}\n"
    assert "left (real unlanded work): d.txt" in r.stdout and "cleared 3 stale" in r.stdout
    assert g(env, main, "status", "--porcelain") == "M d.txt\n?? newworld/places/p1/edits/".strip()


def test_real_work_in_the_way_is_named_nothing_is_lost_and_an_agent_is_told_once(scene):
    env, main, other, tmp = scene
    commit_in(env, other, {"d.txt": "d2\n"}, "d landed")
    leftovers(main)
    head = g(env, main, "rev-parse", "HEAD")
    r = level(env, main, "--auto")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "in the way: d.txt" in r.stdout and "last written" in r.stdout
    assert g(env, main, "rev-parse", "HEAD") == head
    assert (main / "d.txt").read_text() == "d1 with real unlanded edits\n"
    assert (main / "newworld/places/p1/edits/owner.json").exists()
    pending = tmp / "home/.argonia/state/agent-wake-pending"
    assert "behind" in pending.read_text() and "p1" in pending.read_text()
    assert not (tmp / "inbox.py.log").exists()   # the owner is posted nothing: it is the agents' to clear
    level(env, main, "--auto")   # the same state again: the agent is not told twice
    assert len(pending.read_text().splitlines()) == 1
    (main / "d.txt").write_text("d2\n")   # the agent lands or clears it: the next level goes through
    r = level(env, main, "--auto")
    assert r.returncode == 0, r.stdout + r.stderr
    assert not (tmp / "inbox.py.log").exists()


def test_a_collision_a_commit_in_flight_owns_wakes_no_one(scene):
    """A lane_commit or a finalise commit in the main tree has written its files and not yet committed them: the
    level is refused as before, but no agent is woken and the state is not marked told; once the grace has passed
    with the files still there, the next level tells an agent."""
    env, main, other, tmp = scene
    commit_in(env, other, {"d.txt": "d2\n"}, "d landed")
    leftovers(main)
    jobs = tmp / "home/.argonia/jobs"
    (jobs / "finalise-p1.cmd").write_text("finalise p1\n")
    (jobs / "finalise-p1.cwd").write_text(str(main) + "\n")
    old = time.time() - 3600
    os.utime(main / "d.txt", (old, old))
    os.utime(jobs / "finalise-p1.cmd", (old - 10, old - 10))   # the job started before it wrote d.txt and still runs
    pending = tmp / "home/.argonia/state/agent-wake-pending"
    r = level({**env, "LEVEL_MAIN_GRACE_S": "300"}, main, "--auto")
    assert r.returncode == 1, r.stdout + r.stderr
    assert not pending.exists()
    (jobs / "finalise-p1.rc").write_text("0\n")
    os.utime(jobs / "finalise-p1.rc", (old + 5, old + 5))   # the job ended long ago: a real collision now
    r = level({**env, "LEVEL_MAIN_GRACE_S": "300"}, main, "--auto")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "behind" in pending.read_text()


def test_report_and_check_change_nothing(scene):
    env, main, other, tmp = scene
    leftovers(main)
    before = g(env, main, "status", "--porcelain")
    r = level(env, main, "--report")
    assert r.returncode == 1 and "would clear 3 stale" in r.stdout and "report only: nothing changed" in r.stdout
    c = level(env, main, "--check")
    assert c.returncode == 1 and "stale: c.txt" in c.stdout
    assert level({**env, "STUDIO_OWNER_SAVE": "1"}, main, "--check").returncode == 0
    assert g(env, main, "status", "--porcelain") == before
    level(env, main)
    (main / "d.txt").write_text("d1\n")
    r = level(env, main, "--report")
    assert r.returncode == 0 and "main tree is level with origin/main" in r.stdout


def test_a_landing_while_a_job_runs_from_the_main_tree_is_levelled_when_the_job_ends(scene):
    env, main, other, tmp = scene
    (main / "a.txt").write_text("a2\n")   # a stale leftover in the way of the fast-forward
    gate = tmp / "release"
    jg = str(main / "tooling/job_guard.sh")
    job = f"import os,time\nwhile not os.path.exists({str(gate)!r}): time.sleep(0.05)"
    subprocess.run([jg, "run", "build", "--", sys.executable, "-c", job], cwd=main, env=env, check=True,
                   capture_output=True)
    wt = main / ".claude/worktrees/x"
    g(env, main, "fetch", "-q")
    g(env, main, "worktree", "add", "-q", "-b", "worktree-x", str(wt), "origin/main")
    (wt / "b.txt").write_text("b from lane x\n")
    g(env, wt, "commit", "-qam", "lane x")
    r = subprocess.run([str(main / "tooling/lane_land.sh"), str(wt)], capture_output=True, text=True,
                       env={**env, "LANE_GATE": "true", "LAND_READY_SKIP_BUILD": "1"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "job build runs from it" in r.stdout
    assert g(env, main, "rev-parse", "HEAD") != g(env, main, "rev-parse", "origin/main")
    gate.write_text("")
    for _ in range(100):
        if subprocess.run([jg, "wait", "build"], env=env, capture_output=True).returncode != 3:
            break
    end = time.time() + 20
    while time.time() < end and g(env, main, "rev-parse", "HEAD") != g(env, main, "rev-parse", "origin/main"):
        time.sleep(0.1)
    assert g(env, main, "rev-parse", "HEAD") == g(env, main, "rev-parse", "origin/main")
    assert (main / "b.txt").read_text() == "b from lane x\n" and (main / "a.txt").read_text() == "a2\n"
    assert not (tmp / "home/.argonia/jobs/level-pending").exists()


def test_a_deliberate_revert_is_not_stale_and_is_not_cleared(scene):
    env, main, other, tmp = scene
    level(env, main)
    g(env, main, "revert", "--no-commit", "HEAD")   # a deliberate revert, staged, back to older committed content
    before = g(env, main, "status", "--porcelain")
    assert level(env, main, "--check").returncode == 1   # an ordinary run calls it stale
    e = {**env, "LANE_ALLOW_REVERT": "1"}
    assert level(e, main, "--check").returncode == 0
    level(e, main, "--auto")
    assert g(env, main, "status", "--porcelain") == before
    assert (main / "a.txt").read_text() == "a1\n" and not (main / "n.txt").exists()


def test_a_lanes_job_started_from_the_main_folder_does_not_hold_main():
    import level_main
    lanes = [Path("/home/u/wt-ashgate-walk3"), Path("/home/u/repo/.claude/worktrees/karshnaal-walk3")]
    assert level_main.lane_job("tooling/lane_land.sh /home/u/wt/look-street", lanes)
    assert level_main.lane_job("bash -c for x in a:wt-ashgate-walk3; do cd /home/u/${x##*:}; done", lanes)
    assert level_main.lane_job("infra/gpu-box/bench_deploy.sh p --tree /home/u/repo/.claude/worktrees/karshnaal-walk3", lanes)
    assert not level_main.lane_job("make check", lanes)
    assert not level_main.lane_job("bash -c cd wt-ashgate-walk3x", lanes)


def test_a_jobs_time_log_rows_never_hold_the_main_tree(scene):
    env, main, other, tmp = scene
    log = "newworld/places/p1/timelog.jsonl"
    commit_in(env, other, {log: '{"a": 1}\n'}, "log base")
    g(env, main, "pull", "-q", "origin", "main")
    commit_in(env, other, {log: '{"a": 1}\n{"lane": 2}\n'}, "a lane's rows landed")
    (main / log).write_text('{"a": 1}\n{"job": 3}\n')   # a job run from the main tree appended its row
    r = level(env, main, "--auto")
    assert r.returncode == 0, r.stdout + r.stderr
    assert g(env, main, "rev-parse", "HEAD") == g(env, other, "rev-parse", "HEAD")
    assert (main / log).read_text() == '{"a": 1}\n{"lane": 2}\n{"job": 3}\n'   # every row kept, none twice


def test_a_dirty_file_a_queued_lane_holds_is_no_collision_and_wakes_no_one(scene):
    env, main, other, tmp = scene
    commit_in(env, other, {"d.txt": "d2\n"}, "d landed")
    lane = tmp / "lane"
    g(env, tmp, "clone", "-q", str(tmp / "o.git"), str(lane))
    (lane / "d.txt").write_text("the lane's d\n")
    g(env, lane, "commit", "-qam", "lane d")
    (main / "d.txt").write_text("the lane's d\n")          # an agent wrote the lane's file into the main tree
    st = tmp / "home/.argonia/state"
    st.mkdir(parents=True, exist_ok=True)
    (st / "land-queue.json").write_text(json.dumps({"queue": [{"wt": str(lane), "place": False, "at": "13:25"}],
                                                    "running": None, "results": []}))
    r = level(env, main, "--auto")
    assert r.returncode == 0, r.stdout + r.stderr
    assert g(env, main, "rev-parse", "HEAD") == g(env, other, "rev-parse", "HEAD")
    assert not (st / "agent-wake-pending").exists()
    assert g(env, lane, "show", "HEAD:d.txt") == "the lane's d"   # its content is safe in the lane
