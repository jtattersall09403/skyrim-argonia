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
    assert not ok and "not at ANWHelstrom" in why


def test_empty_location_fails():
    ok, why = stack.start_proof_verdict(out(""), "ANWHelstrom", "Helstrom")
    assert not ok and "world not entered" in why


def test_popup_or_crash_fails_before_the_save():
    ok, _ = stack.start_proof_verdict(out("Helstrom", standing=False), "ANWHelstrom", "Helstrom")
    assert not ok


def test_cell_label_from_the_travel_menu():
    assert stack.cell_label("ANWHelstrom") == "Helstrom"
