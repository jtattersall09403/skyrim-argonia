"""True first person in a walk: the camera read from the stills' own numbers (tools/ingame/state.py view), the
refusal of a walk's still that is not in it, and `hand.sh first` sending view=first until the game shows it."""
import json

import pytest

from tools.ingame import faults as F
from tools.ingame import first, state

EYE = {"pos": [-45782.6, 127664.3, 115.5], "camera": [-45782.6, 127664.3, 236.0], "first_person": True,
       "camera_to_head": 4.8, "menu": False, "console": False}


@pytest.mark.parametrize("c2h, cam_dx, want", [
    (4.8, 0.0, "first"),    # true first person standing still (8,909 stills read 4.8)
    (4.5, 0.2, "first"),    # clean (still 9587)
    (4.3, 0.0, "head"),     # horns at the top of the view (still 4240)
    (1.6, 0.0, "head"),     # the owner's still 10744: the head fills a third of the view, the game says first person
    (3.1, 0.0, "head"),     # 10769
    (3.8, 0.0, "head"),     # 10772
    (3.8, 1.9, "first"),    # a step or a combat stance moves the camera off the feet: no head in view (7706)
    (0.0, 0.0, "first"),    # no reading
])
def test_view_from_the_camera_to_head_and_the_camera_over_the_feet(c2h, cam_dx, want):
    s = {**EYE, "camera_to_head": c2h, "camera": [EYE["camera"][0] + cam_dx, *EYE["camera"][1:]]}
    assert state.view(s) == want


def test_head_in_view_is_refused_and_said_and_third_person_only_when_asked_in_a_walk():
    head = {"state": {**EYE, "camera_to_head": 1.6}}
    assert "HEAD IN VIEW" in state.caption(head) and "hand.sh first" in state.refusal(head)
    third = {"state": {**EYE, "first_person": False, "camera_to_head": 60.0}}
    assert state.refusal(third) is None                          # outside a walk
    assert "third person" in state.refusal(third, walk=True)     # a walk, not asked
    assert state.refusal(third, walk=True, third_asked=True) is None
    assert state.refusal({"state": EYE}, walk=True) is None


def test_faults_refuse_a_still_the_walk_refused_for_its_view(tmp_path):
    side = {"taken": "2026-12-07T10:00:00Z", "state": {**EYE, "camera_to_head": 1.6}, "view_refused": "not first person"}
    (tmp_path / "010-k.json").write_text(json.dumps(side))
    with pytest.raises(SystemExit, match="refused: not first person"):
        F.still(10, tmp_path)


def test_first_sends_again_until_the_game_shows_it_and_waits_out_a_menu(capsys):
    reads = iter([{"camera_to_head": 1.6}, {"camera_to_head": 3.8}, {"camera_to_head": 4.8}])
    sent = []

    def hand(n):
        sent.append(n)
        return {"still": f"{n}.jpg", "state": {**EYE, **next(reads)}}
    assert first.main(hand) == 0 and sent == [1, 2, 3]
    assert first.main(lambda n: {"state": {**EYE, "menu": True}}) == 2          # the name box is still open
    assert first.main(lambda n: {"state": {**EYE, "camera_to_head": 2.0}}) == 1  # never got there: said, not hidden
    assert "name box" in capsys.readouterr().err
