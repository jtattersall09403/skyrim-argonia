"""The world run's levelling: never a variant, the places read from LEVEL_SCRIPT's own tagged line (never a line of
an error), and a place left unlevelled fails the run."""
import subprocess
from pathlib import Path

from tools.newworld import rebuild as rb


def test_levelled_reads_only_the_tagged_line():
    out = "refresh helstrom: the world under its ground moved\nLEVELLED: a b\nTraceback ... helstrom@clustered"
    assert rb.levelled(out) == ["a", "b"]
    assert rb.levelled("refresh x: followed world thing\nKeyError: no place") == []


def test_variants_are_never_levelled_and_a_failure_fails(tmp_path, monkeypatch):
    for d in ("a", "b@trial"):
        (tmp_path / "newworld/places" / d).mkdir(parents=True)
        (tmp_path / "newworld/places" / d / "place.json").write_text("{}")
    seen = {}

    def run(cmd, **k):
        seen["args"] = cmd[cmd.index("-c") + 2:]
        return subprocess.CompletedProcess(cmd, 1, "LEVELLED: \n", "boom")
    monkeypatch.setattr(rb.subprocess, "run", run)

    class T:
        repo = Path(tmp_path)
    rc, done = rb.level_places(T())
    assert seen["args"] == ["a"] and rc == 1 and done == []
