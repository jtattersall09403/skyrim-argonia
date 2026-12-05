"""The proving ground's block proof is laid only for an agent's walk (stack.ps1 -Proof, walk_ready.sh --proof): the
stations plugin and the recorder never reach the owner's cards, whose stack list stays the four plugins of ours.
Text checks of the scripts; no machine."""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GPU = REPO / "infra/gpu-box"


def _ours(stack: str) -> list[str]:
    """The plugins of ours `on` lays with no switch given: every OursPlugins row not behind `if ($Proof)`."""
    rows = []
    for line in stack.splitlines():
        m = re.search(r"OursPlugins \+?= @?\(?@\{ name = '([^']+)'", line)
        if m and "$Proof" not in line:
            rows.append(m.group(1))
    return rows


def test_the_owners_stack_list_is_unchanged():
    s = (GPU / "stack.ps1").read_text()
    assert _ours(s) == ["Argonia.esp", "ArgoniaNewWorld.esm", "ArgoniaNWPlaces.esp", "ArgoniaScenes.esp"]
    assert "if ($Proof) { $OursPlugins += @{ name = 'ArgoniaProvingGround.esp'" in s
    assert "if ($Proof) { \"$Root\\ours\\derived-proof\" }" in s


def test_proof_needs_the_hand_and_the_new_world():
    s = (GPU / "stack.ps1").read_text()
    assert "$Proof = $Proof -and $Hand -and $World -eq 'NewWorld'" in s
    # the switch is computed before either list reads it
    assert s.index("$Proof = $Proof -and") < s.index("if ($Proof) { $OursPlugins")
    assert s.index("$Proof = $Proof -and") < s.index("$Derived = @(")


def test_the_owners_cards_pass_neither_hand_nor_proof():
    for app in json.loads((GPU / "sunshine-apps.json").read_text())["apps"]:
        assert "-Proof" not in app.get("cmd", "") and "-Hand" not in app.get("cmd", "")


def test_the_switch_reaches_the_lay_through_the_card():
    s = (GPU / "stack.ps1").read_text()
    assert "-Hand:$Hand -Proof:$Proof @sh" in s  # menu -> card
    assert "-Hand:$Hand -Proof:$Proof\n" in s     # card -> on
    py = (GPU / "stack.py").read_text()
    assert 'world += " -Proof" if getattr(a, "proof", False)' in py


def test_walk_ready_stages_and_lays_the_proof_only_when_asked():
    w = (REPO / "tools/ingame/walk_ready.sh").read_text()
    assert '[ -z "$proof" ] || "$gpu/proof_plugin.sh"' in w
    assert w.count("--hand $proof") == 2
    p = (GPU / "proof_plugin.sh").read_text()
    assert "ours\\derived-proof" in p and "ours/proof/ArgoniaProvingGround.esp" in p
    assert "SKSE_TARGET=ArgoniaRecorder" in p
