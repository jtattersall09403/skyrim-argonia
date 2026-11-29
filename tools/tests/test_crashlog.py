"""The crash-log reader on a Crash Logger 1.27 log of game 1.7.104 (our runtime): a DLL crash."""
from pathlib import Path

from tools.crashlog.__main__ import report

FIX = Path(__file__).parent / "fixtures" / "crashlog"


def test_dll_crash_names_the_dll_first():
    r = report(FIX / "crash-2026-10-30-06-13-38.log")
    assert r["game"] == "1.7.104"
    assert r["crash"]["at"] == "LanternGlow.dll+000146B"
    assert r["diagnoses"][0]["rule"] == "first-line-module"
    assert any(s["file"].lower() == "lanternglow.dll" for s in r["suspects"])

    assert r["crash"]["gameState"] and r["plugins"] > 0


def test_papyrus_log_errors_and_stack_dumps_are_counted():
    from tools.crashlog.__main__ import papyrus_counts
    lines = ["[11/29/2026 - 10:00:01PM] Papyrus log opened (PC)",
             "[11/29/2026 - 10:00:05PM] error: Cannot call SetStage() on a None object, aborting function call",
             "[11/29/2026 - 10:00:07PM] Dumping stack 0x1:"]
    assert papyrus_counts(lines) == {"errors": 1, "stack_dumps": 1}
