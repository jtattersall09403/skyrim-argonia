"""The update's new-game proof: a new game's race menu closes on Done by its key, and the game runs on.

    python3 -m tools.ingame.newgame_proof <ArgoniaNaming.log> <state.json> <later state.json>

Read from what the game wrote, never from timing: ArgoniaNaming.log (our SKSE plugin's own lines: the opening set its
mode, the name box over the race menu was closed, the race menu hidden) and two of the hand plugin's state lines taken
after Done (no menu open in either, and the game hour moved between them, so the game is not paused). Prints one plain
line for the update's summary and always exits 0: the update reports it and is never refused for it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def verdict(log: str, first: dict, later: dict) -> tuple[bool, str]:
    """(passed, the summary's line) from the plugin's log and two hand states taken after Done."""
    why = []
    if "mode: shape" not in log:
        why.append("the opening never set the race menu's mode (no 'mode: shape' in ArgoniaNaming.log)")
    elif "race menu: hide" not in log:
        why.append("the plugin never hid the race menu (no 'race menu: hide' in ArgoniaNaming.log)")
    if "force hide" in log and "race menu: still open" in log:
        why.append("the race menu ignored its hide and was closed by force")
    if first.get("menu") or later.get("menu"):
        why.append("a menu is still open")
    h1, h2 = first.get("hour"), later.get("hour")
    if h1 is None or h2 is None:
        why.append("the game's hour could not be read")
    elif not h2 > h1:
        why.append(f"the hour stands at {h2:.2f}")
    if why:
        return False, "A new game stays paused after Done: " + "; ".join(why) + "."
    return True, f"A new game: Done closed the race menu and the game runs on (hour {h1:.2f} to {h2:.2f})."


def state(path: str) -> dict:
    p = Path(path)
    try:
        return json.loads(p.read_text()).get("state") or {}
    except (OSError, ValueError):
        return {}


def main(argv: list[str]) -> int:
    log = Path(argv[0]).read_text(errors="replace") if Path(argv[0]).exists() else ""
    print(verdict(log, state(argv[1]), state(argv[2]))[1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
