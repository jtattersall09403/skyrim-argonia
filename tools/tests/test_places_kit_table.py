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


def test_a_changed_piece_stales_the_plan_of_the_place_it_stands_in_and_no_other(tmp_path, monkeypatch):
    """The plan's key left the kit rows out, so Highwater's plan made without them stood (2026-12-25)."""
    from tools.places import build
    a, b, c = (f"ArgoniaOwn.esp:0F000{i}" for i in (1, 2, 3))
    d = tmp_path / "kit_statics"
    table = {k: {**row(ns, kit), "model": f"{kit}.nif"} for k, ns, kit in ((a, "thorn", "Wall"), (b, "ysan", "Hut"), (c, "ysan", "Pier"))}
    T.write(table, d)
    for name, base in (("thorn", a), ("ysan", b), ("camp", "Skyrim.esm:000001")):
        s = tmp_path / name / "spaces" / "exterior"
        s.mkdir(parents=True)
        (s / "refs.jsonl").write_text(json.dumps({"id": name, "base": base}) + "\n")
    used = T.used
    monkeypatch.setattr(T, "used", lambda place, path=d: used(place, path))
    key = lambda: {n: build.place_key(tmp_path / n, "world") for n in ("thorn", "ysan", "camp")}
    was = key()
    T.write({**table, c: {**table[c], "model": "PierB.nif"}}, d)      # a piece of ysan's kit that stands nowhere in it
    assert key() == was
    T.write({**table, b: {**table[b], "model": "HutB.nif"}}, d)
    now = key()
    assert {n for n in was if was[n] != now[n]} == {"ysan"}
    assert "kit pieces" in build.key_parts(tmp_path / "ysan", "world") and "kit pieces" not in build.key_parts(tmp_path / "camp", "world")


def test_a_kept_mesh_is_made_again_when_a_piece_of_ours_it_stands_on_is_given_another_model(monkeypatch):
    from tools.places import build, own_bases
    k = own_bases.PLUGIN + ":0F0001"
    rows, at = [{"base": k}, {"base": "Skyrim.esm:000001"}], {"model": "a.nif"}
    monkeypatch.setattr(own_bases, "own_rows", lambda: [{"key": k, "edid": "A", "model": at["model"]}] if at else [])
    a = build.own_pieces(rows)
    assert build.own_pieces([{"base": "0F0001:" + own_bases.PLUGIN}]) == a      # as the collision's rows write a base
    at["model"] = "b.nif"
    b = build.own_pieces(rows)
    at.clear()
    assert a != b and build.own_pieces(rows) == [{k: None}]      # and a piece with no row is not one with a row
    assert build.own_pieces(rows[1:]) == []                      # a place with none of ours keeps the key it had
