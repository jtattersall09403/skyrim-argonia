import json

import pytest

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


def test_landing_rings_each_listed_spawner_and_leaves_the_rest(tmp_path):
    b = _base(tmp_path)
    (b / "critters/cy+000.jsonl").write_text(
        json.dumps({"base": "Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly", "cell": [0, 0], "fid": "F00009",
                    "id": "c/torch", "x": 100.0, "y": 100.0, "z": 50.0, "region": "r"}) + "\n"
        + json.dumps({"base": "S", "cell": [0, 0], "fid": "F0000A", "id": "c/other", "x": 1.0, "y": 1.0, "z": 0.0}) + "\n")
    pat = tmp_path / "p.jsonl"
    pat.write_text(json.dumps({"op": "landing", "marker": "Skyrim.esm:CritterLandingMarker_Small",
                               "spawners": ["Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly"], "per": 3,
                               "ring": [150, 600], "lift": 40, "why": "w", "by": "t"}) + "\n")
    out = tmp_path / "out"
    E.apply(b, out, pat, log=lambda *_: None)
    got = _shard(out / "landing/cy+000.jsonl")
    assert len(got) == 3 and {g["base"] for g in got} == {"Skyrim.esm:CritterLandingMarker_Small"}
    for g in got:
        d = ((g["x"] - 100) ** 2 + (g["y"] - 100) ** 2) ** 0.5
        assert 149 <= d <= 601 and g["z"] == 90.0     # inside the 1000 units a torchbug looks for a plant
    assert len({g["fid"] for g in got} | {"F00001", "F00002", "F00003", "F00004", "F00009", "F0000A"}) == 9
    assert (out / "critters/cy+000.jsonl").read_bytes() == (b / "critters/cy+000.jsonl").read_bytes()
    assert E.check(b, out, pat, log=lambda *_: None) == 0


def test_landing_markers_stand_on_the_ground_at_their_own_spot(tmp_path):
    b = _base(tmp_path)
    (b / "critters/cy+000.jsonl").write_text(
        json.dumps({"base": "Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly", "cell": [0, 0], "fid": "F00009",
                    "id": "c/torch", "x": 100.0, "y": 100.0, "z": 50.0, "region": "r"}) + "\n")
    pat = tmp_path / "p.jsonl"
    pat.write_text(json.dumps({"op": "landing", "marker": "M", "spawners": ["Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly"],
                               "per": 4, "ring": [150, 600], "lift": 40, "why": "w", "by": "t"}) + "\n")
    bank = lambda x, y: x - 100.0        # a bank rising east: a spot 600 units east is 600 above the spawner's ground
    out = tmp_path / "out"
    E.apply(b, out, pat, log=lambda *_: None, ground=bank)
    for g in _shard(out / "landing/cy+000.jsonl"):
        assert g["z"] == round(max(bank(g["x"], g["y"]), 0.0) + 40, 1)
    assert E.check(b, out, pat, log=lambda *_: None, ground=bank) == 0
    E.apply(b, out, pat, log=lambda *_: None)                  # set from the spawner's height: buried up the bank
    assert E.check(b, out, pat, log=lambda *_: None, ground=bank) == 1


def test_a_swarm_grows_each_spot_within_the_leash_and_keeps_the_base():
    """Two torchbug spawners of a spot become four, every added one 3 to 14 m from the first and never on top of it."""
    import json
    from tools.newworld.ecology import swarm
    first = {"base": "Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly", "cell": [0, 0], "fid": "F00001", "fn": "insects",
             "hab": "marsh", "id": "0,0/critter/torchbug/0", "kind": "torchbug", "region": "r", "row_time": "night",
             "rz": 0.0, "time": "night", "why": "still", "x": 2000.0, "y": 2000.0, "z": 16.0}
    second = dict(first, id="0,0/critter/torchbug/1", fid="F00002", x=2100.0)

    class G:
        def at(self, x, y):
            return "land"
        height = staticmethod(lambda x, y: 0.0)
    rows = [first, second]
    shards = {"critters/cy+000.jsonl": [json.dumps(o, sort_keys=True) for o in rows]}
    orig = swarm.Ground
    swarm.Ground = lambda plugin, ground=None: G()
    try:
        n = swarm.grow(shards, {"per": 4, "hist": 5, "ring": [3, 14], "cap": 12}, {"F00001", "F00002"}, None, log=lambda *a: None)
    finally:
        swarm.Ground = orig
    got = [json.loads(ln) for ln in shards["critters/cy+000.jsonl"]]
    assert n["added"] == 2 and got[:2] == rows
    for o in got[2:]:
        d = ((o["x"] - 2000) ** 2 + (o["y"] - 2000) ** 2) ** 0.5 / 70
        assert 3 <= d <= 14.01 and o["why"] == "swarm" and o["spot"] == first["id"] and o["spot_why"] == "still"


