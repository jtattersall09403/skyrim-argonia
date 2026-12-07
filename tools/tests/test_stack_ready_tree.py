"""The update stages mods from a tree at the ready commit: stage --ready passes the behind-main guard there, and
refuses a tree at any other commit."""
import importlib.util
import json
import pathlib
import subprocess

import pytest

HERE = pathlib.Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.py"
spec = importlib.util.spec_from_file_location("stack", HERE)
stack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stack)


def args(ready):
    return type("A", (), {"ready": ready})()


def test_ready_tree_at_the_ready_commit(tmp_path, monkeypatch):
    head = subprocess.run(["git", "-C", str(stack.REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (tmp_path / "ready.json").write_text(json.dumps({"commit": head}))
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    assert stack.ready_tree(args(True)) is True
    assert stack.ready_tree(args(False)) is False


def test_ready_tree_refuses_another_commit(tmp_path, monkeypatch):
    (tmp_path / "ready.json").write_text(json.dumps({"commit": "0" * 40}))
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    with pytest.raises(SystemExit):
        stack.ready_tree(args(True))
