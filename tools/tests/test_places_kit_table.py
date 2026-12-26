"""The kit pieces' table: one file a place, read as one."""
import json

import pytest

from tools.places import kit_table as T


def row(ns, kit):
    return {"kit": kit, "namespace": ns}


def test_each_places_rows_go_to_its_own_file_and_come_back_as_one_table(tmp_path):
    d = tmp_path / "kit_statics"
    table = {"P:2": row("ysan", "Hut"), "P:1": row("thorn", "Wall")}
    T.write(table, d)
    assert [f.name for f in T.files(d)] == ["thorn.json", "ysan.json"] and T.read(d) == table
    was = (d / "thorn.json").stat().st_mtime_ns
    T.write({**table, "P:3": row("ysan", "Pier")}, d)
    assert (d / "thorn.json").stat().st_mtime_ns == was and len(T.read(d)) == 3      # another place's file is not touched


def test_a_key_two_places_took_is_refused(tmp_path):
    for ns in ("thorn", "ysan"):
        (tmp_path / f"{ns}.json").write_text(json.dumps({"P:1": row(ns, "A")}))
    with pytest.raises(SystemExit, match="OWN_BLOCK"):
        T.read(tmp_path)


def test_a_branch_with_the_old_one_file_is_split(tmp_path):
    d, old = tmp_path / "kit_statics", tmp_path / "kit_statics.json"
    T.write({"P:1": row("thorn", "Wall")}, d)
    old.write_text(json.dumps({"P:1": row("thorn", "Wall"), "P:9": row("ysan", "Hut")}))
    assert T.split(old, d) == 2 and not old.exists() and set(T.read(d)) == {"P:1", "P:9"}


def test_ours_is_whole_and_no_old_file_stands_beside_it():
    assert len(T.read()) > 4000 and not T.FOLDER.with_suffix(".json").exists()
    assert all(v["namespace"] == f.stem for f in T.files() for v in json.loads(f.read_text()).values())
