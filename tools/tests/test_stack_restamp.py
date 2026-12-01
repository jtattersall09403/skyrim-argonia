"""A staged row's files carry the stage's time, so stack.ps1 on (which skips a Data file of the same length and write
time) lays a changed file of the same length from an archive that stores fixed times."""
import importlib.util
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.py"
spec = importlib.util.spec_from_file_location("stack", HERE)
stack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stack)


def test_restamp_gives_every_file_the_stage_time(tmp_path):
    f = tmp_path / "music" / "argonia" / "theme.wav"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"new pack")
    os.utime(f, (0, 0))  # as the archive stored it
    stack.restamp(tmp_path, now=1_800_000_000)
    assert int(f.stat().st_mtime) == 1_800_000_000


def test_verify_passes_a_row_with_no_recorded_sha256(tmp_path, monkeypatch):
    arc = tmp_path / "hydra.7z"
    arc.write_bytes(b"x")
    monkeypatch.setattr(stack, "manifest", lambda: {"mods": [{"id": "hydra-skinwalker", "sha256": None}]})
    monkeypatch.setattr(stack, "archive_path", lambda m: arc)
    monkeypatch.setattr(stack, "run", lambda *a, **k: "")
    monkeypatch.setattr(stack, "stream", lambda *a, **k: "VERIFY OK")
    stack.cmd_verify(type("A", (), {"full": False})())  # raises SystemExit on any finding
