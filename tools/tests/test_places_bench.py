"""The bench's live batch: the difference between the place files the game was laid from and the files now, as
console lines (tools/places/bench.py)."""
import json
import math

import pytest

from tools.places import bench


def write_place(root, rows_by_space):
    p = root / "pl"
    p.mkdir(parents=True, exist_ok=True)
    (p / "place.json").write_text("{}")
    for sid, rows in rows_by_space.items():
        d = p / "spaces" / sid
        d.mkdir(parents=True, exist_ok=True)
        (d / "space.json").write_text("{}")
        (d / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return p


@pytest.fixture
def game(tmp_path, monkeypatch):
    state = tmp_path / "state"
    monkeypatch.setattr(bench, "STATE", state)
    monkeypatch.setattr(bench, "BENCH", tmp_path / "bench")
    (state).mkdir()
    (state / "loadorder.json").write_text(json.dumps({"Skyrim.esm": [0, False], "Kit.esp": [7, True],
                                                      "ArgoniaNWPlaces.esp": [0x5A, False]}))
    ext = [{"id": "e1", "base": "Skyrim.esm:000111", "pos": [10, 20, 30], "rot": [0, 0, 0]}]
    room = [{"id": "r1", "base": "Kit.esp:000AB1", "pos": [1, 2, 3], "rot": [0, 0, 1.0], "layer": "place"},
            {"id": "Kit.esp:000F00", "src": "Kit.esp:000F00", "pos": [5, 5, 5]}]
    plan = {"refs": [
        {"id": "e1", "fk": "ArgoniaNWPlaces.esp:000801", "base": "Skyrim.esm:000111", "pos": [10, 20, 30], "rot": [0, 0, 0], "scale": 1, "space": "exterior"},
        {"id": "r1", "fk": "ArgoniaNWPlaces.esp:000802", "base": "Kit.esp:000AB1", "pos": [1, 2, 3], "rot": [0, 0, 1.0], "scale": 1, "space": "Room"},
        {"id": "Room/Kit.esp:000F00", "fk": "ArgoniaNWPlaces.esp:000803", "base": "Kit.esp:000B00", "pos": [5, 5, 5], "rot": [0, 0, 0], "scale": 1, "space": "Room"},
        {"id": "Room/Kit.esp:000F01", "fk": "ArgoniaNWPlaces.esp:000804", "base": "Kit.esp:000B01", "pos": [6, 6, 6], "rot": [0, 0, 0], "scale": 1, "space": "Room"},
    ]}
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    pdir = write_place(tmp_path / "tree", {"exterior": ext, "Room": room})
    bench.snapshot("pl", str(tmp_path / "tree"), tmp_path / "plan.json")
    return tmp_path, pdir, ext, room


def run(tmp_path, apply=False):
    assert bench.live("pl", str(tmp_path / "tree"), apply) == 0
    return (tmp_path / "bench" / "live" / "hand-edit.txt").read_bytes().decode().split("\r\n")[:-1]


def test_nothing_changed_is_no_line(game):
    tmp_path, *_ = game
    assert run(tmp_path) == []


def test_move_turn_scale_delete_add_swap(game):
    tmp_path, pdir, ext, room = game
    room[0] = {**room[0], "pos": [1, 2, 50], "rot": [0, 0, 0.5], "scale": 1.5}
    room.append({"id": "new", "base": "Skyrim.esm:000222", "pos": [7, 8, 9], "rot": [0, 0, math.pi / 2]})
    room.append({"id": "Kit.esp:000F01", "src": "Kit.esp:000F01", "removed": True})
    ext[0] = {**ext[0], "base": "Skyrim.esm:000333"}
    write_place(tmp_path / "tree", {"exterior": ext, "Room": room})
    lines = run(tmp_path)
    assert "set 5A000802 1.0000 2.0000 50.0000 0.0000 0.0000 0.5000 1.5000" in lines
    assert "off 5A000804" in lines
    assert "place 00000222 7.0000 8.0000 9.0000 0.0000 0.0000 1.5708 1.0000" in lines
    assert lines.index("off 5A000801") < lines.index("place 00000333 10.0000 20.0000 30.0000 0.0000 0.0000 0.0000 1.0000")
    run(tmp_path, apply=True)   # applied: the same files again are no change
    assert run(tmp_path) == []


def test_light_plugin_ids_and_live_added_changed_again(game):
    tmp_path, pdir, ext, room = game
    room.append({"id": "new", "base": "Kit.esp:000AB1", "pos": [7, 8, 9]})
    write_place(tmp_path / "tree", {"exterior": ext, "Room": room})
    assert run(tmp_path)[0].startswith("place FE007AB1 ")
    run(tmp_path, apply=True)
    room[-1] = {**room[-1], "pos": [70, 8, 9]}
    write_place(tmp_path / "tree", {"exterior": ext, "Room": room})
    assert run(tmp_path) == []   # listed as what a live batch cannot show


def test_a_room_the_game_does_not_hold_is_left_to_a_build(game, capsys):
    tmp_path, pdir, ext, room = game
    write_place(tmp_path / "tree", {"exterior": ext, "Room": room, "NewRoom": [{"id": "n1", "base": "Skyrim.esm:000001", "pos": [0, 0, 0]}]})
    assert run(tmp_path) == []
    assert "NewRoom" in capsys.readouterr().out
