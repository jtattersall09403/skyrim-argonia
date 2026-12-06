import importlib.util
import subprocess
from pathlib import Path

spec = importlib.util.spec_from_file_location("main_check", Path(__file__).resolve().parents[1] / "main_check.py")
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)


def test_place_checks_notice_only_failures(tmp_path, monkeypatch):
    for pid in ("a", "b"):
        d = tmp_path / "newworld" / "places" / pid
        d.mkdir(parents=True)
        (d / "place.json").write_text("{}")
        (d / "promises.jsonl").write_text("")
    seen = []
    monkeypatch.setattr(mc, "notice", seen.append)
    monkeypatch.setattr(mc, "run_json", lambda tree, code, pid: ["promise p1: open"] if pid == "a" else [])
    monkeypatch.setattr(mc, "changed_places", lambda l, h: {"b": ["people.jsonl"], "a": ["place.json"]})
    monkeypatch.setattr(mc, "commits_touching", lambda *a: "abc123 a lane")
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 1, "2 work stops off the walking mesh RED\n", "")

    assert mc.place_checks(tmp_path, "x", "y", run=fake_run) == 2
    assert len(seen) == 2 and "place a" in seen[0] and "abc123" in seen[0]
    assert "place b" in seen[1] and "people,streets" in calls[0]


def test_green_says_nothing(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(mc, "notice", seen.append)
    monkeypatch.setattr(mc, "changed_places", lambda l, h: {"b": ["people.jsonl"]})
    ok = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, "", "")
    assert mc.place_checks(tmp_path, "x", "y", run=ok) == 0 and not seen


def test_changed_places_ignores_bookkeeping(monkeypatch):
    monkeypatch.setattr(mc, "git", lambda *a, **k: "newworld/places/h/timelog.jsonl\nnewworld/places/h/STATE.md\n"
                        "newworld/places/h/edits/x.json\nnewworld/places/h/people.jsonl\nother/x")
    assert mc.changed_places("a", "b") == {"h": ["people.jsonl"]}
