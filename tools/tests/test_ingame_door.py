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


def test_hand_sh_dispatches_door():
    assert 'exec "$(dirname "$0")/door.sh"' in Path(__file__).parents[1].joinpath("ingame/hand.sh").read_text()
