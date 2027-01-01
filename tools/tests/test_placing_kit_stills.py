"""A kit's space is drawn only furnished, and the list of loose things its builder chooses from is names and sizes."""
import json

from tools.places.placing import held, kit_stills


def test_a_bare_space_is_not_drawn(tmp_path):
    say = lambda **f: (tmp_path / "furnish.json").write_text(json.dumps(f)) and kit_stills.bare(tmp_path)
    assert kit_stills.bare(tmp_path) == "it stands bare"
    assert say(things=[dict(id="g", role="goods")]) == "it stands bare"
    assert "loose" in say(things=[dict(id="b", role="bed")])
    assert say(things=[dict(id="b", role="bed"), dict(id="g", role="goods")]) is None
    assert say(things=[dict(id="b", role="bed")], no_loose="under water") is None


def test_a_rooms_pieces_are_read_from_its_own_refs(tmp_path):
    ref = dict(id="a", mesh="ARGCbHutInside", type="STAT", slot=None, position=[1, 2, 0], yaw=.5)
    read = lambda **rec: (tmp_path / "room.json").write_text(json.dumps(dict(doors=[], **rec))) and kit_stills.placements(tmp_path)
    game = [dict(mesh="ARGCbHutInside", type="STAT", position=[1, 2, 0], yaw=.5, scale=1.0, slot=None)]
    assert read(refs=[ref]) == game                                                          # nothing says otherwise: the game's units
    metres = dict(bounds=dict(lo=[-3, -3, 0], hi=[3, 3, 3]))
    assert read(refs=[ref], **metres) == [dict(game[0], position=[70, 140, 0], yaw=-.5)]      # a show of scenes, told by its bounds
    far = dict(ref, position=[200, 140, 0])
    assert read(refs=[far], **metres) == [dict(game[0], position=[200, 140, 0])]


def test_a_show_of_scenes_goes_by_its_kits_own_folder_and_views(tmp_path):
    (tmp_path / "Data/meshes/Argonia/WovenFloating").mkdir(parents=True)
    assert kit_stills.models_of(tmp_path, "show-woven-floating") == "wovenfloating"
    city = tmp_path / "cities/show-x"
    city.mkdir(parents=True)
    (city / "scenes.json").write_text(json.dumps(dict(scenes=[dict(views=[dict(name="out", eye=[0, 0, 0], look=[1, 1, 1]), dict(name="in", room="Hut", eye=[1, 0, 2], look=[0, 1, 1])])])))
    assert kit_stills.eyes(tmp_path, "show-x", "Hut") == [dict(name="in", eye=[70, 0, 140], to=[0, 70, 70], shown=[])]


def test_an_editors_id_is_read_as_words():
    assert held.plain("CIPHTBMRedSnapperMeat") == "red snapper meat"
    assert held.plain("FoodCarrot01") == "food carrot"
    assert held.plain("DLC2FoodAshYam") == "food ash yam"
    assert "cup" in held.casts()


def test_a_spot_of_no_size_or_a_shell_unsaid_does_not_stop_a_rooms_drawing(tmp_path):
    (tmp_path / "Hut").mkdir()
    f = tmp_path / "Hut/room.json"
    f.write_text(json.dumps({"reserves": [{"role": "mark", "extent": [1, 1, 0]}, {"role": "bed", "extent": [1, 2, 1]}]}))
    told = kit_stills.mended(tmp_path / "Hut")
    assert len(told) == 2 and "mark" in told[0] and "shell" in told[1]
    rec = json.loads(f.read_text())
    assert rec["shell"] == "Hut" and [q["role"] for q in rec["reserves"]] == ["bed"]


def test_a_fire_too_small_for_any_flame_is_drawn_with_the_nearest_and_told():
    fire = {"id": "bowl", "kind": "brazier", "at": [0, 0, 0], "width": 0.42, "light": True}
    candle = {"id": "c", "kind": "candle", "at": [0, 0, 0], "light": True}
    assert kit_stills.fires_to_draw([candle], "town", "Hut") == ([candle], [])
    drawn, told = kit_stills.fires_to_draw([fire, {**fire, "id": "odd", "kind": "sun"}], "town", "Hut")
    assert [(f["id"], f["width"]) for f in drawn] == [("bowl", .6)]
    assert "nearest flame" in told[0] and "without a fire" in told[1]


def test_a_still_of_an_earlier_run_is_no_picture_of_a_room_that_broke(tmp_path, monkeypatch):
    import os
    monkeypatch.setattr(kit_stills.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(kit_stills, "BASE", tmp_path / "stills")
    monkeypatch.setattr(kit_stills, "eyes", lambda *a: [])
    (tmp_path / "stills/show-x").mkdir(parents=True)
    for room, when in (("Hall", 2000), ("Cave", 500)):
        (at := tmp_path / ".argonia/scratch/furnish/show-x" / room).mkdir(parents=True)
        (at / "view1.jpg").write_bytes(b"\xff\xd8")
        os.utime(at / "view1.jpg", (when, when))
    assert kit_stills.gather("show-x", "show-x", tmp_path, ["Hall", "Cave"], 1000) == ["Cave"]
    assert json.loads((tmp_path / "stills/show-x/pictures/pictures.json").read_text())["Cave"] == []
