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


def test_the_shared_tests_own_stage_never_refuses_because_main_moved(tmp_path, monkeypatch):
    """2026-12-08: the shared test at d2cebeaca passed every place check, then went red at its stage because a
    landing touched skse_build.sh during its hour."""
    # the shared test runs every unit test with READY_IN_TREE=1 in its env (ready_build.sh): start from none
    monkeypatch.delenv("READY_IN_TREE", raising=False)
    calls = []
    monkeypatch.setattr(stack, "behind_main", lambda: calls.append(1) or ["infra/gpu-box/skse_build.sh"])
    monkeypatch.setattr(stack, "manifest", lambda: {"mods": []})
    monkeypatch.setattr(stack, "chosen", lambda m, dev: [])
    monkeypatch.setattr(stack, "stack_dirs", lambda a: (tmp_path / "stack", tmp_path / "mo2"))
    a = type("A", (), {"ready": False, "dev": False, "into": None, "only": None, "group": None, "reserve_gb": None})()
    with pytest.raises(SystemExit, match="behind origin/main"):
        stack.cmd_stage(a)
    monkeypatch.setenv("READY_IN_TREE", "1")
    calls.clear()
    try:
        stack.cmd_stage(a)
    except SystemExit as e:
        assert "behind origin/main" not in str(e)
    except Exception:
        pass   # the stage's own work past the guard needs a real stack; the guard is what is tested
    assert not calls


def test_ready_tree_reads_the_mark_the_update_copies(tmp_path, monkeypatch):
    """2026-12-13: a ledger-only carry moved ready.json and not copyable.json; the update's tree stood at copyable's
    commit and stage --ready refused it. Both read one mark: copyable.json, else ready.json."""
    head = subprocess.run(["git", "-C", str(stack.REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (tmp_path / "ready.json").write_text(json.dumps({"commit": "0" * 40}))
    (tmp_path / "copyable.json").write_text(json.dumps({"commit": head}))
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    assert stack.ready_tree(args(True)) is True


def test_a_carried_verdict_moves_both_marks():
    s = (pathlib.Path(__file__).resolve().parents[2] / "tooling" / "ready_build.sh").read_text()
    i = s.index("its verdict stands for")
    assert 'mark "$state/copyable.json"' in s[i:] and 'mark "$state/ready.json"' in s[i:]
