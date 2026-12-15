"""The rootworm ride is told as a journey (fade, shake, text); boat and coach lines move at once."""
import re
from pathlib import Path

from tools.places import build as B

ROOT = Path(__file__).resolve().parents[2]


def test_rootworm_has_journey_and_others_none():
    lines = B.TRAVEL["lines"]
    assert lines["rootworm"]["journey"].startswith("The rootworm takes you into its mouth.")
    assert lines["rootworm"]["shake"] == 0.5
    assert "journey" not in lines["boat"] and "journey" not in lines["coach"]


def test_imods_are_the_measured_skyrim_forms():
    assert B.TRAVEL_IMODS == {"FadeOut": "Skyrim.esm:0F756D", "FadeHold": "Skyrim.esm:0F756E",
                              "FadeBack": "Skyrim.esm:0F756F"}


def test_script_reads_the_properties_boat_cs_writes():
    psc = (ROOT / "papyrus" / "TIF_ARG_BoatTravel.psc").read_text()
    cs = (ROOT / "tools" / "ArgoniaPlaces" / "Build" / "Boat.cs").read_text()
    for prop in ("Journey", "FadeOut", "FadeHold", "FadeBack", "ShakeStrength"):
        assert re.search(rf"Property {prop}\b", psc)
    for prop in ("Journey", "ShakeStrength"):
        assert f'"{prop}"' in cs
    assert "FadeHold.Remove()" in psc and "Game.ShakeCamera(None" in psc
