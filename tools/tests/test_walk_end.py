"""A walk is ended only with every step judged or skipped, and an open record left hours old with no game running
never reads as a live walk (red-be2414: two steps left todo blocked every Papyrus compile for nine hours)."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from tools.ingame import walklist as W
from tools.ingame import walkrecord as R

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tooling"))
import projection as P  # noqa: E402


def _card(cid):
    return {"card": cid, "kind": "ask", "place": "helstrom", "title": cid, "look": "", "stand": None, "fresh": False}


def _rec(tmp_path, monkeypatch, judged=("ask:a",)):
    monkeypatch.setattr(R, "HOME", tmp_path)
    rec = R.new("s1", [_card("ask:a"), _card("ask:b")], tmp_path, "abc")
    for s in rec["steps"]:
        if s["card"] in judged:
            s["state"] = "not judgeable"
    R.write(rec)
    return rec


def test_end_refuses_while_a_step_is_todo_and_lists_it(tmp_path, monkeypatch):
    _rec(tmp_path, monkeypatch)
    with pytest.raises(SystemExit) as e:
        W.end()
    assert "1 todo" in str(e.value) and "step 2 ask:b" in str(e.value)
    assert "ended" not in R.read()


def test_end_marks_a_fully_judged_record_ended(tmp_path, monkeypatch):
    _rec(tmp_path, monkeypatch, judged=("ask:a", "ask:b"))
    assert "0 todo" in W.end()
    assert R.read()["ended"]


def test_walk_state_reads_fresh_stale_and_closed():
    t0 = time.time()
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0))
    open_ = {"steps": [{"state": "todo"}], "updated": stamp}
    assert P.walk_state(open_, t0 + 60) == "fresh"
    assert P.walk_state(open_, t0 + (P.WALK_IDLE_MIN + 1) * 60) == "stale"
    assert P.walk_state({"steps": [{"state": "seen"}], "updated": stamp}, t0) == "closed"


def _papyrus_check(tmp_path, updated):
    state = tmp_path / "state"
    (state / "walk-session").mkdir(parents=True)
    (state / "walk-session" / "record.json").write_text(json.dumps(
        {"session": "s", "steps": [{"n": 1, "card": "ask:a", "state": "todo"}], "updated": updated}))
    src = tmp_path / "ARG_Test.psc"
    src.write_text(f"ScriptName ARG_Test\n; {time.time()}\n")
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "aws").write_text("#!/bin/sh\necho stopped\n")
    (bin_ / "aws").chmod(0o755)
    env = {**os.environ, "ARGONIA_STATE": str(state), "PAPYRUS_CHECK_ONLY": "1", "PATH": f"{bin_}:{os.environ['PATH']}"}
    return subprocess.run(["bash", "infra/gpu-box/records_jobs.sh", "papyrus", str(src)], cwd=REPO, env=env,
                          capture_output=True, text=True)


def test_records_jobs_counts_a_fresh_open_record_as_a_live_walk(tmp_path):
    r = _papyrus_check(tmp_path, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    assert r.returncode == 5, r.stdout + r.stderr


def test_records_jobs_does_not_count_a_stale_record_with_the_machine_stopped(tmp_path):
    r = _papyrus_check(tmp_path, "2026-12-12T05:09:17Z")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "walklist end" in r.stderr
