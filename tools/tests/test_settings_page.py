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
    defaults = {f"{k}:{s}": v for s in ini.sections() for k, v in ini[s].items()}
    script = set(re.findall(r'GetModSettingBool\("([^"]+)"\)', (REPO / "papyrus" / "ARG_Settings.psc").read_text()))
    assert menu == set(defaults) == script == {"bQuestMarkers:Main", "bCompassBar:Main", "bFastTravel:Main", "bCitiesOnMap:Main"}
    # markers on, fast travel on, cities shown; the compass bar off (Simple Compass Hud Widget's dial instead)
    assert {k for k, v in defaults.items() if v == "0"} == {"bCompassBar:Main"}


def test_cities_are_the_major_cities():
    cities = json.loads((REPO / "newworld" / "sources" / "map" / "cities_on_map.json").read_text())["cities"]
    rows = [r for f in (REPO / "newworld" / "sources" / "research" / "places").glob("*.json")
            for r in json.loads(f.read_text())["records"]]
    major = {r["id"] for r in rows if r.get("importance") == 5 and (r.get("population") or 0) >= 60}
    assert sorted(cities) == sorted(major) and len(cities) == 8
