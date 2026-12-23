"""tooling/update_base.py: the set a fast update starts from, and the kits' folders its plugins draw."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import update_base as U  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def _set(state, key, commit, body=b"places"):
    d = state / "seals" / key
    d.mkdir(parents=True)
    (d / "a.esp").write_bytes(body)
    (d / "manifest.json").write_text(json.dumps({
        "key": key, "commit": commit, "files": {"a.esp": hashlib.sha256(b"places").hexdigest()},
        "outside": {"world": {"path": str(state / "gone.esm"), "sha256": "0"}}}))
    return d


def _mark(state, name, key, commit):
    (state / f"{name}.json").write_text(json.dumps({"build": key, "commit": commit}))


def test_a_deleted_checked_set_falls_back_to_the_one_the_machine_holds(tmp_path):
    """2026-12-23: the blackout marks nothing checked, so copyable.json named a set long pruned and the update stopped."""
    _mark(tmp_path, "copyable", "old", "c1")
    _set(tmp_path, "held", "c2")
    _mark(tmp_path, "play-machine", "held", "c2")
    assert U.base(tmp_path) == "held"   # and a world file moved since never voids it: the update names its own


def test_the_newer_by_commit_of_the_two_is_the_base(tmp_path, monkeypatch):
    for k, c, m in (("checked", "c1", "copyable"), ("held", "c2", "play-machine")):
        _set(tmp_path, k, c)
        _mark(tmp_path, m, k, c)
    monkeypatch.setattr(U, "older", lambda a, b: (a, b) == ("c1", "c2"))
    assert U.base(tmp_path) == "held"
    monkeypatch.setattr(U, "older", lambda a, b: False)
    assert U.base(tmp_path) == "checked"


def test_a_broken_or_bad_set_is_no_base(tmp_path):
    _set(tmp_path, "held", "c2", body=b"changed since")
    _mark(tmp_path, "play-machine", "held", "c2")
    assert U.base(tmp_path) is None
    _mark(tmp_path, "copyable", "bad", "c1")
    (_set(tmp_path, "bad", "c1") / "bad").write_text("why")
    assert U.base(tmp_path) is None


def test_the_kits_folders_are_read_from_the_plugins_paths(tmp_path):
    for n, ns in (("argonia-gideon", "Gideon"), ("argonia-tsonac", "Tsonac"), ("argonia-roads", "Road7")):
        (tmp_path / "derived" / n / "meshes/Argonia" / ns).mkdir(parents=True)
    held = tmp_path / "set"
    (held / "derived").mkdir(parents=True)
    p = tmp_path / "p.esp"
    p.write_bytes(b"MODL\x10\x00argonia\\gideon\\wall.nif\x00..Argonia\\Road7\\a.nif")
    assert U.kits(held, [p], tmp_path / "derived") == ["argonia-gideon", "argonia-roads"]
    (held / "derived/argonia-roads").mkdir()
    assert U.kits(held, [p, tmp_path / "none.esp"], tmp_path / "derived") == ["argonia-gideon"]


def test_the_fast_update_carries_every_place_sends_its_world_and_its_kits():
    f = (ROOT / "tooling/fast_places.sh").read_text()
    assert f.index("plan-owed") < f.index("refresh $places --checks") < f.index("plugin_places missing")
    guard = f[f.index("refresh $places --checks"):f.index("plugin_places missing")]
    assert 'if [ -n "$bo" ]' not in guard   # the place-count guard runs under the blackout trial too
    assert "faces build" in f and "kits.list" in f and '"world": {"path"' in f
    u = (ROOT / "tooling/update_play_machine.sh").read_text()
    fast = u[u.index("# the settings page, then the stack") - 2500:u.index("# the settings page, then the stack")]
    assert fast.index('send_world "$build" || fail') < fast.index('--seal="${build}"')
