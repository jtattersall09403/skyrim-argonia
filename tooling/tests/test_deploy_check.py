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
