"""The soundtrack's data: every slot has its reference and feel, prompts name no source, and the music records'
data (records.json) names only real slots, covers every atmosphere class and fits its idspace row."""
import json
import re
from pathlib import Path

from tools.newworld import idspace

REPO = Path(__file__).resolve().parents[2]
MUSIC = REPO / "newworld/sources/music"
PIECES = json.loads((MUSIC / "pieces.json").read_text())
RECORDS = json.loads((MUSIC / "records.json").read_text())
CS = (REPO / "tools/ArgoniaPlugin/NewWorldMusic.cs").read_text()
SLOTS = [p["id"] for p in PIECES["pieces"]]


def test_every_piece_names_its_reference_and_feel():
    for p in PIECES["pieces"]:
        if p["role"] in ("city music", "town music", "hall music", "tavern music"):   # written from the place's record: its brief and its three layers
            assert len(p["brief"]) > 60 and set(p["hierarchy"]) == {"game", "region", "own"}, p["id"]
            continue
        if "excerpt" in p:   # cut from another slot's file: that slot carries the reference
            assert len(p["feel"]) > 60, p["id"]
            continue
        assert p["reference"]["title"] and p["reference"]["length"], p["id"]
        assert len(p["feel"]) > 60, p["id"]


def test_prompts_never_name_the_reference():
    banned = {"morrowind", "soule", "vvardenfell", "vivec", "dunmer", "nerevar", "elder scrolls", "bethesda"}
    # a one-word title ("Ambush", "Triumphant") is an ordinary word a brief may use; longer titles never appear
    titles = {t for p in PIECES["pieces"] if "reference" in p and " " in (t := p["reference"]["title"].lower())}
    for p in PIECES["pieces"]:
        prompt = (p["axes"] + " " + PIECES["style"]).lower()
        assert not [w for w in banned | titles if w in prompt], p["id"]


def test_records_name_only_slots_and_cover_every_class():
    named = [s for k in ("night", "combat", "boss", "death", "levelup", "discovery") for s in RECORDS[k]]
    named += [s for v in RECORDS["day"].values() for s in v]
    # level-up: the UI sound plays our sting; the level-up music type adds nothing in the new world
    assert RECORDS["levelup"] == ["music-levelup"] and RECORDS["levelup_sound"] in SLOTS and "057B44" in CS
    assert set(named) <= set(SLOTS)
    classes = {v[0] for v in json.loads((REPO / "newworld/sources/atmosphere/regions.json").read_text())["regions"].values()}
    assert classes <= set(RECORDS["day"]) and RECORDS["world"] in RECORDS["day"]
    assert all(RECORDS["day"].values()) and RECORDS["night"] and RECORDS["combat"]


def test_ids_fit_the_music_row():
    lo, hi = idspace.SPAN["music"]
    const = {k: int(v, 16) for k, v in re.findall(r"(IdTrack|IdNight|IdType|IdEnd) = 0x([0-9A-F]+)", CS)}
    assert const["IdTrack"] == lo and const["IdEnd"] == hi
    assert const["IdTrack"] + len(SLOTS) <= const["IdNight"] and const["IdNight"] + len(SLOTS) <= const["IdType"]
    assert const["IdType"] + len(RECORDS["day"]) - 1 <= hi


def test_an_excerpt_is_cut_from_another_slot_with_clean_fades():
    import sys
    sys.path.insert(0, str(REPO / "tools/newworld/music"))
    import soundtrack
    for p in PIECES["pieces"]:
        for ex in ([p["excerpt"]] if "excerpt" in p else []) + [a["excerpt"] for a in p.get("alternatives", []) if "excerpt" in a]:
            assert ex["of"] in SLOTS and ex["of"] != p["id"] and "excerpt" not in next(q for q in PIECES["pieces"] if q["id"] == ex["of"])
            # Skyrim's level-up: the UI sound about 4 s + 4 s, the music 18.7-19.3 s
            length = (7, 9.5) if p["id"] == "sting-levelup" else (17.5, 20.5)
            assert length[0] <= ex["end_s"] - ex["start_s"] <= length[1], p["id"]
            assert 0.03 <= ex["fade_in_s"] <= 0.08 and 3 <= ex["fade_out_s"] <= 5
    args = soundtrack.excerpt_filter({"of": "theme", "start_s": 129.5, "end_s": 137.5, "fade_in_s": 0.05, "fade_out_s": 4.0})
    assert args[1] .startswith("afade=t=in:st=0:d=0.05,afade=t=out:st=4.0:d=4.0,loudnorm")
    assert soundtrack.excerpt_input({"start_s": 129.5, "end_s": 137.5}) == ["-ss", "129.5", "-t", "8.0"]


