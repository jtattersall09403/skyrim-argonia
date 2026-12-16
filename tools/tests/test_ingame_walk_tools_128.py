"""Walk tools cured on walk 128: the dialogue seen open, a still number two writers took, race-menu stills."""
import json

import pytest

from tools.ingame import faults, state, topics


def test_dialogue_open_by_field_and_by_old_plugin_prompt():
    assert topics.dialogue_open({"menu": False, "dialogue": True})
    assert not topics.dialogue_open({"menu": False, "dialogue": False, "crosshair": "Okeeh"})
    assert topics.dialogue_open({"menu": False, "crosshair": "Okeeh"})          # 17794: old plugin, verb gone
    assert not topics.dialogue_open({"menu": False, "crosshair": "Talk\nOkeeh"})  # 17793: before E


def test_read_list_takes_an_open_dialogue_and_levels_the_camera(tmp_path):
    calls = []

    def hand(label, *args):
        calls.append((label, args))
        return f"{label}.jpg", {"menu": False, "crosshair": "Okeeh"}
    rec = topics.read_list("t", steps=1, hand=hand, out=tmp_path / "r.json")
    assert rec["person"] == "Okeeh"
    assert calls[-1][1][:2] == ("-Console", "player.setangle x 0")


def test_a_still_number_two_writers_took_is_refused(tmp_path):
    for s in ("17718-menu-look", "17718-bt-arm-park"):
        (tmp_path / f"{s}.json").write_text(json.dumps({"state": {}}))
    with pytest.raises(SystemExit, match="ambiguous"):
        faults.still(17718, tmp_path)
    assert faults.still("17718-menu-look", tmp_path)[0] == "17718-menu-look"


def test_race_menu_still_is_a_look():
    s = {"first_person": False, "menu": True, "race_menu": True, "camera_to_head": 120, "pressed": True}
    assert state.refusal({"state": s}, walk=True) is None
    assert state.refusal({"state": {**s, "race_menu": False}}, walk=True)
