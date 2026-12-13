"""infra/gpu-box/stack.ps1: a start the machine makes for itself (stack.py menu, run by the update's start proof and new
game) saves into ArgoniaMachineSaves, never the owner's Saves folder (owner, #124: "Don't overwrite my saves")."""
import pathlib
import re

PS = (pathlib.Path(__file__).resolve().parents[2] / "infra" / "gpu-box" / "stack.ps1").read_text()


def test_the_menu_start_runs_its_card_with_machine_saves():
    calls = re.findall(r"& \$PSCommandPath \$card [^\n]*", PS)
    assert calls and all("-MachineSaves" in c for c in calls)


def test_the_game_window_sets_the_save_folder_both_ways():
    body = PS[PS.index("function Set-GameWindow"):PS.index("function Focus-Skyrim")]
    assert re.search(r"'sLocalSavePath' = \$\(if \(\$MachineSaves\) \{ 'ArgoniaMachineSaves\\' \} else \{ 'Saves\\' \}\)", body)


def test_the_start_proof_looks_for_and_deletes_its_save_only_in_the_machine_folder():
    dirs = re.search(r"\$saveDirs = @\(([^)]*)\)", PS).group(1)
    assert "ArgoniaMachineSaves" in dirs and "\\Saves" not in dirs and "saves" not in dirs.replace("MachineSaves", "")
