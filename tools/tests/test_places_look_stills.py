import json

import pytest
from PIL import Image

from tools.places.look import stills


def room(tmp_path, views):
    d = tmp_path / "rooms" / "Hall"
    d.mkdir(parents=True)
    (d / "room.json").write_text(json.dumps({"views": views}))
    return str(tmp_path / "rooms")


def test_room_views_by_name_in_game_units(tmp_path):
    from tools.places.kit_intake import UNITS
    rooms = room(tmp_path, {"Entry": [[1, 0, 2], [0, 0, 1], 24], "Work": [[2, 0, 2], [0, 0, 1], 24]})
    got = stills.room_shots("p", "Hall", [], rooms, None)
    assert [n for n, _ in got] == ["Entry"]
    assert got[0][1] == {"eye": [round(1 * UNITS, 1), 0, round(2 * UNITS, 1)], "to": [0, 0, round(UNITS, 1)]}
    assert [n for n, _ in stills.room_shots("p", "Hall", ["Work", "Entry"], rooms, None)] == ["Work", "Entry"]
    with pytest.raises(ValueError, match="no view Loft"):
        stills.room_shots("p", "Hall", ["Loft"], rooms, None)


def test_placing_shots_by_name(tmp_path):
    rooms = room(tmp_path, {})
    (tmp_path / "taken" / "Hall").mkdir(parents=True)
    shot = {"eye": [1, 2, 3], "to": [4, 5, 6]}
    (tmp_path / "taken" / "Hall" / "taken.json").write_text(json.dumps({"shots": [shot]}))
    assert stills.room_shots("p", "Hall", ["taken0"], rooms, str(tmp_path / "taken")) == [("taken0", shot)]


def test_stills_named_tagged_and_sheeted(tmp_path, monkeypatch, capsys):
    from tools.places.placing import rooms as placing
    rooms = room(tmp_path, {"Entry": [[1, 0, 2], [0, 0, 1], 24]})

    def shoot(place, name, shot, to):
        Image.new("RGB", (1280, 930), "red" if name == "Hall" else "blue").save(to)
        return to, []

    monkeypatch.setattr(placing, "shoot", shoot)
    old = tmp_path / "old.png"
    Image.new("RGB", (640, 480)).save(old)
    log = tmp_path / "job.log"
    log.write_text(json.dumps({"png": str(old)}, indent=1))
    rc = stills.main("p", ["Hall", str(log), "--rooms", rooms, "--tag", "after", "--out", str(tmp_path / "o"),
                           "--sheet", str(tmp_path / "s.jpg")])
    assert rc == 0 and (tmp_path / "o" / "p-Hall-Entry-after.jpg").exists()
    w, h = Image.open(tmp_path / "s.jpg").size
    assert w == 2 * stills.CELL_W and h == round(stills.CELL_W * 930 / 1280)


def test_stand_asks_the_look_clean_at_noon(monkeypatch, tmp_path):
    from tools.places.placing import rooms as placing
    asked = []

    def look(place, *args):
        asked.append(args)
        return json.dumps({"png": "/x/a.png", "census": {}})

    monkeypatch.setattr(placing, "_look", look)
    assert [str(p) for p in stills.take("p", "at:b04@1,2,3", {}, tmp_path)] == ["/x/a.png"]
    assert asked == [("at", "b04", "--stand", "1,2,3", "--clean", "--noon")]


def test_a_failed_target_is_said_and_the_rest_taken(tmp_path, capsys):
    img = tmp_path / "a.png"
    Image.new("RGB", (8, 6)).save(img)
    assert stills.main("p", ["missing.png", str(img), "--out", str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "FAIL missing.png" in out and str(img) in out