def test_a_cut_excerpt_is_audible_and_silence_is_refused(tmp_path):
    """The seek is on the input, so the fades run on the cut's own clock; an output-side seek came out silent."""
    import shutil
    import subprocess
    import sys
    import pytest
    sys.path.insert(0, str(REPO / "tools/newworld/music"))
    import soundtrack
    if not shutil.which(soundtrack.FFMPEG):
        pytest.skip("no ffmpeg")
    src = tmp_path / "src.wav"
    subprocess.run([soundtrack.FFMPEG, "-v", "error", "-f", "lavfi", "-i", "anoisesrc=color=pink:duration=30",
                    str(src)], check=True)
    out = tmp_path / "cut.wav"
    soundtrack.convert(src, out, None, {"start_s": 20, "end_s": 28, "fade_in_s": 0.05, "fade_out_s": 4})
    assert soundtrack.audible(*soundtrack.loudness(out))
    assert not soundtrack.audible(-70.0, -200.0)


def test_the_music_is_built_to_skyrims_exploration_loudness():
    """Skyrim's exploration tracks measure -21.7 to -23.6 LUFS (docs/design/music.md); ours sit in that range, so the
    music stands against the soundscape as Skyrim's does (decision 0034), and the soundscape's levels say the same."""
    import sys
    sys.path.insert(0, str(REPO / "tools/newworld/music"))
    import soundtrack
    from tools.newworld import soundscape
    assert -23.6 <= soundtrack.TARGET_LUFS <= -21.7
    assert soundscape.LEVELS["music_lufs"] == soundtrack.TARGET_LUFS


def test_a_slot_with_its_own_target_is_built_and_checked_at_that_loudness(tmp_path):
    """A deliberately quiet slot (`target_lufs`) is converted to its own level, and check measures it against that
    level, not the shared target."""
    import shutil
    import subprocess
    import sys
    import pytest
    sys.path.insert(0, str(REPO / "tools/newworld/music"))
    import soundtrack
    if not shutil.which(soundtrack.FFMPEG):
        pytest.skip("no ffmpeg")
    targets = soundtrack.targets()
    assert targets["theme"] == soundtrack.TARGET_LUFS
    quiet = next(p for p in PIECES["pieces"] if "target_lufs" in p)
    assert targets[quiet["id"]] == quiet["target_lufs"] < soundtrack.TARGET_LUFS
    src = tmp_path / "src.wav"
    subprocess.run([soundtrack.FFMPEG, "-v", "error", "-f", "lavfi", "-i", "anoisesrc=color=pink:duration=20:amplitude=0.5",
                    str(src)], check=True)
    out = tmp_path / "quiet.wav"
    soundtrack.convert(src, out, None, None, soundtrack.TARGET_LUFS - 8)
    lufs, peak = soundtrack.loudness(out)
    assert abs(lufs - (soundtrack.TARGET_LUFS - 8)) < 1
    assert soundtrack.audible(lufs, peak, soundtrack.TARGET_LUFS - 8)
    assert not soundtrack.audible(lufs, peak)


