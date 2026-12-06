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


def test_aims_at_a_mid_origin_door_at_eye_height(tmp_path, monkeypatch):
    """A thatch hut door's origin is mid-height: the look point is on its panel at the eye's height, never 90 over
    its origin (its lintel)."""
    monkeypatch.setattr(door_points.door_reach, "bases", lambda: {"K:HUT": {"type": "DOOR", "bounds": [[-53, -14, -75], [56, 12, 73]]}})
    sp = tmp_path / "spaces"
    (sp / "exterior").mkdir(parents=True)
    (sp / "Room").mkdir()
    (sp / "exterior" / "refs.jsonl").write_text(json.dumps(
        {"id": "X:HUTDOOR", "base": "K:HUT", "scale": 1.0, "pos": [0, 0, 1275],
         "door": {"arrival": [70, 0, 1195], "to_space": "Room", "to_ref": "Src:1C1CE0"}}) + "\n")
    (sp / "Room" / "refs.jsonl").write_text(json.dumps({"id": "R1", "src": "Src:1C1CE0", "pos": [5, 6, 0]}) + "\n")
    assert door_points.points(sp, "HUTDOOR") == "70,0,1195 2,-1,1315 5,6"


def test_a_tall_hut_door_is_aimed_at_eye_height_on_its_panel():
    """The proving ground hall's mud hut door (recorded row and its model's bounds): the old aim at the bounds'
    mid-height (z 428) sent the look 59 degrees up from a step away and the crosshair found nothing (still 963)."""
    import math
    row = {"id": "proving-ground.T4F2W2M4GXA2094NMB2THCY89C", "pos": [-25768.22, 210615.47, 244.95],
           "rot": [0, 0, 6.3416], "scale": 1}
    base = {"bounds": [[-120, -51, 26], [72, 14, 341]]}
    arrival = [-25768.0, 210572.0, 237.0]
    x, y, z = door_points.aim(row, base, arrival)
    eye = arrival[2] + door_points.EYE
    pitch = math.degrees(math.atan2(z - eye, math.dist((x, y), arrival[:2])))
    assert abs(pitch) < 20 and 244.95 + 26 < z < 244.95 + 341
    lx, ly = x - row["pos"][0], y - row["pos"][1]          # on the panel: inside the bounds across, turned back
    t = row["rot"][2]
    assert -120 <= lx * math.cos(t) - ly * math.sin(t) <= 72 and -51 <= lx * math.sin(t) + ly * math.cos(t) <= 14


def test_a_locked_door_is_unlocked_by_the_console_never_opened_with_e():
    """Nesh-Deeka's door (Helstrom walk 4, still 3642): locked Apprentice; E opened lockpicking, and leaving it left
    the game with no HUD and no working E for the rest of the walk."""
    st = {"pointer": {"ref": "1B0112CE", "base": "1B0011F3"},
          "ref": {"id": "1B0112CE", "found": True, "locked": True, "lock_level": 1}}
    assert door_points.pointed(st) == "1B0112CE"
    assert door_points.lock(st) == "locked apprentice"
    assert door_points.lock({"ref": {"found": True, "locked": False, "lock_level": -1}}) == "open"
    assert door_points.pointed({"pointer": None}) == ""
    src = Path(__file__).parents[1].joinpath("ingame/door.sh").read_text()
    assert src.index("prid $ptr|unlock") < src.index('"$L-2inside" -Keys E')


def test_the_consoles_pick_is_never_read_as_what_the_crosshair_rests_on():
    """After `prid`, the plugin falls back to the console's selection when the crosshair rests on nothing; walk 4 read
    that stale pick (1B0112CE) as the pointer at three other doors."""
    from tools.ingame import state
    st = {"pointer": {"ref": "1B0112CE", "base": "1B0011F3", "picked": True}, "worldspace": "ArgoniaBlackMarsh"}
    assert door_points.pointed(st) == ""
    assert door_points.where(st) == "outside | pointer none (only the console's pick, 1B0112CE)"
    assert "the console's pick, not the crosshair" in state.reads({"state": st})
