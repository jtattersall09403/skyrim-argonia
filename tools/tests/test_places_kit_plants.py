"""A kit's plants at the intake (tools/places/kit_plants.py): a held plant for each row, of its kind, height and room."""
import json

import numpy as np
import pytest

from tools.places import kit_plants

FERN = {"id": "f", "kind": "fern", "at": [2.0, 1.0, .5], "tall": .9, "fixture": "PlantPot"}


def test_a_row_becomes_a_held_plant_of_its_height():
    r, = kit_plants.rows([FERN], "p", "Inn")
    k = next(k for k in kit_plants.KINDS["fern"] if k["base"] == r["base"])
    assert r["pos"] == [140.0, 70.0, 35.0] and r["scale"] * k["tall"] == pytest.approx(.9, abs=.01) and r["kind"] == "plant"
    assert kit_plants.rows([FERN], "p", "Inn") == [r]      # the same on every rebuild
    out, = kit_plants.rows([{**FERN, "kind": "tallpalm", "tall": 14.0, "fixture": None, "turn": 1.0, "wide": 11.0}], "p", "exterior")
    assert out["pos"][:2] == [2.0, 1.0] and out["rot"][2] == -1.0 and out["kind"] == "tree"      # Skyrim turns clockwise


def test_a_pot_takes_only_what_stands_in_one_and_a_wall_keeps_its_room():
    pots = {kit_plants.choose({**FERN, "id": str(i), "kind": "shrub", "tall": 1.2})["base"] for i in range(40)}
    open_ground = {kit_plants.choose({"id": str(i), "kind": "shrub", "tall": 1.2})["base"] for i in range(40)}
    assert len(pots) == 1 and len(open_ground) == 3
    assert all(kit_plants.choose({"id": str(i), "kind": "tree", "tall": 6.0, "wide": 3.0})["across"] < 5.4 for i in range(20))


def test_every_height_the_kit_may_ask_has_a_plant():
    ask = {"fern": (.45, 1.3), "leafy": (.65, 2.2), "shrub": (.65, 2.2), "flowering": (.65, 3.4), "palm": (1.0, 2.6), "banana": (4.2, 10.0),
           "slim": (3.6, 11.0), "tree": (3.6, 13.0), "tallpalm": (6.0, 19.0)}      # KINDS in the kit's kits/core/lite/plants.py
    assert set(ask) == set(kit_plants.KINDS)
    for kind, (lo, hi) in ask.items():
        for i in range(21):
            assert kit_plants.choose({"id": "x", "kind": kind, "tall": lo + (hi - lo) * i / 20}), (kind, lo + (hi - lo) * i / 20)


@pytest.mark.parametrize("row, words", [({**FERN, "kind": "rose"}, "no held plant"), ({**FERN, "tall": 4.0}, "4.0 m tall in a pot"),
                                        ({**FERN, "wide": .3}, "within 0.3 m")])
def test_a_plant_it_cannot_find_stops_the_intake(row, words):
    with pytest.raises(SystemExit, match=words):
        kit_plants.rows([row], "p", "Inn")


def test_the_outside_reads_its_file(tmp_path):
    assert kit_plants.outside(tmp_path, "p") == []
    (tmp_path / "plants.json").write_text(json.dumps([{**FERN, "section": "A1"}, {**FERN, "id": "g", "section": "B1"}]))
    assert len(kit_plants.outside(tmp_path, "p")) == 2 and len(kit_plants.outside(tmp_path, "p", ["A"])) == 1


def slab(z, half):
    return np.array([[[-half, -half, z], [half, -half, z], [half, half, z]], [[-half, -half, z], [half, half, z], [-half, half, z]]], float)


@pytest.mark.parametrize("fixture, model, words", [
    (None, None, None), (None, "Paving", "never on paving"), ("PlantPot", "PlantPot", None), ("PlantPot", "Paving", "not in its PlantPot"),
    ("PlantPot", None, "nothing within a hand"), ("built in", "Paving", "no bed's rim"), ("built in", "Bed", None), ("joint", "Paving", None)])
