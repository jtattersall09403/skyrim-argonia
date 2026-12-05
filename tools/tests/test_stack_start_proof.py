"""The start proof passes only on the engine's evidence that the world was entered: a console save made after the coc
(the game refuses one at the main menu) whose header names the cell's place. A main menu that merely stood 90 s fails."""
import base64
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "infra" / "gpu-box"))
import stack  # noqa: E402


def wstr(s):
    b = s.encode("cp1252")
    return struct.pack("<H", len(b)) + b


def header(location, name="Prisoner"):
    body = struct.pack("<II", 12, 1) + wstr(name) + struct.pack("<I", 1) + wstr(location) + wstr("Morndas, 8:00")
    return b"TESV_SAVEGAME" + struct.pack("<I", len(body)) + body


def out(location=None, standing=True):
    lines = ["MAIN-MENU OK"]
    if standing:
        lines.append("STANDING: coc ANWHelstrom, 90 s, no popup or crash")
    if location is None:
        lines.append("SAVE: none written (the console save is refused at the main menu)")
    else:
        lines.append("SAVE HEADER " + base64.b64encode(header(location)).decode())
    return "\n".join(lines) + "\n"


def test_save_location_read():
    assert stack.save_location(header("Helstrom")) == "Helstrom"


def test_main_menu_that_stood_fails():
    ok, why = stack.start_proof_verdict(out(None), "ANWHelstrom", "Helstrom")
    assert not ok and "main menu reached, world not entered" in why


def test_world_entered_at_the_cell_passes():
    ok, why = stack.start_proof_verdict(out("Helstrom"), "ANWHelstrom", "Helstrom")
    assert ok and why.startswith("IN-WORLD OK")


def test_other_place_fails():
    ok, why = stack.start_proof_verdict(out("Whiterun"), "ANWHelstrom", "Helstrom")
    assert not ok and "not ours at ANWHelstrom" in why


def test_empty_location_fails():
    ok, why = stack.start_proof_verdict(out(""), "ANWHelstrom", "Helstrom")
    assert not ok and "world not entered" in why


def test_popup_or_crash_fails_before_the_save():
    ok, _ = stack.start_proof_verdict(out("Helstrom", standing=False), "ANWHelstrom", "Helstrom")
    assert not ok


def test_cell_label_from_the_travel_menu():
    assert stack.cell_label("ANWHelstrom") == "Helstrom"


def test_parse_fault_blocks_by_file_and_line():
    out = "PARSE stack.ps1:412 Missing closing '}' in statement block.\nCASE stack.ps1:9 $x and $X\npscheck: 2 faults\n"
    assert stack.parse_faults(out) == ["PARSE stack.ps1:412 Missing closing '}' in statement block."]


def test_advice_alone_passes():
    assert stack.parse_faults("SHADOW stack.ps1:50 $out hides $Out\npscheck: 1 faults\n") == []


def test_a_check_that_did_not_run_blocks():
    assert stack.parse_faults("ssh: connect to host timed out\n")[0].startswith("pscheck did not run")


def test_refused_save_in_a_world_is_named_apart_from_the_menu():
    ok, why = stack.start_proof_verdict(out(None) + "PAPYRUS LOG: 423 lines\n", "ANWHelstrom", "Helstrom")
    assert not ok and why.startswith("save refused in the world")
    ok, why = stack.start_proof_verdict(out(None) + "PAPYRUS LOG: 4 lines\n", "ANWHelstrom", "Helstrom")
    assert not ok and "main menu reached" in why


def test_survival_box_answered_no_before_the_save():
    # the box a coc from the main menu raises closes the console and refuses a save; Enter alone would answer Yes
    src = (Path(stack.__file__).with_name("stack.ps1")).read_text(encoding="utf-8")
    box = src.index("[Kb]::Key(0x0F, $false)")             # Tab: the choice moved to No
    assert src.index('"~save ArgoniaStartProof`n"') > box
    assert src.index('Send-Text "`n"', box) < src.index('"~save ArgoniaStartProof`n"')


def test_nothing_is_typed_at_a_main_menu_the_hand_plugin_reports():
    # an Enter at the main menu is Continue, which loads the last save: with the hand plugin's state saying the player
    # has no cell, the box is not answered and no save is typed
    src = (Path(stack.__file__).with_name("stack.ps1")).read_text(encoding="utf-8")
    gate = src.index("if ($atMenu) {")
    assert src.index("$atMenu = -not") < gate < src.index("[Kb]::Key(0x0F, $false)")
    bench = (Path(stack.__file__).with_name("bench_deploy.sh")).read_text()
    assert "MAIN MENU still standing" in bench


def test_our_world_or_another_place_of_ours_passes_and_says_which():
    ok, why = stack.start_proof_verdict(out("Argonia"), "ANWHelstrom", "Helstrom")
    assert ok and "our world 'Argonia'" in why
