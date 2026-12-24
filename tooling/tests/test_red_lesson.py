"""Every red the shared test reports is a lesson owed to a skill until a skill change closes it (tooling/red_lesson.py)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import red_lesson as R  # noqa: E402


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.email=a@b", "-c", "user.name=a", *a],
                          capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q", "-b", "main")
    (r / "a.txt").write_text("a")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "start")
    monkeypatch.setattr(R, "REPO", r)
    monkeypatch.setattr(R, "LEDGER", r / "docs/red-lessons.jsonl")
    return r


def places(out: Path, fails: dict):
    (out / "plugin").mkdir(parents=True, exist_ok=True)
    (out / "plugin/build.json").write_text(json.dumps({"all_places": ["helstrom"]}))
    (out / "shards/helstrom").mkdir(parents=True, exist_ok=True)
    res = {k: {"ok": not v, "n": len(v), "failures": v} for k, v in fails.items()}
    (out / "shards/helstrom/check.json").write_text(json.dumps({"results": res}))


def test_the_key_is_the_check_and_the_faults_class_not_the_place_or_its_ids():
    a = R.norm("helstrom.C96468PJHSE2DMV1HV8BR6P8D1: ANP_helstrom_C96468PJHSE2DMV1HV8BR6P8D1_eat1 is not reachable from the stop before")
    b = R.norm("jal-veesa.P7: ANP_jal-veesa_P7_home is not reachable from the stop before")
    assert a == b == "<id>: <ref> is not reachable from the stop before"
    assert R.norm("a foot 192 units (2.7 m) over the ground") == "a foot N units over the ground"
    assert "owners_owed.jsonl" in R.norm("owed row helstrom.SIGNA in owners_owed.jsonl no longer fails: delete the row")


def test_a_red_is_owed_then_cured_without_its_lesson_holds_ready_then_a_skill_change_closes_it(repo, tmp_path, capsys):
    out = tmp_path / "out"
    places(out, {"people": ["helstrom.P1: ANP_helstrom_P1_home is not reachable from the stop before"], "doors": []})
    rows = R.record("aaa1", out, None, root=tmp_path)
    assert [(r["key"], r["state"], r["green_sha"]) for r in rows] == [
        ("people: <id>: <ref> is not reachable from the stop before", "owed", None)]
    rid = rows[0]["id"]
    assert R.gate() == 0   # red still: nothing cured yet
    before = R.LEDGER.read_text()
    R.record("aaa2", out, None, root=tmp_path)
    assert R.LEDGER.read_text() == before   # the same red again moves nothing (no commit a run)
    # closing while still red is refused
    sk = repo / ".claude/skills/place-doors/SKILL.md"
    sk.parent.mkdir(parents=True)
    sk.write_text("# Place doors\n\n## A raised door\n\nIts frame.\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "the skill")
    sk.write_text("# Place doors\n\n## A raised door\n\nIts frame.\nA door raised onto a deck gets its walking mesh joined.\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", f"lesson {rid}")
    sha = git(repo, "rev-parse", "HEAD")
    with pytest.raises(SystemExit, match="still reported red"):
        R.close(rid, sha, ".claude/skills/place-doors/SKILL.md", None, None)
    # cured: green, and with no lesson "ready" is held back with the lane named
    places(out, {"people": [], "doors": []})
    R.record("bbb1", out, None, root=tmp_path)
    capsys.readouterr()
    assert R.gate() == 1 and "cured without its lesson: " + rid in capsys.readouterr().out
    # a commit that does not change the skill named is refused; the skill's commit closes it, with its section
    with pytest.raises(SystemExit, match="does not change"):
        R.close(rid, sha, ".claude/skills/place-streets/SKILL.md", None, None)
    assert R.close(rid, sha, ".claude/skills/place-doors/SKILL.md", None, None) == 0
    row = R.load()[0]
    assert row["state"] == "closed" and row["lesson"]["section"] == "A raised door"
    assert R.gate() == 0
    # it comes back: owed again
    places(out, {"people": ["helstrom.P2: ANP_helstrom_P2_eat1 is not reachable from the stop before"]})
    R.record("ccc1", out, None, root=tmp_path)
    assert R.load()[0]["state"] == "owed" and R.load()[0]["again"] == 1


def test_a_skill_path_must_be_a_skill_and_a_tool_fault_closes_by_its_test(repo):
    R.save([{"id": "red-000001", "key": "borders: x", "family": "step", "first_sha": "a", "line": "x",
             "state": "owed", "last_red_sha": "a", "green_sha": "b"}])
    t = repo / "tooling/tests/test_x.py"
    t.parent.mkdir(parents=True)
    t.write_text("def test_x(): pass\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "test")
    sha = git(repo, "rev-parse", "HEAD")
    with pytest.raises(SystemExit, match="is not a skill"):
        R.close("red-000001", sha, "tooling/tests/test_x.py", None, None)
    assert R.close("red-000001", sha, None, None, "tooling/tests/test_x.py") == 0


def test_a_step_red_from_the_log_is_its_own_class_and_a_place_red_is_not_counted_twice(tmp_path):
    log = tmp_path / "log"
    log.write_text("  RED papyrus: not compiled (above)\n  RED refresh: helstrom its checks failed: people (4)\nother\n")
    assert R.reds_of_log(log) == {"papyrus: not compiled": "papyrus: not compiled (above)"}


def test_a_branch_that_names_a_red_must_bring_a_skill(repo):
    R.save([{"id": "red-abc123", "key": "stock: k", "family": "place", "first_sha": "a", "line": "x",
             "state": "owed", "last_red_sha": "a", "green_sha": None}])
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "ledger")
    base = git(repo, "rev-parse", "HEAD")
    git(repo, "checkout", "-qb", "lane/cure")
    (repo / "b.txt").write_text("b")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "cure red-abc123: the stock row")
    assert R.branch(base) == 1
    sk = repo / ".claude/skills/place-stock/SKILL.md"
    sk.parent.mkdir(parents=True)
    sk.write_text("x\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "the lesson")
    assert R.branch(base) == 0


def test_the_shared_test_records_its_reds_and_holds_ready_while_a_cured_red_has_no_lesson():
    s = (Path(__file__).resolve().parents[1] / "ready_build.sh").read_text()
    rec, gate, ready = s.index("red_lesson.py record"), s.index("red_lesson.py gate"), s.index("is ready to copy onto")
    owes = s.index('owed+=("a red cured without its lesson in a skill: $l")')
    assert rec < gate < owes < s.index('if [ ${#owed[@]} -gt 0 ]; then') < s.index('mark "$state/ready.json"') < ready
    lg = (Path(__file__).resolve().parents[1] / "land_gate.py").read_text()
    assert '"tooling/red_lesson.py", "branch", base' in lg


def test_the_pass_that_finds_a_red_green_closes_it_from_its_cures_own_lines(repo, tmp_path):
    """2026-12-10 (red-52f446, red-aaefd7): the cure carried `Cures:` and its `Skill:`, yet the pass said "NOT ready:
    cured without its lesson" until a person closed it and another whole pass ran."""
    out = tmp_path / "out"
    places(out, {"people": ["helstrom.P1: ANP_helstrom_P1_home is not reachable from the stop before"]})
    red_at = git(repo, "rev-parse", "HEAD")
    rid = R.record(red_at, out, None, root=tmp_path)[0]["id"]
    sk = repo / ".claude/skills/place-npcs/SKILL.md"
    sk.parent.mkdir(parents=True)
    sk.write_text("# People\n\n## A day\n\nA stop on the walk.\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "cure", "-m", f"Cures: {rid}\nGuard: x, test_x\n"
        "Skill: .claude/skills/place-npcs/SKILL.md - read whole and rewritten so the recipe prevents this: a stop")
    green_at = git(repo, "rev-parse", "HEAD")
    places(out, {"people": []})
    R.record(green_at, out, None, root=tmp_path)
    row = R.load()[0]
    assert row["state"] == "closed" and row["lesson"]["skill"] == ".claude/skills/place-npcs/SKILL.md"
    assert R.gate() == 0
    # a cure that names no skill it changed stays owed: main not ready
    places(out, {"people": ["helstrom.P2: ANP_helstrom_P2_home is not reachable from the stop before"]})
    R.record(green_at, out, None, root=tmp_path)
    (repo / "b.txt").write_text("b")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "cure again", "-m", f"Cures: {rid}\nGuard: x, test_x\nSkill: none - nothing")
    places(out, {"people": []})
    R.record(git(repo, "rev-parse", "HEAD"), out, None, root=tmp_path)
    assert R.load()[0]["state"] == "owed" and R.gate() == 1


