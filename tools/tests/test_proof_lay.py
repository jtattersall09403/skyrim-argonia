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
    # the marker plugin is laid only where its file is present, straight after the world file (84877a5b3)
    assert _ours(s) == ["Argonia.esp", "ArgoniaNewWorld.esm", "ArgoniaMapMarkers.esp", "ArgoniaNWPlaces.esp", "ArgoniaScenes.esp"]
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
    # the new game wakes at the opening's start for every lay; the proof's walk is then taken to the proving ground
    assert "if [ -z \"$proof\" ]; then\n    hand ng-menu" not in w and "hand ng-menu -Console showracemenu" in w
    assert "-Console 'coc anwprovingground'" in w
    p = (GPU / "proof_plugin.sh").read_text()
    assert "ours\\derived-proof" in p and "ours/proof/ArgoniaProvingGround.esp" in p
    assert "SKSE_TARGET=ArgoniaRecorder" in p


def test_a_green_stations_plugin_is_kept_outside_the_tree(tmp_path, monkeypatch):
    from tools.questform.provingground import stations
    monkeypatch.setattr(stations, "KEPT", tmp_path / "kept")
    esp = tmp_path / "ArgoniaProvingGround.esp"
    esp.write_bytes(b"TES4 stations")
    forms = tmp_path / "forms"
    forms.mkdir()
    (forms / "pg01.json").write_text("{}")
    to = stations.keep(esp, forms)
    assert to.parent == tmp_path / "kept" and to.read_bytes() == b"TES4 stations"
    latest = json.loads((tmp_path / "kept/latest.json").read_text())
    assert latest["esp"] == str(to) and latest["forms"] == ["pg01"]
    assert "latest.json" in (GPU / "proof_plugin.sh").read_text()


def test_a_station_waiting_for_its_spots_never_blocks_the_build(monkeypatch, capsys):
    from tools.questform.provingground import stations
    monkeypatch.setenv("PG_SEEDING", "1")
    for name in ("site_faults", "base_faults", "existing_faults", "spot_faults"):
        monkeypatch.setattr(stations, name, lambda: [])
    real = stations.build

    def build(st):
        if st["id"] == "pg01":
            stations.NEEDS.append("post 99 has no `at` spot in posts.json")
        return real(st)
    monkeypatch.setattr(stations, "build", build)
    assert not [f for f in stations.faults() if "post 99" in f]
    assert "waits: post 99" in capsys.readouterr().err
    monkeypatch.delenv("PG_SEEDING")
    assert [f for f in stations.faults() if "post 99" in f]


def test_the_proof_lay_carries_the_stations_seq_file():
    # a start-game station's dialogue is offered on a new game only when a SEQ file names its quest (Seq.cs)
    staged = (GPU / "proof_plugin.sh").read_text()
    assert "plugin.sh seq" in staged and "argonia-proof/SEQ/" in staged and "+seq+" in staged
    assert re.search(r'^\s*seq\) tool seq "\$2" "\$3"', (REPO / "tools/ArgoniaPlugin/plugin.sh").read_text(), re.M)


def test_every_station_file_step_has_a_when_the_recorder_waits_on():
    # the recorder refuses a step with no `when`; a look-only step is written as a comment the walker reads
    for f in sorted((REPO / "tools/questform/provingground/expect").glob("*.txt")):
        steps = [ln for ln in f.read_text().splitlines() if ln.startswith(("step ", "when ", "expect "))]
        for i, ln in enumerate(steps):
            if ln.startswith("step "):
                assert i + 1 < len(steps) and steps[i + 1].startswith("when "), f"{f.name}: {ln}"


def test_the_proof_lay_carries_the_tree_s_generic_scripts():
    # a proof is keyed by the generic scripts its records attach: the walk must run the tree's, not the last deploy's
    staged = (GPU / "proof_plugin.sh").read_text()
    assert "records_jobs.sh}\" papyrus" in staged and "argonia-proof/Scripts/" in staged and "+scripts:" in staged
    assert "put \"$here/stack.ps1\" C:/argonia/infra/" in staged and "+stack:" in staged
    stack = (GPU / "stack.ps1").read_text()
    assert '$pex = @($pex | ? { $_.Name -notin $proofPex })' in stack


def test_a_new_game_waits_for_the_main_menu_and_proves_it_is_new():
    """walkready2, 2026-12-10: the menu's keys went before the plugin reported the main menu, Enter landed on Continue
    and the walk began in the last save (day 4) while the start said it was a new game."""
    w = (REPO / "tools/ingame/walk_ready.sh").read_text()
    new = w[w.index("for try in 1 2; do"):w.index("menu_open()")]
    assert new.index('field ng-wait menu') < new.index("hand ng-new -Keys S")
    assert "float(sys.argv[1]) < 1" in new and "NEW GAME FAILED" in new