def test_every_city_and_town_has_its_piece_and_the_ids_fit():
    places = [json.loads(l) for l in (REPO / "newworld/story/data/db/place.jsonl").read_text().splitlines()]
    cities = {p["id"] for p in places if p["place_kind_id"] == "city"}
    town_regions = {p["region_id"] for p in places if p["place_kind_id"] == "town"}
    assert set(RECORDS["cities"]) == cities and set(RECORDS["towns"]) == town_regions
    assert set(RECORDS["cities"].values()) | set(RECORDS["towns"].values()) <= set(SLOTS)
    by = {p["id"]: p for p in PIECES["pieces"]}
    for slot in list(RECORDS["cities"].values()) + list(RECORDS["towns"].values()):
        p = by[slot]
        assert p.get("pending") or (p["kept"] and abs(p["measured"]["lufs"] + 12) < 4), slot
        assert p.get("pending") or p["measured"]["nearest_region_piece"] >= 0.2, slot   # the floor for distinct (music.md)
        # the region layer of the hierarchy is the region's class colour, word for word in the prompt
        assert p["hierarchy"]["region"] in p["axes"], slot
    # every piece's prompt differs from every other's (each place its own identity)
    assert len({by[s]["axes"] for s in RECORDS["cities"].values()}) == len(cities)
    const = {k: int(v, 16) for k, v in re.findall(r"(IdType|IdPlaceRegion|IdPlaceRegionEnd) = 0x([0-9A-F]+)", CS)}
    assert const["IdType"] + len(RECORDS["day"]) + len(cities) + len(town_regions) <= const["IdPlaceRegion"]
    assert const["IdPlaceRegion"] + len(cities) + sum(1 for p in places if p["place_kind_id"] == "town") - 1 <= const["IdPlaceRegionEnd"]
    assert const["IdPlaceRegionEnd"] <= idspace.SPAN["music"][1]


def test_a_place_type_at_the_lands_priority_fails_the_read_back():
    from tools.newworld.music import readback
    H = {"regions": [{"edid": "ANW_RegionMus_x", "music": "ANW_MUSPlace_x"}],
         "music_types": {"ANW_MUSExplore_a": {"priority": 49}, "ANW_MUSPlace_x": {"priority": 49}}}
    assert not readback.priority_row(H, {"ANW_RegionMus_x": "city-x"})[2]
    H["music_types"]["ANW_MUSPlace_x"]["priority"] = 48
    assert readback.priority_row(H, {"ANW_RegionMus_x": "city-x"})[2]


def test_the_start_and_dungeon_types_are_read_back():
    from tools.newworld.music import readback
    assert not readback.start_row({"music_types": {}})[2]
    tr = lambda s: {"type": "SingleTrack", "file": f"Data\\Music\\argonia\\{s}.wav"}
    H = {"music_types": {"ANW_MUSStart": {"priority": 1, "tracks": [tr("theme")]},
                         "ANW_MUSDungeon": {"priority": 50, "tracks": [tr("explore-night")]}}}
    assert readback.start_row(H)[2]
    H["music_types"]["ANW_MUSDungeon"]["tracks"].append({"type": "SingleTrack", "file": "\\Data\\Music\\Dread\\x.wav"})
    assert not readback.start_row(H)[2]


def test_a_cell_inside_a_border_without_a_soundscape_fails():
    from tools.newworld.music import readback
    H = {"regions": [{"edid": "ANW_Region_a", "sound_priority": 50}, {"edid": "XBorderRegion", "sound_priority": None}]}
    cells = {"1,1": {"regions": "ANW_Region_a;XBorderRegion"}, "2,2": {"regions": "ANW_Region_a"}}
    assert readback.soundscape_row(H, cells)[2]
    cells["3,3"] = {"regions": "XBorderRegion"}
    assert not readback.soundscape_row(H, cells)[2]