def test_a_ledger_only_commit_carries_the_ready_mark():
    s = (Path(__file__).resolve().parents[1] / "ready_build.sh").read_text()
    assert "its verdict stands for" in s and "tooling/judged.py digest" in s    # by content, never a list of names


def test_a_cure_that_landed_before_its_lines_gets_its_row_by_the_tool(repo):
    """2026-12-11: six of the owner's items could not be confirmed: their cures landed before cures were written
    down. The row is made by the tool, only for a cure on main with a guard naming its test and a skill that exists."""
    (repo / "docs").mkdir(exist_ok=True)
    (repo / "docs/red-lessons.jsonl").write_text("")
    (repo / "tools/tests").mkdir(parents=True)
    (repo / "tools/tests/test_x.py").write_text("")
    (repo / ".claude/skills/s").mkdir(parents=True)
    (repo / ".claude/skills/s/SKILL.md").write_text("x")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "cure")
    sha = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/main", sha)
    with pytest.raises(SystemExit, match="names the test"):
        R.cure_after("item:118.22", sha, "the door check", ".claude/skills/s/SKILL.md", cwd=repo)
    with pytest.raises(SystemExit, match="no file"):
        R.cure_after("item:118.22", sha, "x (tools/tests/test_x.py)", ".claude/skills/gone/SKILL.md", cwd=repo)
    assert R.cure_after("item:118.22", sha, "x (tools/tests/test_x.py)", ".claude/skills/s/SKILL.md (abc)", cwd=repo) == 0
    rows = R.load()
    assert rows[-1]["card"] == "item:118.22" and rows[-1]["kind"] == "cure" and rows[-1]["after_the_fact"]
    # no skill step produced it: said with its why, as the commit's own line may say it
    assert R.cure_after("item:118.23", sha, "x (tools/tests/test_x.py)", "none - no skill step produced it", cwd=repo) == 0


