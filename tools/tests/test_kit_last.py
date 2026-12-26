"""An export taken in again: only what the kit changed since its last export is applied, and what we changed since stands."""
import json

import pytest

from tools.places import built, kit_last
from tools.places.kit_intake import pose_key


def _kit(i, x, base="b", **k):
    r = {"id": i, "base": base, "pos": [x, 0, 0], "rot": [0, 0, 0], "scale": 1, **k}
    return {**r, "kit": {"id": f"k/{i}", "pose": pose_key(r)}}


def _rows(tmp, there, new, take=()):
    rows, n = kit_last.rows("town", "exterior", there, new, take, tmp / "newworld/places")
    return {r["id"]: r for r in rows}, n


def test_the_same_export_again_changes_nothing(tmp_path):
    new = [_kit("a", 0), _kit("b", 500), _kit("c", 900)]
    there, _ = _rows(tmp_path, [], new)
    assert list(there.values()) == new
    there["a"] = {**there["a"], "pos": [40, 0, 0]}          # moved by a hand
    del there["b"]                                          # taken out by a hand
    there["ours"] = {"id": "ours", "base": "sign", "pos": [1, 1, 1]}
    got, n = _rows(tmp_path, list(there.values()), new)
    assert got == there and n == {"changed": 0, "added": 0, "gone": 0, "clash": []}


def test_what_the_kit_changed_is_applied_and_what_we_changed_stands(tmp_path):
    there, _ = _rows(tmp_path, [], [_kit(i, 1000 * k) for k, i in enumerate("abcdefg")])
    there["b"] = {**there["b"], "pos": [9, 9, 9]}
    there["c"] = {**there["c"], "door": {"to_space": "Home"}, "lock": {"level": "Novice"}, "flags": ["persistent"]}
    there["e"] = {**there["e"], "pos": [8, 8, 8]}
    del there["f"]
    new = [_kit("a", 5), _kit("b", 1005), _kit("c", 2005), _kit("f", 5005), _kit("g", 6000), _kit("h", 7000)]          # d and e are gone, f and b moved, h is new
    got, n = _rows(tmp_path, list(there.values()), new)
    assert set(got) == {"a", "b", "c", "e", "g", "h"} and got["a"]["pos"][0] == 5 and got["b"]["pos"] == [9, 9, 9]
    assert got["c"]["pos"][0] == 2005 and got["c"]["door"] and got["c"]["lock"] and got["c"]["flags"] == ["persistent"]
    assert sorted(i for i, _ in n["clash"]) == ["b", "e", "f"] and (n["changed"], n["added"], n["gone"]) == (3, 1, 1)
    again, n = _rows(tmp_path, list(got.values()), new)
    assert again == got and not n["clash"]                  # told once; what stands is what was settled


def test_a_clash_is_the_kits_where_it_is_asked_for(tmp_path):
    there, _ = _rows(tmp_path, [], [_kit("a", 0), _kit("b", 500)])
    there["a"] = {**there["a"], "pos": [40, 0, 0]}
    got, n = _rows(tmp_path, list(there.values()), [_kit("a", 7), _kit("b", 500)], take=("a",))
    assert got["a"]["pos"] == [7, 0, 0] and not n["clash"]


def test_a_piece_the_kit_and_we_both_moved_stands_once(tmp_path):
    """A room's piece takes its id from where it stands, so one the kit moved comes as a new one."""
    piece = lambda i, x: {"id": i, "base": "wall", "pos": [x, 0, 0], "rot": [0, 0, 0], "scale": 1, "kit": {"room": "R"}}      # noqa: E731
    there, _ = _rows(tmp_path, [], [piece("at0", 0)])
    there["at0"]["pos"] = [30, 0, 0]
    got, n = _rows(tmp_path, list(there.values()), [piece("at10", 10)])
    assert set(got) == {"at0"} and len(n["clash"]) == 2


