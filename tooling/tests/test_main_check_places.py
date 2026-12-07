import importlib.util
import subprocess
from pathlib import Path

spec = importlib.util.spec_from_file_location("main_check", Path(__file__).resolve().parents[1] / "main_check.py")
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)


def test_after_landing_it_checks_promises_only_never_a_place_s_own_checks(tmp_path, monkeypatch):
    """2026-12-07 19:58: the after-landing check ran Helstrom's whole draft check at 3.7 GB outside the lock while the
    machine swapped; a place's own checks are the shared test's."""
    for pid in ("a", "b"):
        d = tmp_path / "newworld" / "places" / pid
        d.mkdir(parents=True)
        (d / "place.json").write_text("{}")
        (d / "promises.jsonl").write_text("")
    seen, calls = [], []
    monkeypatch.setattr(mc, "notice", seen.append)
    monkeypatch.setattr(mc, "run_json", lambda tree, code, pid: ["promise p1: open"] if pid == "a" else [])
    monkeypatch.setattr(mc, "commits_touching", lambda *a: "abc123 a lane")
    assert mc.place_checks(tmp_path, "x", "y", run=lambda cmd, **kw: calls.append(cmd)) == 1
    assert len(seen) == 1 and "place a" in seen[0] and not calls


def test_warm_runs_only_the_changed_places_at_the_lowest_class(tmp_path, monkeypatch):
    for pid in ("a", "b"):
        d = tmp_path / "newworld" / "places" / pid
        d.mkdir(parents=True); (d / "place.json").write_text("{}")
    calls = []
    monkeypatch.setattr(mc.subprocess, "run", lambda cmd, **kw: calls.append((cmd, kw["env"].get("ARGONIA_HEAVY_PRIORITY"))))
    mc.warm(tmp_path, {"b": ["people.jsonl"]})
    assert len(calls) == 1 and "b" in calls[0][0] and calls[0][1] == "2"


def test_changed_places_ignores_bookkeeping(monkeypatch):
    monkeypatch.setattr(mc, "git", lambda *a, **k: "newworld/places/h/timelog.jsonl\nnewworld/places/h/STATE.md\n"
                        "newworld/places/h/edits/x.json\nnewworld/places/h/people.jsonl\nother/x")
    assert mc.changed_places("a", "b") == {"h": ["people.jsonl"]}
