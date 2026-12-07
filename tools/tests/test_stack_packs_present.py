"""The shared test refuses a version whose update would need a pack of ours (a built row) that is neither here nor
cached by its recorded hash."""
import hashlib
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.py"
spec = importlib.util.spec_from_file_location("stack", HERE)
stack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stack)


def row(sha):
    return {"id": "argonia-soundtrack", "source": {"built": "argonia-soundtrack"}, "sha256": sha}


def test_missing_pack_is_named(tmp_path, monkeypatch):
    monkeypatch.setattr(stack, "MODS", tmp_path)
    monkeypatch.setattr(stack, "cached_sha", lambda name: None)
    assert stack.built_missing({"mods": [row("ab" * 32)]}) == ["argonia-soundtrack: built-argonia-soundtrack-abababababab.tar"]


def test_keyed_or_legacy_or_cached_pack_counts(tmp_path, monkeypatch):
    monkeypatch.setattr(stack, "MODS", tmp_path)
    data = b"pack"
    sha = hashlib.sha256(data).hexdigest()
    monkeypatch.setattr(stack, "cached_sha", lambda name: None)
    (tmp_path / "built-argonia-soundtrack.tar").write_bytes(data)  # legacy name, right hash
    assert stack.built_missing({"mods": [row(sha)]}) == []
    (tmp_path / "built-argonia-soundtrack.tar").write_bytes(b"other")  # legacy name, wrong hash
    assert stack.built_missing({"mods": [row(sha)]})
    monkeypatch.setattr(stack, "cached_sha", lambda name: sha if name.endswith(f"{sha[:12]}.tar") else None)
    assert stack.built_missing({"mods": [row(sha)]}) == []