def test_a_place_with_no_last_export_on_record_is_read_by_its_saved_edits(tmp_path):
    moved = {**_kit("m", 0), "pos": [50, 0, 0]}
    there = [_kit("d", 0, door={"to_space": "Home"}, flags=["persistent"], key={"name": "Store Key"}), moved, _kit("gone", 1), {"id": "ours", "base": "sign", "pos": [1, 1, 1]},
             {"id": "LAY2", "layout": "R", "kit": {"plant": "foot1"}}, {"id": "w", "kit": {"room": "R"}, "base": "B", "pos": [0, 0, 0], "emittance": "E"}]
    edits = tmp_path / "newworld/places/town/agent-edits"
    edits.mkdir(parents=True)
    (edits / "a.json").write_text(json.dumps({"ops": [{"op": "ref.remove", "id": "out"}, {"op": "ref.set", "id": "m"}]}))
    new = [_kit("d", 9), _kit("m", 7), _kit("new", 3), _kit("out", 4), {"id": "w", "kit": {"room": "R"}, "base": "C", "pos": [0, 0, 5]}]
    got, n = _rows(tmp_path, there, new)
    assert set(got) == {"d", "m", "new", "ours", "LAY2", "w"} and n["gone"] == 1 and [i for i, _ in n["clash"]] == ["m"]
    assert got["d"]["pos"][0] == 9 and got["d"]["door"] and got["d"]["key"] and got["d"]["flags"] == ["persistent"]
    assert got["w"]["pos"] == [0, 0, 5] and "emittance" not in got["w"]


def test_only_the_models_the_kit_changed_are_taken(tmp_path, monkeypatch):
    monkeypatch.setattr(built, "derived", lambda: tmp_path / "derived")
    data, ours, places = tmp_path / "x/Data", tmp_path / "derived/argonia-town/meshes", tmp_path / "newworld/places"

    def export(**files):
        for n, b in files.items():
            (data / "meshes").mkdir(parents=True, exist_ok=True)
            (data / "meshes" / f"{n}.nif").write_bytes(b)

    def take(**k):
        f = kit_last.Files("town", tmp_path / "derived", places)
        f.take(data, **k)
        return f
    export(A=b"a", B=b"b", C=b"c")
    f = take()
    (ours / "A.nif").write_bytes(b"a, cut")                 # what the way in does to it
    f.settle("first")
    assert built.model_record("argonia-town", places)["models"]["meshes/A.nif"] == built.sha(b"a, cut")
    assert take().copied == [] and (ours / "A.nif").read_bytes() == b"a, cut"
    (ours / "B.nif").write_bytes(b"b, by hand")
    export(A=b"a2", B=b"b2")
    f = take()
    assert f.copied == ["meshes/A.nif"] and f.clash == ["meshes/B.nif"] and (ours / "B.nif").read_bytes() == b"b, by hand"
    f.settle("second")
    assert take(named=("B",)).copied == ["meshes/B.nif"] and (ours / "B.nif").read_bytes() == b"b2"
    (tmp_path / "newworld/built/exports/files-town.json").unlink()          # a kit taken in before these were kept
    export(A=b"a3")
    f = take()
    assert f.untold == ["meshes/A.nif"] and not f.copied and "--take" in f.told()
    assert take(whole=True).copied == ["meshes/A.nif"]


def test_a_place_that_takes_its_kits_changes_alone_refuses_a_whole_export(tmp_path, monkeypatch):
    from tools.places import kit_intake
    monkeypatch.setattr(kit_intake, "ROOT", tmp_path)
    d = tmp_path / "newworld/places/town/spaces/exterior"
    d.mkdir(parents=True)
    was = json.dumps({**_kit("a", 0), "kit": {"id": "gideon/changed/Wall/1/2/3"}}) + "\n"
    (d / "refs.jsonl").write_text(was)
    with pytest.raises(SystemExit, match="kit_intake changed"):
        kit_intake.space_taken("town", "exterior", [_kit("b", 0)], None)
    assert (d / "refs.jsonl").read_text() == was
