"""Lessons as the owner goes (tools/places/lessons_now.py): his session's fault edits are learnt from once, by a
lessons run mid-session or by the finalise of a save that holds them, never twice. The lessons agent is a stand-in."""
import json
import subprocess
import sys

import pytest

from tools.places import finalise, lessons_now as L

AGENT = r'''
import json, sys
from pathlib import Path
run = Path(sys.argv[1])
faults = [json.loads(x) for x in (run / "faults.jsonl").read_text().splitlines() if x.strip()]
(run / "lessons.json").write_text(json.dumps({"lessons": [], "one_offs": [{"ops": [f["n"] for f in faults], "what": "seen"}]}))
print(json.dumps({"is_error": False, "subtype": "success", "total_cost_usd": 0.0, "num_turns": 1}))
'''


def op(n, x, call="fault", at="t1"):
    return {"n": n, "at": at, "op": "ref.move", "space": "exterior", "call": call, "id": f"r{x}",
            "before": {"pos": [0, 0, 0]}, "after": {"pos": [x, 0, 0]}}


@pytest.fixture
def repo(tmp_path, monkeypatch):
    r = tmp_path / "repo"
    (r / "newworld/places/fixture/edits").mkdir(parents=True)
    (r / "out/places/runs").mkdir(parents=True)
    (r / "out/places/autosave").mkdir(parents=True)
    skill = r / ".claude/skills/place-system/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("# Place system\n")
    (r / ".gitignore").write_text("out/\n")
    for c in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"], ["add", "."],
              ["commit", "-q", "-m", "init"]):
        subprocess.run(["git", "-C", str(r), *c], check=True)
    agent = tmp_path / "agent.py"
    agent.write_text(AGENT)
    monkeypatch.setenv("FINALISE_AGENT_CMD", f"{sys.executable} {agent}")
    monkeypatch.setenv("FINALISE_PLAIN_COMMIT", "1")
    return r


def session(r, ops):
    (r / "out/places/autosave/fixture.json").write_text(json.dumps({"save_id": "autosave", "ops": ops}))


def learnt_from(r, run_id):
    return [json.loads(x)["id"] for x in (r / "out/places/runs" / run_id / "faults.jsonl").read_text().splitlines()]


def test_a_key_is_what_the_edit_does_never_its_number_time_call_or_note():
    assert L.op_key(op(1, 5)) == L.op_key(op(9, 5, call="taste", at="t2") | {"note": "why"})
    assert L.op_key(op(1, 5)) != L.op_key(op(1, 6))


def test_lessons_mid_session_then_finalise_learn_each_edit_once(repo):
    session(repo, [op(1, 10), op(2, 20, call="taste")])
    res = L.run("fixture", repo)
    assert res["status"] == "ok" and res["edits"] == 1
    assert learnt_from(repo, res["run"]) == ["r10"]
    assert L.run("fixture", repo)["status"] == "nothing to learn"          # nothing new since: no second run
    session(repo, [op(1, 10), op(2, 20, call="taste"), op(3, 30)])
    res2 = L.run("fixture", repo)
    assert res2["edits"] == 1 and learnt_from(repo, res2["run"]) == ["r30"]
    # his save holds the same edits renumbered, and one more: finalise learns only the new one
    save = repo / "newworld/places/fixture/edits/s1.json"
    save.write_text(json.dumps({"save_id": "s1", "ops": [op(1, 10, at="t9"), op(2, 30, at="t9"), op(3, 40)]}))
    run = finalise.Run(repo, "fixture", "s1")
    assert finalise.step_learn(run, 1.0, 5)["status"] == "ok"
    assert learnt_from(repo, "fixture.s1") == ["r40"]
    assert len(L.taken(repo / "newworld/places/fixture")) == 3
    assert "lessons-taken.jsonl" in subprocess.run(["git", "-C", str(repo), "log", "--name-only", "-1"],
                                                   capture_output=True, text=True).stdout
    # a save of edits all learnt from already runs no agent
    save.write_text(json.dumps({"save_id": "s1", "ops": [op(1, 10), op(2, 40)]}))
    out = finalise.step_learn(finalise.Run(repo, "fixture", "s1", run_id="again"), 1.0, 5)
    assert out["status"] == "nothing to learn" and "drawn already" in out["why"]


def test_a_failed_lessons_run_takes_nothing(repo, monkeypatch, tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text("import sys; sys.exit(1)\n")
    monkeypatch.setenv("FINALISE_AGENT_CMD", f"{sys.executable} {bad}")
    session(repo, [op(1, 10)])
    assert L.run("fixture", repo)["status"] == "did not run"
    assert L.taken(repo / "newworld/places/fixture") == set()
