"""One line a shared-test run, never rotated (tooling/run_summary.py)."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_summary as S  # noqa: E402


def test_a_runs_line_has_its_waits_and_each_step_remade_with_why(tmp_path, monkeypatch):
    log = tmp_path / "log"
    log.write_text("places deploy: refreshing first: helstrom\n"
                   "-- refresh: 300 s, of them 120 s waiting for memory, at 10:00\n"
                   "scenes: stale: 3 input(s) moved: a b c\n-- scenes: 200 s, of them 30 s waiting for memory, at 10:04\n")
    r = S.summary(log, "abcdef1234", time.time() - 600, "red")
    assert r["waited_s"] == 150 and r["verdict"] == "red" and r["commit"] == "abcdef123"
    assert [x["step"] for x in r["remade"]] == ["places", "scenes"] and "3 inputs moved" in r["remade"][1]["why"]
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    S.main([str(log), "abc", str(time.time()), "ready"])
    S.main([str(log), "def", str(time.time()), "red"])
    assert len((tmp_path / "shared-test-runs.jsonl").read_text().splitlines()) == 2
    assert json.loads((tmp_path / "shared-test-runs.jsonl").read_text().splitlines()[0])["verdict"] == "ready"
