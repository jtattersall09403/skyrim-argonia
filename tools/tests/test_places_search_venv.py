"""`python -m tools.places search` under a python without onnxruntime runs again under the project's venv."""
import sys
from pathlib import Path

from tools.places import search


def test_search_without_the_runtime_reexecs_under_the_venv(tmp_path, monkeypatch):
    venv = tmp_path / "python"
    venv.write_text("")
    calls = []
    monkeypatch.setattr(search.importlib.util, "find_spec", lambda name: None)
    search.in_venv(["query", "a hut"], venv=venv, execv=lambda p, a: calls.append((p, a)))
    assert calls == [(str(venv), [str(venv), "-m", "tools.places", "search", "query", "a hut"])]


def test_search_with_the_runtime_or_in_the_venv_runs_here(tmp_path, monkeypatch):
    calls = []
    search.in_venv(["query"], venv=Path(sys.executable), execv=lambda p, a: calls.append(p))
    search.in_venv(["query"], venv=tmp_path / "missing", execv=lambda p, a: calls.append(p))
    assert calls == []
