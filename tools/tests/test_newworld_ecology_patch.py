import json

from tools.newworld.ecology import patch as E


def _base(tmp):
    b = tmp / "base"
    (b / "critters").mkdir(parents=True)
    (b / "harvest").mkdir()
    rows = [
        {"actor": "A.esp:Croc@D2", "cell": [0, 0], "fid": "F00001", "id": "0,0/croc/0", "x": 1.0},
        {"actor": "A.esp:Wolf@D2", "cell": [0, 0], "fid": "F00002", "id": "0,0/wolf/0", "x": 2.0},
        {"actor": "A.esp:Croc@D3", "cell": [1, 0], "fid": "F00003", "id": "1,0/croc/0", "x": 3.0},
        {"actor": "A.esp:Deer@D2", "cell": [1, 0], "fid": "F00004", "id": "1,0/deer/0", "x": 4.0},
    ]
    (b / "cy+000.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    (b / "critters/cy+000.jsonl").write_text(json.dumps({"base": "S", "cell": [0, 0], "fid": "F00009", "id": "c"}) + "\n")
    acts = [{"name": n, "src": n.split("@")[0], "band": n.split("@")[1], "size": "predator", "level": 10,
             "edid_suffix": n.split("@")[1], "damage_bonus": 0} for n in ("A.esp:Croc@D2", "A.esp:Wolf@D2", "A.esp:Croc@D3", "A.esp:Deer@D2")]
    (b / "actors.json").write_text(json.dumps({"build_id": 1, "actors": acts}, indent=1))
    (b / "manifest.json").write_text(json.dumps({"build_id": 1, "refs": 4}))
    return b


def _shard(p):
    return [json.loads(ln) for ln in p.read_text().splitlines() if ln]


def test_no_rows_is_the_base_byte_for_byte(tmp_path):
    b = _base(tmp_path)
    pat = tmp_path / "p.jsonl"
    pat.write_text("")
    E.apply(b, tmp_path / "out", pat, log=lambda *_: None)
    for f in b.rglob("*"):
        if f.is_file():
            assert (tmp_path / "out" / f.relative_to(b)).read_bytes() == f.read_bytes()
    assert E.check(b, tmp_path / "out", pat, log=lambda *_: None) == 0


def test_swap_and_remove_touch_only_their_refs_and_keep_form_ids(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "_bonus", lambda src, a: 7)
    b = _base(tmp_path)
    pat = tmp_path / "p.jsonl"
    pat.write_text(json.dumps({"op": "swap", "from": "A.esp:Croc", "to": "B.esp:RealCroc", "why": "w", "by": "t"}) + "\n"
                   + json.dumps({"op": "remove", "base": "A.esp:Wolf", "why": "w", "by": "t"}) + "\n")
    out = tmp_path / "out"
    E.apply(b, out, pat, log=lambda *_: None)
    got = {r["id"]: r for r in _shard(out / "cy+000.jsonl")}
    base = {r["id"]: r for r in _shard(b / "cy+000.jsonl")}
    assert "0,0/wolf/0" not in got
    assert got["0,0/croc/0"]["actor"] == "B.esp:RealCroc@D2" and got["1,0/croc/0"]["actor"] == "B.esp:RealCroc@D3"
    for k in got:
        assert {f: v for f, v in got[k].items() if f != "actor"} == {f: v for f, v in base[k].items() if f != "actor"}
    assert got["1,0/deer/0"] == base["1,0/deer/0"]
    acts = {a["name"]: a for a in json.loads((out / "actors.json").read_text())["actors"]}
    assert "A.esp:Croc@D2" not in acts and "A.esp:Wolf@D2" not in acts
    assert acts["B.esp:RealCroc@D2"]["src"] == "B.esp:RealCroc" and acts["B.esp:RealCroc@D2"]["damage_bonus"] == 7
    assert (out / "critters/cy+000.jsonl").read_bytes() == (b / "critters/cy+000.jsonl").read_bytes()
    assert E.check(b, out, pat, log=lambda *_: None) == 0


def test_a_cell_limited_row_leaves_other_cells_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "_bonus", lambda src, a: 0)
    b = _base(tmp_path)
    pat = tmp_path / "p.jsonl"
    pat.write_text(json.dumps({"op": "swap", "from": "A.esp:Croc", "to": "B.esp:RealCroc", "cells": [[1, 0]],
                               "why": "w", "by": "t"}) + "\n")
    out = tmp_path / "out"
    E.apply(b, out, pat, log=lambda *_: None)
    got = {r["id"]: r for r in _shard(out / "cy+000.jsonl")}
    assert got["0,0/croc/0"]["actor"] == "A.esp:Croc@D2"
    assert got["1,0/croc/0"]["actor"] == "B.esp:RealCroc@D3"
    assert E.check(b, out, pat, log=lambda *_: None) == 0


def test_check_fails_a_row_no_patch_touches_that_changed(tmp_path):
    b = _base(tmp_path)
    pat = tmp_path / "p.jsonl"
    pat.write_text("")
    out = tmp_path / "out"
    E.apply(b, out, pat, log=lambda *_: None)
    f = out / "cy+000.jsonl"
    f.write_text(f.read_text().replace('"x": 4.0', '"x": 5.0'))
    assert E.check(b, out, pat, log=lambda *_: None) == 1


def test_a_swap_onto_a_record_already_an_actor_at_another_level_gets_its_own_actor(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "_bonus", lambda src, a: 0)
    b = _base(tmp_path)
    doc = json.loads((b / "actors.json").read_text())
    doc["actors"].append({"name": "B.esp:RealCroc@D2", "src": "B.esp:RealCroc", "band": "D2", "size": "giant", "level": 30,
                          "edid_suffix": "D2", "damage_bonus": 0, "hostile": True})
    for a in doc["actors"]:
        a.setdefault("hostile", True)
    (b / "actors.json").write_text(json.dumps(doc))
    pat = tmp_path / "p.jsonl"
    pat.write_text(json.dumps({"op": "swap", "from": "A.esp:Croc", "to": "B.esp:RealCroc", "why": "w", "by": "t"}) + "\n")
    out = tmp_path / "out"
    E.apply(b, out, pat, log=lambda *_: None)
    got = {r["id"]: r for r in _shard(out / "cy+000.jsonl")}
    acts = {a["name"]: a for a in json.loads((out / "actors.json").read_text())["actors"]}
    assert got["0,0/croc/0"]["actor"] == "B.esp:RealCroc@D2/predator"
    assert acts["B.esp:RealCroc@D2/predator"]["level"] == 10
