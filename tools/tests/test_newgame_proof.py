"""The update's new-game proof (tools/ingame/newgame_proof.py): read from the plugin's log and the game's state."""
from tools.ingame.newgame_proof import verdict

GOOD = ("[08:00:01] mode: shape\n[08:00:20] race menu opened in mode shape\n"
        "[08:00:31] message box opened in mode shape\n[08:00:31] message box over the race menu: force hide\n"
        "[08:00:31] message box closed: the race menu follows\n[08:00:31] race menu: hide\n")


def test_a_closed_menu_and_a_moving_hour_pass():
    ok, line = verdict(GOOD, {"menu": False, "hour": 8.01}, {"menu": False, "hour": 8.05})
    assert ok and line.startswith("A new game: Done closed the race menu")


def test_the_walks_fault_fails_plainly():
    """The walk of 2026-12-09: the plugin logged only its load, the menu flag set, the hour frozen at 08:01."""
    ok, line = verdict("[07:59:07.783] ArgoniaNaming v0-1-0-0\n", {"menu": True, "hour": 8.01}, {"menu": True, "hour": 8.01})
    assert not ok and line.startswith("A new game stays paused after Done:")
    assert "mode" in line and "a menu is still open" in line and "8.01" in line


def test_a_hide_the_menu_refused_is_said():
    log = GOOD + "[08:00:31] race menu: still open after its hide: force hide\n"
    ok, line = verdict(log, {"menu": False, "hour": 8.01}, {"menu": False, "hour": 8.05})
    assert not ok and "closed by force" in line


def test_an_unread_state_fails():
    ok, line = verdict(GOOD, {}, {})
    assert not ok and "could not be read" in line


def test_a_script_backlog_is_said_with_what_waits_most():
    from tools.ingame.newgame_proof import papyrus
    log = ("[12/09/2026 - 09:29:01AM] Suspended stack count is over our warning threshold, dumping stacks:\n"
           + "[12/09/2026 - 09:29:01AM] \t[alias npc.mn.vosh-leera on quest ARG_MortalWatch (1E8000C0)].ARG_AliasEffects.OnMagicEffectApply() - \"ARG_AliasEffects.psc\" Line 72\n" * 3)
    line = papyrus(log)
    assert "backed up" in line and "ARG_AliasEffects.OnMagicEffectApply (3)" in line
    assert "no script backlog" in papyrus("[12/09/2026 - 09:00:00AM] Papyrus log opened (PC)\n")
