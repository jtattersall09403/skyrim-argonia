"""The barks: the voice-file check and path rule (tools/places/voices.py), and the C# condition filter and path rule
(Barks.cs `barkstest`)."""
import shutil
import subprocess
from pathlib import Path

import pytest

from tools.places import voices

LINE = {"from": "sound/voice/king of the murkmire.esp/alpamaleargonianyoung/kotmdialog_kotmgenerichell_006b0c6d_1.fuz",
        "to": "sound/voice/argonianwplaces.esp/anw_kotm_alpamaleargonianyoung/anwpbarks_anwpgenerichell_00000812_1.fuz",
        "voice": "ANW_KotM_ALPAMaleArgonianYoung", "quest": "ANWPBarks", "topic": "ANWPGenericHello", "info": "000812",
        "response": 1}


def _manifest(**over):
    return {"plugin": "ArgoniaNWPlaces.esp", "lines": [{**LINE, **over}]}


def test_path_rule():
    assert voices.voice_path("King of the Murkmire.esp", "ALPAMaleArgonianYoung", "KoTMDialogueGeneric",
                             "KoTMGenericHello", 0x6B0C6D, 1) == LINE["from"]


def test_check_passes_when_every_source_is_there(tmp_path):
    (tmp_path / LINE["from"]).parent.mkdir(parents=True)
    (tmp_path / LINE["from"]).write_bytes(b"x")
    assert voices.check(_manifest(), tmp_path) == []


def test_check_fails_on_a_missing_source(tmp_path):
    assert [m for m in voices.check(_manifest(), tmp_path) if m.startswith("no source file")]


def test_check_fails_on_a_path_off_the_rule(tmp_path):
    (tmp_path / LINE["from"]).parent.mkdir(parents=True)
    (tmp_path / LINE["from"]).write_bytes(b"x")
    bad = voices.check(_manifest(to=LINE["to"].replace("anwpgenerichell", "anwpgenerichello")), tmp_path)
    assert bad and bad[0].startswith("path rule")


def test_the_script_copies_every_line():
    s = voices.script(_manifest())
    assert "anwpbarks_anwpgenerichell_00000812_1.fuz" in s and "argonia-voices" in s


@pytest.mark.skipif(not shutil.which("dotnet") and not (Path.home() / ".dotnet/dotnet").exists(), reason="no dotnet")
def test_the_filter_and_path_rule_in_the_build():
    from tools.places import build
    build.build_tool()
    r = subprocess.run(["dotnet", str(build.TOOL), "barkstest"], env=build.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "FAIL" not in r.stdout
