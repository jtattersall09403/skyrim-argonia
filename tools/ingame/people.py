"""The people reading of a still: who is loaded round the player and what each is doing, from the still's state file.

    python3 -m tools.ingame.people <still.jpg or .json> [...]
    python3 -m tools.ingame.people --at 21.5 <place> <x,y>    the clock set there, read after SETTLE seconds of play

The hand plugin (skse/ArgoniaHandState) reads the people of the high process every two seconds: name, id, cell,
position, package, the furniture they use, sitting, asleep, in combat, hostile to the player, dead."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tools.ingame.state import people

HAND = Path(__file__).with_name("hand.sh")
SETTLE = 90   # seconds of play after the clock is set (about half a game hour): long enough for packages to change


def read(path: Path) -> list[str]:
    return people(json.loads(path.with_suffix(".json").read_text()))


def main(argv: list[str]) -> int:
    if argv[:1] == ["--at"]:
        hour, place, at = argv[1], argv[2], argv[3]
        x, y = at.split(",")[:2]
        r = subprocess.run([sys.executable, "-m", "tools.ingame.look", "--hour", hour, "--label",
                            f"people-{place}-{hour}", "--", place, at, f"{float(x) + 100},{y}"],
                           capture_output=True, text=True)
        still = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        if not still.endswith(".jpg"):
            print(r.stderr, file=sys.stderr)
            return 1
        # people take up the hour's packages only as the game runs on: read again after SETTLE seconds of play
        r = subprocess.run(["bash", str(HAND), f"people-{place}-{hour}-later", "-Settle", str(SETTLE)],
                           capture_output=True, text=True)
        later = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        argv = [later if later.endswith(".jpg") else still]
    for a in argv:
        rows = read(Path(a))
        print(f"{a}: {len(rows)} people")
        for line in rows:
            print("  " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
