"""door.sh's points: the outside arrival, the look point at the door, the room's door; the turn and the inner heading."""
import json
from pathlib import Path

from tools.ingame import door_points


def test_points_and_turn(tmp_path):
    sp = tmp_path / "spaces"
    (sp / "exterior").mkdir(parents=True)
    (sp / "Room").mkdir()
    (sp / "exterior" / "refs.jsonl").write_text(json.dumps(
        {"id": "X:ABCDOOR", "pos": [100, 200, 10],
         "door": {"arrival": [100, 100, 12], "to_space": "Room", "to_ref": "R1"}}) + "\n")
    (sp / "Room" / "refs.jsonl").write_text(json.dumps({"id": "R1", "pos": [0, 50, 0]}) + "\n")
    assert door_points.points(sp, "ABCDOOR") == "100,100,12 100,200,100 0,50"
    assert door_points.turn({"pos": [0, 0, 0], "facing": {"z": 270}}, "0,50") == "90 0"


def test_where_says_outside_or_the_room_and_what_was_aimed_at():
    assert door_points.where({"worldspace": "ArgoniaBlackMarsh 0A0", "pointer": None}) == \
        "outside | pointer none (the tool aimed at nothing)"
    assert door_points.where({"worldspace": "", "cell": "ANP_Hut 1B0",
                              "pointer": {"ref": "Black Marsh 1B01", "base": "Door"}}) == \
        "inside ANP_Hut 1B0 | pointer Black Marsh 1B01"
    src = Path(__file__).parents[1].joinpath("ingame/door.sh").read_text()
    assert "STILL INSIDE AFTER THE INNER DOOR" in src and "DOOR DID NOT TAKE THE PLAYER IN" in src


def test_hand_sh_dispatches_door():
    assert 'exec "$(dirname "$0")/door.sh"' in Path(__file__).parents[1].joinpath("ingame/hand.sh").read_text()


def test_aims_at_a_mid_origin_doors_middle(tmp_path, monkeypatch):
    """A thatch hut door's origin is mid-height: the look point is its middle, not 90 over its origin (its lintel)."""
    monkeypatch.setattr(door_points.door_reach, "bases", lambda: {"K:HUT": {"type": "DOOR", "bounds": [[-53, -14, -75], [56, 12, 73]]}})
    sp = tmp_path / "spaces"
    (sp / "exterior").mkdir(parents=True)
    (sp / "Room").mkdir()
    (sp / "exterior" / "refs.jsonl").write_text(json.dumps(
        {"id": "X:HUTDOOR", "base": "K:HUT", "scale": 1.0, "pos": [0, 0, 1275],
         "door": {"arrival": [70, 0, 1195], "to_space": "Room", "to_ref": "Src:1C1CE0"}}) + "\n")
    (sp / "Room" / "refs.jsonl").write_text(json.dumps({"id": "R1", "src": "Src:1C1CE0", "pos": [5, 6, 0]}) + "\n")
    assert door_points.points(sp, "HUTDOOR") == "70,0,1195 0,0,1274 5,6"
