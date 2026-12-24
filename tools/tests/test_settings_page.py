"""The player's settings page "Argonia": the MCM menu, its defaults and the script that applies it name the same three
settings, and the cities shown on the map are the province's major cities."""
import configparser
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CFG = REPO / "mcm" / "MCM" / "Config" / "Argonia"


def test_menu_defaults_and_script_agree():
    cfg = json.loads((CFG / "config.json").read_text())
    assert cfg["modName"] == "Argonia"  # MCM Helper finds the menu by the plugin's name, Argonia.esp
    menu = {o["id"] for o in cfg["content"] if o["type"] == "toggle"}
    ini = configparser.ConfigParser()
    ini.optionxform = str
    ini.read(CFG / "settings.ini")
    defaults = {f"{k}:{s}": v for s in ini.sections() for k, v in ini[s].items() if k.startswith("b")}
    script = set(re.findall(r'GetModSettingBool\("([^"]+)"\)', (REPO / "papyrus" / "ARG_Settings.psc").read_text()))
    assert menu == set(defaults) == script == {"bQuestMarkers:Main", "bCompassBar:Main", "bCitiesOnMap:Main"}
    # quest markers off (owner, 2026-12-12), cities shown; the compass bar off (Simple Compass Hud Widget's dial)
    assert {k for k, v in defaults.items() if v == "0"} == {"bCompassBar:Main", "bQuestMarkers:Main"}


def test_map_never_offers_fast_travel():
    """The map never offers fast travel and no switch turns it on (owner, #128); boats turn it on for their trip."""
    script = (REPO / "papyrus" / "ARG_Settings.psc").read_text()
    assert "Game.EnableFastTravel(false)" in script and "bFastTravel" not in script
    assert "Game.EnableFastTravel(true)" in (REPO / "papyrus" / "TIF_ARG_BoatTravel.psc").read_text()


def test_stack_lays_quest_markers_off():
    """The play machine's SkyrimPrefs.ini starts with quest markers off on the map and in the world (owner, 2026-12-12)."""
    stack = (REPO / "infra" / "gpu-box" / "stack.ps1").read_text()
    m = re.search(r"'GamePlay' @\{([^}]*)\}", stack)
    assert m and "'bShowQuestMarkers' = 0" in m.group(1) and "'bShowFloatingQuestMarkers' = 0" in m.group(1)


def test_cities_are_the_major_cities():
    cities = json.loads((REPO / "newworld" / "sources" / "map" / "cities_on_map.json").read_text())["cities"]
    rows = [r for f in (REPO / "newworld" / "sources" / "research" / "places").glob("*.json")
            for r in json.loads(f.read_text())["records"]]
    major = {r["id"] for r in rows if r.get("importance") == 5 and (r.get("population") or 0) >= 60}
    assert sorted(cities) == sorted(major) and len(cities) == 8


def test_roll_distance_slider():
    """The roll distance slider (owner, 2026-12-13): 10% to 150% in steps of 5, default 80 (#126, 2026-12-14), read by our SKSE plugin
    under the key core/roll.h names."""
    cfg = json.loads((CFG / "config.json").read_text())
    s = next(o for o in cfg["content"] if o.get("id") == "fRollDistance:Main")
    v = s["valueOptions"]
    assert s["type"] == "slider" and (v["min"], v["max"], v["step"], v["sourceType"]) == (10, 150, 5, "ModSettingFloat")
    ini = configparser.ConfigParser()
    ini.optionxform = str
    ini.read(CFG / "settings.ini")
    assert ini["Main"]["fRollDistance"] == "80"
    assert 'kKey = "fRollDistance"' in (REPO / "skse/ArgoniaDodgeBuffer/core/roll.h").read_text()


def test_the_script_reads_its_marker_lists_from_records_never_properties():
    """A save keeps a script's property values, so the lists are FormList records read by their ids each time."""
    script = (REPO / "papyrus" / "ARG_Settings.psc").read_text()
    ids = json.loads((REPO / "plugin" / "questform-formids.json").read_text())
    block = next(v for k, v in _walk(ids) if isinstance(v, dict) and "flst:ARG_CitiesOnMap" in v)
    # Cities stays declared, for the saves that hold it, and is read nowhere
    code = "\n".join(ln.split(";")[0] for ln in re.sub(r"\{.*?\}", "", script, flags=re.S).splitlines())
    assert re.findall(r".*\bCities\b.*", code) == ["ObjectReference[] Property Cities Auto"]
    assert f'GetFormFromFile({int(block["flst:ARG_CitiesOnMap"], 16):#x}, "Argonia.esp")' in script
    assert f'GetFormFromFile({int(block["flst:ARG_MapMarkersRetired"], 16):#x}, "Argonia.esp")' in script
    assert "ArgoniaLocalMap.HideIfUnfound" in script


def _walk(d):
    for k, v in d.items():
        yield k, v
        if isinstance(v, dict):
            yield from _walk(v)