def test_the_main_menu_plays_the_theme_slot():
    ps = (Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.ps1").read_text()
    want = "\\" + RECORDS["files"].replace("{slot}", RECORDS["start"])
    assert f"'sMainMenuMusic' = '{want}'" in ps


def test_the_ids_of_the_dungeon_and_start_types_fit_the_music_row():
    const = {k: int(v, 16) for k, v in re.findall(r"(IdPlaceRegionEnd|IdDungeon|IdStart) = 0x([0-9A-F]+)", CS)}
    assert const["IdPlaceRegionEnd"] < const["IdDungeon"] < const["IdStart"] <= idspace.SPAN["music"][1]


def test_every_scripted_arrival_makes_a_region_weather_active():
    # region sounds play by the current weather's kind; a scripted move (CenterOnCell, the start's MoveTo) sets none
    root = Path(__file__).resolve().parents[2] / "papyrus"
    for name, move in (("ANW_TravelPage.psc", "Debug.CenterOnCell"), ("ANW_TravelGive.psc", "Game.ShowRaceMenu")):
        src = (root / name).read_text()
        after = src[src.index(move):]
        assert "Weather.FindWeather(0)" in after and "SetActive(False, False)" in after, name


def test_a_place_cell_plays_its_music_only_when_the_cell_sets_it():
    # the engine plays the world's type over a region's music outdoors (Helstrom, 2026-12-03): a cell listing the
    # place's region but setting no music of its own (XCMO) fails; the same cell setting the place's type passes
    from tools.newworld.music import readback
    track = {"edid": "ANW_MUS_city_x", "type": "SingleTrack", "file": "Music/argonia/city-x.wav", "conds": []}
    H = {"regions": [{"edid": "ANW_RegionMus_x", "music": "ANW_MUSPlace_x", "sound_priority": 60},
                     {"edid": "ANW_Region_land", "music": "ANW_MUSExplore_a", "sound_priority": 50}],
         "music_types": {"ANW_MUSPlace_x": {"priority": 48, "tracks": [track]}, "ANW_MUSExplore_a": {"priority": 49}},
         "world": {"form_key": "000800:W", "music": "ANW_MUSExplore_a"}}
    cell = {"regions": "ANW_Region_land;ANW_RegionMus_x"}
    has = lambda key: True
    assert not readback.place_rows(H, {(0, 0): cell}, has, {"ANW_RegionMus_x": "city-x"})[0][2]
    cell["music"] = "ANW_MUSPlace_x"
    assert readback.place_rows(H, {(0, 0): cell}, has, {"ANW_RegionMus_x": "city-x"})[0][2]
    assert readback.cell_music(H, cell) == "ANW_MUSPlace_x"


def test_the_music_stage_sets_each_place_cell_s_own_music():
    assert re.search(r"foreach \(var c in touched\)\s*\{[^}]*c\.Music\.SetTo\(placeType\)", CS)


def test_a_region_with_music_and_no_area_fails_the_read_back():
    from tools.newworld.music import readback
    H = {"regions": [{"edid": "ANW_Region_a", "music": "ANW_MUSExplore_a", "areas": 0}]}
    cells = {(0, 0): {"regions": "ANW_Region_a"}}
    assert not readback.area_row(H, cells)[2]
    H["regions"][0]["areas"] = 1
    assert readback.area_row(H, cells)[2]


def test_the_builders_draw_every_region_s_area_from_its_cells():
    cs = (REPO / "tools/ArgoniaPlugin/RegionAreas.cs").read_text()
    assert "RegionPointListData" in cs and "BorderRegion" in cs
    for f in ("NewWorld.cs", "NewWorldWorldspaces.cs"):
        assert "RegionAreas.Lay(mod)" in (REPO / "tools/ArgoniaPlugin" / f).read_text()


def test_a_place_s_cells_are_left_out_of_the_region_s_map_named_area():
    """Inside a map-named region's area the game names the region, not the cell's location (the places deploy's
    start proof at ANWHelstrom read 'Murkwood'); a place's cells stay out of its region's areas."""
    cs = (REPO / "tools/ArgoniaPlugin/RegionAreas.cs").read_text()
    assert "PlaceCell(c, r.FormKey)" in cs and "c.Location" in cs and "Map?.Name" in cs


def test_skyrims_default_music_in_one_of_our_interiors_fails_the_read_back():
    """#128: Skyrim's combat music in the Karsh-Naal long house and its level-up music on the opening barge, rooms where
    GetInWorldspace never holds. The world-only guard fails the interior row; the interior clause passes it."""
    from tools.newworld.music import readback
    W, P = "000800:ArgoniaNewWorld.esm", readback.PLAYER
    Q = "090000:ArgoniaNewWorld.esm"
    c = lambda fn, v, o=False, **k: {"fn": fn, "op": "EqualTo", "value": v, "or": o, "runon": "Reference" if fn != "GetQuestRunning" else "Subject",
                                    "reference": P if fn != "GetQuestRunning" else None, **k}
    tr = lambda e, conds: {"edid": e, "type": "SingleTrack", "file": f"Data\\Music\\x\\{e}.wav", "conds": conds}
    old = {"MUSCombat": {"tracks": [tr("ANW_MUS_c", [c("GetInWorldspace", 1, world=W)]), tr("MUSCombat01", [c("GetInWorldspace", 0, world=W)])]}}
    has = lambda k: True
    rows = readback.interior_rows({"music_types": old}, W, has)
    assert not rows[0][2] and "MUSCombat01" in rows[0][3]
    ours = [c("GetInWorldspace", 1, True, world=W), c("IsInInterior", 1), c("GetInWorldspace", 1, True, world=W), c("GetQuestRunning", 1, quest=Q)]
    theirs = [c("GetInWorldspace", 0, world=W), c("IsInInterior", 0, True), c("GetQuestRunning", 0, quest=Q)]
    new = {"MUSCombat": {"tracks": [tr("ANW_MUS_c", ours), tr("MUSCombat01", theirs)]},
           "ANW_MUSDungeon": {"tracks": [tr("ANW_MUS_d", ours)]}}
    assert readback.interior_rows({"music_types": new}, W, has)[0][2]
    assert readback.interior_rows({"music_types": new}, W, has)[-1][2]
    # outdoors in our world ours play and Skyrim's do not; in Skyrim's world the reverse
    assert readback.plays_in(new["MUSCombat"]["tracks"][0], W, has) and not readback.plays_in(new["MUSCombat"]["tracks"][1], W, has)
    assert readback.plays_in(new["MUSCombat"]["tracks"][1], "00003C:Skyrim.esm", has)


def test_skyrims_other_stings_and_interface_sounds_play_our_slots():
    """#128 item 54: MUSReward, MUSDungeonCleared, MUSStinger, MUSSpecialWordOfPower and the interface's musical sounds
    (UIStartNewGame, the quest and objective, skill and learning sounds) each name a made slot of ours."""
    stings, ui = RECORDS["stings"], RECORDS["ui_sounds"]
    assert {"07F810", "10963F", "0950D0", "017415"} <= set(stings)
    assert {"0B5691", "03C7D0", "03C7D1", "03D127", "0BEE60", "03C7CF", "0ABEF4", "0ECF93", "068D83", "068D8A"} <= set(ui)
    made = {p["id"] for p in PIECES["pieces"] if not p.get("pending")}
    assert {s for v in stings.values() for s in v} | set(ui.values()) <= made
    assert all(p["role"].startswith("sting") and p.get("cut_s") for p in PIECES["pieces"] if p["id"] in set(ui.values()))


PLUGIN_CS = sorted((REPO / "tools/ArgoniaPlugin").glob("*.cs"))
MASTER_READ = re.compile(r"CreateFromBinaryOverlay\((?=[^;]*(?:\.esm\"|\bf\b\)|ModKey\.FileName))[^;]*?\)\)?")


def test_a_master_is_read_with_its_strings_settled():
    """A localized master (Skyrim.esm, Update.esm, the DLC) opened with no read parameters makes Mutagen look for the
    game's plugin listings when a record's text is touched, which Linux has not got: the `esm` stage died so on
    UISkillIncreaseSD. Every read of a master names Survey.NoStrings (reads) or Survey.Localized / ForeignCopy.Plugin
    (copies)."""
    bad = [f"{p.name}: {m.group(0)[:90]}" for p in PLUGIN_CS for m in MASTER_READ.finditer(p.read_text())
           if "Survey." not in p.read_text()[m.start():m.start() + 260].split(";")[0]]
    assert not bad, bad


def test_music_overrides_copy_the_winner_through_foreign_copy():
    assert "CreateFromBinaryOverlay" not in CS
    assert 'fc.Plugin("Skyrim.esm")' in CS
    assert "sky.SoundDescriptors.First" not in CS and "sky.MusicTypes.First(m => m.FormKey == fk)" not in CS


def test_the_small_world_judges_its_own_places():
    """The read-back's city and town rows judge the world's own places table: the province holds them all, the small
    world's block only its own (often none), so a block with no city or town passes them instead of failing 0/21."""
    from tools.newworld import small, verify  # noqa: F401  verify loads the read-back, so the reroot reaches it
    from tools.newworld.music import readback
    assert len(readback.expected_places()) >= 10
    with small.rerooted(root=Path(small.ROOT)):
        small_db = readback.DB
    assert small_db == Path(small.ROOT) / "db"
    assert readback.place_rows({}, {}, lambda k: True, {})[0][2]
    assert readback.priority_row({}, {})[2]