def test_a_creature_more_than_a_body_under_the_ground_fails_the_check(tmp_path):
    """2026-12-10: a thickened meganeura stood at z 60 where the ground was 281 (a point off its sample's level)."""
    b = _base(tmp_path)
    rows = [json.loads(ln) for ln in (b / "cy+000.jsonl").read_text().splitlines()]
    for r in rows:
        r.update(y=0.0, z=0.0)
    (b / "cy+000.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    pat = tmp_path / "p.jsonl"
    pat.write_text("")
    out = tmp_path / "out"
    E.apply(b, out, pat, log=lambda *_: None)
    assert E.check(b, out, pat, log=lambda *_: None, ground=lambda x, y: 50.0) == 0
    assert E.check(b, out, pat, log=lambda *_: None, ground=lambda x, y: 250.0) == 1


def test_behave_lays_the_kinds_shown_name_over_the_base(monkeypatch, tmp_path):
    """A kind renamed after the base: the patch stage gives its band copies the bindings row's shown name."""
    import json as _j
    from tools.newworld.ecology import patch as P, place as _P
    (tmp_path / "bindings.json").write_text(_j.dumps({"kinds": {"trike": {"shown_name": "Spike Lizard"}, "frog": {}}}))
    monkeypatch.setattr(_P, "SRC", tmp_path)
    acts = {"a": {"name": "a", "kind": "trike"}, "b": {"name": "b", "kind": "frog", "shown": "Old"}}
    P.behave(acts)
    assert acts["a"]["shown"] == "Spike Lizard" and "shown" not in acts["b"]


def test_a_thing_that_stands_keeps_its_form_id_and_a_new_one_never_takes_a_given_id():
    from tools.newworld.ecology import patch as EP
    ln = lambda i, f, x: json.dumps({"id": i, "fid": f, "x": x, "y": 0.0, "cell": [0, 0]}, sort_keys=True)
    shards = {"cy+000.jsonl": [ln("a", "F00002", 10.0), ln("b", "F00001", 20.0), ln("c", "F00003", 30.0)]}
    prior = {"|a": "F00001", "|gone": "F00003"}
    n = EP.stabilize(shards, prior)
    got = {json.loads(x)["id"]: json.loads(x)["fid"] for x in shards["cy+000.jsonl"]}
    assert got["a"] == "F00001"                      # stands: its id as before
    assert got["b"] not in ("F00001", "F00003")      # new: never an id a thing had
    assert got["c"] not in ("F00001", "F00003") and len(set(got.values())) == 3
    assert n["kept as before"] == 1


def test_the_first_ledger_is_seeded_from_the_world_file_by_spot():
    from tools.newworld.ecology import patch as EP
    shards = {"cy+000.jsonl": [json.dumps({"id": "t", "fid": "F0BE70", "x": 49174.2, "y": -5479.6, "cell": [12, -2]})]}
    EP.stabilize(shards, {}, {(49174, -5480): "F0BE71"})
    assert json.loads(shards["cy+000.jsonl"][0])["fid"] == "F0BE71"


def test_a_moved_thing_keeps_its_id_and_a_new_one_at_its_old_spot_gets_a_new_one(tmp_path):
    from tools.newworld.ecology import patch as EP
    out = tmp_path / "ecology"
    out.mkdir()
    (out / "cy+000.jsonl").write_text(json.dumps({"id": "old", "fid": "F00010", "x": 5.0, "y": 5.0, "cell": [0, 0]}) + "\n")
    prior = EP.last_output(out)
    shards = {"cy+000.jsonl": [json.dumps({"id": "old", "fid": "F00011", "x": 900.0, "y": 5.0, "cell": [0, 0]}),
                               json.dumps({"id": "new", "fid": "F00010", "x": 5.0, "y": 5.0, "cell": [0, 0]})]}
    EP.stabilize(shards, prior)
    got = {json.loads(x)["id"]: json.loads(x)["fid"] for x in shards["cy+000.jsonl"]}
    assert got["old"] == "F00010" and got["new"] not in ("F00010",)


def test_a_window_run_only_when_only_a_places_reads_moved(tmp_path, monkeypatch):
    from tools.newworld.ecology import patch as EP
    (tmp_path / "manifest.json").write_text(json.dumps({"places": {"a": "1"}}))
    monkeypatch.delenv("NW_STAGE_CHANGED", raising=False)
    assert EP.window_of(tmp_path, {"a": "2"}) is None
    monkeypatch.setenv("NW_STAGE_CHANGED", json.dumps(["src:tools/newworld/ecology/patch.py"]))
    assert EP.window_of(tmp_path, {"a": "2"}) is None


def test_the_window_merge_keeps_every_line_outside_and_the_bases_order():
    from tools.newworld.ecology import patch as EP
    ln = lambda i, c, v="": json.dumps({"id": i, "cell": c, "v": v}, sort_keys=True)
    old = {"cy+000.jsonl": [ln("out1", [50, 0]), ln("in1", [0, 0], "old"), ln("out2", [60, 0])]}
    got = {"shards": {"cy+000.jsonl": [ln("out1", [50, 0], "rerun"), ln("in1", [0, 0], "new"), ln("out2", [60, 0]),
                                       ln("far", [70, 0])]}, "actors": {}}
    m = EP.merged(old, [], got, {(0, 0)})["shards"]["cy+000.jsonl"]
    assert m == [ln("out1", [50, 0]), ln("in1", [0, 0], "new"), ln("out2", [60, 0])]


def test_new_rows_of_single_things_are_laid_over_what_stands(tmp_path, monkeypatch):
    """`lane --over`, and an edit, share nothing out: new remove rows just before the foes rows and new swap rows after the
    last, and only the creatures they speak of change; a row that takes nothing stops it."""
    from tools.newworld.ecology import patch as EP
    monkeypatch.setattr(EP, "_bonus", lambda src, a: 0)
    swap = {"op": "swap", "from": "A.esm:x", "to": "A.esm:y", "why": "w", "by": "b"}
    foes = {"op": "foes", "why": "w", "by": "b"}
    gone = {"op": "remove", "base": "A.esm:Frog", "cells": [[1, 2]], "why": "w", "by": "b"}
    dog = {"op": "swap", "from": "A.esm:Serpent", "to": "A.esm:Dog", "kind": "dog", "cells": [[1, 2]], "why": "w", "by": "b"}
    was = [swap, foes]
    monkeypatch.setattr(EP, "rows", lambda path=None: [swap, gone, foes, dog])
    new = EP.rows_over(was)
    assert new == [gone, dog]
    actor = lambda n, k, lv, size: {"name": n, "src": n.split("@")[0], "kind": k, "band": n.split("@")[1], "level": lv, "size": size,
                                    "hostile": k != "frog", "edid_suffix": "s", "damage_bonus": 0, "stood": 1}
    (tmp_path / "actors.json").write_text(json.dumps({"actors": [
        actor("A.esm:Frog@D1", "frog", 1, "small"), actor("A.esm:Serpent@D1", "snake", 9, "giant"), actor("A.esm:Dog@D1", "dog", 1, "small")]}))
    lines = [json.dumps({"id": i, "actor": a, "cell": c, "fid": i, "kind": k, "size": z}, sort_keys=True) for i, a, c, k, z in
             (("1", "A.esm:Frog@D1", [1, 2], "frog", "small"), ("2", "A.esm:Frog@D1", [1, 3], "frog", "small"),
              ("3", "A.esm:Serpent@D1", [1, 2], "snake", "giant"), ("4", "A.esm:Serpent@D1", [1, 3], "snake", "giant"))]
    (tmp_path / "cy+002.jsonl").write_text("\n".join(lines) + "\n")
    assert EP.lay_over(tmp_path, new, lambda *a: None) == {"rows": 2, "swapped": 1, "removed": 1, "placed": 0}
    got = (tmp_path / "cy+002.jsonl").read_text().splitlines()
    assert [got[0], got[2]] == [lines[1], lines[3]]
    assert json.loads(got[1]) == dict(json.loads(lines[2]), actor="A.esm:Dog@D1", kind="dog", size="small")
    with pytest.raises(SystemExit, match="takes nothing"):
        EP.lay_over(tmp_path, new, lambda *a: None)
    monkeypatch.setattr(EP, "rows", lambda path=None: [swap, foes, gone, dog])     # what the foes rows laid is taken out after them
    assert EP.rows_over(was) == [gone, dog]
    for bad in ([gone, swap, foes], [swap, dog, foes], [swap, dict(gone, op="replace"), foes], [swap, foes]):
        monkeypatch.setattr(EP, "rows", lambda path=None, bad=bad: bad)
        with pytest.raises(SystemExit):
            EP.rows_over(was)


def test_an_edit_of_single_things_lays_no_cell_again(tmp_path, monkeypatch):
    from tools.newworld import edited
    from tools.newworld.ecology import patch as EP
    monkeypatch.setattr(EP, "PLUGIN", tmp_path / "plugin")
    (tmp_path / edited.LAID_CREATURES).parent.mkdir(parents=True)
    old = {"op": "foes", "why": "w", "by": "b"}
    new = {"op": "swap", "from": "A:x", "to": "A:y", "why": "w", "by": "b"}
    (tmp_path / edited.LAID_CREATURES).write_text(json.dumps(old) + "\n")
    monkeypatch.setattr(edited, "cells", lambda ring=0: None)
    assert EP.over_standing([old, new]) is None
    monkeypatch.setattr(edited, "cells", lambda ring=0: frozenset({(0, 0)}))
    assert EP.over_standing([old, new]) == [new]
    assert EP.over_standing([old, new, dict(old, mode="spacing")]) is None
    # a row the world holds is known again when the patch has filled its cells in
    from tools.newworld.world import relief_read
    monkeypatch.setattr(relief_read, "cells", lambda _p: [(3, 4)])
    relief = {"op": "replace", "cells": "relief", "why": "w", "by": "b"}
    (tmp_path / edited.LAID_CREATURES).write_text("".join(json.dumps(r) + "\n" for r in (old, relief)))
    assert EP.over_standing([old, EP.filled(relief), new]) == [new]


def test_a_remove_row_takes_a_critter_spawner_with_its_landing_markers_and_an_idle_row_is_named(tmp_path, monkeypatch):
    """2026-12-23: a remove row of a mudskipper spawner took nothing and said "0 creatures" without failing."""
    b = _base(tmp_path)
    (b / "critters/cy+000.jsonl").write_text("".join(json.dumps(
        {"base": s, "cell": [i, 0], "fid": f"F0010{i}", "id": f"c{i}", "x": i * 4096.0, "y": 0.0, "z": 0.0}) + "\n"
        for i, s in enumerate(("A.esp:Bug", "A.esp:Bug", "A.esp:Fish"))))
    land = {"op": "landing", "marker": "M", "spawners": ["A.esp:Bug"], "per": 2, "why": "w", "by": "t"}
    gone = {"op": "remove", "base": "A.esp:Bug", "cells": [[0, 0]], "why": "w", "by": "t"}
    idle = {"op": "remove", "base": "A.esp:Fish", "cells": [[0, 0]], "why": "w", "by": "t"}
    got = E.patch(b, [land, gone, idle], log=lambda *_: None)
    ids = {json.loads(ln)["id"] for ls in got["shards"].values() for ln in ls if ln}
    assert "c0" not in ids and {"c1", "c2", "c1/landing/0", "c1/landing/1"} <= ids and not any(i.startswith("c0/") for i in ids)
    assert E.idle_rows([land, gone, idle], [land], got["tally"]) == [idle]
    assert E.idle_rows([land, gone, idle], [land, idle], got["tally"]) == []


def test_a_new_remove_row_above_a_sharing_row_is_refused():
    share, foes = {"op": "thicken"}, {"op": "foes"}
    old, new = {"op": "remove", "base": "A.esp:Old"}, {"op": "remove", "base": "A.esp:New"}
    assert E.early_rows([old, new, share, foes], [old, share, foes]) == [new]      # 2026-12-23: moved 280 creatures far off
    assert E.early_rows([old, share, new, foes], [old, share, foes]) == []


def test_thicken_reads_only_the_remove_rows_above_it(tmp_path, monkeypatch):
    from tools.newworld.ecology import thicken
    seen = []
    monkeypatch.setattr(thicken, "lay", lambda shards, actors, taken, out, log, removed: seen.append(removed) or {})
    one = lambda base: {"op": "remove", "base": base, "cells": [[0, 0]], "why": "w", "by": "t"}  # noqa: E731
    E.patch(_base(tmp_path), [one("A.esp:Above"), {"op": "thicken", "why": "w", "by": "t"}, one("A.esp:Below")], log=lambda *_: None)
    assert seen == [[("A.esp:Above", {(0, 0)})]]


def test_a_place_held_since_the_creatures_were_laid_moves_no_sharing_rows_ground(tmp_path, monkeypatch):
    """2026-12-23: the held rows of Gideon and Castle Giovesse opened 2,656 cells of walked country."""
    from tools.newworld.ecology import place as P
    doc = {"country_laid": ["old"], "places": {"old": {"cells": [[0, 0]]}, "new": {"cells": [[9, 9]]}}}
    monkeypatch.setattr(P, "HELD", tmp_path / "held.json")
    monkeypatch.setattr(P, "SHARDS", tmp_path)
    monkeypatch.setattr(P, "landings", lambda out: {})
    P.HELD.write_text(json.dumps(doc))
    assert P.held_cells(tmp_path) == {(0, 0), (9, 9)} and P.held_cells(tmp_path, laid=True) == {(0, 0)}
    assert set(P.place_clear(tmp_path)[2]) == {"old", "new"} and set(P.place_clear(tmp_path, laid=True)[2]) == {"old"}


def test_mains_rows_are_read_as_this_trees_are(monkeypatch):
    """2026-12-23: main's row of the relief layer's cells was read unfilled, so no new remove row could be proved alone."""
    import subprocess
    text = E.PATCHES.read_text(encoding="utf-8")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, text, ""))
    assert E.main_rows() == E.rows()


