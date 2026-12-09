"""The game's own Wait, as a player passes time: the Wait menu opened with T, its slider set to the hours, Enter, then
nothing more sent until the menu has closed and the clock has moved, so a second wait never lands inside the first.
It reports the hours really passed, from the game's days passed (a 24-hour wait shows), read before and after.

    python3 -m tools.ingame.wait <hours> [--label wait]     (or tools/ingame/hand.sh wait <hours>)

Exit 0 when the hours passed are the hours asked (to half an hour), 1 otherwise, said why."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
POLL_S = 120.0   # a 24-hour wait takes the game some seconds; longer than this and something holds it


def _hand(label: str, *args: str) -> dict:
    """One hand call; the still's state."""
    out = subprocess.run([str(REPO / "tools" / "ingame" / "hand.sh"), label, *args], capture_output=True, text=True)
    still = (out.stdout.strip().splitlines() or [""])[-1]
    try:
        return json.loads(Path(still).with_suffix(".json").read_text()).get("state") or {}
    except (OSError, ValueError):
        return {}


def clock(st: dict) -> float | None:
    """The game's time in hours: its days passed times 24 where the hand plugin reads them, else the hour alone."""
    if st.get("days", -1) is not None and st.get("days", -1) >= 0:
        return float(st["days"]) * 24
    return float(st["hour"]) if st.get("hour") is not None else None


def wait(hours: int, label: str = "wait", hand=_hand, now=time.monotonic) -> tuple[float | None, str]:
    """(hours passed, what happened)."""
    if not 1 <= hours <= 24:
        raise SystemExit("wait: the Wait menu passes 1 to 24 hours")
    before = hand(f"{label}-before", "-Settle", "1")
    if before.get("menu") or before.get("console"):
        return None, "a menu or the console is open: close it first (the still's json says which)"
    a = clock(before)
    opened = hand(f"{label}-menu", "-Keys", "T", "-Settle", "1.5")
    if not opened.get("menu"):
        return None, "T opened no Wait menu (the player may be in combat, in the air, or near an enemy)"
    keys = ",".join(["RIGHT"] * (hours - 1) + ["ENTER"])
    hand(f"{label}-set", "-Keys", keys, "-Settle", "1")
    t0, st = now(), {}
    while now() - t0 < POLL_S:   # nothing more is sent until the menu is shut and the clock has moved
        st = hand(f"{label}-after", "-Settle", "3")
        b = clock(st)
        if not st.get("menu") and a is not None and b is not None and abs(b - a) > 0.1:
            break
    b = clock(st)
    if a is None or b is None:
        return None, "the clock could not be read"
    passed = b - a if before.get("days", -1) >= 0 and st.get("days", -1) >= 0 else (b - a) % 24
    if st.get("menu"):
        return passed, "the Wait menu is still open after two minutes"
    if abs(passed - hours) > 0.5:
        return passed, f"asked {hours} h, {passed:.1f} h passed"
    return passed, f"waited {passed:.1f} h: hour {before.get('hour', 0):.2f} to {st.get('hour', 0):.2f}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("hours", type=int)
    ap.add_argument("--label", default="wait")
    a = ap.parse_args(argv)
    passed, said = wait(a.hours, a.label)
    print(said)
    return 0 if passed is not None and abs(passed - a.hours) <= 0.5 else 1


if __name__ == "__main__":
    sys.exit(main())