def test_a_plants_foot_is_never_on_paving(monkeypatch, fixture, model, words):
    from tools.places import own_bases
    tris = {"Paving": slab(35, 400), "PlantPot": slab(35, 20), "Bed": np.concatenate([slab(35, 60), slab(0, 400)])}
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: tris.get(m))
    monkeypatch.setattr(own_bases, "KIT_STATICS", {k: {"kit": k, "bounds": [[-400, -400, 0], [400, 400, 35]]} for k in tris})
    row, = kit_plants.rows([{**FERN, "at": [0, 0, .5], "fixture": fixture, "why": "a test"}], "p", "Inn")
    live = [row] + ([{"id": "p.m", "base": model, "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}] if model else [])
    got = kit_plants.footing(live, {k: {"model": k} for k in tris})
    assert not got if words is None else len(got) == 1 and words in got[0]


def test_a_kits_own_soil_is_bare_earth_and_the_flags_beside_it_are_not(monkeypatch):
    from tools.places import own_bases
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: np.concatenate([slab(35, 60), slab(35, 400) + [0, 0, 0]]))
    monkeypatch.setattr("tools.places.look.outline.earth_tris", lambda m: slab(35, 60))
    monkeypatch.setattr(own_bases, "KIT_STATICS", {"Terrace": {"kit": "Terrace", "bounds": [[-400, -400, 0], [400, 400, 35]]}})
    rows = kit_plants.rows([{**FERN, "id": i, "fixture": None, "at": [x, 0, .5]} for i, x in (("in", 0), ("out", 3.0))], "p", "Inn")
    got = kit_plants.footing([*rows, {"id": "p.m", "base": "Terrace", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}], {"Terrace": {"model": "Terrace"}})
    assert len(got) == 1 and rows[1]["id"] in got[0]


def test_a_bush_of_ours_never_grows_out_of_a_road(monkeypatch):
    from tools.places import own_bases
    tris = {"Lane": np.concatenate([slab(35, 200)])}
    monkeypatch.setattr("tools.places.look.outline.model_tris", lambda m, wood=False: tris.get(m))
    monkeypatch.setattr(own_bases, "KIT_STATICS", {"Lane": {"kit": "ARGGidLaneE1S1", "bounds": [[-400, -400, 0], [400, 400, 35]]}})
    road = {"id": "p.l", "base": "Lane", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    bush = [{"id": i, "base": "Skyrim.esm:0B73B8", "kind": "tree", "pos": p} for i, p in
            (("in", [50, 50, 20.0]), ("beside", [250, 0, 20.0]), ("deep", [50, 50, -80.0]))]
    assert [r["id"] for r, _ in kit_plants.paved([road, *bush], {"Lane": {"model": "Lane"}})] == ["in"]


def test_a_joint_says_where_the_record_marks_it():
    with pytest.raises(SystemExit, match="record marks it"):
        kit_plants.rows([{**FERN, "fixture": "joint"}], "p", "exterior")


def test_a_root_tree_that_is_a_hist_is_the_held_hist():
    from tools.places.kit_intake import HELD_HIST
    from tools.places.kit_plants import rows
    p = {"id": "t/1", "kind": "tree", "at": [0, 0, 100], "tall": 12.5, "wide": 8.4, "turn": 0}
    got = rows([p], "tsonac", "exterior", {"t/1"})[0]
    assert got["base"] in HELD_HIST and abs(got["scale"] * HELD_HIST[got["base"]] / 70 - 12.5) < .02
    assert rows([p], "tsonac", "exterior")[0]["base"] not in HELD_HIST


def test_a_plant_too_broad_for_its_way_is_laid_a_little_lower():
    from tools.places.kit_plants import choose
    got = choose({"id": "t/2", "kind": "flowering", "tall": 1.83, "wide": 2.12})
    assert got and got["across"] * got["size"] <= 2.12 * 1.05 + 1e-6 and got["tall"] * got["size"] >= .8 * 1.83
    assert choose({"id": "t/2", "kind": "flowering", "tall": 1.83, "wide": 1.0}) is None


def test_a_root_tree_in_a_narrow_bed_is_the_slimmest_hist():
    from tools.places import kit_plants as P
    assert set(P.HIST_REACH) == set(__import__("tools.places.kit_intake", fromlist=["HELD_HIST"]).HELD_HIST)
    assert P.held_hist(12.5, 8.4)["base"] == "King of the Murkmire.esp:0D72B9"
    assert P.held_hist(12.5)["base"] != "King of the Murkmire.esp:0D72B9"


def test_a_narrow_trough_takes_a_held_plant_grown_a_little_less():
    """17 of the 30 plants of Gideon's street troughs were left out: no held one was as slim as the kit asked."""
    for kind, tall in (("fern", .55), ("leafy", .78), ("flowering", .72)):
        k = kit_plants.choose({"id": "t", "kind": kind, "tall": tall, "wide": .8, "fixture": "pot"})
        assert k and k["across"] * k["size"] <= .96 and .6 * tall <= k["tall"] * k["size"] <= tall * 1.05


def test_a_plant_in_a_doorway_is_turned_first_then_made_smaller():
    from tools.places.kit_plants import eased
    p = {"id": "p", "rot": [0, 0, 0.0], "scale": 1.0}
    assert eased(p, lambda q: q["rot"][2] < 1)["scale"] == 1.0
    assert eased(p, lambda q: q["scale"] > .8)["scale"] == .7
    assert eased(p, lambda q: True) is None


def test_a_plant_of_open_earth_stands_on_our_ground(tmp_path, monkeypatch):
    """The kit stood it on the ground it drew; ours has a hill there (Fort Thornmoth: 290 plants buried or in the air)."""
    from types import SimpleNamespace

    from tools.places.draft import doors, roadway
    d = tmp_path / "newworld/places/p/spaces/exterior"
    d.mkdir(parents=True)
    (d.parents[1] / "place.json").write_text('{"kit": {}}')
    base = kit_plants.KINDS["leafy"][0]["base"]
    row = lambda i, x, inn="earth": {"id": i, "base": base, "pos": [x, 0.0, 100.0], "rot": [0, 0, 0], "scale": 1.0,      # noqa: E731
                                     "kind": "plant", "kit": {"plant": f"k-{i}", "grows": "leafy", "in": inn}}
    refs = [row("hill", 0.0), row("road", 500.0), row("pot", 900.0, "Pot")]
    (d / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    monkeypatch.setattr(kit_plants, "ROOT", tmp_path)
    monkeypatch.setattr(doors, "place_inputs", lambda p: (refs, {}, SimpleNamespace(height=lambda x, y: 640.0)))
    monkeypatch.setattr(roadway, "approach", lambda p: {"ways": [{"own_plants_at": [[500, 0]]}]})
    monkeypatch.setattr(kit_plants, "footing", lambda live, bases: [])
    assert kit_plants.on_ground("p") == (1, ["road"])
    now = {r["id"]: r["pos"][2] for r in map(json.loads, (d / "refs.jsonl").read_text().splitlines())}
    low = kit_plants.KINDS["leafy"][0].get("low", 0) * kit_plants.UNITS
    assert now == {"hill": pytest.approx(640.0 - low, abs=.01), "pot": 100.0}
    assert json.loads((d.parents[1] / "place.json").read_text())["kit"]["plants_out"] == ["k-road"]


def test_a_plant_the_kits_own_soil_bears_stays_and_one_in_the_air_comes_down(monkeypatch, tmp_path):
    """Tsonac's raised beds stand over our ground: their plants stood on the kit's soil and were taken for floating."""
    from tools.places import hands, own_bases
    from tools.places.draft import doors, fires, roadway
    bed = np.array([[[-50, -50, 98.6], [50, -50, 98.6], [0, 60, 98.6]]], float)
    row = lambda i, x, z: {"id": i, "base": "fern", "pos": [x, 0, z], "scale": 1, "kit": {"plant": f"p/{i}", "in": "earth"}}
    refs = [row("bed", 0, 100), row("air", 900, 100), {"id": "g", "base": "ground", "pos": [0, 0, 0]}]
    f = tmp_path / "newworld/places/p/spaces/exterior/refs.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text("".join(json.dumps(r) + "\n" for r in refs))
    monkeypatch.setattr(kit_plants, "ROOT", tmp_path)
    monkeypatch.setattr(doors, "place_inputs", lambda p: (refs, {}, type("L", (), {"height": lambda s, x, y: 60.0})()))
    monkeypatch.setattr(roadway, "approach", lambda p: {"ways": []})
    monkeypatch.setattr(own_bases, "KIT_STATICS", {"ground": {"bounds": [[-60, -60, 0], [60, 60, 100]], "kit": "G"}})
    monkeypatch.setattr(fires, "_world", lambda q, b: bed)
    monkeypatch.setattr(kit_plants, "footing", lambda *a: [])
    monkeypatch.setattr(kit_plants, "_stay_out", lambda *a: None)
    monkeypatch.setattr(hands, "write_rows", lambda f, rows: f.write_text("".join(json.dumps(r) + "\n" for r in rows)))
    assert kit_plants.on_ground("p") == (1, [])
    assert {r["id"]: r["pos"][2] for r in map(json.loads, f.read_text().splitlines())} == {"bed": 100, "air": 60.0, "g": 0}


def test_a_tree_in_the_face_of_who_steps_out_is_eased(monkeypatch, tmp_path):
    from tools.places import hands
    from tools.places.draft import doorplants, doors
    tree = {"id": "t", "base": "b", "kind": "tree", "pos": [0, 100, 0], "rot": [0, 0, 0], "scale": 1.0, "kit": {"plant": "t1", "in": "joint"}}
    for sp, r in (("exterior", tree), ("Cellar", {"id": "d", "door": {"to_space": "exterior", "to_ref": "x", "to_pos": [0, 0, 0], "to_rot": [0, 0, 0]}})):
        f = tmp_path / f"newworld/places/p/spaces/{sp}/refs.jsonl"
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps(r) + "\n")
    monkeypatch.setattr(kit_plants, "ROOT", tmp_path)
    monkeypatch.setattr(doors, "place_inputs", lambda p: ([tree], {}, None))
    monkeypatch.setattr(doors, "load_doors", lambda refs: [])
    monkeypatch.setattr(doorplants, "found", lambda *a: [])
    monkeypatch.setattr(doors, "_faced", lambda ways, rows, *a: ["faces"] if ways and rows[0]["scale"] > .9 else [])
    monkeypatch.setattr(hands, "write_rows", lambda f, rows: f.write_text("".join(json.dumps(r) + "\n" for r in rows)))
    assert kit_plants.doorways("p") == (1, []) and json.loads((tmp_path / "newworld/places/p/spaces/exterior/refs.jsonl").read_text())["scale"] == .85
