"""tools/ingame/room_entry.py: a room whose editor id the console cannot type is entered by a reference inside it."""
import json

import pytest

from tools.ingame import faults as F
from tools.ingame import room_entry as R


def _place(tmp_path, spaces, ids):
    pdir = tmp_path / "places" / "town"
    for s in spaces:
        (pdir / "spaces" / s).mkdir(parents=True)
    (pdir / "spaces" / "exterior").mkdir()
    (pdir / "formids.json").write_text(json.dumps(ids))
    lo = tmp_path / "loadorder.json"
    lo.write_text(json.dumps({R.PLUGIN: [29, False]}))
    return tmp_path / "places", lo


def test_a_dot_or_a_space_is_not_typeable():
    assert R.typeable("ANP_CarversHall")
    assert not R.typeable("ANP_01ArgonianHouseinside.3")
    assert not R.typeable("ANP_Two Words")


def test_a_typeable_room_is_entered_by_coc_and_a_dotted_one_by_moveto_its_door_ref(tmp_path):
    places, lo = _place(tmp_path, ["Hall", "House.3"], {"door:House.3-in": 81844, "door:Hall-in": 5})
    assert R.entry("town", "Hall", places, lo) == "coc ANP_Hall"
    assert R.entry("town", "House.3", places, lo) == "player.moveto 1D013FB4"
    assert R.untypeable("town", places) == ["House.3"]


def test_a_room_with_no_door_ref_uses_its_first_ref_and_one_with_none_is_an_error(tmp_path):
    places, lo = _place(tmp_path, ["A.1", "B.2"], {"ref:A.1/x:2": 16})
    assert R.entry("town", "A.1", places, lo) == "player.moveto 1D000010"
    with pytest.raises(ValueError, match="no reference"):
        R.entry("town", "B.2", places, lo)


def test_a_missing_load_order_says_so(tmp_path):
    places, _ = _place(tmp_path, ["A.1"], {"door:A.1-in": 1})
    with pytest.raises(ValueError, match="none.json"):
        R.entry("town", "A.1", places, tmp_path / "none.json")


def test_a_retake_stand_in_a_dotted_room_goes_in_by_moveto(tmp_path, monkeypatch):
    places, lo = _place(tmp_path, ["House.3"], {"door:House.3-in": 81844})
    monkeypatch.setattr(R, "STATE", tmp_path)
    (tmp_path / "loadorder.json").write_text(lo.read_text())
    assert F._into_room("town", "ANP_House.3", places) == "player.moveto 1D013FB4"
    assert F._into_room("town", "ANP_Hall", places) == "coc ANP_Hall"


def test_door_sh_says_why_on_a_non_zero_exit():
    import subprocess
    from pathlib import Path
    r = subprocess.run(["bash", str(Path(F.__file__).parent / "door.sh")], capture_output=True, text=True)
    assert r.returncode != 0 and "door.sh: exit" in r.stderr and "step start" in r.stderr
