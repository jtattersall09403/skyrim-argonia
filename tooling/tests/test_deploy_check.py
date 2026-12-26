"""The deploy check runs every stage and reports every red, so one red never hides another (docs/design/gate.md)."""
from __future__ import annotations

import sys

import deploy_check as D


def stage(name, rc):
    return (name, [sys.executable, "-c", f"raise SystemExit({rc})"], f"fault {name}", f"cure {name}")


def test_every_stage_runs_and_every_red_is_reported(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(D, "STATE", tmp_path / "deploy-check.json")
    monkeypatch.setattr(D, "PY", sys.executable)
    monkeypatch.setattr(D, "REPO", tmp_path)   # no real pages.py or git: nothing outside the test is touched
    stages = [stage("first", 1), stage("second", 0), stage("third", 1)]
    assert D.main(["--fresh"], stages) == 1
    out = capsys.readouterr().out
    assert "second ok" in out
    assert "first RED: guards against fault first" in out and "cure: cure first" in out
    assert "third RED: guards against fault third" in out and "cure: cure third" in out
    assert "DEPLOY CHECK RED (2: first, third" in out
    import json
    assert json.loads((tmp_path / "deploy-check.json").read_text())["green"] == ["second"]


def test_all_green_is_green(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(D, "STATE", tmp_path / "deploy-check.json")
    monkeypatch.setattr(D, "PY", sys.executable)
    monkeypatch.setattr(D, "REPO", tmp_path)   # no real pages.py or git: nothing outside the test is touched
    assert D.main(["--fresh"], [stage("a", 0), stage("b", 0)]) == 0
    assert "DEPLOY CHECK GREEN" in capsys.readouterr().out


def test_the_slow_tests_run_beside_the_other_stages(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(D, "STATE", tmp_path / "deploy-check.json")
    monkeypatch.setattr(D, "PY", sys.executable)
    monkeypatch.setattr(D, "REPO", tmp_path)
    slow = ("slow tests", [sys.executable, "-c", "import pathlib, time\n"
                           "while not pathlib.Path('other').exists(): time.sleep(0.05)\nprint('its log'); raise SystemExit(1)"], "f", "c")
    other = ("other", [sys.executable, "-c", "open('other', 'w')"], "f", "c")
    assert D.main(["--fresh"], [slow, other]) == 1          # in turn, the slow one would wait for ever
    out = capsys.readouterr().out
    assert "its log" in out and "other ok" in out and "DEPLOY CHECK RED (1: slow tests" in out


def test_a_log_another_job_appends_to_is_never_the_refresh_stages_red(tmp_path, monkeypatch, capsys):
    """2026-12-26: the tick's rows in docs/place-progress-history.jsonl read as a generated file left uncommitted."""
    import subprocess
    monkeypatch.setattr(D, "STATE", tmp_path / "s/deploy-check.json")
    monkeypatch.setattr(D, "PY", sys.executable)
    monkeypatch.setattr(D, "REPO", tmp_path)
    log, table = tmp_path / "docs/history.jsonl", tmp_path / "newworld/story/data/db/place.jsonl"
    for f in (log, table):
        f.parent.mkdir(parents=True)
        f.write_text("a\n")
    git = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t"]
    for c in (["init", "-q"], ["add", "docs", "newworld"], ["commit", "-qm", "x"]):
        subprocess.run([*git, *c], check=True)
    log.write_text("a\nb\n")
    assert D.main(["--fresh"], [stage("refresh", 0)]) == 0
    table.write_text("b\n")
    assert D.main(["--fresh"], [stage("refresh", 0)]) == 1
    assert "-- newworld/story/data/db/place.jsonl; run again" in capsys.readouterr().out
