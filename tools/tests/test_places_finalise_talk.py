"""The finalise chain's talk step with a stand-in writer: lines for each person still without them, a failed
writer losing nobody else's, a rerun writing only the rest, the cost kept."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from tools.places import finalise

STUB = r'''
import json, sys
from pathlib import Path
brief, out = Path(sys.argv[1]), Path(sys.argv[2])
if "bad" in brief.name:
    print(json.dumps({"is_error": True, "total_cost_usd": 0.5}))
    sys.exit(1)
out.write_text("talk.greet-stranger\tWell met.\ntalk.self\tI keep the nets.\n")
print(json.dumps({"is_error": False, "total_cost_usd": 1.25}))
'''


@pytest.fixture
def run(tmp_path, monkeypatch):
    r = tmp_path / "repo"
    src = r / "newworld/sources/people/fx.json"
    src.parent.mkdir(parents=True)
    src.write_text(json.dumps({"people": [{"id": "fx.person.a"}, {"id": "fx.person.bad"}, {"id": "fx.person.c"},
                                          {"id": "fx.person.gone", "status": "dead"}]}))
    for c in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"], ["add", "."],
              ["commit", "-q", "-m", "init"]):
        subprocess.run(["git", "-C", str(r), *c], check=True)
    stub = tmp_path / "writer.py"
    stub.write_text(STUB)
    monkeypatch.setenv("FINALISE_TALK_CMD", f"{sys.executable} {stub}")
    monkeypatch.setenv("FINALISE_PLAIN_COMMIT", "1")

    def briefs(run_, out: Path):
        for pid in finalise.talkers(run_):
            (out / f"{pid.split('.')[-1]}.md").write_text(f"# {pid}\n")
    monkeypatch.setattr(finalise, "make_briefs", briefs)
    return finalise.Run(r, "fx", "s1")


def test_lines_for_each_person_one_failure_loses_no_other(run):
    res = finalise.step_talk(run)
    store = run.repo / "newworld/story/talk/fx"
    assert res["status"] == "partial" and res["written"] == 2 and res["failed"] == ["fx.person.bad"]
    assert res["cost_usd"] == 3.0
    assert sorted(p.name for p in store.glob("*.tsv")) == ["fx.person.a.tsv", "fx.person.c.tsv"]
    assert not run.git("status", "--porcelain", "newworld")          # each person's lines committed
    assert "cost $3.00" in (run.dir / "run.log").read_text()


def test_rerun_writes_only_people_still_without_lines(run, monkeypatch):
    finalise.step_talk(run)
    a = run.repo / "newworld/story/talk/fx/fx.person.a.tsv"
    a.write_text("talk.self\tHand-written.\n")
    res = finalise.step_talk(run)
    assert res["had"] == 2 and res["failed"] == ["fx.person.bad"]
    assert a.read_text() == "talk.self\tHand-written.\n"


def test_no_people_source_writes_nothing(tmp_path):
    r = finalise.Run(tmp_path, "none", "s1")
    assert finalise.step_talk(r)["status"] == "did not run"
