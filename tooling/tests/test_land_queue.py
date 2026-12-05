"""One landing at a time, in the order queued."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_queue as q  # noqa: E402


def test_lands_in_order_once_each_and_logs_refusals(tmp_path, monkeypatch):
    monkeypatch.setattr(q, "STATE", tmp_path)
    monkeypatch.setattr(q, "QUEUE", tmp_path / "land-queue.json")
    log = tmp_path / "landed"
    stub = tmp_path / "land.sh"
    stub.write_text(f'#!/bin/sh\necho "$1" >> {log}\ncase "$1" in *b) echo "refused: b conflicts" >&2; exit 1;; esac\n')
    stub.chmod(0o755)
    monkeypatch.setenv("LAND_QUEUE_CMD", str(stub))
    starts = []
    for w in ("a", "b", "a", "c"):
        q.add(str(tmp_path / w), False, start=lambda: starts.append(1))
    assert q.run() == 0
    assert [Path(x).name for x in log.read_text().split()] == ["a", "b", "c"]
    assert q.wait(str(tmp_path / "b")) == 1 and q.wait(str(tmp_path / "c")) == 0
    assert q.wait(str(tmp_path / "zz")) == 2


def test_wait_returns_the_moment_its_landing_has_a_result(tmp_path, monkeypatch, capsys):
    """A runner alive outside the job job_guard names: wait reads the queue, never rewrites it, and returns with the
    result line as soon as the runner records it."""
    import json
    import os
    monkeypatch.setattr(q, "STATE", tmp_path)
    monkeypatch.setattr(q, "QUEUE", tmp_path / "land-queue.json")
    wt = str((tmp_path / "lane").resolve())
    q.QUEUE.write_text(json.dumps({"queue": [], "running": {"wt": wt, "place": True}, "runner": {"pid": os.getpid()}, "results": []}))
    polls = []

    def runner_lands():
        polls.append(q.QUEUE.stat().st_mtime_ns)
        if len(polls) == 3:
            with q.locked() as d:
                d["running"] = None
                d["results"].append({"wt": wt, "rc": 0, "line": "removed worktree lane", "done": "00:00:00"})
    assert q.wait(wt, poll=runner_lands) == 0
    assert len(polls) == 3 and polls[0] == polls[2]          # the waiter never rewrote the queue
    assert capsys.readouterr().out.strip() == "landed: removed worktree lane"


def test_the_runner_runs_from_the_main_trees_tooling():
    assert (q.main_tooling() / "land_queue.py").exists() and ".claude/worktrees" not in str(q.main_tooling())


def test_status_says_what_a_live_runner_does_and_restarts_a_dead_ones_landing(tmp_path, monkeypatch, capsys):
    import json
    import os
    monkeypatch.setattr(q, "STATE", tmp_path)
    monkeypatch.setattr(q, "QUEUE", tmp_path / "land-queue.json")
    starts = []
    monkeypatch.setattr(q, "_start", lambda: starts.append(1))
    d = {"queue": [], "results": [], "running": {"wt": "/x/lane", "place": True, "at": "13:19"}, "runner": {"pid": os.getpid()}}
    q.QUEUE.write_text(json.dumps(d))
    q.status()
    assert "since 13:19 (runner" in capsys.readouterr().out and not starts
    d["runner"]["pid"] = 2 ** 22 + 7   # no such process: a stale line
    q.QUEUE.write_text(json.dumps(d))
    q.status()
    assert "DEAD" in capsys.readouterr().out and starts == [1]
