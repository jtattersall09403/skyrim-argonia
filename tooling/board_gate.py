#!/usr/bin/env python3
"""The play machine is updated only when nothing is left to fix: the board (the cards tooling/projection.py makes)
shows no card "not started" or "being worked on" (owner, 2026-12-07: fix everything, THEN AFTER THAT put everything
on the play machine, then walk everything).

    python3 tooling/board_gate.py [--owner-said "<his words>"]    exit 0 to go on; exit 1 with the open cards listed

Only the owner's own words, given with --owner-said, go past it; they are written to the log with the date.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
LOG = STATE / "board-gate.log"
OPEN = ("not started", "doing")
LOOP = ("fix everything, THEN AFTER THAT put everything on the play machine, then walk everything "
        "(owner, 2026-12-07)")


def open_cards(cards: list[dict]) -> list[dict]:
    return [c for c in cards if c.get("state") in OPEN]


def check(cards: list[dict], owner_said: str = "", log: Path = LOG, today: str | None = None, out=print) -> int:
    """0 to go on, 1 to refuse; the owner's words past the gate are logged and printed with the date."""
    today = today or time.strftime("%Y-%m-%d")
    opened = open_cards(cards)
    if not opened:
        return 0
    if owner_said.strip():
        line = f"{today} update went ahead on the owner's word with {len(opened)} cards open: {owner_said.strip()}"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(line + "\n")
        out(line)
        return 0
    out(f"Refused: the board shows {len(opened)} cards not started or being worked on.")
    for c in opened:
        out(f"  {c['id']}  {c['title']}")
    out(f"The owner's rule: {LOOP}.")
    out("Only his own words let it go on: --owner-said \"<his words>\".")
    return 1


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    said = ""
    if "--owner-said" in args:
        i = args.index("--owner-said")
        said = args[i + 1] if i + 1 < len(args) else ""
    import projection
    cards = projection.board_data(time.time(), repo=ROOT)["board"]
    return check(cards, said)


if __name__ == "__main__":
    sys.exit(main())
