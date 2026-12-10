import json

from tools.ingame import wildlife as W


def eco(tmp_path):
    e = tmp_path / "ecology"
    (e / "critters").mkdir(parents=True)
    (e / "actors.json").write_text(json.dumps({"actors": [
        {"name": "ox", "hostile": False}, {"name": "deer", "hostile": False, "src": "Skyrim.esm:EncDeer", "band": "D1"}, {"name": "gava", "hostile": True}]}))
    rows = [{"actor": "ox", "fid": "F00001", "kind": "spike-ox", "x": 100, "y": 0},
            {"actor": "deer", "fid": "F00002", "kind": "marsh-deer", "x": 300, "y": 0},
            {"actor": "gava", "fid": "F00003", "kind": "kotu-gava", "x": 200, "y": 0},
            {"actor": "ox", "fid": "F00009", "kind": "spike-ox", "x": 90000, "y": 0}]   # out of range
    (e / "cy+000.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    # the writer's record of each author's behaviour: the deer Cowardly with its ring, so it flees
    (e / "eco_authored.tsv").write_text("edid\taggression\tconfidence\tassistance\taggro_radius\twarn\twarn_or_attack\tattack\t"
                                       "ai_template\toverride\nANW_Eco_EncDeer_D1\tUnaggressive\tCowardly\tHelpsAllies\tTrue\t0\t0\t1500\tFalse\t\n")
    (e / "critters/cy+000.jsonl").write_text(json.dumps({"fid": "F00010", "kind": "dragonfly", "base": "B", "x": 50, "y": 0}) + "\n")
    return e


def state(me, people, spawners=None):
    s = {"pos": me, "people": people}
    if spawners is not None:
        s["spawners"] = spawners
    return s


def animal(fid, pos, **kw):
    return {"name": "a", "id": f"0A{fid}", "pos": pos, "combat": False, "hostile": False, "aggression": 0,
            "targets_player": False, "race": "R", "base": "B", **kw}


def test_calm_animals_pass_and_a_fleeing_one_is_told_from_an_attacker(tmp_path):
    actors, critters = W.placed((0, 0), 80, eco(tmp_path))
    assert set(actors) == {"F00001", "F00002", "F00003"} and set(critters) == {"F00010"}
    assert actors["F00002"]["flees"] and not actors["F00001"]["hostile"]
    sp = [{"id": "0AF00010", "base": "B", "pos": [50, 0, 0], "enabled": True}]
    deer = lambda x: animal("F00002", [x, 0, 0], combat=True, hostile=True)
    states = [state([0, 0, 0], [animal("F00001", [100, 0, 0]), deer(300)], sp),
              state([0, 0, 0], [animal("F00001", [110, 0, 0]), deer(900)], sp),
              state([0, 0, 0], [animal("F00001", [120, 0, 0]), deer(1500)], sp)]
    lines, faults = W.judge(states, actors, critters, 80)
    assert not faults, faults
    text = "\n".join(lines)
    assert "built to ignores, read ignores" in text and "built to flees, read flees" in text
    assert "1 of the build's 1 present and enabled" in text
    states[0]["people"].append(animal("F00077", [50, 0, 0], dead=True, race="FrogRace", killer="0AF00003 KotuGavaRace"))
    text = "\n".join(W.judge(states, actors, critters, 80)[0])
    assert "dead within 80 m: 1; 1 FrogRace" in text and "killed by 0AF00003 KotuGavaRace" in text


def test_a_benign_animal_attacking_the_player_or_too_few_or_a_missing_spawner_fails(tmp_path):
    actors, critters = W.placed((0, 0), 80, eco(tmp_path))
    angry = [state([0, 0, 0], [animal("F00001", [60, 0, 0], combat=True, targets_player=True)], [])] * 3
    lines, faults = W.judge(angry, actors, critters, 80)
    assert any("attacks the player" in f for f in faults)
    assert any("spawner F00010" in f for f in faults)           # the build's spawner is not loaded
    empty = [state([0, 0, 0], [], [{"id": "0AF00010", "base": "B", "pos": [50, 0, 0], "enabled": True}])] * 3
    assert any("under the floor" in f for f in W.judge(empty, actors, critters, 80)[1])   # none of two benign read
    old = [state([0, 0, 0], [animal("F00001", [60, 0, 0]), animal("F00002", [300, 0, 0])])] * 3
    lines, faults = W.judge(old, actors, critters, 80)
    assert not faults and any("predates the spawner reading" in ln for ln in lines)


def test_floor_and_country_spot(tmp_path):
    assert W.floor(0) == 0 and W.floor(1) == 1 and W.floor(8) == 4
    assert W.country((0, 0), 80, eco(tmp_path)) in {(100, 0), (300, 0)}
