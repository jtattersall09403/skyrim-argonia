"""A place's own foes (tools/places/foes.py): one fixed level each, one faction of the place, and the read-back's findings."""
from tools.places import faces, foes

ROW = {"id": "arch-ghost", "name": "Ayleid Ghost", "base_from": "Mod.esp:000001", "level": 28, "carries": [["Skyrim.esm:00000F", 5]],
       "space": "exterior", "pos": [1, 2, 3], "facing": 90, "why": "the record", "face": True}


def ids(key):
    return "Ours.esp:" + key


def made(rows, rooms=frozenset({"Hall"})):
    bad = []
    return foes.plan("old-ruin", rows, set(rooms), ids, bad.append), bad


def test_a_row_becomes_a_base_and_its_reference():
    got, bad = made([ROW, dict(ROW, id="snake", face=None, space="Hall", height=0.3, carries=[])])
    assert not bad and [n["level"] for n in got["npcs"]] == [28, 28] and got["npcs"][1]["height"] == 0.3
    assert got["actors"][1]["space"] == "Hall" and got["actors"][0]["base"] == got["npcs"][0]["fk"]
    assert [n["id"] for n in faces.with_faces({"foes": got})] == ["arch-ghost"]


def test_a_levelled_or_unplaced_row_is_a_problem():
    _, bad = made([dict(ROW, level=None), dict(ROW, id="b", level=[20, 30]), dict(ROW, id="c", space="Cellar"), dict(ROW, id="d"), dict(ROW, id="d")])
    assert len(bad) == 4


def test_the_read_back_says_what_is_not_as_its_row():
    got, _ = made([ROW])
    n, a = got["npcs"][0], got["actors"][0]
    base = {"fk": n["fk"], "level": 28, "template": "", "faction_keys": [got["faction"]["fk"]], "aggression": "VeryAggressive"}
    assert foes.problems(got, {"npcs": [base], "actors": [{"fk": a["fk"], "pos": [1, 2, 3]}]}) == []
    assert len(foes.problems(got, {"npcs": [dict(base, level=-1, template="X:1", aggression="Aggressive")], "actors": []})) == 4
    assert foes.problems({}, {}) == []


def test_a_calm_beast_keeps_its_nature():
    got, bad = made([dict(ROW, id="frog", face=None, calm=True)])
    n, a = got["npcs"][0], got["actors"][0]
    base = {"fk": n["fk"], "level": 28, "template": "", "faction_keys": ["Skyrim.esm:000013"], "aggression": "Unaggressive"}
    there = [{"fk": a["fk"], "pos": [1, 2, 3]}]
    assert not bad and foes.problems(got, {"npcs": [base], "actors": there}) == []
    assert len(foes.problems(got, {"npcs": [dict(base, aggression="Aggressive")], "actors": there})) == 1


def test_a_foes_own_outfit_reaches_its_base():
    got, bad = made([dict(ROW, outfit="Skyrim.esm:000ABC"), dict(ROW, id="b")])
    assert not bad and got["npcs"][0]["outfit"] == "Skyrim.esm:000ABC" and "outfit" not in got["npcs"][1]