def test_a_place_row_sets_its_creatures_over_what_stands(tmp_path, monkeypatch):
    """Each spot gets one hostile of its cell's band with an id of its own, which the ledger gives it again; every other line stays;
    a spot the placer's test fails, or one over the cell's cap, stops the row."""
    from tools.newworld.ecology import patch as EP, place as P, toughness
    eco = tmp_path / "ecology"
    eco.mkdir()
    line = json.dumps({"id": "old", "actor": "A.esm:Fish@D4", "cell": [1, -2], "fid": "F00001", "kind": "fish", "size": "small"}, sort_keys=True)
    (eco / "cy-002.jsonl").write_text(line + "\n")
    (eco / "actors.json").write_text(json.dumps({"actors": [{"name": "A.esm:Fish@D4", "src": "A.esm:Fish", "kind": "fish", "band": "D4",
                                                              "level": 1, "size": "small", "hostile": True}]}))

    class Judge:
        foe = {"D4": 35}
        cells = {(0, -1): {"danger_band_id": "D4", "region_id": "lake"}}
        wrong: list = []

        def __init__(self, root):
            assert root == tmp_path

        def __call__(self, o, acts):
            assert o["hostile"] and acts[o["actor"]]["band"] == "D4"
            return self.wrong
    monkeypatch.setattr(P, "RowJudge", Judge)
    monkeypatch.setattr(P, "jsonl", lambda name: [{"id": "lake"}])
    monkeypatch.setattr(toughness, "load", dict)
    monkeypatch.setattr(toughness, "bonus", lambda *a: 3)
    monkeypatch.setattr(EP, "FIDS", tmp_path / "none.json")
    spot = {"id": "a", "x": 4200.0, "y": -8000.0, "z": -300.0, "rz": 1.0}
    row = {"op": "place", "id": "row", "base": "A.esm:Croc", "kind": "crocodile", "size": "predator", "at": [spot, dict(spot, id="b", x=4700.0)],
           "why": "w", "by": "b"}
    assert EP.lay_over(eco, [row], lambda *a: None)["placed"] == 2
    got = (eco / "cy-002.jsonl").read_text().splitlines()
    assert got[0] == line and [json.loads(x)["id"] for x in got[1:]] == ["set/row/a", "set/row/b"]
    fids = [json.loads(x)["fid"] for x in got[1:]]
    led = json.loads((tmp_path / "ecology-fids.json").read_text()) if (tmp_path / "ecology-fids.json").exists() else json.loads((tmp_path / "none.json").read_text())
    assert [led["|set/row/a"], led["|set/row/b"]] == fids and len({*fids, "F00001"}) == 3
    with pytest.raises(SystemExit, match="takes nothing"):      # there already
        EP.lay_over(eco, [row], lambda *a: None)
    (eco / "cy-002.jsonl").write_text(line + "\n")
    EP.lay_over(eco, [row], lambda *a: None)
    assert [json.loads(x)["fid"] for x in (eco / "cy-002.jsonl").read_text().splitlines()[1:]] == fids
    monkeypatch.setattr(Judge, "wrong", ["on land"])
    with pytest.raises(SystemExit, match="on land"):
        EP.lay_over(eco, [dict(row, id="other")], lambda *a: None)
    monkeypatch.setattr(Judge, "wrong", [])
    with pytest.raises(SystemExit, match="more than"):
        EP.lay_over(eco, [dict(row, id="many", at=[dict(spot, id=str(i), x=4200.0 + i) for i in range(20)])], lambda *a: None)
