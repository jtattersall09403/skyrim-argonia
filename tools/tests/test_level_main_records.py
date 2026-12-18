"""Levelling the main tree never sets back a record: the world file's form id registry, holding ids a world run gave
and has not yet committed, is left as it stands; a stopped check's place ids are still set back."""
import importlib.util
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _lm():
    spec = importlib.util.spec_from_file_location("level_main", REPO / "tooling/level_main.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def g(t, *a):
    return subprocess.run(["git", "-C", str(t), *a], check=True, capture_output=True, text=True).stdout


def test_levelling_leaves_uncommitted_world_ids_and_sets_back_a_checks_place_ids(tmp_path):
    t = tmp_path / "t"
    t.mkdir()
    g(t, "init", "-q", "-b", "main")
    g(t, "config", "user.email", "a@b")
    g(t, "config", "user.name", "a")
    w, p = t / "newworld/sources/world_formids.json", t / "newworld/places/x/formids.json"
    for f in (w, p):
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("{}\n")
    g(t, "add", "-A")
    g(t, "commit", "-qm", "base")
    g(t, "update-ref", "refs/remotes/origin/main", "HEAD")
    w.write_text('{"a": 1}\n')
    p.write_text('{"b": 2}\n')
    _lm().drop_landed(t, "origin/main")
    assert w.read_text() == '{"a": 1}\n'
    assert p.read_text() == "{}\n"
    assert not _lm().GENERATED.match("newworld/sources/world_formids.json")