def test_a_cure_row_is_amended_by_the_tool_with_its_why_and_what_stood_before(repo):
    """2026-12-11: five cure rows were corrected by hand (37d8bcc3e): a wrong commit, a guard found later."""
    (repo / "tools/tests").mkdir(parents=True)
    (repo / "tools/tests/test_x.py").write_text("")
    (repo / ".claude/skills/s").mkdir(parents=True)
    (repo / ".claude/skills/s/SKILL.md").write_text("x")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "cure")
    sha = git(repo, "rev-parse", "HEAD")
    git(repo, "update-ref", "refs/remotes/origin/main", sha)
    (repo / "docs").mkdir(exist_ok=True)
    (repo / "docs/red-lessons.jsonl").write_text(json.dumps(
        {"id": "cure-x", "key": "cure: fault:p:F1 deadbeef", "kind": "cure", "card": "fault:p:F1", "cure": "deadbeef", "guard": "none - later",
         "skill": ".claude/skills/s/SKILL.md"}) + "\n")
    with pytest.raises(SystemExit, match="not on origin/main"):
        R.amend("cure-x", "the real commit", cure="0000000", cwd=repo)
    with pytest.raises(SystemExit, match="names the test"):
        R.amend("cure-x", "found", guard="a check somewhere", cwd=repo)
    R.amend("cure-x", "the real commit and the guard found later", cure=sha[:9],
            guard="the x check (tools/tests/test_x.py)", cwd=repo)
    r = R.load()[0]
    assert r["cure"] == sha[:9] and r["amended"][0]["before"] == {"cure": "deadbeef", "guard": "none - later"}
    assert R.cure_problems(r["cure"], r["guard"], r["skill"], repo) == []
    (repo / "skse").mkdir()
    (repo / "skse/check.sh").write_text("")
    assert R.cure_problems(r["cure"], "the naming plugin's tests (skse/check.sh)", r["skill"], repo) == []


def test_the_lane_check_asks_the_ledgers_guard_rule_before_the_cure_lands(repo):
    """A Guard that describes a check but gives no test file failed only at the ledger; the lane check now refuses it."""
    skill = ".claude/skills/s/SKILL.md"
    (repo / ".claude/skills/s").mkdir(parents=True)
    (repo / skill).write_text("# S\n")
    (repo / "tools/tests").mkdir(parents=True)
    (repo / "tools/tests/test_x.py").write_text("")
    ask = lambda g: R.cure_problems("HEAD", g, skill + " - rewritten", repo, on_main=False)   # noqa: E731
    assert any("by its file" in p for p in ask("a check that catches it"))
    assert any("by its file" in p for p in ask("catches it; test tools/tests/test_missing.py"))
    assert ask("catches it; test tools/tests/test_x.py") == []
    assert ask("none - a one-off typo") == []


def test_check_passes_an_acceptance_row_with_no_commit_and_fails_a_cure_naming_an_unlanded_one(repo, capsys):
    (repo / "docs").mkdir(exist_ok=True)
    rows = [{"id": "cure-item:1-accepted", "kind": "cure", "card": "item:1", "guard": "none", "skill": "none",
             "accepted": "a request delivered across many commits; no single cure row"},
            {"id": "cure-y", "kind": "cure", "card": "fault:p:F2", "cure": "deadbeef", "guard": "none - later",
             "skill": "none - no step", "accepted": "why"}]
    (repo / "docs/red-lessons.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    assert R.main(["check", "cure-item:1-accepted"]) == 0
    assert R.main(["check", "cure-y"]) == 1
    assert "cure-y: deadbeef is not on origin/main" in capsys.readouterr().out
