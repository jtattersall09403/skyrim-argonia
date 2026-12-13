"""The lay never deletes the player's own settings in Data (MCM Helper's MCM\\Settings, a plugin's ini or json in
SKSE\\Plugins) that no mod lays, and says how many it left alone (card tool:update-wipes-mcm-settings)."""
import re
from pathlib import Path

PS1 = Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.ps1"


def test_the_lay_spares_the_players_settings():
    s = PS1.read_text()
    pat = re.search(r"\$playerSettings = '([^']+)'", s).group(1)
    rx = re.compile(pat, re.I)
    for rel in [r"\mcm\settings\argonia.ini", r"\skse\plugins\communityshaders\settingsuser.json",
                r"\skse\plugins\po3_tweaks.ini"]:
        assert rx.search(rel), rel
    for rel in [r"\meshes\a.nif", r"\mcm\config\argonia\settings.ini", r"\skse\plugins\x.dll"]:
        assert not rx.search(rel), rel
    gone = s[s.index("$gone = @("):s.index("$lay =@(")]
    assert "-match $playerSettings) { $playerKept++; continue }" in gone
    assert "player's settings: $playerKept file(s)" in s
