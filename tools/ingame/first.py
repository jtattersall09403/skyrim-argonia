"""True first person for a walk: view=first sent and read back until the game shows it.

    tools/ingame/hand.sh first        (python3 -m tools.ingame.first)

A view=first sent while a menu is open (the race menu, the name box a new game asks for) is lost, or leaves the camera
inside the player's own head, which then fills part of every still; the game still says "first person". So this
refuses while a menu or the console is open, and sends view=first again (up to TRIES times) until the still's camera
reads true first person (tools/ingame/state.py view). Run it after the new game's name box has closed, and whenever a
still is refused as not in true first person.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from tools.ingame.state import view

HAND = Path(__file__).with_name("hand.sh")
TRIES = 4
MOVE_TIMEOUT_S = 300   # one still's move: hand_move.ps1 waits up to 240 s for the desktop; past this the game is not answering


def verdict(side: dict) -> str:
    """"menu" while a menu or the console is open (nothing can be set yet), "first" once true first person, else "again"."""
    s = side.get("state") or {}
    if not s:
        return "again"
    if s.get("menu") or s.get("console"):
        return "menu"
    return "first" if view(s) == "first" else "again"


def main(hand=None) -> int:
    def send(n: int) -> dict:
        # its stills never call this step again (hand.sh's head-in-view retry is spent): it is that retry's cure
        try:
            r = subprocess.run(["bash", str(HAND), f"first-{n}", "-Cmd", "view=first", "-Wait"], capture_output=True,
                               text=True, env={**os.environ, "HAND_HEAD_RETRY": "1"}, timeout=MOVE_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            raise SystemExit(f"hand.sh first: the game did not answer a move in {MOVE_TIMEOUT_S} s: is it running?")
        out = r.stdout.strip().splitlines()
        if r.returncode or not out or not out[-1].endswith(".jpg"):
            raise SystemExit(f"hand.sh first: the move failed: {(r.stderr or r.stdout).strip()[-300:]}")
        return {"still": out[-1], **json.loads(Path(out[-1]).with_suffix(".json").read_text())}
    send = hand or send
    for n in range(1, TRIES + 1):
        side = send(n)
        v = verdict(side)
        if v == "first":
            print(side.get("still") or "first person")
            return 0
        if v == "menu":
            print("hand.sh first: a menu or the console is open (after a new game, the name box the first speaker asks "
                  "for); finish it, then run hand.sh first again", file=sys.stderr)
            return 2
    print(f"hand.sh first: view=first sent {TRIES} times and the camera still is not true first person; look at the "
          f"last still ({side.get('still')}) and say so in the walk's notes", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
