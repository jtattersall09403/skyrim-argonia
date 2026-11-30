"""A place's form ids in parts: one map however many files, the same map always the same files, a small place's one
file byte for byte as before, and a key in two parts refused."""
import json

import pytest

from tools.places import formids


def _ids(n):
    return {f"ref:p.{i:06d}": 0x10000 + i for i in range(n)}


def test_round_trip_in_parts(tmp_path):
    ids = _ids(5000)
    files = formids.write(tmp_path, ids, limit=20_000)
    assert len(files) > 1 and files[0].name == "formids.json" and files[1].name == "formids.1.json"
    assert all(len(f.read_bytes()) <= 20_100 for f in files)
    assert formids.read(tmp_path) == ids


def test_the_same_map_writes_the_same_files(tmp_path):
    ids = _ids(3000)
    a = [f.read_bytes() for f in formids.write(tmp_path / "a", ids, limit=15_000)]
    shuffled = dict(sorted(ids.items(), key=lambda kv: -kv[1]))
    b = [f.read_bytes() for f in formids.write(tmp_path / "b", shuffled, limit=15_000)]
    assert a == b


def test_a_small_place_keeps_its_one_file(tmp_path):
    ids = _ids(10)
    formids.write(tmp_path, ids)
    assert [p.name for p in formids.part_paths(tmp_path)] == ["formids.json"]
    assert (tmp_path / "formids.json").read_text() == json.dumps(ids, indent=None, sort_keys=True) + "\n"


def test_parts_no_longer_needed_go(tmp_path):
    formids.write(tmp_path, _ids(5000), limit=20_000)
    formids.write(tmp_path, _ids(10), limit=20_000)
    assert [p.name for p in formids.part_paths(tmp_path)] == ["formids.json"]


def test_a_key_in_two_parts_is_refused(tmp_path):
    (tmp_path / "formids.json").write_text(json.dumps({"a": 1}))
    (tmp_path / "formids.1.json").write_text(json.dumps({"a": 1}))
    with pytest.raises(ValueError, match="two parts"):
        formids.read(tmp_path)
